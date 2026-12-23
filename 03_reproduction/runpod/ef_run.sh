#!/bin/bash
# Usage: ef_run.sh SPLIT  -> retrained Earthformer predictions, scored with the authors' eval.py functions
ROOT=/workspace/geo; OUT=$ROOT/out; SPLIT=$1; NAME=earthformer_retrained_seed0
[ -f "$OUT/scores/$NAME/$SPLIT/metrics_en21x.csv" ] && exit 0
T0=$(date +%s)
if ! $ROOT/efenv/bin/python $ROOT/ef_predict.py $SPLIT $NAME ${EF_BATCH:-2} > $OUT/logs/$NAME.$SPLIT.test.log 2>&1; then
  echo "$(date -u '+%F %T') FAILED inference $NAME $SPLIT (see logs/$NAME.$SPLIT.test.log)" >> $OUT/runs.log; exit 1
fi
T1=$(date +%s)
if $ROOT/env/bin/python $ROOT/score.py $NAME $SPLIT ${SCORE_WORKERS:-4} > $OUT/logs/$NAME.$SPLIT.score.log 2>&1; then
  echo "$(date -u '+%F %T') done $NAME $SPLIT inference=$((T1-T0))s scoring=$(( $(date +%s)-T1 ))s | $(tail -1 $OUT/logs/$NAME.$SPLIT.score.log)" >> $OUT/runs.log
  rm -rf $OUT/preds/$NAME
else
  echo "$(date -u '+%F %T') FAILED scoring $NAME $SPLIT" >> $OUT/runs.log
fi
