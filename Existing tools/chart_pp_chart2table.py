import os
import json
import math
from paddlex import create_model

# --- Step 1: Set the folder paths ---
image_folder = "C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/dataset2.0/train/synthetic_figures_lora_test_1/test/images"
output_json = "C:/Users/Admin/Downloads/pp_chart2table_test_data.json"

# Collect all image paths
image_paths = [
    os.path.join(image_folder, f)
    for f in os.listdir(image_folder)
    if f.lower().endswith((".png", ".jpg", ".jpeg", ".tif", ".tiff"))
]

print(f" Found {len(image_paths)} images.")

# --- Step 2: Load the PP-Chart2Table model ---
model = create_model("PP-Chart2Table")


# --- Utility to safely convert to float ---
def safe_float(x):
    try:
        return float(x)
    except (ValueError, TypeError):
        return math.nan


# --- Step 3: Transformation function ---
def transform_result(raw_result):
    image_file = os.path.basename(raw_result["image"])
    print(raw_result)
    lines = raw_result["result"].split("\n")
    lines = [line.strip() for line in lines if line.strip()]

    if len(lines) < 2:
        print(f"Incomplete data in {image_file}")
        return {image_file: {}}

    headers = [h.strip() for h in lines[0].split("|")]
    rows = [[c.strip() for c in line.split("|")] for line in lines[1:]]

    x_name = headers[0]
    structured = {image_file: {}}

    # 🔹 X values (primeira coluna)
    x_values = [
        safe_float(r[0]) if r[0] != "" else None
        for r in rows
    ]

    # 🔹 Y columns
    for col_idx, header in enumerate(headers[1:], start=1):
        y_values = []
        for r in rows:
            if len(r) <= col_idx or r[col_idx] == "":
                y_values.append(None)   # ← aqui está o "none"
            else:
                y_values.append(safe_float(r[col_idx]))

        structured[image_file][header] = {
            x_name: x_values,
            "y_name": y_values
        }
    print(structured)
    return structured


# --- Step 4: Iterate over all images and collect results ---
if os.path.exists(output_json):
    with open(output_json, "r", encoding="utf-8") as f:
        try:
            final_results = json.load(f)
        except json.JSONDecodeError:
            final_results = {}
else:
    final_results = {}

print( "Starting inference...")
for image_path in image_paths:
    image_file = os.path.basename(image_path)
    if image_file in final_results:
        print(f"Skipping already processed: {image_file}")
        continue

    print(f"Processing: {image_file}")
    results = model.predict(input={"image": image_path}, batch_size=1)

    for res in results:
        raw_json = image_path + ".tmp.json"
        res.save_to_json(raw_json)

        with open(raw_json, "r", encoding="utf-8") as f:
            raw_result = json.load(f)

        structured = transform_result(raw_result)
        final_results.update(structured)

        # --- Update JSON file immediately after each image ---
        with open(output_json, "w", encoding="utf-8") as f_out:
            json.dump(final_results, f_out, indent=4, ensure_ascii=False)

        os.remove(raw_json)  # cleanup

print(f"/nAll structured results saved to: {output_json}")



# --- Step 4: Iterate over all images and collect results ---
final_results = {}

for image_path in image_paths:
    print(f"Processing: {image_path}")
    results = model.predict(input={"image": image_path}, batch_size=1)
    print (results)

    raw_json = image_path + ".json"
    for res in results:
        res.save_to_json(raw_json)

        # Load raw and transform
        with open(raw_json, "r", encoding="utf-8") as f:
            raw_result = json.load(f)
        structured = transform_result(raw_result)

        # Merge into final results
        final_results.update(structured)

    #os.remove(raw_json)  # optional cleanup


# --- Step 5: Save all structured results ---
with open(output_json, "w", encoding="utf-8") as f:
    json.dump(final_results, f, indent=4, ensure_ascii=False)

print(f"All structured results saved to: {output_json}")

