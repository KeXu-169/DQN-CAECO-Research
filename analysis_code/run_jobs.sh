#!/bin/bash
cd "$(dirname "$0")"
{ for s in 0 1 2 3 4 5 6 7 8 9; do echo "train_net.py $s"; done; for s in 5 6 7 8 9; do echo "train_seeds.py trace $s"; echo "train_seeds.py sim $s"; done; } | \
  xargs -P 2 -L 1 sh -c 'python3 $0 "$@" >> results/train_round2.log 2>&1'
echo ALLDONE >> results/train_round2.log
