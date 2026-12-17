# JOB v2_arm_soapcovers71: cover concept E2 (concept E with the 12-17 review fixes): one build, sixteen pictures. PICTURES ONLY

**Owner:** the arm covers concept worker (12-17). Not launched by the author: main launches. ONE session, one CAD process at a time.
**Time:** guessed **12 min** (job 70 took: build 23 s, pictures 95 s, plus setup). Hard stop **40 min**. No sweep, no cable table, no gate.

NOTHING in this bundle has run on a CAD kernel: `py_compile`, a run against a stub, and a numpy check of the six bodies as plain prisms (no body of one link inside another's at home, reach, park, over each joint's whole range, and at 2034 poses the firmware allows). Same scripts as job 70 (which ran clean) with new shapes, one new body and three more cameras.
Notes for the reader of the pictures: `cad/v2_arm/arm_covers/out/concept71_notes.md`.

INPUT FILES (md5 first 8): `concept71.py` **11ed6832**, `views71.py` **f8ce5df9** (new); `arm_v2b.py` **381cbe6d**, the two loop STEPs, the tray STEP and `big/gv2_closed.step.gz` exactly as job 70.

## SETUP: numbered, each step LOGGED (as job 70)
R = `mobile_manipulator/`, J = `$R/cloud_jobs/v2_arm_soapcovers71`, W = `$R/cad/v2_arm/arm_covers`, O = `$J/out_E2`.
`inputs/run71.sh` does every step itself and writes one line per step to `$J/out_setup/setup.log`:
0. Toolchain as `handoff/CLOUD_JOBS.md` (cadquery with vtk, numpy, xvfb).
1. `SETUP 1 python <versions>`.
2. Manifest BEFORE copying. Log `SETUP 2 manifest ok lines 8`. On a mismatch the script stops with exit 2: send the list.
3. `cp -R $J/inputs/cad/. $R/cad/`. Log `SETUP 3 copied cad files 6`.
4. Log `SETUP 4 checkout md5 concept71.py 11ed6832 views71.py f8ce5df9 arm_v2b.py 381cbe6d`. If any differs: stop.
5. Gripper STEP unpacked. Log `SETUP 5 gripper step md5 b7ec89ef bytes 27290570`.
6. `SETUP 6 out folders clean`.
Six `SETUP` lines must be in the log before the build.

## Run
`bash $J/inputs/run71.sh`: build (`python3 -u concept71.py`, rc 0 = all six bodies; rc 3 = one failed, the rest are still pictured), then pictures (`xvfb-run -a python3 -u views71.py $W/out/concept71/E2 $O/views`, 16 PNG; rc 3 = fewer), `SUMMARY.txt`, push.

## Rules (as job 70)
- Fix CRASHES freely; do not change a dimension; `arm_v2b.py`: no patch. Every `diff -u` goes to `$O/logs/patches.diff`.
- `NOTE FILLET SMALLER / FILLET FALLBACK / BOOLEAN FALLBACK` lines are RESULTS: report each. `BOOLEAN FALLBACK slot for the upper arm` would leave the turret collar un-slotted and through the upper arm: say so loudly.
- `BUILD FAILED <body>`, `STEP FAILED <group>`: report; the rest still counts. Do not set `ARM71`.

## Outputs
- `out_E2/`: `step/` (`E1_turret_shoulder`, `E2_upper_arm`, `E3_forearm`, `E4_wrist_fork`, `E5_wrist_head`, `E6_gripper_collar`), `concept71.json`, `logs/`, `SUMMARY.txt`, `views/` with exactly:
  `ALL_home_iso_front`, `ALL_home_iso_out`, `ALL_home_side_out`, `ALL_home_top`, `ALL_home_iso_rear`; the first four also as `_xray`;
  `POSE_reach_iso_out`, `POSE_park_iso_out`; `CLOSE_shoulder_iso_out`, `CLOSE_shoulder_iso_rear`, `CLOSE_elbow_iso_out`, `CLOSE_wrist_iso_out`, `CLOSE_wrist_iso_in`.
- `out_setup/`: `setup.log`, `run.log`.

## Expected (hand numbers)
- `arm 381cbe6d`, `script concept71.py md5 11ed6832 CONCEPT E2`, six `BUILD ok`, `fallbacks / notes: 0` hoped. Most likely notes: the 1.2 round on the upper arm's raised panel, the pedestal corner rounds, the hump rounds.
- Boxes (x, y, z): `E1` +-120, +-120 (y to -104 at the drum), z 54.2..240.2; `E2` x -62..330, y -39..27.5, z 96.2..228.2; `E3` x 184..553.5, y -68..61.5, z 96.2..344.2; `E4` x 462..625, y -74..75, z 243..346; `E5` x 563.5..680, y -31.5..31.5, z 249..346; `E6` x 681.5..733, y -69..69, z 222.4..360.4.
- `DRUM` lines: turret disc d 240 x 22.3; collar d 162 x 27.5; shoulder d 156 x 154; elbow d 132 x 121; wrist pitch d 94 x 149; yaw d 63 x 97; roll d 61 x 53.5; gripper collar d 100 x 51.5.
- Skin mass about 1.6 kg by hand.

## Pictures: VIEW every one yourself, one plain line each
For each of the eight review points say fixed / partly / not, from the pictures:
1. wrist: is the fork's front now white and rounded (not a grey square plate)? Is the grey tab at its top corner gone under the lip? Are the black blocks above and below the roll motor gone (top: under the hump; bottom: the keeper's tie tongue may still hang 16 below the head, it is a printed part its owner shortens)?
2. between head and gripper: is the bracket box gone under the round collar? Anything grey left behind the gripper's base plate?
3. shoulder, body side (`CLOSE_shoulder_iso_rear`, `ALL_home_iso_front`): any dark block beside the drum? Any dark ring between the slices (`CLOSE_shoulder_iso_out`)?
4. front view: the slotted strip along the upper arm, the grey lines along the forearm's top edge: gone?
5. dark dots on the upper arm's outer face: gone under the raised panel? (Any left are the arm's own screw heads: name where.)
6. turret: does the base read as one round body with a cove up to the drum? Are the two flat faces of the slot beside the upper arm acceptable?
7. elbow: does anything still read as dark interior?
8. forearm: does the ear now taper forward instead of hanging as a slab? Does the step from the fat tube to the slim neck behind the fork look deliberate?
Plus: any white body through another at home, reach, park; anything else bare, by place, from the `_xray` pictures.

## FINAL MESSAGE (its own turn, plain text, under 1800 characters)
The six `SETUP` lines shortened; build rc / seconds, views rc / seconds; the two `CONCEPT E2:` lines; every `NOTE` and `BUILD FAILED`; any body not `solids 1 valid True`; PNG count; any `STEP FAILED`; the eight picture verdicts and the extra line; the last `PUSH_RESULTS` line; any patch. Call nothing ready.
