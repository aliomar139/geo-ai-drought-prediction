# Most relevant papers, and what each needs to run

Ranked by **relevance to our two ideas**, not by hardware. Checked 2026-12-15.

- **Idea 1:** crop water stress early warning (optical + thermal + radar, warn 1–2 weeks before visible decline).
- **Idea 2:** hidden groundwater stress (cropland that stays green while climate worsens, a sign of growing irrigation dependence).

| # | Paper | Idea | Why it matters to us |
|---|---|---|---|
| 1 | GreenEarthNet / Contextformer (Benson et al., CVPR 2024) | 1 | Forecasts field-scale vegetation greenness from weather. The closest existing version of "warn before visible decline". |
| 2 | OpenET-GW (Ott, Majumdar et al., Agric. Water Manag. 2024), with HydroMST (Majumdar et al., WRR 2020) | 2 | Turns satellite ET minus effective rain ("Net ET") into groundwater pumping, field by field, validated on meter data. This is the physical quantity behind "green despite dry". |
| 3 | Galileo (Tseng et al., ICML 2025) | 1 + 2 | Pretrained model that already ingests Sentinel-1 radar, Sentinel-2, ERA5, TerraClimate water deficit / soil moisture / actual ET, and a WorldCereal irrigation layer, globally. A shared backbone for both ideas. |
| 4 | Explainable Earth Surface Forecasting (Pellicer-Valero et al., Earth's Future 2025) on DeepExtremeCubes | 1 | Global, drought/heatwave-focused vegetation forecasting with explainable AI showing which weather drivers come first. |

PDFs: `0_…` (reference paper), `1_…` and `4_…` are in this folder. Galileo (#3) is not committed because its arXiv licence does not allow redistribution: https://arxiv.org/abs/2502.09356. The **#2 papers are open access (CC-BY), but their publishers block automated downloads**. Get them in a browser:
- Ott et al. 2024: https://doi.org/10.1016/j.agwat.2024.109000
- Majumdar et al. 2020: https://doi.org/10.1029/2020WR028059

---

## 1. GreenEarthNet / Contextformer

*Multi-modal learning for geospatial vegetation forecasting*. Code: github.com/vitusbenson/greenearthnet (MIT).

**What it does.** Predicts Sentinel-2 NDVI at 20 m up to ~100 days ahead across Europe. Inputs are past imagery, past + future weather (E-OBS) and elevation. Contextformer gets R² 0.62 on the main out-of-time test set, against 0.58 for a seasonal-average baseline, and beats that baseline on 66.8% of pixels. The gain is real but modest; the drought "extreme" test split is where we would push.

**Requirements**

| | |
|---|---|
| Software | Python 3.10, PyTorch 1.13 + CUDA 11.6, pytorch-lightning 1.7.7 (old pins; expect upgrade work), `earthnet`, `earthnet-models-pytorch` v0.1.0 |
| Pretrained weights | 2.45 GB, Zenodo 10793870 (Contextformer, ConvLSTM, PredRNN, SimVP…) |
| Data | Public, no account. Anonymous S3 at MPI Jena, one file per minicube: train 80 GB (23.8k cubes), iid 14 GB, ood 14 GB, extreme 25.5 GB (2018 drought), seasonal 85 GB. Authors recommend 1 TB free |
| Compute | Inference: a single GPU, hours. Training: multi-GPU (V100/A100 in the paper) |
| New regions | `earthnet-minicuber` builds cubes anywhere from Planetary Computer (S2, DEM, land cover). Weather must be added separately: E-OBS covers Europe only, so use ERA5 elsewhere and fine-tune |
| Gaps vs. Idea 1 | No thermal or radar input. The target is greenness, not a stress index. Europe-trained |

## 2. OpenET-GW, with its predecessor HydroMST

**OpenET-GW** (Ott et al. 2024), code: github.com/montimaj/OpenET-GW (CC0).

**What it does.** Pairs Landsat-based actual ET from OpenET (minus effective precipitation, i.e. Net ET) with metered pumping in Diamond Valley, Nevada and Harney Basin, Oregon. Linear and ML models (incl. LightGBM) then predict field-scale pumping:
- Error about 11% (MAE) and 14% (RMSE) for pumping depth.
- 50–70% of the variance in depth and about 90% of the variance in volume explained.
- Basin totals within 7% and 17% of reported volumes.
- It also flags faulty meter readings.

**Requirements**

| | |
|---|---|
| Software | conda, Python 3.11: rioxarray, geopandas, lightgbm, earthengine-api, rasterstats, seaborn, openpyxl, swifter |
| Accounts | Google Earth Engine (free, research/non-commercial) |
| Data | Metered pumping data and field/place-of-use shapefiles **ship in the repo** (~117 MB). OpenET and gridMET precipitation are pulled through GEE |
| Compute | Laptop; authors tested on standard Windows 11 machines |
| Running it anywhere | OpenET covers the western US only. The method itself transfers to any field-scale actual-ET product. **USGS ESPA on-demand Landsat SSEBop is global at 30 m, 1982–present**; regional options are FAO WaPOR (Africa/Near East), CMRSET (Australia) and OpenET (US) |
| Gaps vs. Idea 2 | Needs metered pumping for training/validation, and that is the main obstacle to generalizing (see the global validation section below). It is annual and backward-looking, not a trend/early-warning detector |

**HydroMST** (Majumdar et al. 2020), code: github.com/montimaj/HydroMST (MIT).

**What it does.** Random forest predicts groundwater withdrawals at 5 km over the Kansas High Plains aquifer, 2002–2019, from MODIS ET, PRISM precipitation, crop data and GRACE. Leave-one-year-out test R² is about 0.93, and 0.84 in the 2012 drought year.

**Requirements**

| | |
|---|---|
| Software | conda `environment.yml`; GDAL (OSGeo4W on Windows) |
| Data | All public US sources, plus Kansas WIMAS pumping records. Repo is 1.4 GB |
| Compute | CPU |
| Gaps vs. Idea 2 | Coarse 5 km, US data stack, older model |

## 3. Galileo

*Learning Global & Local Features of Many Remote Sensing Modalities*. Code: github.com/nasaharvest/galileo (MIT). Weights: huggingface.co/nasaharvest/galileo.

**What it does.** A self-supervised multimodal transformer pretrained on 127,155 global samples. It outperforms specialist models on 11 benchmarks (crop mapping, floods, pixel time series), and is best at pixel time-series classification by linear probing. Sizes: Nano, Tiny, Base.

**Inputs it understands:** Sentinel-1 VV/VH, Sentinel-2 (10 bands) + NDVI, ERA5 temperature and precipitation, TerraClimate (climatic water deficit, soil moisture, **actual ET**), VIIRS night lights, SRTM elevation/slope, Dynamic World land cover, WorldCereal crop types **and irrigation**, LandScan population, location.

**Requirements**

| | |
|---|---|
| Software | `uv` environment or the provided Dockerfile; `single_file_galileo.py` for embedding in other code |
| Weights | Nano in the repo; all sizes on Hugging Face |
| Data | No dataset needed for using the model. Its pretraining exports came from Earth Engine; the repo also has a Copernicus Data Space client (free account) for S1/S2 |
| Compute | Embeddings + linear probe: modest single GPU or CPU for small areas. Re-pretraining: large GPU budget, not needed |
| Use for us | Feature extractor for both ideas: stress forecasting head (Idea 1) and "expected greenness given climate" residual model (Idea 2) |
| Gaps | No thermal/LST input; we would add Landsat or ECOSTRESS LST ourselves. It's a backbone, so labels/targets are ours to define |

Presto (github.com/nasaharvest/presto, MIT) is its smaller, older sibling from the same team, a pixel-time-series-only model. It's a lighter alternative.

## 4. Explainable Earth Surface Forecasting under Extreme Events

Code: github.com/DeepExtremes/txyXAI (MIT). Data: DeepExtremeCubes (Scientific Data 2025).

**What it does.** ConvLSTM forecasts reflectance and kNDVI on ~40k global minicubes sampled around compound heatwave–drought events (2016–2022). Test R² is 0.91 for next-step (5-day) kNDVI, which is an easy horizon. Explainable-AI attribution compares drivers before and during the Oct 2020 South America event against non-event periods.

**Requirements**

| | |
|---|---|
| Software | mamba/conda (`env.yaml`), PyTorch + Lightning, captum, `txyvis` |
| Weights | Checkpoints (~6–10 MB each) are in the repo |
| Data | 2.54 TB on TU Dresden OPARA, per continent only: Oceania 43 GB … Asia 520 GB, plus a 68 MB example cube. Licence CC BY 4.0. Cube-generation code at github.com/DeepExtremes/minicube-generation |
| Compute | Training: about 16 h per epoch on one A100-80GB at batch size 1. Inference/XAI: a single GPU |
| Gaps vs. Idea 1 | Short horizon, no thermal/radar, cubes are not cropland-specific |

---

## Global inputs and validation data (so both ideas work anywhere)

Our scope is any agricultural region, not one valley. These sources exist worldwide, or across many countries, so a method can be trained and tested in several places instead of one.

**Inputs, available everywhere**

| Need | Global source | Notes |
|---|---|---|
| Optical / radar time series | Sentinel-2, Sentinel-1 (Copernicus Data Space, Planetary Computer, Earth Engine) | 10 m, 5–12 day revisit |
| Thermal / surface temperature | Landsat 8/9 TIRS (100 m, resampled to 30 m), ECOSTRESS (70 m, irregular) | Needed for the "thermal" part of Idea 1 |
| Weather, water deficit | ERA5 / ERA5-Land, TerraClimate | Replaces Europe-only E-OBS in GreenEarthNet |
| Field-scale actual ET | USGS ESPA on-demand Landsat SSEBop (global, 30 m, 1982–present) | Enables the Net-ET approach of #2 anywhere |
| Irrigated-area maps | LGRIP30 (global, 30 m, 2015 and 2020 snapshots), WorldCereal irrigation layer (used by Galileo) | Snapshots, not annual series. US has annual LANID |

**Ground truth for Idea 2 (groundwater stress)**, from most to least available:

| Source | Coverage | What it confirms | Limitation |
|---|---|---|---|
| GRACE / GRACE-FO mascons | Global, ~300 km | Basin-scale storage decline | Far coarser than fields |
| Global 1 km downscaled groundwater storage (ESSD 2026) | Global, 2002–2020 | Finer storage trends | Model-derived, ends 2020 |
| Sentinel-1 InSAR subsidence; Hasan et al. 2023 global ML subsidence map (~2 km, Nature Comms) | Global | Aquifer compaction from over-pumping | Not all depleting aquifers subside; check the data-availability statement |
| Jasechko et al. 2024 well-level trends (~170k wells, 40+ countries, Nature) | Many countries | Direct water-table decline | Uneven coverage; check data access |
| Metered pumping (e.g. Nevada/Oregon in the OpenET-GW repo, Kansas WIMAS for HydroMST) | A few US basins | Field-level withdrawals | Rare outside the US: train where it exists, then test transfer with the global sources above |

**Ground truth for Idea 1 (crop stress early warning).** The vegetation-forecasting benchmarks are their own ground truth: future observed NDVI/kNDVI. DeepExtremeCubes is sampled worldwide around drought/heatwave events. For stress specifically, thermal ET products (SSEBop, WaPOR, OpenET) give an independent ETa/ETx check.

## Demoted from the earlier list (kept in `also_considered/`)

- **YieldSAT** (CVPR 2026): multi-country pixel yield data from the same lab as the reference paper; data access is by request form. Relevant only if we keep a yield target.
- **CY-Bench** (ESSD 2026): global regional-scale yield forecasting benchmark, too coarse for field-level stress.
- **Reference paper (arXiv 2510.18648, `0_…` in this folder)**: physics-guided ETa/yield LSTM. The hosted dataset is truncated, its metrics code has swapped arguments, and it needs harvester yield maps. Its bounded-ETa loss is still worth borrowing for Idea 1. Details: [../notes/yield-loss-reproduction.md](../notes/yield-loss-reproduction.md).
