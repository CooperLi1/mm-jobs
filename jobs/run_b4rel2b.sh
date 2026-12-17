#!/bin/bash
# B4 relief r2b FEA: runs the bundle's run.sh; streams its logs and free memory to the job log every 30 s so a runner kill (OOM) still shows where it died.
set -u
J=$GITHUB_WORKSPACE/mmjobs/mobile_manipulator/cloud_jobs/v2_arm_b4relief_r2b; O=$GITHUB_WORKSPACE/out; mkdir -p $O
echo "MEM at start: $(free -m | awk '/Mem/{print $2" MB total, "$7" MB avail"}') cpus $(nproc)"
( while sleep 30; do echo "MEM $(date -u +%H:%M:%S) avail $(free -m | awk '/Mem/{print $7}') MB swap used $(free -m | awk '/Swap/{print $3}') MB | $(tail -n1 $J/out/*.log 2>/dev/null | tail -n1 | cut -c1-160)"; done ) & MON=$!
s=$(date +%s); PY=python3 bash $J/run.sh > $O/run.log 2>&1; rc=$?; kill $MON 2>/dev/null
echo "b4rel2b rc $rc $(( $(date +%s)-s ))s" | tee $O/SUMMARY.txt; cp -r $J/out/. $O/ 2>/dev/null; cat $J/out/steps.txt $J/out/RESULT.md >> $O/SUMMARY.txt 2>/dev/null; grep -h "B4 RELIEF R2B FEA" $O/* 2>/dev/null | tail -1 >> $O/SUMMARY.txt; exit 0
