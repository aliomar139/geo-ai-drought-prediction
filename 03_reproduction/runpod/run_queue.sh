#!/bin/bash
# Runs every line of a run list (MODEL VARIANT SEED [TEST_BATCH] [KEEP_PREDS]) on one split.
# Inference of run k+1 on the GPU overlaps with the scoring of run k on the CPU.
# Usage: run_queue.sh LIST SPLIT
LIST=$1; SPLIT=$2
ROOT=/workspace/geo; OUT=$ROOT/out; PY=$ROOT/env/bin/python
LOAD_WORKERS=${LOAD_WORKERS:-10}; SCORE_WORKERS=${SCORE_WORKERS:-12}
# optional per-split override, e.g. more scoring workers when runs do not overlap (out/workers.<split>)
[ -f $OUT/workers.$SPLIT ] && . $OUT/workers.$SPLIT
mkdir -p $OUT/logs $OUT/cfg
GPU=$(nvidia-smi --query-gpu=name --format=csv,noheader | head -1)
echo "$(date -u '+%F %T') start $LIST $SPLIT on $GPU, $(nproc) CPUs, load=$LOAD_WORKERS score=$SCORE_WORKERS" >> $OUT/runs.log
SCORE_PID=""
while read -r MODEL VARIANT SEED BATCH KEEP; do
  [ -z "$MODEL" ] && continue; [[ "$MODEL" == \#* ]] && continue
  BATCH=${BATCH:-8}; KEEP=${KEEP:-0}
  NAME=${MODEL}_${VARIANT}_seed${SEED}
  if [ -f "$OUT/scores/$NAME/$SPLIT/metrics_en21x.csv" ]; then continue; fi
  # copy of the authors' config with only num_workers and the test batch size changed (same folder layout, so parse_setting reads it the same way)
  CFG=$OUT/cfg/$MODEL/$VARIANT/seed=$SEED.yaml
  mkdir -p $(dirname $CFG)
  sed -e "s/num_workers: [0-9]*/num_workers: $LOAD_WORKERS/" -e "s/test_batch_size: [0-9]*/test_batch_size: $BATCH/" \
    $ROOT/greenearthnet/model_configs/$MODEL/$VARIANT/seed=$SEED.yaml > $CFG
  PRED=$OUT/preds/$NAME/$SPLIT
  rm -rf $PRED
  T0=$(date +%s)
  if ! (cd $ROOT/greenearthnet && $PY test.py $CFG $ROOT/model_weights/$MODEL/$VARIANT/seed=$SEED.ckpt \
        --track $SPLIT --data_dir $ROOT/data/greenearthnet --pred_dir $PRED > $OUT/logs/$NAME.$SPLIT.test.log 2>&1); then
    echo "$(date -u '+%F %T') FAILED inference $NAME $SPLIT (see logs/$NAME.$SPLIT.test.log)" >> $OUT/runs.log
    continue
  fi
  T1=$(date +%s)
  [ -n "$SCORE_PID" ] && wait $SCORE_PID
  (
    S0=$(date +%s)
    if $PY $ROOT/score.py $NAME $SPLIT $SCORE_WORKERS > $OUT/logs/$NAME.$SPLIT.score.log 2>&1; then
      echo "$(date -u '+%F %T') done $NAME $SPLIT inference=$((T1-T0))s scoring=$(( $(date +%s)-S0 ))s | $(tail -1 $OUT/logs/$NAME.$SPLIT.score.log)" >> $OUT/runs.log
      [ "$KEEP" = 1 ] || rm -rf $OUT/preds/$NAME
    else
      echo "$(date -u '+%F %T') FAILED scoring $NAME $SPLIT (see logs/$NAME.$SPLIT.score.log)" >> $OUT/runs.log
    fi
  ) &
  SCORE_PID=$!
done < $LIST
wait
echo "$(date -u '+%F %T') end $LIST $SPLIT" >> $OUT/runs.log
