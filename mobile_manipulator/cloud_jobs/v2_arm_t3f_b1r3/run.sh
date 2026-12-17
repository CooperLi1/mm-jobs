#!/usr/bin/env bash
# V2 arm T3F = T3D B1-only rerun with the B1 relief r3 (2026-12-17, USER 'Redesign it': tabs x +-19.5, 4 W6.4 reliefs to y 14.3, inner M5 lip tap x 29.5; inputs/arm_v2b_t3f.py B1R3=1;
#   B1 seam pads r 7.5 (r 8 pads overlapped at the moved tap: singular tets in run 50132204648); DBL = the plain ordered D (notch off); refinement inputs/B1r3.rfp at the relief ends / tab ends / moved tap). Base: T3D FEA (2026-12-15, Astra r3 #1 #2 #4): FINAL B1 / B2 structural gate (replaces T3C).
#   Geometry = local arm_v2b.py as of 12-15 (inputs/arm_v2b_t3d.py, md5 dd1ea92c): XWE 243.5 (B2u = _t3, NO post-B tip hole), B2c J2 pin holes 5.4,
#   PBS .250 (PB_SP 6.35; PBS / BRP are not FEA bodies: B2 = B2u + B2c fused, B1 = B1 + B1o + DBL).
#   6808 RADIAL-ONLY (inputs/fea_v2b_t3d.py): B2 BRP spiders fixed in x, z only; B1 6808 real_pin comps (0, 2). J2 + inboard supports take all axial load.
#   RAD6808_OLD=1 = old fully held 6808 = BASE on the same mesh / loads (one c run per part) for the comparison.
#   B1: SPRING_J2 11.1 N.m (10.65 at 365 N, spring 1 scaled to 377.4 N = 11.01 worst, rounded up). B2: spring-1 post B 377.4 N along (-0.953, 0, 0.302)
#   at the loop plane (123.25, w -13.5, z 137.70) on every case + spring-only case SPR1; SPR2=6 prying bound (M4 head + PBT -x edge strip), SPR2=7 bonded PBT footprint.
# Independent of the local arm_v2b / fea_v2b (both replaced by the inputs/ copies). Stage as cloud_jobs/v2_arm_t3f_b1r3/.
# usage: bash run.sh      (PY=python3; cadquery, gmsh, scikit-fem, scipy, CHOLMOD: pip install pyamg scikit-sparse + apt libsuitesparse-dev)   ~60 min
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
# ---- 0. guards: repo sources = the versions the patches were made from; inputs = as sent
chk() { [ "$(m5 "$1")" = "$2" ] || { st "md5 $1 != $2" 2; exit 2; }; }
chk "$A/s17c.sh" 26935d20b5fd3dc53e18922fbb624b63
chk "$A/seam_fuse.py" 2feb5feb36f6013091504ad097288dba
chk "$A/diag/b1_dbl.py" ae39b157490dec27ee4de493855d3052
chk "$B/inputs/B1r3.rfp" fda86affd745bcf2390ca023481b56ec
chk "$A/diag/hotspots.py" b4df0b1e3791d44d71836509203de632
chk "$A/tt3/read3.py" 3178d6033dab3be9f5bac788c07b3377
chk "$MM/cad/arm_b/fea_b.py" 812744323db63238999d64c2a89e2514
chk "$MM/cad/arm_b/fea_turret.py" ba7fcabdeee9cdd0d1cff99c2d31d37c
chk "$MM/cad/arm_b/pb.py" 3516bcce84dc4e00ff0aa68f62f0d50a
chk "$MM/cad/arm_b/loads_b.py" 652da5a03fcde3ad3a8cace04757cd89
chk "$MM/cad/review/fea/fea_core.py" d69021c65ddca7499cc47cea93f7c209
chk "$B/inputs/fea_v2b_t3d.py" 92f06a6c5e3655e1604fc1fd4633f89d
chk "$B/inputs/B2_t3d.rfp" d9c5e6b71f3043788f90a0f7cbeb3968
chk "$SF/cad/v2_arm_r14/diag/s17b/B1ring.rfp" 27f89251cd60fe6daa929b739b8d5491
cp "$B/inputs/arm_v2b_t3f.py" "$A/arm_v2b.py"; cp "$B/inputs/fea_v2b_t3d.py" "$A/fea_v2b.py"
mkdir -p "$A/diag/s17b"; cp "$SF"/cad/v2_arm_r14/diag/s17b/*.rfp "$A/diag/s17b/"; cp "$B/inputs/B2_t3d.rfp" "$B/inputs/B1r3.rfp" "$A/diag/s17b/"
mkdir -p "$MM/cad/v2_arm/gripper_v2/out" "$MM/cad/arm/out" "$MM/cad/claw/out" "$A/out/fea"
cat "$MM"/cloud_jobs/v2_arm_j1loop_inboard/inputs/gv2/gv2_closed.step.part_* > "$MM/cad/v2_arm/gripper_v2/out/gv2_closed.step"
m5 "$MM/cad/v2_arm/gripper_v2/out/gv2_closed.step" | grep -q "^b7ec89ef" || { st "gripper STEP md5" 2; exit 2; }
cp "$SF/coupled_limits.json" "$MM/cad/arm/out/"; cp "$SF/variant_C.json" "$MM/cad/claw/out/"
# DRYCHECK=1: stop after the guards + copies, after an import check of every module the FEA path loads (no geometry, no FEA)
if [ -n "${DRYCHECK:-}" ]; then
  ( cd "$A" && "$PY" -c "import sys; sys.path[:0] = ['$MM/cad/arm_b', '$MM/cad/review/fea', '$A/tt3', '$MM/cad/arm', '$MM/cad']; import ast; [ast.parse(open(f).read()) for f in ('arm_v2b.py', 'fea_v2b.py', 'seam_fuse.py', 'diag/b1_dbl.py', 'diag/hotspots.py')]; import fea_core, fea_b, pb, loads_b, read3, params_arm; print('DRYCHECK imports ok', fea_b.__file__)" ) 2>&1 | tail -3 | tee -a "$O/steps.txt"
  st "DRYCHECK done" 0; exit 0
fi
# ---- 1. geometry (default XWE 243.5 of the input copy): out/v2b_*.step, fused U+cap, seam model, B1 + DBL (stale fusions removed first)
rm -f "$A"/out/v2b_*.step "$A"/out/fea_v2b_*_fused*.step "$A"/out_seam/*.step
( cd "$A" && export STEP_ONLY=1 && t "$PY" -u arm_v2b.py ) > "$O/arm_step_only.log" 2>&1; st "arm_v2b STEP_ONLY" $?
( cd "$A" && t "$PY" fea_v2b.py fuse ) > "$O/fuse.log" 2>&1; st "fea_v2b fuse" $?
( cd "$A" && export SEAMS='{"B1":["YKP"],"B2":["CAP"],"B3":["LID"]}' && t "$PY" seam_fuse.py ) > "$O/seam_fuse.log" 2>&1; st "seam_fuse" $?
( cd "$A" && t "$PY" diag/b1_dbl.py ) > "$O/b1_dbl.log" 2>&1; st "b1_dbl" $?
md5sum "$A"/out/v2b_B2u.step "$A"/out/v2b_B2c.step "$A"/out_seam/*.step > "$O/geo_md5.txt" 2>&1
[ -s "$A/out_seam/fea_v2b_B1_fused_dbl.step" ] || { st "no out_seam/fea_v2b_B1_fused_dbl.step" 2; exit 1; }
cp "$A/out/v2b_geom.json" "$O/" 2>/dev/null || true
run() {  # run <part> <level> <tag> <cfg> [env...]
  local P=$1 L=$2 X=$3 C=$4; shift 4
  ( cd "$A" && IFS=: read H_OVR R_OVR SZ_C SZ_M SZ_F <<< "$C" && export H_OVR R_OVR SZ_C SZ_M SZ_F TAGX=$X && env "$@" bash -c 't() { timeout 140m "$@"; }; t bash s17c.sh '"$P $L" ) > "$O/run_${P}_${L}${X}.txt" 2>&1
  local r=$?; cp "$A/out/fea/${P}_s17c${L}${X}.log" "$O/" 2>/dev/null; st "FEA $P $L $X ($*)" $r; }
B1C="4.0:7:1.2:0.9:0.7"; B2C="3.5:7:1.0:0.8:0.62"                          # s18d B1 pick / s18 B2 pick (cfg H:R:c:m:f), as spring2_fea / T3C
B1E=(RFPF=diag/s17b/B1r3.rfp B1R3=1 B1STEP=out_seam/fea_v2b_B1_fused_dbl.step B1DBL_T=4.75 SPRING_J2=11.1)
B2E=(RFPF=diag/s17b/B2_t3d.rfp)
# ---- 2. FEA: radial-only 6808 (gated) + one old-support base per part on the same mesh / loads (compared)
run B1 c _t3f     "$B1C" "${B1E[@]}"
run B1 m _t3f     "$B1C" "${B1E[@]}"
cp "$B/inputs/B1_s17cc_t3d.log" "$O/B1_s17cc_t3d_ref.log"; cp "$B/inputs/B1_s17cm_t3d.log" "$O/B1_s17cm_t3d_ref.log"
cp "$A"/out/fea/v2b_B1_s17c*_t3f*.json "$O/" 2>/dev/null || true
cp "$A"/out_seam/fea/v2b_B1_s17c*_t3f*_env.npz "$O/" 2>/dev/null || true
# ---- 3. gates (explicit: every log, every case, load / support lines, min TT3 >= 1.0; base comparison)
"$PY" "$B/inputs/t3f_gates.py" "$O" > "$O/GATES.txt" 2>&1; st "gates (see GATES.txt)" $?
ls -la "$O" > "$O/files.txt"
grep -q "^T3F FEA GATE PASS" "$O/GATES.txt" && exit 0 || exit 1
