#!/bin/bash
# Job 61 (band rev 12 + checks) on GitHub Actions. PART=A or B. Mirrors cloud_jobs/v2_arm_soapcovers61/JOB.md (no patching here).
set -u
PART=${PART:?}
R=$GITHUB_WORKSPACE/mmjobs/mobile_manipulator
J=$R/cloud_jobs/v2_arm_soapcovers61
W=$R/cad/v2_arm/arm_covers
O=$GITHUB_WORKSPACE/out
mkdir -p $O/logs $O/json
cd $R && cp -r $J/inputs/. . || exit 9
mkdir -p cad/v2_arm/gripper_v2/out && gunzip -c $J/big/gv2_closed.step.gz > cad/v2_arm/gripper_v2/out/gv2_closed.step
echo "PART $PART; gripper md5 $(md5sum cad/v2_arm/gripper_v2/out/gv2_closed.step | cut -c1-8)" | tee -a $O/SUMMARY.txt
bad=0; while read m s f; do h=$(md5sum "$J/inputs/$f" 2>/dev/null | cut -c1-8); z=$(stat -c %s "$J/inputs/$f" 2>/dev/null); [ "$h" = "$m" ] && [ "$z" = "$s" ] || { echo "MANIFEST BAD $f" | tee -a $O/SUMMARY.txt; bad=1; }; done < $J/MANIFEST.txt
[ $bad = 0 ] && echo "MANIFEST ok" | tee -a $O/SUMMARY.txt || exit 8
export CQW=/nonexistent
rm -rf $W/out/soap; mkdir -p $W/out/soap
cd $W
run() { n=$1; shift; s=$(date +%s); "$@" > $O/logs/$n.log 2>&1; rc=$?; echo "rc $rc" >> $O/logs/$n.log; echo "STEP $n rc $rc $(( $(date +%s)-s ))s" | tee -a $O/SUMMARY.txt; }
run soap_forearm env T14=1 xvfb-run -a python3 -u soap_forearm.py
cp nb61/*.step out/soap/; ls -la out/soap/*.step > $O/logs/steps_ls.log
run soap_upperarm timeout 40m xvfb-run -a python3 -u soap_upperarm.py
run covergap61 python3 -u covergap61.py $W/out/soap
run shieldfold61 python3 -u shieldfold61.py $W/out/soap
mkdir -p $O/step; cp $W/out/soap/CV3_*.step $W/out/soap/CV2_in.step $W/out/soap/CV2_out.step $O/step/ 2>/dev/null; cp $W/out/soap/*.json $O/json/ 2>/dev/null
md5sum soap_forearm.py soap_upperarm.py covergap61.py shieldfold61.py views61.py ../../v2_arm_r14/arm_v2b.py >> $O/SUMMARY.txt
grep -nE 'SOLID |DECLARED|EXCEPTION|LEGAL|FORBIDDEN|cover_caused|NOTE|WARNING|VERDICT|pass_own_only|all_true|ready_except|verdict row|slide-off|row |TWOLINE|CAP |renders skipped|GAP|Traceback' $O/logs/soap_*.log $O/logs/covergap61.log $O/logs/shieldfold61.log 2>/dev/null >> $O/SUMMARY.txt
run views61 xvfb-run -a python3 -u views61.py $W/out/soap $O/views
echo "PNG count $(ls $O/views/*.png 2>/dev/null | wc -l)" | tee -a $O/SUMMARY.txt
du -sh $O | tee -a $O/SUMMARY.txt
exit 0
