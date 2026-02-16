import matplotlib.pyplot as plt
import numpy as np
import random

import utils.labelsandtext_utils as lt
import utils.path_utils as p
import utils.style_utils as s

import utils.math_utils as m

SEED = 5  # escolhe um número fixo
np.random.seed(SEED)
random.seed(SEED)

configs= {
    'num_images': 1820,  # total de imagens a gerar
    'width_range': (10, 15),
    'height_ratio_range': (0.6, 1.7),
    'num_series_range': (2, 10),
    'num_points_range': (5, 30),
    'marker_sizes':[80, 100, 120, 140, 160, 180, 200, 220, 240, 260],
    'letter_sizes':[14, 16, 18, 20, 22, 24],
    'max_perc_overlap': 40,
    'all_markers': ["o", "s", ",", "x", "D", "^", "v", "*", "h"],
    'all_styles': ['-', '--', '-.', ':'],
    'labels_json': "Resources/processed_real_labels.json",
    #'labels_json_atoa': "Resources/merged_catalysis.json",
    'objects_dir': "objects",
    'output_dir': "synthetic_figures_simple_w_range"
}

def generate_series_data(configs):
    all_aligned = np.random.choice([True, False]) #, p=[0.7, 0.3])
    extra_trend_line = np.random.choice([True, False], p=[0, 1])
    fill_marker = np.random.choice([True, False]) #, p=[0.8, 0.2])
    full_box_area_plot = random.choice([True, False])
    if_error_bars = np.random.choice([True, False] ) #, p=[0.15, 0.85])
    if_grid = np.random.choice([True, False], p=[0.05, 0.95])
    if_line = np.random.choice([True, False] , p=[0.0, 1])
    if_notes = np.random.choice([True, False], p=[0.1, 0.9])
    if_rectangle = np.random.choice([True, False], p=[0.0, 1])
    l_size = s.choose_font_size(configs['letter_sizes'])
    linestyle_marker_color = np.random.choice([True, False]) #, p=[0.9, 0.1])
    m_size = random.choice(configs['marker_sizes'])
    n_points_bg = int(np.random.uniform(low=configs['num_points_range'][0], high=configs['num_points_range'][1]))
    #n_points_bg = int(m.inside_log_norm(s= 0.649,loc = 2.09, scale = 4.2, low=configs['num_points_range'][0], high=configs['num_points_range'][1]))
    n_series = int(np.random.uniform(low=configs['num_series_range'][0], high=configs['num_series_range'][1]))
    #n_series = int(m.inside_norm(mean = 3.29, sd = 1.52,  low=configs['num_series_range'][0], high=configs['num_series_range'][1]))
    if_trend_line = True if n_series > 3 else np.random.choice([True, False]) #) #, p=[0.75, 0.25])
    object_addition = np.random.choice([True, False], p=[0, 1])
    plot_letters = random.choice([True, False]) 
    same_markers = np.random.choice([True, False]) #, p=[0.20, 0.8])
    same_n_pts = np.random.choice([True, False]) #, p=[0.7, 0.3])
    same_trend_line = random.choice([True, False]) #) if if_trend_line else False
    show_box_legend = np.random.choice([True, False], p=[1, 0])
    trend_type = random.choice(["linear", "quadratic", "cubic", "log", "spline"])

    plt.rcParams.update({
        "font.size": l_size,
        "axes.labelsize": l_size,
        "xtick.labelsize": l_size,
        "ytick.labelsize": l_size,
        "legend.fontsize": l_size,
        "axes.titlesize": l_size
    })

    catalysis_json = p.json_load(configs['labels_json'])
    #catalysis_json = p.json_load(configs['labels_json_atoa'])
    series_names_list, axis_names_list, x_min, x_max, y_min, y_max = lt.labels(catalysis_json, n_series=n_series)
    print( f'axis list {axis_names_list}, ranges {x_min, x_max, y_min, y_max}')
    #series_names_list, axis_names_list = lt.generate_plot_labels(catalysis_json, n_series = n_series, n_axes = 2)
    return {
        "all_aligned": all_aligned,
        "axis_names_list": axis_names_list,
        "extra_trend_line": extra_trend_line,
        "fill_marker": fill_marker,
        "full_box_area_plot": full_box_area_plot,
        "if_error_bars": if_error_bars,
        "if_grid": if_grid,
        "if_line": if_line,
        "if_notes": if_notes,
        "if_rectangle": if_rectangle,
        "if_trend_line": if_trend_line,
        "l_size": l_size,
        "linestyle_marker_color": linestyle_marker_color,
        "m_size": m_size,
        "n_points_bg": n_points_bg,
        "n_series": n_series,
        "object_addition": object_addition,
        "plot_letters": plot_letters,
        "same_markers": same_markers,
        "same_n_pts": same_n_pts,
        "same_trend_line": same_trend_line,
        "series_names_list": series_names_list,
        "show_box_legend": show_box_legend,
        "trend_type": trend_type,
        "x_min": x_min,
        "x_max": x_max,
        "y_min": y_min,
        "y_max": y_max,

    }
