"""A5: Fig. 5 (R² per season, year and land cover) and Fig. 7b (RMSE density per landform), Contextformer-6M on OOD-t.

Usage: python fig5_fig7b_skill.py SCORES_DIR OUT_DIR
  SCORES_DIR  holds contextformer_contextformer6M_seed{42,97,27}/ood-t_chopped/scores_en21x_*.parquet
Pixels are averaged per location first, as in the authors' scores, then over the three seeds.
Fig. 5 needs at least 5 locations per box; the paper draws letter-value plots, here they are box plots.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import gaussian_kde

INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
SEASONS = ["MAM", "MJJ", "JAS", "SON"]
COVER = {40: "Cropland", 30: "Grassland", 10: "Forest", 20: "Shrubland"}
# Geomorpho90m class numbers, in the order and groups of the paper's figure
FORMS = [(1, "Flat", BLUE), (4, "Shoulder", BLUE), (8, "Footslope", BLUE), (2, "Summit", ORANGE), (3, "Ridge", ORANGE),
         (5, "Spur", ORANGE), (7, "Hollow", ORANGE), (6, "Slope", AQUA), (9, "Valley", AQUA), (10, "Depression", AQUA)]

src, out = Path(sys.argv[1]), Path(sys.argv[2])
cover, form = [], []
for seed in (42, 97, 27):
    files = sorted((src / f"contextformer_contextformer6M_seed{seed}" / "ood-t_chopped").glob("scores_en21x_*.parquet"))
    assert len(files) == 8, f"seed {seed}: {len(files)} season files"
    d = pd.concat([pd.read_parquet(f, columns=["id", "season", "landcover", "geom", "r", "rmse"]) for f in files])
    d["R2"] = d.r**2
    cover.append(d.groupby(["landcover", "season", "id"]).R2.mean())
    form.append(d.groupby(["geom", "id"]).rmse.mean())
cover = pd.concat(cover).groupby(level=[0, 1, 2]).mean()
form = pd.concat(form).groupby(level=[0, 1]).mean()

plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.edgecolor": GRID})
fig, axes = plt.subplots(2, 2, figsize=(9, 6), sharex=True, sharey=True)
rows = []
for ax, (code, name) in zip(axes.flat, COVER.items()):
    for k, (year, color) in enumerate([("21", BLUE), ("22", ORANGE)]):
        for i, s in enumerate(SEASONS):
            v = cover.loc[code].loc[s + year].dropna().values
            rows.append({"landcover": name, "season": s, "year": f"20{year}", "locations": len(v),
                         "R2_q25": np.quantile(v, .25), "R2_median": np.median(v), "R2_q75": np.quantile(v, .75)})
            if len(v) >= 5:
                ax.boxplot(v, positions=[i + (k - .5) * .36], widths=.3, patch_artist=True, whis=(5, 95), showfliers=False,
                           boxprops={"facecolor": color, "edgecolor": "none"}, medianprops={"color": INK, "lw": 1.5},
                           whiskerprops={"color": color, "lw": 1.5}, capprops={"visible": False})
    ax.set_title(name, fontsize=11, color=INK)
    ax.set_xticks(range(4), SEASONS)
    ax.set(xlim=(-.6, 3.6), ylim=(0, 1))
    ax.grid(axis="y", color=GRID, lw=.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
for ax in axes[:, 0]:
    ax.set_ylabel("R² per location")
fig.suptitle("Contextformer-6M skill by season and land cover, OOD-t", fontsize=12)
fig.legend([plt.Rectangle((0, 0), 1, 1, color=c) for c in (BLUE, ORANGE)], ["2021", "2022"], loc="lower center", ncol=2, frameon=False)
fig.text(.99, .012, "Line: median. Box: middle half. Whiskers: 5% to 95%.", ha="right", fontsize=8, color=MUTED)
fig.tight_layout(rect=(0, .05, 1, 1))
fig.savefig(out / "fig5_season_landcover.png", dpi=200)
t = pd.DataFrame(rows).round(3)
t.to_csv(out / "fig5_season_landcover.csv", index=False)
print(t.pivot_table(index=["landcover", "year"], columns="season", values="R2_median")[SEASONS])
print(t.pivot_table(index=["landcover", "year"], columns="season", values="locations")[SEASONS])

fig, ax = plt.subplots(figsize=(7, 6))
x = np.linspace(0, .3, 400)
step, rows = 1.0, []
top = max(gaussian_kde(form.loc[c].values)(x).max() for c, _, _ in FORMS)
for i, (code, name, color) in enumerate(FORMS):
    v = form.loc[code].values
    y = gaussian_kde(v)(x) / top * 1.5
    base = (len(FORMS) - 1 - i) * step
    ax.fill_between(x, base, base + y, color=color, alpha=.85, lw=0, zorder=i)
    ax.plot(x, base + y, color="white", lw=1.5, zorder=i + .1)
    ax.plot([np.median(v)] * 2, [base, base + .22], color=INK, lw=1.5, zorder=20)
    ax.text(-.004, base + .08, f"{name} ({len(v)})", ha="right", color=INK, fontsize=10)
    rows.append({"landform": name, "locations": len(v), "RMSE_median": np.median(v), "RMSE_q90": np.quantile(v, .9)})
ax.set(xlim=(0, .3), yticks=[], xlabel="RMSE per location")
ax.spines[["top", "right", "left"]].set_visible(False)
ax.set_title("Contextformer-6M error by landform, OOD-t", fontsize=12, color=INK)
fig.text(.99, .012, "In brackets: number of locations. Black tick: median.", ha="right", fontsize=8, color=MUTED)
fig.tight_layout(rect=(0, .03, 1, 1))
fig.savefig(out / "fig7b_landform.png", dpi=200)
t = pd.DataFrame(rows).round(4)
t.to_csv(out / "fig7b_landform.csv", index=False)
print(t.to_string(index=False))
