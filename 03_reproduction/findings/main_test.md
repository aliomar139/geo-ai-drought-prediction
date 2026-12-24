# Main test set (OOD-t): Table 2, Fig. 9

**In short:** we ran the authors' published models on the paper's main test, places the models know but in years they never saw (2021 and 2022). Every model of Table 2 is here. Contextformer comes out best, as in the paper, and almost every number matches to two decimals.

## Contextformer-6M, OOD-t (paper: Table 2)

| Metric | Paper (mean ± std, 3 seeds) | Seed 42 | Seed 97 | Seed 27 | Ours (mean ± std) |
|---|---|---|---|---|---|
| R² | 0.62 ± 0.00 | 0.618 | 0.625 | 0.624 | 0.622 ± 0.004 |
| RMSE | 0.14 ± 0.00 | 0.141 | 0.141 | 0.142 | 0.141 ± 0.001 |
| NSE | 0.09 ± 0.01 | 0.094 | 0.101 | 0.074 | 0.090 ± 0.014 |
| \|bias\| | 0.09 ± 0.00 | 0.092 | 0.092 | 0.092 | 0.092 ± 0.000 |
| RMSE, first 25 days | 0.08 ± 0.00 | 0.080 | 0.083 | 0.086 | 0.083 ± 0.003 |

Scores are averaged per land-cover class first, as in the paper. Per class, our three-seed results are:

| Land cover | R² | RMSE | NSE | \|bias\| |
|---|---|---|---|---|
| Forest | 0.595 ± 0.003 | 0.139 ± 0.001 | 0.078 ± 0.015 | 0.088 ± 0.001 |
| Shrubland | 0.616 ± 0.000 | 0.138 ± 0.002 | -0.017 ± 0.027 | 0.093 ± 0.002 |
| Grassland | 0.632 ± 0.005 | 0.137 ± 0.001 | 0.120 ± 0.014 | 0.089 ± 0.001 |
| Cropland | 0.646 ± 0.007 | 0.151 ± 0.001 | 0.168 ± 0.019 | 0.097 ± 0.002 |

## Baselines, OOD-t (paper: Table 2), tasks A1 to A3

Three simple guesses that need no machine learning. Persistence says nothing changes, previous year copies last year, and climatology takes the average greenness for that date over the other years. A model is only worth using if it beats them.

| Model | R² | RMSE | NSE | \|bias\| | Outperformance | RMSE, first 25 days | Status |
|---|---|---|---|---|---|---|---|
| Persistence, paper | 0.00 | 0.23 | -1.28 | 0.17 | 21.8% | 0.09 | |
| Persistence, ours | 0.0000 | 0.2265 | -1.2755 | 0.1683 | 21.5% | 0.0875 | Done |
| Climatology, paper | 0.58 | 0.18 | -0.34 | 0.13 | | 0.16 | |
| Climatology, ours | 0.5824 | 0.1809 | -0.3441 | 0.1327 | | 0.1570 | Done |
| Previous year, paper | 0.56 | 0.20 | -0.40 | 0.14 | 19.3% | 0.18 | |
| Previous year, ours | 0.5640 | 0.1959 | -0.3992 | 0.1391 | 19.3% | 0.1818 | Done |

Persistence (task A1) was run on 22 December 2026 on a Windows laptop (8 worker processes, 6 minutes) with the same pinned data stack as the notebook, using `local/download.py` and `local/run_persistence.py`. Persistence is deterministic, so it has no seeds.

Climatology and previous year need full 2017–2022 cubes for each OOD-t location (`iidx/`), which are not public. Task A2 rebuilds them with the authors' cube builder; the scripts, the check that rebuilt cubes match the public ones, and the run log are in [kaggle/](../kaggle/README.md).

Climatology and previous year (task A3) were scored twice on all 238 locations and 1,904 test cubes. All baselines are deterministic, so in `summary_oodt.csv` they have a single value in the `mean` column.

1. **First set of cubes** (22 December 2026, Kaggle): built with the current cube builder. R², RMSE and |bias| matched the paper, but NSE and outperformance did not.
2. **Second set of cubes** (23 December 2026, Modal): built with two builder options turned off, because the rebuilt images then match the published test cubes better. The settings were chosen by comparing images, before any score was computed. These are the values in the table above and in `results/`.

| Quantity | Paper | First set | Second set |
|---|---|---|---|
| Climatology NSE | -0.34 | -0.25 | -0.34 |
| Climatology RMSE, first 25 days | 0.16 | 0.154 | 0.157 |
| Previous year NSE | -0.40 | -0.45 | -0.40 |
| Previous year outperformance | 19.3% | 15.2% | 19.3% |

**Why the sets differ.** Since 25 January 2022, Sentinel-2 images carry an offset of +0.1 in reflectance. The published 2022 cubes still contain it, while the current builder removes it. The builder also got an option to enlarge images before the cloud mask, which our first set used. Both changes to the builder date from March 2023. Details and checks are in [modal/README.md](../modal/README.md).

**Effect on the published test set.** With the offset, NDVI in the 2022 test cubes is lower than in earlier years for a technical reason, not because of the vegetation. Our second set repeats this on purpose, to reproduce the paper. What the offset does to Contextformer's own scores is measured in [drought_check.md](drought_check.md).

## Video-prediction baselines, OOD-t (paper: Table 2), task H1

| Model | Paper R² | Ours R² | Paper RMSE | Ours RMSE | Paper NSE | Ours NSE | Paper \|bias\| | Ours \|bias\| | Paper RMSE 25 d | Ours RMSE 25 d |
|---|---|---|---|---|---|---|---|---|---|---|
| ConvLSTM | 0.58 ± 0.01 | 0.579 ± 0.006 | 0.16 ± 0.00 | 0.163 ± 0.003 | -0.13 ± 0.02 | -0.133 ± 0.024 | 0.11 ± 0.00 | 0.111 ± 0.004 | 0.11 ± 0.00 | 0.106 ± 0.004 |
| PredRNN | 0.62 ± 0.00 | 0.616 ± 0.005 | 0.15 ± 0.00 | 0.147 ± 0.001 | 0.03 ± 0.00 | 0.035 ± 0.001 | 0.10 ± 0.00 | 0.097 ± 0.002 | 0.10 ± 0.00 | 0.104 ± 0.002 |
| SimVP | 0.60 ± 0.00 | 0.597 ± 0.005 | 0.15 ± 0.00 | 0.146 ± 0.001 | 0.03 ± 0.01 | 0.026 ± 0.008 | 0.09 ± 0.00 | 0.095 ± 0.001 | 0.10 ± 0.00 | 0.105 ± 0.001 |

Ours: mean ± standard deviation over the seeds 42, 97 and 27.

## Retrained Earthformer (paper: Tables 2 and 6), task X1

The Earthformer of the paper's "this study" block is not in `model_weights.zip`. Its code and weights are on branch `earthnet2021x` of `gaozhihan/earth-forecasting-transformer` (commit `009d911e`, checkpoint `earthformer_earthnet2021x_cond.pt`, configuration `earthformer_earthnet2021x_cond_v1.yaml`). [runpod/ef_predict.py](../runpod/ef_predict.py) builds the model from that configuration, loads the weights strictly (every weight must match), predicts NDVI for a test split with that repository's own data loader, and writes the 20 target steps in the format of `earthnet-models-pytorch`. The authors' `eval.py` then scores them unchanged.

| Split | Paper R² | Ours | Paper RMSE | Ours | Paper NSE | Ours | Paper \|bias\| | Ours | Paper RMSE 25 d | Ours |
|---|---|---|---|---|---|---|---|---|---|---|
| OOD-t (Table 2) | 0.52 | 0.516 | 0.16 | 0.157 | -0.13 | -0.125 | 0.10 | 0.103 | 0.09 | 0.094 |
| OOD-st (Table 6) | 0.47 | 0.470 | 0.16 | 0.165 | n.a. | -0.242 | n.a. | 0.109 | n.a. | 0.100 |
| OOD-s (Table 6) | 0.47 | 0.470 | 0.15 | 0.152 | n.a. | 0.030 | n.a. | 0.086 | n.a. | 0.092 |

- **One model:** the paper reports a single Earthformer, without seeds; the result files are named `earthformer_retrained_seed0_*`.
- **Run:** 23 December 2026, RunPod pod with an NVIDIA RTX 3070 (8 GB), test batch size 1. Inference took 8 minutes on OOD-t, 31 minutes on OOD-st and 47 minutes on OOD-s.
- **Environment:** a separate Python 3.10 environment, set up by [runpod/ef_setup.sh](../runpod/ef_setup.sh), with torch 1.13.1, pytorch-lightning 1.7.7, torchmetrics 0.7.3, omegaconf 2.3.0 and einops 0.6.1. It also needs setuptools: torchmetrics 0.7.3 imports `pkg_resources`, which new virtual environments no longer include.
- **Score folder:** the OOD-t score folder is in the shared Drive folder `greenearthnet-repro/scores/earthformer_retrained_seed0/ood-t_chopped/`, for its outperformance in Table 2 and Fig. 9 (task A4).

## EarthNet2021 models, OOD-t (paper: Table 2), task X1

Three models that other teams trained for the earlier EarthNet2021 challenge. They predict satellite bands, and NDVI is computed from the predicted red and near-infrared. Nothing was retrained.

| Model | R² | RMSE | NSE | \|bias\| | Outperformance | RMSE, first 25 days |
|---|---|---|---|---|---|---|
| ConvLSTM, paper | 0.51 | 0.18 | -0.37 | 0.12 | 43.9% | 0.12 |
| ConvLSTM, ours | 0.507 | 0.181 | -0.368 | 0.123 | 42.9% | 0.124 |
| SGED-ConvLSTM, paper | 0.53 | 0.19 | -0.33 | 0.14 | 45.8% | 0.11 |
| SGED-ConvLSTM, ours | 0.529 | 0.194 | -0.331 | 0.135 | 45.7% | 0.109 |
| Earthformer, paper | 0.49 | 0.17 | -0.27 | 0.12 | 47.2% | 0.11 |
| Earthformer, ours | 0.488 | 0.170 | -0.273 | 0.117 | 46.2% | 0.112 |

- **Match:** every score agrees with the paper to its two decimals, and outperformance is within 1 point. As in the paper, all three are below climatology in R² and below the models trained on GreenEarthNet.
- **Weights:** ConvLSTM is from `dcodrut/weather2land` (commit `688cdd9`) and SGED-ConvLSTM from `rudolfwilliam/satellite_image_forecasting` (commit `86d8143`). The official link to the Earthformer weights returns "access denied", so we used the Internet Archive's copy of that link from 17 May 2025. Its SHA-1 equals the one in the archive's index, and every weight fits the published model.
- **Data:** the converter in the authors' `earthnet` package turns each cube into the EarthNet2021 format. The remaining input steps follow each repository's data loader.
- **An open choice for SGED-ConvLSTM:** the paper does not say what goes into its mask channel. The converter gives clouds only, and that is the result above. Its training code also marks pixels without vegetation; doing the same here gives R² 0.473 and outperformance 38.0%, further from the paper. We chose the first version as the main one before the full run.
- **Run:** 23 December 2026, Modal, 8 T4 GPUs, 3 to 6 minutes per season, with [modal/x1_earthformer_en21.py](../modal/x1_earthformer_en21.py) and [modal/x1_convlstm_en21.py](../modal/x1_convlstm_en21.py). Files: `results/*_en21_seed0_*`.

## Outperformance of climatology, OOD-t (paper: Tables 2 and 4, Fig. 9), task A4

How often does a model do better than simply expecting an average year?

Share of samples (a location and land cover pair, 729 in total) where a model beats climatology on at least 3 of the 4 metrics by more than the authors' thresholds. Climatology is the second version of task A3.

| Model | Seeds | Paper | Ours | Difference (points) |
|---|---|---|---|---|
| Contextformer-6M | 3 | 66.8% ± 0.3 | 67.1% ± 0.6 | +0.3 |
| Contextformer-16M | 3 | 67.3% | 66.7% ± 0.4 | -0.6 |
| PredRNN | 3 | 64.7% ± 1.2 | 64.7% ± 1.7 | 0.0 |
| SimVP | 3 | 64.1% ± 1.0 | 63.8% ± 0.3 | -0.3 |
| Earthformer (retrained) | 1 | 56.5% | 55.6% | -0.9 |
| ConvLSTM | 3 | 53.1% ± 1.2 | 52.3% ± 1.2 | -0.8 |
| Ablation: w/ last pixel V̂0 | 1 | 65.1% | 66.0% | +0.9 |
| Ablation: PVT encoder | 1 | 62.3% | 62.6% | +0.3 |
| Ablation: w/ cloud mask token | 1 | 61.8% | 62.1% | +0.3 |
| Ablation: w/ learned V̂0 | 1 | 60.6% | 57.9% | -2.7 |
| Ablation: MLP vision encoder | 1 | 58.3% | 58.4% | +0.1 |
| Ablation: PVT encoder (frozen) | 1 | 46.1% | 45.1% | -1.0 |

- **Match:** 11 of the 12 models are within 1 point of the paper. The exception is the ablation with learned V̂0 (-2.7), which we cannot explain.
- **Effect of the cubes:** against the first climatology of task A3, the same scores gave 1.5 to 4.5 points less than the paper. The builder settings of the rebuilt cubes explain most of that gap.
- **Ranking:** the order of the five models of Table 2 is the same as in the paper. Contextformer-6M and 16M are level within the spread of the seeds; the paper has 16M ahead by 0.5 points.
- **Fig. 9:** varying one threshold at a time from 0 to 0.1 keeps Contextformer first, PredRNN second and SimVP third at all 84 settings. Earthformer and ConvLSTM swap places at 26 of them, at strict RMSE and |bias| thresholds.

![Outperformance against climatology for a range of thresholds](../figures/fig9_outperformance.png)

- **Run:** 23 December 2026, Google Colab CPU, with [a4_outperformance_colab.ipynb](../a4_outperformance_colab.ipynb), [local/run_outperformance.py](../local/run_outperformance.py) and [figures/fig9_outperformance.py](../figures/fig9_outperformance.py). The scores come from the authors' `summarize_scores`, unchanged. Two runs repeated on a laptop gave the same values. Per-seed values are in [results/outperformance_oodt.csv](../results/outperformance_oodt.csv).

## Local time-series models, OOD-t (paper: Table 2), task A7

Kalman filter, LightGBM and Prophet, trained on the history of one pixel and run with the authors' own functions. **These are scores on a sample:** 13,511 of the 2,112,698 scored forecasts (one pixel in one season).

| Model | R² | RMSE | NSE | \|bias\| | Outperformance | RMSE, first 25 days |
|---|---|---|---|---|---|---|
| Kalman filter, paper | 0.41 | 0.19 | -0.57 | 0.13 | 27.0% | 0.16 |
| Kalman filter, ours (sample) | 0.360 | 0.197 | -0.644 | 0.133 | 26.5% | 0.171 |
| LightGBM, paper | 0.51 | 0.17 | -0.22 | 0.12 | 42.2% | 0.11 |
| LightGBM, ours (sample) | 0.511 | 0.173 | -0.242 | 0.122 | 40.6% | 0.109 |
| Prophet, paper | 0.57 | 0.16 | -0.05 | 0.11 | 60.6% | 0.13 |
| Prophet, ours (sample) | 0.575 | 0.159 | -0.068 | 0.109 | 55.1% | 0.129 |

- **Sample:** up to 20 random forecasts (seed 0) from each of the 729 pairs of location and land cover. The paper averages over these pairs first, so each keeps its weight.
- **Check of the sample:** Contextformer-6M (seed 42) on the same forecasts gets R² 0.620 and RMSE 0.140 (all pixels: 0.618 and 0.141), and climatology 0.584 and 0.182 (0.582 and 0.181). Outperformance suffers more: over 40 other samples of this size, Contextformer gets 65.3% ± 0.8 on average, against 66.9% on all pixels.
- **Match:** LightGBM and Prophet are within 0.025 of the paper on R², RMSE, NSE and |bias|, and LightGBM's outperformance is within 2 points. The ranking Prophet, LightGBM, Kalman is the same, and Prophet is still the strongest of the three.
- **Gaps:** the Kalman filter has a lower R² (0.36 against 0.41), and Prophet's outperformance is 5.5 points lower. The sample accounts for only a part of the second gap. We cannot explain the rest. Possible causes we did not test are the rebuilt history of the pixels and the library versions, which the authors do not state.
- **Weather:** the public cubes hold only 150 days of weather, so the history comes from E-OBS. Version 26.0e agrees with the published 2021 values after rounding (95 to 100% of the days, depending on the variable). It ends in June 2022, so 2022 comes from version 27.0e. On all days covered by a published cube, including every forecast period, the published values are used.
- **Run:** 23 December 2026, Modal, about 30 minutes, about $3 of free credit, no failed forecast, with [modal/a7_local_models.py](../modal/a7_local_models.py) and [modal/a7_table2.py](../modal/a7_table2.py) (darts 0.24.0, LightGBM 3.3.5, Prophet 1.1.2). Values with intervals: [results/table2_local_models_sample.csv](../results/table2_local_models_sample.csv).
