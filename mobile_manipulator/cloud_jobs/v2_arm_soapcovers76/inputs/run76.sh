#!/bin/bash
# Job v2_arm_soapcovers76: concept E5 (8 coloured solid bodies), shoulder variant b (default) then a, PICTURES ONLY: two builds, 20 + 16 pictures. No sweep, no cable table.
# Usage: bash run76.sh      (one variant failing does not stop the other; each build is capped at 4 min and each picture run at 5 min, so the whole job stays under 20 min)
set -u
J="$(cd "$(dirname "$0")/.." && pwd)"; R="$(cd "$J/../.." && pwd)"; W="$R/cad/v2_arm/arm_covers"
m8() { if command -v md5sum >/dev/null 2>&1; then md5sum "$1" | cut -c1-8; else md5 -q "$1" | cut -c1-8; fi; }
TO() { if command -v timeout >/dev/null 2>&1; then timeout "$@"; else shift; "$@"; fi; }
mkdir -p "$J/out_setup"; L="$J/out_setup/setup.log"; : > "$L"; : > "$J/out_setup/run.log"
# SETUP 1 toolchain
echo "SETUP 1 python $(python3 -c 'import cadquery, vtk, numpy; print(cadquery.__version__, vtk.vtkVersion.GetVTKVersion(), numpy.__version__)' 2>&1 | tail -1)" >> "$L"
# SETUP 2 manifest (before any copy)
cd "$J"; MF=/tmp/mf76.txt; : > "$MF"
while read m s p; do [ "$(m8 "inputs/$p")" = "$m" ] || echo "MISMATCH $p" >> "$MF"; done < MANIFEST.txt
echo "SETUP 2 manifest $( [ -s "$MF" ] && echo MISMATCH || echo ok ) lines $(wc -l < MANIFEST.txt | tr -d ' ')" >> "$L"
if [ -s "$MF" ]; then cat "$MF" >> "$L"; cat "$L"; echo "STOP: manifest mismatch"; exit 2; fi
# SETUP 3 copy the inputs over the checkout
cp -R "$J/inputs/cad/." "$R/cad/"
echo "SETUP 3 copied cad files $(cd "$J/inputs" && find cad -type f | wc -l | tr -d ' ')" >> "$L"
# SETUP 4 prove the copy landed
C74=$(m8 "$W/concept74.py"); V74=$(m8 "$W/views74.py"); A2=$(m8 "$R/cad/v2_arm_r14/arm_v2b.py"); EN=$(m8 "$R/cad/v2_arm_r14/diag/j2_hump_1217/envelope.json"); KA=$(m8 "$R/cad/v2_arm_r14/out/kp_j5_A/KP_J5A_L.step")
echo "SETUP 4 checkout md5 concept74.py $C74 views74.py $V74 arm_v2b.py $A2 envelope.json $EN KP_J5A_L.step $KA" >> "$L"
for pair in "concept74.py $C74" "views74.py $V74" "arm_v2b.py $A2" "envelope.json $EN" "KP_J5A_L.step $KA"; do
  set -- $pair; grep -q "/$1\$" MANIFEST.txt && [ "$(grep "/$1\$" MANIFEST.txt | head -1 | cut -c1-8)" != "$2" ] && { echo "SETUP 4 STOP: $1 in the checkout is $2, not as in MANIFEST.txt" >> "$L"; cat "$L"; exit 4; }
done
# SETUP 5 gripper STEP (the arm file reads it when it loads)
mkdir -p "$R/cad/v2_arm/gripper_v2/out" && gunzip -c "$J/inputs/big/gv2_closed.step.gz" > "$R/cad/v2_arm/gripper_v2/out/gv2_closed.step"
echo "SETUP 5 gripper step md5 $(m8 "$R/cad/v2_arm/gripper_v2/out/gv2_closed.step") bytes $(wc -c < "$R/cad/v2_arm/gripper_v2/out/gv2_closed.step" | tr -d ' ')" >> "$L"
# SETUP 6 clean output folders
rm -rf "$W/out/concept74"; mkdir -p "$W/out/concept74"
echo "SETUP 6 out folders clean" >> "$L"
cat "$L"
export CQW=/nonexistent
cd "$W"
for C in E5b E5a; do
  V="${C#E5}"; O="$J/out_$C"; rm -rf "$O"; mkdir -p "$O/logs" "$O/step" "$O/views"; cp "$L" "$O/logs/setup.log"
  NPNG=16; [ "$V" = "b" ] && NPNG=20
  # ---- 1 build
  t1=$(date +%s)
  TO 240 env SHOULDER="$V" python3 -u concept74.py > "$O/logs/concept74_$C.log" 2>&1; rcb=$?; echo "rc $rcb" >> "$O/logs/concept74_$C.log"
  cp out/concept74/$C/*.step "$O/step/" 2>/dev/null; cp out/concept74/$C/concept74.json "$O/" 2>/dev/null
  echo "build rc $rcb seconds $(( $(date +%s) - t1 ))" > "$O/logs/times.txt"
  echo "RUN $C build rc $rcb steps $(ls "$O/step" 2>/dev/null | wc -l | tr -d ' ')" | tee -a "$J/out_setup/run.log"
  # ---- 2 pictures
  rcv=none; t1=$(date +%s)
  if [ -f "out/concept74/$C/concept74.json" ]; then
    TO 300 xvfb-run -a python3 -u views74.py "$W/out/concept74/$C" "$O/views" > "$O/logs/views74_$C.log" 2>&1; rcv=$?; echo "rc $rcv" >> "$O/logs/views74_$C.log"
  fi
  echo "views rc $rcv seconds $(( $(date +%s) - t1 ))" >> "$O/logs/times.txt"
  {
    echo "JOB v2_arm_soapcovers76 concept $C (shoulder variant $V)"
    cat "$O/logs/times.txt"
    echo "steps $(ls "$O/step" 2>/dev/null | wc -l | tr -d ' ') (8 expected); png $(ls "$O/views"/*.png 2>/dev/null | wc -l | tr -d ' ') ($NPNG expected)"
    grep -E "^(arm |script concept74|envelope.json|SHOULDER |SPRING POST|FORK |PART |BUILD |BLEND |NOTE |CONCEPT |CONCEPT74 |   )" "$O/logs/concept74_$C.log" 2>/dev/null
    grep -E "^(STEP |VIEWS74|camera |park pose|cover |keeper rev A|MISSING|EXTRA MISSING|tray context|depth peeling|skip )" "$O/logs/views74_$C.log" 2>/dev/null
    cat "$L"
  } > "$O/SUMMARY.txt"
  echo "RUN $C views rc $rcv png $(ls "$O/views"/*.png 2>/dev/null | wc -l | tr -d ' ')" | tee -a "$J/out_setup/run.log"
  if [ -f "$R/handoff/push_results.sh" ]; then bash "$R/handoff/push_results.sh" "v2_arm_soapcovers76$C" "$O" 2>&1 | tail -2 | tee -a "$J/out_setup/run.log"; fi
done
cat "$J/out_setup/run.log"
