#!/bin/bash
# GELLO rev6n full recheck on GitHub Actions: runs stage_$STAGE.sh in the foreground, then copies stage_$STAGE as the artifact.
set -u
ROOT=$GITHUB_WORKSPACE/mmjobs/mobile_manipulator; J=$ROOT/cloud_jobs/gello_r6n
O=$GITHUB_WORKSPACE/out; mkdir -p $O
s=$(date +%s); bash $J/stage_$STAGE.sh $ROOT > $O/runner.log 2>&1; rc=$?
echo "stage $STAGE rc $rc $(( $(date +%s)-s ))s" > $O/SUMMARY.txt
cp -r $J/stage_$STAGE $O/ 2>/dev/null
cat $J/stage_$STAGE/steps.txt >> $O/SUMMARY.txt 2>/dev/null
grep -h -i -E "hits|clashing|ACCEPTED|interferences|blocked|canary|PARK gravity" $J/stage_$STAGE/log_*.txt >> $O/SUMMARY.txt 2>/dev/null
exit 0
