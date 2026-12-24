# results: the raw scores of every run

Nothing here is written by hand. The authors' scoring code wrote the `*_metrics_en21x.csv` files; our scripts wrote the rest. For the meaning of the numbers, start at [../README.md](../README.md).

| File | What it holds |
|---|---|
| `<model>_<variant>_seed<seed>_<split>_metrics_en21x.csv` | One run on one test set |
| `contextformer6M_seed*`, `noweather_seed*` | The first six runs (Contextformer on `ood-t`), named before we fixed the pattern above |
| `summary_oodt.csv`, `summary_oods.csv`, `summary_oodst.csv` | All runs on one test set, with mean and standard deviation over the seeds |
| `outperformance_oodt.csv` | How often each model beats climatology, next to the paper's value |
| `table1_cloudmask.csv`, `table2_local_models_sample.csv`, `fig10_carbon.csv` | Tasks A8, A7 and A9 |
| `drought/` | Task E1 ([../findings/drought_check.md](../findings/drought_check.md)): weather and greenness per test cube, scores per location with and without weather, the offset evidence, and the six runs on the corrected 2022 cubes (`*_ood-t2022-offset-removed_metrics_en21x.csv`, 2022 seasons only) |

Test sets: `ood-t` is known places in new years, `ood-s` new places, `ood-st` both. Models with a single published version have `seed0`; baselines have no seed.

Names inside the files:

| Name | Meaning |
|---|---|
| `R2`, `rmse`, `nse`, `biasabs` | The four metrics of the paper. A suffix such as `_crop` limits them to one land cover |
| `rmse_0_5` | RMSE over the first 5 predicted images, which is the first 25 days. `rmse_5_10` is the next 25, and so on |
| `gain_outperform` | Share of cases that beat climatology (0.46 means 46%) |
