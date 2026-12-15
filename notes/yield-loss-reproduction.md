# Reproduction check: Informed Learning for Estimating Drought Stress (arXiv 2510.18648)

Paper: Miranda et al., ECAI 2025. Code: https://github.com/mmiranda-l/Yield-Loss (commit of 2025-10-23).
Checked: 2026-12-14, Windows 11, Python 3.12, PyTorch 2.15 (CPU).

## Summary

| Check | Result |
|---|---|
| Hosted dataset (`data.nc`, Google Drive) | **Unusable.** Drive serves 21,495,808 bytes; the HDF5 header expects 432,252,334. The metadata is past the cut-off, so the file cannot be salvaged. |
| Code runs | **Yes, after 3 patches** (below). Full pipeline (train → metrics → per-field plots) ran on synthetic data matching the loader's schema. |
| Metrics code | **Bug.** `RegressionMetrics.__call__(prediction, target)` is called as `metrics(targets, predictions)`, so sklearn computes `r2_score(y_true=pred, y_pred=true)`. R², MAPE and the sign of bias are wrong; RMSE/MAE are unaffected. Same swap in `src/evaluation/calculate_metrics.py`. Demo: correct R² 0.734, repo reports 0.475. |
| Validation split | Default is `KFold` over pixels, so pixels of the same field fall in both train and validation (optimistic scores). `group_kfold` with `group_key: field_shared_name` avoids this. |
| Paper vs code | Paper sums yield loss over time (Eq. 5); code computes it per time step. The 10-member ensemble and the LSTM/Transformer/linear baselines are not in the repo. |

## Patches needed to run on Windows / CPU

1. `src/training/trainer.py`: `os.sched_getaffinity(0)` is Linux-only → use `num_workers=0` and `persistent_workers=False`.
2. `src/training/trainer.py`: `torch.amp.GradScaler(self.device)` fails on CPU / old torch → `torch.amp.GradScaler(enabled=torch.cuda.is_available())`.
3. `train.py`: the results NetCDF is deleted while still open (Windows file lock) → load it into memory and close it before saving.

Also note: `requirements.txt` pins torch 1.13.1, but the code calls a torch ≥ 2.3 API.

## Data schema the loader expects

`index` (string pixel ids), `time_step`, `band` (S2 bands + weather + `ETref`, `ETc`, `ETcadj`); variables `sample` and `sample_sim` (index × time_step × band), `target` (index), `times` (index × time_step), `harvesting_date` (index, with attrs mapping id → date), `field_shared_name`, `row`, `col`.

## Ways forward

- Ask the corresponding author for a fixed upload of `data.nc`.
- Use YieldSAT (same lab, same xarray format, multi-country): https://yieldsat.github.io/ (data by request form).
- Rebuild from SwissYield (ETH Research Collection) + Sentinel-2 + ERA5 + pyfao56. The authors' preprocessing code is not published, so this would approximate their dataset, not recreate it.
