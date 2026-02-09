## Baselines

This section contains the baseline models used in our experiments.  
For each baseline, we provide the full implementation along with the required parsing steps and environment specifications.

Each baseline includes:
- The adapted model code w/ a parsing/preprocessing step required to run the model
- A dedicated environment file to ensure reproducibility

Please refer to the table below for an overview of the available baselines, their corresponding scripts, environments, and original sources.

### Baseline Overview

| Model Name | Script Name | Environment File | Source Paper | Hugging Face Repository |
|-----------|-------------|------------------|--------------|-------------------------|
| PP-Chart2Table | `chart_pp_chart2table.py` | `env_model_a.yml` | *PaddleOCR 3.0 Technical Report* | [PaddlePaddle/PP-Chart2Table](https://huggingface.co/PaddlePaddle/PP-Chart2Table) |
| ChartVLM | `chart_VLM.py` | `env_model_b.yml` | *ChartX & ChartVLM: A Versatile Benchmark and Foundation Model for Complicated Chart Reasoning* | [U4R/ChartVLM-base](https://huggingface.co/U4R/ChartVLM-base) |
| chart-to-table | `chart_to_table.py` | `env_model_c.yml` | *Do LVLMsUnderstand Charts? Analyzing and Correcting Factual Errors in Chart Captioning* | [khhuang/chart-to-table](https://huggingface.co/khhuang/chart-to-table) |
| OneChart | `one_Chart.py` | `env_model_c.yml` | *OneChart: Purify the Chart Structural Extraction via One Auxiliary Token* | [kppkkp/OneChart](https://huggingface.co/kppkkp/OneChart/tree/main) |
| chart-rvr-3b | `chart_RVR.py` | `env_model_c.yml` | *Chart-RVR: Reinforcement Learning with Verifiable Rewards for Explainable Chart Reasoning* | [sanchit97/chart-rvr-3b](https://huggingface.co/sanchit97/chart-rvr-3b) |

### Notes
- Each script assumes that the corresponding environment has been correctly installed.
- Parsing steps are included in each script.
- Hugging Face repositories are referenced to credit the original implementations and configurations used.


### How to run each model:

###### Chart-RVR 
cd models/qwen_rvr
pip install -r requirements.txt
python run_qwen.py \
  --image_folder /path/to/images \
  --output_json qwen_results.json

git clone https://github.com/U4R/ChartVLM.git
cd models/chartvlm
pip install -r requirements.txt
python run_chartvlm.py \
  --image_folder /path/to/images \
  --output_json chartvlm_results.json

  ```bash
# ====================================================
# 🚀 How to Run Each Model (all commands in one block)
# ====================================================

# ------------------------------
# Common Setup (once)
# ------------------------------
git clone https://github.com/your-username/your-repo.git
cd your-repo

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate   # Linux / macOS
venv\Scripts\activate      # Windows

# ------------------------------
# Donut (chart-to-table)
# ------------------------------
# No external repository needed
cd models/donut
pip install -r requirements.txt
python run_donut.py \
  --image_folder /path/to/images \
  --output_json donut_results.json

# ------------------------------
# Qwen / Chart-RVR
# ------------------------------
# No external repository needed
cd ../qwen_rvr
pip install -r requirements.txt
python run_qwen.py \
  --image_folder /path/to/images \
  --output_json qwen_results.json

# ------------------------------
# PP-Chart2Table
# ------------------------------
# No external repository needed
cd ../pp_chart2table
pip install -r requirements.txt
python run_pp.py \
  --image_folder /path/to/images \
  --output_json pp_results.json

# ------------------------------
# OneChart
# ------------------------------
# No external repository needed
cd ../onechart
pip install -r requirements.txt
python run_onechart.py \
  --image_folder /path/to/images \
  --output_json onechart_results.json

# ------------------------------
# ChartVLM (requires cloning)
# ------------------------------
# Clone the official repository
cd ../chartvlm
git clone https://github.com/U4R/ChartVLM.git
# Make sure tools/ChartVLM path is accessible

# Install dependencies
pip install -r requirements.txt

# Run ChartVLM
python run_chartvlm.py \
  --image_folder /path/to/images \
  --output_json chartvlm_results.json

# ------------------------------
# Notes
# ------------------------------
# - Each model has its own requirements.txt
# - Only ChartVLM requires cloning an external repository
# - Python 3.9+ recommended
# - CUDA-enabled GPU recommended for best performance




