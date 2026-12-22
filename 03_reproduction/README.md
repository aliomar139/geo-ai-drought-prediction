# Reproduction: Contextformer on the OOD-t test set

This folder reproduces the Contextformer row of Table 2 in Benson et al. (CVPR 2024) and the weather comparison of Fig. 4.
The authors' pretrained models are run on the main test set, OOD-t (1,904 minicubes, same locations as validation, years 2021–2022),
and scored with the authors' own scoring code.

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
| Persistence, ours | 0.0000 | 0.2265 | -1.2755 | 0.1683 | 21.0% | 0.0875 | Done |
| Climatology, paper | 0.58 | 0.18 | -0.34 | 0.13 | | 0.16 | |
| Climatology, ours | 0.5828 | 0.1806 | -0.2511 | 0.1315 | | 0.1538 | Done; NSE differs |
| Previous year, paper | 0.56 | 0.20 | -0.40 | 0.14 | 19.3% | 0.18 | |
| Previous year, ours | 0.5648 | 0.1995 | -0.4506 | 0.1430 | 15.2% | 0.1854 | Done; NSE and outperformance differ |

Persistence (task A1) was run on 22 December 2026 on a Windows laptop (8 worker processes, 6 minutes) with the same pinned data stack as the notebook, using `local/download.py` and `local/run_persistence.py`. Persistence is deterministic, so it has no seeds.

Climatology and previous year need full 2017–2022 cubes for each OOD-t location (`iidx/`), which are not public. Task A2 rebuilds them with the authors' cube builder; the scripts, the check that rebuilt cubes match the public ones, and the run log are in [kaggle/](kaggle/README.md).

Climatology and previous year (task A3) were run on 22 December 2026 as a Kaggle CPU kernel (4 cores, 124 minutes for the three baselines), on all 238 locations and 1,904 test cubes. The kernel also recomputed persistence, with the same scores as on the laptop. Outperformance is measured against our climatology. All three baselines are deterministic, so in `summary_oodt.csv` they have a single value in the `mean` column.

**Comparison with the paper.** R², RMSE and |bias| agree with the paper to its two decimals for all three baselines. The first-25-day RMSE of climatology (0.154 against 0.16) and previous year (0.185 against 0.18) is within 0.01. Larger gaps:

| Quantity | Paper | Ours |
|---|---|---|
| Climatology NSE | -0.34 | -0.25 |
| Previous year NSE | -0.40 | -0.45 |
| Previous year outperformance | 19.3% | 15.2% |
| Persistence outperformance | 21.8% | 21.0% |

The likely source is the input: our `iidx/` cubes are rebuilt, not the authors' originals, and persistence, which does not use them, matches on every metric except outperformance, which is measured against climatology. NSE divides by the variance of each pixel's NDVI, so it can react strongly to small changes where NDVI varies little. We have not tested this explanation: it would need the authors' original cubes. Outperformance values in task A4 use the same climatology and carry the same caveat.

## How to run

Open the notebook in Colab, choose a T4 GPU runtime and run the cells from top to bottom. Nothing is needed besides a Google account.

| Step | Time on a free T4 |
|---|---|
| Environment (cell 3) | about 3.5 minutes |
| One model on OOD-t (inference) | about 12 minutes |
| Scoring one model | about 8.5 minutes |
| All six runs | about 2 hours |

Downloads: pretrained weights 2.3 GB (Zenodo), OOD-t test set 6.3 GB (Hugging Face).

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
- **Baselines (track A):** persistence ran on a laptop instead of Colab; the scoring functions are the authors', unchanged. Climatology and previous year use `iidx/` cubes rebuilt with `earthnet-minicuber` (commit `2e29d21`, Sentinel-2 from Microsoft Planetary Computer, the authors' settings), not the authors' original cubes. To fit in memory they are built one calendar year at a time on the same 5-day date grid; this was checked to give identical values. See [kaggle/README.md](kaggle/README.md).

## Not covered

- **Outperformance score** (66.8% in the paper): it compares each model with the climatology baseline. The authors' `model_pixelwise/climatology.py` reads full time-series minicubes from a folder `iidx`, which is not part of the public dataset. Track A rebuilt these cubes and scored climatology (tasks A2, A3); the score for Contextformer follows in task A4.
- **Other test sets** (OOD-s, OOD-st), the other models of Table 2 and the ablations of Tables 3 and 4.
- **Training from scratch:** the paper trains for 100 epochs with batch size 32 on two A100 GPUs.
