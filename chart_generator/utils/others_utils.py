import json
import os

import utils.path_utils as p
        

def process_labels(json_data):
    # Se o JSON for lista, combina tudo num único dicionário
    if isinstance(json_data, list):
        combined = {}
        for item in json_data:
            if isinstance(item, dict):
                combined.update(item)
        json_data = combined

    output = []

    for image_name, image_content in json_data.items():
        series_names = []
        axes_names = None  # mesma para todas as séries
        all_x = []
        all_y = []

        # percorre cada série da imagem
        for series_name, series_content in image_content.items():
            keys = list(series_content.keys())
            if len(keys) < 2:
                continue

            x_name, y_name = keys[0], keys[1]
            x_values = series_content[x_name]
            y_values = series_content[y_name]

            # guarda só uma vez o nome dos eixos
            if axes_names is None:
                axes_names = [x_name, y_name]

            series_names.append(series_name)
            all_x.extend(x_values)
            all_y.extend(y_values)

        if not series_names or axes_names is None:
            continue

        x_min, x_max = min(all_x), max(all_x)
        y_min, y_max = min(all_y), max(all_y)

        output.append({
            "image": image_name,
            "series": series_names,  # todas as curvas no mesmo gráfico
            "axes": axes_names,      # um só par de eixos
            "x_min": x_min,
            "x_max": x_max,
            "y_min": y_min,
            "y_max": y_max
        })

    return output


def main():


    input_path = "C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/dataset2.0/real_data_ref_aligned.json"
    data = p.json_load(input_path)
    
    processed = process_labels(data)

    output_path = "processed_labels.json"
    p.save_json(processed, output_path)

    print(f"Processamento concluído! Resultado guardado em '{output_path}'.")


if __name__ == "__main__":
    main()

