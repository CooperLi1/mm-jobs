#!/usr/bin/env bash
# B4 W5 stress check (2026-12-16, arm session). Spec: JOB.md. 4 sequential FEA runs (loc + h16, each with W5 cut and the W1-W4 control), SH5 support r 15..25.
# Writes only cad/arm_b/out/fea/ (scratch) and cloud_jobs/v2_arm_b4w5/out/. Changes no design source.
# usage: bash run.sh   (PY=python3 with gmsh, scikit-fem, scipy, numpy; CHOLMOD via scikit-sparse if available)
set -uo pipefail
B="$(cd "$(dirname "$0")" && pwd)"; MM="$(cd "$B/../.." && pwd)"; PY="${PY:-python3}"; O="$B/out"; mkdir -p "$O" "$MM/cad/arm_b/out/fea"; : > "$O/steps.txt"
export PYTHONPATH="$MM/cad/review/fea${PYTHONPATH:+:$PYTHONPATH}"           # fea_b hardcodes a Mac path for fea_core
st() { echo "== $1 rc $2 $(date -u +%H:%M:%S)" | tee -a "$O/steps.txt"; }
( cd "$B/inputs" && md5sum -c ../inputs.md5 ) > "$O/md5_check.txt" 2>&1 || { st "input md5" 2; exit 2; }
( cd "$MM/cad" && md5sum -c "$B/scripts.md5" ) >> "$O/md5_check.txt" 2>&1 || { st "script md5" 2; exit 2; }
mkdir -p "$MM/cad/v2_arm_r14/out"; cp "$B/inputs/v2b_geom.json" "$MM/cad/v2_arm_r14/out/v2b_geom.json"
RFP_LOC="560.4,-23.9,317.1,9,0.7;576.6,29.9,318.4,9,0.7;554.6,-49.1,308.3,9,0.7;584.0,24.5,320.9,7,0.5"
RFP_H16="584.0,24.5,320.9,7,0.5"
one() {  # one <tag> <step> <H> <RFP>
  local s=$(date +%s); env B4STEP="$B/inputs/$2" TAG="$1" OUTJ="$O" TTT=6.35 H="$3" RFP="$4" timeout 150m "$PY" -u "$B/b4w5_fea.py" > "$O/B4$1.log" 2>&1
  local r=$?; st "B4$1 ($2, H $3) $(( $(date +%s) - s )) s" $r; }
one _w5loc  B4_W1to5.step 1.8 "$RFP_LOC"
one _ctlloc B4_W1to4.step 1.8 "$RFP_LOC"
one _w5h16  B4_W1to5.step 1.6 "$RFP_H16"
one _ctlh16 B4_W1to4.step 1.6 "$RFP_H16"
"$PY" "$B/summarise.py" "$O" > "$O/RESULT.md" 2>&1; st summarise $?
cat "$O/RESULT.md"
