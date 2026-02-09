import sys
import json
import torch
import re
from transformers import AutoModel, AutoTokenizer
from PIL import Image


def parse_scientific(x):
    x = str(x).strip()
    m = re.match(r"10\s*\^?-?\s*(\d+)", x)
    if m:
        return 10 ** (-int(m.group(1)))
    return float(x)


def extract_json_from_text(text):
    """
    Extracts the first valid JSON object from a mixed string.
    """
    if isinstance(text, dict):
        return text

    if not isinstance(text, str):
        return None

    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1 or end <= start:
        return None

    try:
        return json.loads(text[start:end + 1])
    except Exception:
        return None


def reorganize(data, file_name):
    result = {}

    data = extract_json_from_text(data)

    if not isinstance(data, dict) or "values" not in data:
        return {file_name: result}

    x_key = data.get("x_title", "x")
    y_key = data.get("y_title", "y")

    for series, points in data["values"].items():
        xs, ys = [], []

        for x, y in points.items():
            try:
                xs.append(parse_scientific(x))
                ys.append(float(y))
            except Exception:
                continue

        if xs:
            result[series] = {
                x_key: xs,
                y_key: ys
            }

    return {file_name: result}



def preprocess_image(path, max_side=1024):
    with Image.open(path) as img:
        img = img.convert("RGB")
        w, h = img.size
        scale = max(w, h) / max_side
        if scale > 1:
            img = img.resize((int(w / scale), int(h / scale)), Image.BICUBIC)
        safe_path = path + "_safe.png"
        img.save(safe_path, format="PNG", optimize=True)
        return safe_path


image_path = sys.argv[1]
image_name = sys.argv[2]
out_json = sys.argv[3]

tokenizer = AutoTokenizer.from_pretrained(
    "kppkkp/OneChart",
    trust_remote_code=True,
    use_fast=False
)

model = AutoModel.from_pretrained(
    "kppkkp/OneChart",
    trust_remote_code=True,
    device_map="cuda",
    low_cpu_mem_usage=True
).eval()

try:
    safe_img = preprocess_image(image_path)
    print(f"[MODEL INPUT] {image_name}")

    res = model.chat(tokenizer, safe_img, reliable_check=True)

    print("\nRAW MODEL OUTPUT")
    print(res)

    structured = reorganize(res, image_name)

    print("\nPARSED OUTPUT")
    print(json.dumps(structured, indent=4, ensure_ascii=False))

    with open(out_json, "w") as f:
        json.dump({"status": "ok", "data": structured}, f)

except Exception as e:
    print("\n!!! MODEL FAILED !!!")
    print(f"{image_name}")
    print(str(e))

    with open(out_json, "w") as f:
        json.dump({
            "status": "too_complex",
            "error": str(e)
        }, f)

finally:
    try:
        torch.cuda.synchronize()
    except Exception:
        pass
