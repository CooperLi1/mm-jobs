# JOB v2_arm_soapcovers39: band CV2 rev 8 + shoulder CV1 rev 8 (CHEEK=1) + knuckle strap rev 2 (PART 2), after the review out/review_cv2r7_cv1r6.md. Arm dbc24232. About 110 min.

**SUPERSEDES job 35** (`cloud_jobs/v2_arm_soapcovers35`, never launched): do not run job 35. Job 39 contains everything job 35 had (cheek cap, strap), on the rev 8 scripts.

**Owner:** the arm covers session. Setup as `cloud_jobs/v2_arm_soapcovers31/JOB.md` Step 0 (and jobs 26 / 25 / 24 / 21 / 11 / 7 / 4), differences here. Not launched by the author: main launches.

## RESULTS COME BACK AS TEXT ONLY
This account's cloud runs cannot push files back. Nothing you write to disk reaches us: **the run's FINAL MESSAGE is the whole result.** No PNG / STEP / STL comes back, so do not spend time copying them; renders are made later on the Mac with `RENDER_ONLY=1`.
The final message must hold, copied VERBATIM from the logs (no rounding, no paraphrase), ONE FENCED BLOCK PER STEP, headed by the step name and its `rc`:
1. `md5sum` of every script as run (and a `diff -u` of any edit you made, in full).
2. Every `SOLID <name> vol <mm3> bbox <6 numbers> valid <bool> solids <n>` line.
3. Every gate line in full: `VERDICT ...`, `all_true ... | not True now: ...`, `pass_own_only ...`, `VERDICT own ...`.
4. Every `screw` line in full (they carry `bearing_area_min_mm2`, `bearing_stress_MPa_at_design_torque`, `bearing_stress_ok`, `washer_fit`, `floor_under_washer` / `floor_ok`, `recess_fhead1_ok`, `t06_backout`, `k2_tip_limit`, tip / engagement / head / driver rows).
5. The tolerance / float rows: band `front lip under the fork sheet:` line and the `neighbour min gap over the swings` line (fork sheets B3u / B3c), the `T06 head to hub` rows at the 8 q2 angles, shoulder `hub at worst float ...` line, both `shrink` lines of each script.
6. Every `slide-off` line, `cover to cover`, `K80 J1 radius`, `cheek taps on B1o`, `spring2_keepout_gap`, `cheek cap, spring-2 kit variant`, own gaps with every `own worst points` line, every row under its need.
7. Every line containing `FILLET FAILED`, `fillet failed`, `WARNING`, `!!`, `MISSING`, `STALE`, `NOTCH_ROUND`, and every `Traceback` with 20 lines of context before and after.
8. The `arm` line (must say dbc24232) and every `input` line of each full run.
If the final message would be too long, cut the own-worst-point lines above 2.0 first, never a gate, screw, SOLID or traceback line. Say what was cut.

## Rules
- R = `mobile_manipulator/`, J = `$R/cloud_jobs/v2_arm_soapcovers39`, W = `$R/cad/v2_arm/arm_covers`. Outputs under `$J/out/` (scratch only).
- `soap_upperarm.py` rev 8, `soap_shoulder.py` rev 8 and `soap_knuckle.py` rev 2 (md5s in MANIFEST) have NEVER run: ast.parse + name scan + hand arithmetic only. You MAY edit them in W only to fix crashes in check / render / sweep code (typos, wrong API, shape or index errors); never a dimension, clearance, wall, pose rule, need or threshold, and never a gate. Put the `diff -u` in the final message. If GEOMETRY fails (invalid / multi-solid part, boolean or fillet fails), do NOT change geometry: report the lines. Do not edit `soap_forearm.py` (95f07742) or `arm_v2b.py`.
- Step 0: setup with `$J/inputs` (+ `big/gv2_closed.step.gz`, md5 77984c8b, to `cad/v2_arm/gripper_v2/out/gv2_closed.step`); verify `$J/MANIFEST.txt`; `rm -rf $W/out/soap; mkdir -p $W/out/soap $J/out`; PYTHONPATH / CQW as in job 24's rerun. Do NOT set SPRING2_KIT, WRIST_NB, FRONT_LIP, NOTCH_ROUND or RENDER_ONLY.
- Each command: output to `$J/out/<name>.log`, then `echo "rc $?" >> ` the same log. One at a time, in this order.

## Steps
- Step 1 (neighbours for the band, ~20 min):
  - `T14=1 xvfb-run -a python3 -u soap_forearm.py > $J/out/soap_forearm.log 2>&1`
  - `CHEEK=1 OWNONLY=1 python3 -u soap_shoulder.py > $J/out/soap_shoulder_ownonly.log 2>&1` (rev 8, first run; writes the four CV1 STEPs the band needs. The band STEPs do not exist yet, so `hub_worst_float_band_ge_1p2` is False HERE and CV2 inputs read MISSING: expected in this step only. Report its SOLID lines, `pass_own_only` and any fillet / traceback line. If it crashes before the STEPs are written, fix only a check-code crash; otherwise say so and still run Step 2.)
- Step 2 (BAND rev 8, own check ~3 min + full ~25 min):
  - `OWNONLY=1 python3 -u soap_upperarm.py > $J/out/soap_upperarm_ownonly.log 2>&1`
  - `xvfb-run -a python3 -u soap_upperarm.py > $J/out/soap_upperarm.log 2>&1`
- Step 3 (SHOULDER rev 8 on the new band STEPs, ~35 min): `CHEEK=1 xvfb-run -a python3 -u soap_shoulder.py > $J/out/soap_shoulder.log 2>&1`. Check first that `$W/out/soap/CV2_in.step` and `CV2_out.step` are the ones Step 2 just wrote (say their md5s).
- Step 4 (PART 2, knuckle strap rev 2, ~12 min): `xvfb-run -a python3 -u soap_knuckle.py > $J/out/soap_knuckle.log 2>&1`. Own fenced block headed `PART 2 (strap)`; it does not count towards the band or shoulder verdict.
- Step 5 (~3 min): `python3 -u $J/inputs/to_stl.py $W/out/soap $J/out/stl > $J/out/to_stl.log 2>&1` (its lines are a second read of volume / bbox / valid / solids from the written STEPs: put the whole log in the final message).
- Hard stop 140 min: send the final message with what exists and say which step was cut.

## What changed and what to expect (hand numbers; the run decides; a row under its need is a finding to report, not to fix)
Common: design torque 0.6 N m = 1000 N; PETG limit 24 MPa; every clamp screw is a flanged ISO 7380-2 M3 x 8 on one ISO 7089 M4 washer (OD 8.64..9.0, ID max 4.48) in a d9.6 recess on a printed floor (band 1.2, shoulder 2.0). Expected bearing 42.87 mm2 = 23.3 MPa on every washered screw (3 % under the limit: if the measured area is under 41.67 mm2 the gate fails; report the area).
- BAND (both halves change): T04 / T05 / T07 washered, recess r 4.8 (T05 r 5.05), boss r 5.7, floor 1.2. T06 = locator: no washer, 0.8 floor, recess r 4.05, boss r 5.0; its stress (about 119 MPa) is reported, not gated. Front lip removed (wall-to-fork room 3.00 +- 1.16 RSS). 0.6 liner inside the +y blister at T04. R 2 round on the J2-loop notch corners: in a try / except, a `NOTCH_ROUND` failure line is a finding, not a crash. New gates: `screws_bearing_stress_le_limit`, `screws_recess_fhead1`, `washer_bore_covered_datums`, `floor_under_washer_supported`, `t06_locator_trap_ok`. Volumes: near job 33's, slightly more on CV2_out (bosses), slightly less on CV2_in (front lip gone). Each half must be 1 valid solid. The liner or the bigger recesses may leave a sliver: report solids > 1.
- SHOULDER (all four parts change; no comparison with job 26 / 31 any more): hub screws washered, hole 1 d3.2 / hole 2 d3.4, boss r 5.7; base-half screws T01 / T02 are now flanged M3 x 8 + washer with the head at z 77.73, T02 boss raised to z 80.08 through the plinth bevel (head_top_under_face about 0.5), T01 boss trimmed by the HOLD notch; cheek cap screws washered (recess r 4.8 / 5.0); one tab per base half (x +-30, y 43.3..45.5, to z 86.1) in a notch of the cheek cap's face wall (0.35 play in x, 0.5 over the tab). New gates: `screws_bearing_stress_le_limit`, `screws_floor_supported`, `hub_worst_float_band_ge_1p2` (hub turned +-0.46 deg about hole 1: expect about 1.5 to the band's rear lip, about 2.1 to the T06 head). Engagement [4.71, 5.2, 5.69], tip 0.66 inside the plate on every screw. Likely trouble: the tabs or the T02 crescent against `cheek_over_puck_ge_0p3` / `hub_over_puck_ge_0p3` (expect tab to notch 0.35), the cheek slide-off along +y (expect {}), CV1_front / CV1_rear not 1 solid.
- STRAP (geometry as rev 1; job 35's expected values hold): new gate `k2_tip_le_1p0_past_inner_face`: tip_past_inner_face [-0.04, 0.45, 0.94], worst 0.94 (need <= 1.0), nominal 0.45 (need <= 0.5), engagement 4.75.
- Tap table for the cheek cap (unchanged from job 35): T03 (41.00, 39.60, 139.57) existing; N1 (-41.00, 39.60, 139.57) and N2 (0.00, 39.60, 201.00) landed in the order.
- Call nothing ready. Renders are not looked at in this job (text only): say so.

## Later, on the Mac (main): `RENDER_ONLY=1` on each of the two scripts = build + renders, no checks (STEPs are rewritten; compare their SOLID lines with this job's).
