"""Table 1 from the pixel counts of a8_cloudmask.py:  python 03_reproduction/modal/a8_table1.py a8_counts.npz <output.csv>

A pixel is "faulty" if it is thick cloud, thin cloud or cloud shadow, and all pixels of the 975 images are pooled. The
paper does not state its definition; this one brings its three baselines within 0.02 of the published numbers.
The 95% interval of F1 comes from drawing the 975 images again 2,000 times.
"""
import sys

import numpy as np
import pandas as pd

z = np.load(sys.argv[1])
unet = z["unet_rgbnir_x_sen2cor"].astype("int64")  # image, label, UNet class, Sen2Cor class
label_scl = unet.sum(2)
# codes that mean cloud or shadow, from the README of CloudSEN12
tables = {
    "Sen2Cor": (label_scl, [3, 8, 9, 10]),
    "FMask": (z["fmask"].astype("int64"), [2, 4]),
    "KappaMask": (z["kappamask_L2A"].astype("int64"), [2, 3, 4]),
    "UNet RGBNir": (unet.sum(3), [1, 2, 3]),
}
rows = {}
for name, (count, bad) in tables.items():
    flagged = np.zeros(count.shape[2], bool)
    flagged[bad] = True
    rows[name] = count[:, :, flagged].sum(2), count[:, :, ~flagged].sum(2)
for name, usable in {"UNet+Sen2CorSnow (as used in the scores)": [1, 2, 4, 5, 6, 7], "UNet+snow class only": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]}.items():
    clear = unet[:, :, 0][:, :, usable].sum(2)
    rows[name] = unet.sum((2, 3)) - clear, clear
paper = {"Sen2Cor": (0.83, 0.60, 0.70), "FMask": (0.85, 0.85, 0.85), "KappaMask": (0.74, 0.88, 0.81), "UNet RGBNir": (0.91, 0.90, 0.90),
         "UNet+Sen2CorSnow (as used in the scores)": (0.83, 0.93, 0.88)}
draw = np.random.default_rng(0).multinomial(975, np.full(975, 1 / 975), size=2000)
out = []
for name, (yes, no) in rows.items():
    tp, fp, fn = yes[:, 1:].sum(1), yes[:, 0], no[:, 1:].sum(1)
    f1 = 2 * (draw @ tp) / (2 * (draw @ tp) + draw @ fp + draw @ fn)
    tp, fp, fn = tp.sum(), fp.sum(), fn.sum()
    p = paper.get(name, (np.nan,) * 3)
    out.append([name, tp / (tp + fp), tp / (tp + fn), 2 * tp / (2 * tp + fp + fn), *np.quantile(f1, [0.025, 0.975]), *p])
df = pd.DataFrame(out, columns=["mask", "precision", "recall", "f1", "f1_low", "f1_high", "paper_precision", "paper_recall", "paper_f1"]).round(3)
df.to_csv(sys.argv[2], index=False)
print(df.to_string())
