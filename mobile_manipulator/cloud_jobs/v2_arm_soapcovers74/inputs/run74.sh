#!/bin/bash
# Job v2_arm_soapcovers74: sweep the E4 turret + shoulder shell (concept73 body E1, variants a and b) against the robot body and the other arm.
# Builds E1 itself from the job 73 bundle (concept73.py, same commit), then runs swing74.py. One variant failing does not stop the other.
# Usage: bash run74.sh
set -u
J="$(cd "$(dirname "$0")/.." && pwd)"; R="$(cd "$J/../.." && pwd)"; C="$R/cloud_jobs"; W="$R/cad/v2_arm/arm_covers"; O="$J/out_74"
m8() { if command -v md5sum >/dev/null 2>&1; then md5sum "$1" | cut -c1-8; else md5 -q "$1" | cut -c1-8; fi; }
mkdir -p "$J/out_setup"; L="$J/out_setup/setup.log"; : > "$L"; : > "$J/out_setup/run.log"
# SETUP 1 toolchain
echo "SETUP 1 python $(python3 -c 'import cadquery, scipy, vtk, numpy; print(cadquery.__version__, scipy.__version__, vtk.vtkVersion.GetVTKVersion(), numpy.__version__)' 2>&1 | tail -1)" >> "$L"
# SETUP 2 own manifest (before any copy)
cd "$J"; : > /tmp/mf74.txt
while read m s p; do [ "$(m8 "inputs/$p")" = "$m" ] || echo "MISMATCH $p" >> /tmp/mf74.txt; done < MANIFEST.txt
echo "SETUP 2 manifest $( [ -s /tmp/mf74.txt ] && echo MISMATCH || echo ok ) lines $(wc -l < MANIFEST.txt | tr -d ' ')" >> "$L"
if [ -s /tmp/mf74.txt ]; then cat /tmp/mf74.txt >> "$L"; cat "$L"; echo "STOP: manifest mismatch"; exit 2; fi
# SETUP 3 reused files (job 73 bundle, sbB lift + placed export), paths relative to cloud_jobs/
cd "$C"; : > /tmp/re74.txt
while read m s p; do [ "$(m8 "$p" 2>/dev/null)" = "$m" ] || echo "MISMATCH $p" >> /tmp/re74.txt; done < "$J/REUSED.txt"
echo "SETUP 3 reused $( [ -s /tmp/re74.txt ] && echo MISMATCH || echo ok ) lines $(wc -l < "$J/REUSED.txt" | tr -d ' ')" >> "$L"
if [ -s /tmp/re74.txt ]; then cat /tmp/re74.txt >> "$L"; cat "$L"; echo "STOP: reused-file mismatch"; exit 3; fi
# SETUP 4 copy job 73 cad inputs, then job 74's, over the checkout; prove they landed
cp -R "$C/v2_arm_soapcovers73/inputs/cad/." "$R/cad/"; cp -R "$J/inputs/cad/." "$R/cad/"
echo "SETUP 4 checkout md5 concept73.py $(m8 "$W/concept73.py") swing74.py $(m8 "$W/swing74.py") arm_v2b.py $(m8 "$R/cad/v2_arm_r14/arm_v2b.py")" >> "$L"
# SETUP 5 gripper STEP (the arm file reads it when concept73.py loads it)
mkdir -p "$R/cad/v2_arm/gripper_v2/out" && gunzip -c "$C/v2_arm_soapcovers73/inputs/big/gv2_closed.step.gz" > "$R/cad/v2_arm/gripper_v2/out/gv2_closed.step"
echo "SETUP 5 gripper step md5 $(m8 "$R/cad/v2_arm/gripper_v2/out/gv2_closed.step") bytes $(wc -c < "$R/cad/v2_arm/gripper_v2/out/gv2_closed.step" | tr -d ' ')" >> "$L"
# SETUP 6 clean output folders
rm -rf "$W/out/concept73" "$O"; mkdir -p "$W/out/concept73" "$O/logs" "$O/step"
echo "SETUP 6 out folders clean" >> "$L"
cat "$L"; cp "$L" "$O/logs/setup.log"
export CQW=/nonexistent
cd "$W"
for V in a b; do
  t1=$(date +%s)
  SHOULDER="$V" python3 -u concept73.py > "$O/logs/concept73_E4$V.log" 2>&1; rc=$?
  cp "out/concept73/E4$V/E1_turret_shoulder.step" "$O/step/E1_E4$V.step" 2>/dev/null
  echo "RUN build E4$V rc $rc seconds $(( $(date +%s) - t1 )) E1 $( [ -f "$O/step/E1_E4$V.step" ] && echo yes || echo MISSING )" | tee -a "$J/out_setup/run.log"
done
t1=$(date +%s)
timeout 25m xvfb-run -a python3 -u swing74.py "$O" "$O/step/E1_E4a.step" "$O/step/E1_E4b.step" "$C/sbB_exact_clearance/inputs" "$J/inputs/body" > "$O/swing74.log" 2>&1; rc=$?
echo "RUN swing74 rc $rc seconds $(( $(date +%s) - t1 )) png $(ls "$O"/*.png 2>/dev/null | wc -l | tr -d ' ')" | tee -a "$J/out_setup/run.log"
{
  echo "JOB v2_arm_soapcovers74"
  cat "$J/out_setup/run.log"
  grep -E "^\[.*\] (STEP |lift|body items|trees|SHELL|WORST|RESULT|VARIANT FAILED|PICTURES FAILED|wrote|SWING74)" "$O/swing74.log"
  grep -E "^\[.*\] ROW " "$O/swing74.log" | head -40
  grep -E "Traceback|Error" "$O/swing74.log" | head -5
  cat "$L"
} > "$O/SUMMARY.txt"
if [ -f "$R/handoff/push_results.sh" ]; then bash "$R/handoff/push_results.sh" "v2_arm_soapcovers74" "$O" 2>&1 | tail -2 | tee -a "$J/out_setup/run.log"; fi
cat "$O/SUMMARY.txt"
