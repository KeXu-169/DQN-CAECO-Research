#!/bin/bash
set -e
cd "$(dirname "$0")"
for s in 1 2 3 4 5 6 7 8 9; do
  echo "=== trace seed $s ==="
  python3 train_seeds.py trace $s 300000
done
for s in 0 1 2 3 4 5 6 7 8 9; do
  echo "=== net seed $s ==="
  python3 train_net.py $s 300000
done
echo "ALL_TRAINING_DONE"
