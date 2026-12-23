# 03_reproduction - run the paper's experiments again

One job: reproduce the paper's tables and figures with the authors' code, published weights and public data, and record every run.

**Status: finished on 24 December 2026**, except X2. Use this page only to rerun or correct something.

**X2 (Fig. 6) is decided: do not start it.** 16 of its 18 models have no published weights, and training them would cost roughly $400 to $1,000. The reasoning is in section 5 of `task_details.md`.

## Inputs
- Working: `REPRODUCTION_PLAN.md` (status of each task; start from the task ID)
- Working: `task_details.md` (only the section of your task, and section 2, the shared rules)
- Reference: `findings/how_we_ran_it.md` (environment, versions, commands)
- Reference: `../_shared/prechecks.md` (dataset sizes, server quirks)

Then load the README of the one script folder you need: `runpod/`, `modal/`, `kaggle/` or `local/`. Do NOT load all of `findings/`, notebook outputs, `../02_summary-and-talk/` or `../_archive/`.

## Process
1. Find the task in the plan and read its section in `task_details.md`.
2. Run it with the scripts of its folder. Change the authors' code only as section 2 allows.
3. Save the score file to `results/`, then update the matching file in `findings/`. If the result differs from the paper, add it to `findings/gaps.md`.
4. Update the task's row in the plan, and `README.md` if the answer to "did it match?" changed.

## Outputs
- `results/`: score files, named as in `results/README.md`
- `findings/`: results in words and tables, one file per topic
- `figures/`: images and the scripts that draw them
- Large files (per-pixel scores, predictions): the shared Drive folder `greenearthnet-repro/`, never git

## Check
Compare each score with the paper target in `task_details.md`. A gap larger than the paper's own spread must be in `findings/gaps.md`, with a cause or the word "unexplained".
