# local: scripts that ran on a laptop or a plain CPU

| File | Task | What it does |
|---|---|---|
| `download.py` | A1 | Downloads the main test set (6.3 GB) from Hugging Face |
| `run_persistence.py` | A1 | Scores persistence, the "nothing changes" baseline. Expects the authors' code and the data next to it |
| `run_outperformance.py` | A4 | Counts how often each model beats climatology. Used by [../a4_outperformance_colab.ipynb](../a4_outperformance_colab.ipynb) |

Results: [../findings/main_test.md](../findings/main_test.md).
