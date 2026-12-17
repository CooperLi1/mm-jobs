#!/usr/bin/env bash
# v2_arm_1216_late (V2 arm session, 2026-12-16 late): ONE job for
#   (1) J5 keeper rev A (user-approved KP_J5 redesign, main chose option A) build + lid gate + parity with arm_v2b;
#   (2) wrist stage A: J4 crossing re-solve (J5 lead J4a 175, J6 lead J4b 215, USB J4u Lu = 200 / 215 / 230) with covers' closed bay flat as an obstacle;
#   (3) clouds (sweep_all_v2b CLOUDS_ONLY, keeper A in) + chk2_fw_combo cable check per Lu + covers' "cable top <= z 331.6 under the flat" gate;
#   (4) LT lid fit check (loops_v2b with the 3 lid bosses, then diag/lt_lid_check.py).
# Runs from anywhere; the clone root must hold mobile_manipulator/. Relative paths only. Writes out/ here; copies inputs over the repo paths first.
# STAGE_ONLY=1: stage + md5 only. Exit 0 = every step rc 0 and every gate passed; 1 = a step or gate failed; 2 = bad inputs.
set -uo pipefail
B="$(cd "$(dirname "$0")" && pwd)"; MM="$(cd "$B/../.." && pwd)"; PY="${CQ_PY:-python3}"; A="$MM/cad/v2_arm_r14"; D5="$MM/cad/v2_arm_r5/diag"; O="$B/out"; mkdir -p "$O"
: > "$O/steps.txt"; st() { echo "== $1 rc $2 $(date -u +%H:%M:%S)" | tee -a "$O/steps.txt"; }
export PYTHONPATH="$B/inputs/cqw_pkg${PYTHONPATH:+:$PYTHONPATH}"
# ---- 0. stage + md5
( cd "$B" && md5sum -c --quiet MANIFEST.md5 ) > "$O/md5_check.txt" 2>&1 || { st "input md5" 2; exit 2; }
( cd "$B/inputs" && find cad -type f | while read -r f; do mkdir -p "$MM/$(dirname "$f")"; cp "$f" "$MM/$f"; done )
mkdir -p "$MM/cad/v2_arm/gripper_v2/out"; cat "$B"/inputs/gv2/gv2_closed.step.part_* > "$MM/cad/v2_arm/gripper_v2/out/gv2_closed.step"
md5sum "$MM/cad/v2_arm/gripper_v2/out/gv2_closed.step" | grep -q "^b7ec89ef" || { st "gripper STEP md5" 2; exit 2; }
st "stage" 0; [ "${STAGE_ONLY:-0}" = 1 ] && exit 0
# ---- 1. keeper A
( cd "$A" && timeout 1800 "$PY" -u kp_j5_A.py && cp out/kp_j5_A/check.json "$O/kp_j5_A_check.json" && cp out/kp_j5_A/KP_J5A_*.st* "$O/" ) > "$O/kp_j5_A.log" 2>&1; st "keeper A build" $?
"$PY" - "$O/kp_j5_A_check.json" > "$O/kp_gate.log" 2>&1 <<'P'; st "keeper A gate (valid, 1 solid, 0 overlap both B4, lid band n 0)" $?
import json, sys; R = json.load(open(sys.argv[1])); g = R['lid_gate']['KP_J5A']
ok = R['valid'] and R['solids'] == 1 and R['overlap_B4_mm3'] < 0.05 and R['overlap_order_B4_mm3'] < 0.05 and g['n'] == 0
print(R['valid'], R['solids'], R['overlap_B4_mm3'], R['overlap_order_B4_mm3'], g); sys.exit(0 if ok else 1)
P
# ---- 2. wrist stage A (3 solves in parallel)
P_=()
for LU in 200 215 230; do
  ( cd "$D5" && LIDBAY=1 QMAX=85 USBINIT=../../v2_arm_r14/diag/loops_a11_candidates/overtop_q4le85/J4u.npz J4BH=-48 J4BS=395,-15,314 TU=545,-31,258 TUH=-60 \
    timeout 9000 "$PY" -u ../../v2_arm_r14/diag/a11z2_tri_j4.py 175 215 $LU "$O/stageA_$LU" ) > "$O/stageA_$LU.log" 2>&1 & P_+=($!)
done
i=0; for LU in 200 215 230; do wait ${P_[$i]}; st "stage A solve Lu $LU" $?; i=$((i+1)); done
# ---- 3. LT with lid bosses (also feeds the clouds), clouds, cable checks, lid-height gate
( cd "$A" && LT_LIDBOSS=1 NORENDER=1 timeout 5400 "$PY" -u loops_v2b.py && cp out_loops/loops.json "$O/loops.json" ) > "$O/loops_v2b.log" 2>&1; st "loops_v2b (LT + bosses)" $?
( cd "$A" && CLOUDS_ONLY=1 timeout 5400 "$PY" -u sweep_all_v2b.py && cp out/clouds.npz "$O/clouds.npz" ) > "$O/clouds.log" 2>&1; st "clouds (keeper A)" $?
for LU in 200 215 230; do
  ( cd "$A/diag/loops_a11_candidates" && FIXF=../fix_stageA.py LOOPG="$O/stageA_$LU/*.npz" Q4MAX=85 COMBO=1 timeout 3600 "$PY" -u chk2_fw_combo.py "$O/clouds.npz" ) > "$O/chk2_stageA_$LU.log" 2>&1; st "chk2 stage A Lu $LU" $?
done
( cd "$A" && OUTG="$O/wrist_A_gates.json" timeout 3600 "$PY" -u diag/wrist_A_gates.py "$O/stageA_200" "$O/stageA_215" "$O/stageA_230" ) > "$O/wrist_A_gates.log" 2>&1; st "wrist A gates (keeper parity + cable top <= 331.6 under the bay flat)" $?
# ---- 4. LT lid fit
( cd "$A" && OUTLID="$O/ltlid" timeout 5400 "$PY" -u diag/lt_lid_check.py ) > "$O/lt_lid_check.log" 2>&1; st "LT lid check" $?
grep -h "minR\|min R\|MIN\|gap" "$O"/stageA_*.log "$O"/chk2_stageA_*.log 2>/dev/null | tail -80 > "$O/summary_cables.txt" || true
grep -q " rc [1-9]" "$O/steps.txt" && exit 1 || exit 0
