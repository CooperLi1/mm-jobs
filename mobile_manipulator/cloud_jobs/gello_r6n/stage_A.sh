#!/bin/bash
# GELLO rev6i stage A body (run detached by run_A.sh)
set -u
ROOT=$1; J=$ROOT/cloud_jobs/gello_r6n; CQ=$ROOT/gello/cq; R=$J/stage_A
cp $J/inputs/nunchuk_scan_sections.json $CQ/; mkdir -p $ROOT/gello/pcb/joint_chain_r2; cp $J/inputs/joint_chain.step $ROOT/gello/pcb/joint_chain_r2/; mkdir -p $ROOT/gello/pcb/hub_r2; cp $J/inputs/hub_r2.step $ROOT/gello/pcb/hub_r2/
cd $CQ; mkdir -p out $R; export MPLBACKEND=Agg PAIR_HANDED_ONLY=link0,link6,handle_clamp,handle_cbody,rest_stand; : > $R/steps.txt
for s in "leader_arm.py park" "leader_arm.py zero" check_arm.py check_assembly.py sweep2.py mass_props.py gravity.py springs.py hand_force.py render_handle.py r6n_tools/pk.py "render_pretty.py r6n ready park fold side"; do
  n=$(echo $s | cut -c1-40 | tr ' ./' '___'); t0=$(date +%s)
  xvfb-run -a python3 $s > $R/log_$n.txt 2>&1; rc=$?
  echo "$s rc=$rc $(( $(date +%s) - t0 ))s" | tee -a $R/steps.txt
done
mkdir -p $R/out; cp out/*.json $R/out/ 2>/dev/null; cp out/pretty_r6n_* out/handle_s10_* out/pair_s10_* $R/out/ 2>/dev/null; cp -r out/parts out/parts_R $R/out/ 2>/dev/null; cp r6n_tools/out/pk.json $R/out/ 2>/dev/null
date > $R/DONE
