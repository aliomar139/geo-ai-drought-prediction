# Reproduction plan and task split

Benson et al., *Multi-modal Learning for Geospatial Vegetation Forecasting* (CVPR 2024), arXiv 2303.16198.
Authors' code: `vitusbenson/greenearthnet`, commit `a032963`. Weights: Zenodo 10.5281/zenodo.10793870. Data: Hugging Face `earthnet2021/greenearthnet`.

This file divides the remaining reproduction work between the two team members, **Hadi (track H)** and **Ali (track A)**.
It is written to be read by each person and by any coding agent working for them. Each task has an ID, an owner, inputs, steps, outputs and a "done when" condition.
Work only on tasks of your own track unless the owner hands one over in this file.

Deadline: reproduction report due **12 January 2027**.

---

## 1. Status at a glance

| ID | Paper item | Owner | Phase | Status |
|---|---|---|---|---|
| H0 | Contextformer-6M, 3 seeds, OOD-t (Table 2 row) + no-weather (Fig. 4) | H | 0 | **Done** (branch `reproduction-oodt`) |
| H1 | ConvLSTM, PredRNN, SimVP, 3 seeds, OOD-t (Table 2) | H | 1 | **Done** (branch `h1-h5-published-models`) |
| H2 | No-weather ConvLSTM, PredRNN, SimVP, 3 seeds (Fig. 4) | H | 1 | **Done** (branch `h1-h5-published-models`) |
| H3 | Spatial-shuffle study (Table 3) | H | 1 | **Done** (branch `h1-h5-published-models`) |
| H4 | Contextformer ablations (Table 4) | H | 1 | **Done**, outperformance in A4 (branch `h1-h5-published-models`) |
| H5 | OOD-s and OOD-st, Contextformer 3 seeds (Table 5) | H | 2 | **Done** (branch `h1-h5-published-models`) |
| H6 | OOD-s and OOD-st, other models (supplement Table 6) | H | 3 | **Done**: matches Table 6 except ConvLSTM, which scores about 0.03 R² higher than the paper on both splits (see `README.md`) |
| A1 | Persistence baseline, OOD-t (Table 2) | A | 1 | **Done**: matches the paper (`results/persistence_ood-t_chopped_metrics_en21x.csv`) |
| A2 | Rebuild full multi-year cubes for the 238 OOD-t locations | A | 1 | **Done** twice: on Kaggle (cubes backed up on Drive), then on Modal with settings that match the published cubes better (`modal/README.md`). The second set is the one scored |
| A3 | Climatology and previous-year baselines, OOD-t (Table 2) | A | 1 | **Done** on all 238 locations with the second set of cubes: both baselines match the paper (see `README.md`) |
| A4 | Outperformance score for every model (Tables 2, 4) + robustness (Fig. 9) | A | 2 | **Done** with the second climatology, Earthformer included: 11 of 12 models within 1 point of the paper, same ranking in Table 2 (see `README.md`) |
| A5 | Figures 3, 5, 7, 8 | A | 2 | **Done** (`figures/`, see `README.md`) |
| A6 | Climatology for OOD-s and OOD-st (Table 5) | A | 2 | **Done** on all 878 locations, run on Modal: within 0.01 of the paper (see `README.md`) |
| A7 | Kalman filter, LightGBM, Prophet on a sample of cubes (Table 2) | A | 3 | **Done** on a sample of 13,511 forecasts from all locations: LightGBM and Prophet match except Prophet's outperformance, Kalman R² is 0.05 lower (see `README.md`) |
| A8 | Cloud mask on CloudSEN12 (Table 1) | A | 3 | **Done** with the published weights, no training: 5 of 6 rows (see `README.md`) |
| A9 | Carbon uptake (GPP) downstream task (Fig. 10), approximate | A | 3 | **Done as an approximation:** the error pattern over time matches the paper; R² is 0.74 from observed NDVI (paper 0.53) and 0.07 from the forecast (paper 0.21), see `README.md` |
| X1 | EarthNet2021 models and retrained Earthformer (Table 2, 4 rows) | H (retrained Earthformer), A (the other three) | 3 | **Done**, all four rows match Table 2; the retrained Earthformer also matches Table 6 (see `README.md`) |
| X2 | Weather-conditioning study, needs training (Fig. 6) | None | none | **Not done: too expensive.** 16 of the 18 models have no published weights and would have to be trained, for a rough estimate of $400 to $1,000 of GPU rental (section 5) |

Phases: **0** done, **1** start now, **2** after phase 1, **3** only if time allows. Proposed targets: phase 1 by 2 January, phase 2 by 8 January, report writing 9 to 12 January.

Update the Status column in this file when a task changes state.

---

## 2. Shared rules (both tracks)

1. **Pipeline.** Reuse the environment and scripts of `03_reproduction/greenearthnet_oodt_reproduction.ipynb` (Python 3.10 venv, PyTorch 1.13.1, Lightning 1.7.7, `test.py` for inference, `score.py` calling the authors' `eval.py` functions unchanged).
2. **Allowed changes to the authors' code:** `num_workers` in configs (32 → number of CPU cores). Any other change must be listed under "Differences from the authors' instructions" in `03_reproduction/README.md`.
3. **Results in git.** For every run, commit the `metrics_en21x.csv` written by the scoring code as `03_reproduction/results/<model>_<variant>_seed<seed>_<split>_metrics_en21x.csv`, and add the run to `03_reproduction/results/summary_<split>.csv`. Existing H0 files keep their names.
4. **Large outputs stay out of git.** Per-pixel score folders (`scores/<run>/<split>/scores_en21x_*.parquet`) go to the shared Google Drive folder `greenearthnet-repro/scores/`. Predictions are needed only for `contextformer6M` seed 42 on OOD-t; put them in `greenearthnet-repro/preds/`. Hadi creates the folder and shares it with Ali.
5. **Branches.** One branch per task, named after its ID (for example `h1-video-baselines`), merged through a pull request into `main`.
6. **Commits and files contain no AI attribution:** no `Co-Authored-By` lines naming an AI model, and no mentions of AI tools.
7. **Record each run:** date, GPU, run time and any errors. Add them to `03_reproduction/README.md`.

---

## 3. Track H (Hadi): published checkpoints on GPU

Every task in this track runs a published checkpoint from `model_weights.zip` with `test.py`, then scores it. No training.
Measured on a Colab T4: about 12 min of inference plus 8.5 min of scoring per Contextformer run on OOD-t. Other models are not yet timed.

**Step before H1:** generalise `run_one.sh` from the notebook so it takes the model folder as well:
`run_one.sh <model> <variant> <seed> <split>` → config `model_configs/<model>/<variant>/seed=<seed>.yaml`, weights `model_weights/<model>/<variant>/seed=<seed>.ckpt`, `--track <split>`.
The scoring step must also copy the score folder to Drive (rule 4).

**Urgent request from track A** (done 23 December: the H0 runs were repeated on RunPod; score folders of the Table 2 and 4 runs and the seed 42 predictions near Oradea are in `greenearthnet-repro/` on Drive, shared with Ali): if the H0 Colab session still has `/content/preds/contextformer6M_seed42` and `/content/scores/*`, copy them to Drive now. Otherwise H0 seed 42 has to be rerun with saving (about 20 min). A5 needs them.

### H1: video-prediction baselines (Table 2)
- Runs: `convlstm/convlstm1M`, `predrnn/predrnn1M`, `simvp/simvp6M`, seeds 42, 97, 27, split `ood-t_chopped` (9 runs).
- Paper targets (mean of 3 seeds):

| Model | R² | RMSE | NSE | \|bias\| | RMSE first 25 days |
|---|---|---|---|---|---|
| ConvLSTM | 0.58 | 0.16 | -0.13 | 0.11 | 0.11 |
| PredRNN | 0.62 | 0.15 | 0.03 | 0.10 | 0.10 |
| SimVP | 0.60 | 0.15 | 0.03 | 0.09 | 0.10 |

- Done when: 9 metric files committed, mean ± std per model in the summary, compared with the table above.

### H2: no-weather versions (Fig. 4)
- Runs: `convlstm/noweather`, `predrnn/noweather`, `simvp/noweather`, seeds 42, 97, 27 (9 runs).
- The paper gives Fig. 4 as a bar chart only. Expected: every metric is worse without weather, and ConvLSTM gains the most from weather.
- Done when: 9 metric files committed, and a with/without table for all 4 models (Contextformer from H0) is in `03_reproduction/README.md`.

### H3: spatial shuffle (Table 3)
- Runs, seed 42 only (10 runs): `lstm1x1/lstm1x1`, `lstm1x1/spatialshuffle`, `nfunet/nfunet`, `nfunet/spatialshuffle`, `ncunet/ncunet`, `ncunet/spatialshuffle`, and `spatialshuffle` for `convlstm`, `predrnn`, `simvp`, `contextformer`. The "original" values for those four models come from seed 42 of H0/H1.
- The authors' README lists the next-cuboid UNet under `nfunet`; the matching config and weights are in `ncunet`. Use `ncunet`.
- Note: `contextformer/spatialshuffle/seed=42.yaml` differs from `contextformer6M` in more than shuffling (`use_weather: False`, `predict_delta_max: True`). Run it as published and report this in the README.
- Paper targets (R², original → shuffled): 1x1 LSTM 0.53 → 0.53, next-frame UNet 0.51 → 0.48, next-cuboid UNet 0.56 → 0.43, ConvLSTM 0.58 → 0.46, PredRNN 0.62 → 0.45, SimVP 0.60 → 0.49, Contextformer 0.62 → 0.55.
- Done when: 10 metric files committed and the table reproduced.

### H4: Contextformer ablations (Table 4)
- Runs: `contextformer/<v>/seed=42` for v in `mlp_vision_enc`, `pvt_vision_frozen`, `pvt_vision_enc`, `mask_clouds`, `learned_vhat0`, `last_vhat0` (6 runs), and `contextformer/contextformer16M` seeds 42, 97, 27 (3 runs). The 16M checkpoints are 243 MB each and slower to run.
- Paper targets (R², RMSE): MLP vision encoder 0.58, 0.15; PVT frozen 0.57, 0.17; PVT encoder 0.62, 0.15; with cloud mask token 0.61, 0.16; learned V̂0 0.62, 0.16; last pixel V̂0 0.62, 0.15; Contextformer-6M 0.62, 0.14; Contextformer-16M 0.61, 0.14. The outperformance column comes from A4.
- Done when: 9 metric files committed and the table reproduced (except outperformance).

### H5: unseen places (Table 5)
- Download `ood-s_chopped` (10,536 cubes, 32 GB) and `ood-st_chopped` (7,024 cubes, 23 GB). They don't fit next to OOD-t on Colab's disk at the same time: do one split per session.
- Runs: `contextformer/contextformer6M`, seeds 42, 97, 27, on both splits (6 runs). Estimated from the OOD-t timing: about 2 h per run on OOD-s and 1.3 h on OOD-st. Check first that `test.py --track ood-s_chopped` is accepted.
- Paper targets: OOD-s R² 0.54, RMSE 0.15; OOD-st R² 0.58, RMSE 0.14.
- Done when: 6 metric files committed and the score folders on Drive.

### H6 (optional): other models on unseen places (supplement Table 6)
- ConvLSTM, PredRNN, SimVP (`*1M`/`simvp6M`, 3 seeds) on OOD-s and OOD-st. Do this only after H1 to H5 are done.
- Done (see `README.md`, task H6).

---

## 4. Track A (Ali): baselines, data rebuild, scoring, figures

CPU work and data preparation. No GPU needed.

### A1: persistence (Table 2)
- Script: `model_pixelwise/persistence.py`. It needs only the public OOD-t cubes.
- Call `score_over_dataset` and `summarize_scores` for `ood-t_chopped` only. The script's `__main__` loops over five splits with 20 workers.
- Paper target: R² 0.00, RMSE 0.23, NSE -1.28, |bias| 0.17, outperformance 21.8%, RMSE first 25 days 0.09.
- Done when: metric file committed. Persistence scores go to Drive as well, for A4.
- **Result (22 Dec 2026, laptop, Windows, 8 workers, 6 min):** R² 0.0000, RMSE 0.2265, NSE -1.2755, |bias| 0.1683, RMSE first 25 days 0.0875. Matches the paper. Scripts: `local/run_persistence.py`, `local/download.py`. The A3 kernel recomputes persistence on Kaggle to get its outperformance against climatology.

### A2: rebuild the multi-year cubes
Climatology, previous year and the local time-series models read full cubes from a folder `iidx/`, which is not public.
- **Locations:** OOD-t contains 238 locations, each with the same file name in all 8 season folders (`minicube_<id>_<tile>_<lat>_<lon>.nc`). `iidx/<file name>` must be the full time series at that location.
- **Grid:** take the centre and pixel grid from the coordinates inside the OOD-t cube, not from the file name (the name is rounded to 0.01°, about 1 km). The rebuilt cube must have exactly the same 128 × 128 `lat`/`lon` as the target cube, because `previousyear.py` copies values onto the target grid.
- **Content:** Sentinel-2 `B04`, `B8A`, `SCL` and the cloud mask, built with `earthnet-minicuber` using the settings in the authors' README, for 2017-01-01 to 2022-12-31. Rename variables to match the dataset (`s2_B04`, `s2_B8A`, `s2_SCL`, `s2_dlmask`).
- **Test on 2 locations first:** for dates covered by both, the rebuilt NDVI must match the OOD-t cube (same grid, near-identical values). Then run all 238.
- Done when: 238 cubes in `data/greenearthnet/iidx/`, a check script and its output committed under `03_reproduction/rebuild/`, and the build settings documented.
- **How it is done:** on Kaggle CPU notebooks, code and check results in `03_reproduction/kaggle/` (it replaces `rebuild/`). The check kernel `a2_rebuild_test/` passed on 2 locations: grid error below 1e-14, NDVI correlation 1.000 and 0.999, cloud mask agreement 98.6%. The rebuilt cubes live in the Kaggle kernels' outputs (`iidx/`); `kaggle/README.md` lists which kernel holds which cubes and how to finish any that failed.

### A3: climatology and previous year (Table 2)
- Scripts: `model_pixelwise/climatology.py`, `model_pixelwise/previousyear.py`, on `ood-t_chopped` with `iidx/` from A2. Climatology averages NDVI per day of year over all years except the target year.
- Paper targets: climatology R² 0.58, RMSE 0.18, NSE -0.34, |bias| 0.13, RMSE first 25 days 0.16. Previous year R² 0.56, RMSE 0.20, NSE -0.40, |bias| 0.14, outperformance 19.3%, RMSE first 25 days 0.18.
- Done when: both metric files committed, score folders on Drive, and the differences from the paper discussed (rebuilt cubes, not the originals).
- **How it is run:** Kaggle kernel `kaggle/a3_baselines/`, with every A2 kernel as an input. It also scores persistence and the outperformance of persistence and previous year against climatology. If some locations still lack a cube, it scores all three models on the locations that have one and names the files `..._subset<N>_...`; such numbers are provisional and must be labelled so.

### A4: outperformance score (Tables 2, 4) and Fig. 9
- Use `summarize_scores(score_dir, compare_dir=<climatology scores>)` from `eval.py` on every score folder that track H puts on Drive. CPU only.
- Paper target for Contextformer: 66.8%. ConvLSTM 53.1%, PredRNN 64.7%, SimVP 64.1%.
- Fig. 9: recompute the score over a range of thresholds for the five models shown in the figure.
- Done when: an outperformance column added to `summary_oodt.csv` for all runs, and Fig. 9 plotted.

### A5: figures from saved outputs
- Fig. 3: one OOD-t cube near Oradea, Romania; predictions of `contextformer6M` seed 42.
- Fig. 5: Contextformer R² per season (MAM, MJJ, JAS, SON; 2021 and 2022) and land cover, from per-pixel scores.
- Fig. 7: (a) R² map on OOD-t and OOD-st (needs H5); (b) RMSE density per landform class (the scores carry `geom`).
- Fig. 8: R² maps per land cover for PredRNN (needs H1, H5).
- Done when: figure scripts in `03_reproduction/figures/` and the images in `03_reproduction/figures/out/`.

### A6: climatology on OOD-s and OOD-st (Table 5)
- Same method as A2/A3 for the OOD-s/OOD-st locations (878 locations, 2017–2022). Run it only once A2 has passed its check.
- Paper targets: OOD-s R² 0.50, RMSE 0.15; OOD-st R² 0.56, RMSE 0.19.
- **How it is done:** on Modal, `modal/a6_climatology.py`: builds each cube, checks it against the published cubes, scores it with the authors' functions and keeps only the scores. Settings, checks and cost are in `modal/README.md`.

### A7 (optional): Kalman filter, LightGBM, Prophet
- Script: `model_pixelwise/predict_kalman_xgb_prophet.py`. Needs the A2 cubes plus E-OBS v26 weather merged in.
- The paper reports about 3 h per cube on 8 CPUs, so 1,904 cubes are out of reach. Run a fixed random sample (for example 100 cubes, seed 0) and state clearly that only a sample was scored.
- Paper targets: Kalman R² 0.41, LightGBM 0.51, Prophet 0.57.
- **How it is done:** instead of whole cubes, up to 20 random pixels per location and land cover, on Modal (`modal/a7_local_models.py`, `modal/a7_table2.py`).

### A8 (optional): cloud mask (Table 1)
- `cloudmask/train_cloudmask_l2argbnir.py` on CloudSEN12. Target: UNet RGBNir precision 0.91, recall 0.90, F1 0.90.
- **How it is done:** the published weights are scored on the public test images, so no training is needed (`modal/a8_cloudmask.py`, `modal/a8_table1.py`).

### A9 (optional): carbon uptake (Fig. 10)
- No code is published. Needs eddy-covariance GPP from the Grillenburg flux site and a GPP–NDVI relation rebuilt from the supplement text. Report it as an approximation.
- **How it is done:** ICOS tower data (downloaded by hand after accepting the licence), a cube of the site built on Modal (`modal/a9_carbon.py`), and the fit and figure in `figures/fig10_carbon.py`.

---

## 5. Unassigned optional work

- **X1:** EarthNet2021 ConvLSTM, SG-ConvLSTM and Earthformer use their own repositories and weights (`dcodrut/weather2land`, `rudolfwilliam/satellite_image_forecasting`, `amazon-science/earth-forecasting-transformer`). The retrained Earthformer is on branch `earthnet2021x` of `gaozhihan/earth-forecasting-transformer`: done (see `README.md`, task X1). The other three run on Modal (`modal/x1_convlstm_en21.py`, `modal/x1_earthformer_en21.py`); the original Earthformer weights come from the Internet Archive, because the official link is closed.
- **X2:** Fig. 6 compares CAT, FiLM and cross-attention at early, latent and all fusion points for PredRNN and SimVP (18 combinations). `earthnet-models-pytorch` supports these through `weather_conditioning` and `weather_conditioning_loc`. The two published configs are 2 of the 18; the other 16 need training on the 80 GB training set. **Decision, 23 December 2026: not done, because of the cost.** Rough estimate: 16 models × 100 epochs on 23,816 training cubes is 1,500 to 2,000 GPU hours, or $400 to $1,000 at $0.22 to $0.50 per hour for an RTX 3090. It is scaled up from our inference speed; no training was timed.

---

## 6. Hand-offs between tracks

| From | To | What | Where |
|---|---|---|---|
| H (all runs) | A4, A5 | Per-pixel score folders | Drive `greenearthnet-repro/scores/<run>/<split>/` |
| H0 | A5 | `contextformer6M` seed 42 predictions on OOD-t | Drive `greenearthnet-repro/preds/` |
| A3, A6 | A4 | Climatology score folders | Drive `greenearthnet-repro/scores/climatology/<split>/` |
| A4 | H | Outperformance values for Tables 2, 4 | `03_reproduction/results/summary_oodt.csv` |
