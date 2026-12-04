#!/bin/bash
cd "$(dirname "$0")"
until grep -q ALLDONE results/train_round2.log; do sleep 20; done
L=results/round3.log; : > $L
(python3 exp_sim.py > results/exp_sim.log 2>&1; echo "EXP_SIM $?" >> $L) &
(python3 exp_trace.py > results/exp_trace.log 2>&1; echo "EXP_TRACE $?" >> $L) &
wait
(python3 exp_net.py > results/exp_net.log 2>&1; echo "EXP_NET $?" >> $L) &
(python3 b5_multinode.py > results/b5.log 2>&1; echo "B5 $?" >> $L) &
wait
mkdir -p models/abl_v1 && mv models/abl/*.zip models/abl_v1/
for s in 0 1 2; do cp models/dqn_net_seed$s.zip models/abl/full_seed$s.zip; done
: > results/train_abl.log
{ for t in no0 no1 no2 no3 no4 no5 no6 rw_fail5 rw_fail30 rw_lat0 rw_lat05; do for s in 0 1 2; do echo "ablation.py train $t $s"; done; done; } | \
  xargs -P 2 -L 1 sh -c 'python3 $0 "$@" >> results/train_abl.log 2>&1'
python3 ablation.py eval > results/B1B2_eval.txt 2>&1; echo "ABL $?" >> $L
echo ROUND3DONE >> $L
