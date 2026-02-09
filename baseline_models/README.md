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
| PP-Chart2Table | `run_pp_chart2table.py` | `PP-Chart2Table/requirements.txt` | *PaddleOCR 3.0 Technical Report* | [PaddlePaddle/PP-Chart2Table](https://huggingface.co/PaddlePaddle/PP-Chart2Table) |
| chart-to-table | `run_chart_to_table.py` | `Chart-to-table/requirements.txt` | *Do LVLMsUnderstand Charts? Analyzing and Correcting Factual Errors in Chart Captioning* | [khhuang/chart-to-table](https://huggingface.co/khhuang/chart-to-table) |
| OneChart | `run_onechart.py` | `OneChart/requirements.txt` | *OneChart: Purify the Chart Structural Extraction via One Auxiliary Token* | [kppkkp/OneChart](https://huggingface.co/kppkkp/OneChart/tree/main) |
| chart-rvr-3b | `run_chart_RVR.py` | `Chart-RVR/requirements.txt` | *Chart-RVR: Reinforcement Learning with Verifiable Rewards for Explainable Chart Reasoning* | [sanchit97/chart-rvr-3b](https://huggingface.co/sanchit97/chart-rvr-3b) |
| ChartVLM | `run_chart_VLM.py` | `ChartVLM/requirements.txt` | *ChartX & ChartVLM: A Versatile Benchmark and Foundation Model for Complicated Chart Reasoning* | [U4R/ChartVLM-base](https://huggingface.co/U4R/ChartVLM-base) |

### Notes
- Each script assumes that the corresponding environment has been correctly installed.
- Parsing steps are included in each script.
- Hugging Face repositories are referenced to credit the original implementations and configurations used.


### How to run each model?

Firstly, this repo should be cloned, for the files here presented to be accessible!

```bash
git clone https://github.com/Lea-Gabay/Project-VLM.git

cd Project-VLM
```

##### PP-Chart2Table
```bash
cd baseline_models/PP-Chart2Table
pip install -r requirements.txt
python run_pp_chart2table.py \
  --image_folder /path/to/images \ 
  --output_json pp_chart2table_results.json
```

##### Chart-to-table
```bash
cd baseline_models/Chart-to-table
pip install -r requirements.txt
python run_chart_to_table.py \
  --image_folder /path/to/images \
  --output_json chart_to_table_results.json
```

#####  OneChart
```bash
cd baseline_models/OneChart
pip install -r requirements.txt
python run_onechart.py \
  --image_folder /path/to/images \
  --output_json onechart_results.json
```

##### Chart-RVR 
```bash
cd baseline_models/Chart-RVR
pip install -r requirements.txt
python run_qwen.py \
  --image_folder /path/to/images \
  --output_json qwen_results.json
```

##### ChartVLM
```bash
git clone https://github.com/U4R/ChartVLM.git
cd baseline_models/ChartVLM
pip install -r requirements.txt
python run_chartvlm.py \
  --image_folder /path/to/images \
  --output_json chartvlm_results.json
```




### Important Considerations
 - Each model has its own requirements.txt, so an environment should be created for each model
 - Only ChartVLM requires cloning an external repository
 - Python 3.9+ recommended
 - CUDA-enabled GPU recommended for best performance
 - OneChart only runs on Linux systems

##### Additional files
- An additional file is presented in this section for post-processing, just for cases where the final JSON contains some NA values.

```bash
cd baseline_models
python clean_chart_json.py \
  --input_json /path/to/test.json  \
  --output_json /path/to/test_clean.json
```




