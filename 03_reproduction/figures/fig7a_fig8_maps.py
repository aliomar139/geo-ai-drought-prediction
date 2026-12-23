"""A5: Fig. 7a (R² map, Contextformer-6M) and Fig. 8 (R² maps per land cover, PredRNN) on OOD-t and OOD-st.

Usage: python fig7a_fig8_maps.py LOCATION_MEANS_CSV COUNTRIES_GEOJSON OUT_DIR
  LOCATION_MEANS_CSV  from location_means.py, seed 42 of both models on both splits
  COUNTRIES_GEOJSON   Natural Earth ne_110m_admin_0_countries.geojson (public domain)
Each dot is one location. In Fig. 7a its land covers are averaged with equal weight.
The paper colours R² red to green; viridis is used here so that it can be read with colour blindness.
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

INK, MUTED, LINE = "#191919", "#666666", "#b9b9b9"
COVER = {40: "Cropland", 30: "Grassland", 10: "Forest", 20: "Shrubland"}
KW = dict(cmap="viridis", vmin=0, vmax=1, edgecolor="white", linewidth=0.3)
MARK = {"ood-t_chopped": ("o", "OOD-t"), "ood-st_chopped": ("^", "OOD-st")}

d = pd.read_csv(sys.argv[1])
world, out = json.load(open(sys.argv[2], encoding="utf8")), Path(sys.argv[3])
plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": LINE})


def base(ax):
    for f in world["features"]:
        g = f["geometry"]
        for poly in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]):
            xy = np.array(poly[0])
            ax.plot(xy[:, 0], xy[:, 1], color=LINE, lw=0.7, zorder=0)
    ax.set(xlim=(-11, 27), ylim=(35, 63), aspect=1 / np.cos(np.radians(49)))
    ax.spines[["top", "right"]].set_visible(False)


def dots(ax, x, size):
    for split, (m, label) in MARK.items():
        s = x[x.split == split]
        im = ax.scatter(s.lon, s.lat, c=s.R2, s=size, marker=m, label=f"{label} ({len(s)})", **KW)
    return im


def bar(fig, im, **kw):
    b = fig.colorbar(im, label="R² (higher is better)", **kw)
    b.outline.set_visible(False)


def pick(run):
    x = d[d.run == run]
    assert set(x.split) == set(MARK), f"{run}: {set(x.split)}"
    return x


x = pick("contextformer_contextformer6M_seed42").groupby(["split", "id"])[["lat", "lon", "R2"]].mean().reset_index()
fig, ax = plt.subplots(figsize=(7.2, 6.6), layout="constrained")
base(ax)
bar(fig, dots(ax, x, 26), ax=ax, shrink=0.7)
ax.set(xlabel="Longitude", ylabel="Latitude")
ax.set_title("Contextformer-6M: R² per location", fontsize=12)
ax.legend(loc="upper left", frameon=True, edgecolor="none", fontsize=9)
fig.savefig(out / "fig7a_map.png", dpi=180)
print("Fig. 7a, median R² per split:", x.groupby("split").R2.median().round(3).to_dict())

x = pick("predrnn_predrnn1M_seed42")
fig, axes = plt.subplots(2, 2, figsize=(9, 8.4), sharex=True, sharey=True, layout="constrained")
for ax, (k, name) in zip(axes.flat, COVER.items()):
    base(ax)
    s = x[x.landcover == k]
    im = dots(ax, s, 14)
    ax.set_title(f"{name}, median R² {s.R2.median():.2f}", fontsize=11)
    ax.legend(loc="upper left", frameon=True, edgecolor="none", fontsize=8)
bar(fig, im, ax=axes, shrink=0.6)
fig.suptitle("PredRNN: R² per location and land cover", fontsize=12)
fig.savefig(out / "fig8_landcover_maps.png", dpi=170)
print("Fig. 8, median R² per land cover:", {n: round(x[x.landcover == k].R2.median(), 3) for k, n in COVER.items()})
