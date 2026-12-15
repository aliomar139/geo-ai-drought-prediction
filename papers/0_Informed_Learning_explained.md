# Paper 0, explained: Informed Learning for Estimating Drought Stress

Miranda, Charfuelan, Valdenegro-Toro and Dengel, ECAI 2025. [arXiv 2510.18648](https://arxiv.org/abs/2510.18648) · [code](https://github.com/mmiranda-l/Yield-Loss) · PDF: `0_Informed_Learning_Drought_Stress_Miranda2025_arXiv2510.18648.pdf`

## Summary

The authors want to predict how much grain each 10 m patch of a cereal field will give, and also show where and when a lack of water cut that harvest. Their model is an LSTM, a network that reads a sequence one step at a time. For each patch it reads the season's Sentinel-2 images and ERA5 weather, and at every step it estimates two things: how much water the crop actually used (ETa), and how badly this crop suffers when water runs short (Ky). A standard FAO formula then compares that water use with what the crop would have used with plenty of water (ETx, which comes from a crop model) and turns the gap into lost yield. An extra training rule stops ETa from going below zero or above ETx, so the water numbers stay realistic. Because the yield has to come out of that water formula, the model also gives back a 10 m map of drought stress. On 54 Swiss cereal fields from 2017 to 2021, the version with attention (an extra layer that lets it weigh some dates more than others) scored R² 0.82, where 1.0 would be perfect, with an average error of 0.86 tonnes per hectare. That beat a plain LSTM (0.80), a Transformer (0.73) and linear regression (0.70). On a year it had never seen, though, its best score fell to 0.41. Our own check also found a broken data file and a bug in the scoring code, so these numbers still need checking by someone else.

## Their solution in short

Don't let the network guess yield freely; make it explain yield through water. The LSTM estimates how much water the crop used and how sensitive it is to shortage, and FAO's yield-response formula turns that into yield, so a model trained only on harvest data also hands back a 10 m map of drought stress.

## The approach, step by step

1. **Turn harvester logs into a yield map.** The combine's GPS yield points are cleaned and interpolated onto a 10 m grid (done by Perich et al. 2023, whose data this paper reuses). Each pixel gets one number: tonnes per hectare.
2. **Stack the inputs for each pixel.** Every Sentinel-2 image between sowing and harvest (16 to 55 dates per field), plus ERA5 rain and min/max temperature aggregated over the days between consecutive satellite dates, so weather and imagery share one timeline.
3. **Simulate how much water the crop wanted (ETx).** The FAO-56 crop-water model (pyfao56) takes ERA5 weather, soil properties from SoilGrids and HiHydroSoil, and standard cereal crop coefficients, and returns daily ETx for each field. It's a single curve per field, with no detail inside it.
4. **Let an LSTM read the season.** A 2-layer LSTM (128 units, optionally with temporal attention) walks through the pixel's time series and, at every step, outputs two numbers: ETa (water actually used) and Ky (sensitivity to shortage).
5. **Push the outputs through physics.** Yield loss = sum over the season of Ky × (1 − ETa/ETx); predicted yield = highest yield in the dataset × (1 − loss). The network never outputs yield directly.
6. **Train on yield alone.** Nobody measured ETa in these fields, so the only label is the harvest. The loss is the yield error plus a penalty that punishes ETa below 0 or above ETx and gently pulls it toward ETx. Because the yield has to come out right *through* the water formula, the network learns a believable ETa map as a side effect. That's how a coarse field-level ETx becomes a 10 m stress map.
7. **Measure uncertainty.** Ten copies of the model are trained from different random starts; where they disagree, the prediction is less trustworthy.
8. **Test two ways.** 10-fold cross-validation (random pixels), and leave-one-year-out (train on four years, predict the fifth), which is the harder and more honest test.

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
