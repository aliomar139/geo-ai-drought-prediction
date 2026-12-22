# A2: rebuild full 2017-2022 Sentinel-2 cubes (iidx/) for one shard of the 238 OOD-t locations.
# Generated per shard by make_shards.py: SHARD and NSHARDS are set at the top.
# Kaggle script kernel, CPU only, internet on. Output: /kaggle/working/iidx/<cube name>.nc
SHARD = 0
NSHARDS = 1
WORKERS = 3
ONLY = []  # if set, build exactly these cube names (retry kernels) instead of names[SHARD::NSHARDS]
REBUILD_LIB = ""
import subprocess
import textwrap

W = "/kaggle/working"
ENV = f"{W}/env/bin/python"


def sh(cmd, check=True):
    print(f"\n$ {cmd}", flush=True)
    subprocess.run(cmd, shell=True, check=check, executable="/bin/bash")


sh(f"""pip install -q uv && uv venv --clear {W}/env --python 3.10 --seed -q && \
uv pip install -q --python {ENV} --index-strategy unsafe-best-match \
  --extra-index-url https://download.pytorch.org/whl/cpu \
  torch==1.13.1+cpu torchvision==0.14.1+cpu segmentation-models-pytorch==0.3.3 timm==0.9.2 \
  numpy==1.23.5 pandas==1.5.3 xarray==2023.5.0 "dask[array,dataframe]==2023.5.0" scipy==1.10.1 \
  netCDF4==1.6.4 zarr==2.14.2 rasterio==1.3.8 rioxarray==0.14.1 pyproj==3.6.0 shapely==2.0.1 \
  stackstac==0.4.4 pystac==1.8.2 pystac-client==0.7.2 planetary-computer==1.0.0 \
  "odc-algo==0.2.3" "s3fs==2023.6.0" "fsspec==2023.6.0" aiohttp xmltodict \
  matplotlib==3.7.1 pillow==9.5.0 tqdm huggingface-hub==0.16.4 && \
uv pip install -q --python {ENV} --no-deps sen2nbar==2023.8.1 "git+https://github.com/earthnet2021/earthnet-minicuber.git@2e29d21\"""")
sh(f"{ENV} -c \"import earthnet_minicuber, segmentation_models_pytorch; print('minicuber imports fine')\"")

# rebuild_lib.py (03_reproduction/kaggle/rebuild_lib.py), inlined by make_shards.py
open(f"{W}/rebuild_lib.py", "w").write(REBUILD_LIB)

# run_one.py builds one cube in its own process, so a crash or out-of-memory kill affects only that cube
open(f"{W}/run_one.py", "w").write(textwrap.dedent(f'''
    import os, resource, sys, time
    import torch
    torch.set_num_threads(1)
    import xarray as xr
    from huggingface_hub import hf_hub_download
    sys.path.insert(0, "{W}")
    import rebuild_lib as rl
    name = sys.argv[1]
    out = f"{W}/iidx/{{name}}"
    p = hf_hub_download("earthnet2021/greenearthnet", f"ood-t_chopped/JAS21/{{name}}", repo_type="dataset", local_dir="/tmp/targets")
    targ = xr.open_dataset(p)
    start, _ = rl.five_daily_start(targ, "2017-01-01")
    mc, c, gerr, secs = rl.build(targ, start, "2022-12-31")
    if gerr > 1e-7:
        print(f"grid error {{gerr:.1e}}"); sys.exit(3)
    rl.save(mc, out + ".part")
    os.replace(out + ".part", out)
    print(f"ok {{secs:.0f}} s, peak {{resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6:.1f}} GB")
'''))

open(f"{W}/run_shard.py", "w").write(textwrap.dedent(f'''
    import os, subprocess, sys, time
    from concurrent.futures import ThreadPoolExecutor
    from huggingface_hub import list_repo_files

    def one(name):
        if os.path.exists(f"{W}/iidx/{{name}}"):
            return name, "exists"
        last = ""
        for attempt in range(2):
            try:
                r = subprocess.run(["{ENV}", "{W}/run_one.py", name], capture_output=True, text=True, timeout=5400)
            except subprocess.TimeoutExpired:
                last = "timeout after 90 min"
                continue
            last = (r.stdout.strip().splitlines() or [""])[-1] if r.returncode == 0 else f"exit {{r.returncode}}: " + " | ".join(r.stderr.strip().splitlines()[-3:])
            with open(f"{W}/logs/{{name}}.err", "a") as e:
                e.write(f"--- attempt {{attempt + 1}}, exit {{r.returncode}}\\n" + r.stderr[-20000:])
            if r.returncode == 0:
                return name, last
            time.sleep(20)
        return name, "failed " + last[:400]

    if __name__ == "__main__":
        os.makedirs("{W}/iidx", exist_ok=True)
        os.makedirs("{W}/logs", exist_ok=True)
        # fetch the cloud-mask weights once, before the parallel builds
        subprocess.run(["{ENV}", "-c", "import sys; sys.path.insert(0, \'{W}\'); from earthnet_minicuber.provider.s2.cloudmask import get_checkpoint; get_checkpoint([\'B02\', \'B03\', \'B04\', \'B8A\'])"], check=True)
        files = list_repo_files("earthnet2021/greenearthnet", repo_type="dataset")
        names = sorted({{f.split("/")[-1] for f in files if f.startswith("ood-t_chopped/JAS21/") and f.endswith(".nc")}})
        assert len(names) == 238, len(names)
        mine = {ONLY!r} or names[{SHARD}::{NSHARDS}]
        assert set(mine) <= set(names), set(mine) - set(names)
        print(f"shard {SHARD}/{NSHARDS} (explicit list: {bool(ONLY)}): {{len(mine)}} cubes, {WORKERS} at a time", flush=True)
        t0 = time.time()
        with open("{W}/log.tsv", "a") as log, ThreadPoolExecutor({WORKERS}) as pool:
            for name, status in pool.map(one, mine):
                print(f"{{name}}\\t{{status}}\\t{{(time.time()-t0)/60:.1f}} min", flush=True)
                log.write(f"{{name}}\\t{{status}}\\n"); log.flush()
'''))
sh(f"cd {W} && {ENV} run_shard.py 2>&1 | grep -v Warning", check=False)
sh(f"rm -rf {W}/env; ls {W}/iidx | wc -l; du -sh {W}/iidx | cat")
