# GIS-Based Decision Support for Community-Scale Tidal-Stream Opportunities in Alaska

This repository contains the Python analysis and analytical configuration supporting an MSc thesis on early-stage tidal-stream screening for remote Alaskan communities. The workflow estimates annual energy, compares alternative deployment and sensitivity cases, and applies multicriteria scoring to candidate locations.

The analysis supports screening and comparison. It does not establish site feasibility, development readiness, temporal electricity-supply matching, or a development recommendation.

## Contents

- `notebooks/`: four cleaned analysis notebooks.
- `config/parameters.csv`: baseline parameters and scoring assumptions.
- `config/scenarios.csv`: deployment, restrictive-screening, and device-performance cases.
- `run_pipeline.py`: runner for executing the notebooks in sequence.
- `requirements.txt`: Python packages and versions used for verification.

## Execution order

1. `01_raw_data_scenario_pipeline.ipynb`
2. `02_analysis_foundation_pipeline.ipynb`
3. `03_statewide_and_community_outputs.ipynb`
4. `04_case_study_community_packages.ipynb`

The runner executes the code cells in this order and stops if a stage fails.

## Software setup

The repository was verified using Python 3.13.7. Install the required packages from the repository root:

`python -m pip install -r requirements.txt`

Check the software environment and notebook structure without running the analysis:

`python run_pipeline.py --dry-run`

## Input data and execution

The processed candidate-site input used by the thesis is not included in this repository. Complete pipeline execution therefore requires a compatible local input at:

`data/processed/sites_by_community_combined_layer.csv`

When that input is present, run the complete analysis from the repository root:

`python run_pipeline.py`

Generated files are written beneath `outputs/` and are excluded from version control.

## Interpretation

Candidate sites represent alternative screening locations, not simultaneous turbines or arrays. Annual demand-match ratios compare annual energy totals and do not represent hourly or continuous matching. Energy estimates use simplified device, performance, and capacity-factor assumptions documented in the thesis.

## AI assistance

OpenAI ChatGPT and Codex assisted with initial code drafting, review, debugging, and repository preparation. The author specified the analysis, selected the methods and assumptions, reviewed and tested the code, ran the analysis, and retained responsibility for the results and interpretations.
