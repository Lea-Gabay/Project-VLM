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



