"""Earthformer retrained on GreenEarthNet (weights of Gao et al., branch earthnet2021x of gaozhihan/earth-forecasting-transformer):
predict NDVI for one test split and write the predictions in the format of earthnet-models-pytorch's test step
(variable ndvi_pred, 20 target steps, same time, lat and lon), so the authors' eval.py scores them unchanged.
Usage: ef_predict.py SPLIT NAME [BATCH]"""
import os
import sys
from pathlib import Path

import torch
import xarray as xr
from torch.utils.data import DataLoader

ROOT = Path("/workspace/geo")
EF = ROOT / "earth-forecasting-transformer"
SCRIPT_DIR = EF / "scripts/cuboid_transformer/earthnet2021x/cond_weather_data"
sys.path.insert(0, str(EF / "src"))
sys.path.insert(0, str(SCRIPT_DIR))
from train_cuboid_earthnet2021x import CuboidEarthNet2021xPLModule  # noqa: E402
from earthformer.datasets.earthnet.earthnet21x_dataloader import EarthNet2021XDataset  # noqa: E402

split, name = sys.argv[1], sys.argv[2]
batch = int(sys.argv[3]) if len(sys.argv) > 3 else 2

# the configuration the authors' --pretrained option uses
module = CuboidEarthNet2021xPLModule(total_num_steps=1, oc_file=str(SCRIPT_DIR / "earthformer_earthnet2021x_cond_v1.yaml"),
                                     save_dir=str(ROOT / "out/ef_tmp"))
state = torch.load(ROOT / "ef_weights/earthformer_earthnet2021x_cond.pt", map_location="cpu")
module.torch_nn_module.load_state_dict(state)  # strict: every weight must match
module = module.cuda().eval()

ds = EarthNet2021XDataset(folder=ROOT / "data/greenearthnet" / split, fp16=False,
                          dl_cloudmask=bool(module.oc.dataset.dl_cloudmask))
print(f"dataset has {len(ds)} samples, layout {module.layout}, channels {module.channels}")
dl = DataLoader(ds, batch_size=batch, num_workers=int(os.environ.get('EF_WORKERS', '4')), shuffle=False)
pred_dir = ROOT / "out/preds" / name / split
n = 0
with torch.no_grad():
    for b in dl:
        gpu = {"dynamic": [t.cuda() for t in b["dynamic"]], "dynamic_mask": [t.cuda() for t in b["dynamic_mask"]],
               "static": [t.cuda() for t in b["static"]], "static_mask": []}
        pred_seq = module(gpu)[0]                          # N T H W C, channels (NDVI, B02, B03, B04, B8A)
        ndvi = pred_seq[..., 0].float().cpu().numpy()      # N T H W
        for j, fp in enumerate(b["filepath"]):
            fp = Path(fp)
            targ = xr.open_dataset(fp)
            time = targ.time.isel(time=slice(4, None, 5)).isel(time=slice(10, 30))
            out = xr.Dataset({"ndvi_pred": xr.DataArray(ndvi[j], coords={"time": time, "lat": targ.lat, "lon": targ.lon},
                                                         dims=["time", "lat", "lon"])})
            path = pred_dir / fp.parent.stem / fp.name
            path.parent.mkdir(parents=True, exist_ok=True)
            out.to_netcdf(path, encoding={"ndvi_pred": {"dtype": "float32"}})
            targ.close()
            n += 1
print(f"wrote {n} predictions to {pred_dir}")
