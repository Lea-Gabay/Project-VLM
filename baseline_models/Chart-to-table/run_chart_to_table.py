import os
import re
import math
import json
import argparse
import torch

from PIL import Image
from transformers import DonutProcessor, VisionEncoderDecoderModel



def parse_args():
    parser = argparse.ArgumentParser(
        description="Run chart-to-table inference on a folder of images"
    )
    parser.add_argument("--image_folder", type=str, required=True)
    parser.add_argument("--output_json", type=str, required=True)
    parser.add_argument(
        "--prompt",
        type=str,
        default="What data is presented on the chart?"
    )
    return parser.parse_args()

def safe_float(x):
    try:
        return float(x)
    except (ValueError, TypeError):
        return math.nan


def transform_result(raw_result, image_file):
    print(f"Raw answer {raw_result}")
    raw_result = raw_result.replace("£", "")

    lines = raw_result.split("&&&")
    lines = [line.strip() for line in lines if line.strip()]

    if len(lines) < 3:
        print(f"[WARN] Invalid result for {image_file}")
        return {}

    headers = [h.strip() for h in lines[1].split("|")]
    rows = [[c.strip() for c in line.split("|")] for line in lines[2:]]

    if len(headers) < 2 or not rows:
        return {}

    x_name = headers[0]
    structured = {}

    x_values = [safe_float(r[0]) for r in rows if len(r) > 0]

    for col_idx, header in enumerate(headers[1:], start=1):
        y_values = [
            safe_float(r[col_idx]) if len(r) > col_idx else math.nan
            for r in rows
        ]

        if any(math.isnan(v) for v in y_values):
            print(f"[WARN] Missing or invalid values in column '{header}'")

        structured[header] = {
            x_name: x_values,
            "y_name": y_values
        }

    return {image_file: structured}

def load_model_and_processor():
    print("Loading Donut model...")

    model_name = "khhuang/chart-to-table"

    model = VisionEncoderDecoderModel.from_pretrained(model_name)
    model.cuda()
    model.eval()

    processor = DonutProcessor.from_pretrained(model_name)

    return model, processor

def main(args):
    model, processor = load_model_and_processor()

    image_paths = [
        os.path.join(args.image_folder, f)
        for f in os.listdir(args.image_folder)
        if f.lower().endswith((".png", ".jpg", ".jpeg", ".tif", ".tiff"))
    ]

    if os.path.exists(args.output_json):
        with open(args.output_json, "r", encoding="utf-8") as f:
            try:
                final_results = json.load(f)
            except json.JSONDecodeError:
                final_results = {}
    else:
        final_results = {}

    input_prompt = "<data_table_generation> <s_answer>"

    for idx, image_path in enumerate(image_paths):
        image_file = os.path.basename(image_path)

        if image_file in final_results:
            print(f"Skipping already processed: {image_file}")
            continue

        print(f"Processing: {image_file}")

        image = Image.open(image_path).convert("RGB")

        pixel_values = processor(
            image,
            random_padding=False,
            return_tensors="pt"
        ).pixel_values.cuda()

        decoder_input_ids = processor.tokenizer(
            input_prompt,
            add_special_tokens=False,
            return_tensors="pt",
            max_length=510
        ).input_ids.cuda()

        outputs = model.generate(
            pixel_values=pixel_values,
            decoder_input_ids=decoder_input_ids,
            max_length=model.decoder.config.max_position_embeddings,
            early_stopping=True,
            pad_token_id=processor.tokenizer.pad_token_id,
            eos_token_id=processor.tokenizer.eos_token_id,
            use_cache=True,
            num_beams=4,
            bad_words_ids=[[processor.tokenizer.unk_token_id]],
            return_dict_in_generate=True,
        )

        sequence = processor.batch_decode(outputs.sequences)[0]
        sequence = (
            sequence
            .replace(processor.tokenizer.eos_token, "")
            .replace(processor.tokenizer.pad_token, "")
        )

        extracted_table = sequence.split("<s_answer>")[1].strip()
        structured = transform_result(extracted_table, image_file)

        final_results.update(structured)

        with open(args.output_json, "w", encoding="utf-8") as f:
            json.dump(final_results, f, indent=4, ensure_ascii=False)

        del pixel_values, decoder_input_ids, outputs
        torch.cuda.empty_cache()

    print(f"Done. Results saved to {args.output_json}")

if __name__ == "__main__":
    args = parse_args()
    main(args)
