"""What the paper plots in Fig. 10, read from the vector lines of the PDF (task A9).

  python 03_reproduction/figures/fig10_paper_check.py        # needs pymupdf and the tower file in data/icos/
Shows that the R2 printed in the figure is the squared correlation, and that the measured curve is the daytime GPP product
averaged over the previous 30 days.
"""
import numpy as np
import pandas as pd
import pymupdf

from fig10_carbon import HERE, r2, tower

PDF = HERE.parents[1] / "_shared/paper/GreenEarthNet_Contextformer_Benson2024_arXiv2303.16198.pdf"
START, X0, X1, Y0, Y20 = pd.Timestamp("2017-01-01"), 336.32, 471.20, 162.74, 76.27  # axis ticks: 2017-01, 2021-07, GPP 0 and 20
COLORS = {"measured": (0.17, 0.63, 0.17), "observed": (0.12, 0.47, 0.71), "forecast": (1.0, 0.5, 0.05)}


def curves():
    out = {}
    for d in pymupdf.open(PDF)[17].get_drawings():
        for name, color in COLORS.items():
            if d["type"] == "s" and d["rect"].x0 > 325 and len(d["items"]) > 10 and tuple(round(c, 2) for c in d["color"]) == color:
                xy = np.array([tuple(d["items"][0][1])] + [tuple(i[2]) for i in d["items"]])
                days = np.round((xy[:, 0] - X0) / (X1 - X0) * (pd.Timestamp("2021-07-01") - START).days)
                out[name] = pd.Series((Y0 - xy[:, 1]) / (Y0 - Y20) * 20, START + pd.to_timedelta(days, unit="D")).groupby(level=0).last()
    return out


if __name__ == "__main__":
    c = curves()
    daily = {k: v.resample("D").mean().interpolate() for k, v in c.items()}
    a, b = daily["measured"]["2020-01":"2021-04"], daily["observed"]["2020-01":"2021-04"]
    print("observed NDVI, 2020-01 to 2021-04: usual R2 %.2f, squared correlation %.2f (printed: 0.53)" % r2(a.values, b.values))
    f = c["forecast"]
    o = daily["measured"].reindex(f.index)
    print("forecast, May to July 2021:        usual R2 %.2f, squared correlation %.2f (printed: 0.21)" % r2(o.values, f.values))
    print("forecast RMSE per 25 days:", [round(float(np.sqrt(((f - o) ** 2).iloc[i:i + 5].mean())), 1) for i in (0, 5, 10, 15)])
    t = tower().rolling(30).mean().reindex(daily["measured"].index)
    for v in t:
        print("measured curve against the 30-day mean of", v, "correlation %.4f, RMSE %.2f" % (t[v].corr(daily["measured"]), float(np.sqrt(((t[v] - daily["measured"]) ** 2).mean()))))
