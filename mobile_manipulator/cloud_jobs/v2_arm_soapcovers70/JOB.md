# JOB v2_arm_soapcovers70: cover concept E (cobot-style full enclosure): one build, thirteen pictures. PICTURES ONLY

**Owner:** the arm covers concept worker (12-17). Not launched by the author: main launches. ONE session, one CAD process at a time.
**Time:** guessed **12 min** (setup 3; arm load + build 2; pictures about 6). Hard stop **40 min**. No sweep, no cable table, no gate.

NOTHING in this bundle has run on a CAD kernel (none on the Mac): `py_compile`, a run against a stub, and a numpy check of the five bodies as plain prisms (no body of one link inside another's at home, reach, park, over each joint's whole range, and at 2034 poses the firmware allows). User on concept D: "this is really ugly, not nearly covered enough". Concept E is five solid white bodies, one per link, each joint a round drum, meeting at 2 mm seams. The bodies are NOT hollowed: they are for the look only.
Notes for the reader of the pictures: `cad/v2_arm/arm_covers/out/concept70_notes.md`.

INPUT FILES (md5 first 8; the repo files as of 12-17 afternoon):
- `cad/v2_arm/arm_covers/concept70.py` **98238059**, `views70.py` **c5e5d550** (new).
- `cad/v2_arm_r14/arm_v2b.py` **381cbe6d** (NEWER than the bac90633 of jobs 67 to 69: the arm owner reshaped the base plate reliefs under the shoulder on 12-17; nothing the covers touch). The build prints `arm 381cbe6d`.
- `out_loops/LD_L.step`, `LT_L.step`, `loops_fbfa5453/LT_L.step`, `big/gv2_closed.step.gz`: the same files as job 69. No cable files, no reference cover STEPs.

## SETUP: numbered, each step LOGGED
R = `mobile_manipulator/`, J = `$R/cloud_jobs/v2_arm_soapcovers70`, W = `$R/cad/v2_arm/arm_covers`, O = `$J/out_E`.
`inputs/run70.sh` does every step itself and writes one line per step to `$J/out_setup/setup.log` (copied into `out_E/logs/`). Do the toolchain first, then run it:
0. Toolchain as `handoff/CLOUD_JOBS.md` (cadquery with vtk, numpy, xvfb). scipy is not needed.
1. `SETUP 1 python <cadquery, vtk, numpy versions>`.
2. Manifest BEFORE copying: `cd $J && while read m s p; do [ "$(md5sum inputs/$p | cut -c1-8)" = "$m" ] || echo MISMATCH $p; done < MANIFEST.txt`. Log `SETUP 2 manifest ok lines 8`. On a mismatch the script stops with exit 2: send the list.
3. `cp -R $J/inputs/cad/. $R/cad/`. Log `SETUP 3 copied cad files 6`.
4. Prove the copy: log `SETUP 4 checkout md5 concept70.py 98238059 views70.py c5e5d550 arm_v2b.py 381cbe6d`. If any differs: stop.
5. Gripper STEP (the arm file reads it while loading): `gunzip -c $J/inputs/big/gv2_closed.step.gz > $R/cad/v2_arm/gripper_v2/out/gv2_closed.step`. Log `SETUP 5 gripper step md5 b7ec89ef bytes 27290570`.
6. `SETUP 6 out folders clean` (`$W/out/concept70` removed and made new).
Six `SETUP` lines must be in the log before the build.

## Run
`bash $J/inputs/run70.sh`. In `cd $W`, one after the other:
1. Build: `python3 -u concept70.py > $O/logs/concept70_E.log 2>&1` (rc 0 = all five bodies exported; rc 3 = one failed: the others are still exported and pictured). STEPs to `$O/step/`, `concept70.json` to `$O/`.
2. Pictures: `xvfb-run -a python3 -u views70.py $W/out/concept70/E $O/views > $O/logs/views70_E.log 2>&1` (13 PNG; rc 3 = fewer). Then `$O/SUMMARY.txt` and `bash $R/handoff/push_results.sh v2_arm_soapcovers70E $O` if that script and its token are there (else the runner's own upload of `out_E`, `out_setup`).

## Rules
- Both scripts are new and never ran: fix CRASHES freely (a Python exception, a kernel failure outside the script's own try / except). Do not change a dimension to make something look better: report it instead. `arm_v2b.py`: no patch. Every `diff -u` goes to `$O/logs/patches.diff` and is named in the final message.
- `NOTE FILLET SMALLER ...`, `NOTE FILLET FALLBACK ...`, `NOTE BOOLEAN FALLBACK ...` are RESULTS (the script kept a smaller round, a plain edge, or left a piece out): report each line. A BOOLEAN FALLBACK means a piece of a body is missing from the pictures: say which.
- `BUILD FAILED <body>`: report the traceback's last 5 lines; the other bodies and the pictures still count.
- `STEP FAILED <group>` in the views log: report it; the other groups still count. If only the see-through group fails or comes out wrong (covers opaque or badly sorted), say so: it is a rendering matter, not a result.
- Do not set `ARM70`. `TRAYCTX=0` only if the grey tray body crashes the pictures twice.

## Outputs
- `out_E/`: `step/` (`E1_turret_shoulder`, `E2_upper_arm`, `E3_forearm`, `E4_wrist_fork`, `E5_wrist_head`), `concept70.json`, `logs/`, `SUMMARY.txt`, `views/` with exactly:
  `ALL_home_iso_front`, `ALL_home_iso_out`, `ALL_home_side_out`, `ALL_home_top`; the same four with `_xray` (covers at alpha 0.35, metal inside visible);
  `POSE_reach_iso_out` (shoulder 60, elbow -80, wrist pitch 20, yaw 30), `POSE_park_iso_out` (shoulder 186, elbow -181.5, wrist pitch 85);
  `CLOSE_shoulder_iso_out`, `CLOSE_elbow_iso_out`, `CLOSE_wrist_iso_out`.
  Covers white, arm grey, motors black, gripper grey, the fixed tray one grey context body.
- `out_setup/`: `setup.log`, `run.log`.

## Expected (hand numbers; nothing was run)
- `arm 381cbe6d`, `script concept70.py md5 98238059 CONCEPT E`, five `BUILD ok` lines, `fallbacks / notes: 0` hoped. Most likely notes: `FILLET SMALLER` on the upper-arm bar edges or the forearm ears (a round meeting a tangent line), the turret base top edge.
- Each `PART` line: solids 1, valid True. Boxes (x, y, z): `E1` x -124..124, y -124..124 (the base), z 54.2..234.2; `E2` x -56..330, y -38..24.5, z 96.2..228.2; `E3` x 186..553.5, y -68..61.5, z 96.2..342.2; `E4` x 462..625, y -74..75, z 243..339.2; `E5` x 563.5..680, y -31.5..31.5, z 251..322.9.
- `DRUM` lines: turret base d 230 x 23.8; shoulder d 144 x 145; elbow d 132 x 119.5; wrist pitch d 94 x 149; yaw d 63 x 83; roll d 63 x 53.5.
- Skin mass line: about 1.3 to 1.5 kg by hand (area x 1.6 mm x PETG).

## Pictures: VIEW every one yourself, one plain line each
- `ALL_home_*` (opaque): does it read as one cobot arm (drums at the joints, one bar per link)? List every piece of grey / black metal, screw head or cable part that is still visible outside the white bodies, by place. Any white body through another white body?
- `ALL_home_*_xray`: is all metal inside the white bodies? Name anything that pokes out, by place, and by roughly how much.
- `POSE_reach_iso_out`, `POSE_park_iso_out`: any white body through another, or through the tray? Do the seams at the joints stay thin rings?
- `CLOSE_shoulder_iso_out`: base, the three slices of the shoulder drum, the two seams: thin and even? Does the drum's flat pedestal look acceptable on the round base?
- `CLOSE_elbow_iso_out`: the bar's round end between the forearm's two ears: seams even? Does the forearm's rise from the elbow into the tube look like one body?
- `CLOSE_wrist_iso_out`: the fork cheeks, bridge and cap round the forearm's end; the head cup under the cap; the roll drum and the gripper behind its seam: anything bare, any step that looks wrong?

## FINAL MESSAGE (its own turn, plain text, under 1500 characters)
The six `SETUP` lines shortened to number + value; build rc / seconds, views rc / seconds; the two `CONCEPT E:` count and mass lines; every `NOTE` and `BUILD FAILED` line; any body that is not `solids 1 valid True`; PNG count; any `STEP FAILED`; the picture lines above; the last `PUSH_RESULTS` line (or where the folders went); any patch, one line each. Call nothing ready.
