# JOB v2_arm_soapcovers52: wrist covers rev 14 (soap_wrist.py 7a34111f, arm 96658724): build, all gates, STEP / STL / pictures, pushed to the private results repo

**Owner:** the arm covers session (wrist worker). Not launched by the author: main launches. ONE bundle, TWO sessions started at the same time, each under 80 min:
- **Session A** (`PART=A`): forearm, wrist own gates, `SWEEPS=A` (CV4 against forearm and head, slide-off, cables, contact blocks), export, pictures. About 70 min.
- **Session B** (`PART=B`): forearm, `SWEEPS=B` (every other pose row). About 45 min.
The whole check is true only if `all_true_A` (session A) and `all_true_B` (session B) are both True. `all_true` is False in both by design.

`soap_wrist.py` rev 14 has NEVER run (written without a CAD kernel: `ast.parse`, pyflakes, numpy hand checks). It is a real redesign of the fork-leg covers (see `cad/v2_arm/arm_covers/out/wrist_rev14_notes.md` in the repo): expect first-run crashes.

Setup as `cloud_jobs/v2_arm_soapcovers50/JOB.md` Step 0 (and jobs 47 / 31 / 26 / 25 / 24 / 21 / 11 / 7 / 4), differences here.

## Rules
- R = `mobile_manipulator/`, J = `$R/cloud_jobs/v2_arm_soapcovers52`, W = `$R/cad/v2_arm/arm_covers`, O = `$J/out_A` (session A) or `$J/out_B` (session B): this folder is what gets pushed.
- Step 0: setup with `$J/inputs` (+ `big/gv2_closed.step.gz`, md5 77984c8b, to `cad/v2_arm/gripper_v2/out/gv2_closed.step`); verify `$J/MANIFEST.txt` (print `MANIFEST ok` or every mismatch); `rm -rf $W/out/soap; mkdir -p $W/out/soap $O/logs`; PYTHONPATH as in job 24's rerun. `[ -n "$MM_RESULTS_TOKEN" ] && echo TOKEN set || echo TOKEN MISSING` (never print the token). If it is missing, still do every step and say so.
- ONE CAD process at a time, in the order below. Each command: output to `$O/logs/<name>.log`, then `echo "rc $?" >>` the same log. The FULL logs of every run go into `$O/logs` and are pushed (LESSONS K-OWNONLYEXPORT1).
- NEVER set `W5=1`. Do not set `HOOD`, `RENDER_ONLY`, `SPRING2_KIT`, `WRIST_NB`, `FRONT_LIP`, `NOTCH_ROUND`.
- Patches to `soap_wrist.py`: CRASH-ONLY (a Python exception or a kernel failure that stops the run). Never a dimension, a gate, a threshold or a tap. Put every `diff -u` in `$O/logs/patches.diff` and say in the final message what was patched. `export52.py` and `views52.py` build no cover and gate nothing: fix crashes in those two freely.
- Switches, only if a part is INVALID or a build step crashes and cannot be patched in 10 minutes: `ROOF4=0` (no fork roof / tunnel on the fork-leg covers) or `FAIR=0` (no front fairing on the head). Run the rest with the switch, name it in the first line of the final message, and do not call that a pass.
- The render package is not needed: `export CQW=/nonexistent`. `renders skipped` lines are expected.
- Stall rule: if a log does not grow for 10 minutes, report its last 5 lines with their times, the process CPU and memory, wait at most 10 more minutes, then kill it and go on.
- Hard stop 90 min wall time: kill what runs, push what exists, report which step was cut.

## Session A steps (all in `cd $W`)
1. `T14=1 xvfb-run -a python3 -u soap_forearm.py > $O/logs/soap_forearm.log 2>&1` (about 9 min; writes CV3_in / CV3_out, which the wrist script reads. The one `ModuleNotFoundError: No module named 'cqw'` traceback, rc 1, at its end is expected.)
2. `OWNONLY=1 xvfb-run -a python3 -u soap_wrist.py > $O/logs/soap_wrist_own.log 2>&1` (about 10 min). Copy `$W/out/soap/soap_wrist.json` to `$O/json/soap_wrist_own.json`.
3. `SWEEPS=A xvfb-run -a python3 -u soap_wrist.py > $O/logs/soap_wrist_A.log 2>&1` (about 30 min). Copy the json to `$O/json/soap_wrist_A.json`. This is the build of record: its STEPs are the ones exported.
4. `python3 -u $J/inputs/export52.py $W/out/soap $O > $O/logs/export52.log 2>&1` (about 1 min). Writes `$O/step`, `$O/stl`, `$O/stl_R`, `$O/export52.json`; last line `EXPORT52 ... export_ok True/False`. It compares the fine-mesh volume of each re-read wrist STEP with the fine-mesh volume the build printed (`SOLIDTOL` lines); `mesh_volume_matches_build False` is a FINDING: report the PART line, change nothing.
5. FIRST PUSH: write `$O/SUMMARY.txt` (see below); `bash $R/handoff/push_results.sh v2_arm_soapcovers52A $O`. Copy its `PUSH_RESULTS ...` line.
6. `xvfb-run -a python3 -u views52.py $W/out/soap $O/views > $O/logs/views52.log 2>&1` (about 6 min; plain VTK, `pip install vtk` if the import fails). Only the forearm and wrist covers exist in this job: `MISSING CV1_* / CV2_*` lines are expected and the pictures show the arm with those two cover sets. VIEW these PNGs yourself and give one plain line each: `CLOSE_wrist_top`, `CLOSE_wrist_iso_front`, `CLOSE_wrist_iso_out`, `CLOSE_wrist_side_in`, `CLOSE_wrist_iso_rear_out`, `ALL_wristyaw_iso_front`, `PART_CV4_out_a`, `PART_CV4_in_a`, `PART_CV5_L_a`. Say for each: is anything cut off by the frame, any cover passing through metal or another cover, any hole in a cover skin, is the fork top covered, is there a visible gap between the forearm cover and the fork-leg covers.
7. FINAL PUSH: append the views rc and PNG count to `$O/SUMMARY.txt`; `bash $R/handoff/push_results.sh v2_arm_soapcovers52A $O` again. Copy its line.

## Session B steps
1. Forearm as A.1.
2. `SWEEPS=B xvfb-run -a python3 -u soap_wrist.py > $O/logs/soap_wrist_B.log 2>&1` (about 30 min). Copy the json to `$O/json/soap_wrist_B.json`.
3. `$O/SUMMARY.txt`; `bash $R/handoff/push_results.sh v2_arm_soapcovers52B $O`.

## SUMMARY.txt (both sessions)
`md5sum soap_wrist.py soap_forearm.py ../../v2_arm_r14/arm_v2b.py`; rc and seconds of every step; then these lines VERBATIM from the wrist logs (`grep -n` them, full length): `script soap_wrist.py md5`, the `arm` md5 line, every `SOLID `, `SOLIDTOL `, `CAVWALL `, `COVERAGE `, `STACKTOL `, `MINWALL `, `CV4 pods valid`, `CV4 roof / tunnel valid`, `head shell valid`, `CV5 halves valid`, `NOTE`, `WARNING`, `VERDICT own`, `pass_own_only`, `verdict row`, `slide-off`, `CONTACT BLOCK`, `free loops`, `VERDICT `, `all_true_A` / `all_true_B`; every line with `Traceback`; the `PART` and `EXPORT52` lines (A).

## Expected (hand numbers; nothing of rev 14 was run)
- Parts: FOUR wrist parts now (`CV4_out`, `CV4_in`, `CV5_L`, `CV5_R`); there is no `CV4_top`. Each 1 valid solid. Rough volumes: CV4_out about 13 000 mm3 (roof + rear skin added), CV4_in about 10 500, CV5_L / CV5_R about 12 500 / 11 900 (fairing).
- `CAVWALL` lines: `outside_mm3` 0.0 (<= 0.02) for every cavity. A value > 0.02 names a thin wall or a breach with its bbox: report it.
- `STACKTOL`: fork-leg thread 4.69 (need 4.5), tip 0.58, head 0.33; brim 2.1; roof over keeper heads 1.15; thread past the nuts: lap_rear 1.01, lap_front 1.11, tie 2.11; lap_rear tip to B5 1.16.
- `COVERAGE` lines: two (fork, head), six views each. Numbers only, no gate. Copy them.
- Pose rows (A): `CV4 vs link 3 + CV3 over q4` min about 2.4 (tunnel on the inboard fork-leg cover against the forearm cover top edge at q4 86; inboard brim 2.8); `CV4 vs link 5 + CV5 over q5` > 2.
- `free loops vs pods`: loop J6u min_gap about +0.4 (outboard rear skirt), loop J5u min_gap about -3 (it lies on the fork roof: allowed to -13, gate `hood_j5u_lift_le_13`; its contact share is printed and not gated), `hood_riser_exit_ge_15` about 16.0.
- `slide-off vs cables`: loop J5u now carries `lifted_by_hand` and `need 1.4`.
- Gates most at risk on a first run (say plainly which fail, with the full row): `brush_edges_r3` / `hood_edges_r3` (a fillet that fell back), `cavity_walls_ge_0p45`, `own_ge_1p2_away_from_seats` (roof feet, rear skin: declared seats), `free_loop_no_pinch_13`, `nuts_fit_and_captive` (thinner lands), `screws_tool_access` (tie driver through the fairing hole), `neighbours_ge_2`.

## FINAL MESSAGE (its own turn, plain visible text, under 1500 characters; it is the only text that reaches us)
It must ITSELF hold: session letter; the `PUSH_RESULTS ...` line(s) verbatim; `MANIFEST ok` or the mismatches; `TOKEN set / MISSING`; rc per step; the `all_true_A` (or `all_true_B`) line verbatim; every False key with the log row it comes from (shortened if needed); the four `SOLID` lines; (A) the `EXPORT52` line, the two `COVERAGE` lines, PNG count and the picture notes; any patch or switch in one line. Everything else is in the pushed folder. Call nothing ready.
