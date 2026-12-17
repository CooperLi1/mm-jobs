#!/bin/bash
# Job 63 (wrist lid rev 2) on GitHub Actions. PART=A, B or C. Mirrors cloud_jobs/v2_arm_soapcovers63/JOB.md (no patching here).
set -u
PART=${PART:?}
R=$GITHUB_WORKSPACE/mmjobs/mobile_manipulator
J=$R/cloud_jobs/v2_arm_soapcovers63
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
cp $W/in63/*.step $W/out/soap/ && echo "in63 copied: $(ls $W/out/soap/*.step | wc -l) STEPs" | tee -a $O/SUMMARY.txt
cd $W
run() { n=$1; shift; s=$(date +%s); "$@" > $O/logs/$n.log 2>&1; rc=$?; echo "rc $rc" >> $O/logs/$n.log; echo "STEP $n rc $rc $(( $(date +%s)-s ))s" | tee -a $O/SUMMARY.txt; }
KB=$R/cad/v2_arm_r14/out/prints_extra/KP_J5_PETG_qty1_L_b4relief.step
lid() { tag=$1; shift; run soap_wristlid_$tag env "$@" xvfb-run -a python3 -u soap_wristlid.py; cp out/soap/soap_wristlid.json $O/json/soap_wristlid_$tag.json 2>/dev/null; mkdir -p $O/step; cp out/soap/CV3_lid*.st* $O/step/ 2>/dev/null; for f in $O/step/CV3_lid*; do case $f in *_[ABC]_*|*_released*) ;; *) mv "$f" "${f%.*}_$tag.${f##*.}";; esac; done; }
case $PART in
 A) lid A INB=A; run views63 xvfb-run -a python3 -u views63.py $W/out/soap $O/views ;;
 B) lid B_released INB=B KEEPER_STEP=$KB; lid B_keeperA INB=B; lid A_released INB=A KEEPER_STEP=$KB ;;
 C) lid C INB=C; run views63 xvfb-run -a python3 -u views63.py $W/out/soap $O/views ;;
esac
grep -hE 'SOLID |SOLIDTOL|all_true|GATE|not evaluated|DECLARED|EXCEPTION|VERDICT|WARNING' $O/logs/*.log | cut -c1-220 >> $O/SUMMARY.txt
md5sum soap_wristlid.py ../../v2_arm_r14/arm_v2b.py >> $O/SUMMARY.txt; ls $O/views 2>/dev/null | wc -l | sed 's/^/PNG count /' >> $O/SUMMARY.txt
exit 0
