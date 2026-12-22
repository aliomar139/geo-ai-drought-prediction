# A2 test: rebuild multi-year Sentinel-2 cubes with the authors' earthnet-minicuber on the exact OOD-t grid.
# Checks on 2 locations: (1) same lat/lon grid, (2) same NDVI as the OOD-t cube on shared dates,
# then times one full 2017-2022 build and runs the authors' climatology function on it.
# Kaggle script kernel, CPU only, internet on.
import subprocess
import textwrap

W = "/kaggle/working"
# Downloaded data goes to scratch space, not the saved output: a big output is slow to list through the API
D = "/kaggle/temp" if __import__("os").path.isdir("/kaggle/temp") else "/tmp"
ENV = f"{W}/env/bin/python"


def sh(cmd, check=True):
    print(f"\n$ {cmd}", flush=True)
    subprocess.run(cmd, shell=True, check=check, executable="/bin/bash")


sh("nproc; free -g | head -2; df -h /kaggle/working | cat")

# 1. Environment: Python 3.10 with mid-2023 versions, CPU torch for the cloud mask
sh(f"""pip install -q uv && uv venv --clear {W}/env --python 3.10 --seed -q && \
uv pip install -q --python {ENV} --index-strategy unsafe-best-match \
  --extra-index-url https://download.pytorch.org/whl/cpu \
  torch==1.13.1+cpu torchvision==0.14.1+cpu segmentation-models-pytorch==0.3.3 timm==0.9.2 \
  numpy==1.23.5 pandas==1.5.3 xarray==2023.5.0 "dask[array,dataframe]==2023.5.0" scipy==1.10.1 \
  netCDF4==1.6.4 zarr==2.14.2 rasterio==1.3.8 rioxarray==0.14.1 pyproj==3.6.0 shapely==2.0.1 \
  stackstac==0.4.4 pystac==1.8.2 pystac-client==0.7.2 planetary-computer==1.0.0 \
  "odc-algo==0.2.3" "s3fs==2023.6.0" "fsspec==2023.6.0" aiohttp xmltodict \
  matplotlib==3.7.1 pillow==9.5.0 tqdm huggingface-hub==0.16.4 && \
uv pip install -q --python {ENV} --no-deps sen2nbar==2023.8.1 "git+https://github.com/earthnet2021/earthnet-minicuber.git@2e29d21" && {ENV} -c "import earthnet_minicuber, segmentation_models_pytorch; print('minicuber imports fine')" && \
cd {W} && (test -d greenearthnet || git clone -q https://github.com/vitusbenson/greenearthnet.git) && git -C greenearthnet checkout -q a032963""")

open(f"{W}/rebuild_lib.py", "w").write(textwrap.dedent('''
    import time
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

    def build(target, start, end):
        c, gerr = center_for(target)
        t0 = time.time()
        mc = Minicuber.load_minicube(specs_for(c, f"{start}/{end}", f"{start}/{end}"), verbose=False, compute=True)
        secs = time.time() - t0
        mc = mc.rename({"s2_mask": "s2_dlmask"}) if "s2_mask" in mc else mc
        keep = [v for v in ["s2_B02", "s2_B03", "s2_B04", "s2_B8A", "s2_SCL", "s2_dlmask"] if v in mc]
        mc = mc[keep]
        mc = mc.assign_coords(lon=target.lon.values, lat=target.lat.values)
        mc["time"] = pd.DatetimeIndex(mc.time.values)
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
'''))

open(f"{W}/test_rebuild.py", "w").write(textwrap.dedent(f'''
    import os, sys, time, traceback
    import numpy as np, pandas as pd, xarray as xr
    from huggingface_hub import hf_hub_download
    sys.path.insert(0, "{W}")
    import rebuild_lib as rl

    SEASONS = ["MAM21", "MJJ21", "JAS21", "SON21", "MAM22", "MJJ22", "JAS22", "SON22"]
    NAMES = ["minicube_0_29SND_39.29_-8.56.nc", "minicube_100_32TPP_43.28_10.58.nc"]
    root = "{D}/data/greenearthnet/ood-t_chopped"
    for n in NAMES:
        for s in SEASONS:
            p = hf_hub_download("earthnet2021/greenearthnet", f"ood-t_chopped/{{s}}/{{n}}", repo_type="dataset",
                                local_dir="{D}/data/greenearthnet")
    t = xr.open_dataset(f"{{root}}/JAS21/{{NAMES[0]}}")
    print(t)
    print("time step (days):", np.unique(np.diff(t.time.values).astype("timedelta64[D]").astype(int))[:5])

    # (1)+(2): rebuild the JAS21 window of each location and compare with the OOD-t cube
    for n in NAMES:
        try:
            targ = xr.open_dataset(f"{{root}}/JAS21/{{n}}")
            start, obs = rl.five_daily_start(targ, str(pd.Timestamp(targ.time.values[0]).date()))
            end = str(pd.Timestamp(targ.time.values[-1]).date())
            mc, c, gerr, secs = rl.build(targ, start, end)
            a, b = rl.ndvi(targ), rl.ndvi(mc).sel(time=targ.time)
            both = np.isfinite(a.values) & np.isfinite(b.values)
            diff = np.abs(a.values - b.values)[both]
            print(f"\\n{{n}}: centre {{c}}, grid error {{gerr:.2e}} deg, {{secs:.0f}} s for {{start}}..{{end}}")
            print(f"  target obs dates {{len(obs)}}, rebuilt obs dates {{int(np.isfinite(mc.s2_B8A.values).reshape(mc.time.size,-1).any(1).sum())}}")
            print(f"  pixels valid in both {{both.sum()}} / target {{np.isfinite(a.values).sum()}} / rebuilt {{np.isfinite(b.values).sum()}}")
            if both.sum():
                print(f"  |NDVI diff| median {{np.median(diff):.4f}}, p95 {{np.percentile(diff,95):.4f}}, max {{diff.max():.4f}}")
                print(f"  NDVI corr {{np.corrcoef(a.values[both], b.values[both])[0,1]:.4f}}")
            m1 = (targ.s2_dlmask.values < 1); m2 = (mc.s2_dlmask.sel(time=targ.time).values < 1)
            ok = np.isfinite(targ.s2_dlmask.values) & np.isfinite(mc.s2_dlmask.sel(time=targ.time).values)
            print(f"  cloud mask agreement {{(m1[ok] == m2[ok]).mean():.4f}} on {{ok.sum()}} pixel-days")
        except Exception:
            traceback.print_exc()

    # (3): full 2017-2022 build for location 0, timed, saved, then the authors' climatology on it
    try:
        n = NAMES[0]
        targ = xr.open_dataset(f"{{root}}/JAS21/{{n}}")
        start, _ = rl.five_daily_start(targ, "2017-01-01")
        mc, c, gerr, secs = rl.build(targ, start, "2022-12-31")
        os.makedirs("{W}/iidx", exist_ok=True)
        rl.save(mc, f"{W}/iidx/{{n}}")
        print(f"\\nFULL BUILD {{n}}: {{secs/60:.1f}} min, {{os.path.getsize(f'{W}/iidx/{{n}}')/1e6:.1f}} MB, "
              f"obs dates {{int(np.isfinite(mc.s2_B8A.values).reshape(mc.time.size,-1).any(1).sum())}}")
        sys.path.insert(0, "{W}/greenearthnet/model_pixelwise")
        import climatology as cl, previousyear as py
        from pathlib import Path
        for s in SEASONS:
            for mod, tag in [(cl, "climatology"), (py, "previous year")]:
                out = mod.score_from_args([Path(f"{{root}}/{{s}}/{{n}}"), Path(f"{W}/iidx/{{n}}"), Path(f"/tmp/{{tag[:4]}}pred"), "ndvi_pred"])
                print(s, tag, "pixels:", None if out is None else len(out),
                      "mean r2:", None if out is None or not len(out) else round(float((out.r**2).mean()), 3),
                      "mean rmse:", None if out is None or not len(out) else round(float(out.rmse.mean()), 3))
        for s in []:
            tg = xr.open_dataset(f"{{root}}/{{s}}/{{n}}")
            out = cl.score_from_args([__import__("pathlib").Path(f"{{root}}/{{s}}/{{n}}"),
                                      __import__("pathlib").Path(f"{W}/iidx/{{n}}"),
                                      __import__("pathlib").Path("/tmp/climpred"), "ndvi_pred"])
            print(s, "climatology scored pixels:", len(out), "mean r2:", float((out.r**2).mean()) if len(out) else None,
                  "mean rmse:", float(out.rmse.mean()) if len(out) else None)
    except Exception:
        traceback.print_exc()
'''))
sh(f"cd {W} && {ENV} test_rebuild.py 2>&1 | grep -v Warning", check=False)
sh(f"rm -rf {W}/env {W}/greenearthnet; du -sh {W}/* | cat")
