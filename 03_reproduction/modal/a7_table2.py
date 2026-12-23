"""Table 2 rows of Kalman filter, LightGBM and Prophet from the sample scored by a7_local_models.py.

  python 03_reproduction/modal/a7_table2.py a7_result.parquet <output.csv> [Contextformer score folder]
Same averaging as summarize_scores in the authors' eval.py: location and land cover, then land cover, then all four.
The 95% intervals come from drawing the locations again 1,000 times. The climatology scores of the same forecasts are in the
input; with a folder of Contextformer scores (OOD-t) that model is evaluated on the same forecasts, as a check of the sample.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

KEY = ["id", "landcover"]
df = pd.read_parquet(sys.argv[1])
bad = df[df.error != ""]
print(f"{len(df) // df.model.nunique()} forecasts, {df.id.nunique()} locations; failed:", bad.groupby("model").size().to_dict())
df = df[df.error == ""]
place = ["id", "season", "lat", "lon"]
sample = df.drop_duplicates(place)
clim = sample.assign(model="climatology", **{c: sample[f"clim_{c}"] for c in ("nnse", "r", "rmse", "bias")}, rmse_0_5=np.nan)
parts = [df, clim]
if len(sys.argv) > 3:
    cf = pd.concat(pd.read_parquet(f) for f in Path(sys.argv[3]).glob("scores_en21x_*.parquet"))
    a, b = (x.assign(la=(x.lat * 1e6).round().astype("int64"), lo=(x.lon * 1e6).round().astype("int64")) for x in (sample, cf))
    on = ["id", "season", "la", "lo"]
    m = a[on + KEY[1:] + ["lat", "lon"] + [f"clim_{c}" for c in ("nnse", "r", "rmse", "bias")]].merge(
        b[on + ["nnse", "r", "rmse", "bias", "rmse_0_5"]], on=on, how="left")
    assert len(m) == len(sample) and m.nnse.notna().all(), "sample not found in the Contextformer scores"
    parts.append(m.assign(model="contextformer (check)"))
df = pd.concat(parts, ignore_index=True)


def table(g):
    """One row per location and land cover."""
    q = pd.DataFrame({"id": g.id, "landcover": g.landcover, "nnse": g.nnse, "R2": g.r**2, "rmse": g.rmse, "biasabs": g.bias.abs(), "rmse25": g.rmse_0_5,
                      "g_nse": 1 / g.clim_nnse - 1 / g.nnse, "g_R2": g.r**2 - g.clim_r**2, "g_rmse": g.clim_rmse - g.rmse,
                      "g_bias": g.clim_bias.abs() - g.bias.abs()}).groupby(KEY).mean().reset_index()
    q["outperform"] = ((q.g_rmse > 0.01).astype(int) + (q.g_nse > 0.05) + (q.g_R2 > 0.05) + (q.g_bias > 0.01)) > 2
    return q


def summary(q, w=None):
    w = np.ones(len(q)) if w is None else w
    out = {}
    for c in ("R2", "rmse", "nnse", "biasabs", "rmse25"):
        ok = q[c].notna().values
        out[c] = np.mean([np.average(q[c].values[k & ok], weights=w[k & ok]) if (k & ok).any() and w[k & ok].sum() else np.nan
                          for k in (q.landcover.values == lc for lc in (10, 20, 30, 40))])
    return {"R2": out["R2"], "RMSE": out["rmse"], "NSE": 2 - 1 / out["nnse"], "abs_bias": out["biasabs"],
            "outperformance": np.average(q.outperform, weights=w), "RMSE_25days": out["rmse25"]}


ids = np.unique(df.id)
draws = np.random.default_rng(0).multinomial(len(ids), np.full(len(ids), 1 / len(ids)), size=1000)
rows = []
for name, g in df.groupby("model"):
    q = table(g)
    at = np.searchsorted(ids, q.id.values)
    boot = pd.DataFrame([summary(q, d[at].astype(float)) for d in draws])
    rows.append({"model": name, "forecasts": len(g), "groups": len(q), **summary(q),
                 **{f"{c}_{k}": boot[c].quantile(v) for c in ("R2", "outperformance") for k, v in (("low", 0.025), ("high", 0.975))}})
out = pd.DataFrame(rows).round(4)
out.to_csv(sys.argv[2], index=False)
print(out.T.to_string())
