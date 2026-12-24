"""Drought check on the OOD-t test set (an extension: the paper does not run it).

Part 1, the weather and greenness at the test sites. For each minicube: total rainfall, mean daily maximum
temperature and mean observed cropland NDVI over the 100-day target period. NDVI and the cloud mask are computed
as in the authors' eval.py.
Part 2, what the weather input is worth. Contextformer-6M with and without weather, three seeds each, scored with
the authors' eval.py. Per minicube and land cover: R², RMSE and the signed bias (observed minus predicted mean
NDVI), averaged over the seeds, then compared by target season and year.
Part 3, the same location in both years. For each location and season, how the change in rainfall from 2021 to
2022 relates to the change in the bias of each model.

Usage: python drought_cropland.py DATA_DIR SCORES_DIR OUT_DIR
  DATA_DIR    the ood-t_chopped folder: one subfolder per target season (e.g. JAS22) with the test cubes
  SCORES_DIR  holds contextformer_contextformer6M_seed{42,97,27}/ood-t_chopped and
              contextformer_noweather_seed{42,97,27}/ood-t_chopped (scores_en21x_*.parquet from score.py)
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xarray as xr
from scipy.stats import spearmanr, wilcoxon

SEASONS = ["MAM", "MJJ", "JAS", "SON"]
COVER = {40: "Cropland", 30: "Grassland", 10: "Forest", 20: "Shrubland"}
RUNS = {"weather": "contextformer_contextformer6M_seed{}", "no weather": "contextformer_noweather_seed{}"}
SEEDS = (42, 97, 27)
CONTEXT_DAYS = 50  # 150 daily steps: 50 context days, then the 100-day target period
MIN_DAYS = 95  # days with E-OBS values needed in the target period
MIN_CROP_OBS = 1000  # clear cropland pixel observations needed for a cube's mean NDVI
INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"
BLUE, ORANGE = "#257de0", "#f47230"


def cube_stats(path):
    """Target-period weather and observed cropland NDVI of one test cube."""
    ds = xr.open_dataset(path)
    target = slice(CONTEXT_DAYS, None)
    space = [d for d in ("lat", "lon") if d in ds.eobs_rr.dims]
    rain = ds.eobs_rr.isel(time=target)
    tmax = ds.eobs_tx.isel(time=target)
    if space:
        rain, tmax = rain.mean(space), tmax.mean(space)
    # same mask and NDVI as compute_metrics in eval.py
    mask = (ds.s2_dlmask < 1) & ds.s2_SCL.isin([1, 2, 4, 5, 6, 7])
    ndvi = ((ds.s2_B8A - ds.s2_B04) / (ds.s2_B8A + ds.s2_B04 + 1e-8)).where(mask == 1).clip(-1, 1)
    crop = ds.esawc_lc == 40
    ndvi_crop = ndvi.isel(time=target).where(crop)
    out = {
        "file": path.stem, "season_year": path.parent.name,
        "lat": round(float(ds.lat.mean()), 4), "lon": round(float(ds.lon.mean()), 4),
        # E-OBS has no values at some coastal sites: count those as missing, not as 0 mm
        "n_days": int(ds.sizes["time"]), "rain_days": int(rain.count()), "tmax_days": int(tmax.count()),
        "rain_mm": float(rain.sum()) if int(rain.count()) >= MIN_DAYS else np.nan,
        "tmax_c": float(tmax.mean()) if int(tmax.count()) >= MIN_DAYS else np.nan,
        "crop_share": float(crop.mean()),
        "ndvi_crop_obs": float(ndvi_crop.mean()) if int(ndvi_crop.count()) >= MIN_CROP_OBS else np.nan,
        "crop_clear_obs": int(ndvi_crop.count()),
    }
    ds.close()
    return out


def split_season(s):
    return s[:3], 2000 + int(s[3:5])


def load_scores(scores_dir, pattern):
    """Per (season_year, id, landcover): R², RMSE, NSE and signed bias, mean over the three seeds."""
    per_seed = []
    for seed in SEEDS:
        files = sorted((scores_dir / pattern.format(seed) / "ood-t_chopped").glob("scores_en21x_*.parquet"))
        assert len(files) == 8, f"{pattern.format(seed)}: {len(files)} season files"
        d = pd.concat([pd.read_parquet(f, columns=["id", "season", "landcover", "r", "rmse", "bias", "nnse"])
                       for f in files])
        d = d[d.landcover.isin(COVER)]
        d["R2"] = d.r ** 2
        g = d.groupby(["season", "id", "landcover"]).agg(R2=("R2", "mean"), rmse=("rmse", "mean"),
                                                          bias=("bias", "mean"), nnse=("nnse", "mean"),
                                                          pixels=("r", "size"))
        g["nse"] = 2 - 1 / g.nnse
        per_seed.append(g.drop(columns="nnse"))
    return pd.concat(per_seed).groupby(level=[0, 1, 2]).mean()


def main(data_dir, scores_dir, out):
    out.mkdir(parents=True, exist_ok=True)

    # Part 1
    cubes = sorted(data_dir.glob("*/*.nc"))
    with ProcessPoolExecutor(max_workers=8) as pool:
        wx = pd.DataFrame(list(pool.map(cube_stats, cubes, chunksize=8)))
    wx[["season", "year"]] = wx.season_year.apply(lambda s: pd.Series(split_season(s)))
    wx.to_csv(out / "drought_sites.csv", index=False)
    site = (wx.groupby(["season", "year"])
              .agg(cubes=("file", "size"), with_weather=("rain_mm", "count"), rain_mm_median=("rain_mm", "median"),
                   tmax_c_mean=("tmax_c", "mean"),
                   ndvi_crop_obs_mean=("ndvi_crop_obs", "mean"))
              .reindex(pd.MultiIndex.from_product([SEASONS, [2021, 2022]], names=["season", "year"])))
    print("Part 1, all test cubes, target period\n", site.round(3).to_string())

    # Part 2
    m = {k: load_scores(scores_dir, p) for k, p in RUNS.items()}
    both = m["weather"].join(m["no weather"], lsuffix="_w", rsuffix="_nw", how="inner").reset_index()
    both[["season_code", "year"]] = both.season.apply(lambda s: pd.Series(split_season(s)))
    for k in ("R2", "nse"):
        both[f"gain_{k}"] = both[f"{k}_w"] - both[f"{k}_nw"]
    both["gain_rmse"] = both.rmse_nw - both.rmse_w
    both["gain_abs_bias"] = both.bias_nw.abs() - both.bias_w.abs()
    both.to_csv(out / "drought_locations.csv", index=False)

    # sanity check against the overall scores: mean per location, then per land cover, then over land covers
    overall = {k: both.groupby(["id", "landcover"])[f"R2_{s}"].mean().groupby(level=1).mean().mean()
               for k, s in (("weather", "w"), ("no weather", "nw"))}
    print("overall R2 (paper 0.62 with weather):", {k: round(v, 3) for k, v in overall.items()})

    rows = []
    for (lc, code, year), g in both.groupby(["landcover", "season_code", "year"]):
        p = wilcoxon(g.gain_rmse)[1] if len(g) >= 10 and (g.gain_rmse != 0).any() else np.nan
        rows.append({"landcover": COVER[lc], "season": code, "year": year, "locations": len(g),
                     "R2_w": g.R2_w.mean(), "R2_nw": g.R2_nw.mean(),
                     "rmse_w": g.rmse_w.mean(), "rmse_nw": g.rmse_nw.mean(),
                     "bias_w": g.bias_w.mean(), "bias_nw": g.bias_nw.mean(),
                     "gain_rmse_mean": g.gain_rmse.mean(), "gain_rmse_median": g.gain_rmse.median(),
                     "share_weather_better_rmse": (g.gain_rmse > 0).mean(), "p_wilcoxon_rmse": p})
    gain = pd.DataFrame(rows)
    gain["season"] = pd.Categorical(gain.season, SEASONS, ordered=True)
    gain = gain.sort_values(["landcover", "season", "year"])
    gain.to_csv(out / "drought_weather_gain.csv", index=False, float_format="%.4f")
    print("\nPart 2\n", gain.round(3).to_string(index=False))

    # Part 3: same location and season in both years (cropland only)
    crop = both[both.landcover == 40].copy()
    loc = wx.set_index("file")[["lat", "lon", "rain_mm", "tmax_c", "ndvi_crop_obs"]]
    crop = crop.join(loc, on="id", how="inner")
    crop["place"] = crop.lat.round(3).astype(str) + "," + crop.lon.round(3).astype(str)
    piv = crop.pivot_table(index=["place", "season_code"], columns="year",
                           values=["rain_mm", "tmax_c", "ndvi_crop_obs", "bias_w", "bias_nw", "rmse_w", "rmse_nw"])
    piv = piv.dropna()
    d = pd.DataFrame({k: piv[(k, 2022)] - piv[(k, 2021)] for k in
                      ["rain_mm", "tmax_c", "ndvi_crop_obs", "bias_w", "bias_nw", "rmse_w", "rmse_nw"]})
    d.columns = ["d_" + c for c in d.columns]
    d = d.reset_index()
    d.to_csv(out / "drought_paired_2022_minus_2021.csv", index=False, float_format="%.4f")
    rows = []
    for code, g in [("all", d)] + [(s, d[d.season_code == s]) for s in SEASONS]:
        if len(g) < 8:
            continue
        r = {"season": code, "pairs": len(g), "d_rain_median": g.d_rain_mm.median(),
             "d_tmax_mean": g.d_tmax_c.mean(), "d_ndvi_obs_mean": g.d_ndvi_crop_obs.mean()}
        for k in ("bias_nw", "bias_w", "ndvi_crop_obs"):
            rho, p = spearmanr(g.d_rain_mm, g[f"d_{k}"])
            r[f"rho_rain_{k}"], r[f"p_rain_{k}"] = rho, p
        rows.append(r)
    pair = pd.DataFrame(rows)
    pair.to_csv(out / "drought_paired_summary.csv", index=False, float_format="%.4f")
    print("\nPart 3, cropland, same place 2022 minus 2021\n", pair.round(3).to_string(index=False))

    # figure
    plt.rcParams.update({"font.size": 9.5, "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED,
                         "ytick.color": MUTED, "axes.edgecolor": GRID})
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.6))
    ax = axes[0]
    for k, (year, color) in enumerate([(2021, BLUE), (2022, ORANGE)]):
        vals = [wx[(wx.season == s) & (wx.year == year)].rain_mm.dropna().values for s in SEASONS]
        ax.boxplot(vals, positions=np.arange(4) + (k - .5) * .36, widths=.3, patch_artist=True, whis=(5, 95),
                   showfliers=False, boxprops={"facecolor": color, "edgecolor": "none"},
                   medianprops={"color": INK, "lw": 1.5}, whiskerprops={"color": color, "lw": 1.5},
                   capprops={"visible": False})
    ax.set(xticks=range(4), xticklabels=SEASONS, ylabel="Rainfall in target period (mm)",
           title="Rainfall at the test sites")
    cg = gain[gain.landcover == "Cropland"]
    for ax, (col, label, title) in zip(axes[1:], [("bias", "Bias, observed minus predicted NDVI", "Cropland bias"),
                                                  ("rmse", "RMSE", "Cropland RMSE")]):
        for k, (year, color) in enumerate([(2021, BLUE), (2022, ORANGE)]):
            g = cg[cg.year == year].set_index("season").reindex(SEASONS)
            x = np.arange(4) + (k - .5) * .2
            ax.scatter(x, g[f"{col}_w"], color=color, s=28, zorder=3, label=f"{year}, with weather")
            ax.scatter(x, g[f"{col}_nw"], facecolor="white", edgecolor=color, s=28, zorder=3,
                       label=f"{year}, without weather")
            ax.vlines(x, g[f"{col}_w"], g[f"{col}_nw"], color=color, lw=1.2, zorder=2)
        ax.set(xticks=range(4), xticklabels=SEASONS, ylabel=label, title=title)
        if col == "bias":
            ax.axhline(0, color=MUTED, lw=.8)
    axes[2].legend(frameon=False, fontsize=8)
    for ax in axes:
        ax.grid(axis="y", color=GRID, lw=.8)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_xlabel("Target season")
    fig.tight_layout()
    fig.savefig(out / "drought_cropland.png", dpi=200)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
