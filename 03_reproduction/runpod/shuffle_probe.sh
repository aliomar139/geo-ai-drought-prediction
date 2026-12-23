#!/bin/bash
# Spatial-shuffle sensitivity on OOD-t (findings/gaps.md: "How the shuffle works"):
# the shuffle permutes pixels across the whole test batch with an unseeded random permutation.
# (a) rerun at the published test batch size 8 (a new random draw), (b) rerun at the training batch size.
ROOT=/workspace/geo; OUT=$ROOT/out; PY=$ROOT/env/bin/python; SPLIT=ood-t_chopped
run() {
  MODEL=$1; VARIANT=$2; BATCH=$3; TAG=$4
  NAME=${MODEL}_${VARIANT}_seed42_${TAG}
  [ -f "$OUT/scores/$NAME/$SPLIT/metrics_en21x.csv" ] && return
  CFG=$OUT/cfg_probe/$TAG/$MODEL/$VARIANT/seed=42.yaml; mkdir -p $(dirname $CFG)
  sed -e "s/num_workers: [0-9]*/num_workers: ${LOAD_WORKERS:-8}/" -e "s/test_batch_size: [0-9]*/test_batch_size: $BATCH/" \
    $ROOT/greenearthnet/model_configs/$MODEL/$VARIANT/seed=42.yaml > $CFG
  PRED=$OUT/preds/$NAME/$SPLIT; rm -rf $PRED; T0=$(date +%s)
  if ! (cd $ROOT/greenearthnet && $PY test.py $CFG $ROOT/model_weights/$MODEL/$VARIANT/seed=42.ckpt --track $SPLIT \
        --data_dir $ROOT/data/greenearthnet --pred_dir $PRED > $OUT/logs/$NAME.$SPLIT.test.log 2>&1); then
    echo "$(date -u '+%F %T') FAILED inference $NAME $SPLIT (test batch $BATCH)" >> $OUT/runs.log; rm -rf $OUT/preds/$NAME; return
  fi
  T1=$(date +%s)
  $PY $ROOT/score.py $NAME $SPLIT ${SCORE_WORKERS:-8} > $OUT/logs/$NAME.$SPLIT.score.log 2>&1 && \
    echo "$(date -u '+%F %T') done $NAME $SPLIT inference=$((T1-T0))s scoring=$(( $(date +%s)-T1 ))s (test batch $BATCH) | $(tail -1 $OUT/logs/$NAME.$SPLIT.score.log)" >> $OUT/runs.log
  rm -rf $OUT/preds/$NAME
}
run nfunet spatialshuffle 8 rerun
run nfunet spatialshuffle 24 b24
run contextformer spatialshuffle 8 rerun
