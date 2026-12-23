# Pre-checks: GreenEarthNet / Contextformer (arXiv 2303.16198)

**Read this first:** these are our notes from before the reproduction. The data sizes, server quirks and the warning about the "extreme" split still hold. Two things turned out better than expected: we rebuilt the full cubes and the climatology baseline matches the paper, and the data also downloads from Hugging Face (`earthnet2021/greenearthnet`), which avoids the unreliable server. How we ran everything in the end is in [../03_reproduction/findings/how_we_ran_it.md](../03_reproduction/findings/how_we_ran_it.md).

Checked 17 Dec 2026, before setting up the reproduction. Sources: the paper PDF, [greenearthnet](https://github.com/vitusbenson/greenearthnet) (main), [earthnet-models-pytorch](https://github.com/earthnet2021/earthnet-models-pytorch) v0.1.0, [earthnet-toolkit](https://github.com/earthnet2021/earthnet-toolkit), the public data bucket (listed file by file), Zenodo record 10793870, and two sample cubes opened with xarray.

## Summary

| Question | Answer |
|---|---|
| Does the paper report results on the "extreme" split? | **No.** It uses only Val, OOD-t (main), OOD-s and OOD-st. |
| Is 2018 in the training data? | **Yes.** Train covers 2017–2020. 367 training cubes are from 2018 at the exact same pixel windows as extreme cubes, so the extreme split is **not unseen data**. |
| Does the extreme split exist and work with the code? | **Yes.** 3,972 cubes, 25.5 GB, same variables and cloud mask as the test sets. `test.py --track extreme_<march…july>` picks a 150-day window out of each 300-day cube. |
| Can the climatology baseline be reproduced? | **Yes, after rebuilding the cubes** (task A3). What we thought on 17 Dec: not exactly. `climatology.py` needs full multi-year cubes (`iidx/`, `test/`) that are not in the public bucket or on Zenodo. An approximation is possible (below). |
| Data sizes | Smaller than our earlier notes said: OOD-t is 6.3 GB, not 14 GB. |
| GPU (Kaggle 2×T4 / Colab) | Enough for inference. Main risks are the old software stack and session disk. |

## The data bucket

Public, no account: `https://s3.bgc-jena.mpg.de:9000/earthnet/earthnet2021x/<split>/…` (the toolkit maps `greenearthnet` to `earthnet2021x`).

| Split | Files | Size | Contents |
|---|---|---|---|
| `ood-t_chopped` | 1,904 | 6.3 GB | Main test. 238 cubes × 8 periods: MAM/MJJ/JAS/SON × 2021, 2022 |
| `val_chopped` | 952 | 3.2 GB | Same locations as OOD-t, year 2020 |
| `ood-s_chopped` | 10,536 | 32.3 GB | Spatial OOD, 2017–2019 |
| `ood-st_chopped` | 7,024 | 23.4 GB | Spatio-temporal OOD, 2021–22 |
| `extreme` | 3,972 | 25.5 GB | 2018, 4 Sentinel-2 tiles in northern Germany (32UMC/UNC/UPC/UQC, ~52°N 8–15°E), Jan–Nov |
| `train` | 23,816 | 80.4 GB | 2017–2020 (2018: 12,847 cubes) |
| `iid`, `ood`, `seasonal` | | ~14 GB each (iid, ood) | Older EarthNet2021-style splits, not used by the paper |

Model weights: `https://zenodo.org/records/10793870/files/model_weights.zip` (2.45 GB).

**Server quirk:** about 1 in 10 requests got an expired TLS certificate ("certificate has expired") while the rest were fine, so one node behind the address seems out of date. Any download script needs retries. The toolkit's `entk.download` does not retry, so a long download may crash partway.

## Extreme split: why it is not a clean drought test

- All 4 extreme tiles also appear in training.
- 420 training cubes come from those tiles during March–November 2018; 367 of them sit at the exact pixel windows of extreme cubes.
- So the model has already trained on the 2018 drought at those places. A good score would show it fits data it has seen, not that it forecasts an unseen drought.
- Usable only as a secondary result, with the overlap stated as a limitation.

## Better drought test: summer 2022 inside OOD-t

- 2022 was a major European drought year and is not in training (train ends 2020).
- OOD-t has the same 238 places in 2021 and 2022, split into periods (folders `MAM21` … `SON22`).
- `eval.py` already stores the period as `season` (the folder name) for every cube score, so comparing JAS22 with JAS21 is a group-by on the saved scores. No extra download.

## Climatology baseline

> **Superseded (22 Dec 2026):** we rebuilt the full cubes for the 238 OOD-t locations (task A2 in [../03_reproduction/REPRODUCTION_PLAN.md](../03_reproduction/REPRODUCTION_PLAN.md)) and did not need the two-year approximation below. OOD-t has 238 locations, not 237.

- The paper's climatology for each cube is the mean NDVI by day of year from **all other years** of a full multi-year cube at that location.
- Those full cubes (`iidx/` for OOD-t) are not public.
- Approximation: `val_chopped` (2020) and `ood-t_chopped` (2021, 2022) cover the same 237 locations. For each target year, average the other two years. That's only two years against the paper's longer record, so expect a weaker baseline. Report it as an approximation.
- Alternatives: rebuild full cubes with `earthnet-minicuber` (the repo README shows the settings), or ask the authors for the `iidx` cubes or their climatology scores.

## Compute and environment

- Stack: Python 3.10, PyTorch 1.13.1 + CUDA 11.6, pytorch-lightning 1.7.7, torchmetrics 0.7.3, plus `earthnet`, `earthnet-minicuber`, `segmentation-models-pytorch`, `albumentations`, `u8darts-notorch` and `earthnet-models-pytorch@v0.1.0`.
- Colab's default Python is newer and has no PyTorch 1.13 wheels, so it needs a separate Python 3.10 env (e.g. condacolab). Kaggle is the same question; check its Python version first.
- GPU: inference only. The authors ran Contextformer at batch 72 on a 48 GB A40; the config uses test batch 8, so 1×T4 (15 GB) is plenty. Kaggle's 2 GPUs don't pool memory; run with `--gpus 1`.
- Configs set `num_workers: 32`; Kaggle and Colab have about 2–4 CPUs, so lower it to avoid slow loading.
- Disk: OOD-t 6.3 + val 3.2 + weights 2.45 ≈ 12 GB for the core run, +25.5 GB if the extreme split is used. Session disks are wiped, so store data as a Kaggle Dataset or on Google Drive instead of re-downloading.
