# JOB v2_arm_soapcovers72: cover concept E3 (E2 refined): one build, nineteen pictures. PICTURES ONLY

**Owner:** the arm covers concept worker (12-17). Not launched by the author: main launches. ONE session, one CAD process at a time.
**Time:** guessed **12 min** (job 71: build 23 s, pictures about 2 min, plus setup). Hard stop **40 min**. No sweep, no cable table, no gate.

NOTHING in this bundle has run on a CAD kernel: `py_compile`, a run against a stub, and a numpy check of the six bodies as plain prisms. Same scripts as job 71 (which ran clean) with new shapes and three more cameras.
KNOWN before the run (see the notes): the egg-shaped shoulder slice drawn round the arm owner's new cable hump is hit by the forearm and wrist when the arm folds back over the shoulder, so `POSE_park_iso_out` WILL show white bodies through each other at the shoulder. That is a finding about the hump's keep-out, not a build error.
Notes for the reader of the pictures: `cad/v2_arm/arm_covers/out/concept72_notes.md`.

INPUT FILES (md5 first 8): `concept72.py` **fc07db18**, `views72.py` **4f421383** (new); `arm_v2b.py` **381cbe6d** (current repo file, same as jobs 70 / 71), the two loop STEPs, the tray STEP and `big/gv2_closed.step.gz` exactly as job 71. The two cable envelope files the shapes were sized from (`cad/v2_arm_r14/diag/j2_hump_1217/envelope.json`, `diag/wrist_pivot_1217/envelope.json`) are NOT read by the scripts and are not in the bundle.

## SETUP: numbered, each step LOGGED (as jobs 70 / 71)
R = `mobile_manipulator/`, J = `$R/cloud_jobs/v2_arm_soapcovers72`, W = `$R/cad/v2_arm/arm_covers`, O = `$J/out_E3`.
`inputs/run72.sh` does every step itself and writes one line per step to `$J/out_setup/setup.log`:
0. Toolchain as `handoff/CLOUD_JOBS.md` (cadquery with vtk, numpy, xvfb).
1. `SETUP 1 python <versions>`.
2. Manifest BEFORE copying. Log `SETUP 2 manifest ok lines 8`. On a mismatch the script stops with exit 2: send the list.
3. `cp -R $J/inputs/cad/. $R/cad/`. Log `SETUP 3 copied cad files 6`.
4. Log `SETUP 4 checkout md5 concept72.py fc07db18 views72.py 4f421383 arm_v2b.py 381cbe6d`. If any differs: stop.
5. Gripper STEP unpacked. Log `SETUP 5 gripper step md5 b7ec89ef bytes 27290570`.
6. `SETUP 6 out folders clean`.
Six `SETUP` lines must be in the log before the build.

## Run
`bash $J/inputs/run72.sh`: build (`python3 -u concept72.py`, rc 0 = all six bodies; rc 3 = one failed, the rest are still pictured), then pictures (`xvfb-run -a python3 -u views72.py $W/out/concept72/E3 $O/views`, 19 PNG; rc 3 = fewer), `SUMMARY.txt`, push.

## Rules (as jobs 70 / 71)
- Fix CRASHES freely; do not change a dimension; `arm_v2b.py`: no patch. Every `diff -u` goes to `$O/logs/patches.diff`.
- `NOTE FILLET SMALLER / FILLET FALLBACK / BOOLEAN FALLBACK` lines are RESULTS: report each. Likely: the round on the fork's T-shaped top edge, the 1.8 rounds on the two upper-arm panels, the egg slab's edge round. `BOOLEAN FALLBACK slot for the upper arm` would leave the turret collar through the upper arm: say so loudly. `BOOLEAN FALLBACK cable-arm slot` only means the slot in the forearm's round end is not drawn.
- `BUILD FAILED <body>`, `STEP FAILED <group>`: report; the rest still counts. Do not set `ARM72`.

## Outputs
- `out_E3/`: `step/` (`E1_turret_shoulder`, `E2_upper_arm`, `E3_forearm`, `E4_wrist_fork`, `E5_wrist_head`, `E6_gripper_collar`), `concept72.json`, `logs/`, `SUMMARY.txt`, `views/` with exactly the 16 names of job 71 plus `CLOSE_shoulder_iso_in`, `POSE_shoulder_up_iso_rear`, `CLOSE_gripper_iso_out`.
- `out_setup/`: `setup.log`, `run.log`.

## Expected (hand numbers)
- `arm 381cbe6d`, `script concept72.py md5 fc07db18 CONCEPT E3`, six `BUILD ok`.
- Boxes (x, y, z): `E1` x -132.4..120, y -120..120, z 54.2..294.2; `E2` x -62..330, y -39.8..28.2, z 96.2..228.2; `E3` x 184..553.5, y -74..61.5, z 96.2..344.2; `E4` x 462..625, y -81..75, z 243..339.2; `E5` x 563.5..680, y -31.5..31.5, z 229.5..356; `E6` x 681.5..733, y -69..69, z 222.4..360.4.
- Skin mass about 1.65 kg by hand (E2 measured 1522 g).

## Pictures: VIEW every one yourself, one plain line each
For each of the seven review points say fixed / partly / not:
1. wrist: are the fork's grey top tabs gone under the full-width deck, both sides?
2. wrist: does the fork read as one body and the head as one body? Are the black blocks above and below the head gone (inside the two ridges)? What step is left between the forearm's fat tube and its neck?
3. `CLOSE_gripper_iso_out`: does the collar read as a cone from the head to the gripper? How big is the step from the head tube up to the cone's rear?
4. `CLOSE_shoulder_iso_rear`: is the grey plate with holes between cove and drum hidden behind the egg?
5. upper arm near the shoulder: which dark stubs / dots are still there, and where (expected: the spring post's head and two or three small heads on the body-side wall inside the hump's radius, one small head on the outer wall)? Elbow cap and fork cheek centre dots: gone?
6. `CLOSE_shoulder_iso_in`, `POSE_shoulder_up_iso_rear`: does the body-side slice read as one egg-shaped body with the motor cap, blended into the turret? Does the upper arm pass it cleanly at shoulder 120?
7. wrist: is the slot in the forearm's round end visible above and below the fork's bridge, and how much?
Plus: `POSE_park_iso_out`: describe what goes through the egg (expected, see above); any other white body through another at home, reach, shoulder up; anything else bare, from the `_xray` pictures.

## FINAL MESSAGE (its own turn, plain text, under 1800 characters)
The six `SETUP` lines shortened; build rc / seconds, views rc / seconds; the two `CONCEPT E3:` lines; every `NOTE` and `BUILD FAILED`; any body not `solids 1 valid True`; PNG count; any `STEP FAILED`; the seven picture verdicts and the extra line; the last `PUSH_RESULTS` line; any patch. Call nothing ready.
