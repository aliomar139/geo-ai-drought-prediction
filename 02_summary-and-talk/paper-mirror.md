# The paper, section by section

This file follows the paper's own order, so you can read it instead of the PDF or next to it. Each section opens with a **one-line takeaway**. Read only those for a 3-minute version.

Paper: Benson et al., "Multi-modal learning for geospatial vegetation forecasting", CVPR 2024 ([PDF](../_shared/paper/GreenEarthNet_Contextformer_Benson2024_arXiv2303.16198.pdf)). Unknown word? See the [glossary](explained.md#glossary).

This is a study aid. The graded summary has to be our own writing, so don't paste from here.

| If you want | Go to |
|---|---|
| The background and the goal | [Section 1](#1-introduction-why-this-paper-exists) |
| What others did before | [Section 2](#2-related-work-what-others-had-tried) |
| The task, model, data and scoring | [Section 3](#3-methods-what-they-built) |
| The results | [Section 4](#4-experiments-what-they-found) |
| The authors' conclusion | [Section 5](#5-conclusion-what-the-authors-claim) |
| The extra pages at the end | [Supplement](#supplement-the-extra-pages) |

---

## Abstract

> **In one line:** they built the first dataset made for forecasting vegetation at field scale, and a model that beats the other methods they tested on it.

The abstract makes these claims:

1. Earlier models learned to predict satellite images that *look* real. Whether they got the plants right was hardly studied.
2. **GreenEarthNet** is the new dataset. It comes with a better cloud mask and a scoring method made for vegetation.
3. **Contextformer** is the new model. It mixes satellite images with weather.
4. To the authors' knowledge, these are the first models that work at fine resolution across a continent and also catch *anomalies*, meaning departures from the normal season.

The fourth claim is the one that matters for drought, since a drought is a departure from the normal season.

---

## 1. Introduction: why this paper exists

> **In one line:** people need to know how plants will react to coming weather, and existing models were either too coarse or trained for the wrong goal.

### Who needs this

- **Farmers** want to know how their land may react to a given weather scenario.
- **Humanitarian organisations** want to see where drought will hit herding communities, early enough to act before a famine.
- **Forest planners** need to know how new forests will cope with a future climate.

### Why it is hard

A model has to handle three things together. Plants have memory, so last month's dry soil still counts. Neighbouring land matters, because a river or a slope changes how much water is available. And weather keeps pushing the plants away from their usual season.

### What was missing

| Earlier approach | What it did well | What went wrong |
|---|---|---|
| **Global, coarse** (AVHRR and MODIS satellites) | Long records of the whole planet | One pixel mixes many fields. Winter wheat and maize next to each other can move in opposite directions, and the pixel shows only the blend |
| **Local, sharp** (Sentinel-2 and Landsat) | Sees single fields | Trained to make realistic images, so nobody knew if the vegetation was right |

The main sharp dataset was **EarthNet2021**, made partly by the same authors. They list its weaknesses openly: a faulty cloud mask, too few baselines, and scores that are hard to interpret. It also had no *climatology* baseline.

### Why climatology matters so much

Fields turn green in spring and brown in autumn every year. A model that has learned only this will look good while telling a farmer nothing new. Climatology is that yearly average, used as a forecast, so beating it shows the model knows something about *this* year.

### What the paper contributes

1. The GreenEarthNet dataset, with a new cloud mask and new scoring.
2. The Contextformer model.
3. A comparison with a wide range of other models.

They kept the same training locations as EarthNet2021, so the older models can be tested on the new data too.

---

## 2. Related work: what others had tried

> **In one line:** the paper borrows from vegetation science, video prediction and transformers, and tests the best of each as rivals.

**Vegetation forecasting.** Most studies used coarse satellites. Sentinel-2, in orbit since 2015, made field-scale work possible at up to 10 m. ConvLSTM then became the usual model for predicting satellite images, so it is included as a baseline.

**Learning in space and time.** Sometimes a point's own history is enough, as with electricity demand. Sometimes the neighbours matter, as in video. Nobody knew which case vegetation belongs to, so the authors test both kinds of model.

**Mixing data types with transformers.** Transformers can combine images, weather and maps. Large "foundation models" for satellite data do this already, often by hiding parts of the input and learning to fill them in. Contextformer uses the same trick, but aims at one job: forecasting vegetation.

---

## 3. Methods: what they built

### 3.1 The task

> **In one line:** given 50 days of images, 150 days of weather and a height map, predict greenness for the next 100 days.

The paper writes this as one equation:

> V̂ (steps 11 to 30) = f ( X (steps 1 to 10), C (steps 1 to 30), E ; θ )

| Symbol | Meaning |
|---|---|
| V̂ | Predicted NDVI (greenness). The hat means "predicted" |
| X | Past satellite images, 10 steps of 5 days |
| C | Weather, for the past **and** the future: 30 steps |
| E | Elevation, which doesn't change |
| θ | The numbers the model learns |

C covers all 30 steps while X stops at 10. The model therefore knows the coming weather but not the coming images.

**How it learns.** Training makes the squared error between predicted and real NDVI as small as possible. Only some pixels count: they must be free of cloud, cloud shadow and snow, and be cropland, forest, grassland or shrubland. Why each input was chosen: [explained.md, section 4](explained.md#why-each-input-is-there).

### 3.2 The model: Contextformer

> **In one line:** look at space first, then at time together with the weather, then predict only the change.

The name comes from the small "context patches" of 4 × 4 pixels that it follows through time.

1. A **vision encoder** (a pretrained Pyramid Vision Transformer) reads each image separately. Every patch gets a description that includes its surroundings.
2. A **weather encoder**, a small network, turns the weather into the same format.
3. A **mask** hides cloudy patches and future images.
4. A **temporal transformer** follows each patch through all 30 steps, using the weather at every step.
5. A **delta decoder** predicts how far NDVI moves away from the last cloud-free value.

The authors give reasons for the three main choices:

| Choice | Their reason |
|---|---|
| Space and time handled separately | Surroundings matter but don't move, unlike objects in a video. It also cuts training memory 16 times |
| Patches of 4 × 4 pixels | Sentinel-2 images shift by a fraction of a pixel between dates, and a small patch absorbs that |
| Predict the change only | Vegetation tends to stay as it was, so "no change" is a good place to start |

Diagram, step table and training tricks: [explained.md, section 5](explained.md#5-model-architecture).

### 3.3 The dataset: GreenEarthNet

> **In one line:** 23,816 training squares of Europe with clean satellite images, daily weather and elevation, plus tests on new years and new places.

**One sample** is a *minicube*: a square of 2.56 × 2.56 km with 30 images, 150 days of weather and an elevation map.

**The cloud mask.** A cloud over a field makes NDVI drop just as dying plants would, so a missed cloud becomes a false drought. The authors trained their own detector and compared it with others (Table 1). F1 combines how many clouds are found with how many alarms are right; 1 is perfect.

| Cloud detector | F1 | Usable with this dataset? |
|---|---|---|
| Sen2Cor (used in EarthNet2021) | 0.70 | Yes |
| KappaMask | 0.81 | No, needs more bands |
| FMask | 0.85 | No, needs other data |
| **Their UNet, 4 bands** | **0.90** | **Yes, this is the main one** |
| Their UNet + Sen2Cor for snow | 0.88 | Yes. Finds more bad pixels, with more false alarms |
| Their UNet, 13 bands | 0.93 | No, the dataset has only 4 bands |

**The tests.** Weather is similar over hundreds of kilometres. A test square near a training square, in the same year, would have almost the same weather, and the test would be too easy. So they separate tests by year, by place, or by both:

| Set | Places | Years | Question it answers |
|---|---|---|---|
| Train | 23,816 squares | 2017 to 2020 | |
| Val | 245, near training | 2020 | When should training stop? |
| **OOD-t (main)** | Same as Val | 2021 to 2022 | Does it work in a **new year**? |
| OOD-s | 800, far from training | 2017 to 2019 | Does it work in a **new place**? |
| OOD-st | Same as OOD-s | 2021 to 2022 | Both at once? |

Each test year has four forecast periods: March to May, May to July, July to September, September to November.

### 3.4 How they score

> **In one line:** four metrics per pixel, plus the share of squares where the model beats climatology.

| Metric | Plain meaning | Best value |
|---|---|---|
| R² | Do the ups and downs match? Ignores a constant shift | 1 |
| RMSE | Typical size of the error, in NDVI units | 0 |
| NSE | Like R², but also punishes wrong levels. Below 0 is worse than always guessing the pixel's average | 1 |
| \|bias\| | Is the average level too high or too low? | 0 |
| **Outperformance** | Share of squares where the model beats climatology on at least 3 of the 4 metrics, by a set margin | 100% |

The margin is 0.01 for RMSE and |bias|, and 0.05 for R² and NSE. They also report RMSE over the first 25 days.

**Which pixels count?** Vegetated pixels that are not flooded, have enough clear images, and change noticeably during the period. Flat, easy pixels are left out on purpose, so the scores are cautious. Each land cover type then gets equal weight, which stops the most common one from dominating.

### 3.5 The rivals

> **In one line:** they compare against simple guesses, per-pixel statistics, older satellite models and video models, because nobody knew which kind would do best.

| Group | Models | The question behind it |
|---|---|---|
| Simple guesses | Persistence (nothing changes), previous year, climatology | Is machine learning needed? |
| One pixel at a time | Kalman filter, LightGBM, Prophet | Is a pixel's own history enough? |
| EarthNet2021 winners | ConvLSTM, SG-ConvLSTM, Earthformer | Were the old models good enough? |
| Retrained or adapted by the authors | ConvLSTM, Earthformer, PredRNN, SimVP | Can video models do this job? |

The per-pixel models are very slow: about 3 hours per square, against seconds for deep learning.

### 3.6 Training details

> **In one line:** a standard setup in PyTorch on large GPUs.

The models are trained with the AdamW optimiser on Nvidia A40 and A100 GPUs. Contextformer, ConvLSTM, PredRNN and SimVP are each trained three times from different random starts (*seeds*), so the tables can show how much luck matters. Earthformer was trained once because it is ten times larger.

---

## 4. Experiments: what they found

### 4.1 Main comparison

> **In one line:** Contextformer is best or tied for best on every metric, and the video models come close.

Selected rows of Table 2, on new years (OOD-t):

| Model | R² | RMSE | NSE | \|bias\| | Beats climatology | RMSE, first 25 days |
|---|---|---|---|---|---|---|
| Persistence | 0.00 | 0.23 | -1.28 | 0.17 | 21.8% | 0.09 |
| Climatology | 0.58 | 0.18 | -0.34 | 0.13 | n.a. | 0.16 |
| Prophet (per pixel) | 0.57 | 0.16 | -0.05 | 0.11 | 60.6% | 0.13 |
| ConvLSTM, retrained | 0.58 | 0.16 | -0.13 | 0.11 | 53.1% | 0.11 |
| SimVP | 0.60 | 0.15 | 0.03 | 0.09 | 64.1% | 0.10 |
| PredRNN | 0.62 | 0.15 | 0.03 | 0.10 | 64.7% | 0.10 |
| **Contextformer** | **0.62** | **0.14** | **0.09** | **0.09** | **66.8%** | **0.08** |

How to read it:

- **Persistence** has R² 0 because a flat line has no ups and downs. Yet it does well in the first 25 days, since plants change slowly.
- **Climatology** gets the season right (R² 0.58) but often the wrong level for this year (NSE -0.34). Contextformer gains most on the level.
- **The old EarthNet2021 models** (not in this table) beat climatology on fewer than half of the squares. The authors blame training for realistic images and the bad cloud mask.
- **Prophet** does surprisingly well. It sees years of history for each pixel, while the deep models see 50 days.

![Figure 3 of the paper: target, forecast and difference for one square in Romania](output/slides/assets/img/fig3-example.png)

*Figure 3 of the paper: one square near Oradea, Romania. The forecast follows the season of each crop field, and gets smoother further ahead.*

### 4.2 Does weather help?

> **In one line:** yes, for every model and every metric.

They trained four models with and without weather. All four got worse without it. ConvLSTM lost most, possibly because it sees only a small area around each pixel and can't make up for the missing weather.

![Figure 4 of the paper: scores with weather in blue and without in orange](output/slides/assets/img/fig4-weather.png)

*Figure 4 of the paper: blue is with weather, orange is without.*

### 4.3 Do the neighbours matter?

> **In one line:** yes. Mixing up the pixels makes every model that uses its surroundings worse.

Field borders don't move, so it wasn't obvious that a model needs to look around a pixel. They tested it by shuffling all pixels randomly in space, which destroys the surroundings but keeps each pixel's own history.

| Model | R² normal | R² shuffled |
|---|---|---|
| 1x1 LSTM (sees one pixel only) | 0.53 | 0.53 |
| SimVP | 0.60 | 0.49 |
| PredRNN | 0.62 | 0.45 |
| Contextformer | 0.62 | 0.55 |

The one-pixel model doesn't notice, as expected. The others lose skill, so they were using their surroundings.

### 4.4 Which parts of the model matter?

> **In one line:** training the vision encoder further helps most, and predicting the change adds a bit more.

This is an *ablation*: change one part and see what happens.

| Version | R² | Beats climatology |
|---|---|---|
| Vision encoder kept frozen | 0.57 | 46.1% |
| Simple network instead of the vision encoder | 0.58 | 58.3% |
| Vision encoder trained further | 0.62 | 62.3% |
| + start from the last clear NDVI | 0.62 | 65.1% |
| + hide cloudy patches too = **Contextformer** | 0.62 | 66.8% |
| Same, but larger (16 million parameters) | 0.61 | 67.3% |

Hiding cloudy patches *without* starting from the last clear NDVI made it slightly worse (61.8%). The larger model gains almost nothing, which the authors read as a need for more data.

### 4.5 Strengths and limits

> **In one line:** it is better in the first half of the season, struggles with things people do to fields, and loses part of its lead in new places.

- **Season.** The first half of the season is easier. Later come harvest, mowing and fires, which weather can't predict.
- **Year.** 2022 was predicted better than 2021 until September, then the order switched.
- **New places.** R² is 0.54 against 0.50 for climatology on OOD-s, and 0.58 against 0.56 on OOD-st. The lead is smaller than on the main test.
- **Weather forecasts.** The model was given the weather that really happened. A real system would only have a forecast. The authors expect that extra error to pass through without breaking the model, but they did not test it.

![Figure 5 of the paper: R² per season and land cover](output/slides/assets/img/fig5-seasons.png)

*Figure 5 of the paper: R² per season and land cover, 2021 in blue and 2022 in orange.*

---

## 5. Conclusion: what the authors claim

> **In one line:** Contextformer beats earlier models and climatology, so the authors see real uses in aid planning and carbon monitoring.

They say that, to their knowledge, nobody had compared such models with climatology before, and that beating it suggests the models are useful in practice.

Three cautions when you repeat this:

- The lead over climatology is modest in R² (0.62 against 0.58), and larger in RMSE and NSE.
- "Useful in practice" is a suggestion. No farmer or aid group tested it.
- Drought is a motivation in the introduction. The paper has **no drought experiment**. We added one: see [our-idea.md](our-idea.md).

---

## Supplement: the extra pages

| Part | What it covers | What to remember |
|---|---|---|
| **A. Model details** | Settings of every model | Contextformer: 256 features per patch, 3 transformer layers with 8 heads, 100 epochs, batch size 32, two A100 GPUs |
| **B. Weather ablations** | How to feed weather into PredRNN and SimVP, by simple concatenation, *FiLM* (weather rescales and shifts the features) or cross-attention | Simple concatenation should be avoided. FiLM is best early in PredRNN and in the middle of SimVP. Most variants beat climatology for about 50 days, then fall behind |
| **C. More on strengths** | Maps and landforms | Works well on cropland in Iberia and northern France and forests in the Balkans. Harder in Poland, mountains, and near cities and coasts |
| **D. Land cover** | Maps per land cover | Shown for PredRNN |
| **E. Outperformance check** | Do other margins change the ranking? | No. Contextformer stays first |
| **F. Speed** | Time for 1,024 squares on one A40 GPU | Contextformer 29 s, PredRNN 16 s, SimVP 7 s. Contextformer is the most accurate of the three, not the fastest |
| **G. Carbon** | Estimating carbon uptake of a meadow from NDVI | Fair with observed NDVI (R² 0.53), weak with forecast NDVI (0.21), and poor after 75 days |

---

## Did the paper's numbers hold up?

Mostly yes. We reran the published models and matched almost every table. The overview is in [our results](../03_reproduction/README.md), and every value that differs is in [gaps.md](../03_reproduction/findings/gaps.md).
