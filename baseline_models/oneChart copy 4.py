import os
import json
import argparse
import subprocess


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run OneChart inference on a folder of images"
    )
    parser.add_argument("--image_folder", type=str, required=True)
    parser.add_argument("--output_json", type=str, required=True)
    return parser.parse_args()

def main(args):
    # Load previous results (resume-safe)
    if os.path.exists(args.output_json):
        with open(args.output_json, "r", encoding="utf-8") as f:
            try:
                final_results = json.load(f)
            except json.JSONDecodeError:
                final_results = {}
    else:
        final_results = {}

    image_paths = [
        os.path.join(args.image_folder, f)
        for f in os.listdir(args.image_folder)
        if f.lower().endswith((".png", ".jpg", ".jpeg", ".tif", ".tiff"))
    ]

    print(f"Found {len(image_paths)} images.")

    for idx, image_path in enumerate(image_paths):
        image_name = os.path.basename(image_path)

        if image_name in final_results:
            print(f" Skipping: {image_name}")
            continue

        print(f"\n Processing: {image_name}")

        tmp_out = "tmp_result.json"

        subprocess.run(
            ["python", "run_one_image.py", image_path, image_name, tmp_out],
            check=False
        )

        if not os.path.exists(tmp_out):
            final_results[image_name] = {"status": "too_complex"}
        else:
            with open(tmp_out, "r", encoding="utf-8") as f:
                data = json.load(f)

            if data.get("status") == "ok":
                final_results.update(data.get("data", {}))
            else:
                final_results[image_name] = {"status": "too_complex"}

            os.remove(tmp_out)

        # Persist after each image
        with open(args.output_json, "w", encoding="utf-8") as f:
            json.dump(final_results, f, indent=4, ensure_ascii=True)

    print("\nAll done safely ✔")

if __name__ == "__main__":
    args = parse_args()
    main(args)



