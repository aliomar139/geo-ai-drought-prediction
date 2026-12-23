"""A7 on Modal: Kalman filter, LightGBM and Prophet (Table 2) on a fixed random sample of the scored OOD-t pixels.

The paper averages per location and land cover first, so the sample takes up to 20 scored forecasts (one pixel in one
season) from each of those 729 groups. Every group keeps its weight and only the noise inside a group grows.
Needs `pip install "modal<1.7"` and the A6 scores in the volume "greenearthnet-a6". Run from the repo root, in this order:
  modal run          03_reproduction/modal/a7_local_models.py --mode weather          # E-OBS at the 238 locations
  modal run --detach 03_reproduction/modal/a7_local_models.py --mode run --limit 2    # pilot
  modal run --detach 03_reproduction/modal/a7_local_models.py --mode run              # the rest
  modal run          03_reproduction/modal/a7_local_models.py --mode collect          # scores to a local file
"""
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("MODAL_IMAGE_BUILDER_VERSION", "2025.06")
import modal

sys.path.insert(0, str(Path(__file__).parent))
from a6_climatology import RAW, _fetch, _setup, image as cube_image
from a6_speed_test import cpu_now

IN, OUT = "/a6", "/out"
PER_GROUP, SEED, MODELS = 20, 0, ("kalman", "lgbm", "prophet")
WEATHER = ["hu", "pp", "qq", "rr", "tg", "tn", "tx"]
EOBS = "https://knmi-ecad-assets-prd.s3.amazonaws.com/ensembles/data/Grid_0.1deg_reg_ensemble"
VERSIONS = ("2011-2022_v26.0e", "2011-2022_v27.0e")
RATE = 1.3 * 0.0000131, 1.3 * 0.00000222  # $ per core-second and GiB-second; 1.3 = real bill against list price in A6

here = {"a6_speed_test.py": "modal", "a6_climatology.py": "modal"}
cubes = cube_image.add_local_file("03_reproduction/modal/a6_climatology.py", "/root/a6_climatology.py")
darts = (
    modal.Image.debian_slim(python_version="3.10").apt_install("libgomp1")
    .run_commands(
        "pip install -q uv",
        "uv pip install -q --system u8darts==0.24.0 lightgbm==3.3.5 prophet==1.1.2 cmdstanpy==1.1.0 holidays==0.24 nfoursid==1.0.1 statsforecast==1.5.0 "
        "scikit-learn==1.2.2 numpy==1.23.5 pandas==1.5.3 scipy==1.10.1 xarray==2023.5.0 netCDF4==1.6.4 pyarrow==12.0.1 statsmodels==0.14.0 "
        "'dask[array,dataframe]==2023.5.0' matplotlib==3.7.1 setuptools==69.5.1",
        "mkdir -p /root/authors && cd /root/authors && python -c \"import urllib.request as u; "
        f"[u.urlretrieve('{RAW}/' + a, b) for a, b in [('eval.py', 'eval.py'), ('model_pixelwise/predict_kalman_xgb_prophet.py', 'local_models.py')]]\"",
        "cd /root/authors && python -c 'import local_models, eval'",
        # Prophet only shows a wrong cmdstanpy version when it is used
        "python -c \"import pandas as pd, prophet; prophet.Prophet().fit(pd.DataFrame({'ds': pd.date_range('2020', periods=50), 'y': range(50)}))\"",
    )
    .env({"PYTHONPATH": "/root/authors", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "NUMBA_NUM_THREADS": "1"})
)
for f, d in here.items():
    darts = darts.add_local_file(f"03_reproduction/{d}/{f}", f"/root/{f}")
app = modal.App("greenearthnet-a7-local-models")
a6 = modal.Volume.from_name("greenearthnet-a6", version=2)
vol = modal.Volume.from_name("greenearthnet-a7", create_if_missing=True, version=2)


def _places():
    files = json.loads(Path(f"{IN}/files.json").read_text())
    out = {}
    for f in sorted(files):
        if f.startswith("ood-t_chopped/"):
            out.setdefault(f.split("/")[-1], []).append(f)
    assert len(out) == 238 and all(len(v) == 8 for v in out.values())
    return out


@app.function(image=cubes, cpu=1.0, memory=4 * 1024, timeout=3600, max_containers=14)
def weather_at(var, version, points):
    """Daily E-OBS series of the grid cell nearest to each location."""
    import urllib.request
    import numpy as np, xarray as xr
    path = f"/tmp/{var}.nc"
    urllib.request.urlretrieve(f"{EOBS}/{var}_ens_mean_0.1deg_reg_{version}.nc", path)
    with xr.open_dataset(path, cache=False) as ds:
        da = ds[var].sel(time=slice("2016-12-01", None))
        la = [int(np.abs(ds.latitude.values - p[0]).argmin()) for p in points]
        lo = [int(np.abs(ds.longitude.values - p[1]).argmin()) for p in points]
        blocks = []
        for a in range(0, da.time.size, 200):  # compressed by day: read whole days once
            blocks.append(da.isel(time=slice(a, a + 200)).values[:, la, lo].astype("float32"))
        return {"time": da.time.values.astype("datetime64[D]").astype(str).tolist(), "values": np.concatenate(blocks)}


@app.function(image=cubes, cpu=1.0, memory=4 * 1024, timeout=3600, volumes={IN: a6, OUT: vol})
def weather():
    """Extract both versions, and compare them with the eobs_* series inside published cubes of 24 locations."""
    from concurrent.futures import ThreadPoolExecutor
    import numpy as np, pandas as pd, xarray as xr
    places = _places()
    names = list(places)
    def first(n, k=0):
        with xr.open_dataset(_fetch(places[n][k], "/tmp/t")) as t:
            t = t[[f"eobs_{v}" for v in WEATHER] + ["lat", "lon"]].load()
        return t
    with ThreadPoolExecutor(8) as ex:
        cubes_ = dict(zip(names, ex.map(first, names)))
        more = [(n, k) for n in names[::10] for k in range(1, 8)]
        extra = list(ex.map(lambda a: (a[0], first(*a)), more))
    grid = [(float(c.latitude_eobs), float(c.longitude_eobs)) for c in cubes_.values()]
    centre = [(float(c.lat.mean()), float(c.lon.mean())) for c in cubes_.values()]
    print("published grid point against cube centre, largest distance", np.abs(np.array(grid) - centre).max(0), grid[:4], centre[:4], flush=True)
    jobs = [(v, s) for s in VERSIONS for v in WEATHER]
    report = []
    data = {}
    for (v, s), r in zip(jobs, weather_at.starmap([(v, s, centre) for v, s in jobs])):
        df = pd.DataFrame(r["values"], index=pd.DatetimeIndex(r["time"]), columns=names)
        data[v, s] = df
        a, b = [], []
        for n, c in [*cubes_.items(), *extra]:
            pub = c[f"eobs_{v}"].to_series()
            both = pd.concat([pub.rename("p"), df[n].rename("m")], axis=1, join="inner")
            both["y"] = both.index.year
            a.append(both)
        x = pd.concat(a)
        for y, g in x.groupby("y"):
            h = g.dropna()
            report.append({"var": v, "version": s, "year": int(y), "last_day": str(df.index[-1])[:10], "days": len(g), "published_missing": int(g.p.isna().sum()),
                           "mine_missing": int(g.m.isna().sum()), "integer": round(float((h.p == h.p.round()).mean()), 3),
                           "mean_abs_diff": round(float((h.p - h.m).abs().mean()), 3), "equal_rounded": round(float((h.p == h.m.round()).mean()), 3),
                           "equal_floor": round(float((h.p == np.trunc(h.m)).mean()), 3), "corr": round(float(h.p.corr(h.m)), 4)})
    for (v, s), df in data.items():
        df.to_parquet(f"{OUT}/eobs_{v}_{s}.parquet")
    vol.commit()
    return report


@app.function(image=cubes, cpu=1.0, memory=6 * 1024, timeout=5400, max_containers=24, volumes={IN: a6, OUT: vol})
def pixels(name, files):
    """Rebuild the 2017-2022 cube (settings of A6) and keep the time series of the sampled pixels."""
    import shutil, time, zlib
    from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
    from multiprocessing import get_context
    import numpy as np, pandas as pd, xarray as xr
    import rebuild_lib as rl
    stem = name[:-3]
    dst = Path(f"{OUT}/pixels/{stem}.nc")
    if dst.exists():
        return {"cube": stem, "ok": True, "usd": 0.0}
    t0, c0 = time.time(), cpu_now()
    tmp = Path("/tmp") / stem
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    s = pd.read_parquet(f"{IN}/published_settings/places/{stem}.parquet")
    s = s[(s.model == "climatology") & (s.split == "ood-t_chopped")].sort_values(["landcover", "season", "lat", "lon"])
    if len(s) == 0:
        return {"cube": stem, "ok": True, "usd": 0.0, "note": "no scored pixels"}
    s = pd.concat(g.sample(min(PER_GROUP, len(g)), random_state=(SEED + zlib.crc32(f"{stem}/{int(k)}".encode())) % 2**32) for k, g in s.groupby("landcover"))
    with ThreadPoolExecutor(4) as ex:
        paths = [Path(p) for p in ex.map(lambda f: _fetch(f, str(tmp / "targets")), files)]
    targ = xr.open_dataset(paths[0]).load()
    start, _ = rl.five_daily_start(targ, "2017-01-01")
    gaps = tmp / "gaps.tsv"
    with ProcessPoolExecutor(3, mp_context=get_context("spawn"), initializer=_setup, initargs=(str(gaps), True)) as ex:
        mc, _, gerr, _ = rl.build(targ, start, "2022-12-31", mapper=ex.map)
    assert gerr < 1e-7, gerr
    iy = [int(np.abs(targ.lat.values - v).argmin()) for v in s.lat]
    ix = [int(np.abs(targ.lon.values - v).argmin()) for v in s.lon]
    at = dict(lat=xr.DataArray(iy, dims="p"), lon=xr.DataArray(ix, dims="p"))
    assert np.allclose(targ.lat.values[iy], s.lat, atol=1e-7) and np.allclose(targ.lon.values[ix], s.lon, atol=1e-7)
    avail = np.isfinite(mc.s2_B8A).any(("lat", "lon")).astype("float32")
    px = mc.isel(at).load()
    px["s2_avail"] = avail
    for v in ["nasa_dem", "alos_dem", "cop_dem", "esawc_lc", "geom_cls"]:
        px[v] = ("p", np.asarray(targ[v].isel(at)).astype("float32"))
    px["season"] = ("p", s.season.values.astype(str))
    # weather as published, over the days covered by the 8 cubes of this location
    for v in WEATHER:
        px[f"pub_{v}"], px["pub_day"] = xr.zeros_like(avail) * np.nan, xr.zeros_like(avail)
    for p in paths:
        with xr.open_dataset(p) as t:
            k = px.indexes["time"].get_indexer(pd.DatetimeIndex(t.time.values))
            assert (k >= 0).all()
            px["pub_day"].values[k] = 1
            for v in WEATHER:
                px[f"pub_{v}"].values[k] = t[f"eobs_{v}"].values
    # published values of the season that is forecast, on its own 150 days
    by = {p.parent.name: p for p in paths}
    keep = ["s2_B04", "s2_B8A", "s2_SCL", "s2_dlmask"]
    arr = {v: np.full((len(s), 150), np.nan, "float32") for v in keep}
    first_day = np.empty(len(s), "datetime64[ns]")
    for season in s.season.unique():
        k = np.flatnonzero(s.season.values == season)
        with xr.open_dataset(by[season]) as t:
            sub = t[keep].isel(lat=xr.DataArray(np.array(iy)[k], dims="p"), lon=xr.DataArray(np.array(ix)[k], dims="p")).load()
            assert t.time.size == 150
            first_day[k] = t.time.values[0]
        for v in keep:
            arr[v][k] = sub[v].transpose("p", "time").values
    for v in keep:
        px[f"targ_{v}"] = (("p", "day"), arr[v])
    px["targ_start"] = ("p", first_day)
    for c in ["nnse", "r", "rmse", "bias"]:
        px[f"clim_{c}"] = ("p", s[c].values.astype("float64"))
    px = px.drop_vars([c for c in px.coords if c not in ("time", "lat", "lon")])
    dst.parent.mkdir(parents=True, exist_ok=True)
    px.to_netcdf(tmp / "px.nc")
    shutil.copy(tmp / "px.nc", dst)
    vol.commit()
    shutil.rmtree(tmp, ignore_errors=True)
    wall, cpu = time.time() - t0, cpu_now() - c0
    return {"cube": stem, "ok": True, "forecasts": len(s), "wall_min": round(wall / 60, 1), "gaps": gaps.exists() and "GAP" in gaps.read_text(),
            "usd": round(max(wall, cpu) * RATE[0] + 6 * wall * RATE[1], 4)}


def _forecast(args):
    """One pixel and season, with the authors' own functions, on everything before the forecast period."""
    import time
    import numpy as np, pandas as pd
    import local_models
    df, targ_time, models = args
    out = {"error": {}, "sec": {}}
    for m in models:
        t0 = time.time()
        try:
            np.random.seed(SEED)
            r = local_models.predict_one_pixel(df, targ_time, use_lgbm=m == "lgbm", use_kalman=m == "kalman", use_prophet=m == "prophet")
            out[m] = np.asarray(r[m], "float64")
            assert out[m].shape == (20,), out[m].shape
        except Exception as e:
            out[m], out["error"][m] = None, f"{type(e).__name__}: {str(e)[:200]}"
        out["sec"][m] = time.time() - t0
    return out


@app.function(image=darts, cpu=4.0, memory=6 * 1024, timeout=7200, max_containers=24, volumes={OUT: vol})
def forecast(stem):
    import time
    from concurrent.futures import ProcessPoolExecutor
    from multiprocessing import get_context
    import numpy as np, pandas as pd, xarray as xr
    import eval as authors_eval
    import local_models
    vol.reload()
    t0, c0 = time.time(), cpu_now()
    px = xr.open_dataset(f"{OUT}/pixels/{stem}.nc").load()
    time_ = pd.DatetimeIndex(px.time.values)
    for v in WEATHER:
        old, new = (pd.read_parquet(f"{OUT}/eobs_{v}_{x}.parquet", columns=[f"{stem}.nc"])[f"{stem}.nc"].reindex(time_).round() for x in VERSIONS)
        w = np.where(time_.year <= 2021, old, new)  # v26 is what the published cubes hold, but it ends in June 2022
        w = np.where(px.pub_day.values == 1, px[f"pub_{v}"].values, w)
        if np.isnan(px[f"pub_{v}"].values).all():  # no weather for this variable here in the published cubes
            w[:] = np.nan
        px[f"eobs_{v}"] = ("time", w.astype("float32"))
    px = px.assign_coords({"sentinel:product_id": 0.0})
    names = [v for v in px.data_vars if v.startswith(("s2_", "eobs_")) or v in ("nasa_dem", "alos_dem", "cop_dem", "esawc_lc", "geom_cls")]
    table = local_models.dataframe_from_minicube(px[names].copy())
    jobs, days = [], []
    for p in range(px.p.size):
        day = pd.date_range(px.targ_start.values[p], periods=150)
        targ_time = pd.Timestamp(day[50].date())
        one = table.isel(p=p)
        jobs.append((one.to_dataframe().drop(columns=["sentinel:product_id"]), targ_time, MODELS))
        days.append(day)
        want = day[54::5]
        after = pd.DatetimeIndex(one.time.values)
        assert (after[after >= targ_time][:20] == want).all(), "forecast dates differ from the target dates"
    with ProcessPoolExecutor(4, mp_context=get_context("spawn")) as ex:
        res = list(ex.map(_forecast, jobs))
    rows, preds = [], {m: np.full((px.p.size, 20), np.nan, "float32") for m in MODELS}
    for p, r in enumerate(res):
        targ = xr.Dataset({v: (("p", "time"), px[f"targ_{v}"].values[p:p + 1]) for v in ("s2_B04", "s2_B8A", "s2_SCL", "s2_dlmask")}, coords={"time": days[p]})
        for v in ("esawc_lc", "geom_cls", "cop_dem"):
            targ[v] = ("p", px[v].values[p:p + 1])
        for m in MODELS:
            row = {"id": stem, "season": str(px.season.values[p]), "lat": float(px.lat.values[p]), "lon": float(px.lon.values[p]), "model": m,
                   "sec": r["sec"][m], "error": r["error"].get(m, "")}
            if r[m] is not None:
                preds[m][p] = r[m]
                pred = xr.Dataset({"ndvi_pred": (("p", "time"), r[m][None])}, coords={"time": days[p][54::5]})
                s = authors_eval.compute_metrics(targ, pred)
                assert len(s) == 1, "pixel dropped by the authors' filter"
                row |= s.iloc[0].to_dict()
            row |= {f"clim_{c}": float(px[f"clim_{c}"].values[p]) for c in ("nnse", "r", "rmse", "bias")}
            row["landcover"] = float(px.esawc_lc.values[p])
            rows.append(row)
    d = Path(f"{OUT}/scores")
    d.mkdir(exist_ok=True)
    np.savez_compressed(d / f"{stem}.npz", **preds)
    df = pd.DataFrame(rows)
    df.to_parquet(d / f"{stem}.parquet")
    vol.commit()
    wall, cpu = time.time() - t0, cpu_now() - c0
    return {"cube": stem, "forecasts": len(jobs), "failed": int((df.error != "").sum()), "example": next((e for e in df.error if e), ""),
            "sec_per_forecast": df.groupby("model").sec.mean().round(2).to_dict(), "R2": (df.r**2).groupby(df.model).mean().round(3).to_dict(),
            "wall_min": round(wall / 60, 1), "usd": round(max(4 * wall, cpu) * RATE[0] + 6 * wall * RATE[1], 4)}


@app.function(image=cubes, cpu=0.25, memory=1024, timeout=86400, volumes={IN: a6, OUT: vol})
def drive(limit, max_usd):
    import random, time
    places = _places()
    names = random.Random(0).sample(sorted(places), len(places))[:limit or None]
    vol.reload()
    log = Path(f"{OUT}/spent.json")
    spent = json.loads(log.read_text()) if log.exists() else 0.0
    t0 = time.time()
    for a in range(0, len(names), 60):
        if spent > max_usd:
            print(f"STOPPED at ${spent:.2f}", flush=True)
            return
        batch = names[a:a + 60]
        ready = []
        for n, r in zip(batch, pixels.map(batch, [places[n] for n in batch], return_exceptions=True)):
            if isinstance(r, Exception):
                print("PIXELS FAILED", n, type(r).__name__, str(r)[:200], flush=True)
                continue
            spent += r["usd"]
            if "note" in r:
                print(r, flush=True)
            else:
                ready.append(n[:-3])
        vol.reload()
        ready = [s for s in ready if not Path(f"{OUT}/scores/{s}.parquet").exists()]
        for s, r in zip(ready, forecast.map(ready, return_exceptions=True)):
            if isinstance(r, Exception):
                print("FORECAST FAILED", s, type(r).__name__, str(r)[:200], flush=True)
                continue
            spent += r["usd"]
            print(json.dumps({"min": round((time.time() - t0) / 60), "spent": round(spent, 2), **r}), flush=True)
        log.write_text(json.dumps(spent))
        vol.commit()
    print(f"FINISHED {len(names)} places, estimated ${spent:.2f}", flush=True)


@app.function(image=darts, cpu=1.0, memory=2 * 1024, timeout=600, volumes={OUT: vol})
def collect():
    import io
    from concurrent.futures import ThreadPoolExecutor
    import pandas as pd
    with ThreadPoolExecutor(32) as ex:
        df = pd.concat(ex.map(pd.read_parquet, sorted(Path(f"{OUT}/scores").glob("*.parquet"))), ignore_index=True)
    buf = io.BytesIO()
    df.to_parquet(buf, compression="zstd")
    return buf.getvalue()


@app.local_entrypoint()
def main(mode: str = "weather", limit: int = 0, max_usd: float = 8.0, out: str = "a7_result"):
    if mode == "weather":
        r = weather.remote()
        Path(out + "_weather.json").write_text(json.dumps(r))
        for x in r:
            print(x)
    elif mode == "collect":
        Path(out + ".parquet").write_bytes(collect.remote())
    else:
        call = drive.spawn(limit, max_usd)
        print("started", call.object_id, "- follow it with: modal app logs", app.app_id)
