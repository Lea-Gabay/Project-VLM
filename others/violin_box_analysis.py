import os
import json
import argparse
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from scipy.stats import kruskal, wilcoxon
from itertools import combinations


sns.set_theme(
    style="whitegrid",
    context="paper",
    font_scale=2
)

plt.rcParams.update({
    "axes.edgecolor": "black",
    "axes.linewidth": 0.8,
    "grid.linestyle": "--",
    "grid.alpha": 0.4,
    "legend.frameon": True,
    "legend.edgecolor": "black",
    "axes.titleweight": "bold",
})

SECTION_RENAME = {
    "series": "Series",
    "axis": "Axis",
    "points": "Points",
    "overall_points": "Overall Points"
}


def advanced_distribution_analysis(files, names, colors, output_folder):
    os.makedirs(output_folder, exist_ok=True)

    if not (len(files) == len(names) == len(colors)):
        raise ValueError("files, names, and colors must have the same length.")

    palette = dict(zip(names, colors))
    sections = list(SECTION_RENAME.keys())
    all_rows = []

    # Load Data

    for file, name in zip(files, names):
        with open(file, "r", encoding="utf-8") as jf:
            data = json.load(jf)

        for _, metrics in data.items():
            for section in sections:
                if section in metrics:
                    for metric, value in metrics[section].items():
                        all_rows.append({
                            "Dataset": name,
                            "Section": SECTION_RENAME.get(section, section),
                            "Metric": metric,
                            "Value": value
                        })

    df = pd.DataFrame(all_rows)
    stats_results = []

    # Plot + Statistical Analysis
    
    for section in sections:
        section_label = SECTION_RENAME[section]
        df_section = df[df["Section"] == section_label]

        for metric in df_section["Metric"].unique():
            df_metric = df_section[df_section["Metric"] == metric]

            plt.figure(figsize=(14, 10))

            ax = sns.violinplot(
                data=df_metric,
                y="Dataset",
                x="Value",
                palette=palette,
                inner=None,
                cut=0,
                linewidth=2,
                orient="h"
            )

            for coll in ax.collections:
                coll.set_alpha(0.4)

            sns.boxplot(
                data=df_metric,
                y="Dataset",
                x="Value",
                palette=palette,
                width=0.15,
                showcaps=True,
                boxprops={"facecolor": "none", "linewidth": 2},
                whiskerprops={"linewidth": 2},
                medianprops={"linewidth": 2, "color": "black"},
                showfliers=False,
                orient="h"
            )

            sns.stripplot(
                data=df_metric,
                y="Dataset",
                x="Value",
                color="black",
                size=3,
                jitter=True,
                alpha=0.65,
                orient="h"
            )

            plt.xlim(0, 1.0)
            plt.xlabel(f"{metric} ({section_label})")
            plt.tight_layout()

            filename = f"violin_box_{section}_{metric.replace(' ', '_')}.png"
            plt.savefig(os.path.join(output_folder, filename), dpi=300)
            plt.close()

            grouped = {
                name: df_metric[df_metric["Dataset"] == name]["Value"].values
                for name in df_metric["Dataset"].unique()
            }

            if len(grouped) >= 2:
                kw_stat, kw_p = kruskal(*grouped.values())

                stats_results.append({
                    "Section": section_label,
                    "Metric": metric,
                    "Test": "Kruskal-Wallis",
                    "Statistic": kw_stat,
                    "p-value": kw_p
                })

                for (n1, v1), (n2, v2) in combinations(grouped.items(), 2):
                    min_len = min(len(v1), len(v2))
                    if min_len < 3:
                        continue

                    w_stat, w_p = wilcoxon(v1[:min_len], v2[:min_len])

                    stats_results.append({
                        "Section": section_label,
                        "Metric": metric,
                        "Test": f"Wilcoxon ({n1} vs {n2})",
                        "Statistic": w_stat,
                        "p-value": w_p
                    })

    stats_df = pd.DataFrame(stats_results)
    stats_df.to_csv(
        os.path.join(output_folder, "statistical_tests_results.csv"),
        index=False
    )

    print(f"Results saved in: {os.path.abspath(output_folder)}")
    return df, stats_df



def main():
    parser = argparse.ArgumentParser(
        description="Advanced distribution analysis with violin + box plots."
    )

    parser.add_argument(
        "--files",
        nargs="+",
        required=True,
        help="List of JSON metric files"
    )

    parser.add_argument(
        "--names",
        nargs="+",
        required=True,
        help="Dataset names"
    )

    parser.add_argument(
        "--colors",
        nargs="+",
        required=True,
        help="Color for each dataset"
    )

    parser.add_argument(
        "--output",
        default="Results_plots",
        help="Output folder"
    )

    args = parser.parse_args()

    advanced_distribution_analysis(
        files=args.files,
        names=args.names,
        colors=args.colors,
        output_folder=args.output
    )


if __name__ == "__main__":
    main()
