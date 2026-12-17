#!/bin/bash
# Job 64 (shoulder rev 11 + shield rev 2) on GitHub Actions. PART=S. Mirrors cloud_jobs/v2_arm_soapcovers64/JOB.md (no patching here).
set -u
PART=${PART:?}
R=$GITHUB_WORKSPACE/mmjobs/mobile_manipulator
J=$R/cloud_jobs/v2_arm_soapcovers64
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
cp $J/inputs/neighbours/*.step $W/out/soap/ && echo "neighbours copied: $(ls $W/out/soap/*.step | wc -l) STEPs" | tee -a $O/SUMMARY.txt
cd $W
run() { n=$1; shift; s=$(date +%s); "$@" > $O/logs/$n.log 2>&1; rc=$?; echo "rc $rc" >> $O/logs/$n.log; echo "STEP $n rc $rc $(( $(date +%s)-s ))s" | tee -a $O/SUMMARY.txt; }
mkdir -p $O/step $O/stl
run soap_knuckle env CHECK=0 RENDER=0 python3 -u soap_knuckle.py
run soap_shoulder_own env CHEEK=1 OWNONLY=1 python3 -u soap_shoulder.py
run soap_shoulder env CHEEK=1 xvfb-run -a python3 -u soap_shoulder.py
cp out/soap/CV1_*.step out/soap/soap_shoulder*.json $O/step/ 2>/dev/null; cp out/soap/*.json $O/json/ 2>/dev/null
run soap_shoulder2 xvfb-run -a python3 -u soap_shoulder2.py
cp out/soap/CV2_knuckle_shield*.step $O/step/ 2>/dev/null; cp out/soap/*.json $O/json/ 2>/dev/null
run export64 python3 -u export64.py $W/out/soap $O/stl
grep -hE 'SOLID |SOLIDTOL|all_true|GATE|DECLARED|EXCEPTION|VERDICT|WARNING|not evaluated|WALL' $O/logs/*.log | cut -c1-240 >> $O/SUMMARY.txt
md5sum soap_shoulder.py soap_shoulder2.py export64.py ../../v2_arm_r14/arm_v2b.py >> $O/SUMMARY.txt
run views64 xvfb-run -a python3 -u views64.py $W/out/soap $O/views
ls $O/views 2>/dev/null | wc -l | sed 's/^/PNG count /' >> $O/SUMMARY.txt; du -sh $O >> $O/SUMMARY.txt
exit 0
