#!/usr/bin/env bash
# V2 arm T3G (2026-12-17, main OK "(a)+(b)"; Astra review/b1_relief_1217/r3/astra.md s5.2 / 5.4 / 5.5): B1 J1-support sensitivity + hardened gate.
#   J1SUP=real: the fixed J1 support is the DM-6248P RAISED output face (inputs/j1face.json from the vendor STEP; both 60-deg clockings intersected = conservative)
#   instead of the nominal R6..19 annulus (5x the real contact). Runs: r3 (inputs/arm_v2b_t3f.py, B1 relief r3) c + m = GATED; released relief
#   (inputs/arm_v2b_t3d.py = the 12-15 T3D geometry) c = comparison. Same loads / basis / 6808 / DBL / seam as T3F (seam pads r 7.5 for r3, 8 for released).
#   TT3 reads thicknesses 4.75 / 6.35 / 11.1 / 12.7 (DBL, base, base+DBL, seam) and 10 named sections (inputs/B1_sections.json: relief ends, tab roots,
#   moved taps, J1 support edge). Gate (inputs/t3g_gates.py) reads the full-precision *_tt3.json of THIS run, requires rc 0 per step, exact 18 cases,
#   basis 159, J1SUP line, resolved sections, min margin >= 1.0 (r3 c + m). ~2 h.
# usage: bash run.sh   (PY=python3; cadquery, gmsh, scikit-fem, scipy, CHOLMOD)   DRYCHECK=1 = setup + guards + imports only (fails on any import error)
set -uo pipefail
B="$(cd "$(dirname "$0")" && pwd)"; MM="$(cd "$B/../.." && pwd)"; PY="${PY:-python3}"; A="$MM/cad/v2_arm_r14"; O="$B/out"; SF="$MM/cloud_jobs/v2_arm_spring2_fea/inputs"
mkdir -p "$O"; : > "$O/steps.txt"
# ---- SETUP (self-contained bundle, 2026-12-17): verify MANIFEST.txt (md5-8 size path, under inputs/), copy inputs/cad + inputs/cloud_jobs over the checkout, prove it landed
L="$O/setup.log"; : > "$L"
echo "SETUP 1 python $($PY -c 'import cadquery, scipy, skfem, gmsh; print(cadquery.__version__, scipy.__version__)' 2>&1 | tail -1)" >> "$L"
bad=0; while read m s p; do g=$(md5sum "$B/inputs/$p" 2>/dev/null | cut -c1-8); [ "$g" = "$m" ] || { echo "MISMATCH $p want $m got $g" >> "$L"; bad=1; }; done < "$B/MANIFEST.txt"
echo "SETUP 2 manifest $(wc -l < "$B/MANIFEST.txt") files, mismatch=$bad" >> "$L"; [ $bad = 0 ] || { cat "$L"; st "manifest" 2; exit 2; }
cp -R "$B/inputs/cad/." "$MM/cad/"; cp -R "$B/inputs/cloud_jobs/." "$MM/cloud_jobs/"
echo "SETUP 3 copied $(cd "$B/inputs" && find cad cloud_jobs -type f | wc -l) files over the checkout" >> "$L"
bad=0; while read m s p; do case $p in cad/*|cloud_jobs/*) g=$(md5sum "$MM/$p" | cut -c1-8); [ "$g" = "$m" ] || { echo "NOT LANDED $p" >> "$L"; bad=1; };; esac; done < "$B/MANIFEST.txt"
echo "SETUP 4 landed check mismatch=$bad" >> "$L"; [ $bad = 0 ] || { cat "$L"; st "landed" 2; exit 2; }
cat "$L"
export PYTHONPATH="$MM/cloud_jobs/v2_gripper/inputs/cqw_pkg:$MM/cad/review/fea${PYTHONPATH:+:$PYTHONPATH}"
export FEA="$PY" CQ="$PY"
unset RADSUP_OLD RAD6808_OLD PIN_OLD NOPIN SPR2 SPR1_F
st() { echo "== $1 rc $2 $(date -u +%H:%M:%S)" | tee -a "$O/steps.txt"; }
t() { local s=$(date +%s); timeout 140m "$@"; local r=$?; echo "   ($* : $(( $(date +%s) - s )) s)" >> "$O/steps.txt"; return $r; }
m5() { md5sum "$1" | cut -c1-32; }
export B1R3=1                                   # set BEFORE any geometry (Astra 5.5)
# ---- 0. guards: repo sources = the versions the patches were made from; inputs = as sent
chk() { [ "$(m5 "$1")" = "$2" ] || { st "md5 $1 != $2" 2; exit 2; }; }
chk "$A/s17c.sh" 26935d20b5fd3dc53e18922fbb624b63
chk "$A/seam_fuse.py" 2feb5feb36f6013091504ad097288dba
chk "$A/diag/b1_dbl.py" ae39b157490dec27ee4de493855d3052
chk "$A/diag/hotspots.py" b4df0b1e3791d44d71836509203de632
chk "$A/tt3/read3.py" 3178d6033dab3be9f5bac788c07b3377
chk "$MM/cad/arm_b/fea_b.py" 812744323db63238999d64c2a89e2514
chk "$MM/cad/arm_b/fea_turret.py" ba7fcabdeee9cdd0d1cff99c2d31d37c
chk "$MM/cad/arm_b/pb.py" 3516bcce84dc4e00ff0aa68f62f0d50a
chk "$MM/cad/arm_b/loads_b.py" 652da5a03fcde3ad3a8cace04757cd89
chk "$MM/cad/review/fea/fea_core.py" d69021c65ddca7499cc47cea93f7c209
chk "$SF/cad/v2_arm_r14/diag/s17b/B1ring.rfp" 27f89251cd60fe6daa929b739b8d5491
cp "$B/inputs/fea_v2b_t3g.py" "$A/fea_v2b.py"
mkdir -p "$A/diag/s17b"; cp "$SF"/cad/v2_arm_r14/diag/s17b/*.rfp "$A/diag/s17b/"; cp "$B/inputs/B2_t3d.rfp" "$B/inputs/B1r3g.rfp" "$A/diag/s17b/"
mkdir -p "$MM/cad/v2_arm/gripper_v2/out" "$MM/cad/arm/out" "$MM/cad/claw/out" "$A/out/fea"
cat "$MM"/cloud_jobs/v2_arm_j1loop_inboard/inputs/gv2/gv2_closed.step.part_* > "$MM/cad/v2_arm/gripper_v2/out/gv2_closed.step"
m5 "$MM/cad/v2_arm/gripper_v2/out/gv2_closed.step" | grep -q "^b7ec89ef" || { st "gripper STEP md5" 2; exit 2; }
cp "$SF/coupled_limits.json" "$MM/cad/arm/out/"; cp "$SF/variant_C.json" "$MM/cad/claw/out/"
if [ -n "${DRYCHECK:-}" ]; then
  cp "$B/inputs/arm_v2b_t3f.py" "$A/arm_v2b.py"
  ( cd "$A" && "$PY" -c "import sys; sys.path[:0] = ['$MM/cad/arm_b', '$MM/cad/review/fea', '$A/tt3', '$MM/cad/arm', '$MM/cad']; import ast, json; [ast.parse(open(f).read()) for f in ('arm_v2b.py', 'fea_v2b.py', 'seam_fuse.py', 'diag/b1_dbl.py', 'diag/hotspots.py', '$B/inputs/arm_v2b_t3d.py', '$B/inputs/t3g_gates.py')]; json.load(open('$B/inputs/j1face.json')); json.load(open('$B/inputs/B1_sections.json')); import fea_core, fea_b, pb, loads_b, read3, params_arm; print('DRYCHECK imports ok', fea_b.__file__)" ) > "$O/dry.txt" 2>&1; r=$?
  tail -3 "$O/dry.txt" | tee -a "$O/steps.txt"; st "DRYCHECK done" $r; exit $r
fi
geo() {  # geo <arm input> <B1R3 0|1> <tag>: build out/, the seam model and B1 + DBL from one arm_v2b copy; stale outputs removed first
  cp "$B/inputs/$1" "$A/arm_v2b.py"; export B1R3=$2
  rm -f "$A"/out/v2b_*.step "$A"/out/fea_v2b_*_fused*.step "$A"/out_seam/*.step
  ( cd "$A" && export STEP_ONLY=1 && t "$PY" -u arm_v2b.py ) > "$O/arm_step_only_$3.log" 2>&1; st "arm_v2b STEP_ONLY $3" $?
  ( cd "$A" && t "$PY" fea_v2b.py fuse ) > "$O/fuse_$3.log" 2>&1; st "fea_v2b fuse $3" $?
  ( cd "$A" && export SEAMS='{"B1":["YKP"],"B2":["CAP"],"B3":["LID"]}' && t "$PY" seam_fuse.py ) > "$O/seam_fuse_$3.log" 2>&1; st "seam_fuse $3" $?
  ( cd "$A" && t "$PY" diag/b1_dbl.py ) > "$O/b1_dbl_$3.log" 2>&1; st "b1_dbl $3" $?
  md5sum "$B/inputs/$1" "$A"/out_seam/fea_v2b_B1_fused_dbl.step > "$O/geo_md5_$3.txt" 2>&1
  [ -s "$A/out_seam/fea_v2b_B1_fused_dbl.step" ] || { st "no out_seam/fea_v2b_B1_fused_dbl.step $3" 2; exit 1; }
  cp "$A/out/v2b_geom.json" "$O/v2b_geom_$3.json"; }
run() {  # run <level> <tag> [env...]
  local L=$1 X=$2; shift 2; rm -f "$A/out/fea/B1_s17c${L}${X}.log" "$A"/out/fea/v2b_B1_s17c${L}${X}*.json
  ( cd "$A" && IFS=: read H_OVR R_OVR SZ_C SZ_M SZ_F <<< "$B1C" && export H_OVR R_OVR SZ_C SZ_M SZ_F TAGX=$X && env "$@" bash -c 't() { timeout 140m "$@"; }; t bash s17c.sh B1 '"$L" ) > "$O/run_B1_${L}${X}.txt" 2>&1
  local r=$?; cp "$A/out/fea/B1_s17c${L}${X}.log" "$O/" 2>/dev/null; cp "$A"/out/fea/v2b_B1_s17c${L}${X}*.json "$O/" 2>/dev/null
  cp "$A"/out/fea/v2b_B1_s17c${L}${X}*_env.npz "$A"/out_seam/fea/v2b_B1_s17c${L}${X}*_env.npz "$O/" 2>/dev/null; st "FEA B1 $L $X ($*)" $r; }
B1C="4.0:7:1.2:0.9:0.7"
B1E=(RFPF=diag/s17b/B1r3g.rfp B1STEP=out_seam/fea_v2b_B1_fused_dbl.step B1DBL_T=4.75 SPRING_J2=11.1 J1SUP=real J1FACE="$B/inputs/j1face.json" TTS=4.75,6.35,11.1,12.7 TT3_SECT="$B/inputs/B1_sections.json")
geo arm_v2b_t3f.py 1 r3
run c _t3g "${B1E[@]}" B1R3=1
run m _t3g "${B1E[@]}" B1R3=1
geo arm_v2b_t3d.py 0 rel
run c _t3grel "${B1E[@]}" B1R3=0
cp "$B/inputs/B1_s17cc_t3d.log" "$O/B1_s17cc_t3d_ref.log"; cp "$B/inputs/B1_s17cm_t3d.log" "$O/B1_s17cm_t3d_ref.log"
"$PY" "$B/inputs/t3g_gates.py" "$O" > "$O/GATES.txt" 2>&1; st "gates (see GATES.txt)" $?
ls -la "$O" > "$O/files.txt"
grep -q "^T3G FEA GATE PASS" "$O/GATES.txt" && exit 0 || exit 1
