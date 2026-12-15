# Finalist papers

Two candidates remain for the course project. Everything else is in [../archive/](../archive/).

| | [Paper 0: Informed Learning for Drought Stress](0_Informed_Learning_explained.md) | [Paper 1: GreenEarthNet / Contextformer](1_GreenEarthNet_explained.md) |
|---|---|---|
| Venue | ECAI 2025 | CVPR 2024 |
| What it predicts | Yield, via crop water use (10 m drought-stress map as a by-product) | Vegetation greenness up to 100 days ahead, from weather |
| Fit to our drought topic | Direct | Indirect |
| Code | Public, needs 3 fixes + a scoring bug fix | Public, has its own eval script |
| Data | Authors' file is broken; rebuild from the ETH Swiss yield record (89 MB) | Public, 14 GB test set + 2.45 GB trained models |
| Compute | Laptop | GPU |
| Reproduction risk | Medium (rebuild ~3–5 days if the CSVs have coordinates and dates) | Low |
| Report material | Lots: scoring bug, leaky split, collapse on unseen years | Less: mostly works as published |

**Decision rule:** download the ETH zip and check `Cereals_yield_tot.csv` for coordinate and date columns. If they're there, paper 0. If not, paper 1.

Files:

- PDFs: `0_…pdf`, `1_…pdf`
- Course-template summaries: [summaries/](summaries/) (Word; AI-assisted reading notes, marked as such)
- Plain-language explanations: the two `*_explained.md` files linked above
- Reproduction check of paper 0's code: [../notes/yield-loss-reproduction.md](../notes/yield-loss-reproduction.md)
