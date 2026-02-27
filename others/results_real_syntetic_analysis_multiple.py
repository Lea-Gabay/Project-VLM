import os
import json
import re
import argparse
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


# STYLE


sns.set_theme(style="whitegrid", context="talk", font_scale=1.0)

plt.rcParams.update({
    "axes.edgecolor": "black",
    "axes.linewidth": 0.6,
    "grid.linestyle": "--",
    "grid.alpha": 0.4,
    "legend.frameon": True,
    "legend.edgecolor": "black",
    "axes.titleweight": "bold",
})


# UTILITIES


def safe_filename(name):
    return re.sub(r'[<>:"/\\|?*\s]+', "_", str(name))


def load_datasets(files, names):
    datasets = []
    for f, name in zip(files, names):
        with open(f, "r", encoding="utf-8") as jf:
            data = json.load(jf)
        datasets.append({"name": name, "data": data})
    return datasets


def build_long_dataframe(datasets):
    sections = ["series", "axis", "points", "overall_points"]
    rows = []

    for ds in datasets:
        for image_name, metrics in ds["data"].items():
            for section in sections:
                if section in metrics:
                    for metric, value in metrics[section].items():
                        rows.append({
                            "Dataset": ds["name"],
                            "Section": section,
                            "Metric": metric,
                            "Value": value
                        })

    return pd.DataFrame(rows)

# HISTOGRAMS


def plot_histograms(df, output_folder, colors, bins=20):
    os.makedirs(output_folder, exist_ok=True)

    for (section, metric), group in df.groupby(["Section", "Metric"]):

        plt.figure(figsize=(7, 5))

        for dataset in group["Dataset"].unique():
            subset = group[group["Dataset"] == dataset]["Value"]
            sns.histplot(
                subset,
                bins=bins,
                kde=True,
                stat="density",
                alpha=0.5,
                label=dataset
            )

        plt.title(f"{section} → {metric}")
        plt.xlabel(metric)
        plt.ylabel("Density")
        plt.legend()
        plt.tight_layout()

        filename = f"hist_{safe_filename(section)}_{safe_filename(metric)}.png"
        plt.savefig(os.path.join(output_folder, filename), dpi=200)
        plt.close()

# TRUE BOXPLOTS (RAW DATA)


def plot_true_boxplots(df, output_folder, colors):
    os.makedirs(output_folder, exist_ok=True)

    for (section, metric), group in df.groupby(["Section", "Metric"]):

        plt.figure(figsize=(10, 6))

        sns.boxplot(
            x="Dataset",
            y="Value",
            hue="Dataset",          # Fix seaborn warning
            data=group,
            palette=colors,
            legend=False
        )

        sns.stripplot(
            x="Dataset",
            y="Value",
            data=group,
            color="black",
            size=3,
            jitter=True,
            alpha=0.5
        )

        plt.xticks(rotation=45, ha="right")
        plt.title(f"Boxplot - {section} → {metric}")
        plt.tight_layout()

        filename = f"box_{safe_filename(section)}_{safe_filename(metric)}.png"
        plt.savefig(os.path.join(output_folder, filename), dpi=200)
        plt.close()


# SUMMARY STATISTICS

def compute_summary(df):
    summary = (
        df.groupby(["Section", "Metric", "Dataset"])["Value"]
        .agg(["count", "mean", "std", "median"])
        .reset_index()
    )
    return summary


def save_summary_excel(summary_df, output_folder):
    os.makedirs(output_folder, exist_ok=True)
    path = os.path.join(output_folder, "comparison_summary.xlsx")
    summary_df.to_excel(path, index=False)
    print(f"Summary saved to: {path}")


# MAIN PIPELINE


def run_analysis(files, names, colors, output_folder, bins):

    if not (len(files) == len(names)):
        raise ValueError("files and names must have same length")

    datasets = load_datasets(files, names)

    df = build_long_dataframe(datasets)

    print("Loaded data shape:", df.shape)

    # Plots
    plot_histograms(df, os.path.join(output_folder, "histograms"), colors, bins)
    plot_true_boxplots(df, os.path.join(output_folder, "boxplots"), colors)

    # Summary
    summary_df = compute_summary(df)
    save_summary_excel(summary_df, output_folder)

    print(f"\nAll results saved in: {os.path.abspath(output_folder)}")

    return df, summary_df

def main():
    parser = argparse.ArgumentParser(description="Compare multiple JSON metric files.")

    parser.add_argument("--files", nargs="+", required=True)
    parser.add_argument("--names", nargs="+", required=True)
    parser.add_argument("--colors", nargs="+", required=True)
    parser.add_argument("--output", default="Results_plots_clean")
    parser.add_argument("--bins", type=int, default=20)

    args = parser.parse_args()

    run_analysis(
        files=args.files,
        names=args.names,
        colors=args.colors,
        output_folder=args.output,
        bins=args.bins
    )


if __name__ == "__main__":
    main()


