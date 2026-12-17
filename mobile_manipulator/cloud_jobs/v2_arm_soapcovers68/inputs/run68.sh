#!/bin/bash
# Job v2_arm_soapcovers68: concept pictures A, B, C (concept68.py + views68.py). One CAD process at a time. A concept that fails does not stop the others.
# Usage: bash run68.sh            (from anywhere; finds the repo from its own path)   |   CONCEPTS="A C" bash run68.sh   to run a subset
set -u
J="$(cd "$(dirname "$0")/.." && pwd)"; R="$(cd "$J/../.." && pwd)"; W="$R/cad/v2_arm/arm_covers"
m8() { if command -v md5sum >/dev/null 2>&1; then md5sum "$1" | cut -c1-8; else md5 -q "$1" | cut -c1-8; fi; }
mkdir -p "$J/out_setup"; L="$J/out_setup/setup.log"; : > "$L"
# SETUP 1 toolchain
echo "SETUP 1 python $(python3 -c 'import cadquery, vtk, numpy; print(cadquery.__version__, vtk.vtkVersion.GetVTKVersion(), numpy.__version__)' 2>&1 | tail -1)" >> "$L"
# SETUP 2 manifest (before any copy)
cd "$J"; : > /tmp/mf68.txt
while read m s p; do [ "$(m8 "inputs/$p")" = "$m" ] || echo "MISMATCH $p" >> /tmp/mf68.txt; done < MANIFEST.txt
echo "SETUP 2 manifest $( [ -s /tmp/mf68.txt ] && echo MISMATCH || echo ok ) lines $(wc -l < MANIFEST.txt | tr -d ' ')" >> "$L"
if [ -s /tmp/mf68.txt ]; then cat /tmp/mf68.txt >> "$L"; cat "$L"; echo "STOP: manifest mismatch"; exit 2; fi
# SETUP 3 copy the inputs over the checkout
cp -R "$J/inputs/cad/." "$R/cad/"
echo "SETUP 3 copied cad files $(cd "$J/inputs" && find cad -type f | wc -l | tr -d ' ')" >> "$L"
# SETUP 4 prove the copy landed
echo "SETUP 4 checkout md5 concept68.py $(m8 "$W/concept68.py") views68.py $(m8 "$W/views68.py") arm_v2b.py $(m8 "$R/cad/v2_arm_r14/arm_v2b.py")" >> "$L"
# SETUP 5 gripper STEP (the arm file reads it when it loads)
mkdir -p "$R/cad/v2_arm/gripper_v2/out" && gunzip -c "$J/inputs/big/gv2_closed.step.gz" > "$R/cad/v2_arm/gripper_v2/out/gv2_closed.step"
echo "SETUP 5 gripper step md5 $(m8 "$R/cad/v2_arm/gripper_v2/out/gv2_closed.step") bytes $(wc -c < "$R/cad/v2_arm/gripper_v2/out/gv2_closed.step" | tr -d ' ')" >> "$L"
# SETUP 6 today's cover STEPs for the cameras
echo "SETUP 6 reference steps $(ls "$J"/inputs/ref_today/*.step | wc -l | tr -d ' ')" >> "$L"
# SETUP 7 clean output folders
rm -rf "$W/out/concept68"; mkdir -p "$W/out/concept68"
echo "SETUP 7 out folders clean" >> "$L"
cat "$L"
export CQW=/nonexistent
cd "$W"
for C in ${CONCEPTS:-A B C}; do
  O="$J/out_$C"; rm -rf "$O"; mkdir -p "$O/logs" "$O/step" "$O/views"; cp "$L" "$O/logs/setup.log"
  t1=$(date +%s)
  CONCEPT=$C python3 -u concept68.py > "$O/logs/concept68_$C.log" 2>&1; rcb=$?; echo "rc $rcb" >> "$O/logs/concept68_$C.log"
  t2=$(date +%s)
  cp out/concept68/$C/*.step "$O/step/" 2>/dev/null; cp out/concept68/$C/concept68.json "$O/" 2>/dev/null
  rcv=none
  if [ -f "out/concept68/$C/concept68.json" ]; then
    xvfb-run -a python3 -u views68.py "$W/out/concept68/$C" "$O/views" "$J/inputs/ref_today" > "$O/logs/views68_$C.log" 2>&1; rcv=$?; echo "rc $rcv" >> "$O/logs/views68_$C.log"
  fi
  t3=$(date +%s)
  {
    echo "JOB v2_arm_soapcovers68 concept $C"
    echo "build rc $rcb seconds $((t2 - t1)); views rc $rcv seconds $((t3 - t2)); steps $(ls "$O/step" 2>/dev/null | wc -l | tr -d ' '); png $(ls "$O/views"/*.png 2>/dev/null | wc -l | tr -d ' ') (6 expected)"
    grep -E "^(arm |script concept68|PART |BUILD |NOTE |CONCEPT |CONCEPT68 |   )" "$O/logs/concept68_$C.log"
    grep -E "^(STEP |VIEWS68|CAMERA|camera |REFERENCE|MISSING|EXTRA MISSING|tray context|reference )" "$O/logs/views68_$C.log" 2>/dev/null
    cat "$L"
  } > "$O/SUMMARY.txt"
  echo "RUN $C build rc $rcb views rc $rcv png $(ls "$O/views"/*.png 2>/dev/null | wc -l | tr -d ' ')" | tee -a "$J/out_setup/run.log"
  if [ -f "$R/handoff/push_results.sh" ]; then bash "$R/handoff/push_results.sh" "v2_arm_soapcovers68$C" "$O" 2>&1 | tail -2 | tee -a "$J/out_setup/run.log"; fi
done
cat "$J/out_setup/run.log"
