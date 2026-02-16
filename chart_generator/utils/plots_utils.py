import matplotlib.pyplot as plt
import numpy as np

import os
import random
from PIL import Image


import utils.configurations as c
import utils.labelsandtext_utils as lt
import utils.math_utils as m
import utils.objects_utils as o
import utils.path_utils as p
import utils.style_utils as s
import utils.verification_utils as v

SEED = 5  
np.random.seed(SEED)
random.seed(SEED)


#def plot_single_series(ax, serie_name, n_points_bg, configs, n_series, s_idx, same_markers,series_names_list, m_size, if_trend_line, same_trend_line, linestyle_marker_color, if_notes, color_mode, if_error_bars, used_markers, l_size, trend_type, x2, fill_marker, x_values, same_n_pts, y_min, y_max, x_min):
def plot_single_series(ax, serie_name, n_points_bg, configs, n_series, s_idx, same_markers,series_names_list, m_size, if_trend_line, same_trend_line, linestyle_marker_color, if_notes, color_mode, if_error_bars, used_markers, l_size, trend_type, fill_marker, same_n_pts, x_min, x_max, y_min, y_max):   
    if s_idx == 0:
        n_points = n_points_bg
    else:
        if same_n_pts:
            n_points = n_points_bg

        else:
            pct = random.uniform(0.75, 1.0)
            n_points = int(n_points_bg * pct)

    order = m.order()
    x, y, params = m.generate_trend_points_rescaled(n_points = n_points, order = order, x_range = (x_min, x_max), y_range = (y_min, y_max),  noise_level = 0)
    #x, y, params = m.generate_trend_points(n_points= n_points, order= order, x_range=(x_min, x_max), noise_level=5, outlier_prob=0.1)
    #x, y, params = m.generate_trend_points3(n_points = n_points, x2 = x2, x_values = x_values, trend_type = trend_type)
    #x, y, params = m.generate_trend_points2(n_points = n_points, x2 = x2, x_min = x_min, x_values = x_values, trend_type = trend_type, y_min= y_min, y_max=y_max)

    color = s.random_color(color_mode)
    marker_color = color if random.choice([True, False]) else s.random_color(color_mode)

    marker = s.choose_marker(all_markers = configs['all_markers'], used_markers = used_markers, color_mode = color_mode, same_markers= same_markers, marker_style="o")
    
    if n_series > 1:
            if n_series > 1:
                label = series_names_list[s_idx % len(series_names_list)]

    else:
        label = None

    # Scatter
    if marker in {'x', '+', ','}:
        ax.scatter(
            x, y, 
            s = m_size, 
            c =[marker_color]*n_points, 
            marker = marker, 
            label = label,
            linewidths=1.2)
    else:
        face = 'white' if fill_marker else marker_color
        ax.scatter(
            x, y, 
            s = m_size, 
            facecolor=face, 
            edgecolors=marker_color, 
            marker=marker, 
            label = label,
            linewidths=1.2)

    # Error bars
    if if_error_bars:
        lower, upper = m.generate_error_bars_percent(y)
        ax.errorbar(x, y, yerr=[lower, upper], fmt='none', ecolor=marker_color, alpha=0.6, linestyle='-', capsize=5)

    #Trend Line
    if if_trend_line and not same_trend_line:
        linestyle = s.choose_linestyle(configs['all_styles'])
        if linestyle_marker_color:
            coeffs_line = o.add_trend_line(ax, x, params, marker_color, linestyle)
            #coeffs_line = o.add_trend_line2(ax, x, params, trend_type, marker_color, linestyle)
        else:
            coeffs_line = o.add_trend_line(ax, x, params, color, linestyle)
            #coeffs_line = o.add_trend_line2(ax, x, params, trend_type, color, linestyle)
        #if if_notes:
            #eq_text = lt.format_equation2(params, trend_type)
            #eq_text = lt.format_equation(params)
            #ax.annotate(eq_text, xy=(0.05, 0.9 - 0.05*s_idx), xycoords='axes fraction', color=color, fontsize= l_size)

    return {
        "color": marker_color,
        "marker": marker,
        "name": serie_name,
        "n_points": n_points,
        "x": x,
        "y": y,
    }

def generate_scatter_images(configs):
    saved_images = 0
    attempt = 0
    points_data = {}
    params_data = {}

    while saved_images < configs['num_images']:
        attempt += 1
        print(f"\nTentativa {attempt} (imagens boas: {saved_images}/{configs['num_images']})")

        fig, ax, width, height = s.fig_size(configs)

        series_settings = c.generate_series_data(configs)

        color_mode = np.random.choice(["color", "bw", "gray"]) #, p=[0.75, 0.125, 0.125])

        series_names_list = series_settings['series_names_list']
        axis_names_list = series_settings['axis_names_list']
        n_series = series_settings['n_series']
        x_min = series_settings['x_min']
        x_max = series_settings['x_max']
        y_min = series_settings['y_min']
        y_max = series_settings['y_max']

        #Trend Line
        if_trend_line = series_settings['if_trend_line']
        same_trend_line = series_settings['same_trend_line']
        show_box_legend = series_settings['show_box_legend']

        n_points_bg = series_settings['n_points_bg']
        trend_type = series_settings['trend_type']
        same_n_pts = series_settings['same_n_pts']
        x2= None
        x_values = None
        all_aligned = series_settings['all_aligned']
        print(all_aligned)
        if all_aligned:
            x= np.random.uniform(1, 100)
            x_values = np.random.uniform(0, x, n_points_bg)
            #x_values = np.random.uniform(x_min, x_max, n_points_bg)
        else:
            x2= np.random.uniform(1, 100)
            #x2= np.random.uniform(x_min + (x_min + x_max) * 3/2, x_max)


        #markers
        fill_marker = series_settings['fill_marker']
        same_markers = series_settings['same_markers']
        if n_series > 9:
            same_markers = False

        m_size = series_settings['m_size']

        linestyle_marker_color = series_settings['linestyle_marker_color']

        l_size = series_settings['l_size']

        if_error_bars = series_settings ['if_error_bars']
        
        full_box_area_plot = series_settings['full_box_area_plot']
        s.fullboxareaplot (full_box_area_plot, ax) #falta

        if_grid = series_settings['if_grid']
        s.grid(if_grid, ax)

        if_notes = series_settings['if_notes']
        plot_letters = series_settings['plot_letters']
        o.if_plot_letters(plot_letters, l_size, ax)

        o.if_rectangle(series_settings['if_rectangle'], ax)
        
        o.if_line(series_settings['if_line'], ax)

        all_x, all_y = [], []
        
        image_name = f"scatter_{saved_images+1}.png"
        output_path = os.path.join(configs['output_dir'], image_name)
        
        points_data[image_name] = {}
        
        series_info = {}

        used_markers = set()

        for s_idx, serie_name in enumerate(series_names_list):
            #serie_result = plot_single_series(ax, serie_name, n_points_bg, configs, n_series, s_idx, same_markers,series_names_list, m_size, if_trend_line, same_trend_line, linestyle_marker_color, if_notes, color_mode, if_error_bars, used_markers, l_size, trend_type, x2, fill_marker, x_values, same_n_pts, y_min, y_max, x_min)
            serie_result = plot_single_series(ax, serie_name, n_points_bg, configs, n_series, s_idx, same_markers,series_names_list, m_size, if_trend_line, same_trend_line, linestyle_marker_color, if_notes, color_mode, if_error_bars, used_markers, l_size, trend_type, fill_marker, same_n_pts, x_min, x_max, y_min, y_max)
            all_x.extend(serie_result["x"])
            all_y.extend(serie_result["y"])
            
            if n_series == 1:
                series_info["only 1 Serie"] = {
                    "n_points": serie_result["n_points"],
                    "marker": serie_result["marker"],
                    "color": s.color(serie_result["color"]),
                    #"order": serie_result["order"]
                }
            else:
                series_info[serie_name] = {
                    "n_points": serie_result["n_points"],
                    "marker": serie_result["marker"],
                    "color": s.color(serie_result["color"]),
                    #"order": serie_result["order"]
                }

            if n_series == 1:
                points_data[image_name][str(axis_names_list[1])] = {
                    str(axis_names_list[0]): [float(v) for v in serie_result["x"]],
                    str(axis_names_list[1]): [float(v) for v in serie_result["y"]],
                }
            else:
                points_data[image_name][str(serie_name)] = {
                    str(axis_names_list[0]): [float(v) for v in serie_result["x"]],
                    str(axis_names_list[1]): [float(v) for v in serie_result["y"]],
                }
            

        extra_trend_line = series_settings ['extra_trend_line']
        if extra_trend_line ==True and (trend_type != "log" or trend_type != "spline"):
            n_points = 20
            order=m.order()
            x, y, _ = m.generate_trend_points(n_points, order = order, x_range=(1,100))
            linestyle = s.choose_linestyle (None)
            coeffs_line = o.add_trend_line_extra(
                ax=ax,
                x=x,
                y=y,
                order= order,
                color=s.random_color(color_mode),
                linestyle=linestyle,
                labels_json = configs['labels_json_atoa'],
                l_size=l_size,
                m_size=m_size
            )
        
        ax.set_xlabel(axis_names_list[0])
        ax.set_ylabel(axis_names_list[1])
        #x_scale, y_scale = lt.format_axes_and_labels(ax, axis_names_list, all_x, all_y)

        lt.handle_legend_or_labels(ax, fig, l_size, m_size, show_box_legend)

        percent_overlap = m.overlap_calc(ax, eps_overlap=0.02)
        if percent_overlap > configs['max_perc_overlap']:
            plt.close(fig)
            print (f'Too much overlaping {percent_overlap}! and the maximum was {configs["max_perc_overlap"]}!')
            continue

        p.ensure_dir(configs['output_dir'])

        fig.canvas.draw()
        ok_texts = v.verify_text_overlap(fig, ax)
        if not ok_texts:
            plt.close(fig)
            continue
        
        object = False
        imagem_add = o.object_choice(pasta=configs["objects_dir"])
        if series_settings['object_addition'] and not if_grid:
            success = v.find_largest_white_rect_and_paste(
                fig, ax,
                imagem_add,
                white_threshold=240,
                debug=False,
                output_path=output_path
            )
            object = True
            if not success:
                plt.tight_layout()
                plt.savefig(output_path.replace(".png", ".tiff"), dpi=150, format='tiff')
                object = False
        else:
            plt.tight_layout()
            plt.savefig(output_path.replace(".png", ".tiff"), dpi=150, format='tiff')
        print(object)

        plt.close(fig)


        saved_images += 1
        params_data[image_name] = {
            "all_aligned": all_aligned,
            "color_mode": color_mode,
            "extra_trend_line": extra_trend_line,
            "full_box_area_plot": full_box_area_plot,
            "d_height": height,
            "d_width": width,
            "if_error_bars": if_error_bars,
            "if_notes": if_notes,
            "if_trend_line": if_trend_line,
            "letter_size": l_size,
            "linestyle_marker_color": linestyle_marker_color,
            "marker_size": m_size,
            "n_points_bg": n_points_bg,
            "n_series": n_series,
            "object": object,
            "percent_overlap": percent_overlap,
            "plot_letters": plot_letters,
            "same_markers": same_markers,
            "same_trend_line": same_trend_line,
            "same_n_pts": same_n_pts,
            "series_info": series_info,
            "show_box_legend": show_box_legend,
            "total_points": len(all_y),
            "trend_type":trend_type,
            "x_scale": 'not_identified',
            "y_scale": 'not identified',
            #"x_scale": x_scale,
            #"y_scale": y_scale,
        }

        print(f"Image {saved_images}/{configs['num_images']} generated → {output_path}")

    p.save_json_outputs(configs['output_dir'], points_data, params_data)
    return points_data, params_data




