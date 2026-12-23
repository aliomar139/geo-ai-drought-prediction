"""A9 on Modal: images of the Grillenburg flux tower (DE-Gri) and the PredRNN forecast for May to July 2021 (Fig. 10).

No code is published for this figure. Built from the text of supplement G; ../figures/fig10_carbon.py does the rest.
Needs `pip install "modal<1.7"`. Run from the repo root:
  modal run 03_reproduction/modal/a9_carbon.py      # writes data/icos/gri_cube.nc and data/icos/gri_forecast.nc (git-ignored)
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("MODAL_IMAGE_BUILDER_VERSION", "2025.06")
import modal

sys.path.insert(0, str(Path(__file__).parent))
from a6_climatology import _setup, image as cube_image

SITE = (13.512533, 50.950005)  # lon, lat from the ICOS metadata
# Sentinel-2 passes in two orbits. A cube holds one image every 5 days, so one orbit: number 22, with more clear images
# (83 against 76 below 30% cloud). Its dates are 2017-01-04 + 5 k.
START, END, FIRST_TARGET = "2017-01-04", "2021-08-31", "2021-05-01"
EOBS = "https://knmi-ecad-assets-prd.s3.amazonaws.com/ensembles/data/Grid_0.1deg_reg_ensemble"
WORLDCOVER = "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v100/2020/map/ESA_WorldCover_10m_2020_v100_N48E012_Map.tif"
SEEDS = (42, 97, 27)
cubes = cube_image.add_local_file("03_reproduction/modal/a6_climatology.py", "/root/a6_climatology.py")
torch_image = (
    modal.Image.debian_slim(python_version="3.10").apt_install("git", "libgl1", "libglib2.0-0")
    .run_commands(
        "pip install -q pip==24.0",
        "pip install -q --extra-index-url https://download.pytorch.org/whl/cu117 torch==1.13.1+cu117 torchvision==0.14.1+cu117 "
        "pytorch-lightning==1.7.7 torchmetrics==0.7.3 timm==0.9.2 segmentation-models-pytorch==0.3.3 huggingface-hub==0.16.4 earthnet==0.3.9 "
        "setuptools==59.5.0 tensorboard==2.13.0 protobuf==3.20.3 numpy==1.23.5 pandas==1.5.3 xarray==2023.5.0 netCDF4==1.6.4 zarr==2.14.2 "
        "scipy==1.10.1 'dask[dataframe]==2023.5.0' pyarrow==12.0.1 statsmodels==0.14.0 matplotlib==3.7.1 pillow==9.5.0 bottleneck==1.3.7 remotezip "
        "git+https://github.com/earthnet2021/earthnet-models-pytorch.git@v0.1.0",
        "git clone -q https://github.com/vitusbenson/greenearthnet.git /root/gen && git -C /root/gen checkout -q a032963",
        "cd /root && python -c \"from remotezip import RemoteZip; z = RemoteZip('https://zenodo.org/records/10793870/files/model_weights.zip'); "
        "[z.extract(n, '/root/w') for n in z.namelist() if 'predrnn/predrnn1M/' in n]\" && find /root/w -name '*.ckpt'",
    )
    .add_local_file("03_reproduction/modal/a6_climatology.py", "/root/a6_climatology.py")
    .add_local_file("03_reproduction/modal/a6_speed_test.py", "/root/a6_speed_test.py")
)
app = modal.App("greenearthnet-a9-carbon")
vol = modal.Volume.from_name("greenearthnet-a9", create_if_missing=True, version=2)  # the full cube stays here


@app.function(image=cubes, cpu=1.0, memory=4096, timeout=1800)
def weather(var):
    """Daily E-OBS v26.0e series at the grid cell of the tower, in whole numbers like the published cubes."""
    import urllib.request
    import xarray as xr
    urllib.request.urlretrieve(f"{EOBS}/{var}_ens_mean_0.1deg_reg_2011-2022_v26.0e.nc", "/tmp/w.nc")
    with xr.open_dataset("/tmp/w.nc") as ds:
        s = ds[var].sel(longitude=SITE[0], latitude=SITE[1], method="nearest").sel(time=slice(START, END)).load()
    return s.time.values.astype("datetime64[D]").astype(str).tolist(), s.round().values.tolist()


@app.function(image=cubes, cpu=2.0, memory=8 * 1024, timeout=3600, volumes={"/v": vol})
def cube():
    """Build the cube (kept in the volume) and return the small part that the figure needs."""
    if not Path("/v/cube.nc").exists():
        build_cube()
    import numpy as np, xarray as xr
    mc = xr.open_dataset("/v/cube.nc")
    small = mc[["s2_dlmask", "s2_SCL"]].isel(time=slice(0, None, 5)).load()  # START is an image date
    b8a, b04 = (mc[v].isel(time=slice(0, None, 5)).load() for v in ("s2_B8A", "s2_B04"))
    small["ndvi"] = ((b8a - b04) / (b8a + b04 + 1e-8)).clip(-1, 1)
    small["esawc_lc"] = mc.esawc_lc.load()
    # the clearest image of summer 2020, for the map
    clear = ((small.s2_dlmask < 1) & small.ndvi.notnull()).mean(("lat", "lon")).sel(time=slice("2020-05-01", "2020-09-01"))
    best = clear.time.values[int(clear.argmax())]
    small["rgb"] = (("band", "lat", "lon"), np.stack([mc[f"s2_{b}"].sel(time=best).transpose("lat", "lon").values for b in ("B04", "B03", "B02")]))
    small.attrs = {"rgb_date": str(best)[:10]}
    enc = {v: {"dtype": "uint8", "_FillValue": 255} for v in ("s2_dlmask", "s2_SCL", "esawc_lc")}
    enc.update({v: {"dtype": "int16", "scale_factor": 1e-4, "_FillValue": -32768} for v in ("ndvi", "rgb")})
    for v in small.variables:
        small[v].encoding = {}
    small.to_netcdf("/tmp/s.nc", encoding={v: {**e, "zlib": True, "complevel": 9} for v, e in enc.items()})
    return Path("/tmp/s.nc").read_bytes()


def build_cube():
    from concurrent.futures import ProcessPoolExecutor
    from multiprocessing import get_context
    import numpy as np, pandas as pd, rasterio, xarray as xr
    import rebuild_lib as rl
    lon, lat = rl.grid_of(SITE)
    grid = xr.Dataset(coords={"lon": np.asarray(lon), "lat": np.asarray(lat)})
    # elevation maps and land cover first: they are quick and can fail
    spec = {"lon_lat": SITE, "xy_shape": (128, 128), "resolution": 20, "time_interval": "2021-05-01/2021-05-20",
            "providers": [rl.S2, {"name": "nasa", "kwargs": {}}, {"name": "alos", "kwargs": {}}, {"name": "cop", "kwargs": {}}]}
    st = rl.Minicuber.load_minicube(spec, verbose=False, compute=True)
    static = {}
    for v in ("nasa_dem", "alos_dem", "cop_dem"):
        a = st[v].transpose("lat", "lon")
        assert a.shape == (128, 128) and np.allclose(a.lat, grid.lat, atol=1e-7) and np.isfinite(a).all(), v
        static[v] = a.values.astype("float32")
    # the builder cannot read the land cover any more, because the catalog now holds two versions; this is the 2020 one
    with rasterio.open(WORLDCOVER) as f:
        static["esawc_lc"] = np.array([x[0] for x in f.sample([(o, a) for a in grid.lat.values for o in grid.lon.values])]).reshape(128, 128).astype("float32")
    print("land cover", dict(zip(*np.unique(static["esawc_lc"], return_counts=True))), "elevation", {v: float(a.mean()) for v, a in static.items() if "dem" in v})
    with ProcessPoolExecutor(3, mp_context=get_context("spawn"), initializer=_setup, initargs=("/tmp/gaps.tsv", True)) as ex:
        mc, _, err, sec = rl.build(grid, START, END, mapper=ex.map)
    print("grid error", err, "seconds", round(sec), "gaps", Path("/tmp/gaps.tsv").read_text() if Path("/tmp/gaps.tsv").exists() else "none")
    for v, a in static.items():
        mc[v] = (("lat", "lon"), a)
    mc["geom_cls"] = xr.full_like(mc.cop_dem, np.nan)  # not published for download; PredRNN does not read it
    for v, (days, values) in zip(["hu", "pp", "qq", "rr", "tg", "tn", "tx"], weather.map(["hu", "pp", "qq", "rr", "tg", "tn", "tx"])):
        mc[f"eobs_{v}"] = ("time", pd.Series(values, pd.DatetimeIndex(days)).reindex(mc.time.values).values.astype("float32"))
    mc["eobs_fg"] = xr.full_like(mc.eobs_tg, np.nan)  # empty in the published cubes too
    print({v: int(mc[v].isnull().sum()) for v in mc.data_vars if v.startswith("eobs")})
    mc.to_netcdf("/tmp/c.nc", encoding={v: {"zlib": True, "complevel": 5} for v in mc.data_vars})
    Path("/v/cube.nc").write_bytes(Path("/tmp/c.nc").read_bytes())
    vol.commit()


@app.function(image=torch_image, gpu="T4", cpu=2.0, memory=12 * 1024, timeout=1800, volumes={"/v": vol})
def forecast():
    import subprocess
    import pandas as pd, xarray as xr
    mc = xr.open_dataset("/v/cube.nc")
    k = -(-(pd.Timestamp(FIRST_TARGET) - pd.Timestamp(START)).days // 5)
    first = pd.Timestamp(START) + pd.Timedelta(days=5 * k)  # first image date on or after FIRST_TARGET
    begin = first - pd.Timedelta(days=54)                   # 10 context images, on days 5, 10, ... 50 of the cube
    piece = mc.sel(time=slice(begin, begin + pd.Timedelta(days=149))).load()
    assert piece.time.size == 150 and piece.s2_B8A.isel(time=slice(4, None, 5)).notnull().any(("lat", "lon")).sum() >= 25
    d = Path("/tmp/data/ood-t_chopped/MJJ21")
    d.mkdir(parents=True)
    piece.to_netcdf(d / "DE-Gri.nc")
    out = []
    for seed in SEEDS:
        cfg = Path(f"/tmp/cfg/predrnn/predrnn1M/seed={seed}.yaml")
        cfg.parent.mkdir(parents=True, exist_ok=True)
        cfg.write_text(Path(f"/root/gen/model_configs/predrnn/predrnn1M/seed={seed}.yaml").read_text().replace("num_workers: 32", "num_workers: 2"))
        ckpt = next(Path("/root/w").rglob(f"predrnn1M/seed={seed}.ckpt"))
        r = subprocess.run(["python", "test.py", str(cfg), str(ckpt), "--track", "ood-t_chopped", "--data_dir", "/tmp/data", "--pred_dir", f"/tmp/p{seed}"],
                           cwd="/root/gen", capture_output=True, text=True)
        files = list(Path(f"/tmp/p{seed}").rglob("*.nc"))
        assert files, r.stdout[-1500:] + r.stderr[-3000:]
        p = xr.open_dataset(files[0]).load()
        print(seed, files[0], dict(p.sizes), str(p.time.values[0])[:10], str(p.time.values[-1])[:10])
        out.append(p.ndvi_pred.drop_vars([c for c in p.ndvi_pred.coords if c not in ("time", "lat", "lon")]))
    xr.concat(out, pd.Index(SEEDS, name="seed")).to_dataset(name="ndvi_pred").to_netcdf("/tmp/f.nc", encoding={"ndvi_pred": {"zlib": True}})
    return Path("/tmp/f.nc").read_bytes()


@app.local_entrypoint()
def main(out: str = "data/icos", only: str = ""):
    d = Path(out)
    d.mkdir(parents=True, exist_ok=True)
    if only != "forecast":
        (d / "gri_cube.nc").write_bytes(cube.remote())
    (d / "gri_forecast.nc").write_bytes(forecast.remote())
    print("wrote", [(p.name, p.stat().st_size) for p in d.glob("gri_*.nc")])
