#!/bin/bash
# Job 65 (wrist rev 17 + no-roof variant) on GitHub Actions. PART=A or B. Mirrors cloud_jobs/v2_arm_soapcovers65/JOB.md (no patching here).
set -u
PART=${PART:?}
R=$GITHUB_WORKSPACE/mmjobs/mobile_manipulator
J=$R/cloud_jobs/v2_arm_soapcovers65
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
if [ $PART = C ]; then
  run soap_wrist_own env OWNONLY=1 xvfb-run -a python3 -u soap_wrist.py; cp $W/out/soap/soap_wrist.json $O/json/soap_wrist_own.json 2>/dev/null
  run soap_wrist_own_noroof env FORKROOF=0 OWNONLY=1 OUTSUB=noroof xvfb-run -a python3 -u soap_wrist.py; cp $W/out/soap/noroof/soap_wrist.json $O/json/soap_wrist_own_noroof.json 2>/dev/null; mkdir -p $O/step_noroof; cp $W/out/soap/noroof/*.step $O/step_noroof/ 2>/dev/null
  run export65 python3 -u $J/inputs/export65.py $W/out/soap $O
  mkdir -p $O/step; run heal58 python3 -u $J/inputs/heal58.py $W/out/soap $O
  run soap_wristlid xvfb-run -a python3 -u soap_wristlid.py; cp $W/out/soap/soap_wristlid.json $O/json/ 2>/dev/null
else
  run soap_wrist_$PART env SWEEPS=$PART timeout 130m xvfb-run -a python3 -u soap_wrist.py; cp $W/out/soap/soap_wrist.json $O/json/soap_wrist_$PART.json 2>/dev/null
fi
md5sum soap_wrist.py soap_forearm.py ../../v2_arm_r14/arm_v2b.py >> $O/SUMMARY.txt
grep -nE 'TWOLINE|STACKLAP|LAPCORNER|SEATEXEMPT|DECLARED|GATES|STLWALL|EXPORT65|script soap_wrist.py md5|FLOORSLOT|floor_slot|^arm |SOLID |SOLIDTOL |CAVWALL |COVERAGE |STACKTOL |MINWALL |CV4 pods valid|CV4 roof / tunnel valid|head shell valid|CV5 halves valid|NOTE|WARNING|VERDICT|pass_own_only|verdict row|slide-off|CONTACT BLOCK|free loops|all_true_|SWEEPS part|  row |Traceback|^PART|EXPORT52|FLOORSLOT|TWOLINE|HEAL|row fork side vs lid|row cables|SOLID CV3_lid' $O/logs/soap_wrist_*.log $O/logs/export52.log $O/logs/heal58.log $O/logs/soap_wristlid.log 2>/dev/null >> $O/SUMMARY.txt
if [ $PART = C ]; then
  run views52 xvfb-run -a python3 -u views52.py $W/out/soap $O/views
  cp $W/out/soap/CV3_*.step $W/out/soap/noroof/ 2>/dev/null; run views52_noroof xvfb-run -a python3 -u views52.py $W/out/soap/noroof $O/views_noroof
  echo "PNG count $(ls $O/views/*.png 2>/dev/null | wc -l)" | tee -a $O/SUMMARY.txt
fi
du -sh $O | tee -a $O/SUMMARY.txt
exit 0
