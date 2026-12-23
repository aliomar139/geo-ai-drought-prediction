# Presentation prep: GreenEarthNet / Contextformer

**29 Dec:** 5-minute presentation of the paper, plus your own 2–4 page LaTeX summary.

The course guidelines say the summary report must be your own writing, not AI-generated, and the talk has to show *your* understanding. Use this file as a study aid: build the slides and the wording yourselves.

---

## The 5-minute talk

The guidelines list six things to cover. Suggested timing:

| Section | Time | Content |
|---|---|---|
| Motivation | 0:40 | Weather forecasts don't say what happens to *your* field |
| Method | 1:15 | Vision transformer per image + temporal transformer with weather; predicts change from last clear NDVI |
| Workflow | 0:45 | Minicube (50 days images + 150 days weather + DEM) → cloud mask → model → 100-day NDVI |
| Setup & data | 0:45 | GreenEarthNet, 23.8k training cubes, Europe, test on 2021–22 |
| Key findings | 0:50 | R² 0.62 vs 0.58 climatology, beats it on 66.8%; your reproduced numbers |
| Limitations | 0:45 | Modest gain over climatology, Europe only, harvest/mowing unpredictable, uses observed (not forecast) weather |

One slide per row, six slides. Put one number or one picture per slide, not paragraphs.

---

## Questions you'll likely get

- *Why this paper and not another?* Public code, public data, an eval script that reproduces the paper's table, and a built-in drought test (summer 2022 in the test set, unseen during training). Name what you rejected and why: broken data, too much data, no code, or wrong topic.
- *Did your numbers match?* Give both numbers and one reason for any gap. The gaps are listed in [../03_reproduction/findings/gaps.md](../03_reproduction/findings/gaps.md).
- *What is NDVI?* A greenness index from red and near-infrared reflectance; healthy vegetation scores high.
- *Why predict the change instead of NDVI directly?* Vegetation mostly persists week to week, so the change is smaller and easier to learn.
- *Why is climatology such a strong baseline?* Seasons repeat; the hard part is the deviation from the usual year.
- *How does this relate to drought?* It forecasts how vegetation responds to a dry or hot weather scenario; testing it on a drought period would be the next step. The test set already contains summer 2022.
- *How would this work outside Europe?* Swap E-OBS weather for ERA5 and fine-tune; the cube builder already works worldwide.

---

## Checklist before you present

- [ ] Read the PDF once end to end
- [ ] Read [../_shared/paper/explained.md](../_shared/paper/explained.md)
- [x] Run the pretrained model: R² 0.622, RMSE 0.141, beats climatology on 67.1% (paper: 0.62, 0.14, 66.8%). All results: [../03_reproduction/README.md](../03_reproduction/README.md)
- [ ] Draft your own 6 slides
- [ ] Rehearse aloud once with a timer (target 4:45)
- [ ] Answer the questions above out loud without notes
