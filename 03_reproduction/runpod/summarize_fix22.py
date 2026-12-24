"""OOD-t scores with the 2022 offset removed, next to the published-cube scores (a check, not in the paper).
For each run: the authors' summarize_scores on all eight season files as published, and on the four 2021 files
plus the four 2022 files from the offset-corrected cubes. Writes one row per run and condition.
Usage: summarize_fix22.py OUT_CSV"""
import shutil
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, "/workspace/geo/greenearthnet")
from eval import summarize_scores

root = Path("/workspace/geo/out")
KEYS = ["R2", "rmse", "nse", "biasabs", "rmse_0_5", "R2_crop", "rmse_crop", "nse_crop", "biasabs_crop"]
RUNS = [f"contextformer_{v}_seed{s}" for v in ("contextformer6M", "noweather") for s in (42, 97, 27)]

if __name__ == "__main__":
    rows = []
    for name in RUNS:
        mixed = root / "scores_mixed" / name / "ood-t_chopped"
        mixed.mkdir(parents=True, exist_ok=True)
        for f in (root / "scores" / name / "ood-t_chopped").glob("scores_en21x_*21.parquet"):
            shutil.copy(f, mixed / f.name)
        for f in (root / "scores_fix22" / name / "ood-t_chopped").glob("scores_en21x_*22.parquet"):
            shutil.copy(f, mixed / f.name)
        assert len(list(mixed.glob("*.parquet"))) == 8, name
        for cond, d in (("published cubes", root / "scores" / name / "ood-t_chopped"), ("2022 offset removed", mixed)):
            m = summarize_scores(d, verbose=False) if cond != "published cubes" else \
                pd.read_csv(d / "metrics_en21x.csv", index_col=0).iloc[:, 0]
            rows.append({"run": name, "cubes": cond, **{k: float(m[k]) for k in KEYS}})
    t = pd.DataFrame(rows)
    t["model"] = t.run.str.replace(r"_seed\d+", "", regex=True)
    s = t.groupby(["model", "cubes"])[KEYS].agg(["mean", "std"])
    s.columns = [f"{k}_{a}" for k, a in s.columns]
    t.to_csv(sys.argv[1], index=False, float_format="%.4f")
    s.reset_index().to_csv(sys.argv[1].replace(".csv", "_mean.csv"), index=False, float_format="%.4f")
    pd.set_option("display.width", 250)
    print(t.groupby(["model", "cubes"])[KEYS].mean().round(3).to_string())
