# Project-VLM

# Chart Data Extraction Toolkit: Supporting Resources for Chart extraction data with Visual Language Models

> **Note:** The code for the proposed model is available at [xlmexlab](https://github.com/Pocoyo7798/xlmexlab). This repository provides the supporting infrastructure used in our experiments, including annotation tools, synthetic chart generation, and baseline-ready-to-run scripts.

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
└── Data                # Publicly released dataset (see below)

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



----

## To add to xlmexlab 

#### Chart Extraction

Chart extraction consists of extracting quantitative data from graphical figures that contain essentially performance-related information. These charts typically contain performance indicators (e.g., conversion, selectivity, yield, stability, activity) plotted against variables such as temperature, time, pressure, or composition for different catalysts or experimental conditions.

You can run it using the following command:

```bash
xlmexlab-image2data image_folder_path output_file_path.json --vlm_model_name <model_name>
```

The input should be a folder containing the chart images (.png, .jpeg, or .tiff).

The output is a .json file containing a nested dictionary with the structured information extracted from each figure.



Chart extraction relies on:
###### Prompt Template
A prompt template defining how the model is instructed to interpret the chart. If no ```--prompt_template_path``` is provided, the system automatically selects a template from the internal ```TEMPLATE_REGISTRY``` based on the provided ```--vlm_model_name.```
###### Prompt Schema
A prompt schema defining the expected structured output format. To customize extraction for different types of charts, you can provide a schema file using ```--prompt_schema_path path_to_schema.json```


**Additional Options**

```--vlm_model_name```
Name of the Vision-Language Model used to process the figures.

```--vlm_model_parameters_path```
Optional path to model parameters (used in case of vLLM inference).

```--scale```
Scale factor to reduce image resolution before processing (e.g., 0.5 for 50% resolution). 


#### Evaluation

Evaluation consists of comparing the extracted structured data generated by ```xlmexlab-image2data``` against a ground-truth reference file.

The goal of the evaluation step is to measure how accurately the system extracts variable names and numerical values.

You can run the evaluation using:

```bash
xlmexlab-evaluate predictions.json ground_truth.json output_metrics.json
```

Where:

- ```predictions.json``` is the file generated by the extraction pipeline.

- ```ground_truth.json``` is the reference file.

- ```output_metrics.json``` is the file where evaluation results will be written.

(note: ````predictions.json``` and ```ground_truth.json``` should follow the same structure as the one proposed on ```./Resources/schemas/image_extraction_schema.json``` file.)

**Additional Options**
```--label-threshold'--series-threshold```
Threshold for matching labels and series, respectively, based on the Levenshtein Ratio.

```--point-distance-threshold```
Threshold for matching points based on Euclidean distance.


### Fine-tuning 





