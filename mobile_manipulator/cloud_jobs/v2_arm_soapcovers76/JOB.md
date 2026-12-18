# JOB v2_arm_soapcovers76: cover concept E5 (E4 + colour scheme H, hub cap discs, spring-post recess, wrist keeper rev A, look fixes): two builds, 20 + 16 pictures. PICTURES ONLY

**Owner:** the arm covers concept worker (12-17 night). Not launched by the author: main launches. ONE session, one CAD process at a time. Job numbers 74 / 75 are other jobs.
**Time:** guessed **12 min** (job 73: build 26 s + pictures 122 s per variant, plus setup; E5 adds one junction-blend attempt per build). Every build is capped at 4 min and every picture run at 5 min inside `run76.sh`, so the job ends under **20 min** even if a fillet hangs. No sweep, no cable table, no gate.

NOTHING in this bundle has run on a CAD kernel: `py_compile`, a dry run of `concept74.py` against a stand-in arm file (every CadQuery call faked; both variants rc 0, 8 bodies), and a numpy model of the eight bodies (same numbers) checked for bodies of different links running into each other, for the keeper rev A against the fork, forearm and head, and for the spring-post head against the shoulder piece. `views74.py` = `views73.py` (ran in job 73) with per-body colours, the rev A keeper and the close-up split turned round; it has not been run.
Variant b (`SHOULDER=b`, the default) is built and pictured FIRST, then variant a. They differ only in the body-side shoulder piece and its inboard cap disc.
Notes for the reader of the pictures: `cad/v2_arm/arm_covers/out/concept74_notes.md`.

INPUT FILES (md5 first 8; all in MANIFEST.txt): `concept74.py`, `views74.py` (new); `arm_v2b.py` **381cbe6d** (current repo file, as jobs 70..73); `envelope.json` **cda1f9b5** (the arm owner's hump keep-out with the `local_narrowing` entry; `concept74.py` READS it and prints it); `KP_J5A_L.step` **7ffbc46b** (wrist keeper rev A, left arm; drawn in the pictures instead of the arm file's keeper); the two loop STEPs, the tray STEP and `big/gv2_closed.step.gz` exactly as job 73.

## SETUP: numbered, each step LOGGED (as jobs 70..73)
R = `mobile_manipulator/`, J = `$R/cloud_jobs/v2_arm_soapcovers76`, W = `$R/cad/v2_arm/arm_covers`, O = `$J/out_E5b` and `$J/out_E5a`.
`inputs/run76.sh` does every step itself and writes one line per step to `$J/out_setup/setup.log`:
0. Toolchain as `handoff/CLOUD_JOBS.md` (cadquery with vtk, numpy, xvfb; `timeout` from coreutils).
1. `SETUP 1 python <versions>`.
2. Manifest BEFORE copying. Log `SETUP 2 manifest ok lines 10`. On a mismatch the script stops with exit 2: send the list.
3. `cp -R $J/inputs/cad/. $R/cad/`. Log `SETUP 3 copied cad files 8`.
4. Log `SETUP 4 checkout md5 concept74.py <m> views74.py <m> arm_v2b.py 381cbe6d envelope.json cda1f9b5 KP_J5A_L.step 7ffbc46b` (the first two as in MANIFEST.txt). If any differs from MANIFEST.txt the script stops with exit 4.
5. Gripper STEP unpacked. Log `SETUP 5 gripper step md5 b7ec89ef bytes 27290570`.
6. `SETUP 6 out folders clean`.
Six `SETUP` lines must be in the log before the first build.

## Run
`bash $J/inputs/run76.sh`. For C in E5b, E5a (in that order; **one failing does not stop the other**): build (`SHOULDER=b|a python3 -u concept74.py`, rc 0 = all eight bodies; rc 3 = one failed, the rest are still pictured; rc 124 = the 4 min cap), then pictures (`xvfb-run -a python3 -u views74.py $W/out/concept74/$C $O/views`, 20 PNG for E5b, 16 for E5a; rc 3 = fewer; rc 124 = the 5 min cap), `SUMMARY.txt`, push.

## Rules (as jobs 70..73)
- Fix CRASHES freely; do not change a dimension; `arm_v2b.py`: no patch. Every `diff -u` goes to `$O/logs/patches.diff`.
- `NOTE FILLET SMALLER / FILLET FALLBACK / BOOLEAN FALLBACK / BLEND ...` lines are RESULTS: report each.
  - `FILLET FALLBACK fork side edges ...` would leave the fork block's top edges square (the E4 complaint): say so loudly.
  - `BLEND ok fairing into the turret` / `BLEND FALLBACK` / `BLEND REJECTED` (E5b only): say which. FALLBACK only means the crease stays sharp.
  - `BOOLEAN FALLBACK spring-post recess ...` leaves the shoulder piece's face at y -50 over the spring-post head (0.95 mm): say so loudly.
  - `BOOLEAN FALLBACK fork middle cut (spline)` falls back to a straight cut (pictures still valid). `BOOLEAN FALLBACK pocket round the wrist keeper` leaves the keeper inside the fork (say so). `BOOLEAN FALLBACK keeper slot cutter` leaves the forearm end without its slot.
- `BUILD FAILED <body>`, `STEP FAILED <group>`: report; the rest still counts. Do not set `ARM74`, `PARK` or `SHOULDER` yourself.

## Outputs
- `out_E5b/`, `out_E5a/`: `step/` (`E1_turret_shoulder`, `E1_cap_inboard`, `E1_cap_outboard`, `E2_upper_arm`, `E3_forearm`, `E4_wrist_fork`, `E5_wrist_head`, `E6_gripper_collar`), `concept74.json`, `logs/`, `SUMMARY.txt`, `views/`.
  - E5b `views/`: the 20 names of job 73 (`ALL_home_*` 9, `POSE_*` 3, `CLOSE_*` 8).
  - E5a `views/`: the same minus `CLOSE_elbow_iso_out`, `CLOSE_wrist_iso_out`, `CLOSE_wrist_iso_in`, `CLOSE_gripper_iso_out` (16; identical to E5b there).
- `out_setup/`: `setup.log`, `run.log`.

## Expected (hand numbers)
- `arm 381cbe6d`, `script concept74.py md5 <MANIFEST> CONCEPT E5b SHOULDER b` (then `E5a SHOULDER a`), `envelope.json cda1f9b5 local_narrowing r 117..128 y -78..-55`, six `BUILD ok` each.
- `SPRING POST head: r 125.66 ... sweeps 119.16..132.16 ... recess floor y -52.05 (3.00 below the head face) over r 117.05..135.5, angles -27..181; step round R 2.05 at r 115.0: 3.08 to the head; outer step 3.47`.
- `SHOULDER b: fairing ... top z 292.8, rear x -131.0`; `SHOULDER a: round drum r 123.3 ... top z 296.8, rear x -165.6, front x 81.0`.
- `FORK side profile: ... nose r 8.4 to x 577.0 ... width y -81..75`; `FORK middle cut ... 0:46.2, 30:51.0, 45:60.3`.
- Boxes (x, y, z), about: `E1_turret_shoulder` b x -131..120, y -120..120, z 54.2..292.8 (a: x -165.6..120, z ..296.8); `E1_cap_inboard` b x -77..77, y -104..-84, z 85.2..239.2 (a: r 56, y -101..-98.5); `E1_cap_outboard` x -50..50, y 53.5..56.5, z 112.2..212.2; `E2` x -62..330, y -46.4..28.2; `E3` x 184..553.5, y -74..61.5; `E4` x 468..625.6, y -81..75, z 243..334; `E5` as job 73; `E6` x 680.8..733, y -69..69.
- Skin mass about 1.8 kg each (job 73: 1654 / 1614 g; the fork is now one full-width block and the caps add about 90 g).
- `CONCEPT E5x: skin mass by colour: dark grey #3E3F42 ... g, black #151516 ... g, light grey #B8BBBE ... g`.
- `keeper rev A ... drawn on link 4` and eight `cover ...` lines in each pictures log; `park pose drawn: shoulder 186, elbow -167, wrist pitch 85`.

## Pictures: VIEW every one yourself, one plain line each
For each review point say fixed / partly / not, per variant where it is a shoulder point:
1. Colours (all pictures): every shell dark grey, the wrist head and the gripper collar black, ONLY the two round hub cap discs at the shoulder light grey (inboard: the motor cap in b, a flat disc on the drum in a; outboard: a disc on the outer slice end). Any body in the wrong colour?
2. `CLOSE_shoulder_iso_rear`, `CLOSE_shoulder_iso_in`, `CLOSE_shoulder_iso_in_high`: the spring post head (a small round head in the gap between the upper arm and the shoulder piece, near the shoulder piece's edge): is it in a clean round hole in the upper arm's panel, with the shoulder piece's face stepped back round it (a shallow groove)? No blister any more.
3. Wrist close-ups (E5b): the fork reads as ONE rounded block (no flat shelf sticking out sideways over the wrist, rounded top edges along both sides)? The light-coloured keeper inside its pocket behind the fork's front; the slot in the forearm's round end. The dark gap above and below the fork's front between the fork and the forearm's round end: how big?
4. `ALL_home_iso_rear`, `CLOSE_shoulder_iso_in` (E5b): the crease where the fairing enters the turret: blended or sharp (see the BLEND line)?
5. `CLOSE_gripper_iso_out` (E5b): the step from the black head up to the black collar (expected about 18 mm, was 20); two small pads on the collar top and bottom over the gripper's cable keepers (no dark rectangles on the collar any more).
6. `POSE_park_iso_out` (both): any body through another, especially the fork and the forearm against the shoulder piece (numpy: 14 mm or more in b, about 3 mm in a).
Plus: any other body through another at home, reach, shoulder up; anything else bare, from the `_xray` pictures.

## FINAL MESSAGE (its own turn, plain text, under 2000 characters)
The six `SETUP` lines shortened; per variant: build rc / seconds, views rc / seconds; the three `CONCEPT E5x:` mass lines; every `NOTE`, `BLEND` and `BUILD FAILED`; any body not `solids 1 valid True`; PNG count; any `STEP FAILED`; the six picture verdicts and the extra line; the last `PUSH_RESULTS` line; any patch. Call nothing ready.
