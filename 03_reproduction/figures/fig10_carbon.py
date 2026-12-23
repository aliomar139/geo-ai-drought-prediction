"""Fig. 10: carbon uptake (GPP) at the Grillenburg flux tower from NDVI, observed and forecast (task A9, approximation).

  python 03_reproduction/figures/fig10_carbon.py
Inputs in data/icos/ (git-ignored): ICOSETC_DE-Gri_FLUXNET_HH_L2.zip, downloaded by hand from
https://data.icos-cp.eu/objects/sk8HgEHpNDg28eGf_O4W5eqr (CC BY 4.0), and the two files of modal/a9_carbon.py.
Choices the paper does not state, fixed before any score was computed: grassland = ESA WorldCover class 30 in the 2.56 km
cube, NDVI = mean of these pixels after linear interpolation in time, GPP = GPP_NT_VUT_REF as the mean of the 5 days around
each image date. The table also shows how much the result depends on them. The variants marked "post hoc" were added after
seeing the main result: the measured curve printed in the paper is smoother than ours, and its modelled curve never goes below 0.
"""
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xarray as xr

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "data/icos"
OBS, FIT, FORECAST, INK, MUTED = "#1baf7a", "#2a78d6", "#eb6834", "#0b0b0b", "#52514e"


def tower():
    with zipfile.ZipFile(DATA / "ICOSETC_DE-Gri_FLUXNET_HH_L2.zip") as z:
        d = pd.read_csv(z.open(z.namelist()[0]), usecols=["TIMESTAMP_START", "GPP_NT_VUT_REF", "GPP_DT_VUT_REF"], na_values=-9999)
    d.index = pd.to_datetime(d.pop("TIMESTAMP_START").astype(str), format="%Y%m%d%H%M")
    return d.resample("D").mean()


def r2(obs, model):
    """Coefficient of determination, and squared correlation."""
    ok = np.isfinite(obs) & np.isfinite(model)
    o, m = np.asarray(obs)[ok], np.asarray(model)[ok]
    return 1 - ((o - m) ** 2).sum() / ((o - o.mean()) ** 2).sum(), np.corrcoef(o, m)[0, 1] ** 2


def analyse(daily, cube, pred, pixels, window=5, column="GPP_NT_VUT_REF", log=False):
    ok = (cube.s2_dlmask < 1) & cube.s2_SCL.isin([1, 2, 4, 5, 6, 7])
    ndvi = cube.ndvi.where(ok)
    px = ndvi.stack(p=("lat", "lon")).isel(p=np.flatnonzero(pixels.values.ravel())).transpose("time", "p").to_pandas()
    px = px.interpolate(method="time", limit_area="inside")
    gpp = daily[column].rolling(window, center=True).mean()
    x, y = px.mean(axis=1), gpp.reindex(px.index)
    train, test = slice("2017-01-01", "2019-12-31"), slice("2020-01-01", "2021-04-30")
    t = pd.concat([x[train], y[train]], axis=1).dropna().values
    if log:
        t = t[t[:, 1] > 0]
    slope, base = np.polyfit(t[:, 0], np.log(t[:, 1]) if log else t[:, 1], 1)

    def model(v):
        return np.exp(slope * v + base) if log else slope * v + base
    f = pred.ndvi_pred.stack(p=("lat", "lon")).isel(p=np.flatnonzero(pixels.values.ravel())).transpose("seed", "time", "p")
    days = pd.DatetimeIndex(pred.time.values)
    each = pd.DataFrame(f.mean("p").values.T, index=days, columns=pred.seed.values)
    obs, fc = gpp.reindex(days), model(each)
    err = (fc.mean(axis=1) - obs) ** 2
    return {"slope": slope, "base": base, "gpp": gpp, "model": model(x), "low": model(px.quantile(0.1, axis=1)),
            "high": model(px.quantile(0.9, axis=1)), "fc": fc, "clear": int((ndvi.notnull().mean(("lat", "lon")) > 0.5).sum()),
            "r2_train": r2(y[train], model(x)[train]), "r2_test": r2(y[test], model(x)[test]),
            "r2_fc": r2(obs, fc.mean(axis=1)), "r2_seeds": {s: round(r2(obs, fc[s])[0], 2) for s in fc},
            "r2_same": r2(obs, model(x).reindex(days)), "rmse": [float(np.sqrt(err.iloc[i:i + 5].mean())) for i in (0, 5, 10, 15)]}


def main():
    daily = tower()
    cube, pred = xr.open_dataset(DATA / "gri_cube.nc").load(), xr.open_dataset(DATA / "gri_forecast.nc").load()
    grass = cube.esawc_lc == 30
    from scipy.ndimage import label
    parts, _ = label(grass.values, np.ones((3, 3)))
    iy, ix = np.argwhere(grass.values)[((np.argwhere(grass.values) - 64) ** 2).sum(1).argmin()]
    field = xr.DataArray(parts == parts[iy, ix], dims=("lat", "lon"))
    a = analyse(daily, cube, pred, grass)
    rows = []
    for name, kw in {"main": {}, "only the grassland around the tower": {"pixels": field}, "daytime GPP product": {"column": "GPP_DT_VUT_REF"},
                     "GPP of the day": {"window": 1}, "GPP over 15 days": {"window": 15},
                     "post hoc: GPP over 31 days": {"window": 31}, "post hoc: GPP over 31 days, exponential fit": {"window": 31, "log": True}}.items():
        b = analyse(daily, cube, pred, **{"pixels": grass, **kw})
        rows.append({"variant": name, "pixels": int(kw.get("pixels", grass).sum()), "r2_fit_2017_2019": b["r2_train"][0], "r2_test_2020_202104": b["r2_test"][0],
                     "corr2_test": b["r2_test"][1], "r2_forecast": b["r2_fc"][0], "corr2_forecast": b["r2_fc"][1], "r2_observed_ndvi_same_dates": b["r2_same"][0],
                     **{f"rmse_{i}_{i + 25}": v for i, v in zip((0, 25, 50, 75), b["rmse"])}})
    t = pd.DataFrame(rows).round(3)
    t.to_csv(HERE.parent / "results/fig10_carbon.csv", index=False)
    print(t.T.to_string(), "\nGPP =", round(a["slope"], 2), "* NDVI +", round(a["base"], 2), "| forecast R2 per seed", a["r2_seeds"], "| clear images", a["clear"])
    print(a["fc"].index[[0, -1]])

    plt.rcParams.update({"font.family": "sans-serif", "font.size": 9, "axes.edgecolor": MUTED, "text.color": INK, "axes.labelcolor": INK,
                         "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False})
    fig = plt.figure(figsize=(10, 4.2), layout="constrained")
    g = fig.add_gridspec(2, 2, width_ratios=[2.6, 1])
    ax = fig.add_subplot(g[:, 0])
    ax.fill_between(a["low"].index, a["low"].clip(lower=0), a["high"].clip(lower=0), color=FIT, alpha=0.18, lw=0)
    fc = a["fc"]
    before = a["model"][: fc.index[0]]
    ax.plot(a["gpp"].index, a["gpp"], color=OBS, lw=1.5, label="Measured at the tower")
    ax.plot(before.index, before, color=FIT, lw=2, label=f"From observed NDVI (test R² {a['r2_test'][0]:.2f}, paper 0.53)")
    ax.fill_between(fc.index, fc.min(axis=1), fc.max(axis=1), color=FORECAST, alpha=0.3, lw=0)
    ax.plot(fc.index, fc.mean(axis=1), color=FORECAST, lw=2, label=f"From forecast NDVI, PredRNN (R² {a['r2_fc'][0]:.2f}, paper 0.21)")
    ax.axvline(pd.Timestamp("2020-01-01"), color=MUTED, lw=1, ls=":")
    ax.text(pd.Timestamp("2019-12-15"), 0.99, "fitted", ha="right", va="top", color=MUTED, transform=ax.get_xaxis_transform())
    ax.text(pd.Timestamp("2020-01-15"), 0.99, "not used in the fit", ha="left", va="top", color=MUTED, transform=ax.get_xaxis_transform())
    ax.set(ylabel="GPP [µmol CO₂ m⁻² s⁻¹]", xlim=(pd.Timestamp("2017-01-01"), pd.Timestamp("2021-09-01")), ylim=(0, None))
    ax.set_title("a) Carbon uptake at Grillenburg (DE-Gri)", loc="left", fontsize=10)
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.08), ncols=3, fontsize=7.5, columnspacing=1.2, handlelength=1.5)
    ax.xaxis.set_major_locator(matplotlib.dates.YearLocator())
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%Y"))
    ax.annotate("probably mown", (pd.Timestamp("2021-06-17"), 0.9), (pd.Timestamp("2020-11-15"), 13), color=MUTED, fontsize=8, ha="center",
                arrowprops={"arrowstyle": "-", "color": MUTED, "lw": 0.8})
    ax = fig.add_subplot(g[0, 1])
    ax.imshow(np.clip(cube.rgb.transpose("lat", "lon", "band").values * 5, 0, 1))
    ax.contour(grass.values, [0.5], colors="#e34948", linewidths=0.8)
    ax.plot(63.5, 63.5, "+", color="white", ms=8, mew=1.5)
    ax.set(xticks=[], yticks=[])
    ax.set_title("b) Grassland (red), tower", loc="left", fontsize=10)
    ax = fig.add_subplot(g[1, 1])
    bars = ax.bar(["0–25", "25–50", "50–75", "75–100"], a["rmse"], color=FORECAST, width=0.7)
    ax.bar_label(bars, fmt="%.1f", color=INK, fontsize=8)
    ax.tick_params(axis="x", labelsize=7)
    ax.set(ylabel="RMSE of GPP", xlabel="Days ahead", ylim=(0, 10))
    ax.set_title("c) Forecast error", loc="left", fontsize=10)
    fig.savefig(HERE / "fig10_carbon.png", dpi=200)


if __name__ == "__main__":
    main()
