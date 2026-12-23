"""A8 on Modal (CPU): Table 1, the cloud mask on the 975 test images of CloudSEN12 (high-quality labels).

Nothing is trained: the authors' published weights are scored. The masks they compare with (Sen2Cor, FMask, KappaMask)
come with the dataset. Returns only pixel counts per image; a8_table1.py turns them into the table.
Needs `pip install "modal<1.7"`. Run from the repo root:  modal run 03_reproduction/modal/a8_cloudmask.py
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("MODAL_IMAGE_BUILDER_VERSION", "2025.06")
import modal

sys.path.insert(0, str(Path(__file__).parent))
from a6_speed_test import WEIGHTS, base

REPO, N, SIDE = "csaybar/CloudSEN12-high", 975, 512
WEIGHTS_13 = "mobilenetv2_l2a_all.pth"
RGBN = ["B2", "B3", "B4", "B8A"]
ALL13 = ["B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8A", "B9", "B11", "B12", "AOT", "WVP"]  # order in earthnet-minicuber
MASKS = ["sen2cor", "fmask", "kappamask_L2A"]
CKPT = Path.home() / ".cache/torch/hub/checkpoints"
image = base.env({"HF_HUB_DISABLE_PROGRESS_BARS": "1"})
for w in (WEIGHTS, WEIGHTS_13):
    if not modal.is_local() or (CKPT / w).exists():
        image = image.add_local_file(CKPT / w, f"/root/weights/{w}")
image = image.add_local_file("03_reproduction/modal/a6_speed_test.py", "/root/a6_speed_test.py")
app = modal.App("greenearthnet-a8-cloudmask", image=image)


@app.function(cpu=8.0, memory=16 * 1024, timeout=3600)
def score(limit=N):
    import io, time
    from concurrent.futures import ThreadPoolExecutor
    import numpy as np
    import segmentation_models_pytorch as smp
    import torch
    from huggingface_hub import hf_hub_download
    t0 = time.time()
    torch.set_num_threads(8)
    models = {"unet_rgbnir": (WEIGHTS, RGBN), "unet_13bands": (WEIGHTS_13, ALL13)}
    models = {k: v for k, v in models.items() if Path(f"/root/weights/{v[0]}").exists()}
    bands = ALL13 if "unet_13bands" in models else RGBN
    files = [f"test/L2A_{b}.dat" for b in bands] + [f"test/LABEL_{m}.dat" for m in ["manual_hq"] + MASKS]

    def fetch(f):
        for k in range(5):
            try:
                return hf_hub_download(REPO, f, repo_type="dataset", local_dir="/tmp/c", local_dir_use_symlinks=False)
            except Exception:
                if k == 4:
                    raise
                time.sleep(10 * 2 ** k)
    with ThreadPoolExecutor(6) as ex:
        paths = dict(zip(files, ex.map(fetch, files)))
    print(f"downloaded {len(files)} files in {time.time() - t0:.0f} s", flush=True)
    x = {b: np.memmap(paths[f"test/L2A_{b}.dat"], "int16", "r", shape=(N, SIDE, SIDE)) for b in bands}
    y = {m: np.memmap(paths[f"test/LABEL_{m}.dat"], "int8", "r", shape=(N, SIDE, SIDE)) for m in ["manual_hq"] + MASKS}
    # The images are 509 x 509 pixels, padded to 512 with zeros: find the padding from the data.
    empty = np.all([np.asarray(x[b]) == 0 for b in RGBN], axis=0)
    rows, cols = (~empty).any((0, 2)), (~empty).any((0, 1))
    r, c = (slice(int(np.flatnonzero(v)[0]), int(np.flatnonzero(v)[-1]) + 1) for v in (rows, cols))
    print("image area", r, c, "empty pixels inside", int(empty[:, r, c].sum()), flush=True)
    nets = {}
    for k, (w, b) in models.items():
        net = smp.Unet(encoder_name="mobilenet_v2", encoder_weights=None, classes=4, in_channels=len(b))
        net.load_state_dict(torch.load(f"/root/weights/{w}", map_location="cpu"))
        nets[k] = net.eval()
    out = {f"{k}_x_sen2cor": np.zeros((N, 4, 4, 12), "int32") for k in nets}
    out |= {m: np.zeros((N, 4, 256), "int32") for m in MASKS}
    out["area"] = np.array([r.start, r.stop, c.start, c.stop])
    for a in range(0, limit, 16):
        i = slice(a, min(a + 16, limit))
        ref = np.asarray(y["manual_hq"][i])[:, r, c].astype("int64")
        scl = np.asarray(y["sen2cor"][i])[:, r, c].astype("int64")
        assert ref.min() >= 0 and ref.max() <= 3 and scl.min() >= 0 and scl.max() <= 11, (ref.min(), ref.max(), scl.min(), scl.max())
        for k, net in nets.items():
            stack = np.stack([np.asarray(x[b][i]) / (65535 if b in ("AOT", "WVP") else 10000) for b in models[k][1]], 1).astype("float32")
            # reflect the image into the padding, as in training
            t = torch.from_numpy(stack[:, :, r, c])
            h, w = SIDE - t.shape[2], SIDE - t.shape[3]
            t = torch.nn.functional.pad(t, (w // 2, w - w // 2, h // 2, h - h // 2), mode="reflect")
            with torch.no_grad():
                p = net(t).argmax(1).numpy()[:, h // 2:SIDE - (h - h // 2), w // 2:SIDE - (w - w // 2)]
            for j in range(len(p)):
                out[f"{k}_x_sen2cor"][a + j] = np.bincount((ref[j] * 48 + p[j] * 12 + scl[j]).ravel(), minlength=192).reshape(4, 4, 12)
        for m in MASKS:
            v = np.asarray(y[m][i])[:, r, c].astype("uint8").astype("int64")
            for j in range(len(v)):
                out[m][a + j] = np.bincount((ref[j] * 256 + v[j]).ravel(), minlength=1024).reshape(4, 256)
        if a % 160 == 0:
            print(f"{i.stop}/{limit} images, {time.time() - t0:.0f} s", flush=True)
    buf = io.BytesIO()
    np.savez_compressed(buf, **out)
    return buf.getvalue()


@app.local_entrypoint()
def main(out: str = "a8_counts.npz", limit: int = N):
    data = score.remote(limit)
    Path(out).write_bytes(data)
    print("wrote", out, len(data), "bytes")
