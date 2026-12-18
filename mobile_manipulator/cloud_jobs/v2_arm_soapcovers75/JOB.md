# JOB v2_arm_soapcovers75: faster rerun of job 74 (E4 turret + shoulder shell swept against the robot body). CHECK + 4 pictures

**Why:** job 74 (run 50229326279) hit the 28 min cap in its sweep: 123 J1 x 17 bars x 262k shell points against 5.7 M body points, plus a per-body mask loop.
**Time:** about 6 min (body import ~1.5 min, sweep ~1.5 min per variant, pictures ~1 min). **Hard stop 15 min** (swing75 has its own 14 min timeout).
Run in the public mm-jobs repo, one CAD process. No CAD build: the two E1 shells are job 74's cloud-built STEPs (inputs/step).

## What changed from job 74 (swing75.py, same placement and body loading)
- The shells only turn with J1; carriage parts ride with the arm, so they are bar-independent: one 3D query per J1 and arm, against carriage points prefiltered to a ring (r <= swing radius + 30 about that arm's axis, shell z band +- 30).
- Column-fixed parts: the bar is a pure z shift, so one 2D top-view query per J1 and arm gives a LOWER BOUND over all 17 bars (error bound 3.7 mm). Any pair under the pass line is refined exactly in 3D at all 17 bars, at its 3 worst J1 +- 2 deg.
- Own shoulder hats (B0_L / B0_R) left out (they carry the turret: contact by design).
- Search radius 30 mm (farther pairs pass and are not listed). Per-body minima by one sort, not a mask loop. Progress printed per arm and variant.
- Pass: lower bound >= 10 mm (3D: sampled - 2.3; 2D: sampled - 3.7).
- Dry-run locally with stand-in boxes and a brute-force tree, including a carriage part inside the swing (reported FAIL, as it should).

## SETUP (each step logged to out_setup/setup.log)
0. Toolchain as job 74: `pip install "cadquery==2.8.0" numpy scipy`, apt xvfb + GL libs (vtk comes with cadquery).
1. `SETUP 1 python <versions>`.
2. Own manifest: `SETUP 2 manifest ok lines 31` (stop on mismatch, exit 2).
3. Reused sbB lift STEP + placed export checked against REUSED.txt: `SETUP 3 reused ok lines 53` (stop on mismatch, exit 3).
4. `SETUP 4 out folder clean; swing75.py e410c4b5`.

## Run
`bash cloud_jobs/v2_arm_soapcovers75/inputs/run75.sh`

## Outputs (cloud_jobs/v2_arm_soapcovers75/)
- out_75/SUMMARY.txt, swing75.log, swing75.json (full table per variant), setup.log
- out_75/top_worst_E4a.png, top_worst_E4b.png, top_home_both_E4a.png, top_home_both_E4b.png
- out_setup/setup.log, run.log
Bring back out_75/ and out_setup/.

## Not covered
Base and wheels (top z 202, below the shell) and the USB injector board inside the carriage (as visual_1217).
