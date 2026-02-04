from transformers import DonutProcessor, VisionEncoderDecoderModel
from PIL import Image
import torch, os, re
import json
import math



image_folder = "C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/dataset2.0/train/synthetic_figures_lora_test_1/test/images"
output_json = "C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/SOTA/final_chart_to_table_output_test_data.json"

# Collect all image paths
image_paths = [
    os.path.join(image_folder, f)
    for f in os.listdir(image_folder)
    if f.lower().endswith((".png", ".jpg", ".jpeg", ".tif", ".tiff"))
]

model_name = "khhuang/chart-to-table"
model = VisionEncoderDecoderModel.from_pretrained(model_name).cuda()
processor = DonutProcessor.from_pretrained(model_name)
input_prompt = "<data_table_generation> <s_answer>"


def safe_float(x):
    try:
        return float(x)
    except (ValueError, TypeError):
        return math.nan
    
def transform_result(raw_result, image_file):

    raw_result = raw_result.replace("£",'')
    # Split result string into rows
    lines = raw_result.split("&&&")
    lines = [line.strip() for line in lines if line.strip()]
    if len(lines) < 3:
        print(f"[WARN] Resultado inválido para {image_file}")
        return {}
    headers = [h.strip() for h in lines[1].split("|")]
    rows = [[c.strip() for c in line.split("|")] for line in lines[2:] if line.strip()]

    if not rows or len(headers) < 2:
        return {}

    x_name = headers[0]
    structured = {}

    # Convert first column (X values)
    x_values = [safe_float(r[0]) for r in rows if len(r) > 0]

    # Convert Y columns safely
    for col_idx, header in enumerate(headers[1:], start=1):
        y_values = [
            safe_float(r[col_idx]) if len(r) > col_idx else math.nan
            for r in rows
        ]

        if any(math.isnan(v) for v in y_values):
            print(f"Missing or invalid values in,  column '{header}'")

        structured[header] = {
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

for image_path in image_paths:
    image_file = os.path.basename(image_path)
    if image_file in final_results:
        print(f"Skipping already processed: {image_file}")
        continue

    print(f"Processing: {image_file}")
    img = Image.open(image_path)
    pixel_values = processor(img.convert("RGB"), random_padding=False, return_tensors="pt").pixel_values
    pixel_values = pixel_values.cuda()
    decoder_input_ids = processor.tokenizer(input_prompt, add_special_tokens=False, return_tensors="pt", max_length=510).input_ids.cuda()#.squeeze(0)

    outputs = model.generate(
            pixel_values.cuda(),
            decoder_input_ids=decoder_input_ids.cuda(),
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
    sequence = sequence.replace(processor.tokenizer.eos_token, "").replace(processor.tokenizer.pad_token, "")
    extracted_table = sequence.split("<s_answer>")[1].strip()
    print(extracted_table)
    structured = transform_result(extracted_table, image_file)
    final_results.update(structured)

    # --- Update JSON file immediately after each image ---
    with open(output_json, "w", encoding="utf-8") as f_out:
        json.dump(final_results, f_out, indent=4, ensure_ascii=False)

print(f"/n All structured results saved to: {output_json}")

