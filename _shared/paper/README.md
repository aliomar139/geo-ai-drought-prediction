# The paper: GreenEarthNet / Contextformer

Benson et al., "Multi-modal learning for geospatial vegetation forecasting", CVPR 2024. [arXiv 2303.16198](https://arxiv.org/abs/2303.16198) · [code](https://github.com/vitusbenson/greenearthnet) · [weights (Zenodo)](https://doi.org/10.5281/zenodo.10793870)

Forecasts vegetation greenness (NDVI) at 20 m up to 100 days ahead across Europe, from 50 days of Sentinel-2 history plus weather.

| File | What it is |
|---|---|
| [GreenEarthNet_Contextformer_Benson2024_arXiv2303.16198.pdf](GreenEarthNet_Contextformer_Benson2024_arXiv2303.16198.pdf) | The paper |
| [explained.md](../../02_summary-and-talk/explained.md) | Plain-language walkthrough: aim, approach, inputs/outputs, architecture, data, reproduction needs, glossary |
| [paper-mirror.md](../../02_summary-and-talk/paper-mirror.md) | The paper section by section, in plain words, for reading instead of or next to the PDF |
| [GreenEarthNet_Contextformer_summary.docx](GreenEarthNet_Contextformer_summary.docx) | Course-template reading notes (AI-assisted, marked as such; not the graded summary) |

## At a glance

| | |
|---|---|
| Link to our drought topic | Forecasts how vegetation responds to weather, including dry and hot spells |
| Code | Public; `test.py` + `eval.py` reproduce the paper's metrics |
| Data | Public, no accounts: main test set (OOD-t) 6.3 GB, pretrained weights 2.45 GB |
| Compute | One GPU for inference (a 15 GB T4 is enough); old stack: Python 3.10, PyTorch 1.13, Lightning 1.7.7 |
| Our reproduction | [Results at a glance](../../03_reproduction/README.md) |
| Headline result | R² 0.62 / RMSE 0.14 on unseen years 2021–22; climatology R² 0.58; beats it on 66.8% of minicubes |
| Reproduction caveat | Climatology and previous-year baselines need full multi-year cubes that aren't public; we rebuilt them, and our baselines match the paper |
| Our extension | [Drought check](../../03_reproduction/findings/drought_check.md): 2022 against 2021. What it means for our topic: [our-idea.md](../../02_summary-and-talk/our-idea.md) |
