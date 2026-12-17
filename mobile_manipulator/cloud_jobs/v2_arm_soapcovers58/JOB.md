# JOB v2_arm_soapcovers58: wrist covers rev 16 (soap_wrist.py ad0a266b, arm 96658724): build, gates, healed STEPs, pictures; TWELVE parts (`C`, `A1`, `A2`, `A4` .. `A7`, `B1` .. `B5`; NOT `A3`)

**Owner:** the arm covers session (wrist worker). Not launched by the author: main launches. One bundle, twelve sessions started together on 2-core runners, each with `PART` set.

`soap_wrist.py` rev 16 has NEVER run (written without a CAD kernel: `ast.parse`, pyflakes, numpy hand checks). It is rev 15a (a94cb845, passed jobs 53 / 54) plus three geometry changes and one new gate. Notes: `cad/v2_arm/arm_covers/out/wrist_rev14_notes.md`, section rev 16.
1. Head floor slot closed down to the bottom keeper's tongue (8.1 x 16.6, was 17.5 x 20). Log line `FLOORSLOT`.
2. Rear floor captive nut: a 0.3 pocket in the R half's floor with a rectangular pad under it; land 1.0 under the nut. Log lines `TWOLINE`, `STACKTOL`, `CV5 halves valid ... lap nuts`. New gate `seat_walls_ge_0p84`.
3. Fork roof: front rib, rear skirt and side skirt under the outer end of the roof slab (y 50 / 52.5 out to the leg cover). `ROOF4D ... skirts` in the `CV4 roof / tunnel valid` line.
4. New `heal58.py` after the export: a healed second STEP per wrist part.

**Which parts and why.** Everything in this file is as `cloud_jobs/v2_arm_soapcovers54/JOB.md` below its `---` line (rules, steps, SUMMARY, final message), with job name 58 and the differences listed here. Part A3 is NOT run: its rows (inboard fork-leg cover and the four fork-leg screws against the forearm) read no changed part; job 53's A3 stands. All others read the outboard fork-leg cover (roof skirts) or the head halves (floor slot, pocket pad), or both: A1 / A2 (outboard cover vs forearm, gripper), A4 / A5 / A6 (fork-leg covers vs head), A7 (cables, slide-off, park), B1 .. B4 (head vs fork), B5 (head vs gripper, forearm, park).

## Differences from job 54's text
- `MANIFEST.txt` here; `soap_wrist.py` must be ad0a266b.
- Do not set `FLOORSLOT` or `ROOFSK` (fallback switches, below).
- Fallback switches, only if a build step crashes in the kernel and cannot be patched in 10 minutes, each named in the first line of the final message and never called a pass: `ROOFSK=0` (no roof skirts), `FLOORSLOT=old` (old floor slot). The rear nut pocket has no switch: a crash there is reported with its traceback.
- Part C, after step 3 (`export52.py`), add:
  - 3b. `python3 -u $J/inputs/heal58.py $W/out/soap $O > $O/logs/heal58.log 2>&1`. Writes `$O/step/<name>_healed.step` for each of CV4_in / CV4_out / CV5_L / CV5_R where a healed variant passes (re-read file: 1 valid solid, tolerance <= 0.01, fine-mesh volume within 0.5 mm3 of the build), `$O/heal58.json`, lines `HEAL `, `HEALUSE `, last line `HEAL58 ... heal_ok`. It does not touch the plain STEPs or `export52.py`'s check. Crashes in `heal58.py` may be fixed freely. `heal_ok False` is a FINDING: report the `HEAL` lines of that part, change nothing.
  - 3c. `xvfb-run -a python3 -u soap_wristlid.py > $O/logs/soap_wristlid.log 2>&1` (the lid of job 55 / the coordinator's current file, against the NEW outboard fork-leg cover; copy its json to `$O/json`). Report `row fork side vs lid` and `all_true_lid`.
- Part C pictures: also look at the head from below (`CLOSE_wrist_below` if it exists, else `PART_CV5_R_*`): is the floor opening now a small slot round the keeper tongue only, is the pad under the rear screw a neat rectangle, any hole beside it. And at `CLOSE_wrist_top` / `CLOSE_wrist_iso_rear_out`: is the outer end of the fork roof closed underneath, does a skirt pass through the fork leg or its cover.
- SUMMARY.txt: also grep `FLOORSLOT`, `TWOLINE`, every `HEAL`, `HEALUSE`, `HEAL58`, and from the lid log `SOLID CV3_lid`, `row fork side vs lid`, `row cables`, `all_true_lid`.
- FINAL MESSAGE (C): also the `TWOLINE` line's `below 0.84` dictionary, the `HEAL58` line, `row fork side vs lid` shortened.

## Expected (hand numbers; nothing of rev 16 was run)
- `FLOORSLOT x 629.70 .. 637.80, y -8.30 .. 8.30` with the tongue at x 631.0 .. 636.5, y -7 .. 7. Own row: keeper tongue about 1.3 (need 1.2). Bottom plug envelope 4.8 over the floor.
- Lap nuts: rear `land 1.0`, `land_left_by_the_clip 1.0`, `gap_tongue_to_R_floor 0.2`, `R_floor_pocket 0.3`, `seat_under_head 0.9`, `roof 1.65`, screw `ISO 7380 M3 x 6`, `thread_through_nut 1.5` (as rev 15); front: land 1.0 / 0.85, seat 1.2. `TWOLINE ... below 0.84: {}`, ok True (fork-leg plate seat 0.98).
- `STACKTOL` rows: as job 54 (no seat, nut or screw moved).
- `halves overlap mm3` 0; `halves_clear_with_differential_shrink` True hoped (the tongue has 0.3 beside it and 0.2 under it in the pocket).
- Volumes: CV5_R a little more than job 54 (pad about + 30 mm3, slot about + 170 mm3 over both halves); CV4_out about + 330 mm3.
- Roof skirts by hand: lid screw boss 2.5 (pitch +79), forearm outboard wall 6.5, fork leg top 2.05 (own link, need 1.2), camera loop at the head 3.1 (need 3; this one is tight), rib on the web top 0.2 (declared seat).
- Head against the fork (B1 .. B4): the rear pad is 0.4 under the floor as the old round pad was, but rectangular (x 567.95 .. 578.65, y -14.4 .. -0.3) and up to about 1.5 proud of the curved rear bottom at its rear edge: no hand number, watch `neighbours_ge_2`.
- `HEAL58`: unknown. Job 54: both fork-leg covers carry tolerance 0.1768 from the `R3 round` stage; the cause is not removed in rev 16.
