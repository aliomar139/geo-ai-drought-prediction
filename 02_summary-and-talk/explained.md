# GreenEarthNet / Contextformer, explained

Benson et al., "Multi-modal learning for geospatial vegetation forecasting", CVPR 2024 · [arXiv 2303.16198](https://arxiv.org/abs/2303.16198) · [code](https://github.com/vitusbenson/greenearthnet) · PDF: [GreenEarthNet_Contextformer_Benson2024_arXiv2303.16198.pdf](../_shared/paper/GreenEarthNet_Contextformer_Benson2024_arXiv2303.16198.pdf)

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
| **In: weather** | Rain, mean/min/max temperature, humidity, wind, solar radiation, air pressure: daily, for the **past 50 + future 100 days** | 150 days, summarised as mean, min and max per 5 days: 30 steps × 24 numbers |
| **In: elevation** | Height map of the square, from 3 different sources | 3 × 128 × 128 |
| **Out: future greenness** | NDVI for each pixel, every 5 days for 100 days | 20 × 128 × 128 |

**What it predicts:** NDVI, a greenness number from about −1 to 1. Healthy, dense vegetation is around 0.6–0.9; bare soil is around 0.1–0.2.

**Important limit:** at test time it's given the **real** future weather, not a weather forecast. That shows what it can do with a perfect forecast.

### Why each input is there

Three questions decide how green a field will be: what is growing there now, what weather is coming, and what kind of ground it stands on. Each input group answers one of them.

The paper lists its inputs without defending them one by one. Where the paper or our own runs give evidence, the text says so. The other reasons are general plant science.

**1. Past satellite images: what is growing there now?**

| Input | What it tells the model | Why it helps |
|---|---|---|
| **Red** (B04) | How much red light the leaves absorb for photosynthesis | Healthy leaves look dark in red. Red rises when a crop dries out or is harvested |
| **Near-infrared** (B8A) | How much leaf there is, and how intact it is | Leaf tissue reflects near-infrared strongly, so a dense canopy looks bright |
| **Green** (B03) | Leaf colour | Helps tell crops, grass and forest apart |
| **Blue** (B02) | Soil, haze and thin cloud | Helps tell bare ground and leftover haze from plants |
| **NDVI** | Red and near-infrared combined into one greenness number | It is also the thing being predicted, so the model sees its own target's history |

Ten images are given instead of one because the *direction* matters. A wheat field at NDVI 0.5 may be growing in April or ripening in June, and one image can't tell those apart.

**2. Weather: what is about to happen to the plants?**

| Input (E-OBS code) | What it signifies | Link to drought |
|---|---|---|
| **Rainfall** (`rr`) | Water coming in | The supply side. Little rain for weeks empties the soil |
| **Mean temperature** (`tg`) | How fast plants grow and develop | Warm springs start growth earlier; heat speeds up ripening |
| **Minimum temperature** (`tn`) | Cold nights and frost | Frost can stop or damage growth |
| **Maximum temperature** (`tx`) | Heat stress in the afternoon | Hot days raise water demand and can damage leaves |
| **Humidity** (`hu`) | How dry the air is | Dry air pulls more water out of leaves |
| **Solar radiation** (`qq`) | Energy for photosynthesis | Also drives evaporation, so sun without rain dries the soil |
| **Wind** (`fg`) | How fast moist air is carried away from the leaves | More wind usually means more water loss |
| **Air pressure** (`pp`) | The general weather pattern | High pressure often goes with dry, clear spells. An indirect signal |

Read together, these describe a *water balance*: rain is what comes in, while temperature, humidity, radiation and wind set how much goes out. The model never receives soil moisture, so it has to infer dryness from this balance.

- **Why past weather too?** Plants remember. A dry April can still hurt in June, because the soil starts the summer half empty. The paper calls this *ecological memory*.
- **Why future weather?** The task is "if the weather does X, how green will it be?", so X has to be an input.
- **Why mean, min and max per 5 days?** Images come every 5 days, so weather is put on the same clock. The min and max keep a single hot day or a rain burst visible, which an average alone would hide. That gives 8 variables × 3 = 24 numbers per step.
- **Does it help?** Yes. Without weather, Contextformer's R² falls from 0.62 to 0.56 in [our rerun](../03_reproduction/findings/drought_check.md).
- **Limit:** E-OBS cells are about 10 km wide, and a minicube gets a single weather series. Differences between two neighbouring fields must come from the images and the elevation.

**3. Elevation: what kind of ground is it?**

Height shows slopes, valleys and ridges. The paper's example is that plants on a north-facing slope near a river react differently to drought than plants on a rocky south-facing one. Water collects in low ground, and temperature drops with height. Three elevation maps are supplied (NASA, ALOS, Copernicus) because each has its own errors.

**Given to the model as a filter:** the cloud mask. It says which pixels to ignore, so a cloud isn't read as dying plants.

**Not given to the model:** land cover, crop type, irrigation and soil. Land cover is used only to choose which pixels count in the loss and the scores. The missing three matter for our topic: see [our-idea.md](our-idea.md).

---

## 5. Model architecture

> **In one line:** a vision transformer reads each image, a temporal transformer reads the timeline with the weather, and small decoders output "how much greener or browner than the last clear look".

### The whole model on one page

```mermaid
flowchart TB
    IMG["<b>Past images + elevation</b><br/>10 images, 128 × 128 pixels"]
    WX["<b>Weather</b><br/>50 past + 100 future days"]
    VE["<b>1. Vision encoder</b> (PVT v2)<br/>looks across SPACE, one image at a time"]
    ME["<b>2. Weather encoder</b> (small MLP)<br/>turns 24 weather numbers into features"]
    MASK["<b>3. Mask</b><br/>hides cloudy patches and all future images"]
    ADD["<b>4. Add</b><br/>patch + weather + position in time"]
    TT["<b>5. Temporal transformer</b><br/>looks across TIME, one patch at a time"]
    DD["<b>6. Delta decoder</b> (small MLP)<br/>predicts the change δ"]
    LAST["<b>Last cloud-free NDVI</b><br/>the starting point V₀"]
    OUT["<b>Forecast = V₀ + δ</b><br/>20 NDVI maps, one per 5 days"]

    IMG --> VE --> MASK --> ADD
    WX --> ME --> ADD
    ADD --> TT --> DD --> OUT
    IMG --> LAST --> OUT

    classDef data fill:#eef2f7,stroke:#64748b,color:#111
    classDef space fill:#ffe6cc,stroke:#d79b00,color:#111
    classDef time fill:#d5e8d4,stroke:#82b366,color:#111
    classDef mlp fill:#f8cecc,stroke:#b85450,color:#111
    classDef fixed fill:#dae8fc,stroke:#6c8ebf,color:#111
    class IMG,WX data
    class VE space
    class TT time
    class ME,DD mlp
    class MASK,ADD,LAST,OUT fixed
```

The colours follow the paper's Figure 2: orange is the vision transformer, green the temporal transformer, red the small MLPs, and blue the steps with nothing to learn. If your viewer shows code instead of a diagram, open the file on GitHub.

<details>
<summary>The paper's own figure (Figure 2)</summary>

![Figure 2 of the paper: the Contextformer architecture](output/slides/assets/img/fig2-contextformer.png)

</details>

### Step by step, following one patch

Pick one 4 × 4-pixel patch, 80 × 80 m of a wheat field. A minicube has 32 × 32 = 1,024 such patches.

| Step | What goes in | What happens | What comes out |
|---|---|---|---|
| **1. Vision encoder** | One image: 4 bands + NDVI + 3 elevation maps | The whole image is viewed at several zoom levels, so the patch also learns about its surroundings | 256 numbers describing the patch on that date |
| **2. Weather encoder** | 24 weather numbers for one 5-day step | A small network rewrites them in the same format as the patch | 256 numbers describing the weather |
| **3. Mask** | The patch on all 30 dates | Dates with a cloud in the patch, and all 20 future dates, are replaced by a learned "nothing seen here" token | 30 slots, many of them blank |
| **4. Add** | Patch + weather + position in time | The three are summed. Blank dates still carry their weather | 30 slots that all know their date and weather |
| **5. Temporal transformer** | The 30 slots of this patch | Each date looks at all other dates. Future slots fill themselves in from past images and from the weather | 30 updated slots |
| **6. Delta decoder** | Each of the 20 future slots | Predicts how far NDVI moves from the last clear look | 16 changes per date, one per pixel |
| **Output** | Last clear NDVI + change | Simple addition | NDVI for each pixel on 20 future dates |

**Example with invented numbers:** the last clear NDVI is 0.70. For day 60, after a hot and dry spell, the decoder predicts −0.25. The forecast is 0.70 − 0.25 = 0.45.

### The building blocks, defined

| Term | Meaning | Where it is used |
|---|---|---|
| **Transformer** | A network built on *attention*: every element looks at every other element and decides which ones matter | Steps 1 and 5 |
| **Vision Transformer (ViT)** | A transformer for images. It cuts the image into patches and treats each one like a word in a sentence | The idea behind step 1 |
| **PVT v2, size B0** | A ViT that views the image at several zoom levels (a "pyramid"). It starts from weights learned on ImageNet photos and is trained further here | Step 1 |
| **Presto-style encoder** | A standard transformer run along time, built like the remote-sensing model Presto. Here: 3 layers with 8 attention heads each | Step 5 |
| **MLP** | The simplest neural network: a few fully connected layers | Steps 2 and 6 |
| ***Token*** | One slot in the transformer's input. Here, one patch on one date | Steps 3 to 5 |
| ***Positional encoding*** | A sin/cos signal that tells the transformer "this is step 7 of 30" | Step 4 |

### How it is trained

The mask in step 3 works differently during training. For each batch, a coin flip picks one of two exercises:

- **Forecast:** hide all future images. This is the real task.
- **Fill the gaps:** hide 70% of patches at random, but never the first 3 dates. The model has to work out what happened in between, so it learns how weather and greenness move together.

This trick is called ***masked token modelling***. Cloudy patches are hidden in both exercises. At test time only the first one is used, so the model never sees a future image.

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

> **In one line:** everything is public. The hard parts were old software, a flaky data server and a climatology baseline whose data we had to rebuild. We've done it: see [our results](../03_reproduction/README.md).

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
1. The climatology baseline needs full multi-year cubes that aren't public. We rebuilt them for the 238 OOD-t locations with the authors' cube builder (task A2 in [../../03_reproduction/REPRODUCTION_PLAN.md](../03_reproduction/REPRODUCTION_PLAN.md)); we get 67.1% for "beats climatology", the paper 66.8%.
2. The data server sometimes returns an expired certificate, so downloads need retries.
3. Colab's Python is too new for PyTorch 1.13 and needs a separate Python 3.10 environment.
4. Configs use 32 data-loading workers; free cloud machines have 2–4 CPUs, so lower it.

**Our drought extension** (done, not in the paper): we compared 2022, a hotter year with a dry spring and early summer, with 2021. Results: [drought_check.md](../03_reproduction/findings/drought_check.md). What they mean for our topic: [our-idea.md](our-idea.md).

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
