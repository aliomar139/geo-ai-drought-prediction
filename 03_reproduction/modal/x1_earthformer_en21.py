"""X1 on Modal: the original Earthformer, trained on EarthNet2021 (Gao et al. 2022), on OOD-t (one row of Table 2).

The link to its weights in the official repository returns "access denied". The Internet Archive holds a copy, taken from
that link on 17 May 2025; it is checked against the SHA-1 in the archive's own index. Data loading and prediction follow the
repository's predict_cuboid_en21x.py; the scores come from the authors' eval.py.
Needs `pip install "modal<1.7"` and the A6 scores in the volume "greenearthnet-a6". Run from the repo root:
  modal run --detach 03_reproduction/modal/x1_earthformer_en21.py --mode run --limit 4   # pilot: 4 cubes per season
  modal run --detach 03_reproduction/modal/x1_earthformer_en21.py --mode run
  modal run          03_reproduction/modal/x1_earthformer_en21.py --mode collect
"""
import json
import os
from pathlib import Path

os.environ.setdefault("MODAL_IMAGE_BUILDER_VERSION", "2025.06")
import modal

RAW = "https://raw.githubusercontent.com/vitusbenson/greenearthnet/a032963"
CKPT = "https://earthformer.s3.amazonaws.com/pretrained_checkpoints/earthformer_earthnet2021.pt"
ARCHIVE, SHA1 = f"https://web.archive.org/web/20250517094035id_/{CKPT}", "LLODWYK3KH5YKK4V7RGELIJWIIFQIZAB"
SEASONS = [s + y for y in ("21", "22") for s in ("MAM", "MJJ", "JAS", "SON")]
SCRIPTS = "/root/ef/scripts/cuboid_transformer/earthnet_w_meso"
image = (
    modal.Image.debian_slim(python_version="3.10").apt_install("git", "curl", "libgl1", "libglib2.0-0")
    .run_commands(
        "pip install -q uv",
        "uv pip install -q --system --extra-index-url https://download.pytorch.org/whl/cu117 --index-strategy unsafe-best-match "
        "torch==1.13.1+cu117 torchvision==0.14.1+cu117 torchmetrics==0.7.3 numpy==1.23.5 pandas==1.5.3 xarray==2023.5.0 netCDF4==1.6.4 "
        "'dask[array,dataframe]==2023.5.0' scipy==1.10.1 matplotlib==3.7.1 pyarrow==12.0.1 statsmodels==0.14.0 bottleneck==1.3.7 omegaconf==2.3.0 "
        "einops==0.6.1 boto3 requests tqdm protobuf==3.20.3 setuptools==59.5.0 opencv-python-headless==4.7.0.72 huggingface-hub==0.16.4 scikit-image==0.20.0",
        "pip install -q pip==24.0 && pip install -q --no-deps pytorch-lightning==1.6.4 pyDeprecate==0.3.2",  # newer pip rejects this version
        "uv pip install -q --system tensorboard==2.12.0 fsspec aiohttp packaging && pip install -q earthnet==0.4.0 numpy==1.23.5 pandas==1.5.3 xarray==2023.5.0",
        "git clone -q https://github.com/amazon-science/earth-forecasting-transformer.git /root/ef",
        "mkdir -p /root/authors && cd /root/authors && python -c \"import urllib.request as u; "
        f"u.urlretrieve('{RAW}/eval.py', 'eval.py')\"",
        # the training script imports apex (training on several GPUs), which prediction never uses
        "mkdir -p /root/authors/apex && touch /root/authors/apex/__init__.py && echo 'class DistributedDataParallel: pass' > /root/authors/apex/parallel.py",
    )
    .env({"PYTHONPATH": f"/root/authors:/root/ef/src:{SCRIPTS}", "HF_HUB_DISABLE_PROGRESS_BARS": "1"})
    .run_commands("python -c 'import eval, train_cuboid_earthnet; from earthformer.datasets.earthnet import earthnet21x_dataloader'",
                  "git -C /root/ef log -1 --format='%h %cd'; pip list 2>/dev/null | grep -i 'lightning\\|earthnet'")
)
app = modal.App("greenearthnet-x1-earthformer", image=image)
vol = modal.Volume.from_name("greenearthnet-x1", create_if_missing=True, version=2)
a6 = modal.Volume.from_name("greenearthnet-a6", version=2)


@app.function(cpu=1.0, memory=2048, timeout=4 * 3600, volumes={"/v": vol})
def weights():
    """Download in 4 pieces: the archive sends about 0.1 MB/s per connection."""
    import base64, hashlib, subprocess
    from concurrent.futures import ThreadPoolExecutor
    p, size = Path("/v/earthformer_earthnet2021.pt"), 242735907
    if not p.exists():
        part = Path("/v/part.bin")  # start of the file from an earlier, interrupted download
        head = part.read_bytes() if part.exists() else b""
        cuts = [len(head) + (size - len(head)) * i // 4 for i in range(5)]

        def piece(i):
            f = Path(f"/tmp/piece{i}")
            for _ in range(60):
                have = f.stat().st_size if f.exists() else 0
                if have == cuts[i + 1] - cuts[i]:
                    return f.read_bytes()
                with open(f, "ab") as out:
                    subprocess.run(["curl", "-sSfL", "-r", f"{cuts[i] + have}-{cuts[i + 1] - 1}", "--speed-limit", "5000", "--speed-time", "60",
                                    "--connect-timeout", "60", ARCHIVE], stdout=out)
            raise RuntimeError(f"piece {i} is incomplete")
        with ThreadPoolExecutor(4) as ex:
            data = head + b"".join(ex.map(piece, range(4)))
        assert base64.b32encode(hashlib.sha1(data).digest()).decode() == SHA1, "not the archived file"
        p.write_bytes(data)
        part.unlink(missing_ok=True)
    b = p.read_bytes()
    assert base64.b32encode(hashlib.sha1(b).digest()).decode() == SHA1, "not the archived file"
    vol.commit()
    return {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}


@app.function(gpu="T4", cpu=4.0, memory=12 * 1024, timeout=5400, max_containers=8, volumes={"/v": vol, "/a6": a6})
def season(name, limit):
    import random, time
    from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
    from multiprocessing import get_context
    import numpy as np, pandas as pd, torch, xarray as xr
    from huggingface_hub import hf_hub_download
    from earthformer.datasets.earthnet.earthnet21x_dataloader import EarthNet2021xTestDataset
    from train_cuboid_earthnet import CuboidEarthNet2021PLModule
    import eval as authors_eval
    t0 = time.time()
    files = sorted(f for f in json.loads(Path("/a6/files.json").read_text()) if f.startswith(f"ood-t_chopped/{name}/"))
    assert len(files) == 238
    files = files[:limit or None]

    def fetch(f):
        for k in range(6):
            try:
                return hf_hub_download("earthnet2021/greenearthnet", f, repo_type="dataset", local_dir="/tmp/d", local_dir_use_symlinks=False)
            except Exception:
                if k == 5:
                    raise
                time.sleep(random.uniform(5, 15) * 2 ** k)
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(fetch, files))
    t1 = time.time()
    module = CuboidEarthNet2021PLModule(total_num_steps=None, save_dir="/tmp/ef", oc_file=f"{SCRIPTS}/earthformer_earthnet_v1.yaml")
    state = torch.load("/v/earthformer_earthnet2021.pt", map_location="cpu", weights_only=True)
    module.torch_nn_module.load_state_dict(state)  # strict: every weight must match
    module = module.cuda().eval()
    c = module.oc.dataset
    ds = EarthNet2021xTestDataset(subset_name="iid", data_dir=f"/tmp/d/ood-t_chopped/{name}", layout=c.layout, static_layout=c.static_layout,
                                  highresstatic_expand_t=c.highresstatic_expand_t, mesostatic_expand_t=c.mesostatic_expand_t, meso_crop=None, fp16=False)
    assert len(ds) == len(files)
    jobs = []
    for i, sample in enumerate(torch.utils.data.DataLoader(ds, batch_size=1, num_workers=3)):
        with torch.no_grad():
            pred = module({k: torch.nan_to_num(v.float()).cuda() for k, v in sample.items()})[0].cpu().numpy()[0]  # T H W C: B02, B03, B04, B8A
        path = Path(ds.nc_path_list[i])
        with xr.open_dataset(path) as t:
            time_ = t.time.isel(time=slice(4, None, 5)).isel(time=slice(10, 30))
            out = xr.Dataset({"ndvi_pred": (("time", "lat", "lon"), (pred[..., 3] - pred[..., 2]) / (pred[..., 3] + pred[..., 2] + 1e-8))},
                             coords={"time": time_.values, "lat": t.lat.values, "lon": t.lon.values})
        p = Path("/tmp/p") / name / path.name
        p.parent.mkdir(parents=True, exist_ok=True)
        out.to_netcdf(p, encoding={"ndvi_pred": {"dtype": "float32"}})
        jobs.append((path, p, "ndvi_pred"))
    t2 = time.time()
    with ProcessPoolExecutor(4, mp_context=get_context("spawn")) as ex:
        df = pd.concat(ex.map(authors_eval.score_from_args, jobs)).reset_index()
    d = Path("/v/pilot" if limit else "/v/scores/ood-t_chopped")
    d.mkdir(parents=True, exist_ok=True)
    df.to_parquet(d / f"scores_en21x_{name}.parquet", compression="snappy")
    vol.commit()
    return {"season": name, "cubes": len(jobs), "rows": len(df), "R2": round(float((df.r**2).mean()), 3), "rmse": round(float(df.rmse.mean()), 3),
            "sec": [round(b - a) for a, b in ((t0, t1), (t1, t2), (t2, time.time()))]}


@app.function(cpu=2.0, memory=16 * 1024, timeout=6 * 3600, volumes={"/v": vol, "/a6": a6})
def drive(limit):
    import eval as authors_eval
    print(weights.remote(), flush=True)
    vol.reload()
    for r in season.map(SEASONS, [limit] * 8, order_outputs=False):
        print(r, flush=True)
    if not limit:
        vol.reload()
        m = authors_eval.summarize_scores("/v/scores/ood-t_chopped", compare_dir="/a6/published_settings/scores/climatology/ood-t_chopped", verbose=False)
        vol.commit()
        print({k: round(float(m[k]), 4) for k in ("R2", "rmse", "nse", "biasabs", "gain_outperform", "rmse_0_5")}, flush=True)
    print("FINISHED", flush=True)


@app.function(volumes={"/v": vol})
def collect():
    return Path("/v/scores/ood-t_chopped/metrics_en21x.csv").read_text()


@app.local_entrypoint()
def main(mode: str = "run", limit: int = 0, out: str = "metrics_en21x.csv"):
    if mode == "collect":
        Path(out).write_text(collect.remote(), newline="\n")
    else:
        call = drive.spawn(limit)
        print("started", call.object_id, "- follow it with: modal app logs", app.app_id)
