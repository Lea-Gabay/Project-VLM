import json
import numpy as np
import os
import random

import matplotlib.pyplot as plt

from PIL import Image
import tempfile

import utils.objects_utils as o
import utils.verification_utils as v

SEED = 5  # escolhe um número fixo
np.random.seed(SEED)
random.seed(SEED)


def json_load(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data

def ensure_dir(path):
    """Ensure that a directory exists."""
    os.makedirs(path, exist_ok=True)

def save_json(data, path):
    directory = os.path.dirname(path)
    if directory:  # só cria se houver diretório
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def safe_json_value(o):
    """Convert non-serializable objects (like NumPy types) into native Python types."""
    if isinstance(o, (bool, np.bool_)):
        return bool(o)
    if isinstance(o, (np.integer, np.int64, np.int32, np.int16)):
        return int(o)
    if isinstance(o, (np.floating, np.float64, np.float32)):
        return float(o)
    if isinstance(o, (np.ndarray, list, tuple)):
        return [safe_json_value(v) for v in o]
    if isinstance(o, dict):
        return {k: safe_json_value(v) for k, v in o.items()}
    if o is None:
        return None
    try:
        json.dumps(o)
        return o
    except TypeError:
        return str(o)


def save_json_outputs(output_dir, points_data, params_data):
    params_data = safe_json_value(params_data)

    points_json_path = os.path.join(output_dir, "all_points.json")
    params_json_path = os.path.join(output_dir, "all_parameters.json")
    save_json(points_data, points_json_path)
    save_json(params_data, params_json_path)
    print(f"JSONs saved: {points_json_path} and {params_json_path}")

def finalize_and_save_figure(fig, ax, output_path, configs, objects_dir=None, if_grid=False):
    """
    Finalize the plot: check text overlap, try adding an image, and save the result.
    Returns True if successful, or False if the figure should be discarded.
    """
    fig.canvas.draw()

    # Verifica sobreposição de textos
    ok_texts = v.verify_text_overlap(fig, ax)
    if not ok_texts:
        print("Text overlap detected — image not considered.")
        plt.close(fig)
        return False

    # Seleciona objeto (imagem adicional)
    imagem_add = o.object_choice(pasta=objects_dir) if objects_dir else None

    if imagem_add and random.choice([True]) and not if_grid:
        success = v.find_largest_white_rect_and_paste(
            fig, ax,
            imagem_add,
            white_threshold=240,
            debug=False,
            output_path=output_path
        )
        if not success:
            plt.tight_layout()
            plt.savefig(output_path.replace(".png", ".tiff"), dpi=150, format='tiff')
    else:
        plt.tight_layout()
        plt.savefig(output_path.replace(".png", ".tiff"), dpi=150, format='tiff')

    plt.close(fig)
    print(f"Image saved in {output_path}!")
    return True



def load_as_png(img_path):
    img = Image.open(img_path).convert("RGBA")
    tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
    img.save(tmp.name)
    return tmp.name





