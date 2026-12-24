# Drought check: does the weather input matter more in a dry year? (not in the paper)

**In short:** we added this experiment because our topic is crop water stress, which the paper does not test. If weather data tells the model about dry spells, hiding it should hurt more in a hot, dry year. The main test set lets us check, because it has the same 238 locations in 2021 and in 2022. 2022 was hotter in every season, and drier in spring and early summer.

- From March to September, weather data improved Contextformer's forecasts much more in 2022 than in 2021, on cropland and on the other land covers. Autumn did not follow this pattern.
- Where rainfall fell most from 2021 to 2022, the model without weather tended to shift further towards predicting vegetation that was too green.
- The 2022 satellite images carry a technical brightness offset, which we had to remove before comparing the years. Removing it also changes Contextformer's scores on the main test set: R² goes from 0.622 to 0.616 and RMSE from 0.141 to 0.151.

We used the published Contextformer-6M weights (task E1 in the plan). One version of the model receives the weather and the other does not. Each has three copies, trained from different random starting points (seeds), and we average over them.

How to read the scores:

- NDVI is the greenness index that the model predicts.
- R² says how well the predicted rise and fall of NDVI follows the real one at a pixel, from 0 to 1 (perfect).
- RMSE is the typical size of the error, in NDVI units. Lower is better.
- NSE compares the forecast with always predicting the pixel's own average: 1 is perfect, and below 0 is worse than that average.
- Bias is observed minus predicted mean NDVI. A negative bias means the model expected greener vegetation than there was.

## The offset in the 2022 cubes, and what it does to the scores

Since 25 January 2022, Sentinel-2 images have 0.1 added to their reflectance (brightness) values. The published 2022 test cubes still contain this offset ([main_test.md](main_test.md), "Why the sets differ"), and it makes plants look less green than they are.

To confirm it, we looked at the darkest 1% of clear land pixels in the red band of each image. The median over the images of a season is 0.024 to 0.026 in 2021, and 0.123 to 0.126 in 2022 from 25 January on. Images for spring 2022 taken before that date have 0.018. After we subtract 0.1, the 2022 seasons are at 0.023 to 0.026, in line with 2021 ([offset_evidence.csv](../results/drought/offset_evidence.csv)).

We then made a copy of the 2022 cubes with 0.1 removed from the four bands on the affected dates, and left the cloud masks and weather unchanged. We ran the same six models on this copy and scored them with the authors' code. The table shows the whole main test set (OOD-t); its 2021 half is the same in every row.

| Model | Cubes | R² | RMSE | NSE | \|bias\| | RMSE, first 25 days |
|---|---|---|---|---|---|---|
| Contextformer-6M | as published | 0.622 ± 0.004 | 0.141 ± 0.001 | 0.090 ± 0.014 | 0.092 ± 0.001 | 0.083 ± 0.003 |
| Contextformer-6M | 2022 offset removed | 0.616 ± 0.002 | 0.151 ± 0.001 | 0.084 ± 0.014 | 0.098 ± 0.001 | 0.086 ± 0.000 |
| Contextformer-6M, no weather | as published | 0.563 ± 0.003 | 0.161 ± 0.005 | -0.178 ± 0.056 | 0.107 ± 0.004 | 0.088 ± 0.001 |
| Contextformer-6M, no weather | 2022 offset removed | 0.569 ± 0.012 | 0.173 ± 0.009 | -0.184 ± 0.106 | 0.114 ± 0.009 | 0.092 ± 0.003 |

Mean ± standard deviation over the seeds 42, 97 and 27 ([oodt_offset_check_mean.csv](../results/drought/oodt_offset_check_mean.csv)).

- **The offset makes the errors in 2022 look smaller.** It squeezes NDVI into a narrower range, so errors in NDVI units shrink too. Removing it raises Contextformer's RMSE by about 0.01 on the whole test set and by about 0.025 on the 2022 half alone (seed 42: 0.122 to 0.147, in [runs_pod3.log](../runpod/runs_pod3.log)). R² and NSE also move, because the authors only score pixels whose NDVI varies enough (standard deviation above 0.1), and the offset changes which pixels pass.
- **Weather data still helps by a similar amount.** With the offset removed, it improves R² by 0.047 and RMSE by 0.022. On the published cubes the improvements are 0.059 and 0.020.
- **We did not redo** the climatology and outperformance scores or the other models. Their scores on the published cubes are the ones to compare with the paper.

## Was 2022 drier at the test locations?

Only in spring and early summer. The weather comes from the E-OBS data inside the cubes and covers the 100 days that the model predicts. Cropland NDVI is the observed value with the offset removed. About one cube in nine, at coastal sites, has no E-OBS values and is left out of the weather columns.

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

The numbers are from [drought_sites_summary.csv](../results/drought/drought_sites_summary.csv). The largest change is in May to July: 37% less rain than in 2021 and 2.3 °C warmer. July to September 2022 was hotter, but its median rainfall was slightly higher than in 2021. Cropland was clearly less green in both periods. With the offset left in, 2022 cropland NDVI would read 0.30 to 0.35 in every season, and most of that drop would come from the images, not from the crops.

## How much the weather input helps, by season and year

The table covers cropland pixels only. For each location and season we scored the model with weather and without it, averaged the three seeds, and then averaged over locations. 2022 uses the cubes with the offset removed.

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

The numbers are from [drought_weather_gain.csv](../results/drought/drought_weather_gain.csv). That file also has grassland, forest and shrubland, the bias, a significance test (Wilcoxon) for each row, and the same rows on the published 2022 cubes.

- **From March to September, weather data helps far more in 2022.** On cropland it adds 0.06 to 0.11 to R² in 2022, against -0.004 to 0.03 in 2021. From July to September 2021 it barely helps at all: RMSE goes from 0.170 to 0.168, a difference that could be chance (p = 0.16).
- **Low rainfall in the same months does not explain all of it.** July to September shows the pattern too, although the median location had no less rain in 2022 than in 2021. It was 1.2 °C hotter, so heat may play a part, and so may dry soil left over from early summer. We did not test either.
- **The other land covers show the same pattern.** Averaged over all four covers, weather data adds 0.06 to 0.07 to R² from March to September 2022, against -0.001 to 0.02 in 2021.
- **Autumn is the exception.** On cropland from September to November, weather data does not improve R² (0.000 in 2021, -0.024 in 2022), although it does lower the RMSE. Autumn also has few cropland locations: 29 in 2021 and 59 in 2022.
- **Removing the offset does not create the result.** On the published 2022 cubes, the cropland gain in R² from March to September is still larger than in 2021 (0.06 to 0.15). It is larger than on the corrected cubes from March to July, and slightly smaller from July to September (0.057 against 0.068).

![Rainfall, and cropland R² and bias with and without weather](../figures/drought_cropland.png)

## The same location in both years

The seasons above mix many locations. To compare like with like, we paired each cropland location and season in 2021 with itself in 2022, which gives 237 pairs. We then asked whether the places that lost the most rain also changed the most in greenness and in model bias ([drought_paired_summary.csv](../results/drought/drought_paired_summary.csv)).

The table gives the Spearman correlation ρ. It is 0 when there is no link 1 when both always rise and fall together, and -1 when one always rises as the other falls. A small p means the link is unlikely to be chance.

| Change in rainfall, 2021 to 2022, against | All seasons (237 pairs) | March to May (52) | May to July (89) | July to September (82) |
|---|---|---|---|---|
| change in observed cropland NDVI | 0.19 (p = 0.003) | 0.07 (p = 0.60) | 0.21 (p = 0.05) | 0.43 (p < 0.001) |
| change in bias, model without weather | 0.35 (p < 0.001) | 0.41 (p = 0.003) | 0.21 (p = 0.05) | 0.44 (p < 0.001) |
| change in bias, model with weather | 0.15 (p = 0.02) | 0.38 (p = 0.006) | -0.16 (p = 0.14) | 0.22 (p = 0.05) |

September to November has only 14 pairs and no clear link, so it is not shown.

Of all pairs, 61% were drier in 2022; from May to July, 76% were. Where a location lost more rain, its cropland tended to lose more greenness, and the model without weather shifted further towards predicting too much green.

With weather data, that shift is less than half as strongly linked to rainfall over all seasons, and there is no clear link from May to July. In spring, though, the link is almost as strong with weather data as without it (0.38 against 0.41). The model with weather therefore seems to have learned part of how crops respond to a dry spell, but we do not see this in spring.

## Limits

- We have two years at 238 locations. 2022 also differs from 2021 in ways other than rain and heat, such as the crops on a field and the harvest dates. The results agree with a drought effect but do not prove one.
- As in the paper, the model receives the weather that was later observed. A real warning system would have to use a weather forecast, which is less accurate.
- The authors computed the cloud mask of the 2022 cubes on images with the offset. We kept their mask.
- R² in the season table is a plain average over locations, so do not compare it directly with the paper. The first table uses the paper's method: it pools the pixels of each location and land cover, then averages over the covers. Our code for that method gives the same scores as the authors' code (0.6223 with weather and 0.5630 without, on the published cubes).

## How to run it

On a pod set up with `runpod/setup.sh`:

1. Copy `fix_offset_2022.py`, `score_fix22.py`, `summarize_fix22.py` and `../figures/drought_cropland.py` next to the other scripts.
2. Run `bash drought.sh` for the six runs on the published cubes.
3. Run `bash fix22.sh`. It corrects the 2022 cubes, repeats the six runs on them and draws the figure.
4. Run `python summarize_fix22.py out/drought/oodt_offset_check.csv`.

The whole check took about an hour and cost about $0.31 on an RTX 4000 Ada with 9 CPU cores ([runs_pod3.log](../runpod/runs_pod3.log)). To redraw only the figure from the CSV files, run `python figures/drought_cropland.py --plot results/drought`.
