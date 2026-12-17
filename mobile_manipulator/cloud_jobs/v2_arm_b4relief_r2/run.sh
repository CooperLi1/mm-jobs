#!/usr/bin/env bash
# B4 corner-relief stress check r2 (2026-12-17 afternoon: fix r2 = throat 6.56, J5 window wedge cut, true R29 tip; zone r 4/10/15 from old corner, moved-in corner and bulb centre; missing sample = FAIL). Base: B4 corner-relief stress check (2026-12-17, V2 arm session; main launches). Released B4 (c103a6b7, R6 fillet corners = control) vs the fix (corner quadrant cleared + R5.96 bulb in the web flat).
# fea_v2b.py B4 load cases UNCHANGED (S4 link cases + PK5 / PKA5 / PK4 / PKA4), SH5 support r 15..25 as v2_arm_b4w5. Writes only cad/arm_b/out/fea/ and this folder's out/.
# usage: bash run.sh   (PY=python3 with gmsh, scikit-fem, scipy, numpy)   ~60 min (2 runs, each capped 150 min)
set -uo pipefail
B="$(cd "$(dirname "$0")" && pwd)"; MM="$(cd "$B/../.." && pwd)"; PY="${PY:-python3}"; O="$B/out"; mkdir -p "$O" "$MM/cad/arm_b/out/fea"; : > "$O/steps.txt"
export PYTHONPATH="$MM/cad/review/fea${PYTHONPATH:+:$PYTHONPATH}"
st() { echo "== $1 rc $2 $(date -u +%H:%M:%S)" | tee -a "$O/steps.txt"; }
( cd "$B/inputs" && md5sum -c ../inputs.md5 ) > "$O/md5_check.txt" 2>&1 || { st "input md5" 2; exit 2; }
( cd "$MM/cad" && md5sum -c "$B/scripts.md5" ) >> "$O/md5_check.txt" 2>&1 || { st "script md5" 2; exit 2; }
mkdir -p "$MM/cad/v2_arm_r14/out"; cp "$B/inputs/v2b_geom.json" "$MM/cad/v2_arm_r14/out/v2b_geom.json"
RFP="560.4,-23.9,317.1,9,0.7;576.6,29.9,318.4,9,0.7;554.6,-49.1,308.3,9,0.7;558.2,-37.0,305.5,12,0.6;558.2,51.0,305.5,12,0.6;566.6,1.6,320.9,5,0.6"
one() { local s=$(date +%s); env B4STEP="$B/inputs/$2" TAG="$1" OUTJ="$O" TTT=6.35 H=1.8 RFP="$RFP" timeout 150m "$PY" -u "$B/b4rel_fea.py" > "$O/B4$1.log" 2>&1; local r=$?; st "B4$1 ($2) $(( $(date +%s) - s )) s" $r; }
one _rel_ctl B4_released.step
one _rel_fix B4_fix.step
"$PY" "$B/summarise.py" "$O" > "$O/RESULT.md" 2>&1; st summarise $?
cat "$O/RESULT.md"
