#!/bin/bash
# Table 5: Contextformer-6M (3 seeds) on the unseen-region test sets. Starts when the OOD-t queue has finished.
# One split at a time, one run at a time (no overlap), to stay within the 80 GB disk.
cd /workspace/geo
while pgrep -f "run_queue.sh /workspace/geo/runs_oodt.txt" > /dev/null; do sleep 60; done
rm -f model_weights.zip
for SPLIT in ood-st_chopped ood-s_chopped; do
  EXPECT=$([ "$SPLIT" = ood-s_chopped ] && echo 10536 || echo 7024)
  for TRY in 1 2 3 4; do
    dlenv/bin/python -c "import earthnet as entk; entk.download(dataset='greenearthnet', split='$SPLIT', save_directory='/workspace/geo/data')" >> out/logs/download_$SPLIT.log 2>&1
    N=$(find data/greenearthnet/$SPLIT -name '*.nc' | wc -l)
    [ "$N" -ge "$EXPECT" ] && break
    sleep 60
  done
  echo "$(date -u '+%F %T') downloaded $SPLIT: $N of $EXPECT cubes, $(du -sh data/greenearthnet/$SPLIT | cut -f1)" >> out/runs.log
  for SEED in 42 97 27; do
    echo "contextformer contextformer6M $SEED" > runs_h5_one.txt
    LOAD_WORKERS=10 SCORE_WORKERS=14 bash run_queue.sh /workspace/geo/runs_h5_one.txt $SPLIT
  done
  rm -rf data/greenearthnet/$SPLIT
done
echo "$(date -u '+%F %T') h5 finished" >> out/runs.log
