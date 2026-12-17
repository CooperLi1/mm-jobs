#!/bin/bash
# B4 corner-relief FEA (V2 arm, 12-17): runs the bundle's own run.sh, collects out/.
set -u
J=$GITHUB_WORKSPACE/mmjobs/mobile_manipulator/cloud_jobs/v2_arm_b4relief_r2b; O=$GITHUB_WORKSPACE/out; mkdir -p $O
s=$(date +%s); PY=python3 bash $J/run.sh > $O/run.log 2>&1; rc=$?
echo "b4rel2b rc $rc $(( $(date +%s)-s ))s" | tee $O/SUMMARY.txt; cp -r $J/out/. $O/ 2>/dev/null; cat $J/out/steps.txt $J/out/RESULT.md >> $O/SUMMARY.txt 2>/dev/null; exit 0
