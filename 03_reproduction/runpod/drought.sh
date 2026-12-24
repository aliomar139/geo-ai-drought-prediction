#!/bin/bash
# Drought check (an extension, not in the paper): Contextformer-6M with and without weather on OOD-t,
# three seeds each, keeping the score folders. Then run fix22.sh, which also runs the analysis.
# Run after setup.sh. Usage: bash drought.sh
ROOT=/workspace/geo; cd $ROOT
LOAD_WORKERS=${LOAD_WORKERS:-4} SCORE_WORKERS=${SCORE_WORKERS:-6} bash run_queue.sh runs_drought.txt ood-t_chopped
