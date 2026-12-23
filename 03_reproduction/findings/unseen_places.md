# Places the models never saw (OOD-s, OOD-st): Tables 5 and 6

**In short:** the same models tested far from any training location. OOD-s is new places in 2017 to 2019; OOD-st is new places and new years. Our numbers match the paper, except ConvLSTM, which does better for us than the paper says.

## Unseen places (paper: Table 5), task H5

| Model | Paper OOD-s R² | Ours | Paper OOD-s RMSE | Ours | Paper OOD-st R² | Ours | Paper OOD-st RMSE | Ours |
|---|---|---|---|---|---|---|---|---|
| Contextformer-6M | 0.54 | 0.542 ± 0.002 | 0.15 | 0.152 ± 0.002 | 0.58 | 0.581 ± 0.003 | 0.14 | 0.144 ± 0.001 |

Mean ± standard deviation over the seeds 42, 97 and 27. OOD-st has 7,024 minicubes and OOD-s 10,536; one run took 9 minutes on OOD-st and 14 minutes on OOD-s. Per-season and per-land-cover values are in [results/summary_oodst.csv](../results/summary_oodst.csv) and [results/summary_oods.csv](../results/summary_oods.csv).

**Climatology on OOD-s and OOD-st** (task A6), on all 878 locations:

| Split | Paper R² | Ours | Paper RMSE | Ours |
|---|---|---|---|---|
| OOD-s | 0.50 | 0.494 | 0.15 | 0.151 |
| OOD-st | 0.56 | 0.561 | 0.19 | 0.189 |

Run on Modal on 23 December 2026 with cubes rebuilt like the second set of task A3; see [modal/README.md](../modal/README.md).

## Other models on unseen places (paper: supplement Table 6), task H6

| Model | Paper OOD-s R² | Ours | Paper OOD-s RMSE | Ours | Paper OOD-st R² | Ours | Paper OOD-st RMSE | Ours |
|---|---|---|---|---|---|---|---|---|
| Climatology (task A6) | 0.50 | 0.494 | 0.15 | 0.151 | 0.56 | 0.561 | 0.19 | 0.189 |
| ConvLSTM | 0.47 | 0.503 ± 0.005 | 0.17 | 0.161 ± 0.001 | 0.52 | 0.546 ± 0.009 | 0.16 | 0.159 ± 0.002 |
| Earthformer (retrained, task X1) | 0.47 | 0.470 | 0.15 | 0.152 | 0.47 | 0.470 | 0.16 | 0.165 |
| PredRNN | 0.54 | 0.539 ± 0.009 | 0.15 | 0.149 ± 0.005 | 0.58 | 0.583 ± 0.010 | 0.15 | 0.147 ± 0.003 |
| SimVP | 0.50 | 0.502 ± 0.009 | 0.15 | 0.151 ± 0.002 | 0.54 | 0.544 ± 0.001 | 0.15 | 0.153 ± 0.002 |
| Contextformer-6M (task H5) | 0.54 | 0.542 ± 0.002 | 0.15 | 0.152 ± 0.002 | 0.58 | 0.581 ± 0.003 | 0.14 | 0.144 ± 0.001 |

Mean ± standard deviation over the seeds 42, 97 and 27; climatology and Earthformer are single runs.

- **Match:** every value agrees with the paper to its two decimals, with two exceptions. Climatology on OOD-s has R² 0.494 against 0.50, a gap of 0.006. ConvLSTM scores better than the paper on both splits (see [gaps.md](gaps.md)) and so comes level with SimVP instead of behind it. As in the paper, Contextformer and PredRNN are first, Earthformer is last, and on OOD-st climatology has a higher R² than every model except those two.
- **Run:** second pod (see [how_we_ran_it.md](how_we_ran_it.md)), with [runpod/h6.sh](../runpod/h6.sh) and the run list [runpod/runs_h6.txt](../runpod/runs_h6.txt). On OOD-st, inference took 11 to 15 minutes per run and scoring 8 to 10 minutes, overlapped with the next run. On OOD-s the predictions of two runs do not fit next to the data on the 60 GB disk, so the runs went one at a time: inference 12 to 19 minutes and scoring 6 to 9 minutes per run.
- **Score folders:** only the OOD-st folder of PredRNN seed 42 is kept (in the shared Drive folder, for Fig. 8). Per-season and per-land-cover values of every run are in [results/summary_oods.csv](../results/summary_oods.csv) and [results/summary_oodst.csv](../results/summary_oodst.csv).
