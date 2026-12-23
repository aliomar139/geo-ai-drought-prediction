# Cloud mask and carbon uptake: Table 1, Fig. 10

**In short:** two side experiments. The authors' cloud detector beats the standard ones, as they claim. Estimating how much carbon a meadow takes up works only as an approximation, because the authors published no code for it.

## Cloud mask on CloudSEN12 (paper: Table 1), task A8

The authors' published cloud mask (UNet on red, green, blue and near-infrared) and the masks it is compared with, on the 975 test images of [CloudSEN12](https://huggingface.co/datasets/csaybar/CloudSEN12-high). Nothing was trained.

| Mask | Precision (paper / ours) | Recall (paper / ours) | F1 (paper / ours) |
|---|---|---|---|
| Sen2Cor | 0.83 / 0.85 | 0.60 / 0.60 | 0.70 / 0.71 |
| FMask | 0.85 / 0.86 | 0.85 / 0.85 | 0.85 / 0.86 |
| KappaMask (L2A) | 0.74 / 0.75 | 0.88 / 0.87 | 0.81 / 0.81 |
| UNet RGBNir | 0.91 / 0.95 | 0.90 / 0.91 | 0.90 / 0.93 |
| UNet + Sen2Cor snow | 0.83 / 0.82 | 0.93 / 0.94 | 0.88 / 0.87 |
| UNet 13 bands | 0.94 / not run | 0.92 / not run | 0.93 / not run |

- **Definition:** the paper does not say how it computes these scores. We call a pixel faulty if it is thick cloud, thin cloud or shadow, and pool all pixels. We chose this among several definitions because it brings the three existing masks within 0.02 of the paper. We did not use the UNet rows for the choice.
- **UNet + Sen2Cor snow:** a pixel is usable only if the UNet calls it clear and its Sen2Cor class is in the list used by the scoring code (1, 2, 4, 5, 6, 7). Dropping only the snow class gives 0.88 / 0.92 / 0.90, which is further from the paper.
- **Gap:** the UNet alone scores higher than in the paper (F1 0.930, 95% interval 0.924 to 0.937, paper 0.90). We do not know why. Our numbers are for the published weights and the current public version of the dataset; the paper may have used others.
- **Conclusion:** the paper's point holds. The UNet with four bands is clearly better than Sen2Cor and FMask, and adding the Sen2Cor classes finds more faulty pixels but removes more good ones.
- **Not run:** the 13-band UNet, because the authors' download server did not respond. GreenEarthNet has only four bands, so that mask is not used in the dataset.
- **Run:** 23 December 2026, Modal, 8 CPU cores, 3 minutes, with [modal/a8_cloudmask.py](../modal/a8_cloudmask.py) and [modal/a8_table1.py](../modal/a8_table1.py). Values: [results/table1_cloudmask.csv](../results/table1_cloudmask.csv).

## Carbon uptake at a flux tower (paper: Fig. 10), task A9, approximation

GPP is the carbon that plants take up. A line fitted between NDVI and the GPP measured at the Grillenburg tower (Germany) for 2017 to 2019 is used to estimate GPP later, first from observed NDVI, then from a PredRNN forecast. No code is published for this figure, so we rebuilt it from the text of supplement G.

| Result | Paper | Ours |
|---|---|---|
| From observed NDVI, January 2020 to April 2021, R² | 0.53 | 0.74 |
| From forecast NDVI, May to July 2021, R² | 0.21 | 0.07 |
| Forecast RMSE at 0–25 / 25–50 / 50–75 / 75–100 days | 1.0 / 3.0 / 2.5 / 5.0 | 1.2 / 4.2 / 3.1 / 5.6 |

![Measured and modelled carbon uptake at Grillenburg](../figures/fig10_carbon.png)

- **Match:** the conclusion of the paper holds. The forecast is useful for the first 25 days and poor after 75, the errors follow the same pattern over time, and the forecast curve has the same shape. The exact R² values differ: ours is higher with observed NDVI and lower with the forecast.
- **R² here is the squared correlation,** as the paper defines it. It ignores errors in level, so it flatters the forecast. With the other common definition (1 minus the error divided by the variance), the forecast scores -2.76 for us and -1.60 for the paper's own curve: worse than using the mean of the period.
- **How we know the paper's settings:** the text does not give the GPP product or the averaging. The figure in the PDF is made of vector lines, so [figures/fig10_paper_check.py](../figures/fig10_paper_check.py) reads the authors' curves. The measured one is the daytime product (`GPP_DT_VUT_REF`) averaged over the previous 30 days (correlation 0.9996), and the squared correlations of the curves are the printed 0.53 and 0.21.
- **First attempt:** before that check we used the nighttime product over 5 days and the other definition of R², which gave 0.50 and -2.04. It is kept as a row in [results/fig10_carbon.csv](../results/fig10_carbon.csv).
- **What remains open:** the authors' cube of the site, their gap filling and which PredRNN seed they show are not published. An exponential fit brings the forecast R² to 0.18 but makes the RMSE worse.
- **Why the forecast fails after June:** daily GPP falls sharply in mid-June 2021 and then recovers. The meadow was probably mown, which a weather-driven forecast cannot know.
- **Our choices:** grassland is class 30 of ESA WorldCover 2020, NDVI is interpolated in time, and the forecast is the mean of three PredRNN seeds.
- **Tower data:** ICOS, Bernhofer et al. (2022), station DE-Gri, [hdl.handle.net/11676/sk8HgEHpNDg28eGf_O4W5eqr](https://hdl.handle.net/11676/sk8HgEHpNDg28eGf_O4W5eqr), CC BY 4.0. The file is not in this repository.
- **Run:** 23 December 2026, Modal, with [modal/a9_carbon.py](../modal/a9_carbon.py) and [figures/fig10_carbon.py](../figures/fig10_carbon.py).
