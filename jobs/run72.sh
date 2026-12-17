#!/bin/bash
# Job 72 (arm cover concept E, pictures only) on GitHub Actions: runs the bundle's own inputs/run72.sh, then collects out_* as the artifact.
set -u
J=$GITHUB_WORKSPACE/mmjobs/mobile_manipulator/cloud_jobs/v2_arm_soapcovers72
O=$GITHUB_WORKSPACE/out; mkdir -p $O
s=$(date +%s); timeout 38m bash $J/inputs/run72.sh > $O/run72.log 2>&1; rc=$?
echo "run72 rc $rc $(( $(date +%s)-s ))s" | tee $O/SUMMARY.txt
for d in out_setup out_E3; do [ -d $J/$d ] && cp -r $J/$d $O/; done
cat $O/out_setup/setup.log >> $O/SUMMARY.txt 2>/dev/null
for C in E3; do echo "== $C: $(ls $O/out_$C/views/*.png 2>/dev/null | wc -l) PNG"; tail -2 $O/out_$C/logs/concept72_$C.log 2>/dev/null; cat $O/out_$C/SUMMARY.txt 2>/dev/null | head -20; done >> $O/SUMMARY.txt
exit 0
