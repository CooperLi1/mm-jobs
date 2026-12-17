# JOB v2_arm_soapcovers65: wrist covers rev 17 (soap_wrist.py 7de681db, arm c76f0c66 = J5 keeper rev A): build, gates, STLs, pictures; FOURTEEN parts

**Parts:** `C`, `A1`, `A2`, `A3`, `A4`, `A5a`, `A5b`, `A6`, `A7`, `B1`, `B2`, `B3`, `B4`, `B5`. Then ONE aggregate step (`agg17.py`, seconds, no CAD) over all fourteen result folders.

**Owner:** the arm covers session (wrist worker). Not launched by the author: main launches. One bundle, fourteen sessions on 2-core runners, each with `PART` set.

`soap_wrist.py` rev 17 has NEVER run. It was written without a CAD kernel (`py_compile`, numpy on the job 62 STLs, hand arithmetic). It is rev 16a (cc96ae5a, job 62) plus the changes below, after the review `review/covers_1216_night/astra_62.md`. Notes: `cad/v2_arm/arm_covers/out/wrist_rev14_notes.md`, section rev 17. **No hardware change: same screws (M3x6, M3x8, M3x10), same nuts, no new tapped hole.**

Everything not said here is as `REF_JOB54.md` in this folder (a copy of `cloud_jobs/v2_arm_soapcovers54/JOB.md`: rules, steps, SUMMARY, final message) below its `---` line, with job name 65, plus job 62's additions (heal58, lid, pictures from below). Read 'v2_arm_soapcovers54' there as this job.

## What changed in rev 17 (each geometry change has a switch back to rev 16a)
1. Four fork-leg screw bosses: radius 4.3 (was 4.0), so the ring round the screw-head recess is 1.0 (was 0.70). Switch `BOSSR=4.0`.
2. Rear floor nut block of the head: its rear outer corner is cut back 0.3 (it stood 0.021 inside the other half's wall). Switch `LAPRELIEF=0`.
3. Front floor nut: land under the nut 1.0 (was 0.85). Switch `FRONTLAND=0`.
4. Rear floor nut and screw: the whole stack sits 0.25 lower (pocket 0.55, pad 0.65 under the floor). Switch `REARDROP=0`.
5. Floor slot: 7.55 x 16.6 round the measured tongue (was 8.1 x 16.6 round hand numbers). Switches `FLOORSLOT=16a` (hand box), `FLOORSLOT=old`.
6. Fork roof: NOT changed in the default build (user 12-16 night: 'simplify cover geometry'). The look patches Astra asked for are written but OFF (`ROOFBLEND=1` would build them; do not set it). New comparison switch `FORKROOF=0`: the outboard fork-leg cover as a plain pod, without the roof strap, riser, feet, skirts and rib (the name `ROOF` is already this script's head-roof switch). Part C builds both; the sweeps run the default only.
7. Checks only: overlap gates at 0.001 mm3; seat-wall probe on the built solids; stack rows for both floor screws (gap open / closed); floor-slot gates per edge; `DECLARED EXCEPTION` lines; `GATES` line; `cables_ge_3_incl_excluded_loops` (information); `LOOPS_DIR`.
8. Export: `export65.py` (STL 0.01 mm / 0.05 rad, STL wall probe, gate 0.75) replaces `export52.py`.

## Inputs
- `MANIFEST.txt` (29 files). Verify: `cd $J && while read m s p; do [ "$(md5sum inputs/$p | cut -c1-8)" = "$m" ] || echo MISMATCH $p; done < MANIFEST.txt` (macOS: `md5 -q`). `soap_wrist.py` must be **7de681db**.
- `big/gv2_closed.step.gz` md5 77984c8b, as job 62.
- **Arm: `cad/v2_arm_r14/arm_v2b.py` c76f0c66** (the repo file at bundle time, 12-16 23:17; J5 keeper rev A, `KP5REV` default `A`). The coordinator named e79c6f31 earlier the same night; the file changed once more before the bundle was made. If the repo file has changed again by launch time, main decides which one runs; `agg17.py --arm-md5` then takes that md5. All parts must run the SAME arm file.
- **Named fallback arm: `inputs/fallback/arm_v2b_96658724.py`** = job 62's arm (released keeper). Use only if the keeper-A arm crashes in `arm_v2b.py` itself: copy it over `cad/v2_arm_r14/arm_v2b.py`, say so in the first line of the final message, and never call the result a rev 17 pass (the roof and tunnel were sized on that old keeper; the result then says nothing about keeper A).
- `soap_forearm.py` 95f07742 and `soap_wristlid.py` 0656e4f1 are job 62's files (they ran). The repo has newer ones from other workers (b4e7304f, be7216d9 at bundle time), NOT bundled. If main swaps them in, the forearm rows (A1, A2, A3) and the lid row count for those files; say which ran.
- Loop clouds: the bundled 12-14 clouds (`cad/v2_arm_r14/diag/loops`, J5u 38b55637). The arm session re-routed the J5 lead, the J6 lead and the camera USB tonight; new clouds are coming. With new clouds: put the `*.npz` in a folder and run part A7 with `LOOPS_DIR=<folder>` (and `CABLE_FAST=<file>` if `cable_fast.py`'s fixed runs changed). The log line `CABLE INPUTS` prints the folder and every file md5.

## Rules (in addition to REF_JOB54.md)
- NEVER set `W5=1`. Never set `ROOFBLEND`. `FORKROOF=0` only in part C's step 2b. Do not set `BOSSR`, `LAPRELIEF`, `FRONTLAND`, `REARDROP`, `FLOORSLOT`, `ROOFSK`, `PROBE` unless a build step crashes in the kernel and cannot be patched in 10 minutes. Name any switch in the first line of the final message and do not call that run a pass. A set switch prints its own `DECLARED EXCEPTION | rev 16a switch set` line.
- Patches: crash-only, as job 54. `export65.py`, `stlwall.py`, `heal58.py`, `views52.py`, `agg17.py` build no cover: fix crashes in them freely, never a threshold.
- A gate that is False is a FINDING: report its log lines, change nothing.

## Part C (as job 62's part C, with these differences)
- Step 2 (`OWNONLY=1 ... soap_wrist.py`) now also prints `TWOLINE probe`, `STACKLAP`, `LAPCORNER`, `SEATEXEMPT`, `DECLARED EXCEPTION`, `GATES`.
- Step 2b (new, comparison build without the fork roof; not part of the verdict): `FORKROOF=0 OWNONLY=1 OUTSUB=noroof xvfb-run -a python3 -u soap_wrist.py > $O/logs/soap_wrist_own_noroof.log 2>&1`; copy `$W/out/soap/noroof/soap_wrist.json` to `$O/json/soap_wrist_own_noroof.json` and `$W/out/soap/noroof/CV4_out.step` to `$O/step_noroof/`. Report from its log: the `SOLID CV4_out` / `SOLIDTOL CV4_out` lines (valid, 1 solid, volume), the fork-leg cover own row (`CV4 own`), `pass_own_only` False keys, and its `DECLARED EXCEPTION | variant: FORKROOF=0` line. A crash here is reported with its traceback and does not stop part C.
- Step 3: `python3 -u $J/inputs/export65.py $W/out/soap $O > $O/logs/export65.log 2>&1`. Writes `$O/step`, `$O/stl`, `$O/stl_R`, `$O/export52.json` (same content as before, `heal58.py` is unchanged) and `$O/export65.json`. Lines `PART`, `STLWALL <part>`, `EXPORT52 ... export_ok`, `EXPORT65 ... stl_walls_ok`.
- Steps 3b (`heal58.py`), 3c (`soap_wristlid.py`, the bundled job 62 lid; a crash of the old lid on the keeper-A arm is NOT a wrist finding: report its last lines and go on), 5 (pictures) as job 62.
- Step 5b (pictures of the comparison build): `cp $W/out/soap/CV3_*.step $W/out/soap/noroof/ 2>/dev/null; xvfb-run -a python3 -u views52.py $W/out/soap/noroof $O/views_noroof > $O/logs/views52_noroof.log 2>&1`. View `CLOSE_wrist_top` and `CLOSE_wrist_iso_out` of both folders side by side and say in two plain lines what is bare without the roof (the fork top between the legs, the J5 keeper, the camera loop) and whether the plain outboard cover has any hole or step where the riser stood.
- Pictures, also look at: `CLOSE_wrist_iso_out` / `CLOSE_wrist_top`: the fork roof must look as in job 62 (not changed). `CLOSE_wrist_below`: the rear pad under the head floor is 0.25 thicker than in job 62; is the slot a neat small rectangle round the tongue.

## Sweep parts
`SWEEPS=$PART xvfb-run -a python3 -u soap_wrist.py > $O/logs/soap_wrist_$PART.log 2>&1`, json to `$O/json/soap_wrist_$PART.json`, as job 54.

| Part | Units (`SWPARTS`) | Job 62 time of the same work |
|---|---|---|
| A1 | outboard fork-leg cover vs forearm, first half of pitch; vs gripper | finished |
| A2 | outboard fork-leg cover vs forearm, second half of pitch | finished |
| A3 | inboard fork-leg cover + the four fork-leg screws vs forearm | not run in job 62 (job 53's stood); run now: new arm file, all parts on one script |
| A4 | outboard fork-leg cover vs head, wrist yaw first half | 911 s |
| A5a | the same row, third quarter of wrist yaw | job 62's A5 (second HALF) did not finish in 95 min |
| A5b | the same row, fourth quarter of wrist yaw | see A5a |
| A6 | inboard fork-leg cover + screws vs head | 3943 s |
| A7 | cables, slide-off, park | finished |
| B1 .. B4 | head vs fork, quarters of wrist yaw | 1814 .. 2715 s |
| B5 | head vs gripper, forearm, park | finished |

**A5a / A5b and the time limit.** The second half of that row never finished, so its cost is unknown; two quarters may still not fit. Each part pushes its growing log every 20 minutes. If `A5a` or `A5b` is not past its last `sweep1 ... tree ... done` line at 80 minutes: let it be cut, and re-launch that quarter as two eighths with `SWUNITS`: for A5a `SWEEPS=A5c SWUNITS='L5@CV4_out#5/8'` and `SWEEPS=A5d SWUNITS='L5@CV4_out#6/8'`; for A5b `#7/8` and `#8/8` (names A5e, A5f). Then give the aggregate `--drop A5a --plan A5c=L5@CV4_out#5/8 --plan A5d=L5@CV4_out#6/8` (and the same for A5b). The aggregate checks that the pieces tile the row; it fails otherwise.

## Aggregate (after all parts; any machine, no CAD, seconds)
With all `out_<PART>` folders under one root: `python3 $J/inputs/agg17.py <root> --script-md5 7de681db --arm-md5 c76f0c66 --export <root>/out_C/export65.json > <root>/agg17.log; echo "rc $?" >> <root>/agg17.log`. Last line `AGG17 ... all_true True/False`; every reason is an `AGG17 FAIL` line. It fails if a part has no JSON, ran other units than assigned, did not reach its end, has a False gate, if a gate was evaluated by no part, or if the STL wall probe is not ok. **Only this line is the verdict of job 65.** `cables_ge_3_incl_excluded_loops` is printed as information and is expected False with the 12-14 clouds.

## SUMMARY.txt: also grep (every part)
`FLOORSLOT`, `TWOLINE`, `STACKLAP`, `LAPCORNER`, `SEATEXEMPT`, `CABLE INPUTS`, `cables: rows left out`, every `DECLARED EXCEPTION`, `GATES part`, `halves overlap`, `clamp (K-CLAMPSOLID1)`, `exact home overlaps`; part C also `STLWALL`, `EXPORT65`, every `HEAL`, the lid lines as job 62.

## FINAL MESSAGE: also
The `GATES part` line verbatim (every part). Part C: the `TWOLINE probe ... min wall per seat` line, the four `STLWALL` minimum walls, `LAPCORNER`, the `FLOORSLOT edges` line, the step 2b lines (comparison build without the fork roof) and the two picture lines of step 5b, the count of `DECLARED EXCEPTION` lines. Part A7: the `cables: rows left out` line and `cables_ge_3_incl_excluded_loops`.

## Expected (hand numbers; nothing of rev 17 has run)
- `NOTE arm: KP_J5 has no T4u plate (rev A keeper)`: expected, harmless (three numbers of a withdrawn part).
- `FLOORSLOT x 629.95 .. 637.50, y -8.30 .. 8.30 ... measured in the floor slab ...: (631.25, 636.2, -7.0, 7.0) | plausible True`; `FLOORSLOT edges`: 1.3 on every edge, corner 1.3, opening 7.55 x 16.6, area 125.3, four gates True. A line `FLOORSLOT MEASUREMENT IMPLAUSIBLE` = gate `floor_slot_measured` False = FINDING (the hand numbers are still built).
- Lap nuts: rear `land 1.0`, `land_left_by_the_clip 1.0`, `gap_tongue_to_R_floor 0.2`, `R_floor_pocket 0.55`, `seat_under_head 0.9`, `pad_under_floor 0.65`, `roof 1.9`, `block_height 5.55`, `nut_z [249.89, 252.29]`, `ISO 7380 M3 x 6`, `thread_through_nut 1.5`, `corner_relief ... radius 28.341`; front `land 1.0`, `land_left_by_the_clip 1.0`, `gap 0.2`, `seat_under_head 1.2`, nut and screw as job 62.
- `TWOLINE`: new entries `ring round the head recess ... 1.0` and `wall beside the nut slot at the relieved mouth corner ... 0.848`; `below 0.84: {}`, ok True.
- `TWOLINE probe`: the four fork-leg seats `>= 0.835 on every ray with a wall`; the lap lands 0.98 .. 1.00 (rear and front), lap seats 0.88 .. 0.90 (rear) and 1.18 .. 1.20 (front). **The head top-tie seat has never been probed: no expected number.** `seat_wall_probe_ok` False there would be a real thin wall at an unchanged feature: report the `TWOLINE probe head top tie seat` line.
- `STACKTOL` (need 1.0 unless said): `lap_rear thread past the nut: screw -0.29, seat +0.2` 1.01; `lap_rear tip to B5: screw +0.29, seat -0.2` 1.41 (job 62: 1.16); new: `lap_rear ... gap OPEN` 1.01, `gap CLOSED` 1.11, `thread into the nut at the start` 3.16 (need 1.5), `tip to B5, gap CLOSED` 1.11; `lap_front ... OPEN` 1.11, `CLOSED` 1.21, start 4.86 (need 1.5), tip (to the J6 can) about 6.2 if printed. Fork-leg rows as job 54.
- `halves overlap mm3` 0.000000; shrunk both 0.000000 (job 62: 0.004 at the rear lap corner); clamp 0 at 0.2 / 0.4 / 0.5. `LAPCORNER` nominal about 0.29, `CV5_R shrunk` about 0.11.
- `exact home overlaps`: the gate is now 0.001 mm3 per pair (was 0.01). Pairs that touch on a seat may read a few 0.0001: if `exact_home_overlap_none` is False with volumes under 0.01, report the pairs; that is a finding about the new gate, not a crash.
- `ROOFBLEND (rev 17, look only) on False steps {}`: expected (off).
- Step 2b (`FORKROOF=0`): CV4_out one valid solid, roughly 3 400 mm3 less than the default (slab about 2 700, riser, feet, skirts, rib; hand estimate); its own row loses the roof feet / rib seats; no `STACKTOL roof underside` row; nothing else differs. Never run.
- `STLWALL` on the rev 16a STLs (run here with numpy): CV5_R min 0.798, CV5_L min 0.798 outside the crush-rib boxes (the ribs read 0.6 and are declared boxes), CV4_out 22 and CV4_in 17 readings of 0.70 = the old boss rings. Rev 17: all four `min_wall >= 0.78`, `under_need 0`, `stl_walls_ok True`.
- Volumes against job 62: CV4_in about + 40 mm3 (two bigger bosses); CV4_out about + 40 (two bigger bosses; roof unchanged); CV5_L about + 45; CV5_R about + 10.
- Own rows of the fork-leg covers against the J5 keeper: by hand on the keeper-A STL, the roof underside is 3.00 over the keeper top (1.35 over its screw heads if they are still M3 button heads on the strip top); no foot, skirt or boss is within 9 of it. The head at home is 6.3 from it; the yaw sweep (B1 .. B4, row `KP_J5`) has no hand number for keeper A (job 62 read 3.07 with the old keeper).
- Head against the fork (B1 .. B4): the rear pad is now 0.65 under the floor (was 0.4), the rear screw head 0.25 lower. Nothing of the arm is under the head floor within 33 of the yaw axis at home (job 62 arm mesh). Watch `neighbours_ge_2` and the park row in B5.
- `DECLARED EXCEPTION` lines: about 12 in part C, plus one per excluded cable row in A7 (expected there: loop J5u about -3.06 against the outboard fork-leg cover, -1.64 against the head; loop J6u 0.39; with the 12-14 clouds). `cables_ge_3_incl_excluded_loops False` is expected and is not part of any all_true.
- `hood_riser_exit_ge_15` still measures to the old keeper's riser exit point: with keeper A the number only shows the roof did not move (declared).
- As in job 62: `soap_forearm.py` rc 1 at the cqw import; `all_true_lid False` only for `lid_lifts_off_with_fork_covers_on` (if the old lid runs at all on this arm).
