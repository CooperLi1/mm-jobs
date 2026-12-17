#!/bin/bash
# covers_nodock_1216 r2 (base + column + fitting + fea_base) on GitHub Actions; mirrors its JOB.md.
set -u
R=$GITHUB_WORKSPACE/mmjobs/mobile_manipulator; O=$GITHUB_WORKSPACE/out; mkdir -p $O
s=$(date +%s); bash $R/cloud_jobs/covers_nodock_1216/run.sh > $O/run.log 2>&1; rc=$?
echo "covers_nodock_1216 rc $rc $(( $(date +%s)-s ))s" | tee $O/SUMMARY.txt
cp -r $R/cloud_jobs/covers_nodock_1216/out/. $O/ 2>/dev/null; cat $O/rc.txt >> $O/SUMMARY.txt 2>/dev/null; head -60 $O/RESULT.txt >> $O/SUMMARY.txt 2>/dev/null
exit 0
