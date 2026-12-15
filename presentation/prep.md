# Presentation prep

Two talks are coming:

1. **Today (15 Dec):** paper selection + short justification, for Dr. Ghandour's approval.
2. **29 Dec:** 5-minute presentation of the chosen paper (plus your own 2–4 page LaTeX summary).

The course guidelines say the summary report must be your own writing, not AI-generated, and the talk has to show *your* understanding. Use this file as a study aid: build the slides and the wording yourselves.

---

## Part 1: Selection pitch (today, about 1 minute)

Cover four things in your own words:

- **Topic link:** our project is AI + Earth observation for agricultural drought (crop water stress, early warning).
- **Paper chosen and why it fits:**
  - Paper 0 estimates crop water use and drought stress at 10 m.
  - Paper 1 forecasts vegetation response to weather up to 100 days ahead.
- **Reproducibility (a hard requirement):** public repo, data source and evaluation metrics. For paper 0, say plainly that the hosted data is broken and how you'll rebuild it.
- **What you'll add:** paper 0: fixed scoring + per-field split + unseen-year test. Paper 1: test on the 2018-drought split.

---

## Part 2: The 5-minute talk (29 Dec)

The guidelines list six things to cover. Suggested timing:

| Section | Time | Paper 0 | Paper 1 |
|---|---|---|---|
| Motivation | 0:40 | Yield loss from drought; crop models are coarse, ML is a black box | Weather forecasts don't say what happens to *your* field |
| Method | 1:15 | LSTM predicts ETa + Ky → FAO yield-response formula → yield; physics penalty keeps ETa ≤ ETx | Vision transformer per image + temporal transformer with weather; predicts change from last clear NDVI |
| Workflow | 0:45 | S2 + ERA5 per pixel → pyfao56 ETx → model → yield + stress map | Minicube (50 days images + 150 days weather + DEM) → cloud mask → model → 100-day NDVI |
| Setup & data | 0:45 | SwissYield, 54 fields, 2017–21, 10-fold CV + leave-one-year-out | GreenEarthNet, 23.8k training cubes, Europe, test on 2021–22 |
| Key findings | 0:50 | R² 0.82 (their split) vs 0.41 unseen year; your reproduced numbers | R² 0.62 vs 0.58 climatology, beats it on 66.8%; your reproduced numbers |
| Limitations | 0:45 | Broken data, scoring bug, leaky split, one country, one crop type | Modest gain over climatology, Europe only, harvest/mowing unpredictable, uses observed (not forecast) weather |

One slide per row, six slides. Put one number or one picture per slide, not paragraphs.

---

## Part 3: Questions you'll likely get

**Both papers**

- *Why this paper and not another?* Public code + data path + direct link to drought; name what you rejected (archive has the list) and why: too much data, no code, or wrong topic.
- *Did your numbers match?* Give both numbers and one reason for any gap.

**Paper 0**

- *What are ETa, ETx and Ky?*
  - ETa is the water the crop actually used; ETx is what it would use with no shortage.
  - Ky is how sensitive yield is to the gap between them.
- *Why is the physics loss useful?* It forces the network's water estimate to stay realistic, which is what makes the stress map meaningful.
- *Why does R² collapse on unseen years?* Only 5 years of data, and each year's weather is different. A drought year is exactly the case it hasn't seen.
- *What was the scoring bug?* True and predicted values were passed in swapped order, so R² and bias were computed wrongly. RMSE was unaffected.

**Paper 1**

- *What is NDVI?* A greenness index from red and near-infrared reflectance; healthy vegetation scores high.
- *Why predict the change instead of NDVI directly?* Vegetation mostly persists week to week, so the change is smaller and easier to learn.
- *Why is climatology such a strong baseline?* Seasons repeat; the hard part is the deviation from the usual year.
- *How would this work outside Europe?* Swap E-OBS weather for ERA5 and fine-tune; the cube builder already works worldwide.

---

## Checklist before you present

- [ ] Choose the paper (decision rule in [../papers/README.md](../papers/README.md))
- [ ] Read the chosen paper's PDF once end to end
- [ ] Read its `*_explained.md`
- [ ] Draft your own 6 slides
- [ ] Rehearse aloud once with a timer (target 4:45)
- [ ] Answer the Part 3 questions out loud without notes
