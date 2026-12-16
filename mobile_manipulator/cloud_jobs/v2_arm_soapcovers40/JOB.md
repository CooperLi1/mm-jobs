# JOB v2_arm_soapcovers40: band CV2 rev 9 + shoulder CV1 rev 9 (CHEEK=1) + knuckle strap rev 3 (PART 2), fixes after job 39. Arm dbc24232. About 125 min.

**SUPERSEDES job 39** (`cloud_jobs/v2_arm_soapcovers39`, ran 12-16: strap all_true, band and shoulder not). Same step order as job 39. Not launched by the author: main launches.

**Owner:** the arm covers session. Setup as `cloud_jobs/v2_arm_soapcovers31/JOB.md` Step 0 (and jobs 26 / 25 / 24 / 21 / 11 / 7 / 4), differences here.

## HOW THE RESULT COMES BACK (text only, in numbered parts)
Nothing you write to disk reaches us, and the log viewer cuts long messages. So:
1. BEFORE your final message, post the result as NUMBERED messages, each UNDER 1300 characters, each headed `R40 part k/N`. Use as many parts as needed. Split a long line across parts rather than cut it (end the part with `>>` and start the next with `<<`).
2. The parts hold, VERBATIM from the logs (no rounding, no paraphrase), grouped by step with the step name and its `rc`:
   - `md5sum` of every script as run, and the full `diff -u` of any edit you made;
   - every `SOLID <name> vol ... bbox ... valid ... solids ...` line;
   - every gate line in full: `VERDICT ...`, `all_true ... | not True now: ...`, `pass_own_only ...`, `VERDICT own ...`;
   - every `screw` row in full;
   - every FAILING row with its body, pose and points (the `own worst points` lines under their need, cable rows under 3 with `cable_pt` / `cover_pt`, neighbour rows under their need, `neighbour exact` rows);
   - the `cable gaps (need >= 3)` line of the band in full;
   - the new rows: band `fork sheet B3c at -RSS ...`, `NOTCH_ROUND ...` (if any), `front lip under the fork sheet:`; shoulder `base-half tabs in the cheek cap notches ...` and the line after it, `hub at worst float ...`, both `shrink` lines, `cover to cover`, every `slide-off` line, `K80 J1 radius`, `cheek taps on B1o`, `spring2_keepout_gap`;
   - every line containing `FILLET FAILED`, `fillet failed`, `NOTCH_ROUND`, `WARNING`, `!!`, `MISSING`, `STALE`, and every `Traceback` with 20 lines before and after;
   - the `arm` line (must say dbc24232) of each full run;
   - one line per PNG you viewed (see Renders).
3. THEN a short final message: one line per step with rc and verdict (`all_true` True / False and the list after `not True now`), and how many `R40` parts you posted.

## Rules
- R = `mobile_manipulator/`, J = `$R/cloud_jobs/v2_arm_soapcovers40`, W = `$R/cad/v2_arm/arm_covers`. Outputs under `$J/out/` (scratch).
- `soap_upperarm.py` rev 9, `soap_shoulder.py` rev 9, `soap_knuckle.py` rev 3 (md5s in MANIFEST): the rev 9 / rev 3 changes have NEVER run (parse + name scan + hand arithmetic). You MAY edit them in W only to fix crashes in check / render / sweep code; never a dimension, clearance, wall, pose rule, need or threshold, and never a gate. If GEOMETRY fails (invalid / multi-solid part, boolean or fillet fails), do not change geometry: report the lines. Do not edit `soap_forearm.py` (95f07742) or `arm_v2b.py`.
- Step 0: setup with `$J/inputs` (+ `big/gv2_closed.step.gz`, md5 77984c8b, to `cad/v2_arm/gripper_v2/out/gv2_closed.step`); verify `$J/MANIFEST.txt`; `rm -rf $W/out/soap; mkdir -p $W/out/soap $J/out`; PYTHONPATH as in job 24's rerun. Do NOT set SPRING2_KIT, WRIST_NB, FRONT_LIP, NOTCH_ROUND or RENDER_ONLY.
- Renders: `if [ -d $R/handoff/cqw_pkg/cqw ]; then export CQW=$R/handoff/cqw_pkg; else export CQW=/nonexistent; fi` (say which). With the package: VIEW every PNG written to `$W/out/soap/` and give one line each (what it shows; anything intersecting, ragged or bare; camera to move?). Without it: `renders skipped` lines are expected; skipped renders must not change any rc or gate, and you say 'no renders' in the final message.
- `soap_forearm.py` imports the render package at the end, after its checks and after writing its STEPs: without the package it ends with ONE `ModuleNotFoundError: No module named 'cqw'` traceback and rc 1. That one traceback is EXPECTED: go on if `CV3_out.step` and `CV3_in.step` are in `$W/out/soap/`. Any other traceback is a finding.
- Each command: output to `$J/out/<name>.log`, then `echo "rc $?" >>` the same log. One at a time, in this order.

## Steps
- Step 1 (neighbours for the band, ~20 min):
  - `T14=1 xvfb-run -a python3 -u soap_forearm.py > $J/out/soap_forearm.log 2>&1`
  - `CHEEK=1 OWNONLY=1 python3 -u soap_shoulder.py > $J/out/soap_shoulder_ownonly.log 2>&1` (writes the four CV1 STEPs the band needs. The band STEPs do not exist yet, so `hub_worst_float_band_ge_1p2` is False HERE and CV2 inputs read MISSING: expected in this step only.)
- Step 2 (BAND rev 9, own check ~3 min + full ~35 min; the new fork-sheet row adds up to 10 min of exact distances):
  - `OWNONLY=1 python3 -u soap_upperarm.py > $J/out/soap_upperarm_ownonly.log 2>&1`
  - `xvfb-run -a python3 -u soap_upperarm.py > $J/out/soap_upperarm.log 2>&1`
- Step 3 (SHOULDER rev 9 on the new band STEPs, ~35 min): `CHEEK=1 xvfb-run -a python3 -u soap_shoulder.py > $J/out/soap_shoulder.log 2>&1`. Say the md5s of `$W/out/soap/CV2_in.step` / `CV2_out.step` first (they must be Step 2's).
- Step 4 (PART 2, strap rev 3, ~12 min): `xvfb-run -a python3 -u soap_knuckle.py > $J/out/soap_knuckle.log 2>&1`. Own group headed `PART 2 (strap)`.
- Step 5 (~3 min): `python3 -u $J/inputs/to_stl.py $W/out/soap $J/out/stl > $J/out/to_stl.log 2>&1` (whole log into the parts).
- Hard stop 150 min: post the parts for what exists, then the final message saying which step was cut.

## What changed since job 39 and what to expect (hand numbers; the run decides; a row under its need is a finding to report, not to fix)
- BAND rev 9 (job 39: CV2_out 19928.8 mm3, CV2_in 23058.1 mm3):
  - Liner inside the +y blister at T04 thinned 0.6 -> 0.25 and its patch r 6.2 -> 5.6: `AC1+USB to J3 tie` was 2.84, expect about 3.2 (need 3; `cables_ge_3` True). CV2_out a few mm3 lighter. If the row is still under 3, give its `cable_pt` / `cover_pt`.
  - Notch round OFF by default (no `NOTCH_ROUND` line expected); shape of the notch = rev 7 / job 39.
  - T05 `washer_fit`: `bore_covered` False with `accepted` 'reported only': expected, not in all_true.
  - New row + gate `fork_sheet_at_minus_rss_ge_1p5`: B3c moved 1.16 towards the bar, exact, 21 q3 angles: expect about 2.0 for CV2_in (the skin is cut 2.0 beside the fork outline), CV2_out far away. A value under 1.5 is a real finding: give the row.
  - all_true True expected.
- SHOULDER rev 9 (job 39: hub 32297.8, front 13625.7, rear 11232.8, cheek 13917.1 mm3):
  - T01 (CV1_rear) is back on its rev 7 seat: plain ISO 7380-1 M3 x 10, no washer, recess r 3.3, boss r 4.5, head seat z 78.4; role 'locator' (stress reported about 109 MPa, not gated). Expect its row as in job 31: engagement / tip / head / driver True. CV1_rear lighter than in job 39.
  - T02 (CV1_front) unchanged from job 39 (flanged M3 x 8 + M4 washer): CV1_front volume equal to job 39's 13625.7 within 1 mm3 expected; say so.
  - Cheek cap 0.6 wider: bbox x -52.70..52.70 (was 52.10); `own_shrunk_ge_1p0` True expected (B1o about 1.5, B1 about 1.2..1.5). K80 about 72.3.
  - New rows + gate `base_half_tab_ok`: per tab play 0.35 each side, notch top 0.5 over the tab, tab_in_half_fraction 1.0, overlap 0, engagement 1.7, force at the tab 14.1 N, 10.4 MPa on the cap wall, far-end travel 0.5. CV1_cheek slide-off `{}` = the cap comes off with both halves in place.
  - CV1_hub unchanged from job 39 (32297.8 expected). all_true True expected.
- STRAP rev 3: printed bosses 2.0 high, r 5.0 (were 2.8, r 4.5), one M4 washer under each head; new gate `screws_bearing_stress_le_limit` (42.87 mm2 = 23.3 MPa expected); `k2_tip_limit` as job 39 (worst 0.94, nominal 0.45); everything else as job 39 (all_true True).
- Call nothing ready.

## Later, on the Mac (main): `RENDER_ONLY=1` on the band and shoulder scripts = build + renders, no checks.
