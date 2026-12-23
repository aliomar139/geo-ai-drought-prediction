"""A6 speed test on Modal: does skip_unused_tiles() give identical cubes, and what does one cube cost?

Needs `pip install "modal<1.7"` (later versions dropped Python 3.10). Run from the repo root:  modal run 03_reproduction/modal/a6_speed_test.py
1. compare: two OOD-t locations of A2 (one slow, one fast), one year, original build against the faster one.
2. full: one 2017-2022 cube with the faster build, with the years built side by side.
Prints wall time, CPU time, memory and the estimated cost. Nothing is stored.
"""
import os
from pathlib import Path

os.environ.setdefault("MODAL_IMAGE_BUILDER_VERSION", "2025.06")  # newer builders do not offer Python 3.10
import modal

APP = "greenearthnet-a6-speed-test"
WEIGHTS = "mobilenetv2_l2a_rgbnir.pth"
CORES, MEM_GIB = 1.0, 6
PRICE = {"core_s": 0.0000131, "gib_s": 0.00000222}  # modal.com/pricing, December 2026
PIP = (
    "uv pip install -q --system --index-strategy unsafe-best-match --extra-index-url https://download.pytorch.org/whl/cpu "
    "torch==1.13.1+cpu torchvision==0.14.1+cpu segmentation-models-pytorch==0.3.3 timm==0.9.2 "
    "numpy==1.23.5 pandas==1.5.3 xarray==2023.5.0 'dask[array,dataframe]==2023.5.0' scipy==1.10.1 "
    "netCDF4==1.6.4 zarr==2.14.2 rasterio==1.3.8 rioxarray==0.14.1 pyproj==3.6.0 shapely==2.0.1 "
    "stackstac==0.4.4 pystac==1.8.2 pystac-client==0.7.2 planetary-computer==1.0.0 "
    "odc-algo==0.2.3 s3fs==2023.6.0 fsspec==2023.6.0 aiohttp xmltodict "
    "matplotlib==3.7.1 pillow==9.5.0 tqdm huggingface-hub==0.16.4 setuptools==69.5.1"
)
base = (
    modal.Image.debian_slim(python_version="3.10")
    .apt_install("git", "libexpat1", "gcc", "g++", "libpq-dev")
    .run_commands("pip install -q uv", PIP,
                  "uv pip install -q --system --no-deps sen2nbar==2023.8.1 git+https://github.com/earthnet2021/earthnet-minicuber.git@2e29d21")
)
image = (
    base
    # The authors' server for the cloud-mask weights is not always reachable, so a local copy is used
    # (torch puts it there after any local minicuber run; same file as in kaggle/a2_rebuild_*).
    .add_local_file(Path.home() / ".cache/torch/hub/checkpoints" / WEIGHTS, f"/root/.cache/torch/hub/checkpoints/{WEIGHTS}")
    .add_local_file("03_reproduction/kaggle/rebuild_lib.py", "/root/rebuild_lib.py")
)
app = modal.App(APP, image=image)


def target(split, name):
    import xarray as xr
    from huggingface_hub import hf_hub_download
    return xr.open_dataset(hf_hub_download("earthnet2021/greenearthnet", f"{split}/{name}", repo_type="dataset", local_dir="/tmp/targets"))


def usage(t0, cpu0):
    import os, resource, time
    wall = time.time() - t0
    c = os.times()
    cpu = c.user + c.system + c.children_user + c.children_system - cpu0
    peak = max(resource.getrusage(w).ru_maxrss for w in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)) / 1e6  # largest single process
    cost = wall * (max(CORES, cpu / wall) * PRICE["core_s"] + MEM_GIB * PRICE["gib_s"])
    return {"wall_min": round(wall / 60, 1), "cpu_min": round(cpu / 60, 1), "peak_gb": round(peak, 1), "usd": round(cost, 4)}


def cpu_now():
    import os
    c = os.times()
    return c.user + c.system + c.children_user + c.children_system


@app.function(cpu=CORES, memory=MEM_GIB * 1024, timeout=3600, max_containers=2)
def compare(name, year=2019):
    import time
    import numpy as np
    import torch
    torch.set_num_threads(1)
    import rebuild_lib as rl
    targ = target("ood-t_chopped", f"JAS21/{name}")
    start, _ = rl.five_daily_start(targ, f"{year}-01-01")
    out = {"cube": name}
    t0, c0 = time.time(), cpu_now()
    old = rl.build(targ, start, f"{year}-12-31")[0]
    out["original"] = usage(t0, c0)
    rl.skip_unused_tiles()
    t0, c0 = time.time(), cpu_now()
    new = rl.build(targ, start, f"{year}-12-31")[0]
    out["faster"] = usage(t0, c0)
    out["same_dates"] = bool((old.time.values == new.time.values).all())
    out["images"] = int(np.isfinite(old.s2_B8A).any(("lat", "lon")).sum())
    out["identical"] = {v: bool(np.array_equal(old[v].values, new[v].values, equal_nan=True)) for v in old.data_vars}
    return out


def _year(args):
    import torch
    torch.set_num_threads(1)
    import rebuild_lib as rl
    split, name, a, b, start, end = args
    rl.skip_unused_tiles()
    targ = target(split, name)
    c, gerr = rl.center_for(targ)
    assert gerr < 1e-7, gerr
    mc = rl.Minicuber.load_minicube(rl.specs_for(c, f"{a}/{b}", f"{start}/{end}"), verbose=False, compute=True)
    return int(mc.time.size) if "time" in mc.dims else 0


@app.function(cpu=CORES, memory=MEM_GIB * 1024, timeout=3600, max_containers=1)
def full(split="ood-s_chopped", side_by_side=3):
    import time
    from concurrent.futures import ProcessPoolExecutor
    from multiprocessing import get_context
    from huggingface_hub import list_repo_files
    import rebuild_lib as rl
    names = sorted(f[len(split) + 1:] for f in list_repo_files("earthnet2021/greenearthnet", repo_type="dataset")
                   if f.startswith(split + "/") and f.endswith(".nc"))
    places = sorted({n.split("/")[-1] for n in names})
    name = names[len(names) // 2]
    targ = target(split, name)
    start, _ = rl.five_daily_start(targ, "2017-01-01")
    end = "2022-12-31"
    jobs = [(split, name, start if y == 2017 else f"{y}-01-01", f"{y}-12-31", start, end) for y in range(2017, 2023)]
    t0, c0 = time.time(), cpu_now()
    with ProcessPoolExecutor(side_by_side, mp_context=get_context("spawn")) as ex:
        n = list(ex.map(_year, jobs))
    return {"cube": name, "locations_in_split": len(places), "images_per_year": n, **usage(t0, c0)}


@app.local_entrypoint()
def main():
    import json
    calls = [compare.spawn("minicube_143_33TUN_47.78_12.36.nc"), compare.spawn("minicube_102_32TPR_45.81_10.98.nc"), full.spawn()]
    for c in calls:
        try:
            print(json.dumps(c.get(), indent=1))
        except Exception as e:
            print("FAILED", type(e).__name__, str(e)[:600])
