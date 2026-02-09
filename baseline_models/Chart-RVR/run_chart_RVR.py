import os
import re
import math
import json
import argparse
import torch

from PIL import Image
from transformers import AutoProcessor, AutoModelForVision2Seq
from qwen_vl_utils import process_vision_info


os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True


SYSTEM_PROMPT = """
You are a vision-language assistant. You are given a chart image and a query about the chart. 
Think step-by-step about how to answer the query based on the chart image and then provide the final answer.
### Output format
Respond **with exactly two blocks in order and nothing else**:
<think>
First output the type of chart in <type>, /
then output the underlying data table and finally, / 
think step-by-step about how to answer the query based on the chart image /
and then provide the final answer.
<type>
Type of chart - one word from line, bar, stacked bar, pie, histogram, scatterplot, area, stacked area, bubble, treemap.
</type>
Next output the data table in the <table></table> tags
<table>
{
    "columns": [...],
    "rows": [[...], [...]]
}
</table>
"""


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run chart RVR inference on a folder of images"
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


def transform_table_result(raw_result, image_file):
    match = re.search(r"<table>(.*?)</table>", raw_result, re.DOTALL)
    if not match:
        return {}

    try:
        table_data = json.loads(match.group(1).strip())
    except json.JSONDecodeError:
        return {}

    columns = table_data.get("columns", [])
    rows = table_data.get("rows", [])

    if len(columns) < 2 or not rows:
        return {}

    x_name = columns[0]
    series_names = columns[1:]
    structured = {}

    x_values = [safe_float(r[0]) for r in rows]

    for i, name in enumerate(series_names, start=1):
        y_values = [safe_float(r[i]) if len(r) > i else math.nan for r in rows]
        structured[name] = {x_name: x_values, "y_name": y_values}

    return {image_file: structured}


def load_model_and_processor():
    print("Loading model...")
    model = AutoModelForVision2Seq.from_pretrained(
        "sanchit97/chart-rvr-3b",
        device_map="auto",
        torch_dtype=torch.float16,
        resume_download=True
    )
    model.eval()
    model.config.use_cache = False

    processor = AutoProcessor.from_pretrained(
        "sanchit97/chart-rvr-3b",
        resume_download=True
    )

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

    for idx, image_path in enumerate(image_paths):
        image_file = os.path.basename(image_path)
        if image_file in final_results:
            continue

        print(f"[{idx}] Processing {image_file}")

        image = Image.open(image_path).convert("RGB")
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    {"type": "image", "image": image},
                    {"type": "text", "text": args.prompt},
                ],
            },
        ]

        text = processor.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        image_inputs, video_inputs = process_vision_info(messages)

        inputs = processor(
            text=text,
            images=[image_inputs],
            videos=video_inputs,
            padding=True,
            return_tensors="pt",
        ).to(model.device)

        generated_ids = model.generate(**inputs, max_new_tokens=580)
        generated_ids = generated_ids[:, inputs.input_ids.shape[1]:]

        output = processor.batch_decode(
            generated_ids, skip_special_tokens=True
        )[0]

        structured = transform_table_result(output, image_file)
        final_results.update(structured)

        with open(args.output_json, "w", encoding="utf-8") as f:
            json.dump(final_results, f, indent=4, ensure_ascii=False)

        del inputs, generated_ids
        torch.cuda.empty_cache()

    print("Done.")



if __name__ == "__main__":
    args = parse_args()
    main(args)


