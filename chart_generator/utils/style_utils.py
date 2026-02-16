import random

import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np

import utils.math_utils as m

SEED = 5  # escolhe um número fixo
np.random.seed(SEED)
random.seed(SEED)


def random_color(mode="color"):
    if mode == "color":
        # random RGB but values < 1 to avoid white
        return np.random.uniform(0.0, 0.95, size=3)
    elif mode == "bw":
        return (0, 0, 0)
    elif mode == "gray":
        v = np.random.uniform(0, 0.7)
        return (v, v, v)

def choose_marker(all_markers, used_markers, color_mode, same_markers, marker_style="o"):
    """Select a marker style depending on configuration."""
    if same_markers == False or color_mode == "bw" or color_mode =="gray":
        if len(used_markers) == len(all_markers):
            used_markers.clear()
        
        available_markers = [m for m in all_markers if m not in used_markers]
        if available_markers:
            marker = random.choice(available_markers)
            used_markers.add(marker)

        print (used_markers)
        print (available_markers)
    else:
        marker = marker_style

        

    return marker

def adaptive_marker_scale(marker_size):
    """
    Automatically choose a legend marker scale depending on scatter marker size.
    Smaller values make the legend markers smaller.
    """
    if marker_size <= 50:
        return 1.0     # normal size
    elif marker_size <= 100:
        return 1
    elif marker_size <= 150:
        return 0.95
    elif marker_size <= 200:
        return 0.95
    else:
        return 0.9

def choose_linestyle(all_styles=None):
    """Choose a random line style."""
    if all_styles is None:
        all_styles = ['-', '--', '-.', ':']
    return random.choice(all_styles)

def choose_font_size(letter_sizes):
    """Choose a random font size from a predefined list."""
    return random.choice(letter_sizes)

def fig_size(configs):
    """Gera figura e eixos com tamanho aleatório dentro dos intervalos dados."""
    width = np.random.uniform(low=configs['width_range'][0],high=configs['width_range'][1])
    #width = m.inside_norm(mean=600, sd = 146, low= configs['width_range'][0], high =configs['width_range'][1])
    height = width / np.random.uniform(low=configs['height_ratio_range'][0],high=configs['height_ratio_range'][1])
    #height = width / m.inside_log_norm (s= 0.2, loc= 0.177, scale= 1.13, low=configs['height_ratio_range'][0], high =configs['height_ratio_range'][1])
    fig, ax = plt.subplots(figsize=(width, height))
    
    if random.choice([True, False]): #parameter
        for spine in ax.spines.values():
            spine.set_visible(True)
    else:
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

    return fig, ax, width, height

def grid (if_grid, ax):
    if if_grid:
        which = random.choice(['major', 'minor', 'both'])
        if which in ('minor', 'both'):
            ax.minorticks_on()
        ax.grid(True, which=which)
    else:
        ax.grid(False)

def fullboxareaplot (full_box_area_plot,ax):
    if full_box_area_plot:
        # full box (default)
        for spine in ax.spines.values():
            spine.set_visible(True)
    else:
        # only bottom and left spines visible
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

def color (color_value):
    if not isinstance(color_value, str):
        try:
            # Se for array ou tuplo RGB (0–1), converte para #RRGGBB
            color_value = mcolors.to_hex(color_value)
        except:
            # fallback se não for reconhecido
            color_value = str(color_value)
    return color_value

