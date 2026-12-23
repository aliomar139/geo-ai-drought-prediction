"""A4: outperformance of every scored model against climatology on OOD-t (Tables 2 and 4), and its
robustness to the thresholds (Fig. 9).

Usage: python run_outperformance.py EVAL_DIR SCORES_DIR CLIMATOLOGY_DIR OUT_DIR [WORKERS]
  EVAL_DIR         folder with the authors' eval.py (commit a032963)
  SCORES_DIR       <run>/ood-t_chopped/scores_en21x_*.parquet; work on a copy, because the authors'
                   summarize_scores rewrites metrics_en21x.csv in each folder
  CLIMATOLOGY_DIR  climatology/ood-t_chopped from task A3
Writes OUT_DIR/<run>.csv (all metrics of the authors' function) and OUT_DIR/<run>.thresholds.csv.
Finished runs are skipped, so it can be restarted. About 3 GB of memory per worker.
"""
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd

KEYS = ["lon", "lat", "id", "season", "landcover"]
DEFAULT = {"rmse": 0.01, "nnse": 0.05, "R2": 0.05, "biasabs": 0.01}  # thresholds in eval.py


def load(folder):
    files = sorted(Path(folder).glob("scores_en21x_*.parquet"))
    assert len(files) == 8, f"{folder}: {len(files)} season files, expected 8"
    df = pd.concat([pd.read_parquet(f, columns=KEYS + ["nnse", "r", "rmse", "bias"]) for f in files])
    return df.set_index(KEYS)


def sample_gains(run_dir, clim_dir):
    """Mean gain over climatology per (location, land cover), defined as in summarize_scores."""
    m, c = load(run_dir), load(clim_dir)
    assert m.index.is_unique and c.index.is_unique and len(m) == len(c) == len(m.index.intersection(c.index))
    c = c.reindex(m.index)
    g = pd.DataFrame({"nnse": -1 / m.nnse + 1 / c.nnse, "R2": m.r**2 - c.r**2,
                      "rmse": c.rmse - m.rmse, "biasabs": c.bias.abs() - m.bias.abs()})
    return g.groupby(["id", "landcover"]).mean()


def outperform(g, **thresholds):
    t = {**DEFAULT, **thresholds}
    return float((sum((g[k] > t[k]).astype(int) for k in t) > 2).mean())


def one(eval_dir, run_dir, clim_dir, out_dir):
    sys.path.insert(0, str(eval_dir))
    from eval import summarize_scores

    run = Path(run_dir).parent.name
    g = sample_gains(run_dir, clim_dir)
    fast = outperform(g)
    rows = [(run, k, t, outperform(g, **{k: t})) for k in DEFAULT for t in np.round(np.arange(0, 0.1001, 0.005), 3)]
    metrics = summarize_scores(run_dir, compare_dir=clim_dir, verbose=False)
    official = float(metrics["gain_outperform"])
    assert abs(official - fast) < 1e-9, f"{run}: authors {official}, thresholds code {fast}"
    pd.DataFrame(rows, columns=["run", "metric", "threshold", "outperform"]).to_csv(out_dir / f"{run}.thresholds.csv", index=False)
    pd.DataFrame.from_dict(metrics, orient="index").to_csv(out_dir / f"{run}.csv")
    return f"{run}: {official:.4f} (R2 {float(metrics['R2']):.4f}, {len(g)} samples)"


if __name__ == "__main__":
    eval_dir, scores, clim, out = (Path(a) for a in sys.argv[1:5])
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 3
    out.mkdir(parents=True, exist_ok=True)
    runs = [d for d in sorted(scores.glob("*/ood-t_chopped")) if not (out / f"{d.parent.name}.csv").exists()]
    failed = 0
    with ProcessPoolExecutor(workers) as ex:
        jobs = {ex.submit(one, eval_dir, d, clim, out): d for d in runs}
        for j in as_completed(jobs):
            try:
                print(j.result(), flush=True)
            except Exception as e:
                failed += 1
                print(f"FAILED {jobs[j].parent.name}: {e!r}", flush=True)
    sys.exit(failed > 0)
