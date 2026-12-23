# modal: scripts that ran on Modal cloud machines (tasks A3, A6 to A9, X1)

Modal rents machines by the second, and everything here fit in its free credit ($13 in total). A "cube" is the stack of all satellite images of one place. The authors did not publish the multi-year cubes that the climatology baseline needs, so most of this page is about rebuilding them.

## Full cubes and climatology (tasks A3 and A6)

`a6_climatology.py` rebuilds the full 2017–2022 Sentinel-2 cube of every test location (238 for OOD-t, 878 for OOD-s and OOD-st), checks it against the published test cubes, and scores the climatology with the authors' `climatology.py`. On OOD-t it also scores the previous-year baseline. Only the scores are kept, not the cubes. The commands are at the top of the script. `a6_speed_test.py` holds the shared environment and the first speed test.

**Run:** 23 December 2026, 24 containers at a time, about 2.5 hours, no failed location. The Modal bill was about $8, including all tests (paid from free credit).

## Settings that match the published cubes

The published cubes come from an older version of the cube builder. Two options were added to it in March 2023 and are turned off here:

| Option | Why it is off |
|---|---|
| `correct_processing_baseline` | Removes the +0.1 reflectance offset that Sentinel-2 images carry since 25 January 2022. The published 2022 cubes still contain the offset. |
| `cloud_mask_rescale_factor` | Enlarges images before the cloud mask. Without it, the mask agrees better with the published one. |

Test on 4 published cubes, share of pixels that are usable in both or in neither:

| Cube | Both options on (first set, `kaggle/`) | Both off (used here) |
|---|---|---|
| OOD-s, SON19, `minicube_898` | 94.2% | 99.4% |
| OOD-s, JAS18, `minicube_455` | 99.0% | 99.3% |
| OOD-st, JAS22, `minicube_455` | 99.4%, reflectance off by 0.1 | 99.7%, reflectance equal |
| OOD-t, JAS21, `minicube_80` | 93.3% | 99.8% |

## Other changes to the builder (`kaggle/rebuild_lib.py`)

- **Failed downloads are retried.** The builder saves blank pixels when an image cannot be read, without an error. `no_silent_gaps` retries the month instead. One month failed every attempt (`minicube_694`, February 2017); that location has no scored pixels.
- **Unused overlapping images are skipped** before the download (`skip_unused_tiles`). The cubes are identical and the build is up to 3 times faster.
- **The widest tile is used** (`widest_first`). Where tiles overlap, the builder keeps the last image in the catalog, which at some places covers only part of the area. The published cubes have the full tile there. 71 locations were rebuilt with this rule.

## Checks

- Built with the settings of the first set, the job gave exactly the scores of the Kaggle run at the 4 locations compared.
- All 1,116 cubes were compared with their published test cubes (`cube_checks.csv`, 535,911 images): no missing image, and 98.8% agreement on usable pixels on average. It is below 95% at 20 locations, lowest 86.4%.

## Local models and cloud mask (tasks A7 and A8)

- `a7_local_models.py`, then `a7_table2.py`: Kalman filter, LightGBM and Prophet on a sample of pixels. It reads the climatology scores of A6 from the Modal volume to know which pixels are scored.
- `a8_cloudmask.py`, then `a8_table1.py`: the published cloud mask on CloudSEN12.

The commands are at the top of each script; results and checks are in [main_test.md](../findings/main_test.md) (A7) and [cloudmask_and_carbon.md](../findings/cloudmask_and_carbon.md) (A8).

## EarthNet2021 models and carbon uptake (tasks X1 and A9)

- `x1_earthformer_en21.py`: the original Earthformer. It downloads the weights from the Internet Archive (243 MB, slow, resumes if interrupted) and checks them.
- `x1_convlstm_en21.py`: ConvLSTM and SGED-ConvLSTM. It uses the environment of the script above.
- `a9_carbon.py`: the Sentinel-2 cube of the Grillenburg tower for 2017 to 2021 and the PredRNN forecast. The full cube stays in the Modal volume `greenearthnet-a9`; about 10 MB comes back. `../figures/fig10_carbon.py` then makes the figure.
