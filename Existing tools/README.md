## Baselines

This section contains the baseline models used in our experiments.  
For each baseline, we provide the full implementation along with the required parsing steps and environment specifications.

Each baseline includes:
- The original or adapted model code
- A parsing/preprocessing step required to run the model
- A dedicated environment file to ensure reproducibility

Please refer to the table below for an overview of the available baselines, their corresponding scripts, environments, and original sources.

### Baseline Overview

| Model Name | Script Name | Environment File | Source Paper | Hugging Face Repository |
|-----------|-------------|------------------|--------------|-------------------------|
| Model A | `run_model_a.py` | `env_model_a.yml` | *Paper Title A* | https://huggingface.co/author/model-a |
| Model B | `train_model_b.py` | `env_model_b.yml` | *Paper Title B* | https://huggingface.co/author/model-b |
| Model C | `baseline_c.py` | `env_model_c.yml` | *Paper Title C* | https://huggingface.co/author/model-c |

### Notes
- Each script assumes that the corresponding environment has been correctly installed.
- Parsing steps are included either within the main script or as a separate preprocessing module.
- Hugging Face repositories are referenced to credit the original implementations and configurations used.
