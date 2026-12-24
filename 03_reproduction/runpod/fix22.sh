#!/bin/bash
# Offset check (not in the paper): remove the processing-baseline offset from the 2022 OOD-t cubes, run the six
# Contextformer runs of the drought check on them, score them, then run figures/drought_cropland.py
# (copied next to the other scripts). Run after drought.sh. Usage: bash fix22.sh
ROOT=/workspace/geo; PY=$ROOT/env/bin/python; OUT=$ROOT/out; cd $ROOT
mkdir -p $OUT/drought $OUT/logs
$PY fix_offset_2022.py data/greenearthnet/ood-t_chopped data_fix/greenearthnet/ood-t_chopped $OUT/drought/offset_evidence.csv > $OUT/logs/fix_offset.log 2>&1
echo "$(date -u '+%F %T') offset-corrected 2022 cubes: $(find data_fix -name '*.nc' | wc -l)" >> $OUT/runs.log
while read -r MODEL VARIANT SEED; do
  [ -z "$MODEL" ] && continue
  NAME=${MODEL}_${VARIANT}_seed${SEED}
  T0=$(date +%s)
  (cd greenearthnet && $PY test.py $OUT/cfg/$MODEL/$VARIANT/seed=$SEED.yaml $ROOT/model_weights/$MODEL/$VARIANT/seed=$SEED.ckpt \
     --track ood-t_chopped --data_dir $ROOT/data_fix/greenearthnet --pred_dir $OUT/preds_fix22/$NAME/ood-t_chopped) > $OUT/logs/$NAME.fix22.test.log 2>&1
  $PY score_fix22.py $NAME 8 > $OUT/logs/$NAME.fix22.score.log 2>&1
  echo "$(date -u '+%F %T') fix22 $NAME $(( $(date +%s)-T0 ))s | $(tail -2 $OUT/logs/$NAME.fix22.score.log | tr '\n' ' ')" >> $OUT/runs.log
  rm -rf $OUT/preds_fix22/$NAME
done < runs_drought.txt
echo "$(date -u '+%F %T') fix22 finished" >> $OUT/runs.log
$PY drought_cropland.py data/greenearthnet/ood-t_chopped $OUT/scores $OUT/scores_fix22 $OUT/drought > $OUT/drought/analysis.log 2>&1
echo "$(date -u '+%F %T') drought analysis exit=$?" >> $OUT/runs.log
