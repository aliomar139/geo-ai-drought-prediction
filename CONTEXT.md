# GeoAI drought prediction: the course pipeline

The flow in one line: choose a paper, explain it in our own words, reproduce its results, report the reproduction.

| Stage | Job | Due | Status |
|---|---|---|---|
| [01_paper-selection](01_paper-selection/CONTEXT.md) | Choose and justify the paper | 15 Dec 2026 | Done, approved |
| [02_summary-and-talk](02_summary-and-talk/CONTEXT.md) | Own-words summary + 5-minute talk | 29 Dec 2026 | In progress |
| [03_reproduction](03_reproduction/CONTEXT.md) | Re-run the paper's experiments | Feeds stage 04 | Active: all published models and the baselines are scored on OOD-t (A1–A4, H1–H5 done); figures (A5) and climatology for unseen places (A6) remain |
| `04_report` | LaTeX reproduction report | 12 Jan 2027 | Not started; the folder is created when work begins |

Each stage's `CONTEXT.md` holds its inputs, outputs and check.

Factory (stable, every stage): `_shared/paper/` (the paper and its explanation), `_shared/prechecks.md` (data and environment facts), `_shared/course/` (course guidelines and templates; local only).
Product (new per stage): files inside each numbered folder.
