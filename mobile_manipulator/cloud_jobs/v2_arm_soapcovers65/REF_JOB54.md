# JOB v2_arm_soapcovers54: wrist covers rev 15a (soap_wrist.py a94cb845, arm 96658724): TWO parts only, `C` and `A7`

**This is job 53 with one check-only change, run for parts `C` and `A7` only.** Job 53 (rev 15, fc23f7cb) passed part C and eleven sweep parts; A7 failed one gate, `free_loop_no_pinch_13` (12.69, need 13), against `GRIP_camlead_stub`. That body is the gripper STEP's placeholder for the camera lead, i.e. the root of the very loop the row protects. Rev 15a measures it apart (`loop root placeholder (printed, NOT gated)` on the `free loops vs pods` line) and gates the row on the real bodies only. The diff to fc23f7cb is 17 diff lines, all in the pinch block near line 1772; no dimension, no geometry. Parts A1-A6 and B1-B5 of job 53 stand.
- Part C is re-run so that the exported STEP / STL come from the final script (expect the same volumes as job 53 part C).
- Part A7: report the whole `free loops vs pods` line verbatim, including both pinch dictionaries.
- Everything below is job 53's text, unchanged except the job name; ignore parts other than C and A7.

---

# JOB v2_arm_soapcovers54: wrist covers rev 15 (soap_wrist.py fc23f7cb, arm 96658724): build, all gates, STEP / STL / pictures, pushed to the private results repo

**Owner:** the arm covers session (wrist worker). Not launched by the author: main launches. ONE bundle, THIRTEEN sessions started at the same time (2-core runners: job 52's two sessions each ran past 110 min). Each session sets `PART` to one of `C`, `A1` .. `A7`, `B1` .. `B5`.

`soap_wrist.py` rev 15 has NEVER run (written without a CAD kernel: `ast.parse`, pyflakes, numpy hand checks). It is rev 14 (which built first time in job 52) plus: a notch in the fork roof for the forearm's own sheet metal, a solid junction at the outboard cover's rear step, 1.00 screw seats, the fork-leg outline as one wire instead of a tangent fuse, and the sweep split. Notes: `cad/v2_arm/arm_covers/out/wrist_rev14_notes.md` (section rev 15) in the repo.

Setup as `cloud_jobs/v2_arm_soapcovers52/JOB.md` (and jobs 50 / 47 / 31 / 26 / 25 / 24 / 21 / 11 / 7 / 4), differences here.

## Parts (times on a 2-core runner; "measured" = job 52, the rest are guesses)
Every part first runs the forearm (7.5 min measured). Every sweep part then builds the wrist and runs the two own rows (about 10 min; the exact home overlaps are skipped there, they are in part C).

| PART | what it runs | wrist time |
|---|---|---|
| C | wrist `OWNONLY=1` (own gates, exact overlaps, fasteners, cavity walls, coverage), export, pictures. No pose row. | 15 min measured + export 1 + pictures 6 |
| A1 | fork-leg covers against the forearm (`CV4 vs link 3 + CV3 over q4`): outboard cover, q4 -89 .. -1.5; and fork-leg covers against the gripper (`CV4 vs link 6`) | 10 + about 21 + 7 (the whole outboard row was 41 measured, the gripper row 7 measured) |
| A2 | same forearm row: outboard cover, q4 -1.5 .. 86 | 10 + about 21 |
| A3 | same forearm row: inboard cover and the four fork-leg screws, whole range | 10 + 26 measured |
| A4 | fork-leg covers against the head (`CV4 vs link 5 + CV5 over q5`): outboard cover, q5 -90 .. 0 | 10 + unknown |
| A5 | same head row: outboard cover, q5 0 .. 90 | 10 + unknown |
| A6 | same head row: inboard cover and screws, whole range | 10 + unknown |
| A7 | slide-off, cables, contact blocks, and the two fork-leg park rows (`CV4 vs links 0-2 ...`) | 10 + unknown |
| B1 .. B4 | head covers against the fork and the fork-leg covers (`CV5 vs link 4 + CV4 over q5`), q5 quarter 1 .. 4 of -90 .. 90 | 10 + unknown each (the whole row ran more than 85 min in job 52 without finishing) |
| B5 | head against the gripper (`CV5 vs link 6`), head against the forearm (`CV5 vs link 3 + CV3`), the two head park rows | 10 + unknown |

A row that is cut over several parts: its minimum is the LOWEST of its parts (per body). The whole check is true only if part C's `pass_own_only` has no False key AND `all_true_<PART>` is True in every one of the twelve sweep parts. `all_true` is False everywhere by design.

If a part hits the hard stop, its log shows the unit that was cut. Any unit can be re-run alone or cut finer without a new script: `SWEEPS=X1 SWUNITS='<unit>[,<unit>]'`, unit = row key (`L3` fork-leg vs forearm, `L5` fork-leg vs head, `L6` fork-leg vs gripper, `H4` head vs fork, `H6` head vs gripper, `H3` head vs forearm, `PK4` / `PK5` park rows, `CAB` slide-off + cables) + optional `@tree+tree` (`CV4_out`, `CV4_in`, `CV4_screws`, `CV5`, `CV5_screws`) + optional `#i/n` (the i-th of n equal parts of the swept range; only L3, L5, H4, H6). Example: `SWUNITS='H4#3/8'`.

## Rules
- R = `mobile_manipulator/`, J = `$R/cloud_jobs/v2_arm_soapcovers54`, W = `$R/cad/v2_arm/arm_covers`, O = `$J/out_$PART`: this folder is what gets pushed, as `v2_arm_soapcovers54$PART`.
- Step 0: setup with `$J/inputs` (+ `big/gv2_closed.step.gz`, md5 77984c8b, to `cad/v2_arm/gripper_v2/out/gv2_closed.step`); verify `$J/MANIFEST.txt` (print `MANIFEST ok` or every mismatch); `rm -rf $W/out/soap; mkdir -p $W/out/soap $O/logs $O/json`; PYTHONPATH as in job 24's rerun. `[ -n "$MM_RESULTS_TOKEN" ] && echo TOKEN set || echo TOKEN MISSING` (never print the token). If it is missing, still do every step and say so.
- ONE CAD process at a time, in the order below. Each command: output to `$O/logs/<name>.log`, then `echo "rc $?" >>` the same log. The FULL logs of every run go into `$O/logs` and are pushed (LESSONS K-OWNONLYEXPORT1).
- PUSH EARLY: push `$O` right after the forearm step, again after the wrist step, and (part C) after export and after pictures: `bash $R/handoff/push_results.sh v2_arm_soapcovers54$PART $O`. In a sweep part also push the growing wrist log every 20 minutes while it runs (copy the log into `$O/logs` first if it is written elsewhere), so a cut session still leaves its rows.
- NEVER set `W5=1`. Do not set `HOOD`, `RENDER_ONLY`, `SPRING2_KIT`, `WRIST_NB`, `FRONT_LIP`, `NOTCH_ROUND`, `LEGW`.
- Patches to `soap_wrist.py`: CRASH-ONLY (a Python exception or a kernel failure that stops the run). Never a dimension, a gate, a threshold or a tap. Put every `diff -u` in `$O/logs/patches.diff` and say in the final message what was patched. If part C patches a crash, the sweep parts run a different file: say so in the first line. `export52.py` and `views52.py` (names kept from job 52, where they did not get to run) build no cover and gate nothing: fix crashes in those two freely.
- Switches, only if a part is INVALID or a build step crashes and cannot be patched in 10 minutes: `ROOF4=0` (no fork roof / tunnel) or `FAIR=0` (no front fairing on the head). Name the switch in the first line of the final message, and do not call that a pass.
- The render package is not needed: `export CQW=/nonexistent`. `renders skipped` lines are expected.
- Stall rule: if a log does not grow for 15 minutes (one cover tree of a row can take that long; `sweep1 ... tree ... done` lines mark progress), report its last 5 lines with their times, the process CPU and memory, wait at most 10 more minutes, then kill it and go on.
- Hard stop 100 min wall time: kill what runs, push what exists, report which step and which row was cut.

## Part C steps (all in `cd $W`)
1. `T14=1 xvfb-run -a python3 -u soap_forearm.py > $O/logs/soap_forearm.log 2>&1` (writes CV3_in / CV3_out, which the wrist script reads. The one `ModuleNotFoundError: No module named 'cqw'` traceback, rc 1, at its end is expected.)
2. `OWNONLY=1 xvfb-run -a python3 -u soap_wrist.py > $O/logs/soap_wrist_own.log 2>&1`. Copy `$W/out/soap/soap_wrist.json` to `$O/json/soap_wrist_own.json`. This is the build of record: its STEPs are the ones exported.
3. `python3 -u $J/inputs/export52.py $W/out/soap $O > $O/logs/export52.log 2>&1`. Writes `$O/step`, `$O/stl`, `$O/stl_R`, `$O/export52.json`; last line `EXPORT52 ... export_ok True/False`. It compares the fine-mesh volume of each re-read wrist STEP with the fine-mesh volume the build printed (`SOLIDTOL` lines); `mesh_volume_matches_build False` is a FINDING: report the PART line, change nothing.
4. PUSH (SUMMARY.txt first).
5. `xvfb-run -a python3 -u views52.py $W/out/soap $O/views > $O/logs/views52.log 2>&1` (plain VTK, `pip install vtk` if the import fails). Only the forearm and wrist covers exist in this job: `MISSING CV1_* / CV2_*` lines are expected. VIEW these PNGs yourself and give one plain line each: `CLOSE_wrist_top`, `CLOSE_wrist_iso_front`, `CLOSE_wrist_iso_out`, `CLOSE_wrist_side_in`, `CLOSE_wrist_iso_rear_out`, `ALL_wristyaw_iso_front`, `PART_CV4_out_a`, `PART_CV4_in_a`, `PART_CV5_L_a`. Say for each: is anything cut off by the frame, any cover passing through metal or another cover, any hole or slit in a cover skin (look at the step on the outer fork-leg cover just behind the round hub cap, and at the notch in the fork roof), is the fork top covered.
6. FINAL PUSH.

## Sweep part steps (A1 .. A7, B1 .. B5)
1. Forearm as C.1. Push.
2. `SWEEPS=$PART xvfb-run -a python3 -u soap_wrist.py > $O/logs/soap_wrist_$PART.log 2>&1`. Copy the json to `$O/json/soap_wrist_$PART.json`.
3. `$O/SUMMARY.txt`; push.

## SUMMARY.txt (every part)
`md5sum soap_wrist.py soap_forearm.py ../../v2_arm_r14/arm_v2b.py`; rc and seconds of every step; then these lines VERBATIM from the wrist log (`grep -n` them, full length): `script soap_wrist.py md5`, the `arm` md5 line, `SWEEPS part`, every `SOLID `, `SOLIDTOL `, `TOLSTAGE `, `CAVWALL `, `COVERAGE `, `STACKTOL `, `MINWALL `, `CV4 pods valid`, `CV4 roof / tunnel valid`, `head shell valid`, `CV5 halves valid`, `NOTE`, `WARNING`, `plate screws`, `VERDICT own`, `pass_own_only`, `row unit`, `  row `, `sweep1`, `row pts`, `neighbour exact`, `verdict row`, `slide-off`, `CONTACT BLOCK`, `free loops`, `VERDICT `, `all_true_`; every line with `Traceback`; the `PART` and `EXPORT52` lines (C).

## Expected (hand numbers; nothing of rev 15 was run)
- Parts: four wrist parts (`CV4_out`, `CV4_in`, `CV5_L`, `CV5_R`), each 1 valid solid. Mesh volumes: CV4_out about 13 000 mm3 (job 52: 15 694; the roof lost a 13 x 70 strip), CV4_in about 10 930 (job 52: 10 913.5), CV5_L 13 152.4 and CV5_R 12 365.8 as job 52 (unchanged).
- `CV4 pods valid ... | leg_form {'wire': N, 'fused': 0}`. Any `NOTE leg_form wire ...` line means the old tangent fuse was used for that call: report it.
- `SOLIDTOL` of `CV4_out` / `CV4_in`: hoped `ok` (<= 0.01; job 52: 0.176835 LOOSE on both). If still LOOSE, the `TOLSTAGE` lines name the first step where the tolerance jumps: copy all of them.
- `CAVWALL`: `outside_mm3` 0.0 (<= 0.02) on all seven rows (job 52: outboard rim 9.226, rear rim 2.453).
- `plate screws`: `head_clear` 1.05, `thread_in_plate` [4.51, 5.0, 5.49], `head_under_face_worst` 0.15, all `_ok` True. `STACKTOL`: fork-leg thread 4.51 (need 4.5), tip 0.76, head 0.15; the other rows as job 52.
- `pass_own_only`: no False key (job 52: `cavity_walls_ge_0p45`, `plate_screws_ok`).
- `CV4 vs link 3 + CV3 over q4` (A1 + A2 + A3): job 52 read B3u 0.02 (roof); now B3u is expected above 3 at the roof (hand: 3.9 at q4 86, 3.4 at 87) and the row minimum about 2.35 (CV3_in against the inboard cover's bottom rim at q4 -89, as job 52), then J4 2.43.
- `CV4 vs link 6` (A1): 2.04 as job 52.
- Everything in A4 .. A7 and B1 .. B5 has never finished for rev 14 or 15: no expected numbers. Gates most at risk there: `neighbours_ge_2`, `free_loop_no_pinch_13`, `roof_corner_no_pinch_13`, `slide_off_cables`, `hood_riser_exit_ge_15` (16.0 by hand), `hood_j5u_lift_le_13` (about -3 by hand).
- In sweep parts `exact_home_overlap_none` is listed under "gates NOT evaluated in this job" (it is in part C); in parts without the cables so are the slide-off, cable and free-loop gates. `sweep_units_ran` must be True.

## FINAL MESSAGE (its own turn, plain visible text, under 1500 characters; it is the only text that reaches us)
It must ITSELF hold: the part name; the last `PUSH_RESULTS ...` line verbatim; `MANIFEST ok` or the mismatches; `TOKEN set / MISSING`; rc and seconds per step; (sweep parts) the `all_true_<PART>` line verbatim, and for each row of the part its `  row ... | min ...` line shortened to name, min and seconds, plus every `verdict row` that is not PASS in full; (C) the `pass_own_only` False keys with the log row each comes from, the four `SOLID` and `SOLIDTOL` lines, the `EXPORT52` line, the two `COVERAGE` lines, PNG count and the picture notes; any patch or switch in one line. Everything else is in the pushed folder. Call nothing ready.
