import os
import json
import math
import argparse

from paddlex import create_model


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run PP-Chart2Table inference on a folder of images"
    )
    parser.add_argument("--image_folder", type=str, required=True)
    parser.add_argument("--output_json", type=str, required=True)
    return parser.parse_args()

def safe_float(x):
    try:
        return float(x)
    except (ValueError, TypeError):
        return math.nan


def transform_result(raw_result):
    image_file = os.path.basename(raw_result["image"])
    print(f"Raw results: {raw_result}")
    lines = raw_result["result"].split("\n")
    lines = [line.strip() for line in lines if line.strip()]

    if len(lines) < 2:
        print(f"[WARN] Incomplete data in {image_file}")
        return {image_file: {}}

    headers = [h.strip() for h in lines[0].split("|")]
    rows = [[c.strip() for c in line.split("|")] for line in lines[1:]]

    x_name = headers[0]
    structured = {image_file: {}}

    x_values = [
        safe_float(r[0]) if r and r[0] != "" else None
        for r in rows
    ]

    for col_idx, header in enumerate(headers[1:], start=1):
        y_values = []
        for r in rows:
            if len(r) <= col_idx or r[col_idx] == "":
                y_values.append(None)
            else:
                y_values.append(safe_float(r[col_idx]))

        structured[image_file][header] = {
            x_name: x_values,
            "y_name": y_values
        }

    return structured

def load_model():
    print("Loading PP-Chart2Table model...")
    return create_model("PP-Chart2Table")

def main(args):
    model = load_model()

    image_paths = [
        os.path.join(args.image_folder, f)
        for f in os.listdir(args.image_folder)
        if f.lower().endswith((".png", ".jpg", ".jpeg", ".tif", ".tiff"))
    ]

    print(f"Found {len(image_paths)} images.")

    if os.path.exists(args.output_json):
        with open(args.output_json, "r", encoding="utf-8") as f:
            try:
                final_results = json.load(f)
            except json.JSONDecodeError:
                final_results = {}
    else:
        final_results = {}

    print("Starting inference...")

    for idx, image_path in enumerate(image_paths):
        image_file = os.path.basename(image_path)

        if image_file in final_results:
            print(f"[Skipping already processed: {image_file}")
            continue

        print(f"Processing: {image_file}")

        results = model.predict(
            input={"image": image_path},
            batch_size=1
        )

        for res in results:
            tmp_json = image_path + ".tmp.json"
            res.save_to_json(tmp_json)

            with open(tmp_json, "r", encoding="utf-8") as f:
                raw_result = json.load(f)

            structured = transform_result(raw_result)
            final_results.update(structured)

            with open(args.output_json, "w", encoding="utf-8") as f_out:
                json.dump(final_results, f_out, indent=4, ensure_ascii=False)

            os.remove(tmp_json)

    print(f"Done. Results saved to {args.output_json}")


if __name__ == "__main__":
    args = parse_args()
    main(args)
