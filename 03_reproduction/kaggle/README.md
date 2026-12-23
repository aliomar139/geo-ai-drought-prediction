# kaggle: the first rebuild of the satellite cubes (tasks A1 to A4, CPU only)

**Finished on 23 December 2026. Do not push these kernels again:** a new version starts with an empty output and hides the saved cubes. The final numbers use a second, better set of cubes made on [Modal](../modal/README.md). This page stays as the record of the first set and as a guide if someone has to rebuild cubes for free.

Scripts that run Ali's tasks (A1–A4) as Kaggle script kernels. They need no GPU and use none of the weekly GPU quota.
Each kernel builds its own Python 3.10 environment, runs the authors' code from `vitusbenson/greenearthnet` (commit `a032963`) unchanged, and writes small outputs (scores, metric files, logs) to `/kaggle/working`. Downloaded data stays in scratch space, so it is not saved with the output.

| Folder / file | Task | What it does | Output |
|---|---|---|---|
| `a1_persistence/` | A1 | Downloads OOD-t, runs the authors' persistence baseline, scores it; prints one OOD-t cube's grid for A2 | `scores/persistence/`, `results/`, `inspect.txt` |
| `a2_rebuild_test/` | A2 check | Rebuilds 2 locations and compares them with the OOD-t cubes; one full 2017–2022 build; runs climatology on it | log only |
| `rebuild_lib.py` | A2 | Builds one multi-year cube on the exact grid of an OOD-t cube (`earthnet-minicuber`, Sentinel-2 + cloud mask) | |
| `a2_rebuild_shard.py` + `make_shards.py` | A2 | Template for one shard of the 238 OOD-t locations; `make_shards.py` writes one kernel folder per shard (`a2_rebuild_s<i>/`) or per retry list (`a2_rebuild_<tag>/`); generated folders are not in git | `iidx/<cube name>.nc`, `log.tsv`, `logs/<cube>.err` |
| `a3_baselines/` | A3, A4 | Climatology and previous year on OOD-t from the rebuilt cubes, then outperformance of persistence and previous year against climatology. Scores only the locations with a cube if some are missing (files named `_subset<N>`) | `scores/`, `results/` |
| `a2_a3_backup/` | A2, A3 | Copies all 238 cubes and the A3 scores into one kernel output and checks every copy by checksum; `manifest.tsv` lists each file with its source kernel, size and SHA-256 | `iidx/`, `a3/`, `manifest.tsv` |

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
- **Empty first chunk (bug, fixed 22 Dec 09:30).** In the first full run about half the cubes failed within seconds with `AttributeError: 'Dataset' object has no attribute 'time'`. Cause: the start date is placed on the target's 5-day date phase, which for some cubes is 30 or 31 December 2016; the year-by-year build then made a first chunk of only 1–2 days with no Sentinel-2 date, which loads as an empty cube. (It was first taken for Planetary Computer throttling, and a retry was added; the retry log showed the real cause.) `rebuild_lib.build` now folds a first chunk shorter than 31 days into the next year. Each cube's full error output is saved in `logs/<cube>.err`. Builds that succeed take about 34 min each with 3 at a time (15–76 min; peak memory 3–10 GB).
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

## A2 state (22 Dec 2026, 20:16): complete

Kernels are named `greenearthnet-a2-rebuild-<tag>` on the Kaggle account in `~/.kaggle`. A3 must list every finished kernel below that holds cubes.

| Kernel | Cubes | State |
|---|---|---|
| `s0`, `s1`, `s2`, `s3`, `s4` | 19 + 21 + 21 + 18 + 17 = 96 built | Finished. Failures of s0, s1, s3, s4 (84) re-run in `f1`, `f2`; failures of s2 (19) listed in `f3` |
| `p5` | 9 built of 20 (half of shard 5) | Finished; its 11 failures re-run in `f4` |
| `f4` | 11 built of 11 (failures of p5) | Finished, no failures |
| `r1`, `r3`, `r4` | retries, old code | `r3` and `r1` finished with 0 built (same bug); `r4` deleted. Ignore their output |
| `f1` | 41 built of 41 (failures of s3 + s1) | Finished, no failures |
| `f2` | 43 built of 43 (failures of s4 + s0) | Finished, no failures |
| `p11` | 19 built of 19 (other half of shard 5) | Finished, no failures |
| `f3` | 19 built of 19 (failures of s2) | Finished, no failures |

All 238 cubes exist: the logs of the 11 kernels with cubes (`s0`–`s4`, `p5`, `p11`, `f1`–`f4`) list each location exactly once. `a3_baselines` ran on these 11 kernels from 20:15 to about 22:25 and finished without errors on all 238 locations and 1,904 test cubes. Its metric files are in `../results/`; its per-pixel scores (417 MB) are in the output of the Kaggle kernel `greenearthnet-a3-baselines`, under `scores/`, and in the shared Drive folder `greenearthnet-repro/scores/`.

**Backup (22 Dec 2026, 23:33):** the kernel `greenearthnet-a2-a3-backup` holds a second copy of all 238 cubes and the A3 scores (268 files, 8.84 GB, all checksums match). Do not re-push or delete it.

**Copy outside Kaggle (23 Dec 2026):** `backup_to_drive_colab.ipynb` copied the same 268 files from Kaggle to Ali's Google Drive, folder `greenearthnet-backup/` (`iidx/`, `a3/`, `manifest.tsv`), then read them back: all checksums match.
