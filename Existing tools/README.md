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
| PP-Chart2Table | `chart_pp_chart2table.py` | `env_model_a.yml` | *PaddleOCR 3.0 Technical Report* | https://huggingface.co/author/model-a |
| ChartVLM | `Chart_VLM.py` | `env_model_b.yml` | *ChartX & ChartVLM: A Versatile Benchmark and Foundation Model for Complicated Chart Reasoning* | https://huggingface.co/author/model-b |
| chart-to-table | `chart_to_table.py` | `env_model_c.yml` | *Do LVLMsUnderstand Charts? Analyzing and Correcting Factual Errors in Chart Captioning* | [https://huggingface.co/author/model-c](https://huggingface.co/khhuang/chart-to-table) |
| OneChart | `One_Chart.py` | `env_model_c.yml` | *OneChart: Purify the Chart Structural Extraction via One Auxiliary Token* | [https://huggingface.co/author/model-c](https://huggingface.co/kppkkp/OneChart/tree/main) |
| chart-rvr-3b | `chart_RVR.py` | `env_model_c.yml` | *Chart-RVR: Reinforcement Learning with Verifiable Rewards for Explainable Chart Reasoning* | [https://huggingface.co/author/model-c](https://huggingface.co/sanchit97/chart-rvr-3b) |

### Notes
- Each script assumes that the corresponding environment has been correctly installed.
- Parsing steps are included in each script.
- Hugging Face repositories are referenced to credit the original implementations and configurations used.
