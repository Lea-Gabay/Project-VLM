import os
import random

import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import CubicSpline


import utils.labelsandtext_utils as lt
import utils.path_utils as p
import utils.style_utils as s

SEED = 5  # escolhe um número fixo
np.random.seed(SEED)
random.seed(SEED)

def add_trend_line(ax, x, coeffs, color, linestyle):
    poly = np.poly1d(coeffs)
    x_line = np.linspace(min(x), max(x), 100)
    y_line = poly(x_line)
    ax.plot(x_line, y_line, color=color, linestyle=linestyle, linewidth=2)
    return coeffs

def add_trend_line2(ax, x, params, trend_type="linear", color="red", linestyle="-"):
    """
    Draw a smooth trend line for the given trend type.
    """
    x_line = np.linspace(min(x), max(x), 200)
    
    if trend_type in ["linear", "quadratic", "cubic"]:
        poly = np.poly1d(params["coeffs"])
        y_line = poly(x_line)
    
    elif trend_type == "log":
        a, b = params["a"], params["b"]
        y_line = a * np.log(x_line) + b
    
    elif trend_type == "spline":
        spline = CubicSpline(params["x_knots"], params["y_knots"])
        y_line = spline(x_line)
    
    else:
        raise ValueError(f"Unknown trend_type '{trend_type}'")

    ax.plot(x_line, y_line, color=color, linestyle=linestyle, linewidth=2)
    return params


def add_trend_line_extra(ax, x, y, order, color, linestyle, labels_json, l_size, m_size):
    coeffs = np.polyfit(x, y, order)
    poly = np.poly1d(coeffs)
    x_line = np.linspace(min(x), max(x), 100)
    y_line = poly(x_line)
    catalysis_json = p.json_load(labels_json)
    label_atoa, _ = lt.generate_plot_labels(catalysis_json, n_series=1, n_axes=0)
    ax.plot(
        x_line,
        y_line,
        color=color,
        linestyle=linestyle,
        linewidth=2,
        label=label_atoa
    )
    ax.legend(
        loc=random.choice(['best']),
        frameon=False,
        fontsize=l_size,
        markerscale=s.adaptive_marker_scale(m_size)
    )
    return coeffs 


def add_center_rectangle(ax, width_fraction=0.2, color='gray', alpha=0.3):
    # Calcula as coordenadas centrais em unidades normalizadas (0 a 1)
    x0 = 0.5 - width_fraction / 2
    width = width_fraction
    
    # Adiciona o retângulo em coordenadas relativas ao eixo
    rect = plt.Rectangle(
        (x0, 0), width, 1,  # ocupa o y todo
        transform=ax.transAxes,  # <<< diferença importante!
        color=color, alpha=alpha, zorder=0
    )
    ax.add_patch(rect)


def add_vertical_lines(ax, x_positions, color, linestyle, linewidth=1):
    """
    Add vertical lines that span the entire axes height (bottom to top),
    independent of the current y-limits.
    """
    for x in x_positions:
        # desenha uma linha de y=0 a y=1 em coordenadas normalizadas
        ax.plot(
            [x, x], [0, 1],
            color=color, linestyle=linestyle, linewidth=linewidth,
            transform=ax.transAxes,  # x em dados, y normalizado
            zorder=1
        )

def object_choice (pasta, extensions =(".png", ".jpg", ".tiff")):

    # listar todos os ficheiros da pasta que tenham extensão válida
    imagens = [
        os.path.join(pasta, f)
        for f in os.listdir(pasta)
        if f.lower().endswith(extensions)
    ]

    if not imagens:
        print(f"Nenhuma imagem encontrada na pasta: {pasta}")
        return None

    # escolher uma aleatoriamente
    imagem_escolhida = random.choice(imagens)
    return imagem_escolhida

def if_plot_letters (plot_letters, l_size, ax):
    if plot_letters:
            letter = lt.random_plot_letter()
            ax.text(0.02, 0.95, letter, transform=ax.transAxes, fontsize=l_size, color='black', weight='bold')

def if_rectangle (if_rectangle, ax):
    if if_rectangle:
        width_fraction=np.random.uniform(0.2, 0.5)
        add_center_rectangle(ax, width_fraction, color = s.random_color("color"), alpha=0.1)

def if_line (if_line, ax):       
    if if_line:
        value_normalized=np.random.uniform(0.2, 0.7)
        add_vertical_lines(ax, [value_normalized], color= s.random_color("color"), linestyle='--')

