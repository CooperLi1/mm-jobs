#!/bin/bash
# Job 75 (arm shoulder shell swing vs body) on GitHub Actions.
set -u
J=$GITHUB_WORKSPACE/mmjobs/mobile_manipulator/cloud_jobs/v2_arm_soapcovers75
O=$GITHUB_WORKSPACE/out; mkdir -p $O
s=$(date +%s); timeout 14m bash $J/inputs/run75.sh > $O/run75.log 2>&1; rc=$?
echo "run75 rc $rc $(( $(date +%s)-s ))s" | tee $O/SUMMARY.txt
for d in out_setup out_75; do [ -d $J/$d ] && cp -r $J/$d $O/; done
cat $O/out_setup/setup.log >> $O/SUMMARY.txt 2>/dev/null
tail -30 $O/out_75/*.log >> $O/SUMMARY.txt 2>/dev/null
exit 0
