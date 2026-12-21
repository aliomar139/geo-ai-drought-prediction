# GeoAI drought prediction: agent entry

Course project (AI4EO, GeoAI in Agriculture). We study and reproduce one paper: Benson et al., *Multi-modal Learning for Geospatial Vegetation Forecasting* (GreenEarthNet / Contextformer, CVPR 2024). Team: Ali and Hadi.

## Where things live

| Folder | What it holds |
|---|---|
| `01_paper-selection/` | Milestone 1 submission (done) |
| `02_summary-and-talk/` | Summary report + 5-minute talk, due 29 Dec 2026 |
| `03_reproduction/` | Task plan, Colab notebook, per-run results |
| `_shared/paper/` | The paper PDF and a plain-language explanation |
| `_shared/prechecks.md` | Facts about the data, weights and environment |
| `_tools/` | `links.py`: checks that every link and input path resolves |
| `_archive/`, `_shared/course/` | Local only, git-ignored: other papers, course documents |

## Route by task

| If you are asked to | Read first | Then |
|---|---|---|
| understand the paper | [_shared/paper/explained.md](_shared/paper/explained.md) | the PDF in `_shared/paper/` for detail |
| work on the summary or talk | [02_summary-and-talk/CONTEXT.md](02_summary-and-talk/CONTEXT.md) | its rules on what an agent may write |
| run or score a model, rebuild data, make a figure | [03_reproduction/CONTEXT.md](03_reproduction/CONTEXT.md) | your task in `03_reproduction/REPRODUCTION_PLAN.md` |
| report status or deadlines | [CONTEXT.md](CONTEXT.md) | the Status table in the plan |

## Rules

1. Commits, PRs and files carry no AI attribution: no `Co-Authored-By` line naming an AI model.
2. One branch per task, merged into `main` through a pull request.
3. Data, checkpoints and predictions never go into git (see `.gitignore`).
4. Do not read `_archive/`: it is not about this paper.
5. After moving or renaming a file, run `python -I _tools/links.py`.
