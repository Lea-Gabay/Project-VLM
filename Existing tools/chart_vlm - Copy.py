from huggingface_hub import snapshot_download
from tools.ChartVLM import infer_ChartVLM
import torch, os, re
import json
import math
import os

if __name__ == '__main__':
    # faz download automático do modelo

    image_folder = "C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/dataset2.0/train/synthetic_figures_lora_test_1/test/images"
    output_json = "C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/SOTA/final_Chart_vlm_output_test_data.json"

    # Collect all image paths
    image_paths = [
        os.path.join(image_folder, f)
        for f in os.listdir(image_folder)
        if f.lower().endswith((".png", ".jpg", ".jpeg", ".tif", ".tiff"))
    ]
    model_dir = snapshot_download(repo_id="U4R/ChartVLM-base")
    query = "Extract the chart into table format."


    def safe_float(x):
        try:
            return float(x)
        except (ValueError, TypeError):
            return math.nan
        
    def transform_result(raw_result, image_file):
        print(f'raw result is :{raw_result}')
        
        # Replace literal backslash sequences with actual characters
        raw_result = raw_result.replace('\\n', '\n')  # literal \n -> actual newline
        raw_result = raw_result.replace('\\t', '\t')  # literal \t -> actual tab
        
        print(f'after change:{raw_result}')
        
        # Now split will work correctly
        lines = raw_result.split("\n")
        print(f'lines are: {lines}')
        lines = [line.strip() for line in lines if line.strip()]
        
        if not lines:
            return {}
        
        headers = [h.strip() for h in lines[0].split("\t")]
        print(f'headers are: {headers}')
        rows = [[c.strip() for c in line.split("\t")] for line in lines[1:] if line.strip()]
        print(f'rows are: {rows}')
        if not rows or len(headers) < 2:
            #print(f" Incomplete data in {image_file}")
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
        
        output = infer_ChartVLM(image_path, query, model_dir)
        print("REPR:", repr(output))

        structured = transform_result(output, image_file)
        print(structured)
        final_results.update(structured)

        # --- Update JSON file immediately after each image ---
        with open(output_json, "w", encoding="utf-8") as f_out:
            json.dump(final_results, f_out, indent=4, ensure_ascii=False)

    print(f"/n All structured results saved to: {output_json}")



