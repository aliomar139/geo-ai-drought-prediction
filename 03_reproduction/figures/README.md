# figures: our versions of the paper's figures

What each figure shows, and how it compares with the paper, is in [../findings/figures.md](../findings/figures.md) unless the table says otherwise. Every script explains its inputs in its first lines.

| Figure | Script | Input |
|---|---|---|
| `fig3_oradea.png` | `fig3_oradea.py` | One test cube and our prediction (on Drive) |
| `fig5_season_landcover.png`, `fig7b_landform.png` and their `.csv` | `fig5_fig7b_skill.py` | Per-pixel scores (on Drive) |
| `fig7a_map.png`, `fig8_landcover_maps.png` | `location_means.py`, then `fig7a_fig8_maps.py` | Per-pixel scores (on Drive); `location_means_seed42.csv` is the step in between |
| `fig9_outperformance.png` ([main_test.md](../findings/main_test.md)) | `fig9_outperformance.py` | Output of `../local/run_outperformance.py` |
| `fig10_carbon.png` ([cloudmask_and_carbon.md](../findings/cloudmask_and_carbon.md)) | `fig10_carbon.py` | Tower data and `../modal/a9_carbon.py` output, both in `data/icos/` |
| none, prints numbers | `fig10_paper_check.py` | The paper's PDF; reads the authors' curves out of Fig. 10 |
| `drought_cropland.png` ([drought_check.md](../findings/drought_check.md)) | `drought_cropland.py` | Test cubes and per-pixel scores on a pod (`../runpod/fix22.sh`); `--plot` redraws it from `../results/drought/` |

"On Drive" means the shared folder `greenearthnet-repro/`.
