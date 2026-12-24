# Reproduction plan: every task, its owner and its status

**All tasks are finished except X2, which we dropped because of its cost.** Nothing is waiting for anyone. The report is due on **12 January 2027**.

Hadi's tasks start with H and needed a GPU. Ali's start with A: baselines, rebuilt data, scoring and figures. X tasks were optional and had no owner at first. E tasks go beyond the paper. What each task was, step by step, is in [task_details.md](task_details.md).

| ID | Paper item | Owner | Status | Results |
|---|---|---|---|---|
| H0 | Contextformer-6M, 3 seeds, OOD-t (Table 2 row) + no-weather (Fig. 4) | H | **Done** (branch `reproduction-oodt`) | [main_test.md](findings/main_test.md) |
| H1 | ConvLSTM, PredRNN, SimVP, 3 seeds, OOD-t (Table 2) | H | **Done** (branch `h1-h5-published-models`) | [main_test.md](findings/main_test.md) |
| H2 | No-weather ConvLSTM, PredRNN, SimVP, 3 seeds (Fig. 4) | H | **Done** (branch `h1-h5-published-models`) | [weather_shuffle_ablations.md](findings/weather_shuffle_ablations.md) |
| H3 | Spatial-shuffle study (Table 3) | H | **Done** (branch `h1-h5-published-models`) | [weather_shuffle_ablations.md](findings/weather_shuffle_ablations.md) |
| H4 | Contextformer ablations (Table 4) | H | **Done**, outperformance in A4 (branch `h1-h5-published-models`) | [weather_shuffle_ablations.md](findings/weather_shuffle_ablations.md) |
| H5 | OOD-s and OOD-st, Contextformer 3 seeds (Table 5) | H | **Done** (branch `h1-h5-published-models`) | [unseen_places.md](findings/unseen_places.md) |
| H6 | OOD-s and OOD-st, other models (supplement Table 6) | H | **Done**: matches Table 6 except ConvLSTM, which scores about 0.03 R² higher than the paper on both splits | [unseen_places.md](findings/unseen_places.md) |
| A1 | Persistence baseline, OOD-t (Table 2) | A | **Done**: matches the paper (`results/persistence_ood-t_chopped_metrics_en21x.csv`) | [main_test.md](findings/main_test.md) |
| A2 | Rebuild full multi-year cubes for the 238 OOD-t locations | A | **Done** twice: on Kaggle (cubes backed up on Drive), then on Modal with settings that match the published cubes better (`modal/README.md`). The second set is the one scored | [modal/README.md](modal/README.md) |
| A3 | Climatology and previous-year baselines, OOD-t (Table 2) | A | **Done** on all 238 locations with the second set of cubes: both baselines match the paper | [main_test.md](findings/main_test.md) |
| A4 | Outperformance score for every model (Tables 2, 4) + robustness (Fig. 9) | A | **Done** with the second climatology, Earthformer included: 11 of 12 models within 1 point of the paper, same ranking in Table 2 | [main_test.md](findings/main_test.md) |
| A5 | Figures 3, 5, 7, 8 | A | **Done** (`figures/`) | [figures.md](findings/figures.md) |
| A6 | Climatology for OOD-s and OOD-st (Table 5) | A | **Done** on all 878 locations, run on Modal: within 0.01 of the paper | [unseen_places.md](findings/unseen_places.md) |
| A7 | Kalman filter, LightGBM, Prophet on a sample of cubes (Table 2) | A | **Done** on a sample of 13,511 forecasts from all locations: LightGBM and Prophet match except Prophet's outperformance, Kalman R² is 0.05 lower | [main_test.md](findings/main_test.md) |
| A8 | Cloud mask on CloudSEN12 (Table 1) | A | **Done** with the published weights, no training: 5 of 6 rows | [cloudmask_and_carbon.md](findings/cloudmask_and_carbon.md) |
| A9 | Carbon uptake (GPP) downstream task (Fig. 10), approximate | A | **Done as an approximation:** the error pattern over time matches the paper; R² is 0.74 from observed NDVI (paper 0.53) and 0.07 from the forecast (paper 0.21) | [cloudmask_and_carbon.md](findings/cloudmask_and_carbon.md) |
| X1 | EarthNet2021 models and retrained Earthformer (Table 2, 4 rows) | H (retrained Earthformer), A (the other three) | **Done**, all four rows match Table 2; the retrained Earthformer also matches Table 6 | [main_test.md](findings/main_test.md) |
| X2 | Weather-conditioning study, needs training (Fig. 6) | None | **Not done: too expensive.** 16 of the 18 models have no published weights and would have to be trained, for a rough estimate of $400 to $1,000 of GPU rental (reasoning in [task_details.md](task_details.md), section 5) | [gaps.md](findings/gaps.md) |
| E1 | Drought check on cropland, and what the 2022 Sentinel-2 offset does to the scores (not in the paper) | H | **Done** 24 December 2026: from March to September, weather data helps Contextformer much more in 2022 (hotter, with a drier spring and early summer) than in 2021; removing the 2022 offset raises its OOD-t RMSE from 0.141 to 0.151 | [drought_check.md](findings/drought_check.md) |

The numbers above are summaries. [README.md](README.md) shows all results at a glance, and [findings/gaps.md](findings/gaps.md) lists where they differ from the paper.

If a task is reopened, change its status here first, then follow the shared rules in section 2 of [task_details.md](task_details.md).
