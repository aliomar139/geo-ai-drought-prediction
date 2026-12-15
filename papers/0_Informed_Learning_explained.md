# Paper 0, explained: Informed Learning for Estimating Drought Stress

Miranda, Charfuelan, Valdenegro-Toro and Dengel, ECAI 2025. [arXiv 2510.18648](https://arxiv.org/abs/2510.18648) · [code](https://github.com/mmiranda-l/Yield-Loss) · PDF: `0_Informed_Learning_Drought_Stress_Miranda2025_arXiv2510.18648.pdf`

## The problem in one breath

Farmers and insurers want to know how much grain a field will give and which parts of the field are suffering from a lack of water. Crop simulation models get the physics right but are coarse and hard to calibrate; plain machine learning is accurate but can't tell you *why* yield dropped. This paper forces a neural network to explain yield through water.

## What goes in

Swiss combine harvesters log how much grain comes off every few metres. The authors use 54 of those yield maps from cereal fields, 2017 to 2021, cut into 10 m pixels: about 54,000 pixels in total.

For each pixel they stack a Sentinel-2 time series from sowing to harvest, plus rain and min/max temperature from ERA5. Separately, a standard FAO crop model (pyfao56) computes **ETx**, the water a perfectly watered crop *would* use on each day. That number is the same for a whole field; it has no detail inside the field.

## What the model does

An LSTM reads the season pixel by pixel and, at every time step, outputs two numbers:

- **ETa**: how much water the crop actually used. When ETa falls below ETx, the crop is stressed.
- **Ky**: how much that particular crop, at that growth stage, loses yield when it's short of water.

Those two numbers then pass through a formula FAO published in 1979: yield loss = Ky × (1 − ETa/ETx), added up over the season. Predicted yield = best yield in the dataset × (1 − loss).

The only thing the model is graded on is whether that final yield matches the harvester's measurement. A second "physics" penalty keeps ETa between 0 and ETx so the water numbers stay believable. Because the network has to route its answer through water use, you get a **10 m map of drought stress** for free, something the crop model alone can't produce.

A version with temporal attention (PG-LSTMattn) and an ensemble of 10 models (for uncertainty) round it out.

## What they report

| Model | R² | RMSE (t/ha) |
|---|---|---|
| PG-LSTMattn (theirs) | **0.82** | 0.86 |
| PG-LSTM (theirs) | 0.81 | 0.87 |
| Plain LSTM | 0.80 | 0.90 |
| Transformer | 0.73 | 1.05 |
| Linear regression | 0.70 | 1.10 |

Two results matter more than the headline. Holding out a whole year drops the best R² to **0.41**, and several years go negative (worse than predicting the average). And the predicted yield loss tracks the predicted water shortage (correlation −0.45), so the model did learn the water–yield link it was built around.

## What we found when we tested it (14 Dec 2026)

- **The authors' data file is broken.** Google Drive serves 21.5 MB of a 432 MB file, and it can't be opened.
- **The scoring code swaps true and predicted values.** On a test case it reports R² 0.475 where the right answer is 0.734, so the paper's R² can't be taken at face value.
- **The default split leaks.** Pixels from the same field land in both training and test sets, which inflates scores.
- The code runs after 3 small fixes. Details: [../notes/yield-loss-reproduction.md](../notes/yield-loss-reproduction.md).

## Can we rebuild the data?

Probably. The original Swiss study's ETH record ([handle 20.500.11850/581023](https://www.research-collection.ethz.ch/handle/20.500.11850/581023), CC BY-NC, 89 MB) contains pixel-level yield, Sentinel-2 features and weather as CSV files, plus that study's code. We'd add ETx from pyfao56 + ERA5, then reshape it all into the format the Yield-Loss code reads.

Unchecked: whether those CSVs include pixel coordinates and sowing/harvest dates. If they do, the rebuild is roughly 3–5 days. If not, it can stretch to 2–3 weeks.

## Why pick it / why not

For: it's the closest paper to our drought-stress topic, it runs on a laptop, and a careful reproduction (fixed scoring, split by field, unseen years) is a real contribution to discuss.

Against: the rebuilt dataset won't match theirs exactly, so our numbers will differ, and the rebuild could eat the time before the 12 January report.
