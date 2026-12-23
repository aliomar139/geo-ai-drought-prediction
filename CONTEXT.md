# GeoAI drought prediction: the course pipeline

The flow in one line: choose a paper, explain it in our own words, reproduce its results, report the reproduction.

| Stage | Job | Due | Status |
|---|---|---|---|
| [01_paper-selection](01_paper-selection/CONTEXT.md) | Choose and justify the paper | 15 Dec 2026 | Done, approved |
| [02_summary-and-talk](02_summary-and-talk/CONTEXT.md) | Own-words summary + 5-minute talk | 29 Dec 2026 | In progress |
| [03_reproduction](03_reproduction/CONTEXT.md) | Re-run the paper's experiments | Feeds stage 04 | **Finished 24 Dec 2026.** All published models and baselines are scored, including climatology for unseen places (A6); outperformance (A4), the figures (A5), the local time-series models on a sample (A7), the cloud mask (A8), carbon uptake as an approximation (A9) and the EarthNet2021 models (X1) are done. Not done: the weather-conditioning study of Fig. 6 (X2), because training its 16 models would cost roughly $400 to $1,000 |
| `04_report` | LaTeX reproduction report | 12 Jan 2027 | Not started; the folder is created when work begins |

Each stage's `CONTEXT.md` holds its inputs, outputs and check.

Factory (stable, every stage): `_shared/paper/` (the paper and its explanation), `_shared/prechecks.md` (data and environment facts), `_shared/course/` (course guidelines and templates; local only).
Product (new per stage): files inside each numbered folder.
