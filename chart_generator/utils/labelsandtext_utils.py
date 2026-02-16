import numpy as np
import random

import utils.labelsandtext_utils as lt
import utils.math_utils as m
import utils.style_utils as s

SEED = 5  
np.random.seed(SEED)
random.seed(SEED)


def generate_plot_labels(json_data, n_series, n_axes):
    """
    Generate series names and axis names for plots from catalysis JSON data.

    Parameters
    ----------
    json_data : dict
        JSON data containing catalysis_terms with all lists.
    n_series : int
        Number of series names to generate.
    n_axes : int
        Number of axis names to generate (usually 2 for x and y).

    Returns
    -------
    series_names : list of str
    axis_names : list of str
    """

    ct = json_data["catalysis_terms"]
    used_series = set()
    used_axes = set()

    # Helper to pick unique combinations
    def pick_unique(options1, options2, used_set, joiner=" "):
        for _ in range(100):
            item1 = random.choice(options1)
            item2 = random.choice(options2)
            candidate = f"{item1}{joiner}{item2}"
            if candidate not in used_set:
                used_set.add(candidate)
                return candidate
        # fallback
        return f"{random.choice(options1)}{joiner}{random.choice(options2)}"

    # Generate axis names
    axis_names = []
    for _ in range(n_axes):
        if random.choice([True, False]):
            # Expression term
            candidate = random.choice(ct["expression_terms"])
        else:
            # Term + symbol/unit
            term = random.choice(ct["terms"] + ct["molecular_names"] + ct["descriptors"] + ct["reaction_mechanisms"])
            suffix = random.choice(list(ct["symbols"].keys()) + list(ct["greek_symbols"].keys()) + ct["units"])
            candidate = f"{term} ({suffix})"
        # Ensure uniqueness
        while candidate in used_axes:
            candidate += f"_{random.randint(1,100)}"
        axis_names.append(candidate)
        used_axes.add(candidate)

    # Generate series names
    series_names = []
    for _ in range(n_series):
        base = random.choice(ct["molecular_names"] + ct["reaction_types"] + ct["descriptors"])
        if random.choice([True, False]):
            # Option 1: base + symbol
            symbol = random.choice(list(ct["symbols"].keys()) + list(ct["greek_symbols"].keys()))
            candidate = f"{base} ({symbol})"
        else:
            # Option 2: base = value + unit
            value = round(random.uniform(0.1, 100.0), 2)
            unit = random.choice(ct["units"])
            candidate = f"{base} = {value} {unit}"
        # Ensure uniqueness
        while candidate in used_series:
            candidate += f"_{random.randint(1,100)}"
        series_names.append(candidate)
        used_series.add(candidate)

    return series_names, axis_names

def labels(labels_data, n_series):
    # Filtra grupos que têm pelo menos n_series
    valid_groups = [group for group in labels_data if len(group["series"]) >= n_series]

    if not valid_groups:
        raise ValueError(f"Nenhum grupo possui pelo menos {n_series} séries.")

    # Escolhe aleatoriamente um grupo válido
    chosen_group = random.choice(valid_groups)
    
    # Seleciona apenas o número solicitado de séries
    series_list = chosen_group["series"][:n_series]
    axes_list = chosen_group.get("axes", [])

    # Pega os limites, se existirem
    x_min = chosen_group.get("x_min", None)
    x_max = chosen_group.get("x_max", None)
    y_min = chosen_group.get("y_min", None)
    y_max = chosen_group.get("y_max", None)

    print("Grupo escolhido:", chosen_group.get("image", "sem nome"))
    print("Séries selecionadas:", series_list)
    print("Eixos:", axes_list)
    print("x_min, x_max, y_min, y_max:", x_min, x_max, y_min, y_max)

    return series_list, axes_list, x_min, x_max, y_min, y_max


def add_scatter_labels_or_legend(ax, fig, scatters, l_size, m_size):
    """
    Adds text labels near the rightmost points of scatter series.
    Falls back to a normal legend if labels overlap or go out of bounds.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        The Axes object where scatters are plotted.
    fig : matplotlib.figure.Figure
        The Figure containing the Axes (needed to compute bounding boxes).
    scatters : list
        List of scatter plot collections to label.
    l_size : int, optional
        Font size for labels and legend.
    """

    text_boxes = []
    placed_texts = []
    fallback_to_box_legend = False

    for coll in scatters:
        label = coll.get_label()
        # Skip Matplotlib's internal labels (_child1, _child2, etc.)
        if not label or label.startswith("_"):
            continue
        offsets = coll.get_offsets()
        if len(offsets) == 0:
            continue

        x_vals, y_vals = offsets[:, 0], offsets[:, 1]
        idx_max_x = np.argmax(x_vals)
        y_label = y_vals[idx_max_x]
        x_label = np.max(x_vals)

        shift_x = -0.25 * (ax.get_xlim()[1] - ax.get_xlim()[0])
        shift_y = 0.08 * (ax.get_ylim()[1] - ax.get_ylim()[0]) * random.choice([-1, 1])

        text_obj = ax.text(
            x_label + shift_x,
            y_label + shift_y,
            coll.get_label(),
            fontsize=l_size,
            color=coll.get_edgecolor()[0],
            fontweight="normal",
            alpha=0.85,
            ha="left",
            va="center",
        )

        placed_texts.append(text_obj)

        # Draw and get bounding box
        fig.canvas.draw()
        bbox = text_obj.get_window_extent(renderer=fig.canvas.get_renderer())

        # Convert bounding box to figure coordinates
        bbox_fig = bbox.transformed(fig.transFigure.inverted())
        ax_bbox = ax.get_position()

        # Check if outside plot area
        if (bbox_fig.x0 < ax_bbox.x0 or bbox_fig.x1 > ax_bbox.x1 or
            bbox_fig.y0 < ax_bbox.y0 or bbox_fig.y1 > ax_bbox.y1):
            fallback_to_box_legend = True
            break

        # Check for overlap with previous labels
        for prev_bbox in text_boxes:
            if bbox.overlaps(prev_bbox):
                fallback_to_box_legend = True
                break

        if fallback_to_box_legend:
            break

        text_boxes.append(bbox)

    # Fallback to normal legend
    if fallback_to_box_legend:
        for txt in placed_texts:
            txt.remove()
        handles, labels = ax.get_legend_handles_labels()
        if handles:
            ax.legend(
                handles, labels,
                loc=random.choice(['best']),
                frameon=False,
                fontsize=l_size,
                markerscale= s.adaptive_marker_scale(m_size)
            )

def handle_legend_or_labels(ax, fig, l_size, m_size, show_box_legend):
    show_box_legend
    scatters = [coll for coll in ax.collections if hasattr(coll, "get_offsets")]
    if show_box_legend and scatters:
        handles, labels = ax.get_legend_handles_labels()
        if handles:
            ax.legend(handles, labels, loc='best', frameon=False, fontsize=l_size, markerscale=s.adaptive_marker_scale(m_size))
    else:
        lt.add_scatter_labels_or_legend(ax, fig, scatters, l_size, m_size)

def format_axes_and_labels(ax, axis_names_list, all_x, all_y):
    x_scale, y_scale = m.auto_scale(all_x, all_y)
    ax.set_xscale(x_scale)
    ax.set_yscale(y_scale)
    ax.set_xlabel(axis_names_list[0])
    ax.set_ylabel(axis_names_list[1])
    return x_scale, y_scale

def format_equation(coeffs):
    # Mapear expoentes para caracteres sobrescritos (Unicode)
    superscripts = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")
    terms = []
    n = len(coeffs)
    for i, c in enumerate(coeffs):
        exp = n - i - 1
        if abs(c) < 1e-6:
            continue  # ignora coeficientes ~0
        if exp == 0:
            terms.append(f"{c:.2f}")
        elif exp == 1:
            terms.append(f"{c:.2f}x")
        else:
            exp_str = str(exp).translate(superscripts)
            terms.append(f"{c:.2f}x{exp_str}")
    eq_text = " + ".join(terms).replace("+ -", "- ")
    return eq_text

def format_equation2(params, trend_type="linear"):
    """
    Format the trend equation as a readable string with Unicode superscripts.
    """
    superscripts = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")

    if trend_type in ["linear", "quadratic", "cubic"]:
        coeffs = params["coeffs"]
        terms = []
        n = len(coeffs)
        for i, c in enumerate(coeffs):
            exp = n - i - 1
            if abs(c) < 1e-6:
                continue
            if exp == 0:
                terms.append(f"{c:.2f}")
            elif exp == 1:
                terms.append(f"{c:.2f}x")
            else:
                exp_str = str(exp).translate(superscripts)
                terms.append(f"{c:.2f}x{exp_str}")
        eq_text = " + ".join(terms).replace("+ -", "- ")
    
    elif trend_type == "log":
        a, b = params["a"], params["b"]
        eq_text = f"{a:.2f} ln(x) + {b:.2f}"
    
    elif trend_type == "spline":
        eq_text = f"Cubic spline ({len(params['x_knots'])} knots)"
    
    else:
        eq_text = "Unknown trend"
    
    return eq_text



def random_plot_letter():
    """Pick a random subplot letter label."""
    return random.choice(["A)", "B)", "C)", "D)", "E)", "F)", "a)", "b)", "c)","d)","A.", "B.", "C.", "D.", "E.", "F.", "a.", "b.", "c.","d."])


