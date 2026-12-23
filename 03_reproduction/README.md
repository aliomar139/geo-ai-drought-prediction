# Reproduction: Contextformer on the OOD-t test set

This folder reproduces the Contextformer row of Table 2 in Benson et al. (CVPR 2024) and the weather comparison of Fig. 4.
The authors' pretrained models are run on the main test set, OOD-t (1,904 minicubes, same locations as validation, years 2021–2022),
and scored with the authors' own scoring code.

The section [Other published models](#other-published-models-track-h) adds every other checkpoint the authors published (Table 2, Table 3, Table 4 and Fig. 4) and the Contextformer on the two other test sets (Table 5), run on a RunPod GPU pod with the scripts in [runpod/](runpod/).

- **Notebook:** [greenearthnet_oodt_reproduction.ipynb](greenearthnet_oodt_reproduction.ipynb)
  ([open in Colab](https://colab.research.google.com/github/aliomar139/geo-ai-drought-prediction/blob/main/03_reproduction/greenearthnet_oodt_reproduction.ipynb))
- **Results:** [results/](results/), one file per run in the format written by the authors' `eval.py`, plus [results/summary_oodt.csv](results/summary_oodt.csv)
- **Run:** 21 December 2026, Google Colab, Tesla T4 (15 GB), 2 CPU cores, 12.7 GB RAM

## Results

### Contextformer-6M, OOD-t (paper: Table 2)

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

### With and without weather, OOD-t (paper: Fig. 4)

The paper shows this comparison as a bar chart without numbers and states that using weather outperforms not using it on all metrics.
Our runs of the published no-weather models show the same:

| Metric | Contextformer-6M | Contextformer-6M, no weather |
|---|---|---|
| R² | 0.622 ± 0.004 | 0.563 ± 0.003 |
| RMSE | 0.141 ± 0.001 | 0.161 ± 0.005 |
| NSE | 0.090 ± 0.014 | -0.178 ± 0.056 |
| \|bias\| | 0.092 ± 0.000 | 0.107 ± 0.004 |
| RMSE, first 25 days | 0.083 ± 0.003 | 0.088 ± 0.001 |
| R², cropland | 0.646 ± 0.007 | 0.573 ± 0.003 |
| RMSE, cropland | 0.151 ± 0.001 | 0.174 ± 0.004 |

Values are mean ± standard deviation over the seeds 42, 97 and 27.

### Baselines, OOD-t (paper: Table 2), track A

| Model | R² | RMSE | NSE | \|bias\| | Outperformance | RMSE, first 25 days | Status |
|---|---|---|---|---|---|---|---|
| Persistence, paper | 0.00 | 0.23 | -1.28 | 0.17 | 21.8% | 0.09 | |
| Persistence, ours | 0.0000 | 0.2265 | -1.2755 | 0.1683 | 21.5% | 0.0875 | Done |
| Climatology, paper | 0.58 | 0.18 | -0.34 | 0.13 | | 0.16 | |
| Climatology, ours | 0.5824 | 0.1809 | -0.3441 | 0.1327 | | 0.1570 | Done |
| Previous year, paper | 0.56 | 0.20 | -0.40 | 0.14 | 19.3% | 0.18 | |
| Previous year, ours | 0.5640 | 0.1959 | -0.3992 | 0.1391 | 19.3% | 0.1818 | Done |

Persistence (task A1) was run on 22 December 2026 on a Windows laptop (8 worker processes, 6 minutes) with the same pinned data stack as the notebook, using `local/download.py` and `local/run_persistence.py`. Persistence is deterministic, so it has no seeds.

Climatology and previous year need full 2017–2022 cubes for each OOD-t location (`iidx/`), which are not public. Task A2 rebuilds them with the authors' cube builder; the scripts, the check that rebuilt cubes match the public ones, and the run log are in [kaggle/](kaggle/README.md).

Climatology and previous year (task A3) were scored twice on all 238 locations and 1,904 test cubes. All baselines are deterministic, so in `summary_oodt.csv` they have a single value in the `mean` column.

1. **First set of cubes** (22 December 2026, Kaggle): built with the current cube builder. R², RMSE and |bias| matched the paper, but NSE and outperformance did not.
2. **Second set of cubes** (23 December 2026, Modal): built with two builder options turned off, because the rebuilt images then match the published test cubes better. The settings were chosen by comparing images, before any score was computed. These are the values in the table above and in `results/`.

| Quantity | Paper | First set | Second set |
|---|---|---|---|
| Climatology NSE | -0.34 | -0.25 | -0.34 |
| Climatology RMSE, first 25 days | 0.16 | 0.154 | 0.157 |
| Previous year NSE | -0.40 | -0.45 | -0.40 |
| Previous year outperformance | 19.3% | 15.2% | 19.3% |

**Why the sets differ.** Since 25 January 2022, Sentinel-2 images carry an offset of +0.1 in reflectance. The published 2022 cubes still contain it, while the current builder removes it. The builder also got an option to enlarge images before the cloud mask, which our first set used. Both changes to the builder date from March 2023. Details and checks are in [modal/README.md](modal/README.md).

**Effect on the published test set.** With the offset, NDVI in the 2022 test cubes is lower than in earlier years for a technical reason, not because of the vegetation. Our second set repeats this on purpose, to reproduce the paper.

## Other published models (track H)

Tasks H1 to H6 of [REPRODUCTION_PLAN.md](REPRODUCTION_PLAN.md): every other checkpoint in the authors' `model_weights.zip`, run on OOD-t and scored with the same code as above, Contextformer-6M on OOD-s and OOD-st, and ConvLSTM, PredRNN and SimVP on OOD-s and OOD-st.

- **Run:** 23 December 2026, RunPod pod with an NVIDIA RTX 3090 (24 GB), 27 CPU cores and Ubuntu 24.04, using the scripts in [runpod/](runpod/). The 43 runs took 1 h 25 min: inference 115 s per run (median, range 85 to 222 s) and scoring 82 s (median), with the scoring of one run overlapping the inference of the next. The six Table 5 runs followed (09:00 to 09:40 UTC including downloads). Every run is listed with its times in [runpod/runs.log](runpod/runs.log).
- **Second pod (tasks H6 and X1, and the shuffle test):** 23 December 2026, 10:50 to 20:35 UTC, RunPod pod with an NVIDIA RTX 3070 (8 GB) and 18 CPU cores. Every run is listed with its times in [runpod/runs_pod2.log](runpod/runs_pod2.log).
- **Contextformer reruns:** the six Contextformer runs of the notebook (with and without weather) were run again on the pod to keep their per-pixel scores. Their metrics agree with the notebook runs to within 0.0001 on R², RMSE, NSE, \|bias\| and RMSE over the first 25 days, so the result files above are not duplicated.
- **Per-pixel scores:** the score folders of the 21 runs in Tables 2 and 4 are in the shared Drive folder `greenearthnet-repro/scores/<model>_<variant>_seed<seed>/ood-t_chopped/` for task A4. The Contextformer-6M seed 42 predictions for the three OOD-t locations nearest to Oradea (Fig. 3) are in `greenearthnet-repro/preds/` for task A5, and the OOD-st score folder of Contextformer-6M seed 42 (Fig. 7) is under `greenearthnet-repro/scores/contextformer_contextformer6M_seed42/ood-st_chopped/`. The other score folders were not kept: the shared Drive has no room for them, and any run can be repeated with the scripts in [runpod/](runpod/) in about 3 minutes. A second pod session added the OOD-st score folder of PredRNN seed 42 (Fig. 8: R² 0.573, RMSE 0.150) and the OOD-t score folder of the retrained Earthformer (task X1 below), in the same place.

### Video-prediction baselines, OOD-t (paper: Table 2), task H1

| Model | Paper R² | Ours R² | Paper RMSE | Ours RMSE | Paper NSE | Ours NSE | Paper \|bias\| | Ours \|bias\| | Paper RMSE 25 d | Ours RMSE 25 d |
|---|---|---|---|---|---|---|---|---|---|---|
| ConvLSTM | 0.58 ± 0.01 | 0.579 ± 0.006 | 0.16 ± 0.00 | 0.163 ± 0.003 | -0.13 ± 0.02 | -0.133 ± 0.024 | 0.11 ± 0.00 | 0.111 ± 0.004 | 0.11 ± 0.00 | 0.106 ± 0.004 |
| PredRNN | 0.62 ± 0.00 | 0.616 ± 0.005 | 0.15 ± 0.00 | 0.147 ± 0.001 | 0.03 ± 0.00 | 0.035 ± 0.001 | 0.10 ± 0.00 | 0.097 ± 0.002 | 0.10 ± 0.00 | 0.104 ± 0.002 |
| SimVP | 0.60 ± 0.00 | 0.597 ± 0.005 | 0.15 ± 0.00 | 0.146 ± 0.001 | 0.03 ± 0.01 | 0.026 ± 0.008 | 0.09 ± 0.00 | 0.095 ± 0.001 | 0.10 ± 0.00 | 0.105 ± 0.001 |

Ours: mean ± standard deviation over the seeds 42, 97 and 27.

### With and without weather, all four models, OOD-t (paper: Fig. 4), task H2

| Model | R² with | R² without | RMSE with | RMSE without | NSE with | NSE without | \|bias\| with | \|bias\| without |
|---|---|---|---|---|---|---|---|---|
| ConvLSTM | 0.579 ± 0.006 | 0.395 ± 0.015 | 0.163 ± 0.003 | 0.200 ± 0.001 | -0.133 ± 0.024 | -0.775 ± 0.031 | 0.111 ± 0.004 | 0.138 ± 0.001 |
| PredRNN | 0.616 ± 0.005 | 0.574 ± 0.015 | 0.147 ± 0.001 | 0.163 ± 0.006 | 0.035 ± 0.001 | -0.193 ± 0.068 | 0.097 ± 0.002 | 0.110 ± 0.008 |
| SimVP | 0.597 ± 0.005 | 0.482 ± 0.015 | 0.146 ± 0.001 | 0.173 ± 0.001 | 0.026 ± 0.008 | -0.360 ± 0.012 | 0.095 ± 0.001 | 0.116 ± 0.001 |
| Contextformer | 0.622 ± 0.004 | 0.563 ± 0.003 | 0.141 ± 0.001 | 0.161 ± 0.005 | 0.090 ± 0.014 | -0.178 ± 0.056 | 0.092 ± 0.000 | 0.107 ± 0.004 |

Mean ± standard deviation over the seeds 42, 97 and 27. The Contextformer values come from the RunPod reruns; they differ from the notebook runs above by less than 0.0001 on every metric in this table.

### Spatial shuffle, OOD-t (paper: Table 3), task H3

| Model | Paper R², original | Ours | Paper R², shuffled | Ours | Paper difference | Ours |
|---|---|---|---|---|---|---|
| 1x1 LSTM | 0.53 | 0.53 | 0.53 | 0.53 | +0.00 | -0.00 |
| Next-frame UNet | 0.51 | 0.51 | 0.48 | 0.42 | -0.03 | -0.08 |
| Next-cuboid UNet | 0.56 | 0.56 | 0.43 | 0.43 | -0.13 | -0.13 |
| ConvLSTM | 0.58 | 0.58 | 0.46 | 0.46 | -0.12 | -0.12 |
| PredRNN | 0.62 | 0.61 | 0.45 | 0.45 | -0.17 | -0.16 |
| SimVP | 0.60 | 0.60 | 0.49 | 0.49 | -0.11 | -0.12 |
| Contextformer | 0.62 | 0.62 | 0.55 | 0.51 | -0.07 | -0.11 |

Seed 42 only, as in the paper.

### Contextformer ablations, OOD-t (paper: Table 4), task H4

| Ablation | Paper R² | Ours R² | Paper RMSE | Ours RMSE |
|---|---|---|---|---|
| MLP vision encoder | 0.58 | 0.58 | 0.15 | 0.15 |
| PVT encoder (frozen) | 0.57 | 0.57 | 0.17 | 0.17 |
| PVT encoder | 0.62 | 0.62 | 0.15 | 0.15 |
| w/ cloud mask token | 0.61 | 0.61 | 0.16 | 0.15 |
| w/ learned V̂0 | 0.62 | 0.62 | 0.16 | 0.16 |
| w/ last pixel V̂0 | 0.62 | 0.62 | 0.15 | 0.14 |
| Contextformer-6M (3 seeds) | 0.62 | 0.62 ± 0.00 | 0.14 | 0.14 ± 0.00 |
| Contextformer-16M (3 seeds) | 0.61 | 0.61 ± 0.01 | 0.14 | 0.14 ± 0.00 |

Ablations: seed 42 only. The outperformance column of the paper's Table 4 is in the section on task A4 below.

### Unseen places (paper: Table 5), task H5

| Model | Paper OOD-s R² | Ours | Paper OOD-s RMSE | Ours | Paper OOD-st R² | Ours | Paper OOD-st RMSE | Ours |
|---|---|---|---|---|---|---|---|---|
| Contextformer-6M | 0.54 | 0.542 ± 0.002 | 0.15 | 0.152 ± 0.002 | 0.58 | 0.581 ± 0.003 | 0.14 | 0.144 ± 0.001 |

Mean ± standard deviation over the seeds 42, 97 and 27. OOD-st has 7,024 minicubes and OOD-s 10,536; one run took 9 minutes on OOD-st and 14 minutes on OOD-s. Per-season and per-land-cover values are in [results/summary_oodst.csv](results/summary_oodst.csv) and [results/summary_oods.csv](results/summary_oods.csv).

**Climatology on OOD-s and OOD-st** (task A6), on all 878 locations:

| Split | Paper R² | Ours | Paper RMSE | Ours |
|---|---|---|---|---|
| OOD-s | 0.50 | 0.494 | 0.15 | 0.151 |
| OOD-st | 0.56 | 0.561 | 0.19 | 0.189 |

Run on Modal on 23 December 2026 with cubes rebuilt like the second set of task A3; see [modal/README.md](modal/README.md).

### Retrained Earthformer (paper: Tables 2 and 6), task X1

The Earthformer of the paper's "this study" block is not in `model_weights.zip`. Its code and weights are on branch `earthnet2021x` of `gaozhihan/earth-forecasting-transformer` (commit `009d911e`, checkpoint `earthformer_earthnet2021x_cond.pt`, configuration `earthformer_earthnet2021x_cond_v1.yaml`). [runpod/ef_predict.py](runpod/ef_predict.py) builds the model from that configuration, loads the weights strictly (every weight must match), predicts NDVI for a test split with that repository's own data loader, and writes the 20 target steps in the format of `earthnet-models-pytorch`. The authors' `eval.py` then scores them unchanged.

| Split | Paper R² | Ours | Paper RMSE | Ours | Paper NSE | Ours | Paper \|bias\| | Ours | Paper RMSE 25 d | Ours |
|---|---|---|---|---|---|---|---|---|---|---|
| OOD-t (Table 2) | 0.52 | 0.516 | 0.16 | 0.157 | -0.13 | -0.125 | 0.10 | 0.103 | 0.09 | 0.094 |
| OOD-st (Table 6) | 0.47 | 0.470 | 0.16 | 0.165 | n.a. | -0.242 | n.a. | 0.109 | n.a. | 0.100 |
| OOD-s (Table 6) | 0.47 | 0.470 | 0.15 | 0.152 | n.a. | 0.030 | n.a. | 0.086 | n.a. | 0.092 |

- **One model:** the paper reports a single Earthformer, without seeds; the result files are named `earthformer_retrained_seed0_*`.
- **Run:** 23 December 2026, RunPod pod with an NVIDIA RTX 3070 (8 GB), test batch size 1. Inference took 8 minutes on OOD-t, 31 minutes on OOD-st and 47 minutes on OOD-s.
- **Environment:** a separate Python 3.10 environment, set up by [runpod/ef_setup.sh](runpod/ef_setup.sh), with torch 1.13.1, pytorch-lightning 1.7.7, torchmetrics 0.7.3, omegaconf 2.3.0 and einops 0.6.1. It also needs setuptools: torchmetrics 0.7.3 imports `pkg_resources`, which new virtual environments no longer include.
- **Score folder:** the OOD-t score folder is in the shared Drive folder `greenearthnet-repro/scores/earthformer_retrained_seed0/ood-t_chopped/`, for its outperformance in Table 2 and Fig. 9 (task A4).

### EarthNet2021 models, OOD-t (paper: Table 2), task X1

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
- **Run:** 23 December 2026, Modal, 8 T4 GPUs, 3 to 6 minutes per season, with [modal/x1_earthformer_en21.py](modal/x1_earthformer_en21.py) and [modal/x1_convlstm_en21.py](modal/x1_convlstm_en21.py). Files: `results/*_en21_seed0_*`.

### Other models on unseen places (paper: supplement Table 6), task H6

| Model | Paper OOD-s R² | Ours | Paper OOD-s RMSE | Ours | Paper OOD-st R² | Ours | Paper OOD-st RMSE | Ours |
|---|---|---|---|---|---|---|---|---|
| Climatology (task A6) | 0.50 | 0.494 | 0.15 | 0.151 | 0.56 | 0.561 | 0.19 | 0.189 |
| ConvLSTM | 0.47 | 0.503 ± 0.005 | 0.17 | 0.161 ± 0.001 | 0.52 | 0.546 ± 0.009 | 0.16 | 0.159 ± 0.002 |
| Earthformer (retrained, task X1) | 0.47 | 0.470 | 0.15 | 0.152 | 0.47 | 0.470 | 0.16 | 0.165 |
| PredRNN | 0.54 | 0.539 ± 0.009 | 0.15 | 0.149 ± 0.005 | 0.58 | 0.583 ± 0.010 | 0.15 | 0.147 ± 0.003 |
| SimVP | 0.50 | 0.502 ± 0.009 | 0.15 | 0.151 ± 0.002 | 0.54 | 0.544 ± 0.001 | 0.15 | 0.153 ± 0.002 |
| Contextformer-6M (task H5) | 0.54 | 0.542 ± 0.002 | 0.15 | 0.152 ± 0.002 | 0.58 | 0.581 ± 0.003 | 0.14 | 0.144 ± 0.001 |

Mean ± standard deviation over the seeds 42, 97 and 27; climatology and Earthformer are single runs.

- **Match:** every value agrees with the paper to its two decimals, with two exceptions. Climatology on OOD-s has R² 0.494 against 0.50, a gap of 0.006. ConvLSTM scores better than the paper on both splits (see the gaps below) and so comes level with SimVP instead of behind it. As in the paper, Contextformer and PredRNN are first, Earthformer is last, and on OOD-st climatology has a higher R² than every model except those two.
- **Run:** second pod (see above), with [runpod/h6.sh](runpod/h6.sh) and the run list [runpod/runs_h6.txt](runpod/runs_h6.txt). On OOD-st, inference took 11 to 15 minutes per run and scoring 8 to 10 minutes, overlapped with the next run. On OOD-s the predictions of two runs do not fit next to the data on the 60 GB disk, so the runs went one at a time: inference 12 to 19 minutes and scoring 6 to 9 minutes per run.
- **Score folders:** only the OOD-st folder of PredRNN seed 42 is kept (in the shared Drive folder, for Fig. 8). Per-season and per-land-cover values of every run are in [results/summary_oods.csv](results/summary_oods.csv) and [results/summary_oodst.csv](results/summary_oodst.csv).


### Outperformance of climatology, OOD-t (paper: Tables 2 and 4, Fig. 9), task A4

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

![Outperformance against climatology for a range of thresholds](figures/fig9_outperformance.png)

- **Run:** 23 December 2026, Google Colab CPU, with [a4_outperformance_colab.ipynb](a4_outperformance_colab.ipynb), [local/run_outperformance.py](local/run_outperformance.py) and [figures/fig9_outperformance.py](figures/fig9_outperformance.py). The scores come from the authors' `summarize_scores`, unchanged. Two runs repeated on a laptop gave the same values. Per-seed values are in [results/outperformance_oodt.csv](results/outperformance_oodt.csv).

### Figures 3, 5, 7 and 8, task A5

- **Fig. 3** ([figures/fig3_oradea.py](figures/fig3_oradea.py)): the cube is `MJJ21/minicube_226_34TET_46.98_21.74`. Its dates and cloudy gaps are those of the paper's figure, and the values of the single pixel read the same. Our prediction (Contextformer-6M, seed 42) starts to fall about one to two weeks earlier than the one in the paper; the paper does not say which seed it shows.
- **Fig. 5** ([figures/fig5_fig7b_skill.py](figures/fig5_fig7b_skill.py)): as in the paper, R² is lowest for July to September, and 2022 is mostly better than 2021 except in autumn. We draw box plots, the paper letter-value plots.
- **Fig. 7b** (same script): errors are similar for all landforms, as in the paper. The longer tail of large errors that the paper reports for flat terrain is not clear in ours.
- **Fig. 7a** ([figures/fig7a_fig8_maps.py](figures/fig7a_fig8_maps.py)): R² of Contextformer-6M (seed 42) per location on OOD-t and OOD-st. As in the paper, northern France and the Balkans do well (median 0.71 and 0.65; all locations: 0.61), and Poland and the Alps do worse (0.51 and 0.48).
- **Fig. 8** (same script): PredRNN (seed 42) per land cover. Cropland is predicted best (median R² 0.65) and forest worst (0.56).
- The maps come from the last step of [a4_outperformance_colab.ipynb](a4_outperformance_colab.ipynb); their data are in `figures/location_means_seed42.csv`.

![One cube near Oradea: target, prediction and difference](figures/fig3_oradea.png)
![R² per season and land cover](figures/fig5_season_landcover.png)
![RMSE per landform](figures/fig7b_landform.png)
![R² of Contextformer-6M per location](figures/fig7a_map.png)
![R² of PredRNN per location and land cover](figures/fig8_landcover_maps.png)

### Local time-series models, OOD-t (paper: Table 2), task A7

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
- **Run:** 23 December 2026, Modal, about 30 minutes, about $3 of free credit, no failed forecast, with [modal/a7_local_models.py](modal/a7_local_models.py) and [modal/a7_table2.py](modal/a7_table2.py) (darts 0.24.0, LightGBM 3.3.5, Prophet 1.1.2). Values with intervals: [results/table2_local_models_sample.csv](results/table2_local_models_sample.csv).

### Cloud mask on CloudSEN12 (paper: Table 1), task A8

The authors' published cloud mask (UNet on red, green, blue and near-infrared) and the masks it is compared with, on the 975 test images of [CloudSEN12](https://huggingface.co/datasets/csaybar/CloudSEN12-high). Nothing was trained.

| Mask | Precision (paper / ours) | Recall (paper / ours) | F1 (paper / ours) |
|---|---|---|---|
| Sen2Cor | 0.83 / 0.85 | 0.60 / 0.60 | 0.70 / 0.71 |
| FMask | 0.85 / 0.86 | 0.85 / 0.85 | 0.85 / 0.86 |
| KappaMask (L2A) | 0.74 / 0.75 | 0.88 / 0.87 | 0.81 / 0.81 |
| UNet RGBNir | 0.91 / 0.95 | 0.90 / 0.91 | 0.90 / 0.93 |
| UNet + Sen2Cor snow | 0.83 / 0.82 | 0.93 / 0.94 | 0.88 / 0.87 |
| UNet 13 bands | 0.94 / not run | 0.92 / not run | 0.93 / not run |

- **Definition:** the paper does not say how it computes these scores. We call a pixel faulty if it is thick cloud, thin cloud or shadow, and pool all pixels. We chose this among several definitions because it brings the three existing masks within 0.02 of the paper. We did not use the UNet rows for the choice.
- **UNet + Sen2Cor snow:** a pixel is usable only if the UNet calls it clear and its Sen2Cor class is in the list used by the scoring code (1, 2, 4, 5, 6, 7). Dropping only the snow class gives 0.88 / 0.92 / 0.90, which is further from the paper.
- **Gap:** the UNet alone scores higher than in the paper (F1 0.930, 95% interval 0.924 to 0.937, paper 0.90). We do not know why. Our numbers are for the published weights and the current public version of the dataset; the paper may have used others.
- **Conclusion:** the paper's point holds. The UNet with four bands is clearly better than Sen2Cor and FMask, and adding the Sen2Cor classes finds more faulty pixels but removes more good ones.
- **Not run:** the 13-band UNet, because the authors' download server did not respond. GreenEarthNet has only four bands, so that mask is not used in the dataset.
- **Run:** 23 December 2026, Modal, 8 CPU cores, 3 minutes, with [modal/a8_cloudmask.py](modal/a8_cloudmask.py) and [modal/a8_table1.py](modal/a8_table1.py). Values: [results/table1_cloudmask.csv](results/table1_cloudmask.csv).

### Carbon uptake at a flux tower (paper: Fig. 10), task A9, approximation

GPP is the carbon that plants take up. A line fitted between NDVI and the GPP measured at the Grillenburg tower (Germany) for 2017 to 2019 is used to estimate GPP later, first from observed NDVI, then from a PredRNN forecast. No code is published for this figure, so we rebuilt it from the text of supplement G.

| Result | Paper | Ours |
|---|---|---|
| From observed NDVI, January 2020 to April 2021, R² | 0.53 | 0.74 |
| From forecast NDVI, May to July 2021, R² | 0.21 | 0.07 |
| Forecast RMSE at 0–25 / 25–50 / 50–75 / 75–100 days | 1.0 / 3.0 / 2.5 / 5.0 | 1.2 / 4.2 / 3.1 / 5.6 |

![Measured and modelled carbon uptake at Grillenburg](figures/fig10_carbon.png)

- **Match:** the conclusion of the paper holds. The forecast is useful for the first 25 days and poor after 75, the errors follow the same pattern over time, and the forecast curve has the same shape. The exact R² values differ: ours is higher with observed NDVI and lower with the forecast.
- **R² here is the squared correlation,** as the paper defines it. It ignores errors in level, so it flatters the forecast. With the other common definition (1 minus the error divided by the variance), the forecast scores -2.76 for us and -1.60 for the paper's own curve: worse than using the mean of the period.
- **How we know the paper's settings:** the text does not give the GPP product or the averaging. The figure in the PDF is made of vector lines, so [figures/fig10_paper_check.py](figures/fig10_paper_check.py) reads the authors' curves. The measured one is the daytime product (`GPP_DT_VUT_REF`) averaged over the previous 30 days (correlation 0.9996), and the squared correlations of the curves are the printed 0.53 and 0.21.
- **First attempt:** before that check we used the nighttime product over 5 days and the other definition of R², which gave 0.50 and -2.04. It is kept as a row in [results/fig10_carbon.csv](results/fig10_carbon.csv).
- **What remains open:** the authors' cube of the site, their gap filling and which PredRNN seed they show are not published. An exponential fit brings the forecast R² to 0.18 but makes the RMSE worse.
- **Why the forecast fails after June:** daily GPP falls sharply in mid-June 2021 and then recovers. The meadow was probably mown, which a weather-driven forecast cannot know.
- **Our choices:** grassland is class 30 of ESA WorldCover 2020, NDVI is interpolated in time, and the forecast is the mean of three PredRNN seeds.
- **Tower data:** ICOS, Bernhofer et al. (2022), station DE-Gri, [hdl.handle.net/11676/sk8HgEHpNDg28eGf_O4W5eqr](https://hdl.handle.net/11676/sk8HgEHpNDg28eGf_O4W5eqr), CC BY 4.0. The file is not in this repository.
- **Run:** 23 December 2026, Modal, with [modal/a9_carbon.py](modal/a9_carbon.py) and [figures/fig10_carbon.py](figures/fig10_carbon.py).

### Gaps to the paper

Most values agree with the paper to its two decimals. Where they do not:

| Table | Run | Paper | Ours | Note |
|---|---|---|---|---|
| 3 | Contextformer, shuffled pixels, R² | 0.55 | 0.51 | The published config `contextformer/spatialshuffle` also sets `use_weather: False` and `predict_delta_max: True`, so it is not the 6M model with only the pixels shuffled. Run as published. |
| 3 | Next-frame UNet, shuffled pixels, R² | 0.48 | 0.42 | The unshuffled next-frame UNet matches (0.51), and the published shuffle config differs from it only by `spatial_shuffle: True`. Unexplained; see the note on shuffling below. |
| 2 | Kalman filter R² (sample) | 0.41 | 0.36 | Unexplained, see task A7. |
| 2 | Prophet outperformance (sample) | 60.6% | 55.1% | Partly an effect of the sample, see task A7. |
| 1 | UNet RGBNir F1 | 0.90 | 0.93 | Unexplained, see task A8. |
| Fig. 10 | GPP from observed / forecast NDVI, R² | 0.53 / 0.21 | 0.74 / 0.07 | Rebuilt without the authors' code; the error pattern matches, see task A9. |
| 4 | With cloud mask token, RMSE | 0.16 | 0.15 | R² matches. |
| 4 | With last-pixel V̂0, RMSE | 0.15 | 0.14 | R² matches. |
| 2 | PredRNN R² / SimVP \|bias\| | 0.62 / 0.09 | 0.616 / 0.095 | Gaps of 0.004 and 0.005, at the edge of the paper's rounding. |
| 6 | ConvLSTM, OOD-s, R² / RMSE | 0.47 / 0.17 | 0.503 / 0.161 | Ours is better on both. Unexplained: the same three checkpoints match Table 2 on OOD-t (R² 0.579 against 0.58), and the other models match Table 6 with the same scripts. |
| 6 | ConvLSTM, OOD-st, R² | 0.52 | 0.546 | As above; RMSE matches (0.159 against 0.16). |

**How the shuffle works.** In `earthnet-models-pytorch` the shuffled models permute pixels across the whole batch (`torch.randperm(B*H*W)`), so each pixel's neighbours come from all minicubes in the batch, not only its own. The permutation is drawn anew for every batch and `test.py` sets no random seed. A shuffled model's scores therefore depend on the test batch size and change slightly from run to run. We used the published test batch size (8). The published shuffle configs train with other batch sizes (24 for the next-frame UNet, 16 for Contextformer, 32 for ConvLSTM, SimVP and the 1x1 LSTM, 64 for the next-cuboid UNet, and 2 for PredRNN), so the mix of pixels seen at test time differs from training. To test whether this explains the gaps, we ran three shuffled models again on the second pod with [runpod/shuffle_probe.sh](runpod/shuffle_probe.sh):

| Shuffled model | First run (batch 8) | Rerun (batch 8) | Training batch size | Paper |
|---|---|---|---|---|
| Next-frame UNet | 0.424 | 0.420 | 0.406 (batch 24) | 0.48 |
| Contextformer | 0.508 | 0.507 | not run | 0.55 |

A new random draw changes R² by less than 0.005, so it explains neither gap, and the training batch size makes the next-frame UNet worse, not better. Contextformer was not run at its training batch size (16).

**The shuffled PredRNN and SimVP are larger models.** Their published shuffle configs also change the architecture: PredRNN uses 4 layers with 5 × 5 filters (2 layers with 3 × 3 in `predrnn1M`) and SimVP 128 hidden channels with depth 4 (64 and 2 in `simvp6M`). Their shuffled R² still matches the paper.

## How to run

Open the notebook in Colab, choose a T4 GPU runtime and run the cells from top to bottom. Nothing is needed besides a Google account.

| Step | Time on a free T4 |
|---|---|
| Environment (cell 3) | about 3.5 minutes |
| One model on OOD-t (inference) | about 12 minutes |
| Scoring one model | about 8.5 minutes |
| All six runs | about 2 hours |

Downloads: pretrained weights 2.3 GB (Zenodo), OOD-t test set 6.3 GB (Hugging Face).

### On a GPU pod (track H)

On a Linux machine with an NVIDIA GPU (the runs above used a RunPod RTX 3090), copy [runpod/](runpod/) to `/workspace/geo` and run:

```bash
bash setup.sh                                              # environment, weights, OOD-t (about 9 minutes)
bash run_queue.sh /workspace/geo/runs_oodt.txt ood-t_chopped   # the 43 runs of runs_oodt.txt
bash fix_simvp_shuffle.sh                                  # SimVP spatial shuffle (see below)
bash h5.sh                                                 # Table 5: OOD-st and OOD-s
bash ef_setup.sh && bash ef_run.sh ood-t_chopped           # retrained Earthformer (task X1), any split
bash h6.sh                                                 # supplement Table 6: ConvLSTM, PredRNN, SimVP on OOD-st and OOD-s
bash shuffle_probe.sh                                      # batch-size test of the spatial shuffle (needs OOD-t)
```

Results go to `out/scores/<model>_<variant>_seed<seed>/<split>/`, with one line per run in `out/runs.log`. Runs whose scores exist are skipped, so the queue can be restarted.

## Setup

| Item | Version |
|---|---|
| Authors' code | `vitusbenson/greenearthnet`, commit `a032963` (2024-06-12) |
| Model library | `earthnet-models-pytorch` v0.1.0 |
| Python | 3.10 |
| PyTorch | 1.13.1 (CUDA 11.7 build), torchvision 0.14.1 |
| PyTorch Lightning | 1.7.7, torchmetrics 0.7.3 |
| timm | 0.9.2 (segmentation-models-pytorch 0.3.3) |
| Data stack | numpy 1.23.5, pandas 1.5.3, xarray 2023.5.0, dask 2023.5.0 |
| Weights | Zenodo, DOI 10.5281/zenodo.10793870 (`model_weights.zip`, MD5 checked) |
| Data | Hugging Face `earthnet2021/greenearthnet`, split `ood-t_chopped`, downloaded with `earthnet` 0.4.0 |

## Differences from the authors' instructions

- **Environment:** built with pip and pinned versions, not conda. pip 24.0 is used because newer installers reject the package metadata of pytorch-lightning 1.7.7.
- **Data loading:** `num_workers` in the model config is set from 32 to 2, because the Colab machine has 2 CPU cores. This does not affect the results.
- **Scoring:** the functions of the authors' `eval.py` are called unchanged from a short script, with 2 worker processes and without a comparison directory. Run as a script, `eval.py` starts 20 processes and expects climatology scores to compare against.
- **Weights download:** fetched over 8 connections with `aria2c`, because a single connection to Zenodo is slow.
- **Baselines (track A):** persistence ran on a laptop instead of Colab; the scoring functions are the authors', unchanged. Climatology and previous year use cubes rebuilt with `earthnet-minicuber` (commit `2e29d21`, Sentinel-2 from Microsoft Planetary Computer), not the authors' original cubes. Two options of the builder are turned off to match the published cubes, failed downloads are retried instead of being saved as blank pixels, and where tiles overlap the one covering most of the area is used. See [modal/README.md](modal/README.md) and, for the first set, [kaggle/README.md](kaggle/README.md).
- **Local time-series models (track A):** scored on a sample of pixels, with rebuilt cubes and separately downloaded E-OBS weather. The authors' functions are unchanged.
- **Track H on RunPod:** the environment is built with `uv` (Python 3.10) and the same pinned versions, plus `bottleneck` 1.3.7. Each config is copied with only `num_workers` (32 to 10) and, for Contextformer-16M, the test batch size (8 to 4) changed; neither affects the results. Scoring uses the authors' `eval.py` functions with 14 worker processes.
- **SimVP, spatial shuffle:** the published config `simvp/spatialshuffle/seed=42.yaml` sets `encdec_filtersize: 3`, but the published checkpoint has 5 × 5 kernels and does not load with it. Our copy of the config sets 5 ([runpod/fix_simvp_shuffle.sh](runpod/fix_simvp_shuffle.sh)); nothing else is changed.

## Not covered

- **The weather-conditioning study of Fig. 6** (task X2): not done because of the cost. Only 2 of its 18 models have published weights. Training the other 16 would take roughly 1,500 to 2,000 GPU hours ($400 to $1,000), an estimate scaled up from our inference speed.
- **Training from scratch:** the paper trains for 100 epochs with batch size 32 on two A100 GPUs.
