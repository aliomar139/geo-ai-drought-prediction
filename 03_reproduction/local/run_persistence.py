"""A1 on the laptop: the authors' persistence baseline on OOD-t, scored with their eval.py summary."""
import os, shutil, sys, time
W = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, f"{W}/greenearthnet")
sys.path.insert(0, f"{W}/greenearthnet/model_pixelwise")
import persistence
from eval import summarize_scores

test_dir = f"{W}/data/greenearthnet/ood-t_chopped"
pred_dir = f"{W}/preds/persistence/ood-t_chopped"
score_dir = f"{W}/scores/persistence/ood-t_chopped"

if __name__ == "__main__":
    t0 = time.time()
    persistence.score_over_dataset(test_dir, pred_dir, score_dir, verbose=False, num_workers=8)
    m = summarize_scores(score_dir, compare_dir=None, verbose=False)
    os.makedirs(f"{W}/results", exist_ok=True)
    shutil.copy(f"{score_dir}/metrics_en21x.csv", f"{W}/results/persistence_ood-t_chopped_metrics_en21x.csv")
    print(f"persistence on OOD-t, {(time.time()-t0)/60:.1f} min")
    print("paper: R2 0.00, RMSE 0.23, NSE -1.28, |bias| 0.17, RMSE first 25 days 0.09")
    for k in ["R2", "rmse", "nse", "biasabs", "rmse_0_5"]:
        print(f"  {k:10s} {float(m[k]):.4f}")
