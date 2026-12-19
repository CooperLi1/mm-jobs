#!/bin/bash
# GELLO rev6i stage C body (run detached by run_C.sh)
set -u
ROOT=$1; J=$ROOT/cloud_jobs/gello_r6n; CQ=$ROOT/gello/cq; R=$J/stage_C
cp $J/inputs/nunchuk_scan_sections.json $CQ/; mkdir -p $ROOT/gello/pcb/joint_chain_r2; cp $J/inputs/joint_chain.step $ROOT/gello/pcb/joint_chain_r2/
cd $CQ; mkdir -p out $R; export MPLBACKEND=Agg PAIR_HANDED_ONLY=link0,link6,handle_clamp,handle_cbody,rest_stand SWEEP_PART=2; : > $R/steps.txt
for s in "leader_arm.py park" sweep_check.py; do
  n=$(echo $s | cut -c1-40 | tr ' .' '__'); t0=$(date +%s)
  xvfb-run -a python3 $s > $R/log_$n.txt 2>&1; rc=$?
  echo "$s rc=$rc $(( $(date +%s) - t0 ))s" | tee -a $R/steps.txt
done
mkdir -p $R/out; cp out/*.json $R/out/ 2>/dev/null; cp out/pretty_r6n_* out/handle_s10_* out/pair_s10_* $R/out/ 2>/dev/null; cp -r out/parts out/parts_R $R/out/ 2>/dev/null
date > $R/DONE
