# JOB v2_arm_soapcovers55: wrist-top lid CV3_lid rev 1 (soap_wristlid.py, arm 96658724, wrist rev 15a a94cb845, forearm 95f07742): build, all its gates, STEP / STL, pictures

**Owner:** the arm covers session (wrist worker). Not launched by the author: main launches. ONE session, part `L` (2-core runner; guessed 45 min: forearm 7.5 measured, wrist own run 15 measured, lid unknown but small: one 6 g part, a one-axis sweep on point clouds, pictures 6).

`soap_wristlid.py` has NEVER run (written without a CAD kernel: `ast.parse`, pyflakes, numpy hand checks on the 12-12 arm clouds and job 53's cover meshes). It builds ONE new part, `CV3_lid`, and checks it against the arm and against the forearm and wrist covers that the same session builds first. It changes no other part. Notes: `cad/v2_arm/arm_covers/out/wrist_lid_notes.md` in the repo.

Setup and rules as `cloud_jobs/v2_arm_soapcovers54/JOB.md` (same `inputs/` plus `soap_wristlid.py` and `viewslid.py`; same `big/gv2_closed.step.gz`, md5 77984c8b). Differences here.

## Rules
- R = `mobile_manipulator/`, J = `$R/cloud_jobs/v2_arm_soapcovers55`, W = `$R/cad/v2_arm/arm_covers`, O = `$J/out_L`: this folder is what gets pushed, as `v2_arm_soapcovers55L`.
- Step 0: setup with `$J/inputs` (+ the gripper STEP as in job 54); verify `$J/MANIFEST.txt` (print `MANIFEST ok` or every mismatch); `rm -rf $W/out/soap; mkdir -p $W/out/soap $O/logs $O/json $O/step $O/stl`. `[ -n "$MM_RESULTS_TOKEN" ] && echo TOKEN set || echo TOKEN MISSING` (never print the token).
- ONE CAD process at a time, in the order below. Each command: output to `$O/logs/<name>.log`, then `echo "rc $?" >>` the same log. Full logs are pushed.
- PUSH EARLY: `bash $R/handoff/push_results.sh v2_arm_soapcovers55L $O` after steps 2, 3 and 5.
- NEVER set `W5=1`. Do not set `NOTCH`, `CBORE`, `SEAT`, `Y0`, `YN`, `XNE`, `TAPOX`, `TAPOZ` unless the fallback below says so.
- Patches: `soap_wristlid.py` and `viewslid.py`: CRASH-ONLY (a Python exception or a kernel failure that stops the run). Never a dimension, a gate, a threshold or a tap position. `soap_wrist.py` / `soap_forearm.py`: no patch at all (they ran as job 54 / 53). Every `diff -u` goes to `$O/logs/patches.diff` and is named in the final message.
- If a build step of the lid fails in the kernel (a fuse or a cut) and cannot be patched in 10 minutes: run once more with `NOTCH=0` only to learn whether the notch lips are the cause, say so, and do not call that a pass.
- `export CQW=/nonexistent`. Hard stop 90 min wall time: kill what runs, push what exists, say which step was cut.

## Steps (all in `cd $W`)
1. `T14=1 xvfb-run -a python3 -u soap_forearm.py > $O/logs/soap_forearm.log 2>&1` (writes CV3_in / CV3_out; the one `No module named 'cqw'` traceback, rc 1, at its end is expected).
2. `OWNONLY=1 xvfb-run -a python3 -u soap_wrist.py > $O/logs/soap_wrist_own.log 2>&1` (writes CV4_out / CV4_in / CV5_L / CV5_R; expect the same `SOLID` volumes as job 54 part C). Push.
3. `xvfb-run -a python3 -u soap_wristlid.py > $O/logs/soap_wristlid.log 2>&1`. Exit 0 = every gate true, 2 = a gate false, 3 = not one valid solid. Copy `$W/out/soap/soap_wristlid.json` to `$O/json/`, `CV3_lid.step` and `CV3_lid_ref_screw.step` to `$O/step/`, `CV3_lid.stl` and `CV3_lid_R.stl` to `$O/stl/`. Push.
   If it is cut by time in the sweep: `SW=0` gives the build and the own rows alone (about 2 min after the arm loads).
4. `$O/SUMMARY.txt` (below).
5. `xvfb-run -a python3 -u viewslid.py $W/out/soap $O/views > $O/logs/viewslid.log 2>&1` (`views52.py` of job 54 with `CV3_lid` added to its cover table, two lines; `MISSING CV1_* / CV2_*` lines are expected). VIEW these PNGs yourself and give one plain line each: `CLOSE_wrist_top`, `CLOSE_wrist_iso_rear_out`, `CLOSE_wrist_iso_out`, `CLOSE_wrist_iso_front`, `PART_CV3_lid_a`. Say for each: does the lid pass through metal, the motor or another cover; is the lid's key block inside the slot at the end of the outboard wall; how much of the black motor is still visible from above and where; is the cable bay beside it open (it must be).
6. FINAL PUSH.

## SUMMARY.txt
`md5sum soap_wristlid.py soap_wrist.py soap_forearm.py ../../v2_arm_r14/arm_v2b.py`; rc and seconds of every step; then VERBATIM, full length, from the lid log: `TAPS used`, `script soap_wristlid.py md5`, the `arm` line, `LID numbers`, `SOLID `, `SOLIDTOL `, `mirrored`, `MINWALL `, `STACKTOL `, `plate screws`, every `NOTE`, every `  input`, every `  own`, `row own link`, `neighbour exact`, `  screw `, `row driver access`, both `slide-off` lines, every `COVERAGE`, every `sweep1`, every `  row fork side`, `row fork side vs lid`, every `  row cable`, `row cables`, `PRINT:`, `VERDICT lid`, `all_true_lid`, `pass_own_only` (if `SW=0`), every line with `Traceback`. From the wrist log: the four `SOLID ` lines and `pass_own_only`.

## Expected (hand numbers, numpy on point clouds; nothing was run)
- `SOLID CV3_lid`: 1 valid solid, about 5 000 mm3 (about 6.5 g PETG), bbox x 469.35 .. 552.6, y 4.5 .. 50.0, z 293.7 .. 335.8.
- `STACKTOL`: nominal thread 4.75, tip 0.65 past the wall's inner face; worst thread 4.52 (need 4.5), worst tip 1.42 (limit 1.5).
- `row own link`: pitch motor about 1.7, its shoulder-screw heads about 2.7 (need 1.2); the outboard forearm half is the declared seat (0.1 .. 0.6). `neighbour exact`: every value 0.0.
- `row driver access`: outboard fork-leg cover about 2.6 (need 0.5).
- `row fork side`: fork metal 2.4 (front edge of the lid against the cross-plate) and outboard fork-leg cover 2.3 (key top at pitch +87), need 2. These two are the tight ones.
- `row cables`: pitch motor lead (loop J4b) about 4.8 at pitch +30, need 3.
- `COVERAGE from above`: pitch motor between the walls 0 -> about 70 %; the whole opening between the walls 1 -> about 35 %; its cable-bay half stays about 1 % (open by design); fork metal unchanged (45 %).
- `SOLIDTOL`: unknown.

## FINAL MESSAGE (its own turn, plain visible text, under 1500 characters; it is the only text that reaches us)
It must ITSELF hold: the last `PUSH_RESULTS ...` line verbatim; `MANIFEST ok` or the mismatches; `TOKEN set / MISSING`; rc and seconds per step; the `SOLID CV3_lid` and `SOLIDTOL` lines; the `all_true_lid` line verbatim; `row fork side vs lid`, `row cables`, `row own link` shortened to name, min, verdict; the `STACKTOL` worst thread and worst tip; the `COVERAGE` lines for the motor between the walls and for the whole opening; every `NOTE` in a few words; PNG count and the picture notes; any patch or switch in one line. Call nothing ready.
