#!/bin/bash
# Job 67 (band + forearm rev 14) on GitHub Actions, part H. Mirrors cloud_jobs/v2_arm_soapcovers67/JOB.md: nine logged SETUP steps, then steps 1-10.
# Results go out as a workflow artifact (O = $GITHUB_WORKSPACE/out) instead of push_results.sh.
set -u
R=$GITHUB_WORKSPACE/mmjobs/mobile_manipulator
J=$R/cloud_jobs/v2_arm_soapcovers67
W=$R/cad/v2_arm/arm_covers
O=$GITHUB_WORKSPACE/out
mkdir -p $O/logs; L=$O/logs/setup.log; : > $L
# SETUP 1
echo "SETUP 1 python $(python3 -c 'import cadquery, scipy; print(cadquery.__version__, scipy.__version__)')" >> $L
# SETUP 2
cd $J && while read m s p; do [ "$(md5sum inputs/$p | cut -c1-8)" = "$m" ] || echo MISMATCH $p; done < MANIFEST.txt > /tmp/mf.txt
[ -s /tmp/mf.txt ] && cat /tmp/mf.txt | tee -a $O/SUMMARY.txt || echo "MANIFEST ok" | tee -a $O/SUMMARY.txt
echo "SETUP 2 manifest $( [ -s /tmp/mf.txt ] && echo MISMATCH || echo ok ) lines $(wc -l < MANIFEST.txt)" >> $L
[ -s /tmp/mf.txt ] && { cat $L >> $O/SUMMARY.txt; exit 8; }
# SETUP 3
cp -R $J/inputs/cad/. $R/cad/
echo "SETUP 3 copied cad files $(cd $J/inputs && find cad -type f | wc -l)" >> $L
# SETUP 4
want="984e591e 9541d043 45839a87 6e56ec13 65dd161a 3449cda6 bac90633 242d1f09 8650aa8b 6b219fcd"
chk() { cd $R && md5sum cad/v2_arm/arm_covers/soap_upperarm.py cad/v2_arm/arm_covers/soap_forearm.py cad/v2_arm/arm_covers/covergap66.py cad/v2_arm/arm_covers/shieldfold66.py cad/v2_arm/arm_covers/views66.py cad/v2_arm/arm_covers/cable_screen.py cad/v2_arm_r14/arm_v2b.py cad/v2_arm_r14/cable_fast.py cad/v2_arm_r14/diag/loops/J3.npz cad/v2_arm_r14/diag/loops/AB2.npz | cut -c1-8 | tr '\n' ' ' | sed 's/ $//'; }
got=$(chk); [ "$got" = "$want" ] || { cp -R $J/inputs/cad/. $R/cad/; got=$(chk); }
echo "SETUP 4 checkout md5 $got" >> $L
[ "$got" = "$want" ] || { echo "SETUP 4 MISMATCH want $want" | tee -a $L $O/SUMMARY.txt; cat $L >> $O/SUMMARY.txt; exit 7; }
# SETUP 5
mkdir -p $R/cad/v2_arm/gripper_v2/out && gunzip -c $J/big/gv2_closed.step.gz > $R/cad/v2_arm/gripper_v2/out/gv2_closed.step
echo "SETUP 5 gripper step $(md5sum $J/big/gv2_closed.step.gz | cut -c1-8) bytes $(stat -c %s $R/cad/v2_arm/gripper_v2/out/gv2_closed.step)" >> $L
# SETUP 6
echo "SETUP 6 neighbour steps $(ls $W/nb66/*.step | wc -l)" >> $L
# SETUP 7
rm -rf $W/out/soap; mkdir -p $W/out/soap $O/logs $O/json $O/step $O/step_rail13 $O/stl $O/views
echo "SETUP 7 out folders made" >> $L
# SETUP 8 (no token on Actions: results leave as the workflow artifact)
echo "SETUP 8 TOKEN not used (GitHub Actions artifact covers67H)" >> $L
# SETUP 9
export CQW=/nonexistent
echo "SETUP 9 switches set in env: $(env | grep -E '^(FOLDLOW|RAIL13|YFK_IN|FORK_OVER|FRSS|SQ14|NREL14|TONGREL|CORN14|EDGEREL|T07|T05REC|MF=)' | wc -l)" >> $L
cat $L | tee -a $O/SUMMARY.txt
[ $(grep -c '^SETUP' $L) = 9 ] || { echo "SETUP lines not 9" | tee -a $O/SUMMARY.txt; exit 6; }
cd $W
run() { n=$1; shift; s=$(date +%s); "$@" > $O/logs/$n.log 2>&1; rc=$?; echo "rc $rc" >> $O/logs/$n.log; echo "STEP $n rc $rc $(( $(date +%s)-s ))s" | tee -a $O/SUMMARY.txt; }
# 1
run soap_forearm timeout 40m xvfb-run -a python3 -u soap_forearm.py
cp out/soap/CV3_*.step $O/step/ 2>/dev/null; cp out/soap/soap_forearm.json $O/json/ 2>/dev/null
# 2
cp nb66/*.step out/soap/; ls -la out/soap/*.step > $O/logs/steps_ls.log
echo "RUN 2 neighbour steps in out/soap: $(ls out/soap/CV1_*.step out/soap/CV2_knuckle*.step out/soap/CV4_*.step out/soap/CV5_*.step 2>/dev/null | wc -l)" | tee -a $L $O/SUMMARY.txt
# 3
run soap_upperarm timeout 45m xvfb-run -a python3 -u soap_upperarm.py
cp out/soap/CV2_in.step out/soap/CV2_out.step $O/step/ 2>/dev/null; cp out/soap/soap_upperarm.json $O/json/ 2>/dev/null
# 4, 5, 6
run covergap66 python3 -u covergap66.py $W/out/soap
run shieldfold66 python3 -u shieldfold66.py $W/out/soap
run export66 python3 -u $J/inputs/export66.py $W/out/soap $O
cp out/soap/*.json $O/json/ 2>/dev/null
# 7 SUMMARY
md5sum soap_forearm.py soap_upperarm.py covergap66.py shieldfold66.py views66.py cable_screen.py ../../v2_arm_r14/arm_v2b.py $J/inputs/export66.py $J/inputs/stlwall.py out/soap/CV1_hub.step >> $O/SUMMARY.txt
grep -hE '^arm |FOLDLOW|TIGHTENING SPEC|REV14|own metal with each half shrunk|DECLARED EXCEPTION|script soap_|CV3_.* \{|halves |TWOLINE|  screw T|CABLE UNDER|RISE LEAD UNDER|CABLE SPLIT|CABLE COVER-CAUSED|VERDICT|ready_except_owner|renders skipped|^T07 |RETIRED in rev 13|T06 ring ends|NOTCH_ROUND|margins set in rev 12|NO bottom rail|SOLID|  input|own gap, finished|own worst points|fork sheet B3c|T06 head|neighbour exact|neighbour min gap|neighbours under|screw heads / tips|cable gaps|cable exact|OVERSHOOT row|cable poses|slide-off vs cables|all_true|Traceback|Error' $O/logs/soap_forearm.log $O/logs/soap_upperarm.log | cut -c1-1500 >> $O/SUMMARY.txt
grep -hE 'FOLDLOW|self-test|COVERGAP|SHIELDFOLD|^  row|EXPORT66|Traceback' $O/logs/covergap66.log $O/logs/shieldfold66.log $O/logs/export66.log >> $O/SUMMARY.txt
grep -hE 'STLWALL' $O/logs/export66.log | cut -c1-1200 >> $O/SUMMARY.txt
# 8
run views66 xvfb-run -a python3 -u views66.py $W/out/soap $O/views
grep -h 'STEP FAILED' $O/logs/views66.log >> $O/SUMMARY.txt
# 9
run soap_upperarm_rail13 env RAIL13=1 OWNONLY=1 xvfb-run -a python3 -u soap_upperarm.py
cp out/soap/CV2_in.step out/soap/CV2_out.step $O/step_rail13/ 2>/dev/null; cp out/soap/soap_upperarm.json $O/json/soap_upperarm_rail13.json 2>/dev/null
grep -hE 'SOLID|halves overlap|VERDICT own' $O/logs/soap_upperarm_rail13.log | cut -c1-300 >> $O/SUMMARY.txt
# 10
echo "PNG count $(ls $O/views/*.png 2>/dev/null | wc -l)" | tee -a $O/SUMMARY.txt
cat $L >> $O/SUMMARY.txt; du -sh $O | tee -a $O/SUMMARY.txt
exit 0
