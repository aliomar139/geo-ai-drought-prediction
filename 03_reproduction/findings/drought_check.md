# Drought check: does the weather input matter more in a dry year? (not in the paper)

**In short:** an extension for our topic, crop water stress. The main test set has the same 238 locations in 2021 and in 2022, and 2022 was drier and hotter there in spring and early summer. From March to September, Contextformer gains much more from its weather input in 2022 than in 2021, on cropland and on the other land covers. At the same location, the more rainfall dropped from 2021 to 2022, the more the model without weather overestimated greenness. On the way we measured what the Sentinel-2 offset in the 2022 cubes does to the paper's scores: removing it lowers Contextformer's R² on the main test set from 0.622 to 0.616 and raises its RMSE from 0.141 to 0.151.

Everything here uses the published Contextformer-6M weights, with and without weather, three seeds each (task E1 in the plan). Terms: R² says how well the predicted rise and fall of greenness (NDVI) follows the real one at a pixel, from 0 to 1. RMSE is the typical size of the error in NDVI units. Bias is observed minus predicted mean NDVI: negative means the model expected greener vegetation than there was.

## The offset in the 2022 cubes, and what it does to the scores

The published 2022 test cubes still carry the +0.1 reflectance offset that Sentinel-2 images have had since 25 January 2022 ([main_test.md](main_test.md), "Why the sets differ"). We measured it in every clear image of the main test set: the darkest 1% of clear land pixels in the red band sit at 0.024 to 0.026 in all 2021 seasons, and at 0.123 to 0.126 in every 2022 image from 25 January on. Spring 2022 images taken before that date sit at 0.018. With 0.1 subtracted, all 2022 seasons sit at 0.023 to 0.026 ([offset_evidence.csv](../results/drought/offset_evidence.csv)).

We wrote a copy of the four 2022 season folders with 0.1 removed from the four bands on those dates (cloud masks and weather unchanged), ran the same six models on it and scored them with the authors' code. Main test set (OOD-t), with the 2021 half unchanged:

| Model | Cubes | R² | RMSE | NSE | \|bias\| | RMSE, first 25 days |
|---|---|---|---|---|---|---|
| Contextformer-6M | as published | 0.622 ± 0.004 | 0.141 ± 0.001 | 0.090 ± 0.014 | 0.092 ± 0.001 | 0.083 ± 0.003 |
| Contextformer-6M | 2022 offset removed | 0.616 ± 0.002 | 0.151 ± 0.001 | 0.084 ± 0.014 | 0.098 ± 0.001 | 0.086 ± 0.000 |
| Contextformer-6M, no weather | as published | 0.563 ± 0.003 | 0.161 ± 0.005 | -0.178 ± 0.056 | 0.107 ± 0.004 | 0.088 ± 0.001 |
| Contextformer-6M, no weather | 2022 offset removed | 0.569 ± 0.012 | 0.173 ± 0.009 | -0.184 ± 0.106 | 0.114 ± 0.009 | 0.092 ± 0.003 |

Mean ± standard deviation over the seeds 42, 97 and 27 ([oodt_offset_check_mean.csv](../results/drought/oodt_offset_check_mean.csv)).

- **The offset makes the 2022 half look easier.** It squeezes NDVI into a narrower range, so errors in NDVI units shrink. Removing it raises the RMSE by about 0.01 on the whole test set, and by about 0.025 on the 2022 half alone (seed 42: 0.122 to 0.147, in [runs_pod3.log](../runpod/runs_pod3.log)). It also changes which pixels pass the authors' filter for "enough variation" (NDVI standard deviation above 0.1), so R² and NSE move as well.
- **The weather still helps by about the same amount.** With the offset removed, weather improves R² by 0.047 and RMSE by 0.022, against 0.059 and 0.020 on the published cubes.
- **What we did not redo:** the climatology and outperformance scores, and the other models. Their published-cube values are the ones that reproduce the paper.

## Was 2022 drier at the test locations?

Weather in the 100-day target period, from the E-OBS data inside the cubes, and observed cropland NDVI with the offset removed. E-OBS has no values at about one cube in nine (coastal sites); those cubes are left out of the weather columns.

| Target period | Year | Median rainfall (mm) | Mean daily maximum (°C) | Cropland NDVI |
|---|---|---|---|---|
| March to May | 2021 | 144 | 15.6 | 0.518 |
| | 2022 | 116 | 17.1 | 0.507 |
| May to July | 2021 | 181 | 24.0 | 0.537 |
| | 2022 | 114 | 26.4 | 0.497 |
| July to September | 2021 | 161 | 25.2 | 0.471 |
| | 2022 | 168 | 26.4 | 0.436 |
| September to November | 2021 | 176 | 16.4 | 0.448 |
| | 2022 | 182 | 17.5 | 0.475 |

From [drought_sites_summary.csv](../results/drought/drought_sites_summary.csv). The May to July period of 2022 had 37% less rain and was 2.3 °C warmer than in 2021, and cropland was less green from May to September. Without removing the offset, 2022 cropland NDVI would read 0.30 to 0.35 in every season, a drop that has nothing to do with the weather.

## How much the weather input helps, by season and year

For each location and season: R² and RMSE of the model with weather and without, on cropland pixels, averaged over the three seeds. 2022 uses the cubes with the offset removed.

| Target period | Year | Locations | R² with | R² without | RMSE with | RMSE without | Weather lowers RMSE at |
|---|---|---|---|---|---|---|---|
| March to May | 2021 | 94 | 0.536 | 0.540 | 0.169 | 0.182 | 60% of locations |
| | 2022 | 113 | 0.618 | 0.510 | 0.157 | 0.186 | 81% |
| May to July | 2021 | 136 | 0.656 | 0.626 | 0.171 | 0.183 | 71% |
| | 2022 | 170 | 0.682 | 0.619 | 0.168 | 0.198 | 84% |
| July to September | 2021 | 124 | 0.493 | 0.494 | 0.168 | 0.170 | 57% |
| | 2022 | 137 | 0.568 | 0.500 | 0.157 | 0.175 | 77% |
| September to November | 2021 | 29 | 0.588 | 0.588 | 0.166 | 0.200 | 79% |
| | 2022 | 59 | 0.580 | 0.604 | 0.166 | 0.186 | 75% |

From [drought_weather_gain.csv](../results/drought/drought_weather_gain.csv), which also has grassland, forest and shrubland, the bias, a Wilcoxon test per row, and the same rows on the published 2022 cubes.

- **From March to September, weather helps far more in 2022.** On cropland it adds 0.06 to 0.11 to R² in 2022, against -0.004 to 0.03 in 2021. In the summer of 2021 (July to September) it barely helps at all (RMSE 0.170 to 0.168, Wilcoxon p = 0.16).
- **The same holds for the other land covers.** Averaged over the four covers, weather adds 0.06 to 0.07 to R² from March to September 2022, against -0.001 to 0.02 in 2021.
- **Autumn is the exception.** On cropland from September to November, weather adds nothing to R² (0.000 in 2021, -0.024 in 2022), although it lowers the RMSE. There are also few cropland locations in autumn (29 and 59).
- **The result does not depend on the offset.** On the published 2022 cubes, the gain in 2022 is even larger (cropland R² +0.05 to +0.15).

![Rainfall, and cropland R² and bias with and without weather](../figures/drought_cropland.png)

## The same location in both years

For cropland, we paired each location and season with itself one year later (237 pairs) and compared the change in rainfall with the change in observed greenness and in each model's bias ([drought_paired_summary.csv](../results/drought/drought_paired_summary.csv)). Spearman correlation ρ, from -1 to 1:

| Change in rainfall, 2021 to 2022, against | All seasons (237 pairs) | May to July (89) | July to September (82) |
|---|---|---|---|
| change in observed cropland NDVI | ρ = 0.19 (p = 0.003) | 0.21 (p = 0.05) | 0.43 (p < 0.001) |
| change in bias, model without weather | ρ = 0.35 (p < 0.001) | 0.21 (p = 0.05) | 0.44 (p < 0.001) |
| change in bias, model with weather | ρ = 0.15 (p = 0.02) | -0.16 (p = 0.14) | 0.22 (p = 0.05) |

61% of the pairs were drier in 2022, 76% from May to July. Where a location got drier, its cropland got less green, and the model without weather overestimated its greenness by more. With weather, this link is less than half as strong, and it disappears from May to July. This suggests that the model with weather has learned part of how crops respond to a dry spell.

## Limits

- Two years at 238 locations. 2022 differs from 2021 in more than rain and heat: other crops on the same fields, other harvest dates. These results agree with a drought effect but do not prove one.
- The models still see future weather as it was observed, as in the paper. A real warning system would use a forecast.
- The cloud mask of the 2022 cubes was computed by the authors on images with the offset; we kept it unchanged.
- In the season tables, R² is a plain mean over locations. The paper's aggregation (pixels pooled per location and land cover, then averaged over covers) gives the overall values in the first table; our code reproduces it (0.6223 and 0.5630 on the published cubes).

## How to run it

On a pod set up with `runpod/setup.sh`: `bash drought.sh`, then `bash fix22.sh` (corrected 2022 cubes, the six runs on them, then `figures/drought_cropland.py`), then `python summarize_fix22.py out/drought/oodt_offset_check.csv`. Copy `fix_offset_2022.py`, `score_fix22.py`, `summarize_fix22.py` and `../figures/drought_cropland.py` next to the other scripts first. On an RTX 4000 Ada with 9 CPU cores the whole check took about an hour, for about $0.31 ([runs_pod3.log](../runpod/runs_pod3.log)). The figure alone can be redrawn from the CSV files: `python figures/drought_cropland.py --plot results/drought`.
