#!/bin/bash
set -e
cd "$(dirname "$0")"
for tag in full no0 no1 no2 no3 no4 no5 no6 rw_fail5 rw_fail30 rw_lat0 rw_lat05; do
  for seed in 0 1 2; do
    if [ -f "models/abl/${tag}_seed${seed}.zip" ]; then
      echo "=== skip $tag seed $seed (already done) ==="
      continue
    fi
    echo "=== ablation $tag seed $seed ==="
    python3 ablation.py train $tag $seed
  done
done
echo "ALL_ABLATION_DONE"
