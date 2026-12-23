#!/bin/bash
# simvp/spatialshuffle: the published config says encdec_filtersize 3, but the published checkpoint has 5x5 kernels; set 5 so the checkpoint loads.
ROOT=/workspace/geo; OUT=$ROOT/out; PY=$ROOT/env/bin/python; SPLIT=ood-t_chopped
NAME=simvp_spatialshuffle_seed42
CFG=$OUT/cfg/simvp/spatialshuffle/seed=42.yaml
sed -e "s/num_workers: [0-9]*/num_workers: 10/" -e "s/encdec_filtersize: 3/encdec_filtersize: 5/" $ROOT/greenearthnet/model_configs/simvp/spatialshuffle/seed=42.yaml > $CFG
PRED=$OUT/preds/$NAME/$SPLIT; rm -rf $PRED
T0=$(date +%s)
(cd $ROOT/greenearthnet && $PY test.py $CFG $ROOT/model_weights/simvp/spatialshuffle/seed=42.ckpt --track $SPLIT --data_dir $ROOT/data/greenearthnet --pred_dir $PRED > $OUT/logs/$NAME.$SPLIT.test.log 2>&1) || { echo "$(date -u "+%F %T") FAILED inference $NAME $SPLIT (filtersize 5)" >> $OUT/runs.log; exit 1; }
T1=$(date +%s)
$PY $ROOT/score.py $NAME $SPLIT 14 > $OUT/logs/$NAME.$SPLIT.score.log 2>&1 && echo "$(date -u "+%F %T") done $NAME $SPLIT inference=$((T1-T0))s scoring=$(( $(date +%s)-T1 ))s (encdec_filtersize 5) | $(tail -1 $OUT/logs/$NAME.$SPLIT.score.log)" >> $OUT/runs.log
rm -rf $OUT/preds/$NAME
