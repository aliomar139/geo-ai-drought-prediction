"""Remove the Sentinel-2 processing-baseline offset from the 2022 OOD-t cubes (a check, not in the paper).

From 25 January 2022 (processing baseline 04.00), ESA adds 1000 to every L2A reflectance value, 0.1 after
scaling. earthnet-minicuber removes it only since 22 March 2023 (commit d8846ec, `correct_processing_baseline`),
and the published 2022 test cubes still carry it. This script
- measures, for every clear image of every cube, the 1st percentile of red reflectance over clear land
  (dark pixels: near 0.02 without the offset, near 0.12 with it), and writes a summary per season and date range;
- writes a copy of the four 2022 season folders with 0.1 subtracted from the four bands on dates from
  25 January 2022. Cloud masks, weather and all other variables are copied unchanged.

Usage: python fix_offset_2022.py SRC_SPLIT_DIR DST_SPLIT_DIR EVIDENCE_CSV
  SRC_SPLIT_DIR  .../greenearthnet/ood-t_chopped (all eight season folders)
  DST_SPLIT_DIR  where the corrected 2022 season folders go, e.g. data_fix/greenearthnet/ood-t_chopped
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

BANDS = ["s2_B02", "s2_B03", "s2_B04", "s2_B8A"]
START = np.datetime64("2022-01-25")
OFFSET = 0.1
MIN_CLEAR = 2000  # clear land pixels needed to use an image for the evidence


def handle(args):
    src, dst = args
    ds = xr.open_dataset(src).load()
    after = ds.time.values >= START
    clear = ((ds.s2_dlmask < 1) & ds.s2_SCL.isin([4, 5])).values  # SCL 4 vegetation, 5 bare soil
    red = ds.s2_B04.values
    ev = []
    for i in np.where(clear.reshape(len(ds.time), -1).sum(1) >= MIN_CLEAR)[0]:
        v = red[i][clear[i]]
        ev.append({"season": src.parent.name, "after_2022_01_25": bool(after[i]),
                   "red_p1": float(np.percentile(v, 1)),
                   "red_p1_corrected": float(np.percentile(v - OFFSET * after[i], 1))})
    if dst is not None:
        shift = xr.DataArray(np.where(after, OFFSET, 0.0).astype("float32"), dims="time", coords={"time": ds.time})
        enc = {}
        for b in BANDS:
            attrs = ds[b].attrs
            ds[b] = (ds[b] - shift).astype("float32")
            ds[b].attrs = attrs
            enc[b] = {"zlib": True, "complevel": 1, "dtype": "float32"}
        dst.parent.mkdir(parents=True, exist_ok=True)
        ds.to_netcdf(dst, encoding=enc)
    ds.close()
    return ev


def main(src, dst, evidence):
    jobs = [(f, dst / f.parent.name / f.name if f.parent.name.endswith("22") else None)
            for f in sorted(src.glob("*/*.nc"))]
    with ProcessPoolExecutor(max_workers=8) as pool:
        ev = [r for rows in pool.map(handle, jobs, chunksize=4) for r in rows]
    d = pd.DataFrame(ev)
    s = (d.groupby(["season", "after_2022_01_25"])
          .agg(images=("red_p1", "size"), red_p1_median=("red_p1", "median"),
               red_p1_corrected_median=("red_p1_corrected", "median"))
          .reset_index())
    s.to_csv(evidence, index=False, float_format="%.4f")
    print(s.round(4).to_string(index=False))
    print("cubes written:", len(list(dst.glob("*/*.nc"))))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
