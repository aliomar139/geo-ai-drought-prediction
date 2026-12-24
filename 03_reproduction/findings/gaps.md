# Where our numbers differ from the paper, and what we skipped

**In short:** the short list to read before writing the report's discussion. For some gaps we found a cause. For others we did not, and we say so.

## Gaps to the paper

Most values agree with the paper to its two decimals. Where they do not:

| Table | Run | Paper | Ours | Note |
|---|---|---|---|---|
| 3 | Contextformer, shuffled pixels, R² | 0.55 | 0.51 | The published config `contextformer/spatialshuffle` also sets `use_weather: False` and `predict_delta_max: True`, so it is not the 6M model with only the pixels shuffled. Run as published. |
| 3 | Next-frame UNet, shuffled pixels, R² | 0.48 | 0.42 | The unshuffled next-frame UNet matches (0.51), and the published shuffle config differs from it only by `spatial_shuffle: True`. Unexplained; see "How the shuffle works" under this table. |
| 2 | Kalman filter R² (sample) | 0.41 | 0.36 | Unexplained, see task A7 in [main_test.md](main_test.md). |
| 2 | Prophet outperformance (sample) | 60.6% | 55.1% | Partly an effect of the sample, see task A7 in [main_test.md](main_test.md). |
| 1 | UNet RGBNir F1 | 0.90 | 0.93 | Unexplained, see task A8 in [cloudmask_and_carbon.md](cloudmask_and_carbon.md). |
| Fig. 10 | GPP from observed / forecast NDVI, R² | 0.53 / 0.21 | 0.74 / 0.07 | Rebuilt without the authors' code; the error pattern matches, see task A9 in [cloudmask_and_carbon.md](cloudmask_and_carbon.md). |
| 4 | With learned V̂0, outperformance | 60.6% | 57.9% | Unexplained, see task A4 in [main_test.md](main_test.md). |
| 4 | With cloud mask token, RMSE | 0.16 | 0.15 | R² matches. |
| 4 | With last-pixel V̂0, RMSE | 0.15 | 0.14 | R² matches. |
| 2 | PredRNN R² / SimVP \|bias\| | 0.62 / 0.09 | 0.616 / 0.095 | Gaps of 0.004 and 0.005, at the edge of the paper's rounding. |
| 5 | Climatology, OOD-s, R² | 0.50 | 0.494 | A gap of 0.006, at the edge of the paper's rounding. |
| 6 | ConvLSTM, OOD-s, R² / RMSE | 0.47 / 0.17 | 0.503 / 0.161 | Ours is better on both. Unexplained: the same three checkpoints match Table 2 on OOD-t (R² 0.579 against 0.58), and the other models match Table 6 with the same scripts. |
| 6 | ConvLSTM, OOD-st, R² | 0.52 | 0.546 | Same as the row before; RMSE matches (0.159 against 0.16). |

**How the shuffle works.** In `earthnet-models-pytorch` the shuffled models permute pixels across the whole batch (`torch.randperm(B*H*W)`), so each pixel's neighbours come from all minicubes in the batch, not only its own. The permutation is drawn anew for every batch and `test.py` sets no random seed. A shuffled model's scores therefore depend on the test batch size and change slightly from run to run. We used the published test batch size (8). The published shuffle configs train with other batch sizes (24 for the next-frame UNet, 16 for Contextformer, 32 for ConvLSTM, SimVP and the 1x1 LSTM, 64 for the next-cuboid UNet, and 2 for PredRNN), so the mix of pixels seen at test time differs from training. To test whether this explains the gaps, we ran three shuffled models again on the second pod with [runpod/shuffle_probe.sh](../runpod/shuffle_probe.sh):

| Shuffled model | First run (batch 8) | Rerun (batch 8) | Training batch size | Paper |
|---|---|---|---|---|
| Next-frame UNet | 0.424 | 0.420 | 0.406 (batch 24) | 0.48 |
| Contextformer | 0.508 | 0.507 | not run | 0.55 |

A new random draw changes R² by less than 0.005, so it explains neither gap, and the training batch size makes the next-frame UNet worse, not better. Contextformer was not run at its training batch size (16).

**The shuffled PredRNN and SimVP are larger models.** Their published shuffle configs also change the architecture: PredRNN uses 4 layers with 5 × 5 filters (2 layers with 3 × 3 in `predrnn1M`) and SimVP 128 hidden channels with depth 4 (64 and 2 in `simvp6M`). Their shuffled R² still matches the paper.

**The 2022 offset.** Like the paper, every score above uses the test cubes as published, whose 2022 images still carry a +0.1 reflectance offset ([main_test.md](main_test.md)). With the offset removed, Contextformer's RMSE on OOD-t is 0.151 instead of 0.141 and its R² 0.616 instead of 0.622 ([drought_check.md](drought_check.md)).

## Not covered

- **The weather-conditioning study of Fig. 6** (task X2): not done because of the cost. Only 2 of its 18 models have published weights. Training the other 16 would take roughly 1,500 to 2,000 GPU hours ($400 to $1,000), an estimate scaled up from our inference speed.
- **Training from scratch:** the paper trains for 100 epochs with batch size 32 on two A100 GPUs.
