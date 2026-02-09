import math
import copy
import json
import argparse

def parse_args():
    parser = argparse.ArgumentParser(
        description="Clean NaN-aligned X/Y values from Chart extraction JSON"
    )
    parser.add_argument(
        "--input_json",
        type=str,
        required=True,
        help="Path to input JSON file"
    )
    parser.add_argument(
        "--output_json",
        type=str,
        required=True,
        help="Path to save cleaned JSON file"
    )
    return parser.parse_args()

def is_nan(x):
    return isinstance(x, float) and math.isnan(x)


def clean_xy_lists(block):
    keys = list(block.keys())

    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            k1, k2 = keys[i], keys[j]
            v1, v2 = block[k1], block[k2]

            if isinstance(v1, list) and isinstance(v2, list) and len(v1) == len(v2):
                new_v1, new_v2 = [], []
                for a, b in zip(v1, v2):
                    if not (is_nan(a) or is_nan(b)):
                        new_v1.append(a)
                        new_v2.append(b)

                block[k1] = new_v1
                block[k2] = new_v2


def clean_json(data):
    if isinstance(data, dict):
        for _, v in data.items():
            if isinstance(v, dict):
                clean_xy_lists(v)
                clean_json(v)
    return data


def main(args):
    with open(args.input_json, "r", encoding="utf-8") as f:
        data = json.load(f)

    clean_data = clean_json(copy.deepcopy(data))

    with open(args.output_json, "w", encoding="utf-8") as f:
        json.dump(clean_data, f, indent=4, ensure_ascii=False)

    print(f"✅ Cleaned JSON saved to: {args.output_json}")


if __name__ == "__main__":
    args = parse_args()
    main(args)
