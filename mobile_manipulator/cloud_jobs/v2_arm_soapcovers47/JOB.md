# JOB v2_arm_soapcovers47: band CV2 rev 10 + forearm rev 11 RE-RUN on the new arm file (d8 shoulder-screw head 6.0 high, was 5.5), after job 42. Arm 96658724. About 45 min.

Job 40 result stands for the shoulder (rev 9, 43f4fbb2, all_true True) and the strap (rev 3, 39c88bf0, all_true True): they are FROZEN and are not re-run here, except the shoulder's own-only step, which only supplies the band's neighbour STEPs. Not launched by the author: main launches.

**Owner:** the arm covers session. Setup as `cloud_jobs/v2_arm_soapcovers31/JOB.md` Step 0 (and jobs 26 / 25 / 24 / 21 / 11 / 7 / 4), differences here.

## HOW THE RESULT COMES BACK: numbered parts, EACH PART ITS OWN ASSISTANT TURN
Nothing you write to disk reaches us, and the log viewer cuts any message after about 1400 characters. In job 40 the parts were sent inside one message and were lost after part 3's first line. So:
1. Post the result as NUMBERED messages headed `R47 part k/N`, each UNDER 1300 characters.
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
- R = `mobile_manipulator/`, J = `$R/cloud_jobs/v2_arm_soapcovers47`, W = `$R/cad/v2_arm/arm_covers`. Outputs under `$J/out/` (scratch).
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

## What changed since job 42 and what to expect (hand numbers; the run decides; a row under its need is a finding to report, not to fix)
NO cover script changed (band 082b700c, forearm 95f07742, shoulder 43f4fbb2). ONLY `arm_v2b.py` changed: `HD['SS8'] = (13.0, 6.0, 4.0)` (head height 5.5 -> 6.0; md5 96658724, was dbc24232). All four d8 shoulder-screw heads (spring posts A and B, elbow and wrist-pitch bearing screws) are 0.5 taller, towards -y. First print `md5sum $R/cad/v2_arm_r14/arm_v2b.py` and `grep -n "'SS8'" arm_v2b.py | head -3`.
- Band: the small bump on CV2_in over the spring post B head is sized from the head body (2.05 over the head top), so it should move 0.5 inboard by itself. Expect the own rows near that head as in job 33 / 42: nominal about 1.48 (need 1.2), shrunk about 1.07 (`own_shrunk_ge_1p0`, need 1.0), `postB_head_grown_0p25_ge_0p5` about 1.27. If the bump did NOT follow you would see about 1.245 / 0.89 / 0.97: report which. Give VERBATIM every line of both band logs that names the post B head (`grep -n -i "postB\|h_PB\|post B" `), the `own` worst-points lines and `own_shrunk` line.
- CV2_in volume: job 42 gave 22881.6 mm3; expect slightly more (bump 0.5 further out); bbox may change in y min only if the bump is the most inboard point (say). CV2_out 19905.5 unchanged.
- All other band rows as job 42: `fork sheet B3c at -RSS` CV2_in 1.64, neighbour B3c min 1.71 at q3 5, T07 23.3 MPa, cables 3.1. all_true True expected.
- Forearm (step 1, full run): its dome over the elbow bearing screw head was 6.7 at full fold, expect about 6.2 (need 2.0). Add ONE more part before the final message: the forearm `VERDICT` line and its `ready_except_owner_accepted_cables ... | not True now: [...]` line verbatim (expected not True: cables_ge_3, cables_no_skin_crossing, rise_leads_ge_3 only), both forearm `CV3_*` solid lines, and the lowest neighbour / own row that names `h_SS3` or `h_SS4`.
- Call nothing ready.

## FINAL MESSAGE (its own turn, plain visible text, under 1300 characters)
It must ITSELF hold: band `all_true` value and every key not True with its number; the three post-B-head numbers (nominal / shrunk / grown); both band SOLID lines; forearm not-True list; rc per step. In jobs 42-44 the numbered parts did not show in our log viewer and only the final message arrived, so do not rely on the parts alone. Write every part as ordinary visible assistant text.
