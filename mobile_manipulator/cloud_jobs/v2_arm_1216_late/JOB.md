# Cloud job v2_arm_1216_late (V2 arm session, 2026-12-16 late): J5 keeper rev A + wrist stage A + cable checks + LT lid fit

**Owner:** V2 arm session, for main. One job, four parts. Self-contained: everything read is in `inputs/` (46 files, 28 MB, no file > 10 MB); `MANIFEST.md5` (md5 path) is checked by run.sh, `MANIFEST.txt` = md5 size path.
Changes no design source outside the staged copies; writes only this folder's `out/` (+ the usual build outputs under cad/v2_arm_r14/out*, out_loops, diag).

## Command (from the clone root)
```
bash mobile_manipulator/cloud_jobs/v2_arm_1216_late/run.sh; echo rc $?
```
Toolchain: the CLOUD_JOBS.md CadQuery line (`cadquery==2.8.0`, numpy, scipy; no FEA, no gmsh). Python = `$CQ_PY`, else `python3`. Needs `md5sum`, `timeout`.
`STAGE_ONLY=1` stages + md5-checks only. Exit: 0 all steps rc 0 and all gates pass; 1 a step or gate failed; 2 bad inputs.

## What it runs
1. **Keeper A** (`kp_j5_A.py`): the user-approved J5 plug keeper redesign ("Yes, redesign it", main chose option A). Gate: valid, 1 solid, 0 overlap with B4 (param STEP and the ordered SCS STEP), 0 points of keeper A in covers' closed bay-flat band (x 467.6..488, z 332.6..337.8, y -43..6.5) over q4 -89..85.
2. **Wrist stage A**: 3 rod solves (Lu 200 / 215 / 230; J4a 175, J4b 215) from `cad/v2_arm_r5/diag`, USB end moved to the web-rear tie (545, -31, 258) at -60 deg, **LIDBAY=1** = covers' bay flat as an obstacle (box bottom 1.5 under the lid underside, so the solver's 1.5 contact = covers' 3.0). Parallel, 2.5 h cap each.
3. **Clouds + cable check**: `loops_v2b.py` (LT with the 3 lid bosses, no renders) → `sweep_all_v2b.py CLOUDS_ONLY=1` (arm_v2b now builds keeper A by default, `KP5REV=old` = released) → `chk2_fw_combo.py` per Lu (FIXF = fix_stageA.py, Q4MAX 85, COMBO 1) → `wrist_A_gates.py`: arm_v2b keeper == kp_j5_A STEP (sym. diff < 0.5 mm3) and **every stage-A cable top <= z 331.6 under the bay flat** (x 469.6..486, y -41..4.5) at every q4.
4. **LT lid fit** (`diag/lt_lid_check.py`): LTLID_L + LTBOSS_L vs fresh LT (bosses inside LT, lid on the rim, 0 overlap), every link-0 part, link-1 parts + drum over J1 -90..155 step 5, links >= 2 on the loops_v2b grid (>= 2.0 mm), and the J1 loop (9 poses x 4 stacked tubes, 0 overlap). Old arm-session covers CV_SH / CV_UAR included; covers' rev-10 shoulder vs the lid is covers' own run.

## Outputs (out/)
steps.txt (one rc line per step), md5_check.txt; kp_j5_A_check.json, KP_J5A_{L,R}.step/.stl, kp_gate.log; stageA_{200,215,230}/ (J4a/J4b/J4u.npz) + logs; loops.json; clouds.npz; chk2_stageA_*.log; wrist_A_gates.json; ltlid/lt_lid_check.json; summary_cables.txt.
**Send back:** the whole out/ (clouds.npz is ~8 MB).

## Time [E]
stage < 1 min; keeper 2-5 min; stage A 20-90 min each (parallel, not timed with the lid box); loops_v2b 15-40 min (arm build + sweep); clouds 20-40 min; chk2 3 x 5-20 min; gates 5-10 min (arm build); LT lid 20-60 min. **Total about 2-4 h.** Peak memory about 4-6 GB (arm build x 3 processes during stage A is numpy only, small).

## Known / not in this job
- Wrist **stage B** (USB + J6 lead J5 crossing pair under J5, replacing J5u C4b→T6 and the old over-web run) is NOT here: it is designed next against keeper A. So chk2 here covers the J4 crossing only (LOOPG = the 3 stage-A loops).
- The J4a (J5 lead) fork end stays at (523.9, -19, 313.8): keeper A's fin ends at s 56 vs the old tongue's 58.1 (2.1 mm less support), same lead line.
