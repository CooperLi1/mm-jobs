#!/bin/bash
# Job 74 (arm shoulder shell swing vs body) on GitHub Actions.
set -u
J=$GITHUB_WORKSPACE/mmjobs/mobile_manipulator/cloud_jobs/v2_arm_soapcovers74
O=$GITHUB_WORKSPACE/out; mkdir -p $O
s=$(date +%s); timeout 28m bash $J/inputs/run74.sh > $O/run74.log 2>&1; rc=$?
echo "run74 rc $rc $(( $(date +%s)-s ))s" | tee $O/SUMMARY.txt
for d in out_setup out_74; do [ -d $J/$d ] && cp -r $J/$d $O/; done
cat $O/out_setup/setup.log >> $O/SUMMARY.txt 2>/dev/null
tail -30 $O/out_74/*.log >> $O/SUMMARY.txt 2>/dev/null
exit 0
