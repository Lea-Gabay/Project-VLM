import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import textwrap
from pathlib import Path
import re

# Plot style
sns.set_theme(style="whitegrid", context="talk", font_scale=1.0)
plt.rcParams.update({
    "axes.edgecolor": "black",
    "axes.linewidth": 1.0,
    "grid.color": "#e5e5e5",
    "grid.linestyle": "--",
    "legend.frameon": True,
    "legend.facecolor": "white",
    "legend.edgecolor": "black",
    "axes.titleweight": "bold",
    "axes.titlesize": 14,
    "axes.labelsize": 12,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 8,
})


def safe_filename(name):
    """Clean unsafe characters from filenames."""
    return re.sub(r'[///:"*?<>|]+', '_', str(name))

def wrap_label(label, width=10):
    """Wrap long tick labels."""
    if isinstance(label, str) and len(label) > width:
        return "\n".join(textwrap.wrap(label, width))
    return label

def plot_overlapping_histograms(datasets, column, output_folder, bins=30):
    plt.figure(figsize=(10, 4))
    for df, name, color in datasets:
        sns.histplot(
            df[column],
            bins=bins,
            kde=False,
            color=color,
            label=name,
            stat="density",
            element="step",
            fill=False,
            linewidth=1.5,
        )
    #plt.title(f"Distribution of {column}", weight="bold")
    plt.xlabel(column)
    plt.ylabel("Density")
    plt.legend(
    loc="center left",
    bbox_to_anchor=(1.02, 0.5),
    borderaxespad=0)
    #plt.legend()
    plt.tight_layout()
    plt.savefig(output_folder / f"{safe_filename(column)}_histogram.png", dpi=300)
    plt.close()

def plot_overlapping_percent(datasets, column, output_folder):
    combined = []
    for df, name, _ in datasets:
        tmp = df.copy()
        tmp["Dataset"] = name
        combined.append(tmp)
    combined = pd.concat(combined)

    perc_data = (
        combined.groupby(["Dataset", column])
        .size()
        .reset_index(name="count")
    )
    total_per_dataset = perc_data.groupby("Dataset")["count"].transform("sum")
    perc_data["percent"] = 100 * perc_data["count"] / total_per_dataset
    perc_data[column] = perc_data[column].apply(wrap_label)

    plt.figure(figsize=(10, 4))
    sns.barplot(
        data=perc_data,
        x=column,
        y="percent",
        hue="Dataset",
        hue_order=[n for _, n, _ in datasets],   # <- FIXA A ORDEM
        palette=[c for _, _, c in datasets],
        edgecolor="black",
        linewidth=1.2,
    )

    #plt.title(f"{column} Percentage Comparison", weight="bold")
    plt.xlabel(column)
    plt.ylabel("Percentage (%)")
    plt.legend(
    loc="center left",
    bbox_to_anchor=(1.02, 0.5),
    borderaxespad=0)
    plt.ylim(0, 100)
    plt.tight_layout()
    plt.savefig(output_folder / f"{safe_filename(column)}_percentage.png", dpi=300)
    plt.close()


def process_multiple_datasets(files, names, colors, output_folder="characterization_plots_multi_article"):
    """Compare multiple datasets (real/synthetic variants, etc.)."""
    if not (len(files) == len(names) == len(colors)):
        raise ValueError("files, names, and colors lists must be the same length.")

    base_out = Path(output_folder)
    base_out.mkdir(exist_ok=True)

    # Load all data
    datasets = [(pd.read_json(f), n, c) for f, n, c in zip(files, names, colors)]

    # Find common columns across all datasets
    numeric_cols = set(datasets[0][0].select_dtypes(include=["int64", "float64"]).columns)
    categorical_cols = set(datasets[0][0].select_dtypes(include=["object", "category", "bool"]).columns)
    for df, _, _ in datasets[1:]:
        numeric_cols &= set(df.select_dtypes(include=["int64", "float64"]).columns)
        categorical_cols &= set(df.select_dtypes(include=["object", "category", "bool"]).columns)
    numeric_cols, categorical_cols = list(numeric_cols), list(categorical_cols)

    print(f"Common numeric columns: {numeric_cols}")
    print(f"Common categorical columns: {categorical_cols}")

    # Create output folder
    base_out.mkdir(parents=True, exist_ok=True)

    # Plot numeric columns
    for col in numeric_cols:
        main_df = datasets[0][0]
        bins = range(int(main_df[col].min()), int(main_df[col].max()) + 2) if main_df[col].nunique() < 20 else 30
        plot_overlapping_histograms(datasets, col, base_out, bins)

    # Plot categorical columns
    for col in categorical_cols:
        plot_overlapping_percent(datasets, col, base_out)

    print(f"All plots saved in: {base_out.resolve()}")

# --- Example usage ---
if __name__ == "__main__":
    files = [
        r"C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/Criação de um dataset real/images_data_2.json",
        r"C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/dataset2.0/data/characterization/synthetic_figures_lora_test_1_original.json",
        r"C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/dataset2.0/data/characterization/synthetic_figures_atoa_total.json",
        r"C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/dataset2.0/data/characterization/synthetic_figures_lora_test_random.json",
        r"C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/dataset2.0/data/characterization/synthetic_figures_sem_lora.json",
        r"C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/dataset2.0/data/characterization/synthetic_figures_w_lora.json",
        r"C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/dataset2.0/data/characterization/synthetic_figures_simple.json",
        r"C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/dataset2.0/data/characterization/synthetic_figures_simple_w_range.json",
        # add more JSONs if needed
    ]
    names = ["Literature-based dataset", "Synthetic Dataset (1st dataset)", "Synthetic Dataset(Completely random)", "Synthetic Dataset (w/some level of randomness)", "Synthetic Dataset (pre LoRA)", "Synthetic Dataset (pos LoRA)", "Synthetic Dataset (simple)", "Synthetic Dataset (simple w/range)" ]
    colors = [
    "#4c4e3e",  # Real Dataset - strong green (stands out)
     # Synthetic Points - burnt orange
    "#9c9c9c",  # Synthetic Label - purple
    "#a3cc7a", 
    "#63976e",   # Synthetic Ratios - pink
    "#FFB9F6",  # Real Dataset - strong green (stands out)
    "#bb5bb3",  # Synthetic Points - burnt orange
    "#8cc2f5",  # Synthetic Label - purple
    "#4a80be"   # Synthetic Ratios - pink
]  # greenish, orange pastel

    process_multiple_datasets(files, names, colors)


