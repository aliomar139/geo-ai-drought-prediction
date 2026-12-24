"""Score one run on the offset-corrected 2022 cubes, with the functions of the authors' eval.py, unchanged,
and summarize the same run's 2022 scores on the published cubes next to it.
Usage: score_fix22.py NAME WORKERS"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, "/workspace/geo/greenearthnet")
from eval import score_over_dataset, summarize_scores

name, workers = sys.argv[1], int(sys.argv[2])
root = Path("/workspace/geo")
fix = root / "out/scores_fix22" / name / "ood-t_chopped"
orig = root / "out/scores_orig22" / name / "ood-t_chopped"
KEYS = ["R2", "rmse", "nse", "biasabs", "R2_crop", "rmse_crop", "nse_crop", "biasabs_crop"]

if __name__ == "__main__":
    score_over_dataset(root / "data_fix/greenearthnet/ood-t_chopped", root / "out/preds_fix22" / name / "ood-t_chopped",
                       fix, verbose=False, num_workers=workers)
    m_fix = summarize_scores(fix, verbose=False)
    orig.mkdir(parents=True, exist_ok=True)
    for f in (root / "out/scores" / name / "ood-t_chopped").glob("scores_en21x_*22.parquet"):
        shutil.copy(f, orig / f.name)
    m_orig = summarize_scores(orig, verbose=False)
    for label, m in (("2022 published", m_orig), ("2022 offset removed", m_fix)):
        print(f"{name} {label}: " + "  ".join(f"{k}={float(m[k]):.4f}" for k in KEYS))
