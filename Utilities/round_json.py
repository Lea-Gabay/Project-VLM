import json
import math
import argparse


def smart_round(x, decimals):
    if x == 0:
        return 0

    if abs(x) >= 1:
        return round(x, decimals)

    # Handle numbers between 0 and 1
    exponent = int(math.floor(math.log10(abs(x))))
    adjusted_decimals = abs(exponent) + (decimals - 1)
    return round(x, adjusted_decimals)


def process_json(obj, decimals):
    if isinstance(obj, dict):
        return {k: process_json(v, decimals) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [process_json(v, decimals) for v in obj]
    elif isinstance(obj, (int, float)):
        return smart_round(obj, decimals)
    else:
        return obj


def main():
    parser = argparse.ArgumentParser(
        description="Round JSON numeric values with smart decimal handling."
    )
    parser.add_argument("input", help="Input JSON file")
    parser.add_argument("output", help="Output JSON file")
    parser.add_argument(
        "-d", "--decimals",
        type=int,
        default=2,
        help="Number of decimals/significant digits to keep (default: 2)"
    )

    args = parser.parse_args()

    with open(args.input, "r") as f:
        data = json.load(f)

    processed_data = process_json(data, args.decimals)

    with open(args.output, "w") as f:
        json.dump(processed_data, f, indent=4)


if __name__ == "__main__":
    main()
