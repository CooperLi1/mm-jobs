#!/usr/bin/env bash
# B4 relief r3 VARIANT matrix (2026-12-17, V2 arm session, main GO after r2b FAIL): VARIANT=V1|V2|V3 (required), control inside each run.
#   V1 corner keyhole only (no wall move, R 2.46, throat 3.18), window as released; V2 = V1 + r2 window-wedge cut; V3 = r2 corner with the wall move 1.2 (was 2.8).
#   Gate (summarise.py): not weaker than the control in any case. Output out_<VARIANT>/RESULT.md, last line "B4 RELIEF R3 <V> FEA PASS|FAIL".
# History: B4 corner relief + J5 window stress check r2b (2026-12-17, V2 arm session; replaces v2_arm_b4relief_r2 after Astra astra_r2.md s6: MAT_SY 159 + TT3 (s17c basis),
# per-corner + J5-window zones, strict gate). Control = released B4 c103a6b7, fix = r2 1b079d4e. Self-contained: MANIFEST.txt (md5-8 size path under inputs/).
# usage: VARIANT=V1 bash run.sh   (PY=python3 with cadquery, gmsh, scikit-fem, scipy, numpy; CHOLMOD via scikit-sparse if available)   ~60-80 min; DRYCHECK=1 = setup + imports only
set -uo pipefail
case "${VARIANT:-}" in V1|V2|V3) ;; *) echo "VARIANT must be V1, V2 or V3"; exit 2;; esac
B="$(cd "$(dirname "$0")" && pwd)"; MM="$(cd "$B/../.." && pwd)"; PY="${PY:-python3}"; O="$B/out_$VARIANT"; mkdir -p "$O"; : > "$O/steps.txt"
st() { echo "== $1 rc $2 $(date -u +%H:%M:%S)" | tee -a "$O/steps.txt"; }
L="$O/setup.log"; : > "$L"
echo "SETUP 1 python $($PY -c 'import cadquery, scipy, skfem, gmsh; print(cadquery.__version__, scipy.__version__)' 2>&1 | tail -1)" >> "$L"
bad=0; while read m s p; do g=$(md5sum "$B/inputs/$p" 2>/dev/null | cut -c1-8); [ "$g" = "$m" ] || { echo "MISMATCH $p want $m got $g" >> "$L"; bad=1; }; done < "$B/MANIFEST.txt"
echo "SETUP 2 manifest $(wc -l < "$B/MANIFEST.txt") files, mismatch=$bad" >> "$L"; [ $bad = 0 ] || { cat "$L"; st manifest 2; exit 2; }
cp -R "$B/inputs/cad/." "$MM/cad/"; echo "SETUP 3 copied $(cd "$B/inputs" && find cad -type f | wc -l) files over the checkout" >> "$L"
bad=0; while read m s p; do case $p in cad/*) g=$(md5sum "$MM/$p" | cut -c1-8); [ "$g" = "$m" ] || { echo "NOT LANDED $p" >> "$L"; bad=1; };; esac; done < "$B/MANIFEST.txt"
echo "SETUP 4 landed mismatch=$bad" >> "$L"; [ $bad = 0 ] || { cat "$L"; st landed 2; exit 2; }
mkdir -p "$MM/cad/arm_b/out/fea" "$MM/cad/v2_arm_r14/out"; cp "$B/inputs/v2b_geom.json" "$MM/cad/v2_arm_r14/out/v2b_geom.json"; echo "SETUP 5 geom json $(md5sum "$MM/cad/v2_arm_r14/out/v2b_geom.json" | cut -c1-8)" >> "$L"
cat "$L"
export PYTHONPATH="$MM/cad/review/fea${PYTHONPATH:+:$PYTHONPATH}" MAT_SY=159 TT3=1 TT3_N=30
if [ -n "${DRYCHECK:-}" ]; then
  ( cd "$MM/cad/v2_arm_r14" && "$PY" -c "import sys; sys.path[:0] = ['$MM/cad/arm_b', '$MM/cad/review/fea', 'tt3', '$MM/cad/arm', '$MM/cad']; import ast; ast.parse(open('fea_v2b.py').read()); import fea_core, fea_b, pb, loads_b, read3, read2; print('DRYCHECK imports ok SY', fea_b.SY)" ) 2>&1 | tail -3 | tee -a "$O/steps.txt"
  st "DRYCHECK done" 0; exit 0
fi
# 12-17 memory fix (runs 50122979165 / 50127983893 killed, exit 143 = OOM): global H 3.5 (= s17c B4), balls >= 0.7 (J5 window 0.7 = s17c m level).
# Measured here: fix 149877 tets / ctl 162620 (s17c B4 c that ran: 210285). One BLAS / gmsh thread.
RFP="560.4,-23.9,317.1,9,0.9;576.6,29.9,318.4,9,0.9;558.2,-37.0,305.5,10,0.8;558.2,51.0,305.5,10,0.8;566.0,1.6,321.5,7,0.7"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
one() { local s=$(date +%s); env B4STEP="$B/inputs/$2" TAG="$1" OUTJ="$O" TTT=6.35 H=3.5 RFP="$RFP" timeout 140m "$PY" -u "$B/b4rel_fea.py" > "$O/B4$1.log" 2>&1; local r=$?; grep -m2 "tets\|dofs" "$O/B4$1.log" | tee -a "$O/steps.txt"; st "B4$1 ($2) $(( $(date +%s) - s )) s" $r; }
one _rel_ctl B4_released.step
one _rel_fix B4_$VARIANT.step
VARIANT=$VARIANT "$PY" "$B/summarise.py" "$O" > "$O/RESULT.md" 2>&1; st summarise $?
cat "$O/RESULT.md"
grep -q "^B4 RELIEF R3 $VARIANT FEA PASS" "$O/RESULT.md"
