"""A4: outperformance table (Tables 2 and 4) and Fig. 9 from the output of local/run_outperformance.py.

Usage: python fig9_outperformance.py A4_DIR OUT_DIR
Writes OUT_DIR/outperformance_oodt.csv and OUT_DIR/fig9_outperformance.png.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

# run prefix: (label, seeds, outperformance in the paper in %)
MODELS = {
    "contextformer_contextformer6M": ("Contextformer-6M", 3, 66.8),
    "predrnn_predrnn1M": ("PredRNN", 3, 64.7),
    "simvp_simvp6M": ("SimVP", 3, 64.1),
    "earthformer_retrained": ("Earthformer", 1, 56.5),
    "convlstm_convlstm1M": ("ConvLSTM", 3, 53.1),
    "contextformer_contextformer16M": ("Contextformer-16M", 3, 67.3),
    "contextformer_mlp_vision_enc": ("MLP vision encoder", 1, 58.3),
    "contextformer_pvt_vision_frozen": ("PVT encoder (frozen)", 1, 46.1),
    "contextformer_pvt_vision_enc": ("PVT encoder", 1, 62.3),
    "contextformer_mask_clouds": ("w/ cloud mask token", 1, 61.8),
    "contextformer_learned_vhat0": ("w/ learned V0", 1, 60.6),
    "contextformer_last_vhat0": ("w/ last pixel V0", 1, 65.1),
}
FIG9 = {"contextformer_contextformer6M": "#257de0", "predrnn_predrnn1M": "#f47230",
        "simvp_simvp6M": "#00b894", "earthformer_retrained": "#4a3aa7", "convlstm_convlstm1M": "#f2a600"}
STYLE = ["-", "--", "-.", (0, (5, 1, 1, 1, 1, 1)), ":"]
PANELS = [("rmse", "RMSE threshold", 0.01), ("R2", "R² threshold", 0.05),
          ("biasabs", "|bias| threshold", 0.01), ("nnse", "NNSE threshold", 0.05)]
INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"

src, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)

rows = []
for prefix, (label, n_seeds, paper) in MODELS.items():
    vals = {}
    for f in sorted(src.glob(f"{prefix}_seed*.csv")):
        if f.name.endswith(".thresholds.csv"):
            continue
        vals[f.stem.split("_seed")[1]] = 100 * pd.read_csv(f, index_col=0).iloc[:, 0]["gain_outperform"]
    s = pd.Series(vals, dtype=float)
    rows.append({"model": label, "runs": f"{len(s)}/{n_seeds}", "paper": paper, "ours": s.mean(), "std": s.std(),
                 "difference": s.mean() - paper, **{f"seed{k}": s.get(k) for k in ("42", "97", "27")}})
table = pd.DataFrame(rows).round(2)
table.to_csv(out / "outperformance_oodt.csv", index=False)
print(table.to_string(index=False))

plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.edgecolor": GRID})
fig, axes = plt.subplots(2, 2, figsize=(9, 6.6), sharey=True)
missing = []
for ax, (metric, xlabel, default) in zip(axes.flat, PANELS):
    for (prefix, color), style in zip(FIG9.items(), STYLE):
        files = sorted(src.glob(f"{prefix}_seed*.thresholds.csv"))
        if not files:
            missing.append(MODELS[prefix][0])
            continue
        d = pd.concat([pd.read_csv(f) for f in files])
        m = 100 * d[d.metric == metric].groupby("threshold").outperform.mean()
        ax.plot(m.index, m.values, color=color, ls=style, lw=2, label=MODELS[prefix][0])
    ax.axvline(default, color=MUTED, lw=1)
    ax.annotate("default", (default, 100), xytext=(4, -10), textcoords="offset points", color=MUTED, fontsize=9)
    ax.set(xlabel=xlabel, xlim=(0, 0.1), ylim=(0, 100))
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.spines[["top", "right"]].set_visible(False)
for ax in axes[:, 0]:
    ax.set_ylabel("Outperforms climatology")
fig.suptitle("Outperformance score on OOD-t, varying one threshold at a time", color=INK, fontsize=12)
handles, labels = axes[0, 0].get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", ncol=5, frameon=False, handlelength=3)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(out / "fig9_outperformance.png", dpi=200)
if missing:
    print("Fig. 9 is incomplete, no scores for:", ", ".join(dict.fromkeys(missing)))
