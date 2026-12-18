#!/bin/bash
# Job v2_arm_soapcovers73: concept E4 (six solid white bodies), two shoulder variants a / b, PICTURES ONLY: two builds, 20 + 16 pictures. No sweep, no cable table.
# Usage: bash run73.sh      (one variant failing does not stop the other)
set -u
J="$(cd "$(dirname "$0")/.." && pwd)"; R="$(cd "$J/../.." && pwd)"; W="$R/cad/v2_arm/arm_covers"
m8() { if command -v md5sum >/dev/null 2>&1; then md5sum "$1" | cut -c1-8; else md5 -q "$1" | cut -c1-8; fi; }
mkdir -p "$J/out_setup"; L="$J/out_setup/setup.log"; : > "$L"; : > "$J/out_setup/run.log"
# SETUP 1 toolchain
echo "SETUP 1 python $(python3 -c 'import cadquery, vtk, numpy; print(cadquery.__version__, vtk.vtkVersion.GetVTKVersion(), numpy.__version__)' 2>&1 | tail -1)" >> "$L"
# SETUP 2 manifest (before any copy)
cd "$J"; : > /tmp/mf73.txt
while read m s p; do [ "$(m8 "inputs/$p")" = "$m" ] || echo "MISMATCH $p" >> /tmp/mf73.txt; done < MANIFEST.txt
echo "SETUP 2 manifest $( [ -s /tmp/mf73.txt ] && echo MISMATCH || echo ok ) lines $(wc -l < MANIFEST.txt | tr -d ' ')" >> "$L"
if [ -s /tmp/mf73.txt ]; then cat /tmp/mf73.txt >> "$L"; cat "$L"; echo "STOP: manifest mismatch"; exit 2; fi
# SETUP 3 copy the inputs over the checkout
cp -R "$J/inputs/cad/." "$R/cad/"
echo "SETUP 3 copied cad files $(cd "$J/inputs" && find cad -type f | wc -l | tr -d ' ')" >> "$L"
# SETUP 4 prove the copy landed
echo "SETUP 4 checkout md5 concept73.py $(m8 "$W/concept73.py") views73.py $(m8 "$W/views73.py") arm_v2b.py $(m8 "$R/cad/v2_arm_r14/arm_v2b.py") envelope.json $(m8 "$R/cad/v2_arm_r14/diag/j2_hump_1217/envelope.json")" >> "$L"
# SETUP 5 gripper STEP (the arm file reads it when it loads)
mkdir -p "$R/cad/v2_arm/gripper_v2/out" && gunzip -c "$J/inputs/big/gv2_closed.step.gz" > "$R/cad/v2_arm/gripper_v2/out/gv2_closed.step"
echo "SETUP 5 gripper step md5 $(m8 "$R/cad/v2_arm/gripper_v2/out/gv2_closed.step") bytes $(wc -c < "$R/cad/v2_arm/gripper_v2/out/gv2_closed.step" | tr -d ' ')" >> "$L"
# SETUP 6 clean output folders
rm -rf "$W/out/concept73"; mkdir -p "$W/out/concept73"
echo "SETUP 6 out folders clean" >> "$L"
cat "$L"
export CQW=/nonexistent
cd "$W"
for C in E4a E4b; do
  V="${C#E4}"; O="$J/out_$C"; rm -rf "$O"; mkdir -p "$O/logs" "$O/step" "$O/views"; cp "$L" "$O/logs/setup.log"
  NPNG=16; [ "$V" = "a" ] && NPNG=20
  # ---- 1 build
  t1=$(date +%s)
  SHOULDER="$V" python3 -u concept73.py > "$O/logs/concept73_$C.log" 2>&1; rcb=$?; echo "rc $rcb" >> "$O/logs/concept73_$C.log"
  cp out/concept73/$C/*.step "$O/step/" 2>/dev/null; cp out/concept73/$C/concept73.json "$O/" 2>/dev/null
  echo "build rc $rcb seconds $(( $(date +%s) - t1 ))" > "$O/logs/times.txt"
  echo "RUN $C build rc $rcb steps $(ls "$O/step" 2>/dev/null | wc -l | tr -d ' ')" | tee -a "$J/out_setup/run.log"
  # ---- 2 pictures
  rcv=none; t1=$(date +%s)
  if [ -f "out/concept73/$C/concept73.json" ]; then
    xvfb-run -a python3 -u views73.py "$W/out/concept73/$C" "$O/views" > "$O/logs/views73_$C.log" 2>&1; rcv=$?; echo "rc $rcv" >> "$O/logs/views73_$C.log"
  fi
  echo "views rc $rcv seconds $(( $(date +%s) - t1 ))" >> "$O/logs/times.txt"
  {
    echo "JOB v2_arm_soapcovers73 concept $C (shoulder variant $V)"
    cat "$O/logs/times.txt"
    echo "steps $(ls "$O/step" 2>/dev/null | wc -l | tr -d ' ') (6 expected); png $(ls "$O/views"/*.png 2>/dev/null | wc -l | tr -d ' ') ($NPNG expected)"
    grep -E "^(arm |script concept73|SHOULDER |PART |DRUM |BUILD |BLEND |NOTE |CONCEPT |CONCEPT73 |   )" "$O/logs/concept73_$C.log" 2>/dev/null
    grep -E "^(STEP |VIEWS73|camera |park pose|MISSING|EXTRA MISSING|tray context|depth peeling|skip )" "$O/logs/views73_$C.log" 2>/dev/null
    cat "$L"
  } > "$O/SUMMARY.txt"
  echo "RUN $C views rc $rcv png $(ls "$O/views"/*.png 2>/dev/null | wc -l | tr -d ' ')" | tee -a "$J/out_setup/run.log"
  if [ -f "$R/handoff/push_results.sh" ]; then bash "$R/handoff/push_results.sh" "v2_arm_soapcovers73$C" "$O" 2>&1 | tail -2 | tee -a "$J/out_setup/run.log"; fi
done
cat "$J/out_setup/run.log"
