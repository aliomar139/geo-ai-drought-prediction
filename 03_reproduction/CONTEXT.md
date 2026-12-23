# 03_reproduction - re-run the paper's experiments

One job: reproduce the paper's tables and figures with the authors' code, published weights and public data, and record every run.

**Status: finished on 24 December 2026.** Every task in the plan is done except X2 (see below). `README.md` holds all results for the report.

## Inputs
- Working: `REPRODUCTION_PLAN.md` (the tasks, owners, paper targets and done conditions; start from your task ID)
- Working: `greenearthnet_oodt_reproduction.ipynb` (the working Colab pipeline: environment, downloads, inference, scoring)
- Working, track A: `kaggle/README.md` (Kaggle CPU kernels for A1–A4: cube rebuild, baselines, their limits and current state) and `local/` (laptop scripts used for A1)
- Reference: `../_shared/prechecks.md` (dataset sizes, locations, server quirks, environment)
- Reference: `../_shared/paper/explained.md` (section 7: what reproduction needs)

Do NOT load: `../02_summary-and-talk/`, `../_archive/`, the notebook's cell outputs unless debugging.

## Process
1. Pick a task of your own track (H for Hadi, A for Ali) from the plan's Status table.
2. Follow the plan's shared rules (section 2) and the task's steps.
3. Commit the metric files to `results/`, update `README.md` and the plan's Status column.

## Decided: not done
- **X2 (Fig. 6, weather conditioning):** too expensive. 16 of its 18 models have no published weights and would need training, roughly $400 to $1,000 of GPU rental. Do not start it; the reasoning is in section 5 of the plan.

## Outputs
- `results/<model>_<variant>_seed<seed>_<split>_metrics_en21x.csv` and `results/summary_<split>.csv`
- `README.md`: results tables, setup, and differences from the authors' instructions
- Large outputs (per-pixel scores, predictions): the shared Google Drive folder `greenearthnet-repro/`, never git

## Check
Each run's metrics are compared with the paper target listed for its task in the plan. Any gap larger than the paper's reported std. dev. is explained in `README.md`.
