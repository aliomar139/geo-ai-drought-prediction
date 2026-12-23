# Shared by the A2 Kaggle kernels: build one multi-year cube on the exact grid of an OOD-t cube.
import random, sys, time
import numpy as np, pandas as pd, xarray as xr
from earthnet_minicuber.minicuber import Minicuber

S2 = {"name": "s2", "kwargs": {"bands": ["B02", "B03", "B04", "B8A", "SCL"], "best_orbit_filter": False,
      "five_daily_filter": True, "brdf_correction": False, "cloud_mask": True,
      "cloud_mask_rescale_factor": 2, "aws_bucket": "planetary_computer"}}

def specs_for(lon_lat, interval, full_interval=None):
    s = {"lon_lat": tuple(lon_lat), "xy_shape": (128, 128), "resolution": 20, "time_interval": interval,
         "providers": [S2]}
    if full_interval:
        s["full_time_interval"] = full_interval
    return s

def grid_of(lon_lat):
    # Minicuber(...) opens the STAC catalog; build the grid without it
    m = Minicuber.__new__(Minicuber)
    m.lon_lat, m.xy_shape, m.resolution = tuple(lon_lat), (128, 128), 20
    return m.lon_lat_grid

def center_for(target):
    """Find the centre whose minicuber grid reproduces the target cube's lat/lon."""
    lon_t, lat_t = target.lon.values, target.lat.values
    c = np.array([lon_t.mean(), lat_t.mean()])
    for _ in range(20):
        lon_g, lat_g = grid_of(c)
        d = np.array([(lon_t - lon_g).mean(), (lat_t - lat_g).mean()])
        c = c + d
        if np.abs(d).max() < 1e-12:
            break
    lon_g, lat_g = grid_of(c)
    return c, float(max(np.abs(lon_t - lon_g).max(), np.abs(lat_t - lat_g).max()))

def five_daily_start(target, year_start="2017-01-01"):
    """A start date on the same 5-day phase as the target's Sentinel-2 dates, at or just before year_start."""
    t = pd.DatetimeIndex(target.time.values)
    obs = t[np.isfinite(target.s2_B8A.values).reshape(len(t), -1).any(1)]
    first = obs[0]
    k = int(np.ceil((first - pd.Timestamp(year_start)).days / 5))
    return (first - pd.Timedelta(days=5 * k)).strftime("%Y-%m-%d"), obs

def build(target, start, end, chunk="year"):
    """Build start..end on the target's grid. chunk="year" loads one calendar year at a time
    (same 5-day date phase, since full_time_interval is the whole range) to keep memory low."""
    c, gerr = center_for(target)
    t0 = time.time()
    full = f"{start}/{end}"
    if chunk == "year":
        bounds = [(max(pd.Timestamp(start), pd.Timestamp(f"{y}-01-01")), min(pd.Timestamp(end), pd.Timestamp(f"{y}-12-31")))
                  for y in range(pd.Timestamp(start).year, pd.Timestamp(end).year + 1)]
        # The 5-day phase can put the start a few days before 1 January (e.g. 2016-12-30). A chunk that
        # short may hold no Sentinel-2 date and load empty, so fold it into the next year's chunk.
        if len(bounds) > 1 and (bounds[0][1] - bounds[0][0]).days < 31:
            bounds = [(bounds[0][0], bounds[1][1])] + bounds[2:]
        intervals = [f"{a:%Y-%m-%d}/{b:%Y-%m-%d}" for a, b in bounds]
    else:
        intervals = [full]
    parts = []
    for iv in intervals:
        # An empty result (no "time") means every monthly query came back empty: on Kaggle this
        # happens when Planetary Computer throttles many parallel builds. Wait and try again.
        for attempt in range(6):
            mc = Minicuber.load_minicube(specs_for(c, iv, full), verbose=False, compute=True)
            if "time" in mc.dims and mc.time.size > 0:
                break
            print(f"empty load for {iv}, attempt {attempt + 1} of 6", file=sys.stderr, flush=True)
            time.sleep(random.uniform(60, 180))
        else:
            raise RuntimeError(f"no Sentinel-2 data for {iv} after 6 attempts")
        mc = mc.rename({"s2_mask": "s2_dlmask"}) if "s2_mask" in mc else mc
        keep = [v for v in ["s2_B02", "s2_B03", "s2_B04", "s2_B8A", "s2_SCL", "s2_dlmask"] if v in mc]
        mc = mc[keep].astype("float32")
        mc = mc.assign_coords(lon=target.lon.values, lat=target.lat.values)
        mc["time"] = pd.DatetimeIndex(mc.time.values)
        parts.append(mc)
    secs = time.time() - t0
    mc = xr.concat(parts, dim="time") if len(parts) > 1 else parts[0]
    mc = mc.sortby("time")
    mc = mc.isel(time=~pd.Index(mc.time.values).duplicated())
    mc = mc.reindex(time=pd.date_range(start, end, freq="D"))
    return mc, c, gerr, secs

def ndvi(ds):
    m = (ds.s2_dlmask < 1) & ds.s2_SCL.isin([1, 2, 4, 5, 6, 7])
    return ((ds.s2_B8A - ds.s2_B04) / (ds.s2_B8A + ds.s2_B04 + 1e-8)).where(m)

def save(mc, path):
    enc = {}
    for v in mc.data_vars:
        if v in ("s2_SCL", "s2_dlmask"):
            enc[v] = {"dtype": "uint8", "_FillValue": 255, "zlib": True, "complevel": 4}
        else:
            enc[v] = {"dtype": "int16", "scale_factor": 1e-4, "_FillValue": -32768, "zlib": True, "complevel": 4}
    mc.to_netcdf(path, encoding=enc)

def last_per_date(stack):
    """The images that the minicuber's own `groupby("time.date").last(skipna=False)` keeps: the last one of each date."""
    dates = pd.Index(stack.time.dt.strftime("%Y-%m-%d").values)
    return stack.isel(time=np.flatnonzero(~dates.duplicated(keep="last")))

def skip_unused_tiles():
    """Speed-up for A6. Where Sentinel-2 tiles overlap, the minicuber downloads and cloud-masks every image of a date
    and then keeps only the last. This drops the others before the download. correct_processing_baseline is the last
    lazy step before the download, so it is the place to do it."""
    from earthnet_minicuber.provider.s2 import sentinel2
    original = sentinel2.correct_processing_baseline
    if not getattr(original, "skips_unused", False):
        def patched(stack, items):
            return original(last_per_date(stack), items)
        patched.skips_unused = True
        sentinel2.correct_processing_baseline = patched
