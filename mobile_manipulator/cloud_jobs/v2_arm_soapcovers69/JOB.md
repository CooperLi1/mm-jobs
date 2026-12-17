# JOB v2_arm_soapcovers69: cover concept D (sleeves grown over the motors) next to concept B: builds, twelve pictures each, then clearance / cable / exposure tables for D

**Owner:** the arm covers concept worker (12-17). Not launched by the author: main launches. ONE session, one CAD process at a time (2-core runner).
**Time:** guessed **35 min** (setup 3; builds B + D 1; pictures 2 x about 4; tables about 15 to 20). Hard stop **90 min**. The tables run LAST on their own limit (`SWEEP_MIN`, default 50 minutes, rc 124 = stopped): the pictures of both concepts are written and pushed before the tables start.

NOTHING in this bundle has run (no CAD kernel on the Mac: `py_compile` and a run against a stub; the cable distances were checked with numpy on hand-made samples of the same skins). These are PICTURES for the user to choose a direction, plus first numbers. User on concept B: "can u not cover more with the sleeves? the motors are still fully exposed".

What is built (all new files; `concept68.py` and every other cover script are untouched):
- `CONCEPT=B`: exactly job 68's B (10 parts, 15 screws), built again by `concept69.py` so both concepts get the same twelve cameras.
- `CONCEPT=D`: B with three sleeves grown over their motors as plain rounded extensions of the same parts (10 parts, 16 screws, no new taps):
  the upper-arm sleeve closes in a full-round nose over the elbow motor and its front plug; the forearm sleeve's outer half gets a round-nosed cheek over the wrist-pitch motor neck; the wrist-head sleeve runs back as a round collar about the yaw motor (it turns with the head, about the motor's own axis; `YAWCOLLAR=0` leaves it off). D also cuts the upper-arm and forearm sleeves back where job 68's shapes went through cables.
Notes for the reader of the pictures: `cad/v2_arm/arm_covers/out/concept69_notes.md`.

INPUT FILES (md5 first 8; all are the repo files as of 12-17):
- `cad/v2_arm_r14/arm_v2b.py` **bac90633** (bac9063352e537f0a5e4ca9fb16add4b, as jobs 67 / 68). Each build prints `arm bac90633`.
- `cad/v2_arm_r14/cable_fast.py` **81d9eae2** (the cable runs; newer than the 242d1f09 of earlier jobs: the lead bundle at the elbow was moved by the arm owner on 12-17) and `cad/v2_arm_r14/diag/loops/*.npz` (11 loop files; AB2 and J3 dated 12-17 with 15 poses). Only `sweep69.py` reads them.
- `out_loops/LD_L.step`, `LT_L.step`, `loops_fbfa5453/LT_L.step`, `big/gv2_closed.step.gz`, `ref_today/*.step` (14): the same files as job 68.

## SETUP: numbered, each step LOGGED
R = `mobile_manipulator/`, J = `$R/cloud_jobs/v2_arm_soapcovers69`, W = `$R/cad/v2_arm/arm_covers`, O = `$J/out_<CONCEPT>` (`out_B`, `out_D`).
`inputs/run69.sh` does every step below itself and writes one line per step to `$J/out_setup/setup.log` (copied into each `out_<CONCEPT>/logs/`). Do the toolchain first, then run it:
0. Toolchain as `handoff/CLOUD_JOBS.md` (cadquery with vtk, numpy, **scipy**, xvfb).
1. `SETUP 1 python <cadquery, vtk, numpy, scipy versions>`. If scipy is missing: `pip install scipy`, run again (only the tables need it; the builds and pictures do not).
2. Manifest BEFORE copying: `cd $J && while read m s p; do [ "$(md5sum inputs/$p | cut -c1-8)" = "$m" ] || echo MISMATCH $p; done < MANIFEST.txt`. Log `SETUP 2 manifest ok lines 35`. On a mismatch the script stops with exit 2: send the list.
3. `cp -R $J/inputs/cad/. $R/cad/`. Log `SETUP 3 copied cad files 19`.
4. Prove the copy: log `SETUP 4 checkout md5 concept69.py 1b184fee views69.py 1d95d83e sweep69.py 8f766b5f arm_v2b.py bac90633 cable_fast.py 81d9eae2`. If any differs: stop.
5. Gripper STEP (the arm file reads it while loading): `gunzip -c $J/inputs/big/gv2_closed.step.gz > $R/cad/v2_arm/gripper_v2/out/gv2_closed.step`. Log `SETUP 5 gripper step md5 b7ec89ef bytes 27290570`.
6. Today's cover STEPs for the cameras: `SETUP 6 reference steps 14`. They are NEVER drawn; they only place the six job 68 cameras where today's pictures had them.
7. Cable loop shapes: `SETUP 7 cable loops 11 npz, md5 of all <8 hex>` (the 11 files' own md5s are in `MANIFEST.txt`).
8. `SETUP 8 out folders clean` (`$W/out/concept69` removed and made new).
Eight `SETUP` lines must be in the log before the first build.

## Run
`bash $J/inputs/run69.sh`. Switches: `CONCEPTS="D"` (one concept), `SWEEP=0` (no tables), `SWEEP_MIN=50`. In `cd $W`, ONE CAD process at a time, in this order:
1. Builds, B then D: `CONCEPT=<X> python3 -u concept69.py > $O/logs/concept69_<X>.log 2>&1` (rc 0 = every part exported; rc 3 = a part failed: the others are still exported and pictured). STEPs to `$O/step/`, `concept69.json` to `$O/`.
2. Pictures, B then D: `xvfb-run -a python3 -u views69.py $W/out/concept69/<X> $O/views $J/inputs/ref_today > $O/logs/views69_<X>.log 2>&1` (12 PNG; rc 3 = fewer). Then `$O/SUMMARY.txt` and `bash $R/handoff/push_results.sh v2_arm_soapcovers69<X> $O` if that script and its token are there (else the runner's own upload of `out_B`, `out_D`, `out_setup`).
3. LAST, tables for D only: `timeout 50m python3 -u sweep69.py $W/out/concept69/D $W/out/concept69/B > $J/out_D/logs/sweep69_D.log 2>&1`; `sweep69.json` to `out_D/`; `out_D/SUMMARY.txt` written again with the table lines; `out_D` pushed again.
A concept or a step that fails does NOT stop the next one. A FAIL in a table is a RESULT.

## Rules
- Patches: `concept69.py` (the D parts), `views69.py` (the six new cameras) and `sweep69.py` are new and never ran: fix CRASHES freely (a Python exception, a kernel failure outside the script's own try / except). Do not change a dimension to make something pass or look better: report it instead. `arm_v2b.py`, `cable_fast.py`: no patch. Every `diff -u` goes to `$O/logs/patches.diff` and is named in the final message.
- CONCEPT=B must come out as in job 68 (same part boxes and masses as `cloud_jobs/v2_arm_soapcovers68/cloud_out/out_B/SUMMARY.txt`). If it does not: say so, it means the copy changed B.
- A line `NOTE FILLET FALLBACK ...` or `NOTE BOOLEAN FALLBACK ...` is a RESULT (the script kept the plain shape there): report the line.
- `BUILD FAILED <part>`: report the traceback's last 5 lines; the other parts and the pictures still count.
- `CAMERA FALLBACK` in a views log = a reference STEP did not load: report it. `STEP FAILED <group>` in a views log: report it; the other groups still count.
- `SWEEP step FAILED: <table>`: report the traceback's last 5 lines; the other tables still count. If table 2 alone would pass the time limit, run it again with `SWEEP_STEP=5` and say so.
- `TRAYCTX=0` only if the grey tray body crashes the pictures twice. `YAWCOLLAR=0` is NOT for the runner: report the collar's numbers, main decides.
- Do not set `ARM69` / `ARM68`.

## Outputs
- `out_B/`, `out_D/`: `step/` (`K1_in`, `K1_out` shoulder shell; `K2_in`, `K2_out` upper-arm sleeve; `K3_in`, `K3_out` forearm sleeve; `K5_L`, `K5_R` wrist head; `KD_elbow`, `KD_wrist` round caps), `concept69.json`, `logs/`, `SUMMARY.txt`, `views/` with exactly:
  `ALL_home_iso_front`, `ALL_home_iso_out`, `CLOSE_wrist_iso_out`, `CLOSE_wrist_top`, `CLOSE_shoulder_iso_out`, `CLOSE_shoulder_iso_rear` (the six cameras of job 68, unchanged), and
  `CLOSE_elbow_iso_out`, `CLOSE_elbow_iso_in`, `CLOSE_elbow_folded` (shoulder 30, elbow -150, wrist pitch 30: the firmware forbids elbow under -140 with wrist pitch under 30), `CLOSE_wrist_iso_in`, `CLOSE_wrist_pitch_up` (+85), `CLOSE_wrist_pitch_down` (-88).
  Covers white, arm grey, motors black, cover screw heads dark. The fixed tray under the shoulder is ONE grey context body in every picture (its owner's 12-17 description; the red tray STEP of job 68's whole-arm pictures is no longer drawn).
- `out_D/logs/sweep69_D.log`, `out_D/sweep69.json`: five tables:
  1 each cover against the bodies of its own link (common volume must be 0);
  2 the three grown sleeves against every body and cover of the neighbouring links over the joint between them at 2.5 deg steps incl. limits and 1 deg overshoot (wrist pitch to +90): minimum and pose per pair, EXACT distance and common volume at the worst pose, need 2.0, `PASS` / `FAIL` per pair and a verdict line;
  3 cover against cover at wrist pitch +90, yaw -90 / 0 / 90: common volume, need 0;
  4 every cover against every cable, need 3.0;
  5 share of each motor's side surface open to view, for D, for B and with no covers, at five poses.
- `out_setup/`: `setup.log`, `run.log`.

## Expected (hand numbers; nothing was run)
- Every build prints `arm bac90633`, `script concept69.py md5 1b184fee`.
- `CONCEPT B: 10 printed parts (today 14), 15 screws (today 28): 13 into existing taps`; `CONCEPT D: 10 printed parts (today 14), 16 screws (today 28): 14 into existing taps`.
- Each `PART` line: solids 1, valid True. D boxes (x, y, z): `K2_in` x 76..328.1, y -44..-7.05, z 112.1..212.3; `K2_out` x 76..328.1, y -7.05..29.9 (a 0.5 nick of the lead slot crosses the split); `K3_in` x 222..464, y -53..0, z 242.5..342; `K3_out` x 222..552, y 0..53; `K5_L` / `K5_R` x 563.5..677, |y| to 31.5, z 244..323.5. `K1_*`, `KD_*` as B.
- `fallbacks / notes: 0` is hoped. Most likely fallbacks in D: the two cutter-edge rounds on the upper arm (knee R 10, opening corners R 8), the cheek rim rounds (R 4 / R 3), the notch corner rounds.
- Tables, by hand: table 2 nose against the forearm: nothing under about 20 (the forearm has nothing inside r 86 of the elbow axis between its side plates); cheek against the fork's cross plate about 3.0, against its outer leg 9.6; collar against the yaw motor can about 2.2 and against the fork's cross plate about 2.15 (thin: a screw head there turns it into a FAIL). Table 4: `K2_*` >= 3.8, `K3_*` >= 3.4, `K5_*` and `KD_*` clear; **`K1_in` is expected to FAIL** (the shoulder cable loop crosses the shell's body-side lobe: known, not fixed in D, see the notes).

## Pictures: VIEW these yourself, one plain line each per concept
- `ALL_home_*`: every cover on its link, nothing floating, nothing through metal that shows? D against B: do the nose at the elbow and the cheek at the wrist read as part of their sleeves?
- `CLOSE_elbow_iso_out`, `CLOSE_elbow_iso_in`: D: is the black elbow motor gone from view under the round nose? Does the nose run out of the sleeve's top and bottom skins without a step? Is the lead hole at the tip clean? The upper-arm sleeve's outer face ends early with a slanted lower corner, and its body-side face has one slanted opening: do they look deliberate or broken? B: how much motor shows.
- `CLOSE_elbow_folded`: does the forearm fold over the nose without touching (the nose passes between the forearm's two side plates)?
- `CLOSE_wrist_iso_out`, `CLOSE_wrist_iso_in`, `CLOSE_wrist_top`: D: is the motor neck between forearm and fork leg hidden by the round cheek? Is the yaw motor hidden by the collar except its top ring? How much of the wrist-pitch motor still shows from above? Does the head sleeve's step down to the collar look acceptable?
- `CLOSE_wrist_pitch_up`, `CLOSE_wrist_pitch_down`: does the fork clear the cheek and the sleeve end; anything through anything?
- `CLOSE_shoulder_*`: as job 68 (unchanged shell); the tray is grey.

## FINAL MESSAGE (its own turn, plain text, under 1800 characters)
The eight `SETUP` lines shortened to number + value; per concept: build rc / seconds, views rc / seconds, the `CONCEPT <X>: n printed parts ...` line, the mass line, every `NOTE` and `BUILD FAILED` line, any part that is not `solids 1 valid True`, PNG count, any `CAMERA FALLBACK` / `STEP FAILED`, the picture lines above; whether B matches job 68; for D the sweep rc / seconds, the four verdict lines, every `FAIL` row of tables 1 to 4 (pair, distance, pose, common volume), and table 5's `home` rows; the last `PUSH_RESULTS` line per concept (or where the folders went); any patch, one line each. Call nothing ready.
