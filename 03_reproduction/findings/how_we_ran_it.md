# How we ran it: machines, versions, changes to the authors' setup

**In short:** to repeat the main result, open the notebook in Colab and run it from top to bottom (about 25 minutes for one model, 2 hours for all six runs). The rest of this page is for the report's setup section and for anyone rerunning the other models.

## How to run

Open the notebook in Colab, choose a T4 GPU runtime and run the cells from top to bottom. Nothing is needed besides a Google account.

| Step | Time on a free T4 |
|---|---|
| Environment (cell 3) | about 3.5 minutes |
| One model on OOD-t (inference) | about 12 minutes |
| Scoring one model | about 8.5 minutes |
| All six runs | about 2 hours |

Downloads: pretrained weights 2.3 GB (Zenodo), OOD-t test set 6.3 GB (Hugging Face).

## On a GPU pod (track H)

On a Linux machine with an NVIDIA GPU (we used a RunPod RTX 3090), copy [runpod/](../runpod/) to `/workspace/geo` and run:

```bash
bash setup.sh                                              # environment, weights, OOD-t (about 9 minutes)
bash run_queue.sh /workspace/geo/runs_oodt.txt ood-t_chopped   # the 43 runs of runs_oodt.txt
bash fix_simvp_shuffle.sh                                  # SimVP spatial shuffle (see the last section)
bash h5.sh                                                 # Table 5: OOD-st and OOD-s
bash ef_setup.sh && bash ef_run.sh ood-t_chopped           # retrained Earthformer (task X1), any split
bash h6.sh                                                 # supplement Table 6: ConvLSTM, PredRNN, SimVP on OOD-st and OOD-s
bash shuffle_probe.sh                                      # batch-size test of the spatial shuffle (needs OOD-t)
```

Results go to `out/scores/<model>_<variant>_seed<seed>/<split>/`, with one line per run in `out/runs.log`. Runs whose scores exist are skipped, so the queue can be restarted.

## When and where the runs happened

The first six runs (Contextformer-6M with and without weather, three seeds each) ran on 21 December 2026 on Google Colab, with a Tesla T4 (15 GB), 2 CPU cores and 12.7 GB of RAM. The times of the other tasks are next to their results.

The rest of this section covers tasks H1 to H6: every other checkpoint in the authors' `model_weights.zip`, run on OOD-t and scored with the same code as the notebook; Contextformer-6M on OOD-s and OOD-st, and ConvLSTM, PredRNN and SimVP on OOD-s and OOD-st.

- **First pod:** 23 December 2026, RunPod pod with an NVIDIA RTX 3090 (24 GB), 27 CPU cores and Ubuntu 24.04, using the scripts in [runpod/](../runpod/). The 43 runs took 1 h 25 min: inference 115 s per run (median, range 85 to 222 s) and scoring 82 s (median), with the scoring of one run overlapping the inference of the next. The six Table 5 runs followed (09:00 to 09:40 UTC including downloads). Every run is listed with its times in [runpod/runs.log](../runpod/runs.log).
- **Second pod (tasks H6 and X1, and the shuffle test):** 23 December 2026, 10:50 to 20:35 UTC, RunPod pod with an NVIDIA RTX 3070 (8 GB) and 18 CPU cores. Every run is listed with its times in [runpod/runs_pod2.log](../runpod/runs_pod2.log).
- **Contextformer reruns:** the six Contextformer runs of the notebook (with and without weather) were run again on the pod to keep their per-pixel scores. Their metrics agree with the notebook runs to within 0.0001 on R², RMSE, NSE, \|bias\| and RMSE over the first 25 days, so `results/` holds them once.
- **Third pod (task E1, drought and offset check):** 24 December 2026, 08:25 to 09:28 UTC, RunPod pod with an NVIDIA RTX 4000 Ada (20 GB) and 9 CPU cores, about $0.31. Runs and times are in [runs_pod3.log](../runpod/runs_pod3.log), the commands in [drought_check.md](drought_check.md).
- **Per-pixel scores:** the score folders of the 21 runs in Tables 2 and 4 are in the shared Drive folder `greenearthnet-repro/scores/<model>_<variant>_seed<seed>/ood-t_chopped/` for task A4. The Contextformer-6M seed 42 predictions for the three OOD-t locations nearest to Oradea (Fig. 3) are in `greenearthnet-repro/preds/` for task A5, and the OOD-st score folder of Contextformer-6M seed 42 (Fig. 7) is under `greenearthnet-repro/scores/contextformer_contextformer6M_seed42/ood-st_chopped/`. The other score folders were not kept: the shared Drive has no room for them, and any run can be repeated with the scripts in [runpod/](../runpod/) in about 3 minutes. A second pod session added the OOD-st score folder of PredRNN seed 42 (Fig. 8: R² 0.573, RMSE 0.150) and the OOD-t score folder of the retrained Earthformer (task X1), in the same place.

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
- **Baselines (track A):** persistence ran on a laptop instead of Colab; the scoring functions are the authors', unchanged. Climatology and previous year use cubes rebuilt with `earthnet-minicuber` (commit `2e29d21`, Sentinel-2 from Microsoft Planetary Computer), not the authors' original cubes. Two options of the builder are turned off to match the published cubes, failed downloads are retried instead of being saved as blank pixels, and where tiles overlap the one covering most of the area is used. See [modal/README.md](../modal/README.md) and, for the first set, [kaggle/README.md](../kaggle/README.md).
- **Local time-series models (track A):** scored on a sample of pixels, with rebuilt cubes and separately downloaded E-OBS weather. The authors' functions are unchanged.
- **Track H on RunPod:** the environment is built with `uv` (Python 3.10) and the same pinned versions, plus `bottleneck` 1.3.7. Each config is copied with only `num_workers` (32 to 10) and, for Contextformer-16M, the test batch size (8 to 4) changed; neither affects the results. Scoring uses the authors' `eval.py` functions with 14 worker processes.
- **SimVP, spatial shuffle:** the published config `simvp/spatialshuffle/seed=42.yaml` sets `encdec_filtersize: 3`, but the published checkpoint has 5 × 5 kernels and does not load with it. Our copy of the config sets 5 ([runpod/fix_simvp_shuffle.sh](../runpod/fix_simvp_shuffle.sh)); nothing else is changed.
