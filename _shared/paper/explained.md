# GreenEarthNet / Contextformer, explained

Benson et al., "Multi-modal learning for geospatial vegetation forecasting", CVPR 2024 · [arXiv 2303.16198](https://arxiv.org/abs/2303.16198) · [code](https://github.com/vitusbenson/greenearthnet) · PDF: [GreenEarthNet_Contextformer_Benson2024_arXiv2303.16198.pdf](GreenEarthNet_Contextformer_Benson2024_arXiv2303.16198.pdf)

Each section opens with a **one-line takeaway**. Read just those lines for a 1-minute version. Words in *italics* are defined in the [glossary](#glossary) at the end.

---

## 1. Summary

> **In one line:** a model that looks at recent satellite images of a place, reads the weather for the next 100 days, and predicts how green every 20 m patch will be.

- **The question:** "If the weather does *X* over the next 3 months, how green will this exact field, forest or meadow be?"
- **What they built:**
  1. **GreenEarthNet**, a dataset of 23,816 small squares of Europe (2.56 km each), with satellite images, daily weather and elevation.
  2. **Contextformer**, a *transformer* model that turns past images + weather into a 100-day forecast of *NDVI* (greenness).
- **Main trick:** the model predicts the **change** from the last clear image, not greenness from scratch.
- **Result on unseen years (2021–22):** R² 0.62, RMSE 0.14. That's the best of all models tested, but only a little above the "usual greenness for this date" guess (*climatology*, R² 0.58). Contextformer beats climatology in 66.8% of squares.
- **Also shown:** every model gets better when it's given the weather.

---

## 2. Aim and purpose

> **In one line:** nobody had a good, fair way to forecast vegetation at field scale from weather, so they built the dataset, the evaluation method and a model to do it.

**Why they wrote it**
- **Farmers, aid agencies and foresters need to know ahead of time** how vegetation will react to coming weather. The paper's examples: drought impact on herders, crop planning, forest planting.
- **Old global models are too coarse.** They work at 250 m–8 km pixels (MODIS/AVHRR satellites), where one pixel mixes a forest, a wheat field and a river bank.
- **High-resolution work existed but measured the wrong thing.** The earlier dataset, EarthNet2021, scored models on how *realistic the images looked*, not on whether vegetation was predicted correctly. It also had a bad cloud mask and no climatology baseline.

**What they wanted to achieve**
1. A clean dataset for vegetation forecasting: better cloud mask, fair test sets.
2. A fair evaluation: always compare against climatology, because seasons alone explain a lot.
3. A model that beats strong baselines, including video-prediction models.

**What plants?** All vegetation, not one crop. Pixels count only if they are one of 4 land-cover types (from the ESA WorldCover map):

| Included | Excluded |
|---|---|
| Cropland, grassland, forest, shrubland | Water, towns, bare ground, snow/ice |

Region: **Europe only**, because the weather source (E-OBS) covers only Europe.

---

## 3. Their solution (the approach)

> **In one line:** treat a place's satellite history like a short video, then let the weather steer how the "video" continues.

1. **Cut Europe into *minicubes*:** 128 × 128 pixels at 20 m, covering 150 days (50 days of history + 100 days to predict).
2. **Clean the images** with a new cloud detector, so a cloud isn't mistaken for dying plants.
3. **Look at space first:** summarise each image into small 4 × 4-pixel patches (80 × 80 m).
4. **Then step through time with the weather:** follow each patch over the 30 time steps, with that period's weather attached to every step.
5. **Predict the change:** start from the last cloud-free NDVI and predict how far it moves at each future step.
6. **Test on years and places the model hasn't seen**, against many baselines.

---

## 4. Type of ML, inputs and outputs

> **In one line:** supervised deep learning (*self-supervised* in the sense that the future images are the labels) that maps images + weather + elevation → future NDVI maps.

**Type of learning**
- **Deep learning**, specifically **multi-modal transformers**. *Multi-modal* = it mixes different data types (images, weather series, elevation).
- **Self-supervised:** no human labels. The "answer" is simply the real satellite images that came later.
- **Task type:** *spatio-temporal forecasting*, i.e. predicting a sequence of maps.
- **Training goal:** minimise the squared error between predicted and real NDVI, counting only clear, vegetated pixels.

**Inputs and outputs**

| | What | Shape |
|---|---|---|
| **In: past images** | Sentinel-2 blue, green, red, near-infrared (+ NDVI computed from them), 10 images, one per 5 days | 10 × 128 × 128 |
| **In: weather** | Rain, mean/min/max temperature, humidity, wind, solar radiation, air pressure: daily, for the **past 50 + future 100 days** | 150 days (averaged to 30 steps) |
| **In: elevation** | Height map of the square | 128 × 128 |
| **Out: future greenness** | NDVI for each pixel, every 5 days for 100 days | 20 × 128 × 128 |

**What it predicts:** NDVI, a greenness number from about −1 to 1. Healthy, dense vegetation is around 0.6–0.9; bare soil is around 0.1–0.2.

**Important limit:** at test time it's given the **real** future weather, not a weather forecast. That shows what it can do with a perfect forecast.

---

## 5. Model architecture

> **In one line:** a vision transformer reads each image, a temporal transformer reads the timeline with the weather, and small decoders output "how much greener or browner than the last clear look".

### The pipeline

```text
 past images ──► [Vision encoder: PVT v2]   ─┐
 (+ elevation)    per image, 4×4-px patches  │
                                             ├──► [Temporal transformer] ──► [Delta decoder] ──► change δ
 weather     ──► [Meteo encoder: MLP]       ─┘     per patch, across                          │
                                                   all 30 time steps                          ▼
                                       last cloud-free NDVI  +  δ  =  predicted NDVI
```

### The pieces, defined

| Piece | What it is | What it does here |
|---|---|---|
| **Transformer** | A neural network built on *attention*: every element of the input looks at every other element and decides which matter most | The base building block of the model |
| **Vision Transformer (ViT)** | A transformer for images: cut the image into small patches and treat each patch like a word in a sentence | The general idea behind the vision encoder |
| **Pyramid Vision Transformer v2 (PVT v2, B0 size)** | A ViT variant that looks at the image at several zoom levels (a "pyramid"), cheap enough for dense, pixel-level tasks | **Vision encoder.** Reads each image separately and gives every 4 × 4-pixel patch a summary that includes context from the whole image. Starts from ImageNet weights and is fine-tuned |
| **Temporal transformer (Presto-style)** | A standard transformer encoder run along the time axis. Built the same way as Presto, a remote-sensing model | **Processor.** For each patch on its own, lets the 30 time steps exchange information, past and future. This is where weather shapes the forecast |
| **MLP (multi-layer perceptron)** | The simplest neural network: a few fully connected layers | **Meteo encoder** (turns weather into features) and **delta decoder** (turns features into the NDVI change) |
| ***Positional encoding*** | A sin/cos signal added to each step so the transformer knows the order of time | Tells the temporal transformer "this is step 7 of 30" |
| ***Masked token modelling*** | A training trick from masked-autoencoder methods: hide parts of the input and make the model fill them in | During training, hide all future images (like test time) or 70% of patches at random. Cloudy patches are always hidden |

### Design choices worth remembering

- **Space and time handled separately:** space in the vision encoder, time in the temporal transformer. Field edges don't move, so there's no need to mix both everywhere. This cuts training memory by about **16×**.
- **4 × 4-pixel patches, not single pixels:** Sentinel-2 images shift slightly between dates, so a small patch absorbs that wobble.
- **Delta prediction:** output = last clear NDVI + predicted change. Vegetation mostly stays the same week to week, so the change is easier to learn. The ablation table shows this helps.
- **Size:** 6.1 million parameters. That's small: Earthformer has 60.6M. A 16M version wasn't better, so more data would help more than a bigger model.

### Models they compared against

| Family | Models | Idea |
|---|---|---|
| No machine learning | Persistence, previous year, climatology | Copy the last image / last year / the average year |
| Per-pixel time series | Kalman filter, LightGBM, Prophet | Forecast each pixel's own history. Slow: about 3 h per cube |
| Older EarthNet2021 models | ConvLSTM, SG-ConvLSTM, Earthformer | Built for realistic-looking images |
| Video prediction | ConvLSTM, PredRNN, SimVP, UNets | Treat the images as a video and predict the next frames |

---

## 6. The data

> **In one line:** about 24k training minicubes built from free satellite and weather data with their open-source tool, cleaned with a new cloud mask, and split so the tests use unseen years and places.

### What's in a minicube

| Layer | Source | Resolution |
|---|---|---|
| Satellite images (B, G, R, NIR) | **Sentinel-2** L2A (ESA, free) | 20 m, every 5 days |
| Weather (8 variables) | **E-OBS**: weather-station data interpolated over Europe | About 10 km, daily |
| Elevation | ALOS, Copernicus and NASA DEMs (3 versions, to show uncertainty) | About 30 m |
| Land cover (for scoring only) | **ESA WorldCover** | 10 m |
| Landforms (for analysis only) | Geomorpho90m | 90 m |
| Cloud mask | **Their own UNet**, trained on CloudSEN12 | 20 m |

### How it was collected and cleaned
- **Tool:** they wrote [earthnet-minicuber](https://github.com/earthnet2021/earthnet-minicuber). It downloads only the pieces it needs from cloud archives instead of whole satellite tiles. It works anywhere on Earth, not only in Europe.
- **Locations:** the same as the older EarthNet2021 dataset, so old models can be compared directly.
- **Cloud mask:** the default Sentinel-2 mask (Sen2Cor) scored F1 0.70; their UNet scored 0.90. This matters because a cloud looks like a sudden drop in greenness.
- **Scoring filter:** a pixel is scored only if it's vegetated, not flooded (lowest NDVI > 0), has enough clear observations (≥10 in the future, ≥3 in the past), and actually changes (NDVI std. dev. > 0.1).

### The splits

| Split | Where | When | Purpose |
|---|---|---|---|
| Train | 23,816 cubes across Europe | 2017–2020 | Learning |
| Val | Near training places | 2020 | Picking the best checkpoint |
| **OOD-t (main test)** | Same places as Val | **2021–2022** | Unseen **years** |
| OOD-s | 800 cubes far from training | 2017–2019 | Unseen **places** |
| OOD-st | Same as OOD-s | 2021–2022 | Unseen places **and** years |

*OOD* = out of distribution. Each test year has 4 three-month windows: Mar–May, May–Jul, Jul–Sep, Sep–Nov.

### Data that could be used instead or added

| Instead of | Could use | Why |
|---|---|---|
| E-OBS weather (Europe only) | **ERA5 / ERA5-Land** (global, hourly) | Use the model outside Europe |
| Observed future weather | **ECMWF forecasts** or seasonal forecasts | What a real early-warning system would have |
| Sentinel-2 only | **Sentinel-1 radar** | Sees through clouds; sensitive to plant water and soil moisture |
| No thermal | **Landsat 8/9 thermal**, ECOSTRESS | Hot leaves are an early sign of water stress, before browning |
| No soil data | **Soil moisture** (ERA5-Land, SMAP) | Direct drought signal |
| All vegetation | **WorldCereal** crop and irrigation maps | Score crops only, flag irrigated fields |
| NDVI target | EVI, NDWI, or evapotranspiration | Less saturation in dense crops; closer to water use |

---

## 7. Reproduction: what it needs

> **In one line:** everything is public. The hard parts were old software, a flaky data server and a climatology baseline whose data we had to rebuild. We've done it: see [our results](../../03_reproduction/README.md).

| Need | Details |
|---|---|
| **Code** | [greenearthnet](https://github.com/vitusbenson/greenearthnet) + `earthnet-models-pytorch` v0.1.0 |
| **Model weights** | `model_weights.zip`, 2.45 GB, [Zenodo 10793870](https://doi.org/10.5281/zenodo.10793870). Contextformer with 3 seeds (27, 42, 97) |
| **Test data** | OOD-t 6.3 GB (main). Val 3.2 GB. Public bucket, no account: `https://s3.bgc-jena.mpg.de:9000/earthnet/earthnet2021x/<split>/` |
| **Software** | Python 3.10, PyTorch 1.13.1 + CUDA 11.6, PyTorch Lightning 1.7.7, torchmetrics 0.7.3 |
| **GPU** | Inference only. 1 × T4 (15 GB) is enough at batch size 8 |
| **Disk** | ≈ 12 GB (+25.5 GB if we add the 2018 extreme split) |
| **Commands** | `test.py <config> <weights> --track ood-t_chopped` → predictions; `eval.py <test data> <predictions> <scores>` → the paper's metrics |
| **Target numbers** | Contextformer: R² 0.62, RMSE 0.14, NSE 0.09, \|bias\| 0.09, RMSE first 25 days 0.08, beats climatology on 66.8% |

**Known gotchas** (found in our pre-checks, 17 Dec 2026):
1. The climatology baseline needs full multi-year cubes that aren't public. We rebuilt them for the 238 OOD-t locations with the authors' cube builder (task A2 in [../../03_reproduction/REPRODUCTION_PLAN.md](../../03_reproduction/REPRODUCTION_PLAN.md)); we get 67.1% for "beats climatology", the paper 66.8%.
2. The data server sometimes returns an expired certificate, so downloads need retries.
3. Colab's Python is too new for PyTorch 1.13 and needs a separate Python 3.10 environment.
4. Configs use 32 data-loading workers; free cloud machines have 2–4 CPUs, so lower it.

**A possible drought extension** (not done): compare summer 2022 (a big European drought, unseen in training) with summer 2021, at the 1–2-week horizon, on cropland. The paper itself notes 2022 was predicted *better* than 2021 until September.

---

## 8. Strengths and limitations

| Strengths | Limitations |
|---|---|
| Everything public: data, code, weights | Only slightly better than climatology (R² 0.62 vs 0.58) |
| Fair tests: unseen years and places | Europe only (E-OBS weather) |
| Strong, wide set of baselines | Uses *observed* weather, not forecasts |
| Weather clearly helps every model | Harvest, mowing and fires aren't predictable from weather, so the second half of the season is worse |
| Small, fast model (seconds per cube) | Greenness reacts late to drought; no thermal or radar inputs |
| | Forecasts get blurrier further ahead |

---

## Glossary

| Term | Meaning |
|---|---|
| **NDVI** | (NIR − Red) / (NIR + Red). Healthy plants reflect lots of near-infrared and absorb red, so they score high |
| **Minicube** | One sample: a small square of land × time × data layers |
| **Climatology** | The average greenness for this place on this day of the year, from other years. "What usually happens" |
| **Persistence** | Assume nothing changes: copy the last clear image forward |
| **R²** | How well the predicted *ups and downs* match reality, 0–1 (1 = perfect) |
| **RMSE** | Typical size of the error in NDVI units (lower is better) |
| **NSE** | Like R² but also punishes wrong levels; below 0 means worse than predicting the average |
| **\|bias\|** | How far off the average level is, ignoring the pattern |
| **Outperformance score** | % of minicubes where a model beats climatology on at least 3 of the 4 metrics |
| **Transformer / attention** | A network where each input element weighs how much every other element matters |
| **Self-supervised** | Learning without human labels; here the future images are the labels |
| **Masked token modelling** | Hide parts of the input during training and make the model fill them in |
| **Ablation** | Remove one part of the model to see how much it mattered |
| **OOD** | Out of distribution: test data unlike the training data (new years or places) |
| **Lead time / horizon** | How far into the future a prediction is |
