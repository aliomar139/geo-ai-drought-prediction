"""Drought check on the OOD-t test set (an extension: the paper does not run it).

OOD-t has the same 238 locations in 2021 and 2022, each with four 100-day target periods (MAM, MJJ, JAS, SON).
The 2022 Sentinel-2 data carry ESA's processing-baseline offset (see ../runpod/fix_offset_2022.py), so 2022
greenness is read with the offset removed, and 2022 scores come from runs on the corrected cubes.

Part 1, weather and greenness at the test sites. For each cube: total rainfall and mean daily maximum temperature
(E-OBS) over the target period, and mean observed cropland NDVI (cloud mask and NDVI as in the authors' eval.py).
Part 2, what the weather input is worth. Contextformer-6M with and without weather, three seeds each, scored with
the authors' eval.py. Per location, season and land cover: R², RMSE and signed bias (observed minus predicted
mean NDVI), averaged over the seeds and compared by target season and year.
Part 3, the same location and season in both years (cropland): how the change in rainfall from 2021 to 2022
relates to the change in each model's bias and in observed greenness.

Usage: python drought_cropland.py DATA_DIR SCORES_DIR FIX_SCORES_DIR OUT_DIR
       python drought_cropland.py --plot OUT_DIR   (figure only, from the CSV files in OUT_DIR)
  DATA_DIR        the published ood-t_chopped folder (one subfolder per target season, e.g. JAS22)
  SCORES_DIR      holds contextformer_contextformer6M_seed{42,97,27}/ood-t_chopped and
                  contextformer_noweather_seed{42,97,27}/ood-t_chopped (score.py output, published cubes)
  FIX_SCORES_DIR  the same six runs on the offset-corrected 2022 cubes (../runpod/fix22.sh output)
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
RUNS = {"w": "contextformer_contextformer6M_seed{}", "nw": "contextformer_noweather_seed{}"}
SEEDS = (42, 97, 27)
CONTEXT_DAYS = 50  # 150 daily steps: 50 context days, then the 100-day target period
MIN_DAYS = 95  # days with E-OBS values needed in the target period
MIN_CROP_OBS = 1000  # clear cropland pixel observations needed for a cube's mean NDVI
OFFSET, OFFSET_START = 0.1, np.datetime64("2022-01-25")
INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"
BLUE, ORANGE = "#257de0", "#f47230"


def cube_stats(path):
    """Target-period weather and observed cropland NDVI of one test cube."""
    ds = xr.open_dataset(path)
    target = slice(CONTEXT_DAYS, None)
    rain, tmax = ds.eobs_rr.isel(time=target), ds.eobs_tx.isel(time=target)
    # same mask and NDVI as compute_metrics in eval.py
    mask = (ds.s2_dlmask < 1) & ds.s2_SCL.isin([1, 2, 4, 5, 6, 7])
    shift = xr.DataArray(np.where(ds.time.values >= OFFSET_START, OFFSET, 0.0), dims="time", coords={"time": ds.time})
    crop = ds.esawc_lc == 40
    out = {"id": path.stem, "season": path.parent.name,
           "lat": round(float(ds.lat.mean()), 4), "lon": round(float(ds.lon.mean()), 4),
           # E-OBS has no values at some coastal sites: count those as missing, not as 0 mm
           "rain_days": int(rain.count()), "tmax_days": int(tmax.count()),
           "rain_mm": float(rain.sum()) if int(rain.count()) >= MIN_DAYS else np.nan,
           "tmax_c": float(tmax.mean()) if int(tmax.count()) >= MIN_DAYS else np.nan,
           "crop_share": float(crop.mean())}
    for label, s in (("ndvi_crop_raw", 0.0), ("ndvi_crop", shift)):
        nir, red = ds.s2_B8A - s, ds.s2_B04 - s
        ndvi = ((nir - red) / (nir + red + 1e-8)).where(mask == 1).clip(-1, 1).isel(time=target).where(crop)
        out[label] = float(ndvi.mean()) if int(ndvi.count()) >= MIN_CROP_OBS else np.nan
    ds.close()
    return out


def year_of(season):
    return 2000 + int(season[3:5])


def load_scores(roots, pattern):
    """Per (season, id, landcover): R², RMSE, NSE, signed bias and pixel count, mean over the three seeds.
    roots maps a year to the folder its season files come from."""
    per_seed = []
    for seed in SEEDS:
        files = [f for year, root in roots.items()
                 for f in sorted((root / pattern.format(seed) / "ood-t_chopped").glob(f"scores_en21x_*{year % 100}.parquet"))]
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


def pair_models(roots):
    m = {k: load_scores(roots, p) for k, p in RUNS.items()}
    both = m["w"].join(m["nw"].drop(columns="pixels"), lsuffix="_w", rsuffix="_nw", how="inner").reset_index()
    both["season_code"], both["year"] = both.season.str[:3], both.season.map(year_of)
    both["gain_R2"] = both.R2_w - both.R2_nw
    both["gain_rmse"] = both.rmse_nw - both.rmse_w
    both["gain_abs_bias"] = both.bias_nw.abs() - both.bias_w.abs()
    return both


def overall_R2(both, s):
    """The authors' aggregation: pixels pooled per (location, land cover), then mean per land cover, then over covers."""
    w = both.assign(x=both[f"R2_{s}"] * both.pixels)
    g = w.groupby(["id", "landcover"])[["x", "pixels"]].sum()
    return float((g.x / g.pixels).groupby(level=1).mean().mean())


def gain_table(both, cubes):
    rows = []
    for (lc, code, year), g in both.groupby(["landcover", "season_code", "year"]):
        p = wilcoxon(g.gain_rmse)[1] if len(g) >= 10 and (g.gain_rmse != 0).any() else np.nan
        rows.append({"cubes": cubes, "landcover": COVER[lc], "season": code, "year": year, "locations": len(g),
                     "R2_w": g.R2_w.mean(), "R2_nw": g.R2_nw.mean(), "rmse_w": g.rmse_w.mean(),
                     "rmse_nw": g.rmse_nw.mean(), "bias_w": g.bias_w.mean(), "bias_nw": g.bias_nw.mean(),
                     "gain_R2_mean": g.gain_R2.mean(), "gain_rmse_mean": g.gain_rmse.mean(),
                     "share_weather_better_rmse": (g.gain_rmse > 0).mean(), "p_wilcoxon_rmse": p})
    t = pd.DataFrame(rows)
    t["season"] = pd.Categorical(t.season, SEASONS, ordered=True)
    return t.sort_values(["landcover", "season", "year"])


def main(data_dir, scores_dir, fix_dir, out):
    out.mkdir(parents=True, exist_ok=True)
    pd.set_option("display.width", 250)

    # Part 1
    cubes = sorted(data_dir.glob("*/*.nc"))
    with ProcessPoolExecutor(max_workers=8) as pool:
        wx = pd.DataFrame(list(pool.map(cube_stats, cubes, chunksize=8)))
    wx["season_code"], wx["year"] = wx.season.str[:3], wx.season.map(year_of)
    wx.to_csv(out / "drought_sites.csv", index=False, float_format="%.4f")
    site = (wx.groupby(["season_code", "year"])
              .agg(cubes=("id", "size"), cubes_with_weather=("rain_mm", "count"), rain_mm_median=("rain_mm", "median"),
                   tmax_c_mean=("tmax_c", "mean"), cubes_with_cropland=("ndvi_crop", "count"),
                   ndvi_crop_mean=("ndvi_crop", "mean"), ndvi_crop_raw_mean=("ndvi_crop_raw", "mean"))
              .reindex(pd.MultiIndex.from_product([SEASONS, [2021, 2022]], names=["season", "year"])))
    site.to_csv(out / "drought_sites_summary.csv", float_format="%.4f")
    print("Part 1, target period, all test cubes\n", site.round(3).to_string())

    # Part 2
    published = pair_models({2021: scores_dir, 2022: scores_dir})
    corrected = pair_models({2021: scores_dir, 2022: fix_dir})
    for name, both in (("published", published), ("2022 offset removed", corrected)):
        print(f"overall R2, {name} cubes: with weather {overall_R2(both, 'w'):.4f}, without {overall_R2(both, 'nw'):.4f}")
    corrected.to_csv(out / "drought_locations.csv", index=False, float_format="%.4f")
    gain = pd.concat([gain_table(corrected, "2022 offset removed"),
                      gain_table(published[published.year == 2022], "published")])
    gain.to_csv(out / "drought_weather_gain.csv", index=False, float_format="%.4f")
    print("\nPart 2\n", gain.round(3).to_string(index=False))

    # Part 3: same location and season in both years, cropland, 2022 from the corrected runs
    crop = corrected[corrected.landcover == 40].merge(
        wx[["id", "season", "rain_mm", "tmax_c", "ndvi_crop"]], on=["id", "season"], how="inner")
    cols = ["rain_mm", "tmax_c", "ndvi_crop", "bias_w", "bias_nw", "rmse_w", "rmse_nw", "R2_w", "R2_nw"]
    piv = crop.pivot_table(index=["id", "season_code"], columns="year", values=cols).dropna()
    d = pd.DataFrame({f"d_{k}": piv[(k, 2022)] - piv[(k, 2021)] for k in cols}).reset_index()
    d.to_csv(out / "drought_paired_2022_minus_2021.csv", index=False, float_format="%.4f")
    rows = []
    for code, g in [("all", d)] + [(s, d[d.season_code == s]) for s in SEASONS]:
        if len(g) < 8:
            continue
        r = {"season": code, "pairs": len(g), "drier_in_2022": (g.d_rain_mm < 0).mean(),
             "d_rain_mm_median": g.d_rain_mm.median(), "d_tmax_c_mean": g.d_tmax_c.mean(),
             "d_ndvi_crop_mean": g.d_ndvi_crop.mean(), "d_bias_nw_mean": g.d_bias_nw.mean(),
             "d_bias_w_mean": g.d_bias_w.mean()}
        for k in ("ndvi_crop", "bias_nw", "bias_w"):
            rho, p = spearmanr(g.d_rain_mm, g[f"d_{k}"])
            r[f"rho_rain_{k}"], r[f"p_rain_{k}"] = rho, p
        rows.append(r)
    pair = pd.DataFrame(rows)
    pair.to_csv(out / "drought_paired_summary.csv", index=False, float_format="%.4f")
    print("\nPart 3, cropland, same location and season, 2022 minus 2021\n", pair.round(3).to_string(index=False))

    plot(out)


def plot(out):
    """Rainfall per season and year, then cropland R² and bias with and without weather (2022 offset removed).
    Reads only the CSV files written by main(), so it can be rerun without the cubes: --plot OUT_DIR."""
    wx = pd.read_csv(out / "drought_sites.csv")
    gain = pd.read_csv(out / "drought_weather_gain.csv")
    plt.rcParams.update({"font.size": 9.5, "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED,
                         "ytick.color": MUTED, "axes.edgecolor": GRID})
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.1))
    ax = axes[0]
    for k, (year, color) in enumerate([(2021, BLUE), (2022, ORANGE)]):
        vals = [wx[(wx.season_code == s) & (wx.year == year)].rain_mm.dropna().values for s in SEASONS]
        ax.boxplot(vals, positions=np.arange(4) + (k - .5) * .36, widths=.3, patch_artist=True, whis=(5, 95),
                   showfliers=False, boxprops={"facecolor": color, "edgecolor": "none"},
                   medianprops={"color": INK, "lw": 1.5}, whiskerprops={"color": color, "lw": 1.5},
                   capprops={"visible": False})
    ax.set(xticks=range(4), xticklabels=SEASONS, ylabel="Rainfall in the 100-day target period (mm)",
           title="Rainfall at the 238 test locations")
    cg = gain[(gain.cubes == "2022 offset removed") & (gain.landcover == "Cropland")]
    handles = []
    for ax, (col, label, title) in zip(axes[1:], [("R2", "R² per location (mean)", "Cropland R²"),
                                                  ("bias", "Bias, observed minus predicted NDVI", "Cropland bias")]):
        handles = []
        for k, (year, color) in enumerate([(2021, BLUE), (2022, ORANGE)]):
            g = cg[cg.year == year].set_index("season").reindex(SEASONS)
            x = np.arange(4) + (k - .5) * .24
            ax.vlines(x, g[f"{col}_w"], g[f"{col}_nw"], color=color, lw=1.2, zorder=2)
            handles.append(ax.scatter(x, g[f"{col}_w"], color=color, s=30, zorder=3, label=f"{year}, with weather"))
            handles.append(ax.scatter(x, g[f"{col}_nw"], facecolor="white", edgecolor=color, s=30, zorder=3,
                                      label=f"{year}, without weather"))
        ax.set(xticks=range(4), xticklabels=SEASONS, ylabel=label, title=title)
        if col == "bias":
            ax.axhline(0, color=MUTED, lw=.8)
    for ax in axes:
        ax.grid(axis="y", color=GRID, lw=.8)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_xlabel("Target season")
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, fontsize=8.5)
    fig.tight_layout(rect=(0, .07, 1, 1))
    fig.savefig(out / "drought_cropland.png", dpi=200)


if __name__ == "__main__":
    if sys.argv[1] == "--plot":
        plot(Path(sys.argv[2]))
    else:
        main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]))
