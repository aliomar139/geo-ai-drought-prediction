# What makes the models work: Fig. 4, Tables 3 and 4

**In short:** three experiments that take something away from a model. Without weather, every model gets worse. With the pixels shuffled, so a model cannot see what surrounds each pixel, most get worse too. Swapping parts of Contextformer changes its scores by the amounts the paper reports.

## With and without weather, OOD-t (paper: Fig. 4)

The paper shows this comparison as a bar chart without numbers and states that using weather outperforms not using it on all metrics.
Our runs of the published no-weather models show the same:

| Metric | Contextformer-6M | Contextformer-6M, no weather |
|---|---|---|
| R² | 0.622 ± 0.004 | 0.563 ± 0.003 |
| RMSE | 0.141 ± 0.001 | 0.161 ± 0.005 |
| NSE | 0.090 ± 0.014 | -0.178 ± 0.056 |
| \|bias\| | 0.092 ± 0.000 | 0.107 ± 0.004 |
| RMSE, first 25 days | 0.083 ± 0.003 | 0.088 ± 0.001 |
| R², cropland | 0.646 ± 0.007 | 0.573 ± 0.003 |
| RMSE, cropland | 0.151 ± 0.001 | 0.174 ± 0.004 |

Values are mean ± standard deviation over the seeds 42, 97 and 27.

## With and without weather, all four models, OOD-t (paper: Fig. 4), task H2

| Model | R² with | R² without | RMSE with | RMSE without | NSE with | NSE without | \|bias\| with | \|bias\| without |
|---|---|---|---|---|---|---|---|---|
| ConvLSTM | 0.579 ± 0.006 | 0.395 ± 0.015 | 0.163 ± 0.003 | 0.200 ± 0.001 | -0.133 ± 0.024 | -0.775 ± 0.031 | 0.111 ± 0.004 | 0.138 ± 0.001 |
| PredRNN | 0.616 ± 0.005 | 0.574 ± 0.015 | 0.147 ± 0.001 | 0.163 ± 0.006 | 0.035 ± 0.001 | -0.193 ± 0.068 | 0.097 ± 0.002 | 0.110 ± 0.008 |
| SimVP | 0.597 ± 0.005 | 0.482 ± 0.015 | 0.146 ± 0.001 | 0.173 ± 0.001 | 0.026 ± 0.008 | -0.360 ± 0.012 | 0.095 ± 0.001 | 0.116 ± 0.001 |
| Contextformer | 0.622 ± 0.004 | 0.563 ± 0.003 | 0.141 ± 0.001 | 0.161 ± 0.005 | 0.090 ± 0.014 | -0.178 ± 0.056 | 0.092 ± 0.000 | 0.107 ± 0.004 |

Mean ± standard deviation over the seeds 42, 97 and 27. The Contextformer values come from the RunPod reruns; they differ from the notebook runs in the first table by less than 0.0001 on every metric in this table.

## Spatial shuffle, OOD-t (paper: Table 3), task H3

The pixels are mixed up at random, across all the places in a batch, so a model can still follow every pixel over time but no longer sees its real neighbours. The more R² drops, the more the model relied on them. The 1x1 LSTM never looks at neighbours, which is why shuffling does nothing to it.

| Model | Paper R², original | Ours | Paper R², shuffled | Ours | Paper difference | Ours |
|---|---|---|---|---|---|---|
| 1x1 LSTM | 0.53 | 0.53 | 0.53 | 0.53 | +0.00 | -0.00 |
| Next-frame UNet | 0.51 | 0.51 | 0.48 | 0.42 | -0.03 | -0.08 |
| Next-cuboid UNet | 0.56 | 0.56 | 0.43 | 0.43 | -0.13 | -0.13 |
| ConvLSTM | 0.58 | 0.58 | 0.46 | 0.46 | -0.12 | -0.12 |
| PredRNN | 0.62 | 0.61 | 0.45 | 0.45 | -0.17 | -0.16 |
| SimVP | 0.60 | 0.60 | 0.49 | 0.49 | -0.11 | -0.12 |
| Contextformer | 0.62 | 0.62 | 0.55 | 0.51 | -0.07 | -0.11 |

Seed 42 only, as in the paper. Shuffling hurts the next-frame UNet and Contextformer more in our runs than in the paper; [gaps.md](gaps.md) explains how the shuffle works and what we tested.

## Contextformer ablations, OOD-t (paper: Table 4), task H4

An ablation replaces one part of the model to see how much that part matters. V̂0 is the starting greenness, to which the model adds its predicted change.

| Ablation | Paper R² | Ours R² | Paper RMSE | Ours RMSE |
|---|---|---|---|---|
| MLP vision encoder | 0.58 | 0.58 | 0.15 | 0.15 |
| PVT encoder (frozen) | 0.57 | 0.57 | 0.17 | 0.17 |
| PVT encoder | 0.62 | 0.62 | 0.15 | 0.15 |
| w/ cloud mask token | 0.61 | 0.61 | 0.16 | 0.15 |
| w/ learned V̂0 | 0.62 | 0.62 | 0.16 | 0.16 |
| w/ last pixel V̂0 | 0.62 | 0.62 | 0.15 | 0.14 |
| Contextformer-6M (3 seeds) | 0.62 | 0.62 ± 0.00 | 0.14 | 0.14 ± 0.00 |
| Contextformer-16M (3 seeds) | 0.61 | 0.61 ± 0.01 | 0.14 | 0.14 ± 0.00 |

Ablations: seed 42 only. The outperformance column of the paper's Table 4 is in [main_test.md](main_test.md), task A4.
