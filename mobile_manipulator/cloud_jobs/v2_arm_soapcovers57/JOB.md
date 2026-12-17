# JOB v2_arm_soapcovers57 = job 56 re-run with one print fix

**Job 56 built the shield (1 valid solid, 18568.6 mm3) and then crashed at soap_shoulder2.py line 169, a print-format bug, before any sweep row ran.** This bundle differs from job 56 only in that line (`str()` round the printed value; no geometry, no gate). Same single session, part S, same steps. Expected: the same SOLID lines as job 56, then the rows `own link`, `yoke side`, `fold`, `cables`, the VIEW lines and a final verdict. Known and expected: soap_forearm.py ends rc 1 at `from cqw import render` after printing its verdict; soap_shoulder_own prints hub_worst_float_band_ge_1p2 False because the band covers are not built yet at that step (as in job 50).

---

# JOB v2_arm_soapcovers57: shoulder shield CV2_knuckle_shield rev 1 (soap_shoulder2.py; arm 96658724; shoulder 43f4fbb2, band 082b700c, strap 39c88bf0, forearm 95f07742): build, all its gates, STEP / STL, pictures

**Owner:** the arm covers session (wrist worker). Not launched by the author: main launches. ONE session, part `S` (2-core runner; guessed 55 min: forearm 9 measured in job 50, shoulder own run 10 measured, band 1, strap 0.5, shield unknown (one small part, point-cloud sweeps over the shoulder pitch and the fold: guessed 15), pictures 6).

`soap_shoulder2.py` has NEVER run (written without a CAD kernel: `ast.parse`, pyflakes, numpy hand checks on the 12-12 arm clouds and the job 50 / 53 cover meshes). It builds ONE replacement part: the upper arm's rear strap (`CV2_knuckle` rev 3, as `soap_knuckle.py` builds it in this session) with a round flange fused to its inboard edge. It edits no other script. Notes: `cad/v2_arm/arm_covers/out/shoulder_shield_notes.md` in the repo.

Setup and rules as `cloud_jobs/v2_arm_soapcovers50/JOB.md` and `cloud_jobs/v2_arm_soapcovers54/JOB.md` (same `big/gv2_closed.step.gz`, md5 77984c8b). Differences here.

## Rules
- R = `mobile_manipulator/`, J = `$R/cloud_jobs/v2_arm_soapcovers57`, W = `$R/cad/v2_arm/arm_covers`, O = `$J/out_S`: this folder is what gets pushed, as `v2_arm_soapcovers57S`.
- Step 0: setup with `$J/inputs` (+ the gripper STEP as in job 54); verify `$J/MANIFEST.txt` (print `MANIFEST ok` or every mismatch); `rm -rf $W/out/soap; mkdir -p $W/out/soap $O/logs $O/json $O/step $O/stl`. `[ -n "$MM_RESULTS_TOKEN" ] && echo TOKEN set || echo TOKEN MISSING` (never print the token).
- ONE CAD process at a time, in the order below. Each command: output to `$O/logs/<name>.log`, then `echo "rc $?" >>` the same log. Full logs are pushed.
- PUSH EARLY: `bash $R/handoff/push_results.sh v2_arm_soapcovers57S $O` after steps 4, 5 and 7.
- Do not set `RSH` or `XF` unless told. Patches: `soap_shoulder2.py` and `viewsshield.py`: CRASH-ONLY (a Python exception or a kernel failure that stops the run); never a dimension, a gate or a threshold. The four frozen scripts: no patch at all. Every `diff -u` goes to `$O/logs/patches.diff` and is named in the final message.
- `export CQW=/nonexistent`. Hard stop 100 min wall time: kill what runs, push what exists, say which step and which row was cut.

## Steps (all in `cd $W`)
1. `T14=1 xvfb-run -a python3 -u soap_forearm.py > $O/logs/soap_forearm.log 2>&1` (CV3_in / CV3_out; the one `No module named 'cqw'` traceback, rc 1, is expected).
2. `CHEEK=1 OWNONLY=1 python3 -u soap_shoulder.py > $O/logs/soap_shoulder_own.log 2>&1` (CV1_hub / CV1_front / CV1_rear / CV1_cheek; `hub_worst_float_band_ge_1p2` False and CV2 inputs MISSING are expected here, as in job 50).
3. `OWNONLY=1 python3 -u soap_upperarm.py > $O/logs/soap_upperarm_own.log 2>&1` (CV2_in / CV2_out).
4. `CHECK=0 RENDER=0 python3 -u soap_knuckle.py > $O/logs/soap_knuckle.log 2>&1` (CV2_knuckle rev 3; if this mode crashes run it plain with `xvfb-run -a`). Push.
5. `xvfb-run -a python3 -u soap_shoulder2.py > $O/logs/soap_shoulder2.log 2>&1`. Exit 0 = every gate true, 2 = a gate false, 3 = not one valid solid. Copy `$W/out/soap/soap_shoulder2.json` to `$O/json/`; `CV2_knuckle_shield.step` and `CV2_shield_flange_only.step` to `$O/step/`; `CV2_knuckle_shield.stl` and `CV2_knuckle_shield_R.stl` to `$O/stl/`. Push.
   `optional, absent` lines for CV4_* / CV5_* are expected (the wrist is not built here). If the run is cut by time in a sweep: `SW=0` gives the build, the own rows and the `VIEW` lines alone.
6. `$O/SUMMARY.txt` (below).
7. `xvfb-run -a python3 -u viewsshield.py $W/out/soap $O/views > $O/logs/viewsshield.log 2>&1` (`views52.py` of job 54 with `CV2_knuckle` replaced by `CV2_knuckle_shield` in its cover table, two lines; `MISSING CV4_* / CV5_*` lines are expected). VIEW these PNGs yourself and give one plain line each: `CLOSE_shoulder_iso_out`, `CLOSE_shoulder_iso_front`, `CLOSE_shoulder_top`, `CLOSE_shoulder_iso_rear_out`, `ALL_home_iso_out`, `ALL_park_iso_out`, `ALL_reach_iso_out`, `PART_CV2_knuckle_shield_a`. Say for each: does the round flange pass through metal, the black motor or another cover (look where it meets the band covers at the front, and at the base cover below it in the park and reach poses); how much black motor is still visible and where (expected: a thin dark slot between the flange and the hub cover's rim, and the open rear of the hub cover); is the flange one piece with the strap.
8. FINAL PUSH.

## SUMMARY.txt
`md5sum soap_shoulder2.py soap_shoulder.py soap_upperarm.py soap_knuckle.py soap_forearm.py ../../v2_arm_r14/arm_v2b.py`; rc and seconds of every step; then VERBATIM, full length, from the shield log: `script soap_shoulder2.py md5`, the `arm` line, `ARM numbers used`, `SHIELD numbers`, every `SOLID `, `SOLIDTOL `, `MINWALL `, every `NOTE`, every `  input`, `HUB ARC`, every `  own`, `row own link`, `neighbour exact`, `slide-off`, every `VIEW`, every `sweep1`, every `  row yoke side`, `row yoke side (`, every `  row fold`, `row fold (`, every `  row cable`, `row cables`, `PRINT:`, `VERDICT shield`, `all_true_shield`, `pass_own_only` (if `SW=0`), every line with `Traceback`.

## Expected (hand numbers, numpy on point clouds; nothing was run)
- `SOLID flange alone`: 1 valid solid, about 8 500 mm3. `SOLID CV2_knuckle_shield`: 1 valid solid, strap + flange - common within 2 mm3, bbox x -74 .. 57.9, y -36.4 .. 23.9 (strap), z 88.2 .. 236.2.
- `HUB ARC`: about -12.7 .. 139.3 deg; edge facing the arm y -42.8.
- `row own link`: band outer half about 1.4 (its top skin's rear edge against the flange's front end), upper-arm bar 1.4 / 1.6 (wall top, round end); need 1.2. `neighbour exact`: every value 0.0.
- `row yoke side`: pitch motor 2.1 (its end face, all angles), base covers about 4.3 (under the axis), hub cover about 6.4; need 2.
- `row fold`: forearm inboard half about 6.3 at full fold (it passes under the flange), inboard fork-leg cover about 10 if built; need 2.
- `row cables`: nothing nearer than about 20; need 3.
- `VIEW ... shoulder pitch 0`: visible about 14 % without, about 1 % with.

## FINAL MESSAGE (its own turn, plain visible text, under 1500 characters; it is the only text that reaches us)
It must ITSELF hold: the last `PUSH_RESULTS ...` line verbatim; `MANIFEST ok` or the mismatches; `TOKEN set / MISSING`; rc and seconds per step; the `SOLID CV2_knuckle_shield` and `SOLIDTOL` lines; the `all_true_shield` line verbatim; `row yoke side (`, `row fold (`, `row cables`, `row own link` shortened to name, min, verdict; the four `VIEW` lines shortened to the two visible percentages; `HUB ARC`; every `NOTE` in a few words; PNG count and the picture notes; any patch in one line. Call nothing ready.
