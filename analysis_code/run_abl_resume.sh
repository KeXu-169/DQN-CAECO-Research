#!/bin/bash
cd "$(dirname "$0")"
{ for t in no0 no1 no2 no3 no4 no5 no6 rw_fail5 rw_fail30 rw_lat0 rw_lat05; do for s in 0 1 2; do [ -f models/abl/${t}_seed$s.zip ] || echo "ablation.py train $t $s"; done; done; } | \
  xargs -P 2 -L 1 sh -c 'python3 $0 "$@" >> results/train_abl.log 2>&1'
python3 ablation.py eval > results/B1B2_eval.txt 2>&1; echo "ABL $?" >> results/round3.log
echo ROUND3DONE >> results/round3.log
