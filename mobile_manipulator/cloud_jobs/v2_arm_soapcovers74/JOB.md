# JOB v2_arm_soapcovers74: E4 turret + shoulder shell swept against the robot body and the other arm (both shoulder variants). CHECK + 4 pictures

**Owner:** the arm covers concept worker (12-17 night). Main launches it; the author has not. Run it in ONE session, one CAD process at a time. Run it in the public mm-jobs repo, like job 73: it reuses job 73's bundle and the sbB_exact_clearance lift and placed export, both by md5.
**Time:** about **12 min** guessed:
- two concept73 builds of about 1 min each;
- lift STEP import about 2 min;
- sampling and sweep about 3 min;
- pictures about 1 min.

**Hard stop 30 min** (swing74 has its own 25 min timeout).

Nothing here has run on a CAD kernel. `swing74.py` passed `py_compile` and a dry run with stand-in boxes for every STEP and a brute-force stand-in for scipy's cKDTree.

## What it checks
- **Moving body:** concept73's E1 (turret disc, collar, both shoulder slices, including the drum or fairing round the cable hump), built in this run with `SHOULDER=a` and `SHOULDER=b`.
- **J1 only:** E1 is fixed to the turret, so J2 does not move it. The sweep is J1 −90..155 in 2° steps.
- **Bar heights:** the arm rides on the carriage, so the bar height matters against column-fixed parts: 384.45..1184.45 in 50 mm steps.
- **Both arms:** the left arm, and the right arm (the left mirrored in y).
- **Placement**, exactly as `review/visual_1217` asm_load.py / check_asm.py:
  - Left arm: arm frame + (299, +238, bar). Right arm: mirrored in y, + (299, −238, bar). This is the Onshape doc offset, which matched the B0_L / B0_R bboxes in the visual_1217 run.
  - Lift solids taller than 900, or with their top below z 300, are column-fixed. The others ride with the carriage. Lift solids duplicating a placed part are dropped.
  - `placed/*.step` ride with the carriage, without the USB injector board.
  - Covers26 r5 shells (no x_tube) and C4 are fixed.
  - Base and wheel meshes are not loaded: their top is at z 202, and the shell is at z ≥ 438.
- **Bodies kept:** only those whose bbox is within 330 mm (horizontally) of a turret axis. Points beyond 330 mm are dropped.
- **Other arm:** each arm swept against the other arm's shell at home (J1 0).
- **Distances:**
  - Surfaces are sampled with edges of 2 mm or less; nearest pairs come from scipy cKDTree.
  - The sampled minimum can overstate the true one by up to 2.3 mm. **Pass = sampled − 2.3 ≥ 10 mm.**
  - Each arm's own shoulder hat (B0_L / B0_R) carries the turret, so it is reported apart.
  - Rows whose distance does not change with J1 are marked `J1-invariant`: they are against the round turret, which is unchanged since E3.

## SETUP: numbered, each step LOGGED to `out_setup/setup.log` (as job 73)
J = `mobile_manipulator/cloud_jobs/v2_arm_soapcovers74`.

0. Toolchain as job 73, **plus scipy**: `pip install "cadquery==2.8.0" numpy scipy`, and apt xvfb + GL libs.
1. `SETUP 1 python <cadquery scipy vtk numpy versions>`.
2. Own manifest, checked before copying: `SETUP 2 manifest ok lines 29`. On a mismatch it stops with exit 2.
3. Reused files checked against `REUSED.txt` (62 lines: job 73's 9 inputs, the sbB lift STEP and 52 placed STEPs): `SETUP 3 reused ok lines 62`. On a mismatch it stops with exit 3.
4. Job 73's `inputs/cad` and then job 74's are copied over the checkout. Logged: `SETUP 4 checkout md5 concept73.py f1a07d98 swing74.py <MANIFEST> arm_v2b.py 381cbe6d`.
5. Gripper STEP unpacked from job 73's bundle: `SETUP 5 gripper step md5 b7ec89ef bytes 27290570`.
6. `SETUP 6 out folders clean`.

## Run
`bash mobile_manipulator/cloud_jobs/v2_arm_soapcovers74/inputs/run74.sh`

It runs, in order:
1. `SHOULDER=a`, then `SHOULDER=b`, `python3 -u concept73.py`. Each build logs `RUN build E4x rc .. E1 yes|MISSING`.
2. `xvfb-run -a python3 -u swing74.py out_74 out_74/step/E1_E4a.step out_74/step/E1_E4b.step <sbB inputs> inputs/body`.

A missing E1 STEP or a failing variant prints `VARIANT FAILED E4x`; the other variant still runs. If both builds fail, report that and stop.

## Rules
- Fix CRASHES freely. Do not change a dimension, a placement or the pass rule. Do not patch `arm_v2b.py` or `concept73.py`.
- Every `diff -u` goes to `out_74/logs/patches.diff`.
- If the run nears 30 min, stop it and report what is in `out_74/swing74.log`.

## Outputs (`out_74/`)
- `swing74.json`: every arm / body pair, per variant: sampled minimum, lower bound, J1, bar (null = rides with the carriage), point, J1-invariant flag, verdict.
- `swing74.log`, `SUMMARY.txt`.
- `step/E1_E4a.step`, `step/E1_E4b.step`.
- `logs/concept73_E4a.log`, `logs/concept73_E4b.log`, `logs/setup.log`.
- Pictures:
  - `top_worst_E4a.png`, `top_worst_E4b.png`: top view at the worst pose, red dot at the closest point.
  - `top_home_both_E4a.png`, `top_home_both_E4b.png`: both arms at home with both shells.
- `out_setup/setup.log`, `out_setup/run.log`.

## Expected (hand numbers)
- Swing radius about the turret axis: about 193 (a), about 157 (b). The log line is `SHELL .. swing radius`.
- E1 boxes in the arm frame:
  - a: x −165.6..120, y −120..120, z 54.2..296.8;
  - b: x −131..120, same y, z 54.2..292.8.
- Body items near the turrets: a few dozen. These include the column extrusions, the crown and covers26 shells, the mast (`KIT_mast...`, about y 0) and the deck lid (`CD_deck_lid...`).
- No hand estimate of the minima: that is what this job measures.

## Pictures: VIEW all four, one plain line each
1. Do both shells sit on the turrets at (299, ±238), with the drum / fairing on each arm's body side (toward y 0)?
2. Does the worst picture's red dot sit where the shell and the named body come closest?
3. Anything of the body drawn inside a shell?

## FINAL MESSAGE (its own turn, plain text, under 1500 characters)
Include:
- the six `SETUP` lines, shortened;
- the two `RUN build` lines and the `RUN swing74` line;
- per variant: the `SHELL` lines, the `WORST` line, the `RESULT` line, and every FAIL row;
- the own-mount rows;
- the J1-invariant rows under 10;
- any `VARIANT FAILED` or `PICTURES FAILED`;
- the four picture verdicts;
- the last `PUSH_RESULTS` line;
- any patch.

Call nothing ready.
