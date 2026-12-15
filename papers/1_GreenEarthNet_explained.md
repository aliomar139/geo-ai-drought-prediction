# Paper 1, explained: GreenEarthNet / Contextformer

Benson et al., "Multi-modal learning for geospatial vegetation forecasting", CVPR 2024. [arXiv 2303.16198](https://arxiv.org/abs/2303.16198) · [code](https://github.com/vitusbenson/greenearthnet) · PDF: `1_GreenEarthNet_Contextformer_Benson2024_arXiv2303.16198.pdf`

## Summary

The authors want to forecast how green each 20 m patch of land in Europe will be over the next 100 days, given the weather expected for that period. That would show how a dry or hot spell will hit a particular field before it happens. "Green" here means NDVI, a standard satellite index where healthy plants score high. Their model, Contextformer, first looks at the latest Sentinel-2 images to see what each small patch looks like now. It then steps forward in time with the weather and predicts how far each patch's greenness will move up or down from its last clear image. They trained it on a new dataset, GreenEarthNet, with 23,816 squares of land 2.56 km wide, each holding satellite images, daily weather, elevation and the authors' own cloud mask. On years the model had never seen (2021 and 2022) it scored R² 0.62, where 1.0 would be perfect, with an average error (RMSE) of 0.14. That was the best of every model they tested. A plain guess of the usual greenness for that time of year already scores 0.58, though, and Contextformer beats that guess in 66.8% of the squares, so the gain is real but small. Giving the models the weather made every one of them better.

## Their solution in short

Treat vegetation like a video that can be predicted, and steer the prediction with weather. Contextformer looks at the last 50 days of satellite images, reads the weather for the coming 100 days, and predicts how much each patch's greenness will move away from where it is now.

## The approach, step by step

1. **Cut Europe into minicubes.** Each one is 128 × 128 pixels at 20 m (2.56 km a side) and holds 30 Sentinel-2 images five days apart (10 for history, 20 as the future to predict), 150 days of daily E-OBS weather and an elevation map.
2. **Clean the images.** Their own UNet cloud detector marks clouds, shadows and snow, and the ESA WorldCover map marks non-vegetation (water, towns, bare rock). Those pixels are left out of both training and scoring, so a passing cloud never counts as a dying field.
3. **Read space first.** A Pyramid Vision Transformer looks at each past image and summarises every 4 × 4 pixel neighbourhood into a feature vector. Handling space and time separately, and keeping only that small neighbourhood in the time model, cut training memory by about 16×.
4. **Then read time, with the weather.** A temporal transformer (built like Presto) follows each neighbourhood through the 10 past steps, with that day's weather embedded at every step, past and future alike.
5. **Predict the change, not the value.** A "delta" decoder takes the last cloud-free NDVI and predicts how far each of the 20 future steps will move away from it. Vegetation mostly persists, so the change is the part worth learning.
6. **Train.** Mean squared error on clear, vegetated pixels only, with the AdamW optimiser, on NVIDIA A40/A100 GPUs, three random seeds per model.
7. **Test where it's hard.** The main test (OOD-t) uses the same places in unseen years, 2021–2022. Two more sets (OOD-s, OOD-st) use 800 squares far from any training location. During testing the model gets the weather that actually happened, which stands in for a perfect weather forecast.
8. **Compare against everything.** Simple rules (climatology, persistence, previous year), local time-series models (Kalman filter, LightGBM, Prophet) and deep video models (ConvLSTM, PredRNN, SimVP, Earthformer), all scored with R², RMSE, NSE, absolute bias and the share of squares where a model beats climatology.

## The problem in one breath

Weather forecasts tell you it'll be hot and dry for six weeks. They don't tell you what that does to *your* field, at the scale where a slope, a soil patch or a crop type makes the difference. This paper builds a weather-aware forecast for plants: give it a weather scenario, get back how green each 20 m pixel will be for the next 100 days.

## What goes in

Each sample is a square of 128 × 128 pixels (2.56 km a side) somewhere in Europe:

- the last 10 Sentinel-2 images, one every 5 days (so 50 days of history), in blue, green, red and near-infrared;
- daily weather from E-OBS for those 50 days **and the next 100**: rain, temperature, humidity, wind, radiation, pressure;
- an elevation map.

The target is NDVI, the standard satellite "greenness" number, for the 20 future steps (100 days).

Clouds are a real headache here, since a cloud drifting over a field looks a lot like the field drying out. So the authors trained their own cloud detector (a UNet) on the CloudSEN12 dataset. It scores F1 0.90, against 0.70 for the cloud mask that ships with Sentinel-2.

## What the model does

Contextformer works in two passes. A vision transformer first looks at each image and summarises small 4 × 4 pixel neighbourhoods. A second transformer then follows each neighbourhood through time, with the weather fed in alongside.

One trick does a lot of the work: the model doesn't predict NDVI from scratch. It starts from the last cloud-free NDVI it saw and predicts only the *change*. Plants mostly look the same next week as this week, so learning the deviation is easier and more stable.

It only learns from clear, vegetated pixels (cropland, forest, grassland, shrubland). Water, towns and clouds are masked out of the loss.

## What they report

On the main test set (same places, unseen years 2021–2022):

| Model | R² | RMSE | Beats climatology on |
|---|---|---|---|
| Contextformer (theirs) | **0.62** | **0.14** | **66.8%** of squares |
| PredRNN | 0.62 | 0.15 | 64.7% |
| ConvLSTM | 0.58 | 0.16 | 53.1% |
| Climatology (average for that date) | 0.58 | 0.18 | n/a |
| Persistence (copy the last image) | 0.00 | 0.23 | 21.8% |

Read that honestly: the seasonal average is already a strong guess, and Contextformer improves on it modestly. Every model got better when given the weather, which is the point of the paper. The first half of the season is easier to predict than the second, because harvest and mowing aren't in the weather data.

## What you need to reproduce it

All public, no accounts:

- Test data: about 14 GB (the full training set is 80 GB, but you don't need it to check their numbers).
- Pretrained models: 2.45 GB on Zenodo (doi 10.5281/zenodo.10793870).
- The repo's `test.py` runs a model and `eval.py` prints the paper's metrics.

The annoying part is the old software: Python 3.10, PyTorch 1.13, PyTorch Lightning 1.7.7. Budget an hour or two for the environment and a GPU for the test run.

## Why pick it / why not

For: low risk. Everything is public and the evaluation script produces the same table as the paper, so the comparison the course asks for is direct. A drought extension is ready-made: run the pretrained model on the "extreme" split (the 2018 European drought, 25.5 GB).

Against: it forecasts greenness, not water stress, so it's one step removed from our topic. It's Europe-only as published (the weather source covers Europe), and a straight reproduction gives less to discuss because it mostly works as advertised.
