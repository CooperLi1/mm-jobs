# JOB v2_arm_soapcovers63: wrist-top lid CV3_lid rev 2 (soap_wristlid.py be7216d9): build, gates, STEP / STL, pictures. THREE parts: `A` (the design of record), `B`, `C`

**Owner:** the arm covers session (wrist-lid worker). Not launched by the author: main launches. One bundle, three sessions started together on 2-core runners, each with `PART` set to `A`, `B` or `C`. Guessed 45 min for A, 70 for B (two lid runs), 35 for C: the rev 1 lid run took 24.4 min measured in job 55 (arm load, sampling, one-axis sweep); rev 2 adds the envelope rows (small) and six exact intersections; pictures 4.4 min measured + 16 new pictures.

`soap_wristlid.py` rev 2 has NEVER run (written without a CAD kernel: `py_compile`, an `ast` name-order walk, numpy hand checks on the 12-12 arm clouds, the job 62 cover meshes and the keeper STEP edges). It builds ONE part, `CV3_lid`, and changes no other part. It builds NO other cover: the forearm and wrist covers are the STEPs of job 62 part C (wrist rev 16a), bundled in `inputs/cad/v2_arm/arm_covers/in63/` (`CV3_in`, `CV3_out` plain; `CV4_in`, `CV4_out`, `CV5_L`, `CV5_R` = job 62's `*_healed.step` under the plain names). Notes: `cad/v2_arm/arm_covers/out/wrist_lid_notes.md`, section rev 2.

What the three shapes are (switch `INB`):
- `A` (default): rev 1's outboard half + a flat plate over the rear of the cable bay, x 469.6 .. 485.5, y -40.7 .. 4.5. No inboard drum. One tongue under the top sheet end, a rear rib. `NOTCH` 0.
- `B`: full flat + drum over the whole width with one lead slot (kept as a switch; not to be made).
- `C`: rev 1's shape (outboard half, notch) with the rev 2 gates.

## Rules
- R = `mobile_manipulator/`, J = `$R/cloud_jobs/v2_arm_soapcovers63`, W = `$R/cad/v2_arm/arm_covers`, O = `$J/out_$PART`: this folder is what gets pushed, as `v2_arm_soapcovers63$PART`.
- Step 0: copy `$J/inputs/cad` over `$R/cad` (it brings `arm_v2b.py` 914e7308 = the arm session's file of 12-16 22:33 with keeper rev A; `soap_wristlid.py`, `views63.py`, `cable_screen.py`, `cable_fast.py`, the loop files, both keeper STEPs, the six cover STEPs); gripper STEP as in job 54 (`big/gv2_closed.step.gz`, md5 77984c8b, to `cad/v2_arm/gripper_v2/out/gv2_closed.step`); PYTHONPATH as in job 24's rerun. Verify the manifest and print `MANIFEST ok` or every mismatch:
  `cd $J && while read m s p; do [ "$(md5sum inputs/$p | cut -c1-8)" = "$m" ] || echo MISMATCH $p; done < MANIFEST.txt`
  Then `rm -rf $W/out/soap; mkdir -p $W/out/soap $O/logs $O/json $O/step $O/stl; cp $W/in63/*.step $W/out/soap/`. `[ -n "$MM_RESULTS_TOKEN" ] && echo TOKEN set || echo TOKEN MISSING` (never print the token).
- ONE CAD process at a time. Each command: output to `$O/logs/<name>.log`, then `echo "rc $?" >>` the same log. Full logs are pushed.
- PUSH EARLY: `bash $R/handoff/push_results.sh v2_arm_soapcovers63$PART $O` after every lid run and after the pictures.
- Do not set `INB_X1`, `NOTCH`, `TONGUE`, `HOOK`, `CBORE`, `SEAT`, `Y0`, `YN`, `XNE`, `TAPOX`, `TAPOZ`, `SLOT_*`, `ASM_Q4`, `LOOPS`, `DROPFIX`, `ENV_STEPS` unless a step below says so. Never `W5=1` (no script here reads it).
- Patches: `soap_wristlid.py` and `views63.py`: CRASH-ONLY (a Python exception or a kernel failure that stops the run). Never a dimension, a gate, a threshold, a range or a tap position. Every `diff -u` goes to `$O/logs/patches.diff` and is named in the final message. `views63.py` builds nothing and gates nothing: fix crashes there freely.
- If `arm_v2b.py` 914e7308 itself crashes while loading (it is newer than the 96658724 every earlier cover job used): copy `$R/cad/v2_arm_r14/arm_v2b_96658724.py` over `arm_v2b.py`, run again, and say so in the FIRST line of the final message (the keeper gate does not depend on it: the keeper comes from `KEEPER_STEP`).
- If a build step of the lid fails in the kernel and cannot be patched in 10 minutes: run once with `TONGUE=0` to learn whether the tongue / bridge is the cause, say so, and do not call that a pass.
- `export CQW=/nonexistent`. Hard stop 100 min wall time: kill what runs, push what exists, say which step was cut. If a lid run is cut in its sweep: `SW=0` gives the build and the own rows alone (about 3 min after the arm loads).

## Steps (all in `cd $W`)
### PART A
1. `xvfb-run -a python3 -u soap_wristlid.py > $O/logs/soap_wristlid_A.log 2>&1` (INB=A by default, keeper A by default). Exit 2 is EXPECTED (see "Expected": the cable gates are not evaluated). Copy `$W/out/soap/soap_wristlid.json` to `$O/json/soap_wristlid_A.json`, `CV3_lid.step` and `CV3_lid_ref_screw.step` to `$O/step/`, `CV3_lid.stl` and `CV3_lid_R.stl` to `$O/stl/`. Push.
2. `xvfb-run -a python3 -u views63.py $W/out/soap $O/views > $O/logs/views63.log 2>&1` (job 55's `viewslid.py`, which ran, plus 16 `PITCH_*` pictures; `MISSING CV1_* / CV2_*` lines are expected). Push.
   VIEW these PNGs yourself and give one plain line each: `CLOSE_wrist_top`, `CLOSE_wrist_iso_out`, `CLOSE_wrist_iso_rear`, `CLOSE_wrist_iso_rear_out`, `PART_CV3_lid_a`, `PART_CV3_lid_c`, and of the pitch set `PITCH_p00_wrist_top`, `PITCH_p45_wrist_iso_rear`, `PITCH_p85_wrist_top`, `PITCH_p85_wrist_iso_rear`, `PITCH_p85_wrist_iso_rear_out`, `PITCH_m60_wrist_top`. Say for each: does the lid pass through metal, the motor, the keeper or another cover; is the bridge inside the slot at the end of the outboard wall and is there a gap of about 2.3 in front of it in that slot; does the tongue sit UNDER the top sheet end (PART pictures: one finger behind the rear edge, on the outboard half); at pitch +85 how close does the dark keeper / plug come to the front edge of the inboard plate (it must stay in front of it) and does anything of the fork touch the lid top; how much of the opening is still open from above and where.
3. `$O/SUMMARY.txt` (below). FINAL PUSH.

### PART B (two runs; a switch, not the design of record)
1. `INB=B KEEPER_STEP=$R/cad/v2_arm_r14/out/prints_extra/KP_J5_PETG_qty1_L_b4relief.step xvfb-run -a python3 -u soap_wristlid.py > $O/logs/soap_wristlid_B_released.log 2>&1`. The envelope gate MUST FAIL here (`ENVELOPE GATE FAIL`, exit 2): this run exists to show that the gate fires. If it prints `ENVELOPE GATE PASS` with the released keeper, that is a BUG in the gate: say so first. Copy the json as `soap_wristlid_B_released.json`. Push.
2. `INB=B xvfb-run -a python3 -u soap_wristlid.py > $O/logs/soap_wristlid_B_keeperA.log 2>&1` (keeper A). Copy json, `CV3_lid.step`, both STLs with `_B` in the names. Push.
3. Only if time is left before the hard stop: step 1 again with `INB=A` instead of `INB=B`, to `soap_wristlid_A_released.log` (hand: the released keeper passes THROUGH the inboard plate, 0.0: `ENVELOPE GATE FAIL` expected).
4. `$O/SUMMARY.txt`, FINAL PUSH. No pictures.

### PART C
1. `INB=C xvfb-run -a python3 -u soap_wristlid.py > $O/logs/soap_wristlid_C.log 2>&1`. Copy json, STEP, STLs with `_C` in the names. Push.
2. `$O/SUMMARY.txt`, FINAL PUSH. No pictures.

## Later re-runs, when the arm session delivers (not part of this job; the commands for main)
- New loop shapes of the wrist bay (folder of `J4a.npz` / `J4b.npz` / `J4u.npz` in the format of `cad/v2_arm_r14/diag/loops`): `LOOPS=<folder> [DROPFIX='USB T4u to C4b,J6 lead B4 tie'] xvfb-run -a python3 -u soap_wristlid.py`. Only then are `cables_ge_3` and `cables_under_inboard_flat_le_z331p6` gates; fixed runs that changed must come with a new `cable_fast.py` or be dropped by `DROPFIX` (name starts as printed by `cable_fast.py`).
- A newer keeper: `KEEPER_STEP=<path>`. The plug sleeve, the lead stub, the tie strap (not bodies of `arm_v2b.py`): `ENV_STEPS=<a.step>,<b.step>` (arm frame at home, fork-fixed).
- Another edge: `INB_X1=<x>`.

## SUMMARY.txt
`md5sum soap_wristlid.py views63.py ../../v2_arm_r14/arm_v2b.py in63/*.step ../../v2_arm_r14/out/kp_j5_A/KP_J5A_L.step ../../v2_arm_r14/out/prints_extra/KP_J5_PETG_qty1_L_b4relief.step`; rc and seconds of every step; then VERBATIM, full length, from each lid log: `TAPS used`, `script soap_wristlid.py md5`, the `arm` line, `ARM numbers`, `LID numbers`, `LEADS assumed`, `SOLID `, `SOLIDTOL `, `mirrored`, `MINWALL `, `TONGUE `, `FAR EDGE `, `STACKTOL `, `plate screws`, `ORDER `, every `NOTE`, every `  input`, every `  own`, `row own link`, `neighbour exact`, `  screw `, `row driver access`, the three `way off at` lines, `way off against the forearm halves`, both `slide-off` lines, every `COVERAGE`, every `sweep1`, every `  row fork side`, `row fork side vs lid`, every line with `ENVELOPE`, every `  cables:`, every `  row cable`, `row cables vs lid`, `row cables under`, `PRINT:`, `VERDICT lid`, `NOT EVALUATED`, `all_true_lid`, `pass_own_only` (if `SW=0`), every line with `Traceback`.

## Expected (hand numbers: numpy on point clouds and STEP edges, good to about 0.3; NOTHING was run)
PART A:
- `SOLID CV3_lid`: 1 valid solid, about 7 000 mm3 (about 9 g PETG), bbox x 467.0 .. 552.6, y -40.7 .. 50.0, z 293.7 .. 335.8. `SOLIDTOL`: unknown (rev 1 read 0.0).
- `MINWALL`: counterbore rim 0.85, ear 1.0, skin / lips 1.2, tongue 1.5 (need 0.84). `STACKTOL` as rev 1: nominal thread 4.75, tip 0.65; worst thread 4.52 (need 4.5), worst tip 1.42 (limit 1.5).
- `FAR EDGE not keyed in z`: about 1.1 mm per N (printed, not a gate).
- `row own link`: pitch motor about 1.7 (hand; rev 1 read 2.0 in the cloud at the same lip), shoulder-screw heads 3.6, need 1.2. Both forearm halves are declared seats (0.1 .. 0.6). `neighbour exact`: every value 0.0 (the tongue is 0.3 under the sheet, the rib 0.6 from its end).
- `row driver access`: outer fork-leg cover about 2.5 (need 0.5).
- `way off at pitch -60, outer fork-leg cover REMOVED`: nothing of the fork within 6; pitch motor about 2.0 and its screw heads about 1.3 while the lid stands 2.3 forward; gate True. `... against the outer fork-leg cover left ON`: nothing within 6 (the lid also comes off with every cover on at pitch -60). `way off at the HOME pose`: fork cross-plate about 0.2 and the outer cover's roof 0.0: at home the lid does NOT come off; that line is printed, not gated.
- `way off against the forearm halves`: every value 0.0.
- `row fork side`: fork cross-plate 2.40 (front edge of the drum, pitch +2), outer fork-leg cover 2.3 (bridge top at pitch +87; rev 1 read 2.32 there) and about 2.5 .. 3.0 at the screw boss (rev 1: 2.97; the boss is 0.05 larger in radius). Need 2. `KP_J5 ... REPLACED`: printed only.
- `ENVELOPE`, keeper A (KP_J5A_L.step ad1f06f0): rearmost x at lid height 488.5 at pitch +85 (arm session 488.51), 487.8 at +86, 487.2 at +87; clearance to the lid 2.46 at +86 (3.17 at +85; 1.75 at +87 = margin row, not gated); nothing under the closed flat. `CP_J5`: far (plug 534.7 at +85). `ENVELOPE GATE PASS`.
- Cables: `LOOPS` is not given, so both cable gates are listed under `NOT EVALUATED` and the rows show the OLD route: loop J4b about -3.0 (through the lid at the inboard edge of the outboard half, pitch +30; this is the lead rev 1's notch avoided), loop J4u about -3.0 (through the inboard plate, pitch +75), highest cable surface under the flat 338.5 (limit 331.6). These are not findings about the new route; they say what the re-route has to clear.
- `all_true_lid False | False: [] | not evaluated: ['cables_ge_3', 'cables_under_inboard_flat_le_z331p6'] | evaluated gates all true: True`, exit 2.
- `COVERAGE from above`: opening between the walls 1 -> about 54 % (plan-area arithmetic; rev 1 read 35); its cable-bay half 1 -> about 19 %. The motor lines are not estimated (rev 1: 72 % between the walls with the notch; the notch is closed now).
PART B: run 1 `ENVELOPE GATE FAIL` (released keeper dca04caf through the lid, about 0.0), run 2 also FAIL or near it (the arm session: keeper A's one corner touches a full lid at pitch 84.5 .. 85; the plug at 80 .. 85); the lead slot builds or reports `slot corner R 3 failed`. PART C: as rev 1 in job 62 (5 130 mm3 + 0.05 boss), with `lid_lifts_off_with_outer_fork_leg_cover_removed` True at pitch -60, envelope PASS, cables not evaluated (old route: J4b 5.76).

## FINAL MESSAGE (its own turn, plain visible text, under 1500 characters; it is the only text that reaches us)
It must ITSELF hold: the last `PUSH_RESULTS ...` line verbatim; `MANIFEST ok` or the mismatches; `TOKEN set / MISSING`; which `arm_v2b.py` ran; rc and seconds per step; per lid run: the `SOLID CV3_lid` and `SOLIDTOL` lines, the `all_true_lid` line verbatim, `ENVELOPE GATE` PASS / FAIL with its three numbers, `row fork side vs lid` and `row own link` shortened to name, min, verdict, the three `way off at` results in a few words, `way off against the forearm halves` (all 0 or which not), the `STACKTOL` worst thread and tip, the `COVERAGE` lines for the whole opening and its cable-bay half, every `NOTE` in a few words; PART A: PNG count and the picture lines; any patch or switch in one line. Call nothing ready; the cable gates are open, not passed.
