"""A5: Fig. 3, one OOD-t cube near Oradea (Romania) with the predictions of Contextformer-6M seed 42.

Usage: python fig3_oradea.py TARGET_NC PREDICTION_NC OUT_PNG
  TARGET_NC      ood-t_chopped/MJJ21/minicube_226_34TET_46.98_21.74.nc from the dataset
  PREDICTION_NC  the file of the same name in greenearthnet-repro/preds/ on Drive
Of the three OOD-t locations nearest to Oradea, this one has the dates and the cloudy gaps of the paper's figure.
The single pixel is read off the paper's figure (green square), so it can be off by a few pixels.
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import xarray as xr

INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"
BLUE, ORANGE, GREEN = "#257de0", "#f47230", "#1a7f37"
ROW, COL = 31, 31

targ, pred = xr.open_dataset(sys.argv[1]), xr.open_dataset(sys.argv[2])
assert np.allclose(targ.lon, pred.lon) and np.allclose(targ.lat, pred.lat)
clear = (targ.s2_dlmask < 1) & targ.s2_SCL.isin([1, 2, 4, 5, 6, 7])
ndvi = ((targ.s2_B8A - targ.s2_B04) / (targ.s2_B8A + targ.s2_B04 + 1e-8)).where(clear)
steps = pred.time.values
context = np.array([steps[0] - np.timedelta64(5 * k, "D") for k in range(10, 0, -1)])
goal, guess = ndvi.sel(time=steps), pred.ndvi_pred
diff = goal - guess

plt.rcParams.update({"font.size": 9, "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": GRID})
fig = plt.figure(figsize=(15, 7.4))
left, right = fig.subfigures(1, 2, width_ratios=[1, 1.55])
top, low = left.subfigures(2, 1, height_ratios=[1.25, 1])

ax = top.subplots()
seen = ndvi.sel(time=np.concatenate([context, steps]))
seen = seen.isel(time=np.flatnonzero(seen.notnull().any(("lat", "lon"))))
mean, std = guess.mean(("lat", "lon")), guess.std(("lat", "lon"))
ax.fill_between(steps, mean - std, mean + std, color=ORANGE, alpha=0.18, lw=0)
ax.plot(steps, mean, color=ORANGE, lw=2, label="mean prediction (band: ± 1 std)")
ax.plot(steps, guess[:, ROW, COL], color=BLUE, lw=2, label="pixel prediction")
ax.errorbar(seen.time.values, seen.mean(("lat", "lon")), seen.std(("lat", "lon")), fmt="o", mfc="white", color=INK, ms=5, lw=0.8, label="mean target (± 1 std)")
ax.plot(seen.time.values, seen[:, ROW, COL], "s", mfc="none", color=GREEN, ms=6, mew=1.5, label="pixel target")
ax.set(ylim=(0, 1), ylabel="NDVI")
ax.xaxis.set_major_locator(mdates.MonthLocator())
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
ax.grid(axis="y", color=GRID, lw=0.8)
ax.spines[["top", "right"]].set_visible(False)
top.legend(*ax.get_legend_handles_labels(), loc="upper center", ncol=2, frameon=False, fontsize=8.5)
top.subplots_adjust(left=0.11, right=0.97, top=0.84, bottom=0.12)


def panel(sub, data, title, dates, square=False, **kw):
    axes = sub.subplots(2, len(dates) // 2)
    for k, (a, d) in enumerate(zip(axes.flat, dates)):
        im = a.imshow(data[k], interpolation="nearest", **kw)
        a.set(xticks=[], yticks=[])
        a.set_title(str(d)[5:10], fontsize=7.5, color=MUTED, pad=2)
        if square:
            a.plot(COL, ROW, "s", mfc="none", mec=GREEN, ms=5, mew=1.2)
    sub.suptitle(title, x=0.01, ha="left", fontsize=10, color=INK)
    return im, axes


rgb = np.stack([targ[f"s2_{b}"].sel(time=context).values for b in ("B04", "B03", "B02")], -1)
panel(low, np.where(np.isfinite(rgb), np.clip(rgb * 4, 0, 1), 1), "Context images, true colour", context)
low.subplots_adjust(left=0.02, right=0.98, top=0.84, bottom=0.02, hspace=0.2, wspace=0.05)

for sub, (data, title, kw) in zip(right.subfigures(3, 1), [
        (diff, "Target minus prediction", dict(cmap="RdBu_r", vmin=-0.6, vmax=0.6, square=True)),
        (guess, "Predicted NDVI", dict(cmap="YlGn", vmin=0, vmax=1)),
        (goal, "Target NDVI, clouds masked", dict(cmap="YlGn", vmin=0, vmax=1))]):
    im, axes = panel(sub, data.values, title, steps, **kw)
    sub.subplots_adjust(left=0.01, right=0.9, top=0.83, bottom=0.02, hspace=0.24, wspace=0.05)
    bar = sub.colorbar(im, cax=sub.add_axes([0.92, 0.1, 0.012, 0.68]))
    bar.outline.set_visible(False)
fig.savefig(sys.argv[3], dpi=140)
r = xr.corr(goal, guess, dim="time")
print("mean over pixels: R2", round(float((r**2).mean()), 3), "RMSE", round(float((diff**2).mean("time").pipe(np.sqrt).mean()), 3))
print("mean target", goal.mean(("lat", "lon")).values.round(2), "\nmean prediction", mean.values.round(2), "\npixel", seen[:, ROW, COL].values.round(2))
