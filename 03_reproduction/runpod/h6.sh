#!/bin/bash
# Supplement Table 6: ConvLSTM, PredRNN and SimVP (three seeds each, runs_h6.txt) on the unseen-region test sets.
# Run after setup.sh. One split at a time, to stay within a 60 GB disk. On OOD-s the predictions of two runs
# do not fit next to the data, so its runs go one at a time with more scoring workers.
cd /workspace/geo
for SPLIT in ood-st_chopped ood-s_chopped; do
  EXPECT=$([ "$SPLIT" = ood-s_chopped ] && echo 10536 || echo 7024)
  for TRY in 1 2 3 4; do
    dlenv/bin/python -c "import earthnet as entk; entk.download(dataset='greenearthnet', split='$SPLIT', save_directory='/workspace/geo/data')" >> out/logs/download_$SPLIT.log 2>&1
    N=$(find data/greenearthnet/$SPLIT -name '*.nc' | wc -l)
    [ "$N" -ge "$EXPECT" ] && break
    sleep 60
  done
  echo "$(date -u '+%F %T') downloaded $SPLIT: $N of $EXPECT cubes, $(du -sh data/greenearthnet/$SPLIT | cut -f1)" >> out/runs.log
  if [ "$SPLIT" = ood-st_chopped ]; then
    LOAD_WORKERS=6 SCORE_WORKERS=8 bash run_queue.sh /workspace/geo/runs_h6.txt $SPLIT
  else
    grep -v '^#' runs_h6.txt | while read -r LINE; do
      echo "$LINE" > runs_h6_one.txt
      LOAD_WORKERS=8 SCORE_WORKERS=16 bash run_queue.sh /workspace/geo/runs_h6_one.txt $SPLIT < /dev/null
    done
  fi
  rm -rf data/greenearthnet/$SPLIT
done
echo "$(date -u '+%F %T') h6 finished" >> out/runs.log
