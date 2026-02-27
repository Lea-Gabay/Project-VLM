# Project-VLM

# Chart Data Extraction Toolkit: Supporting Resources for Chart extraction data with Visual Language Models

> **Note:** The code for the proposed base models is available at [xlmexlab](https://github.com/Pocoyo7798/xlmexlab). This repository provides the supporting infrastructure used in our experiments, including annotation tools, synthetic chart generation, and baseline-ready-to-run scripts.

---

## Overview

This repository contains the auxiliary tools and resources developed to support research on **data extraction from catalysis charts (scatter plots)** using Visual Language Models (VLMs). The work targets the structured recovery of underlying data from chart images, a challenging task at the intersection of document understanding, computer vision, and structured prediction.

The repository is organized into three independent modules, each with its own documentation and execution instructions:

| Module | Description |
|---|---|
| [`/annotator`](./annotator/) | Manual and semi-automatic annotation tool for labeling scatter plot data |
| [`/chart-generator`](./chart-generator/) | Synthetic scatter plot generation pipeline for dataset construction |
| [`/baseline_models`](./baseline_models/) | Ready to run scripts for state-of-the-art VLM baselines |

The **proposed model** and its training code are hosted separately at [xlmexlab](<!-- INSERT LINK -->).

---

## Repository Structure

```
.
├── annotator/          # Annotation interface and guidelines
│   └── README.md
├── chart-generator/    # Synthetic chart generation scripts
│   └── README.md
├── baselines/          # Baseline model evaluation code
│   └── README.md
├── Data                # Publicly released dataset (see below)
└── utilities/          # Data processing and analysis utilities
    └── README.md

```

---

## Dataset

The annotated dataset of scatter plot images and their corresponding structured annotations is publicly available at:

> **Dataset:** [`Data`](./Data)

The datasets were constructed using the chart generator included in this repository and the literature-based dataset using the annotation tool. 

---

## Baselines

The `/baselines` module provides reproducible evaluation scripts for the following state-of-the-art Visual Language Models:

- **PP-Chart2Table**
- **Chart-to-Table**
- **OneChart**
- **Chart-RVR-3B**
- **ChartVLM**

Each baseline can be run independently. Please refer to [`/baseline_models/README.md`](./baseline_models/README.md) for environment setup, model weights, and execution instructions.

---

## Proposed Model

The model proposed in our work is implemented within **[xlmexlab](https://github.com/Pocoyo7798/xlmexlab)**, a framework designed to build and run LLM- and VLM-based extraction pipelines. xlmexlab structures data extraction as iterative loops of prompt → model response → parsing, enabling a question-answering approach to information extraction. It supports flexible configuration of models, prompt templates, and parsing strategies, making it particularly well-suited for systematic comparison of Visual Language Models on chart data extraction tasks.

We refer the reader to the xlmexlab repository for installation instructions, pipeline configuration, and inference details.


<img width="900"  alt="Screenshot 2026-02-12 114027" src="https://github.com/user-attachments/assets/170c299a-5ad1-4562-a2cf-c0c568b152dc" />


### Adapter Training (LoRA Fine-Tuning)

This repository also provides a training script for creating LoRA adapters for vision-language models, specifically targeting *Qwen2.5-VL-7B-Instruct*. The script enables parameter-efficient fine-tuning (PEFT) for structured data extraction from scatter plot charts by using: ```transformers```, ```trl (SFTTrainer)```, ```peft (LoRA)```, ```bitsandbytes (4-bit quantization)``` and ```accelerate```.

The training setup supports:

- LoRA parameter configuration via JSON;

- Configurable training hyperparameters.


| Argument | Description |
|----------|-------------|
| `--train_image_folder` | Folder containing training images |
| `--train_label_json` | JSON file mapping image names to structured labels |
| `--eval_image_folder` | Folder containing validation images |
| `--eval_label_json` | JSON file mapping validation image names to labels |
| `--query_file` | JSON file containing the extraction query/prompt |
| `--lora_config_path` | JSON file defining LoRA hyperparameters |
| `--train_config_path` | JSON file defining training hyperparameters |
| `--train_fraction` | Fraction or number of training samples to use (default: 1.0) |
| `--random_seed` | Random seed (default: 42) |

To run this code:
```bash
pip install 
cd
python adapter.py \
  --train_image_folder /path/to/train_images \
  --train_label_json /path/to/train_labels.json \
  --eval_image_folder /path/to/validation_images \
  --eval_label_json /path/to/validation_labels.json \
  --query_file /path/to/query.json \
  --lora_config_path /path/to/lora_config.json \
  --train_config_path /path/to/train_config.json \
  --train_fraction 1.0 \
  --random_seed 42
```


## Utilities

The `/utilities` folder contains standalone helper scripts used across different stages of the experimental workflow:

- **`round_json.py`**: Post-processes metric JSON files by rounding numeric values with a precision-aware strategy, useful for cleaning results before publication.
- **`split_dataset.py`**: Splits an annotated image dataset into train, test, and validation subsets, supporting both absolute size and ratio-based partitioning.
- **`SHAP_Values.ipynb`**: Jupyter notebook for SHAP-based interpretability analysis of model predictions, helping diagnose model behaviour across different chart types.
- **`violin_box_analysis.py`** — generates violin + box + strip plots per metric/section, and runs Kruskal-Wallis and pairwise Wilcoxon tests, saving results to a CSV.
- **`dataset_characterization.py`** — compares datasets with overlapping step histograms (numeric columns) and grouped percentage bar charts (categorical columns), auto-detecting common columns.
- **`metric_comparison.py`** — produces histograms with KDE, boxplots with data points, and a summary Excel file (mean, std, median, count) per metric/section/dataset.

Please refer to [`/Utilities/README.md`](./Utilities/README.md) for usage instructions and argument details.








