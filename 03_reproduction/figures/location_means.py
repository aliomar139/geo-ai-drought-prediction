"""A5: mean R² and RMSE per location and land cover, the small table behind Figs. 7a and 8.

Usage: python location_means.py OUT_CSV SCORE_DIR [SCORE_DIR ...]
  SCORE_DIR  .../<run>/<split> with scores_en21x_*.parquet (8 season files)
"""
import sys
from pathlib import Path

import pandas as pd

parts = []
for d in map(Path, sys.argv[2:]):
    files = sorted(d.glob("scores_en21x_*.parquet"))
    assert len(files) == 8, f"{d}: {len(files)} season files, expected 8"
    x = pd.concat([pd.read_parquet(f, columns=["id", "landcover", "lat", "lon", "r", "rmse"]) for f in files])
    x["R2"], x["pixels"] = x.r**2, 1
    m = x.groupby(["id", "landcover"]).agg({"lat": "mean", "lon": "mean", "R2": "mean", "rmse": "mean", "pixels": "sum"}).reset_index()
    parts.append(m.assign(run=d.parent.name, split=d.name))
    print(d.parent.name, d.name, len(m), "rows, R2", round(m.groupby("landcover").R2.mean().mean(), 4), flush=True)
pd.concat(parts).round(5).to_csv(sys.argv[1], index=False)
