# Main study

Rules and design: PLAN.md. Run from this folder with Python 3.12, torch 2.5.1,
transformers 4.57.3 (PyPI), numpy, pandas, scipy; R 4.3 with lme4.

    python generate.py                       # data/sentences.csv.gz, seed 1
    python check_tokens.py
    python power.py; python power_bootstrap.py; python pretest_components.py
    python run.py results/raw                # downloads each pinned model, resumable
    Rscript mixed.R results/raw results/mixed.csv
    python analyze.py results/raw results --mixed results/mixed.csv

simulate_raw.py writes made-up scores to test the two analysis scripts.
