#!/bin/bash
# Drought check (an extension, not in the paper): Contextformer-6M with and without weather on OOD-t,
# three seeds each, keeping the score folders, then figures/drought_cropland.py on them.
# Run after setup.sh, with drought_cropland.py copied next to the other scripts. Usage: bash drought.sh
ROOT=/workspace/geo; cd $ROOT
LOAD_WORKERS=${LOAD_WORKERS:-4} SCORE_WORKERS=${SCORE_WORKERS:-6} bash run_queue.sh runs_drought.txt ood-t_chopped
mkdir -p out/drought
env/bin/python drought_cropland.py data/greenearthnet/ood-t_chopped out/scores out/drought > out/drought/analysis.log 2>&1
echo "$(date -u '+%F %T') drought analysis exit=$?" >> out/runs.log
