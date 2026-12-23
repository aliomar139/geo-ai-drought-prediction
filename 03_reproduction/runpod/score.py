"""Score one run with the functions of the authors' eval.py, unchanged.
Usage: score.py NAME SPLIT WORKERS"""
import sys

sys.path.insert(0, "/workspace/geo/greenearthnet")
from eval import score_over_dataset, summarize_scores

name, split, workers = sys.argv[1], sys.argv[2], int(sys.argv[3])
root = "/workspace/geo"
score_dir = f"{root}/out/scores/{name}/{split}"

if __name__ == "__main__":
    score_over_dataset(f"{root}/data/greenearthnet/{split}", f"{root}/out/preds/{name}/{split}", score_dir,
                       verbose=False, num_workers=workers)
    m = summarize_scores(score_dir, compare_dir=None, verbose=False)
    print(f"{name} {split}: " + "  ".join(f"{k}={float(m[k]):.4f}" for k in ["R2", "rmse", "nse", "biasabs", "rmse_0_5"]))
