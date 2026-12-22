# Kaggle kernels for track A (CPU only)

Scripts that run Ali's tasks (A1–A4) as Kaggle script kernels. They need no GPU and use none of the weekly GPU quota.
Each kernel builds its own Python 3.10 environment, runs the authors' code from `vitusbenson/greenearthnet` (commit `a032963`) unchanged, and writes small outputs (scores, metric files, logs) to `/kaggle/working`. Downloaded data stays in scratch space, so it is not saved with the output.

| Folder / file | Task | What it does | Output |
|---|---|---|---|
| `a1_persistence/` | A1 | Downloads OOD-t, runs the authors' persistence baseline, scores it; prints one OOD-t cube's grid for A2 | `scores/persistence/`, `results/`, `inspect.txt` |
| `a2_rebuild_test/` | A2 check | Rebuilds 2 locations and compares them with the OOD-t cubes; one full 2017–2022 build; runs climatology on it | log only |
| `rebuild_lib.py` | A2 | Builds one multi-year cube on the exact grid of an OOD-t cube (`earthnet-minicuber`, Sentinel-2 + cloud mask) | |
| `a2_rebuild_shard.py` + `make_shards.py` | A2 | Template for one shard of the 238 OOD-t locations; `make_shards.py` writes one kernel folder per shard (`a2_rebuild_s<i>/`) or per retry list (`a2_rebuild_<tag>/`); generated folders are not in git | `iidx/<cube name>.nc`, `log.tsv`, `logs/<cube>.err` |
| `a3_baselines/` | A3, A4 | Climatology and previous year on OOD-t from the rebuilt cubes, then outperformance of persistence and previous year against climatology. Scores only the locations with a cube if some are missing (files named `_subset<N>`) | `scores/`, `results/` |

## How to run

1. Install the Kaggle CLI (`pip install kaggle`) and put an API token in `~/.kaggle/access_token` (never in git).
2. Each kernel folder needs a `kernel-metadata.json` (git-ignored, it holds the account name):
   `{"id": "<user>/<slug>", "title": "<slug>", "code_file": "<script>.py", "language": "python", "kernel_type": "script", "is_private": true, "enable_gpu": false, "enable_internet": true, "kernel_sources": []}`.
   For `a3_baselines`, `kernel_sources` lists every A2 kernel that holds cubes (shards and retries, see "A2 state" below). A kernel listed there must have finished.
3. Shards: `python make_shards.py <user> 6 3` (6 shards, 3 workers each), then `kaggle kernels push -p a2_rebuild_s<i>` for each.
4. Retry: put the failed cube names (from a shard's `log.tsv`, lines whose status starts with `failed`) in a text file, one per line, then `python make_shards.py <user> retry <tag> <file> 3` and push `a2_rebuild_<tag>`. A new version of an existing kernel starts with an empty output, so never re-push a finished shard: always make a new retry kernel.
5. Start a kernel with `kaggle kernels push -p <folder>`; check it with `kaggle kernels status <user>/greenearthnet-<folder name with - for _>`; get its log with `kaggle kernels output <user>/<slug> -p <dir> --file-pattern 'log\.tsv$'` (downloading all of `iidx/` from a shard is about 1.5 GB).

## Limits found on 22 Dec 2026

- At most **5 CPU kernels at once** per account; a 6th push is refused.
- The API rate-limits quickly. Listing the output of a kernel that saved thousands of files used up the limit, which is why data now stays in scratch space. Poll status every 5 minutes, not every minute.
- One full 2017–2022 cube takes about **14 min** on one process and is about **37 MB**.
- Four full builds at once in one kernel (31 GB RAM) crashed the whole batch (a worker was killed, most likely out of memory). The shard script therefore builds one calendar year at a time, runs each cube in its own process (a crash loses only that cube), and runs 3 cubes at a time. The year-by-year build was checked against a single build across a year boundary: identical NDVI, unbroken 5-day date sequence.
- **Planetary Computer throttling.** In the first full run, 22 of shard 3's 40 cubes failed within seconds: every monthly query returned nothing, so the minicuber produced a cube without a `time` axis (`AttributeError: 'Dataset' object has no attribute 'time'`). The same cube built fine on the laptop, and Sentinel-2 scenes exist for every year, so the cause is throttling under 15 parallel builds. `rebuild_lib.build` now retries an empty load up to 6 times with a 1–3 min wait, and each cube's full error output is saved in `logs/<cube>.err`. Builds that succeed take about 34 min each with 3 at a time (15–76 min; peak memory 3–10 GB).
- A laptop on a home connection (about 0.2–0.8 MB/s from the Planetary Computer) needs about 50 min per cube, too slow for rebuilding; Kaggle is much faster.

## A2 check (22 Dec 2026)

Rebuilt cubes match the public OOD-t cubes, so the rebuilt `iidx/` cubes can stand in for the authors' unpublished ones:

| Check | Location `minicube_0_29SND` | Location `minicube_100_32TPP` |
|---|---|---|
| Grid error | 1.8e-15° | 0 |
| NDVI difference on shared dates (median / 95th pct / max) | 0.0000 / 0.0001 / 0.0002 | 0.0016 / 0.0158 / 0.0607 |
| NDVI correlation | 1.0000 | 0.9993 |
| Cloud mask agreement | 98.6% | 98.7% |
| Observation dates in one 150-day window | 30 target, 31 rebuilt | 30 target, 31 rebuilt |

The small differences come from the cloud mask (re-run by the minicuber) and Sentinel-2 reprocessing since the dataset was built.
