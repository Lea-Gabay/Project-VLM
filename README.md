# Project-VLM

# Chart Data Extraction Toolkit: Supporting Resources for Chart extractiuon data with Visual Language Models

> **Note:** The code for the proposed model is available at [xlmexlab](https://github.com/Pocoyo7798/xlmexlab). This repository provides the supporting infrastructure used in our experiments, including annotation tools, synthetic chart generation, and baseline ready to run scripts.

---

## Overview

This repository contains the auxiliary tools and resources developed to support research on **chart-to-table data extraction from catalysis charts (scatter plots)** using Visual Language Models (VLMs). The work targets the structured recovery of underlying data from chart images, a challenging task at the intersection of document understanding, computer vision, and structured prediction.

The repository is organized into three independent modules, each with its own documentation and execution instructions:

| Module | Description |
|---|---|
| [`/annotator`](./annotator/) | Manual and semi-automatic annotation tool for labeling scatter plot data |
| [`/chart-generator`](./chart-generator/) | Synthetic scatter plot generation pipeline for dataset construction |
| [`/baselines`](./baselines/) | Ready to run scripts for state-of-the-art VLM baselines |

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

The annotated dataset of scatter plot images and their corresponding structured annoations is publicly available at:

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

Each baseline can be run independently. Please refer to [`/baselines/README.md`](./baselines/README.md) for environment setup, model weights, and execution instructions.

---

## Proposed Model

The model proposed in our work is implemented within **[xlmexlab](https://github.com/Pocoyo7798/xlmexlab)**, a framework designed to build and run LLM- and VLM-based extraction pipelines. xlmexlab structures data extraction as iterative loops of prompt → model response → parsing, enabling a question-answering approach to information extraction. It supports flexible configuration of models, prompt templates, and parsing strategies, making it particularly well-suited for systematic comparison of Visual Language Models on chart data extraction tasks.

We refer the reader to the xlmexlab repository for installation instructions, pipeline configuration, and inference details.

---



<img width="1092" height="1390" alt="Screenshot 2026-02-12 114027" src="https://github.com/user-attachments/assets/170c299a-5ad1-4562-a2cf-c0c568b152dc" />
