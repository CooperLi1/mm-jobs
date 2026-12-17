#!/bin/bash
# B1 r3 FEA T3F: runs the bundle's run.sh; streams its logs and free memory to the job log every 30 s so a runner kill (OOM) still shows where it died.
set -u
J=$GITHUB_WORKSPACE/mmjobs/mobile_manipulator/cloud_jobs/v2_arm_t3f_b1r3; O=$GITHUB_WORKSPACE/out; mkdir -p $O
echo "MEM at start: $(free -m | awk '/Mem/{print $2" MB total, "$7" MB avail"}') cpus $(nproc)"
( while sleep 30; do echo "MEM $(date -u +%H:%M:%S) avail $(free -m | awk '/Mem/{print $7}') MB swap used $(free -m | awk '/Swap/{print $3}') MB | $(tail -n1 $J/out/*.log 2>/dev/null | tail -n1 | cut -c1-160)"; done ) & MON=$!
s=$(date +%s); PY=python3 bash $J/run.sh > $O/run.log 2>&1; rc=$?; kill $MON 2>/dev/null
echo "b1r3 rc $rc $(( $(date +%s)-s ))s" | tee $O/SUMMARY.txt; cp -r $J/out/. $O/ 2>/dev/null; cat $J/out/setup.log $J/out/steps.txt $J/out/GATES.txt >> $O/SUMMARY.txt 2>/dev/null; grep -h "T3F FEA GATE" $O/* 2>/dev/null | tail -1 >> $O/SUMMARY.txt; exit 0
