# Figures 3, 5, 7 and 8

**In short:** our versions of the paper's maps and plots. They show the same patterns; the differences are listed under each figure. Fig. 9 is in [main_test.md](main_test.md) and Fig. 10 in [cloudmask_and_carbon.md](cloudmask_and_carbon.md).

## Figures 3, 5, 7 and 8, task A5

- **Fig. 3** ([figures/fig3_oradea.py](../figures/fig3_oradea.py)): the cube is `MJJ21/minicube_226_34TET_46.98_21.74`. Its dates and cloudy gaps are those of the paper's figure, and the values of the single pixel read the same. Our prediction (Contextformer-6M, seed 42) starts to fall about one to two weeks earlier than the one in the paper; the paper does not say which seed it shows.
- **Fig. 5** ([figures/fig5_fig7b_skill.py](../figures/fig5_fig7b_skill.py)): as in the paper, R² is lowest for July to September, and 2022 is mostly better than 2021 except in autumn. We draw box plots, the paper letter-value plots.
- **Fig. 7b** (same script): errors are similar for all landforms, as in the paper. The longer tail of large errors that the paper reports for flat terrain is not clear in ours.
- **Fig. 7a** ([figures/fig7a_fig8_maps.py](../figures/fig7a_fig8_maps.py)): R² of Contextformer-6M (seed 42) per location on OOD-t and OOD-st. As in the paper, northern France and the Balkans do well (median 0.71 and 0.65; all locations: 0.61), and Poland and the Alps do worse (0.51 and 0.48).
- **Fig. 8** (same script): PredRNN (seed 42) per land cover. Cropland is predicted best (median R² 0.65) and forest worst (0.56).
- The maps come from the last step of [a4_outperformance_colab.ipynb](../a4_outperformance_colab.ipynb); their data are in `figures/location_means_seed42.csv`.

![One cube near Oradea: target, prediction and difference](../figures/fig3_oradea.png)
![R² per season and land cover](../figures/fig5_season_landcover.png)
![RMSE per landform](../figures/fig7b_landform.png)
![R² of Contextformer-6M per location](../figures/fig7a_map.png)
![R² of PredRNN per location and land cover](../figures/fig8_landcover_maps.png)
