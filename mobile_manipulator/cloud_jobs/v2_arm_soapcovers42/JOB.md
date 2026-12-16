# JOB v2_arm_soapcovers42: band CV2 rev 10 ONLY (fork-sheet clearance at the tolerance end), after job 40. Arm dbc24232. About 45 min.

Job 40 result stands for the shoulder (rev 9, 43f4fbb2, all_true True) and the strap (rev 3, 39c88bf0, all_true True): they are FROZEN and are not re-run here, except the shoulder's own-only step, which only supplies the band's neighbour STEPs. Not launched by the author: main launches.

**Owner:** the arm covers session. Setup as `cloud_jobs/v2_arm_soapcovers31/JOB.md` Step 0 (and jobs 26 / 25 / 24 / 21 / 11 / 7 / 4), differences here.

## HOW THE RESULT COMES BACK: numbered parts, EACH PART ITS OWN ASSISTANT TURN
Nothing you write to disk reaches us, and the log viewer cuts any message after about 1400 characters. In job 40 the parts were sent inside one message and were lost after part 3's first line. So:
1. Post the result as NUMBERED messages headed `R42 part k/N`, each UNDER 1300 characters.
2. **Each part must be its own assistant turn.** After writing a part, run a trivial tool call (for example `true` in Bash), and only then write the next part. Never put two parts in one message.
3. Split a long line across parts rather than cut it (end the part with `>>`, start the next with `<<`).
4. ORDER, most important first, all VERBATIM from `$J/out/soap_upperarm.log` unless said otherwise:
   - part 1: the `VERDICT ...` line and the `all_true ... | not True now: ...` line of the full band run (continue into part 2 if needed), then the line `fork sheet B3c at -RSS (moved 1.16 towards the bar) ...` in full;
   - next: both `SOLID` lines; `md5sum` of the three scripts as run; md5 of `CV2_in.step` / `CV2_out.step`;
   - next: the `neighbour min gap over the swings ...` line and every `neighbour exact` line; the `screw T07` row in full;
   - next: the `cable gaps (need >= 3)` line; `VERDICT own` / `pass_own_only` (own-only log); `front lip under the fork sheet:`;
   - next: the other `screw` rows (T04, T05, T06); every `slide-off` line;
   - next: every line with `FILLET FAILED`, `fillet failed`, `WARNING`, `!!`, `MISSING`, `STALE`, every `Traceback` with 20 lines around it (the one expected forearm traceback: first and last line only), and the full `diff -u` of any edit you made;
   - next: from the shoulder own-only log: its four `SOLID` lines and `pass_own_only` (for comparison with job 40 only);
   - last: one line per PNG viewed, if renders ran.
5. THEN a short final message (its own turn): rc and verdict per step, and how many parts you posted.

## Rules
- R = `mobile_manipulator/`, J = `$R/cloud_jobs/v2_arm_soapcovers42`, W = `$R/cad/v2_arm/arm_covers`. Outputs under `$J/out/` (scratch).
- `soap_upperarm.py` rev 10 (md5 in MANIFEST): the rev 10 change has NEVER run. You MAY edit it in W only to fix crashes in check / render / sweep code; never a dimension, clearance, wall, pose rule, need or threshold, and never a gate. If GEOMETRY fails (invalid / multi-solid half, boolean fails), do not change geometry: report the lines. Do not edit `soap_shoulder.py` (43f4fbb2), `soap_forearm.py` (95f07742) or `arm_v2b.py`.
- Step 0: setup with `$J/inputs` (+ `big/gv2_closed.step.gz`, md5 77984c8b, to `cad/v2_arm/gripper_v2/out/gv2_closed.step`); verify `$J/MANIFEST.txt`; `rm -rf $W/out/soap; mkdir -p $W/out/soap $J/out`; PYTHONPATH as in job 24's rerun. Do NOT set SPRING2_KIT, WRIST_NB, FRONT_LIP, NOTCH_ROUND or RENDER_ONLY.
- Renders: `if [ -d $R/handoff/cqw_pkg/cqw ]; then export CQW=$R/handoff/cqw_pkg; else export CQW=/nonexistent; fi` (say which). With the package: VIEW every `CV2_*.png` and give one line each. Without it: `renders skipped` is expected and must not change any rc or gate.
- `soap_forearm.py` without the render package ends with ONE `ModuleNotFoundError: No module named 'cqw'` traceback and rc 1 after writing its STEPs: EXPECTED; go on if `CV3_out.step` and `CV3_in.step` are in `$W/out/soap/`.
- Each command: output to `$J/out/<name>.log`, then `echo "rc $?" >>` the same log. One at a time, in this order.

## Steps
- Step 1 (neighbours, ~21 min):
  - `T14=1 xvfb-run -a python3 -u soap_forearm.py > $J/out/soap_forearm.log 2>&1`
  - `CHEEK=1 OWNONLY=1 python3 -u soap_shoulder.py > $J/out/soap_shoulder_ownonly.log 2>&1` (writes the four CV1 STEPs; `hub_worst_float_band_ge_1p2` False and CV2 inputs MISSING are expected HERE: the band is not built yet)
- Step 2 (BAND rev 10, ~3 min + ~20 min):
  - `OWNONLY=1 python3 -u soap_upperarm.py > $J/out/soap_upperarm_ownonly.log 2>&1`
  - `xvfb-run -a python3 -u soap_upperarm.py > $J/out/soap_upperarm.log 2>&1`
- No shoulder full run, no strap, no STL step. Hard stop 70 min: post the parts for what exists.

## What changed since job 40 and what to expect (hand numbers; the run decides; a row under its need is a finding to report, not to fix)
Job 40 band rev 9: CV2_out 19905.5 mm3, CV2_in 23058.1 mm3 (bbox 51.69 303.15 -57.00 21.50 115.20 209.20); only `fork_sheet_at_minus_rss_ge_1p5` False (CV2_in 0.0 at q3 -181.5).
- Change 1: inside the fork sheet's outline (+ 2.0) the shell is now cut away for y < -38.2 (was y < -40.0). The cut face left on CV2_in's bottom wall under J3 was 1.00 from the sheet face (y -41.0); now 2.80. Expect `fork sheet B3c at -RSS`: CV2_in about 1.64 or more (need 1.5), CV2_out 33.467 as before.
- Change 2: the T07 boss rim is cut flat 1.7 beside the fork outline (it stood 1.48 beside the sheet's rear edge at q3 +5). If the -RSS row's minimum is at q3 5.0 with about 1.7, that is this boss.
- CV2_in: 1 valid solid, some tens of mm3 lighter than 23058.1; bbox unchanged (the trim is inside it). CV2_out: 19905.5 expected unchanged (say if not).
- `neighbour min gap`: B3c was 1.0 by design in job 33; expect 2.0 or more now (need for fork sheets stays 1.0).
- `screw T07`: bearing 42.87 mm2 / 23.3 MPa, floor and recess rows as job 40 (the flat is outside the washer ring r 4.32 and the recess r 4.8; 0.68 of wall left there). If `head` / rim rows change, give the row.
- Everything else as job 40. all_true True expected. Call nothing ready.
