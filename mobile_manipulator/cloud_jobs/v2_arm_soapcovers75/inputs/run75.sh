#!/bin/bash
# Job v2_arm_soapcovers75: faster rerun of job 74. Sweeps the E4 turret + shoulder shell (both variants, STEP from job 74's
# cloud build, in inputs/step) against the robot body and the other arm. No CAD build in this job.
# Usage: bash inputs/run75.sh   (from cloud_jobs/v2_arm_soapcovers75, or any folder)
set -u
J="$(cd "$(dirname "$0")/.." && pwd)"; R="$(cd "$J/../.." && pwd)"; C="$R/cloud_jobs"; O="$J/out_75"
m8() { if command -v md5sum >/dev/null 2>&1; then md5sum "$1" | cut -c1-8; else md5 -q "$1" | cut -c1-8; fi; }
mkdir -p "$J/out_setup"; L="$J/out_setup/setup.log"; : > "$L"; : > "$J/out_setup/run.log"
# SETUP 1 toolchain
echo "SETUP 1 python $(python3 -c 'import cadquery, scipy, vtk, numpy; print(cadquery.__version__, scipy.__version__, vtk.vtkVersion.GetVTKVersion(), numpy.__version__)' 2>&1 | tail -1)" >> "$L"
# SETUP 2 own manifest
cd "$J"; : > /tmp/mf75.txt
while read m s p; do [ "$(m8 "inputs/$p")" = "$m" ] || echo "MISMATCH $p" >> /tmp/mf75.txt; done < MANIFEST.txt
echo "SETUP 2 manifest $( [ -s /tmp/mf75.txt ] && echo MISMATCH || echo ok ) lines $(wc -l < MANIFEST.txt | tr -d ' ')" >> "$L"
if [ -s /tmp/mf75.txt ]; then cat /tmp/mf75.txt >> "$L"; cat "$L"; echo "STOP: manifest mismatch"; exit 2; fi
# SETUP 3 reused sbB lift + placed export (paths relative to cloud_jobs/)
cd "$C"; : > /tmp/re75.txt
while read m s p; do [ "$(m8 "$p" 2>/dev/null)" = "$m" ] || echo "MISMATCH $p" >> /tmp/re75.txt; done < "$J/REUSED.txt"
echo "SETUP 3 reused $( [ -s /tmp/re75.txt ] && echo MISMATCH || echo ok ) lines $(wc -l < "$J/REUSED.txt" | tr -d ' ')" >> "$L"
if [ -s /tmp/re75.txt ]; then cat /tmp/re75.txt >> "$L"; cat "$L"; echo "STOP: reused-file mismatch"; exit 3; fi
# SETUP 4 clean output folder
rm -rf "$O"; mkdir -p "$O"; echo "SETUP 4 out folder clean; swing75.py $(m8 "$J/inputs/cad/v2_arm/arm_covers/swing75.py")" >> "$L"
cat "$L"
t1=$(date +%s)
cd "$J/inputs/cad/v2_arm/arm_covers"
timeout 14m xvfb-run -a python3 -u swing75.py "$O" "$J/inputs/step/E1_E4a.step" "$J/inputs/step/E1_E4b.step" "$C/sbB_exact_clearance/inputs" "$J/inputs/body" > "$O/swing75.log" 2>&1; rc=$?
echo "RUN swing75 rc $rc seconds $(( $(date +%s) - t1 )) png $(ls "$O"/*.png 2>/dev/null | wc -l | tr -d ' ')" | tee -a "$J/out_setup/run.log"
{
  echo "JOB v2_arm_soapcovers75"
  cat "$J/out_setup/run.log"
  grep -E "^\[.*\] (STEP |lift|body items|own shoulder|SHELL|ARM|swept|REFINE|WORST|RESULT|VARIANT FAILED|PICTURES FAILED|wrote|SWING75)" "$O/swing75.log"
  grep -E "^\[.*\] ROW " "$O/swing75.log" | head -40
  grep -E "Traceback|Error" "$O/swing75.log" | head -5
  cat "$L"
} > "$O/SUMMARY.txt"
cp "$L" "$O/setup.log"
cat "$O/SUMMARY.txt"
