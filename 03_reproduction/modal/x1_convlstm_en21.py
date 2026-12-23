"""X1 on Modal: the two other EarthNet2021 models of Table 2, ConvLSTM and SGED-ConvLSTM, on OOD-t.

Weights and model code come from the repositories the paper names: dcodrut/weather2land and rudolfwilliam/satellite_image_forecasting.
The authors' own converter (earthnet.load_en21x_as_npz) turns each cube into the old EarthNet2021 format; the input steps
follow each repository's data loader. The scores come from the authors' eval.py.
How SGED-ConvLSTM was fed on the new cubes is not published, so it runs twice:
  sged      the mask channel holds clouds only, which is all the converter gives (main result)
  sged_scl  the mask channel also marks pixels that Sentinel-2's scene map does not call vegetation, as in its training code
sg and sg_scl are the same for the smaller SGConvLSTM in that repository.
Needs `pip install "modal<1.7"` and the A6 scores in the volume "greenearthnet-a6". Run from the repo root:
  modal run --detach 03_reproduction/modal/x1_convlstm_en21.py --mode run --limit 4   # pilot: 4 cubes per season
  modal run --detach 03_reproduction/modal/x1_convlstm_en21.py --mode run
  modal run          03_reproduction/modal/x1_convlstm_en21.py --mode collect --out 03_reproduction/results
"""
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("MODAL_IMAGE_BUILDER_VERSION", "2025.06")
import modal

sys.path.insert(0, str(Path(__file__).parent))
from x1_earthformer_en21 import SEASONS, a6, image as base, vol

W2L, SGF = "688cdd942031508c556d1846d7259e80c24d993a", "86d81435f167812983e5e4a62c5d1f29a3ba470a"
CKPT = {"convlstm": "/root/w2l/code/data/experiments/conv_lstm/version_0/checkpoints/Epoch-epoch=58-ENS-EarthNetScore=0.3247.ckpt",
        "sged": "/root/sgf/trained_models/SGEDConvLSTM.ckpt", "sg": "/root/sgf/trained_models/SGConvLSTM.ckpt"}
VARIANTS = ["convlstm", "sged", "sged_scl", "sg", "sg_scl"]
PARTS = "/root/sgf/drought_impact_forecasting/models"


def only(repo, commit, folder, paths):
    return (f"git clone -q --filter=blob:none --no-checkout https://github.com/{repo}.git {folder} && cd {folder} && "
            f"git checkout -q {commit} -- {' '.join(paths)}")


image = (
    base.run_commands(
        only("dcodrut/weather2land", W2L, "/root/w2l", ["code/src/models/pt_convlstm", "code/utils", "code/data/experiments/conv_lstm"]),
        only("rudolfwilliam/satellite_image_forecasting", SGF, "/root/sgf", ["drought_impact_forecasting", "trained_models"]),
        # import the model files only, not the training code around them
        f"truncate -s 0 {PARTS}/__init__.py {PARTS}/../__init__.py {PARTS}/model_parts/__init__.py {PARTS}/utils/__init__.py",
    )
    .env({"PYTHONPATH": "/root/authors:/root/w2l/code:/root/w2l/code/src/models/pt_convlstm:/root/sgf"})
    .run_commands("python -c 'import eval; from model.conv_lstm.conv_lstm_en import ConvLSTMen; "
                  "from drought_impact_forecasting.models.model_parts.AutoencLSTM import AutoencLSTM; from earthnet import load_en21x_as_npz'")
    .add_local_file("03_reproduction/modal/x1_earthformer_en21.py", "/root/x1_earthformer_en21.py")
)
app = modal.App("greenearthnet-x1-convlstm", image=image)


def read_weights(path):
    """torch.load for tensors and plain values only. torch 1.13's own safe mode cannot read the decimal numbers in these files;
    any class other than those of a tensor becomes an empty placeholder, so nothing in the file can run code."""
    import pickle, types
    import torch
    allowed = {("collections", "OrderedDict"), ("torch._utils", "_rebuild_tensor_v2"), ("torch._utils", "_rebuild_parameter"),
               ("torch", "FloatStorage"), ("torch", "LongStorage"), ("torch", "DoubleStorage"), ("torch", "IntStorage")}

    class Placeholder(dict):
        def __init__(self, *a, **k):
            super().__init__()

        def __setstate__(self, state):
            pass

    class Safe(pickle.Unpickler):
        def find_class(self, module, name):
            if (module, name) in allowed:
                return super().find_class(module, name)
            print("not loaded from the checkpoint:", module, name)
            return Placeholder
    return torch.load(path, map_location="cpu", pickle_module=types.SimpleNamespace(Unpickler=Safe, load=lambda f, **k: Safe(f, **k).load(), __name__="safe"))


def build(name):
    """Build the network from the shapes of its weights; the strict load then proves that every weight fits."""
    import argparse
    import torch
    from drought_impact_forecasting.models.model_parts.AutoencLSTM import AutoencLSTM
    from drought_impact_forecasting.models.model_parts.Conv_LSTM import Conv_LSTM
    from model.conv_lstm.conv_lstm_en import ConvLSTMen
    state = read_weights(CKPT[name])["state_dict"]
    state = {k[len("model."):]: v for k, v in state.items() if k.startswith("model.")}
    if name == "convlstm":
        net = ConvLSTMen(argparse.Namespace(use_clim_vars=True, use_dem_as_dynamic=True, context_length=10, target_length=20,  # conv_lstm.yaml
                                            args=dict(input_size=(128, 128), hidden_dim=32, num_layers=3, kernel_size=(3, 3), batch_first=False, bias=True, use_bn=False)))
    else:
        cells = "ENC" if any(k.startswith("ENC") for k in state) else "cell_list"
        cc, ll = state[f"{cells}.0.conv_cc.weight"], state.get(f"{cells}.0.conv_ll.weight")
        hidden = cc.shape[1] - 11
        net = (AutoencLSTM if cells == "ENC" else Conv_LSTM)(
            input_dim=11, output_dim=4, hidden_dims=hidden, big_mem=cc.shape[0] == 4 * hidden, kernel_size=cc.shape[-1],
            memory_kernel_size=ll.shape[-1] if ll is not None else 5, dilation_rate=1, img_width=128, img_height=128,
            layer_norm_flag=any("layer_norm" in k for k in state), baseline="last_frame",  # config/Training.json
            num_layers=len({k.split(".")[1] for k in state if k.startswith(cells)}), peephole=ll is not None)
    net.load_state_dict(state)
    print(name, type(net).__name__, "parameters", sum(p.numel() for p in net.parameters()), flush=True)
    return net.cuda().eval()


def inputs(path):
    """One cube as each repository's data loader would deliver it."""
    import numpy as np, xarray as xr
    from earthnet import load_en21x_as_npz
    z = load_en21x_as_npz(str(path))
    img, cloud = z["highresdynamic"][:, :, :4].astype("float32"), np.nan_to_num(z["highresdynamic"][:, :, 4].astype("float32"), nan=1.0)
    dem = np.nan_to_num(z["highresstatic"].astype("float32"))
    day = np.nan_to_num(z["mesodynamic"][39, 39].astype("float32"))  # variable, day: the same value everywhere on the weather grid
    with xr.open_dataset(path) as t:
        not_veg = (t.s2_SCL.isel(time=slice(4, None, 5)).transpose("lat", "lon", "time").values != 4).astype("float32")
    # weather2land
    w2l = (np.clip(np.nan_to_num(img), 0, 1).transpose(3, 2, 0, 1), np.broadcast_to(day.T[:, :, None, None], (150, 5, 80, 80)).copy(), dem.transpose(2, 0, 1))
    # satellite_image_forecasting: 5-day weather (mean, mean, mean, min, max), moved one image forward, last one empty
    five = day.reshape(5, 30, 5)
    w = np.stack([five[0].mean(1), five[1].mean(1), five[2].mean(1), five[3].min(1), five[4].max(1)])
    w = np.concatenate([w[:, 1:], np.zeros((5, 1), "float32")], 1)

    def stack(mask):
        return np.concatenate([np.nan_to_num(img), mask[:, :, None], np.repeat(dem[..., None], 30, -1),
                               np.broadcast_to(w, (128, 128, 5, 30))], 2).transpose(2, 0, 1, 3).astype("float32")
    return w2l, stack(cloud), stack(np.maximum(cloud, not_veg))


@app.function(gpu="T4", cpu=8.0, memory=16 * 1024, timeout=2 * 3600, max_containers=8, volumes={"/v": vol, "/a6": a6})
def season(name, limit):
    import random, time
    from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
    from multiprocessing import get_context
    import numpy as np, pandas as pd, torch, xarray as xr
    from huggingface_hub import hf_hub_download
    import eval as authors_eval
    t0 = time.time()
    files = sorted(f for f in json.loads(Path("/a6/files.json").read_text()) if f.startswith(f"ood-t_chopped/{name}/"))
    assert len(files) == 238
    files = files[:limit or None]

    def fetch(f):
        for k in range(6):
            try:
                return Path(hf_hub_download("earthnet2021/greenearthnet", f, repo_type="dataset", local_dir="/tmp/d", local_dir_use_symlinks=False))
            except Exception:
                if k == 5:
                    raise
                time.sleep(random.uniform(5, 15) * 2 ** k)
    with ThreadPoolExecutor(8) as ex:
        paths = list(ex.map(fetch, files))
    t1 = time.time()
    nets = {k: build(k) for k in CKPT}
    jobs, odd = {v: [] for v in VARIANTS}, {v: [] for v in VARIANTS}
    with ProcessPoolExecutor(6, mp_context=get_context("spawn")) as ex:
        for path, (w2l, plain, scl) in zip(paths, ex.map(inputs, paths)):
            with xr.open_dataset(path) as t:
                coords = {"time": t.time.isel(time=slice(4, None, 5)).isel(time=slice(10, 30)).values, "lat": t.lat.values, "lon": t.lon.values}
            for v in VARIANTS:
                with torch.no_grad():
                    if v == "convlstm":
                        im, md, dem = (torch.from_numpy(a)[None].cuda() for a in w2l)
                        p = nets[v]({"dynamic": [im[:, :10], md], "static": [dem]})[0][0]  # T C H W
                    else:
                        x = torch.from_numpy(scl if v.endswith("_scl") else plain)[None].cuda()
                        p = nets[v.split("_")[0]](x[..., :10], non_pred_feat=x[:, 5:, :, :, 10:], prediction_count=20)[0][0].permute(3, 0, 1, 2)
                p = p.float().cpu().numpy()
                assert p.shape == (20, 4, 128, 128) and np.isfinite(p).all()
                ndvi = (p[:, 3] - p[:, 2]) / (p[:, 3] + p[:, 2] + 1e-8)  # equation 3 of the paper
                odd[v].append(float((np.abs(ndvi) > 1).mean()))
                q = Path("/tmp/p") / v / name / path.name
                q.parent.mkdir(parents=True, exist_ok=True)
                xr.Dataset({"ndvi_pred": (("time", "lat", "lon"), ndvi)}, coords=coords).to_netcdf(q, encoding={"ndvi_pred": {"dtype": "float32"}})
                jobs[v].append((path, q, "ndvi_pred"))
        t2, out = time.time(), {}
        for v in VARIANTS:
            df = pd.concat(ex.map(authors_eval.score_from_args, jobs[v])).reset_index()
            d = Path("/v/pilot" if limit else "/v/scores") / v / "ood-t_chopped"
            d.mkdir(parents=True, exist_ok=True)
            df.to_parquet(d / f"scores_en21x_{name}.parquet", compression="snappy")
            out[v] = {"R2": round(float((df.r**2).mean()), 3), "rmse": round(float(df.rmse.mean()), 3), "outside -1..1": round(float(np.mean(odd[v])), 5)}
    vol.commit()
    return {"season": name, "cubes": len(paths), "sec": [round(b - a) for a, b in ((t0, t1), (t1, t2), (t2, time.time()))], **out}


@app.function(cpu=2.0, memory=16 * 1024, timeout=6 * 3600, volumes={"/v": vol, "/a6": a6})
def drive(limit):
    import eval as authors_eval
    for r in season.map(SEASONS, [limit] * 8, order_outputs=False):
        print(r, flush=True)
    if not limit:
        vol.reload()
        for v in VARIANTS:
            m = authors_eval.summarize_scores(f"/v/scores/{v}/ood-t_chopped", compare_dir="/a6/published_settings/scores/climatology/ood-t_chopped", verbose=False)
            print(v, {k: round(float(m[k]), 4) for k in ("R2", "rmse", "nse", "biasabs", "gain_outperform", "rmse_0_5")}, flush=True)
        vol.commit()
    print("FINISHED", flush=True)


@app.function(volumes={"/v": vol})
def collect():
    return {v: Path(f"/v/scores/{v}/ood-t_chopped/metrics_en21x.csv").read_text() for v in VARIANTS}


@app.local_entrypoint()
def main(mode: str = "run", limit: int = 0, out: str = "."):
    if mode == "collect":
        for v, text in collect.remote().items():
            (Path(out) / f"{v}_en21_seed0_ood-t_chopped_metrics_en21x.csv").write_text(text, newline="\n")
    else:
        call = drive.spawn(limit)
        print("started", call.object_id, "- follow it with: modal app logs", app.app_id)
