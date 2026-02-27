# Data Processing & Analysis Utilities

This folder contains auxiliary scripts and notebooks used for data preprocessing, dataset management, statistical analysis, and model interpretability. These tools are independent of the main pipeline and can be used at different stages of the experimental workflow.

---

## Contents

| File | Description |
|------|-------------|
| `round_json.py` | Smart rounding of numeric values in JSON metric files |
| `split_dataset.py` | Train/test/validation dataset splitter |
| `violin_box_analysis.py` | Violin + boxplot distributions with statistical tests (Kruskal-Wallis, Wilcoxon) |
| `dataset_characterization.py` | Histogram and percentage bar chart comparison across multiple datasets |
| `metric_comparison.py` | Histogram, boxplot, and summary statistics comparison across multiple JSON metric files |
| `SHAP_Values.ipynb` | SHAP-based feature importance analysis for model interpretability |

---

#### `round_json.py` — Smart JSON Rounding

Rounds all numeric values in a JSON file using a precision-aware strategy: numbers ≥ 1 are rounded to a fixed number of decimal places, while numbers between 0 and 1 are rounded to a given number of significant digits. Useful for cleaning up metric result files before sharing or publishing.

**Usage:**

```bash
python round_json.py input.json output.json -d 2
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `input` | Input JSON file |
| `output` | Output JSON file |
| `-d`, `--decimals` | Number of decimals/significant digits to keep (default: `2`) |

---

#### `split_dataset.py` — Dataset Splitter

Splits an annotated image dataset into train, test, and validation subsets. Images and their corresponding metadata entries are matched via a JSON file, then randomly distributed according to either absolute counts or proportional ratios.

**Usage:**

```bash
# Using absolute sizes
python split_dataset.py \
  --images /path/to/images \
  --json /path/to/metadata.json \
  --output /path/to/output \
  --train 700 --test 150 --val 150

# Using ratios
python split_dataset.py \
  --images /path/to/images \
  --json /path/to/metadata.json \
  --output /path/to/output \
  --ratios 0.7 0.15 0.15
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `--images` | Path to the folder containing images |
| `--json` | Path to metadata JSON mapping image names to labels |
| `--output` | Output folder where subsets will be saved |
| `--train` | Number of training samples (absolute) |
| `--test` | Number of test samples (absolute) |
| `--val` | Number of validation samples (absolute) |
| `--ratios` | Three floats for train/test/val split (e.g., `0.7 0.15 0.15`) |
| `--seed` | Random seed for reproducibility (default: `42`) |

**Output structure:**

```
output/
├── train/
│   ├── images/
│   └── metadata.json
├── test/
│   ├── images/
│   └── metadata.json
└── validation/
    ├── images/
    └── metadata.json
```

> Note: provide either `--train/--test/--val` OR `--ratios`, not both.

---

#### `violin_box_analysis.py` — Distribution Analysis with Statistical Tests

Generates combined violin + boxplot + strip plot figures for each metric and section found in the JSON result files. Also runs non-parametric statistical tests (Kruskal-Wallis across all groups, and pairwise Wilcoxon signed-rank tests) and saves all results to a CSV file.

Metrics are organised by four sections: `Series`, `Axis`, `Points`, and `Overall Points`.

**Usage:**

```bash
python violin_box_analysis.py \
  --files results_A.json results_B.json results_C.json \
  --names "Model A" "Model B" "Model C" \
  --colors steelblue darkorange seagreen \
  --output Results_plots
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `--files` | List of JSON metric files (one per dataset/model) |
| `--names` | Display names for each dataset |
| `--colors` | Color for each dataset (matplotlib-compatible) |
| `--output` | Output folder (default: `Results_plots`) |

**Output:**

- One `violin_box_{section}_{metric}.png` per metric/section combination
- `statistical_tests_results.csv` with Kruskal-Wallis and Wilcoxon test statistics and p-values

---

#### `dataset_characterization.py` — Dataset Characterization Plots

Compares multiple datasets visually by plotting overlapping step histograms for numeric columns and grouped percentage bar charts for categorical columns. Automatically detects and uses only columns common across all provided datasets.

**Usage:**

```bash
python dataset_characterization.py \
  --files dataset_A.json dataset_B.json \
  --names "Real" "Synthetic" \
  --colors royalblue tomato \
  --output characterization_plots
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `--files` | List of JSON dataset files |
| `--names` | Display names for each dataset |
| `--colors` | Color for each dataset |
| `--output` | Output folder (default: `characterization_plots`) |

**Output:**

- `{column}_histogram.png` for each common numeric column
- `{column}_percentage.png` for each common categorical column

---

#### `metric_comparison.py` — Metric Comparison with Summary Statistics

Loads multiple JSON metric result files and generates histograms with KDE, boxplots with individual data points overlaid, and a summary statistics Excel file (count, mean, std, median) per section, metric, and dataset.

**Usage:**

```bash
python metric_comparison.py \
  --files results_A.json results_B.json \
  --names "Model A" "Model B" \
  --colors steelblue darkorange \
  --output Results_plots_clean \
  --bins 20
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `--files` | List of JSON metric files |
| `--names` | Display names for each dataset |
| `--colors` | Color for each dataset |
| `--output` | Output folder (default: `Results_plots_clean`) |
| `--bins` | Number of histogram bins (default: `20`) |

**Output structure:**

```
output/
├── histograms/
│   └── hist_{section}_{metric}.png
├── boxplots/
│   └── box_{section}_{metric}.png
└── comparison_summary.xlsx
```

---

#### `SHAP_Values.ipynb` — Model Interpretability

Performs SHAP (SHapley Additive exPlanations) analysis to interpret model predictions and identify which input features contribute most to the extraction results. Intended to be run after model inference and can help diagnose failure modes or understand model behaviour across chart types.

```bash
jupyter notebook SHAP_Values.ipynb
```

---

#### Dependencies

```bash
pip install pandas numpy matplotlib seaborn scipy openpyxl jupyter shap
```
