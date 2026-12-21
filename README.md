# GeoAI drought prediction

Course project (AI4EO, GeoAI in Agriculture): study and reproduce a recent AI paper on vegetation and drought, using Earth observation data.

**Paper:** Benson et al., *Multi-modal learning for geospatial vegetation forecasting* (GreenEarthNet / Contextformer), CVPR 2024.

## Repository layout

| Path | Contents |
|---|---|
| [paper/](paper/) | The paper PDF, a plain-language explanation and reading notes |
| [presentation/prep.md](presentation/prep.md) | 5-minute talk outline, likely questions, checklist |
| [milestone1/milestone1_paper_selection.pdf](milestone1/milestone1_paper_selection.pdf) | Milestone 1 submission: paper selection and justification |
| [reproduction/](reproduction/) | Colab notebook and results: pretrained Contextformer on the OOD-t test set, with and without weather |

## Plan

| Date | Deliverable | Status |
|---|---|---|
| 15 Dec 2026 | Paper selection | Done, approved |
| 29 Dec 2026 | 2–4 page LaTeX summary (our own writing) + 5-minute talk | In progress |
| 12 Jan 2027 | LaTeX reproduction report | Not started |

Reproduction steps:

1. Set up the environment (Python 3.10, PyTorch 1.13.1, Lightning 1.7.7) on Kaggle or Colab.
2. Download the OOD-t and Val test sets and the pretrained weights.
3. Run `test.py` + `eval.py` for Contextformer (3 seeds), then ConvLSTM, PredRNN, SimVP and the no-weather ablations.
4. Approximate the climatology and previous-year baselines; compare everything with the paper's Table 2.
5. If time allows: compare summer 2022 (drought) with summer 2021.

Done so far (see [reproduction/](reproduction/)): steps 1 and 2 for OOD-t on Colab, and step 3 for Contextformer (3 seeds) and its no-weather models.
