# JOB v2_arm_soapcovers73: cover concept E4 (E3 + new body-side shoulder slice in two variants + fixes): two builds, 20 + 16 pictures. PICTURES ONLY

**Owner:** the arm covers concept worker (12-17). Not launched by the author: main launches. ONE session, one CAD process at a time.
**Time:** guessed **12 min** (job 72: build 31 s, pictures about 2 min, plus setup; this job runs build + pictures twice). Hard stop **40 min**. No sweep, no cable table, no gate.

NOTHING in this bundle has run on a CAD kernel: `py_compile`, a dry run against a stand-in arm file (every CadQuery call faked), and a numpy model of the six bodies (same numbers, rounds left out) checked for bodies of different links running into each other. Same scripts as job 72 (which ran clean) with new shapes and one more camera.
The two variants differ ONLY in the body-side shoulder slice: `SHOULDER=a` one eccentric round drum, `SHOULDER=b` a fairing (front circle, tangent lines, rear lobe on the hump's own arc). Everything else is identical.
Notes for the reader of the pictures: `cad/v2_arm/arm_covers/out/concept73_notes.md`.

INPUT FILES (md5 first 8): `concept73.py` **SEE MANIFEST**, `views73.py` **SEE MANIFEST** (new); `arm_v2b.py` **381cbe6d** (current repo file, same as jobs 70 / 71 / 72), the two loop STEPs, the tray STEP and `big/gv2_closed.step.gz` exactly as job 72; `cad/v2_arm_r14/diag/j2_hump_1217/envelope.json` **04def4fd** (the arm owner's final cable hump keep-out; the scripts do NOT read it, the numbers are typed into concept73.py; it is carried so the run has the file the shapes were sized from).

## SETUP: numbered, each step LOGGED (as jobs 70 / 71 / 72)
R = `mobile_manipulator/`, J = `$R/cloud_jobs/v2_arm_soapcovers73`, W = `$R/cad/v2_arm/arm_covers`, O = `$J/out_E4a` and `$J/out_E4b`.
`inputs/run73.sh` does every step itself and writes one line per step to `$J/out_setup/setup.log`:
0. Toolchain as `handoff/CLOUD_JOBS.md` (cadquery with vtk, numpy, xvfb).
1. `SETUP 1 python <versions>`.
2. Manifest BEFORE copying. Log `SETUP 2 manifest ok lines 9`. On a mismatch the script stops with exit 2: send the list.
3. `cp -R $J/inputs/cad/. $R/cad/`. Log `SETUP 3 copied cad files 7`.
4. Log `SETUP 4 checkout md5 concept73.py <m> views73.py <m> arm_v2b.py 381cbe6d envelope.json 04def4fd` (the first two as in MANIFEST.txt). If any differs: stop.
5. Gripper STEP unpacked. Log `SETUP 5 gripper step md5 b7ec89ef bytes 27290570`.
6. `SETUP 6 out folders clean`.
Six `SETUP` lines must be in the log before the first build.

## Run
`bash $J/inputs/run73.sh`. For C in E4a, E4b (in that order; **one failing does not stop the other**): build (`SHOULDER=a|b python3 -u concept73.py`, rc 0 = all six bodies; rc 3 = one failed, the rest are still pictured), then pictures (`xvfb-run -a python3 -u views73.py $W/out/concept73/$C $O/views`, 20 PNG for E4a, 16 for E4b; rc 3 = fewer), `SUMMARY.txt`, push.

## Rules (as jobs 70 / 71 / 72)
- Fix CRASHES freely; do not change a dimension; `arm_v2b.py`: no patch. Every `diff -u` goes to `$O/logs/patches.diff`.
- `NOTE FILLET SMALLER / FILLET FALLBACK / BOOLEAN FALLBACK / BLEND ...` lines are RESULTS: report each. Likely: the fork top edge round (job 72 took 5 instead of 8), the deck's underside round, the 1.8 rounds on the upper-arm panels. In E4b, `BLEND FALLBACK` / `BLEND REJECTED fairing into the turret` only means the crease between fairing and turret stays sharp: say so. `BOOLEAN FALLBACK slot for the upper arm` would leave the turret collar through the upper arm: say so loudly. `BOOLEAN FALLBACK raised face` leaves the slice's arm side flat at y -50 (pictures still valid). `BOOLEAN FALLBACK cable-arm slot` only means the slot in the forearm's round end is not drawn.
- `BUILD FAILED <body>`, `STEP FAILED <group>`: report; the rest still counts. Do not set `ARM73` or `PARK`.

## Outputs
- `out_E4a/`, `out_E4b/`: `step/` (`E1_turret_shoulder`, `E2_upper_arm`, `E3_forearm`, `E4_wrist_fork`, `E5_wrist_head`, `E6_gripper_collar`), `concept73.json`, `logs/`, `SUMMARY.txt`, `views/`.
  - E4a `views/`: the 19 names of job 72 plus `CLOSE_shoulder_iso_in_high` (20).
  - E4b `views/`: the same minus `CLOSE_elbow_iso_out`, `CLOSE_wrist_iso_out`, `CLOSE_wrist_iso_in`, `CLOSE_gripper_iso_out` (16; identical to E4a there).
- `out_setup/`: `setup.log`, `run.log`.

## Expected (hand numbers)
- `arm 381cbe6d`, `script concept73.py md5 <MANIFEST> CONCEPT E4a SHOULDER a` (then `E4b SHOULDER b`), six `BUILD ok` each.
- `SHOULDER drum (variant a): centre x -42.29 z 173.53 ... radius 120.28 + margin 3.0 = 123.3` in both logs.
- `SHOULDER a: round drum r 123.3 ... top z 296.8, rear x -165.6, front x 81.0, bottom cut at z 56.1`; `SHOULDER b: fairing ... top z 292.8, rear x -131.0, bottom cut at z 56.1`.
- `park pose drawn: shoulder 186, elbow -167, wrist pitch 85`.
- Boxes (x, y, z): `E1` a: x -165.6..120, y -120..120, z 54.2..296.8; b: x -131..120, y -120..120, z 54.2..292.8. `E2` x -62..330, y -48..28.2, z 96.2..228.2; `E3` x 184..553.5, y -74..61.5, z 96.2..344.2; `E4` x 462..625.6, y -81..75, z 243..339.2; `E5` x 563.5..680, y -31.5..31.5, z 229.5..356; `E6` x 681.5..733, y -69..69, z 222.4..360.4.
- Skin mass about 1.6 kg each by hand (job 72 measured 1606 g).

## Pictures: VIEW every one yourself, one plain line each
For each review point say fixed / partly / not, per variant where it is a shoulder point:
1. `CLOSE_shoulder_iso_in`, `CLOSE_shoulder_iso_in_high`, `CLOSE_shoulder_iso_rear`, `ALL_home_iso_rear`: a: does the body-side slice read as ONE round drum (no facets, no flat chamfer)? b: does it read as one smooth teardrop (front circle, straight flanks, round rear lobe) running into the turret? Is there a concave blend where it enters the turret (see the BLEND line)?
2. Same pictures: the narrow groove on the slice's arm side (the outer ring of that face is 1.6 lower than the inner disc): visible? clean?
3. `CLOSE_shoulder_iso_rear`, `_xray`: the black stub (spring post head) in the slot between upper arm and shoulder, and the grey strip / dark dots on the upper arm's body side: gone? (a small round blister now covers the stub)
4. `POSE_reach_iso_out`: the dark dot on the upper arm's outer face near the shoulder: gone?
5. Wrist close-ups (E4a only): the dark gap between the fork and the forearm's round end, above and below the fork's bridge: how big now? The fork's top: does it read as one level with rounded edges, not a plate on top?
6. `CLOSE_gripper_iso_out` (E4a): the thin grey rod by the gripper is the gripper model's own camera lead (expected, not a cover miss). The step from the head up to the gripper cone (expected to remain, about 20 mm).
7. `POSE_park_iso_out` (both): any white body through another, especially the wrist fork and the forearm against the shoulder slice (expected: clear; the numpy check gives 2.4 mm or more there in a, more in b).
Plus: any other white body through another at home, reach, shoulder up; anything else bare, from the `_xray` pictures.

## FINAL MESSAGE (its own turn, plain text, under 2000 characters)
The six `SETUP` lines shortened; per variant: build rc / seconds, views rc / seconds; the two `CONCEPT E4x:` lines; every `NOTE`, `BLEND` and `BUILD FAILED`; any body not `solids 1 valid True`; PNG count; any `STEP FAILED`; the seven picture verdicts and the extra line; the last `PUSH_RESULTS` line; any patch. Call nothing ready.
