# GeoAI drought prediction: agent entry

Course project (AI4EO, GeoAI in Agriculture). We study and reproduce one paper: Benson et al., *Multi-modal Learning for Geospatial Vegetation Forecasting* (GreenEarthNet / Contextformer, CVPR 2024). Team: Ali, Hadi and Abdallah. Stages, deadlines and status: [CONTEXT.md](CONTEXT.md).

## Where things live

| Folder | What it holds |
|---|---|
| `01_paper-selection/` | Milestone 1 submission (done) |
| `02_summary-and-talk/` | Summary report, 5-minute talk, and our study files: the paper explained, a section-by-section mirror, and the link to our own topic |
| `03_reproduction/` | Results (`findings/`, `results/`, `figures/`), plan, scripts per machine |
| `_shared/paper/` | The paper PDF and course-template reading notes |
| `_shared/prechecks.md` | Facts about the data, weights and environment |
| `_tools/` | `links.py`: checks that every link and input path resolves |
| `_archive/`, `_shared/course/`, `data/` | Local only, git-ignored: other papers, course documents, downloaded data |

## Route by task

| If you are asked to | Read first | Then |
|---|---|---|
| understand the paper | [02_summary-and-talk/explained.md](02_summary-and-talk/explained.md) | [02_summary-and-talk/paper-mirror.md](02_summary-and-talk/paper-mirror.md) section by section, or the PDF for detail |
| link the paper to our drought idea | [02_summary-and-talk/our-idea.md](02_summary-and-talk/our-idea.md) | [03_reproduction/findings/drought_check.md](03_reproduction/findings/drought_check.md) |
| work on the summary or talk | [02_summary-and-talk/CONTEXT.md](02_summary-and-talk/CONTEXT.md) | its rules on what an agent may write |
| quote or explain a result | [03_reproduction/README.md](03_reproduction/README.md) | the one file in `03_reproduction/findings/` it points to |
| explain a gap to the paper | [03_reproduction/findings/gaps.md](03_reproduction/findings/gaps.md) | the findings file of that table |
| rerun or change something | [03_reproduction/CONTEXT.md](03_reproduction/CONTEXT.md) | your task in `03_reproduction/task_details.md` |
| report status or deadlines | [CONTEXT.md](CONTEXT.md) | [03_reproduction/REPRODUCTION_PLAN.md](03_reproduction/REPRODUCTION_PLAN.md) per task |

## Rules

1. Commits, PRs and files carry no AI attribution: no `Co-Authored-By` line naming an AI model.
2. One branch per task, merged into `main` through a pull request.
3. Data, checkpoints and predictions never go into git (see `.gitignore`).
4. Do not read `_archive/`: it is not about this paper.
5. After moving or renaming a file, run `python -I _tools/links.py`.
6. Write for a reader who has not read the paper: say what a thing means before giving its number. Each fact has one home; link to it instead of copying it.
