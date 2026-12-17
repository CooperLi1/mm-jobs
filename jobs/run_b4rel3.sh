#!/bin/bash
# B4 relief r3 variants (V1/V2/V3, one per runner): runs the bundle's run.sh with VARIANT=$PART; streams free memory every 30 s.
set -u
J=$GITHUB_WORKSPACE/mmjobs/mobile_manipulator/cloud_jobs/v2_arm_b4relief_r3; O=$GITHUB_WORKSPACE/out; mkdir -p $O
echo "MEM at start: $(free -m | awk '/Mem/{print $7}') MB avail, cpus $(nproc)"
( while sleep 30; do echo "MEM $(date -u +%H:%M:%S) avail $(free -m | awk '/Mem/{print $7}') MB"; done ) & MON=$!
s=$(date +%s); VARIANT=$PART PY=python3 bash $J/run.sh > $O/run.log 2>&1; rc=$?; kill $MON 2>/dev/null
echo "b4rel3 $PART rc $rc $(( $(date +%s)-s ))s" | tee $O/SUMMARY.txt; cp -r $J/out_$PART/. $O/ 2>/dev/null; cat $O/steps.txt $O/RESULT.md >> $O/SUMMARY.txt 2>/dev/null; exit 0
