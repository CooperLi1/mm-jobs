# JOB v2_arm_soapcovers68: CONCEPT pictures of a simpler, smoother arm cover set: concepts A, B, C (concept68.py) + six pictures each (views68.py)

**Owner:** the arm covers concept worker (12-17). Not launched by the author: main launches. ONE session, three concepts one after the other (2-core runner; guessed **30 min**: per concept the arm file loads twice at about 2 min, the build is about 1 min, the pictures about 4 min; setup 3 min). Hard stop 60 min.

NOTHING in this bundle has run (no CAD kernel on the Mac: `py_compile` and a run against a stub only). These are PICTURES for the user to choose a direction. Nothing is gated: no clearance, cable, wall or print check. User on today's set: "this cover geometry is too complicated and not smooth enough"; on the shoulder: "i really dont like how this looks".

What is built (all new files; no existing cover script is touched or run):
- `CONCEPT=A` "sleeves": shoulder shell (one revolved shell, one slot for the upper arm, 2 halves), upper-arm sleeve (2 halves), forearm sleeve (2 halves), wrist-head sleeve (2 halves). 8 parts, 12 screws.
- `CONCEPT=B`: A + two round caps (R 40) on the outer ends of the elbow axis and the wrist-pitch axis. 10 parts, 15 screws.
- `CONCEPT=C` "long shells": A with the forearm's top skin running on over the cable bay to 6 mm short of the wrist-pitch axis, round end. 8 parts, 12 screws.
Notes for the reader of the pictures: `cad/v2_arm/arm_covers/out/concept68_notes.md`.

ARM FILE: `inputs/cad/v2_arm_r14/arm_v2b.py` is the repo file as of 12-17, md5 **bac9063352e537f0a5e4ca9fb16add4b** (bac90633, the same as job 67). Each build prints `arm bac90633`.

## SETUP: numbered, each step LOGGED
R = `mobile_manipulator/`, J = `$R/cloud_jobs/v2_arm_soapcovers68`, W = `$R/cad/v2_arm/arm_covers`, O = `$J/out_<CONCEPT>` (three folders: `out_A`, `out_B`, `out_C`).
`inputs/run68.sh` does every step below itself and writes one line per step to `$J/out_setup/setup.log` (copied into each `out_<CONCEPT>/logs/`). Do the toolchain first, then run it:
0. Toolchain as `handoff/CLOUD_JOBS.md` (cadquery with vtk, numpy, xvfb).
1. `SETUP 1 python <cadquery, vtk, numpy versions>`.
2. Manifest BEFORE copying: `cd $J && while read m s p; do [ "$(md5sum inputs/$p | cut -c1-8)" = "$m" ] || echo MISMATCH $p; done < MANIFEST.txt`. Log `SETUP 2 manifest ok lines 22`. On a mismatch the script stops with exit 2: send the list.
3. `cp -R $J/inputs/cad/. $R/cad/`. Log `SETUP 3 copied cad files 6`.
4. Prove the copy: log `SETUP 4 checkout md5 concept68.py 9e3445ec views68.py b04dcf73 arm_v2b.py bac90633`. If any differs: stop.
5. Gripper STEP (the arm file reads it while loading): `gunzip -c $J/inputs/big/gv2_closed.step.gz > $R/cad/v2_arm/gripper_v2/out/gv2_closed.step`. Log `SETUP 5 gripper step md5 b7ec89ef bytes 27290570`.
6. Today's cover STEPs for the cameras: `SETUP 6 reference steps 14` (`inputs/ref_today/`: the four shoulder covers + strap-with-shield of job 59, band + forearm halves of job 67, fork-leg covers + head halves of job 62, wrist-top lid of job 63 r2). They are NEVER drawn; they only place the cameras where today's pictures had them.
7. `SETUP 7 out folders clean` (`$W/out/concept68` removed and made new).
Seven `SETUP` lines must be in the log before the first build.

## Run
`bash $J/inputs/run68.sh` (all three), or `CONCEPTS="B" bash $J/inputs/run68.sh` for one. Per concept, in `cd $W`, ONE CAD process at a time:
1. `CONCEPT=<X> python3 -u concept68.py > $O/logs/concept68_<X>.log 2>&1` (rc 0 = every part exported; rc 3 = a part failed: the others are still exported and pictured). STEPs to `$O/step/`, `concept68.json` to `$O/`.
2. `xvfb-run -a python3 -u views68.py $W/out/concept68/<X> $O/views $J/inputs/ref_today > $O/logs/views68_<X>.log 2>&1` (6 PNG; rc 3 = fewer).
3. `$O/SUMMARY.txt` (written by the script: rc, seconds, every `PART`, `BUILD`, `NOTE`, `CONCEPT` line, the picture lines, the setup log), then `bash $R/handoff/push_results.sh v2_arm_soapcovers68<X> $O` if that script and its token are there (else the runner's own upload of `out_A`, `out_B`, `out_C`, `out_setup`).
A concept that fails does NOT stop the next one.

## Rules
- Patches: `concept68.py` and `views68.py` are new and never ran: fix CRASHES freely (a Python exception, a kernel failure outside the script's own try / except). Do not change a dimension to make something look better: report it instead. `arm_v2b.py`: no patch. Every `diff -u` goes to `$O/logs/patches.diff` and is named in the final message.
- A line `NOTE FILLET FALLBACK ...` or `NOTE BOOLEAN FALLBACK ...` is a RESULT, not a crash (the script kept the plain shape there): report the line.
- `BUILD FAILED <part>`: report the traceback's last 5 lines; the other parts and the pictures still count.
- `CAMERA FALLBACK` in a views log = a reference STEP did not load: report it (the picture is then framed on the concept's own covers, not on today's).
- `TRAYCTX=0` only if the tray context body crashes the shoulder pictures twice.
- Do not set `ARM68`.

## Outputs (per concept, in `out_<X>/`)
- `step/`: `K1_in`, `K1_out` (shoulder shell), `K2_in`, `K2_out` (upper-arm sleeve), `K3_in`, `K3_out` (forearm), `K5_L`, `K5_R` (wrist head); B also `KD_elbow`, `KD_wrist`.
- `concept68.json`, `logs/`, `SUMMARY.txt`.
- `views/`: exactly `ALL_home_iso_front.png`, `ALL_home_iso_out.png`, `CLOSE_wrist_iso_out.png`, `CLOSE_wrist_top.png`, `CLOSE_shoulder_iso_out.png`, `CLOSE_shoulder_iso_rear.png`. Cameras: the first four as views63.py (`s_home`: centre and size of arm + today's covers, x 0.36; close-ups: centre and size of today's wrist covers, x 0.42), the shoulder pair as views64.py's close-ups on today's four shoulder covers. Covers white, arm grey, motors black, cover screw heads dark. In the two shoulder pictures the fixed tray is a light grey CONTEXT body drawn as its owner described it on 12-17 (low front lip at z 30, rear channel with lid to z 53.4), not the present tray STEP.

## Expected (hand numbers; nothing was run)
- Every build prints `arm bac90633`, `script concept68.py md5 9e3445ec`.
- Parts / screws: A `8 printed parts (today 14), 12 screws (today 28): 10 into existing taps`, B `10 ... 15 ... 13`, C `8 ... 12 ... 10`.
- Each `PART` line: solids 1, valid True. Boxes (x, y, z): `K1_in` + `K1_out` together x -121..121, y -121..121, z 54.2..232; `K2_*` x 76..215.8, y -44..29.9, z 112.1..212.3; `K3_*` x 222..464 (C: ..503), y -53..53, z 242.5..342 (z 250..342 behind x 359); `K5_*` x 627..677, y -31.5..31.5, z 244..323.5; `KD_elbow` r 40 about (264, 162.2), y 45.75..52; `KD_wrist` r 40 about (509, 292.2), y 69.1..72.8.
- Mass, hand estimate at 1.27 g/cc: shoulder shell about 150 g, upper-arm sleeve 55 g, forearm 98 g (C 103 g), head 13 g, caps 32 + 20 g. A about 320 g, B about 370 g, C about 325 g.
- `fallbacks / notes: 0` is hoped. Most likely fallbacks: the bill rim round in C, the shoulder slot faces.

## Pictures: VIEW these yourself, one plain line each per concept
- `ALL_home_iso_front`, `ALL_home_iso_out`: does every cover sit on its link (nothing floating, nothing through metal that shows)? Do the four shells read as one family (same edge radius, square ends)? How much bare metal at the elbow and at the wrist?
- `CLOSE_shoulder_iso_out`, `CLOSE_shoulder_iso_rear`: is the shell one smooth form from the flared bottom edge to the flat top? Is the slot one clean opening with round bottom corners, the upper arm passing through with an even gap each side? Do the two flat faces inside the slot close the lobes (round hole round the motor on the body side, round hole round the cheek plate on the outer side)? Does any metal poke through the shell (cheek top corners, motor end)? Where the split line shows (only on the low ring in front of and behind the slot)? How does the bottom edge sit over the grey tray (gap, flare)?
- `CLOSE_wrist_iso_out`, `CLOSE_wrist_top`: A: the fork, the cable bay and the yaw motor are bare; the head sleeve is a plain short tube. B: the round cap on the fork's outer leg: centred on the axis, covering the six screw heads? C: does the top skin run on over the bay as one surface, with a clean round end just short of the axis? Is the fork's cross plate under or in front of it at home?

## FINAL MESSAGE (its own turn, plain text, under 1500 characters)
The seven `SETUP` lines shortened to number + value; per concept: build rc / seconds, views rc / seconds, the `CONCEPT <X>: n printed parts ...` line, the mass line, every `NOTE` and `BUILD FAILED` line, any part that is not `solids 1 valid True`, PNG count, any `CAMERA FALLBACK`, the picture lines above; the last `PUSH_RESULTS` line per concept (or where the folders went); any patch, one line each. Call nothing ready.
