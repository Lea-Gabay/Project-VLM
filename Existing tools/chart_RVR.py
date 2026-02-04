from transformers import AutoProcessor, AutoModelForVision2Seq
from PIL import Image
import requests
from io import BytesIO
import torch
from qwen_vl_utils import process_vision_info  # helper from Qwen repo
import os
import re
import math
import json
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"

torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True


# Load processor and model with resume capability
print("Loading processor...")
processor = AutoProcessor.from_pretrained(
    "sanchit97/chart-rvr-3b",
    resume_download=True
)

print("Loading model (this may take a while for first download)...")
model = AutoModelForVision2Seq.from_pretrained(
    "sanchit97/chart-rvr-3b", 
    device_map="auto", 
    torch_dtype=torch.float16,
    resume_download=True  # This will resume interrupted downloads
)

model.eval()
model.config.use_cache = False

print("Model loaded successfully!")

# Define the structured system prompt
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
json table - for the chart image, output only a JSON object with: "columns": list of column headers, "rows": list-of-lists, one per data row
No prose, no comments.
1. Respond with **only** a JSON object
2. The JSON must use exactly this schema:
    {
        "columns": [...],
        "rows": [[...], [...],..., [...]]
    }
3. Do NOT output HTML, Markdown, or commentary. Any deviation gets zero reward.
</table>

"""

image_folder = "C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/dataset2.0/train/synthetic_figures_lora_test_1/test/images"
output_json = "C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/SOTA/final_chart_HF_output_real_data_test.json"

# Collect all image paths
image_paths = [
    os.path.join(image_folder, f)
    for f in os.listdir(image_folder)
    if f.lower().endswith((".png", ".jpg", ".jpeg", ".tif", ".tiff"))
]
print("Finished loading paths...")


# Query about the chart
prompt = "What data is presented on the chart?"


# Build multimodal chat input

def safe_float(x):
    try:
        return float(x)
    except (ValueError, TypeError):
        return math.nan


def transform_table_result(raw_result, image_file):
    """
    Parses a <table> JSON block where:
    - columns[0] is the x-axis
    - columns[1:] are series names
    """

    # Extract content between <table> tags
    match = re.search(r"<table>(.*?)</table>", raw_result, re.DOTALL)
    if not match:
        # print(f"No <table> block found for {image_file}")
        return {}

    table_content = match.group(1).strip()

    # Load JSON
    try:
        table_data = json.loads(table_content)
    except json.JSONDecodeError:
        # print(f"Invalid JSON in table for {image_file}")
        return {}

    columns = table_data.get("columns", [])
    rows = table_data.get("rows", [])

    if not columns or len(columns) < 2 or not rows:
        # print(f"Incomplete table data for {image_file}")
        return {}

    x_name = columns[0]
    series_names = columns[1:]

    structured = {}

    # Extract x-axis values
    x_values = [safe_float(r[0]) for r in rows if len(r) > 0]

    # Extract each series
    for col_idx, series_name in enumerate(series_names, start=1):
        y_values = [
            safe_float(r[col_idx]) if len(r) > col_idx else math.nan
            for r in rows
        ]

        if any(math.isnan(v) for v in y_values):
            print(f"Missing or invalid values in column '{series_name}'")

        structured[series_name] = {
            x_name: x_values,
            "y_name": y_values
        }

    return {image_file: structured}

if os.path.exists(output_json):
    with open(output_json, "r", encoding="utf-8") as f:
        try:
            final_results = json.load(f)
        except json.JSONDecodeError:
            final_results = {}
else:
    final_results = {}

imageNbr = 0
for image_path in image_paths:
    image_file = os.path.basename(image_path)
    if image_file in final_results:
        print(f"Skipping already processed: {image_file}")
        continue

    # Format text and vision input
    print(f'opened: {imageNbr}')
    image = Image.open(image_path).convert("RGB")
    messages = [
    {
        "role": "system",
        "content": SYSTEM_PROMPT
    },
    {
        "role": "user",
        "content": [
            {"type": "image", "image": image},
            {"type": "text", "text": prompt},
        ],
    },
]
    text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    image_inputs, video_inputs = process_vision_info(messages)
    inputs = processor(
        text=text,
        images=[image_inputs],
        videos=video_inputs,
        padding=True,
        return_tensors="pt",
    ).to(model.device)

    # Generate output
    print("Generating response...")
    generated_ids = model.generate(**inputs, max_new_tokens=580)
    print("finished generating")
    generated_ids = generated_ids[:, inputs.input_ids.shape[1]:]
    print("batch decoding ...")
    output = processor.batch_decode(
        generated_ids,
        skip_special_tokens=True
    )[0]


    print("Generated Output: ", output)
    print("/nAnswer: ", output.split("<answer>")[-1].split("</answer>")[0].strip())

    structured = transform_table_result(output, image_file)
    final_results.update(structured)

    # --- Update JSON file immediately after each image ---
    with open(output_json, "w", encoding="utf-8") as f_out:
        json.dump(final_results, f_out, indent=4, ensure_ascii=False)
    
    del inputs, generated_ids
    torch.cuda.empty_cache()

print("Done.")
