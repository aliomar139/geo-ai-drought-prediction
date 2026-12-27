# GeoAI drought prediction

A course project by Ali, Hadi and Abdallah (AI4EO, GeoAI in Agriculture). We picked one recent paper on forecasting vegetation from satellite images and weather, and checked whether its results hold up when someone else runs them.

**The paper:** Benson et al., *Multi-modal learning for geospatial vegetation forecasting*, CVPR 2024. Its model, Contextformer, looks at 50 days of satellite images plus the weather and predicts how green each 20 m patch of land will be over the next 100 days. [Read it on arXiv](https://arxiv.org/abs/2303.16198) or see the [authors' code](https://github.com/vitusbenson/greenearthnet).

**What we found:** the results hold up. Contextformer scores R² 0.622 and RMSE 0.141 in our runs, against 0.62 and 0.14 in the paper. We checked every table and all figures with results except Fig. 6, which would have cost several hundred dollars to repeat. The [results page](03_reproduction/README.md) shows what matched and what didn't.

## Where to go

| You want to | Open |
|---|---|
| understand the paper without the jargon | [02_summary-and-talk/explained.md](02_summary-and-talk/explained.md) |
| follow the paper section by section | [02_summary-and-talk/paper-mirror.md](02_summary-and-talk/paper-mirror.md) |
| see how it links to our drought idea | [02_summary-and-talk/our-idea.md](02_summary-and-talk/our-idea.md) |
| see our results next to the paper's | [03_reproduction/README.md](03_reproduction/README.md) |
| know where our numbers differ, and why | [03_reproduction/findings/gaps.md](03_reproduction/findings/gaps.md) |
| run the main result yourself (free, in Colab) | [03_reproduction/README.md](03_reproduction/README.md#run-it-yourself) |
| check deadlines and what is left to do | [CONTEXT.md](CONTEXT.md) |

The numbered folders follow the course: `01_` choosing the paper, `02_` summary and talk, `03_` reproduction. Folders that start with `_` hold things all stages share. Coding agents start at [AGENTS.md](AGENTS.md).
