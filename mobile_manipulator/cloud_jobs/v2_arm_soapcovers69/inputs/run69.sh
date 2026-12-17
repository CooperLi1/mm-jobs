#!/bin/bash
# Job v2_arm_soapcovers69: concept D (sleeves grown over the motors) next to concept B, twelve pictures each, then the clearance / cable / exposure tables for D.
# Order: setup, build B, build D, pictures B, pictures D (pushed), LAST the sweep for D on its own time limit (pictures are already out if it runs long).
# Usage: bash run69.sh     |   CONCEPTS="D" bash run69.sh   |   SWEEP=0 bash run69.sh (no tables)   |   SWEEP_MIN=50 (sweep time limit, minutes)
set -u
J="$(cd "$(dirname "$0")/.." && pwd)"; R="$(cd "$J/../.." && pwd)"; W="$R/cad/v2_arm/arm_covers"
m8() { if command -v md5sum >/dev/null 2>&1; then md5sum "$1" | cut -c1-8; else md5 -q "$1" | cut -c1-8; fi; }
mkdir -p "$J/out_setup"; L="$J/out_setup/setup.log"; : > "$L"; : > "$J/out_setup/run.log"
# SETUP 1 toolchain
echo "SETUP 1 python $(python3 -c 'import cadquery, vtk, numpy, scipy; print(cadquery.__version__, vtk.vtkVersion.GetVTKVersion(), numpy.__version__, scipy.__version__)' 2>&1 | tail -1)" >> "$L"
# SETUP 2 manifest (before any copy)
cd "$J"; : > /tmp/mf69.txt
while read m s p; do [ "$(m8 "inputs/$p")" = "$m" ] || echo "MISMATCH $p" >> /tmp/mf69.txt; done < MANIFEST.txt
echo "SETUP 2 manifest $( [ -s /tmp/mf69.txt ] && echo MISMATCH || echo ok ) lines $(wc -l < MANIFEST.txt | tr -d ' ')" >> "$L"
if [ -s /tmp/mf69.txt ]; then cat /tmp/mf69.txt >> "$L"; cat "$L"; echo "STOP: manifest mismatch"; exit 2; fi
# SETUP 3 copy the inputs over the checkout
cp -R "$J/inputs/cad/." "$R/cad/"
echo "SETUP 3 copied cad files $(cd "$J/inputs" && find cad -type f | wc -l | tr -d ' ')" >> "$L"
# SETUP 4 prove the copy landed
echo "SETUP 4 checkout md5 concept69.py $(m8 "$W/concept69.py") views69.py $(m8 "$W/views69.py") sweep69.py $(m8 "$W/sweep69.py") arm_v2b.py $(m8 "$R/cad/v2_arm_r14/arm_v2b.py") cable_fast.py $(m8 "$R/cad/v2_arm_r14/cable_fast.py")" >> "$L"
# SETUP 5 gripper STEP (the arm file reads it when it loads)
mkdir -p "$R/cad/v2_arm/gripper_v2/out" && gunzip -c "$J/inputs/big/gv2_closed.step.gz" > "$R/cad/v2_arm/gripper_v2/out/gv2_closed.step"
echo "SETUP 5 gripper step md5 $(m8 "$R/cad/v2_arm/gripper_v2/out/gv2_closed.step") bytes $(wc -c < "$R/cad/v2_arm/gripper_v2/out/gv2_closed.step" | tr -d ' ')" >> "$L"
# SETUP 6 today's cover STEPs for the cameras
echo "SETUP 6 reference steps $(ls "$J"/inputs/ref_today/*.step | wc -l | tr -d ' ')" >> "$L"
# SETUP 7 cable loop shapes for the cable table (cable_fast.py reads diag/loops/*.npz next to itself)
echo "SETUP 7 cable loops $(ls "$R"/cad/v2_arm_r14/diag/loops/*.npz | wc -l | tr -d ' ') npz, md5 of all $(cat "$R"/cad/v2_arm_r14/diag/loops/*.npz | { if command -v md5sum >/dev/null 2>&1; then md5sum; else md5 -q; fi; } | cut -c1-8)" >> "$L"
# SETUP 8 clean output folders
rm -rf "$W/out/concept69"; mkdir -p "$W/out/concept69"
echo "SETUP 8 out folders clean" >> "$L"
cat "$L"
export CQW=/nonexistent
cd "$W"
CS="${CONCEPTS:-B D}"
push() { if [ -f "$R/handoff/push_results.sh" ]; then bash "$R/handoff/push_results.sh" "$1" "$2" 2>&1 | tail -2 | tee -a "$J/out_setup/run.log"; fi; }
summary() {
  C=$1; O="$J/out_$C"
  {
    echo "JOB v2_arm_soapcovers69 concept $C"
    cat "$O/logs/times.txt" 2>/dev/null
    echo "steps $(ls "$O/step" 2>/dev/null | wc -l | tr -d ' '); png $(ls "$O/views"/*.png 2>/dev/null | wc -l | tr -d ' ') (12 expected)"
    grep -E "^(arm |script concept69|PART |BUILD |NOTE |CONCEPT |CONCEPT69 |   )" "$O/logs/concept69_$C.log" 2>/dev/null
    grep -E "^(STEP |VIEWS69|CAMERA|camera |REFERENCE|MISSING|EXTRA MISSING|tray context|reference )" "$O/logs/views69_$C.log" 2>/dev/null
    if [ -f "$O/logs/sweep69_$C.log" ]; then echo "---- sweep69 ($C)"; grep -E "^(TABLE|SWEEP|  TABLE|  steps|covers loaded|arm bodies|  .*(FAIL|UNDER)|  pose:|    (first|second|no covers))" "$O/logs/sweep69_$C.log"; fi
    cat "$L"
  } > "$O/SUMMARY.txt"
}
# ---- 1 builds
for C in $CS; do
  O="$J/out_$C"; rm -rf "$O"; mkdir -p "$O/logs" "$O/step" "$O/views"; cp "$L" "$O/logs/setup.log"
  t1=$(date +%s)
  CONCEPT=$C python3 -u concept69.py > "$O/logs/concept69_$C.log" 2>&1; rcb=$?; echo "rc $rcb" >> "$O/logs/concept69_$C.log"
  cp out/concept69/$C/*.step "$O/step/" 2>/dev/null; cp out/concept69/$C/concept69.json "$O/" 2>/dev/null
  echo "build rc $rcb seconds $(( $(date +%s) - t1 ))" > "$O/logs/times.txt"
  echo "RUN $C build rc $rcb steps $(ls "$O/step" 2>/dev/null | wc -l | tr -d ' ')" | tee -a "$J/out_setup/run.log"
done
# ---- 2 pictures (pushed before the sweep starts)
for C in $CS; do
  O="$J/out_$C"; rcv=none; t1=$(date +%s)
  if [ -f "out/concept69/$C/concept69.json" ]; then
    xvfb-run -a python3 -u views69.py "$W/out/concept69/$C" "$O/views" "$J/inputs/ref_today" > "$O/logs/views69_$C.log" 2>&1; rcv=$?; echo "rc $rcv" >> "$O/logs/views69_$C.log"
  fi
  echo "views rc $rcv seconds $(( $(date +%s) - t1 ))" >> "$O/logs/times.txt"
  summary $C
  echo "RUN $C views rc $rcv png $(ls "$O/views"/*.png 2>/dev/null | wc -l | tr -d ' ')" | tee -a "$J/out_setup/run.log"
  push "v2_arm_soapcovers69$C" "$O"
done
# ---- 3 LAST: the tables for D (B's folder is only read for the exposure comparison). Own time limit; a FAIL or a timeout changes nothing above.
if [ "${SWEEP:-1}" != "0" ] && [ -f "out/concept69/D/concept69.json" ]; then
  O="$J/out_D"; t1=$(date +%s); B2=""; [ -f "out/concept69/B/concept69.json" ] && B2="$W/out/concept69/B"
  timeout "${SWEEP_MIN:-50}m" python3 -u sweep69.py "$W/out/concept69/D" $B2 > "$O/logs/sweep69_D.log" 2>&1; rcs=$?; echo "rc $rcs" >> "$O/logs/sweep69_D.log"
  cp out/concept69/D/sweep69.json "$O/" 2>/dev/null
  echo "sweep rc $rcs seconds $(( $(date +%s) - t1 )) (rc 124 = stopped at the time limit)" >> "$O/logs/times.txt"
  summary D
  echo "RUN D sweep rc $rcs" | tee -a "$J/out_setup/run.log"; grep -E "^(TABLE . verdict|SWEEP69 done|  TABLE)" "$O/logs/sweep69_D.log" | tee -a "$J/out_setup/run.log"
  push "v2_arm_soapcovers69D" "$O"
fi
cat "$J/out_setup/run.log"
