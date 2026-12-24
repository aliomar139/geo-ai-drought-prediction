# runpod: scripts for the rented GPU machines (Hadi's tasks)

These ran the published models on two RunPod machines on 23 December 2026, and the drought check (task E1) on a third on 24 December. To repeat a run, copy this folder to `/workspace/geo` on a Linux machine with an NVIDIA GPU. The commands, in order, are in [../findings/how_we_ran_it.md](../findings/how_we_ran_it.md).

| File | What it does |
|---|---|
| `setup.sh` | Installs everything and downloads the weights and the main test set |
| `run_queue.sh` | Runs and scores every line of a run list. Skips finished runs, so you can restart it |
| `runs_oodt.txt`, `runs_h6.txt` | The run lists: main test set, and task H6 |
| `score.py` | Scores one run with the authors' functions |
| `h5.sh`, `h6.sh` | Unseen places, Tables 5 and 6. They download a test set, use it and delete it to fit on the disk |
| `fix_simvp_shuffle.sh` | Repairs one published config that does not load with its own weights |
| `shuffle_probe.sh` | Tests whether batch size explains our gap in Table 3. It does not |
| `ef_setup.sh`, `ef_run.sh`, `ef_predict.py` | The retrained Earthformer, which needs its own environment |
| `runs_drought.txt`, `drought.sh` | Task E1: Contextformer with and without weather, three seeds, keeping the score folders |
| `fix_offset_2022.py`, `score_fix22.py`, `fix22.sh` | Task E1: removes the Sentinel-2 offset from the 2022 cubes, reruns the six models on them and scores them |
| `summarize_fix22.py` | Task E1: main-test scores with and without the 2022 offset |
| `runs.log`, `runs_pod2.log`, `runs_pod3.log` | Time and scores of every run on the first, second and third machine |
