import argparse
import os
import json
import torch
import gc
import time
from transformers import BitsAndBytesConfig, Qwen2_5_VLForConditionalGeneration, Qwen2_5_VLProcessor, EarlyStoppingCallback, TrainerCallback
from peft import LoraConfig, get_peft_model
from qwen_vl_utils import process_vision_info
from trl import SFTConfig, SFTTrainer
from typing import Any, Dict, List
from PIL import Image
from datasets import Dataset
from accelerate import Accelerator

# Define the argument parser
parser = argparse.ArgumentParser(description="Training script for Qwen2.5-VL model")
parser.add_argument("--train_image_folder", type=str, required=True, help="Path to the image folder")
parser.add_argument("--train_label_json", type=str, required=True, help="Path to the label JSON file")
parser.add_argument("--eval_image_folder", type=str, required=True, help="Path to the image folder")
parser.add_argument("--eval_label_json", type=str, required=True, help="Path to the label JSON file")
parser.add_argument("--query_file", type=str, required=True, help="Path to the query JSON file")
parser.add_argument("--lora_config_path", type=str, required=True, help="Path to the LoRA config JSON file")
parser.add_argument("--train_config_path", type=str, required=True, help="Path to the training config JSON file")

parser.add_argument("--train_fraction", type=float, default=1.0, help="Fraction (0-1) of training data to use (default: 1.0 = all)")
parser.add_argument("--random_seed", type=int, default=42, help="Random seed for reproducibility")

# Parse the arguments
args = parser.parse_args()

import random
random.seed(args.random_seed)
torch.manual_seed(args.random_seed)
if torch.cuda.is_available():
    torch.cuda.manual_seed_all(args.random_seed)

# Paths
train_image_folder = args.train_image_folder
train_label_json = args.train_label_json
eval_image_folder = args.eval_image_folder
eval_label_json = args.eval_label_json
query_file = args.query_file
lora_config_path = args.lora_config_path
train_config_path = args.train_config_path

# At the very top for better debugging
os.environ["CUDA_LAUNCH_BLOCKING"] = "1"  # force sync error reporting

# Initialize Accelerator
accelerator = Accelerator()
log = accelerator.print

def log_memory(tag=""):
    if torch.cuda.is_available():
        allocated = torch.cuda.memory_allocated() / 1024**2
        reserved = torch.cuda.memory_reserved() / 1024**2
        log(f"[GPU] {tag} | Allocated: {allocated:.2f} MB | Reserved: {reserved:.2f} MB")

start_time = time.time()

# Load JSON utility function
load_json = lambda p: json.load(open(p))


query = load_json(query_file)
lora_parameters = load_json(lora_config_path)
sft_parameters = load_json(train_config_path)

def build_dataset(image_folder, label_json, query, fraction=1.0):
    labels = load_json(label_json)
    all_items = list(labels.items())

    # Shuffle for randomness, but reproducible
    random.shuffle(all_items)

    # Select fraction of data
    if 0 < fraction < 1:
        subset_size = int(len(all_items) * fraction)
        all_items = all_items[:subset_size]
    elif fraction > 1:
        # Permitir usar um número fixo de imagens (ex: --train_fraction 500)
        subset_size = int(fraction)
        all_items = all_items[:min(subset_size, len(all_items))]

    data = []
    for image_name, label in all_items:
        image_path = os.path.join(image_folder, image_name)
        if os.path.exists(image_path):
            data.append({
                "image": image_path,
                "query": query,
                "label": json.dumps(label)
            })
        else:
            log(f"[WARN] Skipping missing image: {image_path}")
    return Dataset.from_list(data)


train_dataset = build_dataset(train_image_folder, train_label_json, query, fraction=args.train_fraction)
eval_dataset = build_dataset(eval_image_folder, eval_label_json, query, fraction=1.0)
# Optionally:
# test_dataset = build_dataset(test_image_folder, test_label_json, query)

log(f"[INFO] Loaded {len(train_dataset)} training samples.")
log(f"[INFO] Loaded {len(eval_dataset)} validation samples.")


system_message = ""

def format_data(sample):
    return [
        {
            "role": "system", 
            "content": [
                {
                    "type": "text", 
                    "text": system_message
                }
            ],
        },
        {
            "role": "user", 
            "content": [
                {
                    "type": "image", 
                    "image": Image.open(sample["image"]).convert("RGB"),
                },
                {
                    "type": "text",
                    "text": sample["query"],
                }
            ],
        },
        {
            "role": "assistant", 
            "content": [
                {
                    "type": "text", 
                    "text": sample["label"]
                }
            ],
        },
    ]

train_dataset = [format_data(sample) for sample in train_dataset]
eval_dataset = [format_data(sample) for sample in eval_dataset]

# Model loading
model_id = "Lea/models/Qwen2.5-VL-7B-Instruct"
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_use_double_quant=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.bfloat16  # Change to float16 if instability persists
)

model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
    model_id, 
    device_map="auto", 
    torch_dtype=torch.bfloat16, 
    quantization_config=bnb_config
)

processor = Qwen2_5_VLProcessor.from_pretrained(model_id)


peft_config = LoraConfig(
        lora_alpha=lora_parameters["lora_alpha"],
        lora_dropout=lora_parameters["lora_dropout"],
        r=lora_parameters["r"],
        bias=lora_parameters["bias"],
        target_modules=lora_parameters["target_modules"],
        task_type=lora_parameters["task_type"],
    )
#model_param = get_peft_model(model, peft_config)
#model_param.print_trainable_parameters()

training_args = SFTConfig(
    output_dir=sft_parameters["output_dir"],
    num_train_epochs=sft_parameters["num_train_epochs"],
    per_device_train_batch_size=sft_parameters["per_device_train_batch_size"],
    per_device_eval_batch_size=sft_parameters["per_device_eval_batch_size"],
    gradient_accumulation_steps=sft_parameters["gradient_accumulation_steps"],
    gradient_checkpointing=sft_parameters["gradient_checkpointing"],
    optim=sft_parameters["optim"],
    learning_rate=sft_parameters["learning_rate"],
    lr_scheduler_type=sft_parameters["lr_scheduler_type"],
    logging_steps= sft_parameters["logging_steps"],
    eval_steps=sft_parameters["eval_steps"],
    eval_strategy=sft_parameters["eval_strategy"],
    save_strategy=sft_parameters["save_strategy"],
    save_steps=sft_parameters["save_steps"],
    metric_for_best_model=sft_parameters["metric_for_best_model"],
    greater_is_better=sft_parameters["greater_is_better"],
    load_best_model_at_end=sft_parameters["load_best_model_at_end"],
    bf16=sft_parameters["bf16"],
    tf32=sft_parameters["tf32"],
    max_grad_norm=sft_parameters["max_grad_norm"],
    warmup_ratio=sft_parameters["warmup_ratio"],
    gradient_checkpointing_kwargs=sft_parameters["gradient_checkpointing_kwargs"],
    label_names=["labels"],
    dataset_text_field=sft_parameters["dataset_text_field"],
    dataset_kwargs=sft_parameters["dataset_kwargs"],
)
training_args.remove_unused_columns = False

def collate_fn(examples):
    # Get the texts and images, and apply the chat template
    texts = [processor.apply_chat_template(example, tokenize=False) for example in examples]

    image_inputs = [process_vision_info(example)[0] for example in examples]  # Process the images to extract inputs
                                                                       # Tokenize the texts and process the images
    batch = processor(text=texts, images=image_inputs, return_tensors="pt", padding=True)  # Encode texts and images into tensors

    # The labels are the input_ids, and we mask the padding tokens in the loss computation
    labels = batch["input_ids"].clone()  # Clone input IDs for labels
    labels[labels == processor.tokenizer.pad_token_id] = -100  # Mask padding tokens in labels
                                                                       # Ignore the image token index in the loss computation (model specific)
    if isinstance(processor, Qwen2_5_VLProcessor):  # Check if the processor is Qwen2VLProcessor
        image_tokens = [151652, 151653, 151655]  # Specific image token IDs for Qwen2VLProcessor
    else:
        image_tokens = [processor.tokenizer.convert_tokens_to_ids(processor.image_token)]  # Convert image token to ID
                                                                       # Mask image token IDs in the labels
    for image_token_id in image_tokens:
        labels[labels == image_token_id] = -100  # Mask image token IDs in labels

    batch["labels"] = labels  # Add labels to the batch

    print(batch)
    return batch

# Early stopping and logging
#early_stopping = EarlyStoppingCallback(
#    early_stopping_patience=2,
#    early_stopping_threshold=0.005,
#)

class LoggingCallback(TrainerCallback):
    def on_epoch_begin(self, args, state, control, **kwargs):
        log(f"[EPOCH] Starting epoch {state.epoch:.2f}")

    def on_epoch_end(self, args, state, control, **kwargs):
        log(f"[EPOCH] Finished epoch {state.epoch:.2f} in {state.log_history[-1].get('train_runtime', 0):.2f}s")

    def on_step_end(self, args, state, control, **kwargs):
        log(f"[STEP] Step {state.global_step} completed")

# Trainer
trainer = SFTTrainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=eval_dataset,
    data_collator=collate_fn,
    peft_config=peft_config,
    processing_class=processor.tokenizer,
    callbacks=[LoggingCallback()]
)

log("[INFO] Starting training...")
train_start_time = time.time()
trainer.train()
log(f"[INFO] Training complete in {(time.time() - train_start_time) / 60:.2f} minutes")

trainer.save_model(training_args.output_dir)
log("[INFO] Model saved.")
log_memory("End")
