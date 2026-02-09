import os
import json
import math
import argparse

from huggingface_hub import snapshot_download
from tools.ChartVLM import infer_ChartVLM


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run ChartVLM inference on a folder of images"
    )
    parser.add_argument("--image_folder", type=str, required=True)
    parser.add_argument("--output_json", type=str, required=True)
    return parser.parse_args()

query = "Extract the chart into table format."


def safe_float(x):
    try:
        return float(x)
    except (ValueError, TypeError):
        return math.nan


def transform_result(raw_result, image_file):
    print(f"raw result is: {raw_result}")

    # Replace literal escape sequences
    raw_result = raw_result.replace("\\n", "\n")
    raw_result = raw_result.replace("\\t", "\t")

    print(f"after change: {raw_result}")

    lines = raw_result.split("\n")
    print(f"lines are: {lines}")

    lines = [line.strip() for line in lines if line.strip()]
    if not lines:
        return {}

    headers = [h.strip() for h in lines[0].split("\t")]
    print(f"headers are: {headers}")

    rows = [
        [c.strip() for c in line.split("\t")]
        for line in lines[1:]
        if line.strip()
    ]
    print(f"rows are: {rows}")

    if not rows or len(headers) < 2:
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
            print(f"Missing or invalid values in column '{header}'")

        structured[header] = {
            x_name: x_values,
            "y_name": y_values
        }

    return {image_file: structured}



def load_model():
    print("Downloading / loading ChartVLM model...")
    model_dir = snapshot_download(repo_id="U4R/ChartVLM-base")
    return model_dir


def main(args):
    model_dir = load_model()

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

    print(f"Found {len(image_paths)} images.")

    for idx, image_path in enumerate(image_paths):
        image_file = os.path.basename(image_path)

        if image_file in final_results:
            print(f"[{idx}] Skipping already processed: {image_file}")
            continue

        print(f"[{idx}] Processing: {image_file}")
        output = infer_ChartVLM(
            image_path,
            query,
            model_dir
        )

        print("REPR:", repr(output))

        structured = transform_result(output, image_file)
        print(structured)

        final_results.update(structured)

        with open(args.output_json, "w", encoding="utf-8") as f_out:
            json.dump(final_results, f_out, indent=4, ensure_ascii=False)

    print(f"Done. Results saved to {args.output_json}")


if __name__ == "__main__":
    args = parse_args()
    main(args)
