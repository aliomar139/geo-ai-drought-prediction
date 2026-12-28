# Errors still in the version you submit

These are in the report and the slides in [output/](../output/). Each fix is one sentence or one label. The words in `this font` are what to search for.

**These three are fixed** in the submitted files (28 December 2026). They are kept here as a record; the smaller ones below are still open.

1. **Report, section 6, `falls least`.** The next-frame UNet falls less: 0.51 to 0.48, a drop of 0.03, against 0.07 for the Contextformer (paper, Table 3). It's true only among ConvLSTM, PredRNN, SimVP and the Contextformer.
2. **Slide 7, `best of EarthNet2021`.** SG-ConvLSTM leads that group on R² only. Earthformer is better on the other three columns shown: RMSE 0.17, NSE -0.27 and 47.2% (paper, Table 2).
3. **Report, section 7, `The margin over the climatology shrinks`, and slide 9, `margin over the normal year shrinks`.** The R² gap quoted for OOD-s is 0.04, the same as on the main test (0.62 against 0.58). RMSE does show it: on OOD-s both have 0.15 (paper, Table 5).

## Report: smaller ones

1. **`first to beat it`** (section 6). "It" points to R² 0.58, but Table 1 gives the retrained Earthformer 0.52 and ConvLSTM 0.58. The paper means the outperformance score.
2. **`is not better`** (section 6). 67.3% is higher than the 66.8% before it. The missing half: R² is 0.61 against 0.62, with the same RMSE (paper, Table 4).
3. **`also copes with`** (section 1). The paper says the two slopes "react different" to drought, not that one does better.
4. **`must not see the future`** (section 3). The model does get the future weather. It never sees the future images.
5. **`The authors blame`** (section 6) and **`links this to`** (section 7). The paper says "likely" both times.

## Slides: smaller ones

1. **Slide 5, `never sees the future`.** Same as report item 4.
2. **Slide 9, `do not follow the weather`.** Fires do depend on the weather. The paper says these events are "challenging to predict from weather covariates".
3. **Slide 7, `Mean of three training runs`.** True only for PredRNN, SimVP and the Contextformer.
4. **Slide 6, `on 3 of 4 metrics`.** The rule is at least 3.
5. **Slide 16, speaker note, `Only the last group beats climatology`.** Prophet, in the second group, beats it on 60.6% of the minicubes.
