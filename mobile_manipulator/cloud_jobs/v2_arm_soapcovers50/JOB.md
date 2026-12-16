# JOB v2_arm_soapcovers50: FINAL EXPORT of all five arm cover sets (STEP + STL + pictures), arm 96658724, pushed to the private results repo. About 45 min.

**Owner:** the arm covers session. Not launched by the author: main launches. No gate is decided here: every script already passed its full check on this arm file (jobs 40 / 47 / 48 / 49). This job only BUILDS the parts with the frozen scripts, exports them, makes pictures and pushes the files.

Setup as `cloud_jobs/v2_arm_soapcovers47/JOB.md` Step 0 (and jobs 31 / 26 / 25 / 24 / 21 / 11 / 7 / 4), differences here.

## Rules
- R = `mobile_manipulator/`, J = `$R/cloud_jobs/v2_arm_soapcovers50`, W = `$R/cad/v2_arm/arm_covers`, O = `$J/out` (this folder is what gets pushed).
- Step 0: setup with `$J/inputs` (+ `big/gv2_closed.step.gz`, md5 77984c8b, to `cad/v2_arm/gripper_v2/out/gv2_closed.step`); verify `$J/MANIFEST.txt` (print `MANIFEST ok` or every mismatch); `rm -rf $W/out/soap; mkdir -p $W/out/soap $O/logs`; PYTHONPATH as in job 24's rerun. Check `[ -n "$MM_RESULTS_TOKEN" ] && echo TOKEN set || echo TOKEN MISSING` (never print the token). If it is missing, still do every step: the push then fails and you say so.
- The five cover scripts and `arm_v2b.py` are FROZEN: do NOT edit them at all, not even for a crash. If one crashes before writing its STEPs, report the traceback and go on with the others. `export50.py` and `views50.py` are new and have NEVER run: fix crashes in those two freely (they build no cover and gate nothing); put the `diff -u` in `$O/logs/patches.diff`.
- One CAD process at a time, in the order below. Each command: output to `$O/logs/<name>.log`, then `echo "rc $?" >>` the same log.
- Do NOT set RENDER_ONLY, SPRING2_KIT, WRIST_NB, FRONT_LIP, NOTCH_ROUND, W5, SWEEPS. NEVER `W5=1`.
- The render package is not needed: `export CQW=/nonexistent`. `renders skipped` lines and the ONE `ModuleNotFoundError: No module named 'cqw'` traceback (rc 1) at the end of the forearm run are expected.
- Hard stop 80 min wall time: kill what runs, do Step 4 with what exists, push, report which step was cut.

## Steps (all in `cd $W`)
- Step 1, build (about 25 min). Own-check runs only: they write the same STEPs as the full runs; the pose sweeps already passed.
  1. `T14=1 xvfb-run -a python3 -u soap_forearm.py > $O/logs/soap_forearm.log 2>&1` (full run, it has no short mode; ~7 min; writes CV3_in / CV3_out)
  2. `CHEEK=1 OWNONLY=1 python3 -u soap_shoulder.py > $O/logs/soap_shoulder_own.log 2>&1` (~6 min; CV1_hub / CV1_front / CV1_rear / CV1_cheek. `hub_worst_float_band_ge_1p2` False and CV2 inputs MISSING are expected here: the band is not built yet)
  3. `OWNONLY=1 python3 -u soap_upperarm.py > $O/logs/soap_upperarm_own.log 2>&1` (~3 min; CV2_in / CV2_out)
  4. `CHECK=0 RENDER=0 python3 -u soap_knuckle.py > $O/logs/soap_knuckle.log 2>&1` (~1 min; CV2_knuckle. If this mode crashes, run it plain with `xvfb-run -a`, ~12 min)
  5. `OWNONLY=1 xvfb-run -a python3 -u soap_wrist.py > $O/logs/soap_wrist_own.log 2>&1` (~7 min; CV5_L / CV5_R / CV4_out / CV4_in / CV4_top)
  Then `ls -la $W/out/soap/*.step` into `$O/logs/steps_ls.log`; all 14 names of Step 2 must be there. Copy every `$W/out/soap/*.json` to `$O/json/`.
- Step 2, export (about 4 min): `python3 -u $J/inputs/export50.py $W/out/soap $O > $O/logs/export50.log 2>&1`. Writes `$O/step/<part>.step` (14), `$O/stl/<part>.stl` (left arm), `$O/stl_R/<part>_R.stl` (mirrored, right arm), `$O/export50.json`. The last line is `EXPORT50 ... export_ok True/False`. `vol_matches_gated_run False` on any part is a FINDING (the exported part is not the part that passed its gates): report the PART line, change nothing.
- Step 3, FIRST PUSH (so the files are safe before the pictures): write `$O/SUMMARY.txt` = `md5sum` of the five cover scripts and `arm_v2b.py` as run, every `PART` line and the `EXPORT50` line, rc of every step; then `bash $R/handoff/push_results.sh v2_arm_soapcovers50 $O`. Copy its `PUSH_RESULTS ...` line.
- Step 4, pictures (about 10 min): `xvfb-run -a python3 -u views50.py $W/out/soap $O/views > $O/logs/views50.log 2>&1`. Plain VTK (comes with cadquery; `pip install vtk` if the import fails). Writes about 120 PNG (`ALL_home_*`, `ALL_park_*`, `ALL_reach_*`, `ALL_wristbent_*`, `CLOSE_<group>_*`, `PART_<name>_a..d`) and two meshes `covers_home.stl`, `arm_home.stl`. Each block prints `STEP ok <name>` or `STEP FAILED <name>`: fix crashes and re-run. If a PNG is all white or all black, the camera or the off-screen window is wrong: fix it (for example drop `SetOffScreenRendering` under xvfb, or use EGL / OSMesa) and say what you changed. VIEW these six and give one line each (what is seen; anything cut through, ragged, missing or bare): `ALL_home_iso_front`, `ALL_home_iso_out`, `ALL_park_iso_front`, `CLOSE_wrist_iso_front`, `CLOSE_wrist_top`, `CLOSE_shoulder_iso_rear`.
- Step 5, FINAL PUSH: append the views rc and PNG count to `$O/SUMMARY.txt`; `du -sh $O; find $O -type f -size +95M` (gzip any such file, there should be none); `bash $R/handoff/push_results.sh v2_arm_soapcovers50 $O` again (it replaces the branch with the full folder). Copy its `PUSH_RESULTS ...` line.

## Expected
- 14 parts, each 1 valid solid. Volumes (mm3) of the gated runs: CV2_in 22902.7, CV2_out 19905.5, CV5_L 12074.0, CV5_R 11379.2, CV4_out 5313.4, CV4_in 7853.2, CV4_top 3124.8 (export50.py checks these within 1 mm3). Job 40 gave about: CV1_hub 32297.8, CV1_front 13625.7; the others are reported only. Whole set about 327 g PETG for one arm.
- `arm` md5 line of every script must say 96658724.
- Forearm verdict: not True only `cables_ge_3`, `cables_no_skin_crossing`, `rise_leads_ge_3` (owner-accepted). Own-only verdicts: `pass_own_only True` for band and wrist; shoulder as said in Step 1.2.

## FINAL MESSAGE (its own turn, plain visible text, under 1300 characters; it is the only text that reaches us)
It must ITSELF hold: both `PUSH_RESULTS ...` lines verbatim; the `EXPORT50` line verbatim; `MANIFEST ok` or the mismatches; `TOKEN set / MISSING`; rc per step (1.1 .. 1.5, 2, 4); any part that is MISSING, not 1 valid solid, or `vol_matches_gated_run False`; PNG count and the six one-line picture notes (shortened if needed); any edit you made to export50.py / views50.py in one line. Everything else is in the pushed folder. Call nothing ready.
