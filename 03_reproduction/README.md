# Reproduction results: did we get the paper's numbers?

**Yes, for almost everything.** We ran the models that Benson et al. (CVPR 2024) published, on their public test data, and scored them with their own code. Contextformer, their model, gets R² 0.622 and RMSE 0.141; the paper says 0.62 and 0.14.

We did not train any model ourselves, except the small per-pixel ones (Kalman filter, LightGBM, Prophet), which are trained as part of making a forecast.

## Results at a glance

R² says how well the predicted ups and downs follow the real ones (1 is perfect). "Beats climatology" is the share of cases where a model does better than the average greenness for that date. More terms: [glossary](../02_summary-and-talk/explained.md#glossary).

| Part of the paper | What it tests | Did it match? | Details |
|---|---|---|---|
| Table 2, main test | All models, on years they never saw | Yes. Exceptions: the Kalman filter scores lower, and Prophet beats climatology less often | [main_test.md](findings/main_test.md) |
| Fig. 9 | Whether the ranking depends on the chosen thresholds | Yes, the top three never change | [main_test.md](findings/main_test.md) |
| Fig. 4 | Models with and without weather data | Yes, weather helps every model | [weather_shuffle_ablations.md](findings/weather_shuffle_ablations.md) |
| Table 3 | Models with the pixels shuffled | 5 of 7 models. Two get worse than in the paper | [weather_shuffle_ablations.md](findings/weather_shuffle_ablations.md) |
| Table 4 | Contextformer with parts swapped out | Yes, within 0.01. One variant beats climatology 2.7 points less often | [weather_shuffle_ablations.md](findings/weather_shuffle_ablations.md) |
| Tables 5 and 6 | Places the models never saw | Yes, except ConvLSTM, which scores better than in the paper | [unseen_places.md](findings/unseen_places.md) |
| Table 1 | The cloud detector | Yes for 5 masks, one a bit better than in the paper. The 13-band mask was not run | [cloudmask_and_carbon.md](findings/cloudmask_and_carbon.md) |
| Figs. 3, 5, 7, 8 | Example forecast, seasons, maps | Mostly. Same patterns; one detail of Fig. 7 is not clear in ours | [figures.md](findings/figures.md) |
| Fig. 10 | Carbon uptake of a meadow | Partly. Same error pattern, different R² | [cloudmask_and_carbon.md](findings/cloudmask_and_carbon.md) |
| Fig. 6 | Ways of feeding weather into the models | Not done: training 16 models costs roughly $400 to $1,000 | [gaps.md](findings/gaps.md) |
| Not in the paper | Whether weather data helps more in 2022, a hotter year with a dry spring and early summer; and what the brightness offset in the 2022 images does to the scores | From March to September, weather data helps much more in 2022 than in 2021. With the offset removed, RMSE on the main test is 0.151 instead of 0.141 | [drought_check.md](findings/drought_check.md) |

Before you quote a number in the report, check [gaps.md](findings/gaps.md): it lists every value that differs from the paper and what we know about why.

## Run it yourself

Open [the notebook in Colab](https://colab.research.google.com/github/aliomar139/geo-ai-drought-prediction/blob/main/03_reproduction/greenearthnet_oodt_reproduction.ipynb), choose a T4 GPU and run the cells from top to bottom. One model takes about 25 minutes, all six runs about 2 hours. For everything else, see [how_we_ran_it.md](findings/how_we_ran_it.md).

## What is in this folder

| Path | What it holds |
|---|---|
| [findings/](findings/) | Results in words and tables, one file per topic |
| [results/](results/README.md) | The raw score files, one per run |
| [figures/](figures/README.md) | Our versions of the paper's figures and the scripts that draw them |
| [greenearthnet_oodt_reproduction.ipynb](greenearthnet_oodt_reproduction.ipynb), [a4_outperformance_colab.ipynb](a4_outperformance_colab.ipynb) | The two Colab notebooks: main result, and comparison with climatology |
| [runpod/](runpod/README.md), [modal/](modal/README.md), [kaggle/](kaggle/README.md), [local/](local/README.md) | Scripts, one folder per place where we ran them |
| [REPRODUCTION_PLAN.md](REPRODUCTION_PLAN.md), [task_details.md](task_details.md) | Who did what, and how each task was set up |
