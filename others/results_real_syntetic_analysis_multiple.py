import json
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid", context="talk", font_scale=1.0)
shared_palette = sns.color_palette("pastel")

plt.rcParams.update({
    "axes.edgecolor": "black",
    "axes.linewidth": 0.5,
    "grid.color": "#e5e5e5",
    "grid.linestyle": "--",
    "legend.frameon": True,
    "legend.facecolor": "white",
    "legend.edgecolor": "black",
    "axes.titleweight": "bold",
    "axes.titlesize": 11,
    "axes.labelsize": 11,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
})


def compare_multiple_json_metrics(
    files,
    names,
    colors=None,
    output_folder="plots_results",
    bins=20
):
    """
    Compara métricas automaticamente entre múltiplos JSONs,
    gera histogramas sobrepostos e resumo estatístico.

    Parameters
    ----------
    files : list of str
        Lista de caminhos para os JSONs
    names : list of str
        Nomes correspondentes para legendas
    colors : list of str (opcional)
        Cores correspondentes. Se None, usa palette pastel
    output_folder : str
        Pasta para salvar gráficos e Excel
    bins : int
        Número de bins para histogramas
    """
    if not (len(files) == len(names)):
        raise ValueError("lists 'files' and 'names' must have same length")

    if colors is None:
        colors = shared_palette[:len(files)]
    elif len(colors) != len(files):
        raise ValueError("Length of colors must match number of files")

    # --- Criar pasta de saída ---
    os.makedirs(output_folder, exist_ok=True)

    # --- Ler JSONs ---
    datasets = []
    for f, name, color in zip(files, names, colors):
        with open(f, 'r', encoding='utf-8') as jf:
            data = json.load(jf)
        datasets.append({'name': name, 'color': color, 'data': data})

    summary_rows = []
    sections = ["series", "axis", "points", "overall_points"]

    for section in sections:
        # Descobrir todas as métricas
        all_metrics = set()
        for ds in datasets:
            for d in ds['data'].values():
                if section in d:
                    all_metrics.update(d[section].keys())

        for metric in all_metrics:
            metric_values = {}
            for ds in datasets:
                vals = []
                for entry in ds['data'].values():
                    if section in entry and metric in entry[section]:
                        vals.append(entry[section][metric])
                if vals:
                    metric_values[ds['name']] = np.array(vals)
            if not metric_values:
                continue  # ignorar métricas ausentes

            # --- Plot sobreposto ---
            plt.figure(figsize=(7,5))
            for ds in datasets:
                vals = metric_values.get(ds['name'])
                if vals is not None:
                    sns.histplot(vals, bins=bins, kde=True, stat='density',
                                 color=ds['color'], label=ds['name'],
                                 alpha=0.5, edgecolor="black")
            plt.title(f"{section} → {metric}", weight='bold')
            plt.xlabel(metric)
            plt.ylabel("Density")
            plt.legend()
            plt.tight_layout()

            safe_name = f"{section}_{metric.replace(' ', '_').replace('/', '-')}.png"
            plt.savefig(os.path.join(output_folder, safe_name), dpi=150)
            plt.close()

            # --- Estatísticas ---
            row = {"Section": section, "Metric": metric}
            for name, vals in metric_values.items():
                row[f"{name} (n)"] = len(vals)
                row[f"{name} Média"] = np.mean(vals)
                row[f"{name} Desvio"] = np.std(vals)
                row[f"{name} Mediana"] = np.median(vals)
            summary_rows.append(row)

    # --- DataFrame e Excel ---
    summary_df = pd.DataFrame(summary_rows)
    excel_path = os.path.join(output_folder, "comparison_summary.xlsx")
    summary_df.to_excel(excel_path, index=False)

    print(f"/nGráficos e resumo guardados em: {output_folder}")
    print(f"Resumo estatístico salvo em: {excel_path}")

    return summary_df


files = [
    r"C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/dataset2.0/data/results_eval/real_data_test_p_aligned_label-0.85_series-0.85_distance-0.05_per_image_metrics.json",
    r"C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/dataset2.0/Comparasion/real_data_w_adapter_test_syn_43_label-0.85_series-0.85_distance-0.1_per_image_metrics.json",
    r"C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/dataset2.0/Comparasion/real_data_w_adapter_test_syn_42_label-0.85_series-0.85_distance-0.1_per_image_metrics.json",
    r"C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/dataset2.0/Comparasion/real_data_w_adapter_test_syn_41_label-0.85_series-0.85_distance-0.1_per_image_metrics.json",
    r"C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/dataset2.0/Comparasion/real_data_w_adapter_test_syn_40_label-0.85_series-0.85_distance-0.1_per_image_metrics.json",
    r"C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/dataset2.0/Comparasion/real_data_w_adapter_test_syn_39_label-0.85_series-0.85_distance-0.1_per_image_metrics.json",
    r"C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/dataset2.0/Comparasion/real_data_w_adapter_test_syn_38_label-0.85_series-0.85_distance-0.1_per_image_metrics.json",
    r"C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/dataset2.0/Comparasion/real_data_w_adapter_test_syn_9_label-0.85_series-0.85_distance-0.1_per_image_metrics.json"
]

names = ["Literature-based dataset","Synthetic Dataset (simple w/ range)", "Synthetic Dataset(simple)", "Synthetic Dataset (pos LoRA)", "Synthetic Dataset (pre LoRA)", "Synthetic Dataset (w/some level of randomness)", "Synthetic Dataset(Completely random)","Synthetic Dataset( 1st dataset)",     ]
colors = [
    "#1b9e77",   
    "#a97eb1",
    "#8fd49e",
    "#e2728e",
    "#dd78ac", 
    "#71b8c5",  
    "#e98f4b",  # Synthetic Points - burnt orange
    "#b3aa70"
]
summary = compare_multiple_json_metrics(
    files=files,
    names=names,
    colors=colors,
    output_folder="Results_plots_multi_ARTICLE",
    bins=20
)

summary.head()


# --- After your existing code ---
# Create additional plots: Boxplots, Line plots, Heatmap
def additional_analysis(summary_df, output_folder="Results_plots_multi_ARTICLE"):
    sections = summary_df["Section"].unique()
    metrics = summary_df["Metric"].unique()
    
    # --- Box plots ---
    for section in sections:
        for metric in metrics:
            df_plot = summary_df[(summary_df["Section"] == section) & (summary_df["Metric"] == metric)]
            if df_plot.empty:
                continue
            # Reformat for seaborn
            data_long = pd.melt(
                df_plot,
                id_vars=["Section", "Metric"],
                value_vars=[col for col in df_plot.columns if "(n)" not in col and "Média" in col],
                var_name="Dataset",
                value_name="Value"
            )
            # Clean dataset names
            data_long["Dataset"] = data_long["Dataset"].str.replace(" Média", "")
            
            plt.figure(figsize=(8,5))
            sns.boxplot(x="Dataset", y="Value", data=data_long, palette=colors)
            sns.stripplot(x="Dataset", y="Value", data=data_long, color='black', size=4, jitter=True)
            plt.title(f"Boxplot - {section} → {metric}")
            plt.ylabel(metric)
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.savefig(os.path.join(output_folder, f"boxplot_{section}_{metric}.png"), dpi=150)
            plt.close()
    
    # --- Line plots of mean values across datasets ---
    for section in sections:
        df_section = summary_df[summary_df["Section"] == section]
        if df_section.empty:
            continue
        plt.figure(figsize=(8,5))
        for metric in metrics:
            df_metric = df_section[df_section["Metric"] == metric]
            values = [df_metric[f"{name} Média"].values[0] if f"{name} Média" in df_metric else np.nan for name in names]
            plt.plot(names, values, marker='o', label=metric)
        plt.title(f"Trends across datasets - {section}")
        plt.ylabel("Mean value")
        plt.xticks(rotation=45)
        plt.legend()
        plt.tight_layout()
        plt.savefig(os.path.join(output_folder, f"lineplot_trends_{section}.png"), dpi=150)
        plt.close()
    
    # --- Heatmap of mean values ---
    heatmap_data = pd.DataFrame(index=sections, columns=names)
    for section in sections:
        df_section = summary_df[summary_df["Section"] == section]
        for name in names:
            val = df_section[f"{name} Média"].values[0] if f"{name} Média" in df_section else np.nan
            heatmap_data.loc[section, name] = val
    plt.figure(figsize=(10,5))
    sns.heatmap(heatmap_data.astype(float), annot=True, fmt=".2f", cmap="YlGnBu", cbar_kws={'label': 'Mean value'})
    plt.title("Heatmap of Mean Values per Section / Dataset")
    plt.tight_layout()
    plt.savefig(os.path.join(output_folder, "heatmap_mean_values.png"), dpi=150)
    plt.close()


import os
import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid", context="talk", font_scale=1.0)
plt.rcParams.update({"axes.titleweight": "bold"})

def true_boxplots_from_json(files, names, colors=None, output_folder="Results_plots_multi_ARTICLE_box_plot"):
    os.makedirs(output_folder, exist_ok=True)
    if colors is None:
        colors = sns.color_palette("pastel")[:len(files)]

    sections = ["series", "axis", "points", "overall_points"]
    all_data = []

    # --- Load all data ---
    for f, name, color in zip(files, names, colors):
        with open(f, 'r', encoding='utf-8') as jf:
            data = json.load(jf)
        for image_name, metrics in data.items():
            for section in sections:
                if section in metrics:
                    for metric_name, metric_value in metrics[section].items():
                        all_data.append({
                            "Dataset": name,
                            "Section": section,
                            "Metric": metric_name,
                            "Value": metric_value,
                            "Color": color
                        })

    df_all = pd.DataFrame(all_data)

        # --- Create true boxplots ---
    for section in sections:
        df_section = df_all[df_all["Section"] == section]
        metrics = df_section["Metric"].unique()

        for metric in metrics:
            df_metric = df_section[df_section["Metric"] == metric]

            plt.figure(figsize=(10,6))

            sns.boxplot(
                x="Dataset",
                y="Value",
                data=df_metric,
                palette=colors
            )

            sns.stripplot(
                x="Dataset",
                y="Value",
                data=df_metric,
                color="black",
                size=3,
                jitter=True,
                alpha=0.5
            )

            plt.xticks(rotation=45, ha='right')
            plt.title(f"Box plot of {metric} - {section}")
            plt.ylabel(metric)
            plt.tight_layout()
            plt.savefig(os.path.join(output_folder, f"true_boxplot_{section}_{metric}.png"), dpi=150)
            plt.close()


additional_analysis(summary, output_folder="Results_plots_multi_ARTICLE_box_plot")

