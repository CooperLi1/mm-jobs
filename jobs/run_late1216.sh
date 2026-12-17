#!/bin/bash
# v2_arm_1216_late (keeper A, wrist stage A x3, LT lid fit) on GitHub Actions; mirrors its JOB.md.
set -u
R=$GITHUB_WORKSPACE/mmjobs/mobile_manipulator; J=$R/cloud_jobs/v2_arm_1216_late; O=$GITHUB_WORKSPACE/out; mkdir -p $O
s=$(date +%s); bash $J/run.sh > $O/run.log 2>&1; rc=$?
echo "v2_arm_1216_late rc $rc $(( $(date +%s)-s ))s" | tee $O/SUMMARY.txt
cp -r $J/out/. $O/ 2>/dev/null; cat $O/steps.txt >> $O/SUMMARY.txt 2>/dev/null
exit 0
