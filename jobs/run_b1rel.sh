#!/bin/bash
# B1 relief FEA T3E (V2 arm, 12-17): runs the bundle's own run.sh, collects out/.
set -u
J=$GITHUB_WORKSPACE/mmjobs/mobile_manipulator/cloud_jobs/v2_arm_t3e_b1relief; O=$GITHUB_WORKSPACE/out; mkdir -p $O
s=$(date +%s); PY=python3 bash $J/run.sh > $O/run.log 2>&1; rc=$?
echo "b1rel rc $rc $(( $(date +%s)-s ))s" | tee $O/SUMMARY.txt; cp -r $J/out/. $O/ 2>/dev/null; cat $J/out/setup.log $J/out/steps.txt $J/out/GATES.txt >> $O/SUMMARY.txt 2>/dev/null; exit 0
