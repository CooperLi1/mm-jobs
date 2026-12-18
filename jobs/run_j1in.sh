#!/bin/bash
# J1 inward-limit pictures 12-17 (fw1217 setup + render_j1in.py) (visual_1217 C job with scenes_fw.py as scenes.py).
# Visual review 12-17 (read-only renders + interference screen). PART: P (35 metal parts), A1/A2 (assembly renders, scenes split), C1/C2 (BRep interference, scenes split).
# Every setup step is logged to $O/logs/setup.log; any md5 mismatch stops the run.
set -u
R=$GITHUB_WORKSPACE/mmjobs/mobile_manipulator
VJ=$R/cloud_jobs/visual_1217
SBB=$R/cloud_jobs/sbB_exact_clearance/inputs
J67=$R/cloud_jobs/v2_arm_soapcovers67
W=$R/cad/v2_arm/arm_covers
O=$GITHUB_WORKSPACE/out
mkdir -p $O/logs; L=$O/logs/setup.log; : > $L
echo "SETUP 1 python $(python3 -c 'import cadquery, scipy, vtk, PIL; print(cadquery.__version__, scipy.__version__, vtk.VTK_VERSION, PIL.__version__)') part $PART" >> $L
# 2: own inputs, every file, full md5 logged
cd $VJ/inputs; : > $O/logs/inputs_md5_got.txt; bad=0
while read m f; do g=$(md5sum "$f" | cut -d' ' -f1); echo "$g $f" >> $O/logs/inputs_md5_got.txt; [ "$g" = "$m" ] || { echo "MISMATCH $f want $m got $g" >> $L; bad=1; }; done < $VJ/MANIFEST.txt
echo "SETUP 2 own inputs $(wc -l < $O/logs/inputs_md5_got.txt) of $(wc -l < $VJ/MANIFEST.txt) checked, mismatch=$bad" >> $L
[ $bad = 0 ] || { cat $L; exit 2; }
# 3: reused bundles (sbB lift + placed export, job 67 arm bundle), every file, full md5 logged
cd $R/cloud_jobs; : > $O/logs/reused_md5_got.txt
while read m f; do g=$(md5sum "$f" 2>/dev/null | cut -d' ' -f1); echo "$g $f" >> $O/logs/reused_md5_got.txt; [ "$g" = "$m" ] || { echo "MISMATCH $f want $m got $g" >> $L; bad=1; }; done < $VJ/REUSED.txt
echo "SETUP 3 reused inputs $(wc -l < $O/logs/reused_md5_got.txt) of $(wc -l < $VJ/REUSED.txt) checked, mismatch=$bad" >> $L
[ $bad = 0 ] || { cat $L; exit 3; }
# 4: stage the job 67 arm bundle over the checkout (as job 67 SETUP 3-5) and prove it landed
cp -R $J67/inputs/cad/. $R/cad/
want="984e591e 9541d043 45839a87 6e56ec13 65dd161a 3449cda6 bac90633 242d1f09 8650aa8b 6b219fcd"
got=$(cd $R && md5sum cad/v2_arm/arm_covers/soap_upperarm.py cad/v2_arm/arm_covers/soap_forearm.py cad/v2_arm/arm_covers/covergap66.py cad/v2_arm/arm_covers/shieldfold66.py cad/v2_arm/arm_covers/views66.py cad/v2_arm/arm_covers/cable_screen.py cad/v2_arm_r14/arm_v2b.py cad/v2_arm_r14/cable_fast.py cad/v2_arm_r14/diag/loops/J3.npz cad/v2_arm_r14/diag/loops/AB2.npz | cut -c1-8 | tr '\n' ' ' | sed 's/ $//')
echo "SETUP 4 arm bundle checkout md5 $got" >> $L
[ "$got" = "$want" ] || { echo "SETUP 4 MISMATCH want $want" >> $L; cat $L; exit 4; }
mkdir -p $R/cad/v2_arm/gripper_v2/out && gunzip -c $J67/big/gv2_closed.step.gz > $R/cad/v2_arm/gripper_v2/out/gv2_closed.step
echo "SETUP 5 gripper $(md5sum $J67/big/gv2_closed.step.gz | cut -c1-8) bytes $(stat -c %s $R/cad/v2_arm/gripper_v2/out/gv2_closed.step); nb66 steps $(ls $W/nb66/*.step | wc -l); loops $(ls $R/cad/v2_arm_r14/out_loops/*.step $R/cad/assembly/onshape_param/armv2p/ref/loops_fbfa5453/*.step 2>/dev/null | wc -l)" >> $L
# 6: scripts into the cover folder (same relative paths as views66.py)
cp $R/cloud_jobs/v2_arm_j1in_pics_1217/render_j1in.py $VJ/scripts/; cp $VJ/scripts/*.py $W/; cp $R/cloud_jobs/v2_arm_fwrules_1217/scenes_fw.py $W/scenes.py; echo "SETUP 6 scripts $(cd $W && md5sum vcommon.py render_parts.py asm_load.py render_asm.py check_asm.py scenes.py | cut -c1-8 | tr '\n' ' ')" >> $L
export CQW=/nonexistent VJ SBB
cat $L
echo "SETUP 7 j1in $(md5sum $VJ/scripts/render_j1in.py $R/cloud_jobs/v2_arm_j1in_pics_1217/red_parts.json | cut -c1-8 | tr '\n' ' ')" | tee -a $L
cd $W
s=$(date +%s)
case $PART in
  J) timeout 60m xvfb-run -a python3 -u $VJ/scripts/render_j1in.py $O/out_j1in $R/cloud_jobs/v2_arm_j1in_pics_1217/red_parts.json > $O/logs/render_j1in.log 2>&1; rc=$? ;;
  P) timeout 100m xvfb-run -a python3 -u render_parts.py $VJ/inputs/metal $O/parts > $O/logs/render_parts.log 2>&1; rc=$? ;;
  A1|A2) SCENE_PART=${PART#A} timeout 100m xvfb-run -a python3 -u render_asm.py $O/asm > $O/logs/render_asm.log 2>&1; rc=$? ;;
  C1|C2) SCENE_PART=${PART#C} CHECK_MIN=100 timeout 115m python3 -u check_asm.py $O/check > $O/logs/check_asm.log 2>&1; rc=$? ;;
esac
echo "RUN $PART rc $rc $(( $(date +%s)-s ))s" | tee -a $L
grep -hE 'Traceback|FAILED|PLACEMENT|POSECHECK|GROUP|C4 bbox|lift solids|left arm|MISSING|DONE|SCENE |TIME LIMIT|PART ' $O/logs/*.log | cut -c1-600 > $O/SUMMARY.txt
cat $L >> $O/SUMMARY.txt; du -sh $O >> $O/SUMMARY.txt
exit 0
