# REVIEW: TI R2 corners + cloud job covers_rebuild_1215 (adversarial, read-only, 2026-12-15 night)

Exact OCC on the exports in `cad/enclosure/carriage_v2/ledge/out/onshape/`: TI / MB / PL from 22:49, LP / BH from 20:20-20:43, KIT_mast. The scripts are in the scratchpad (p1-p3.py).

## Part 1: TI mast-opening R2

**OK: the corners really are R2.** On the top and bottom faces, TI has arcs r 2.000 with centres (254.825, +-33.0) and length 3.142 (a quarter circle). They are tangent to the rear edge x 252.825 and to the side edges y +-35. Both sides are symmetric.

**OK: overlaps (exact distance / intersect volume).**

Every part is 1 solid and valid.

| pair | distance | overlap |
|---|---|---|
| TI x MB | 0 | 0 |
| TI x PL | 0.10 | 0 |
| TI x KIT_mast | 3.00 | 0 |
| TI x BHa / BHb | 0.50 | 0 |
| MB x KIT_mast | 0 (line contact) | 0 |
| MB x BHb | 0.50 | 0 |
| MB x BHa | 1.59 | 0 |
| BH x LP and LP x KIT_mast | 0 | 0 |

- INFO, studio-only PL: PL overlaps MB by 7173 mm3, KIT_mast by 1180 mm3 and BHb_L by 90 mm3. This is fine only if PL never goes into an assembly, BOM, print list or order next to the mast / BH. Confirm it is excluded.

**OK: MB still fits round the mast.**
- At deck height the mast section is x 255.82..291, |y| <= 32 (the same from z 797 to 810).
- MB is a frame 3.0 wide all round (outer 252.82..294 x +-35, hole = the mast section) and touches the mast with 0 overlap.
- The R2 trim takes nothing from the mast side. The arc stays >= 3.0 from the mast (TI to mast min 3.00).

**OK (marginal): the 3.0 TI web is acceptable for 3 mm laser-cut acrylic.**
- The web runs between y 35 (opening) and y 38 (the straight edge of the lead-plate cut-out). It is <= 3.5 wide for about 9.5 mm (x about 254.3..263.9).
  - At its -x end it widens through the R2 arc.
  - At its +x end it widens through the cut-out's R13 end.
- Width = 1.0 x thickness. It carries no fastener or load, and it now has no sharp notch at either end.
- Handle TI flat: do not lever it over the mast.

**SHOULD-FIX (minor, optional):** the opening's FRONT corners at (294, +-35) are still sharp inside corners. The webs there are wide (> 8 mm), so the risk is low. If TI is touched again, add R2 there too, with MB / PL trims to match.

**Moving the opening to |y| 34 (MB / PL shrunk 1 mm): not advised now.**
- Web gain: the web becomes 38 - 34 = **4.0**, not 3.5 as DESIGN_NOTES says. Re-check that figure.
- MB cost: the MB side walls beside the mast flanges (y 32 -> 34) drop from 3.0 to **2.0**, over x 255.8..291 (about 35 mm long, 3 mm tall).
  - With the SCS flange-position tolerance (about +-0.25..0.5) and the laser kerf, the worst case is about 1.5.
  - In foaming TPU this still prints (about 4 lines), but it is a floppy, tear-prone strip, and acrylic-to-steel at the flange tips is then only 2.0 nominal.
- The cut-out cannot shrink instead: the AT06 section clears it by only 0.15 (S5).
- Verdict: keep |y| 35 + R2. It is not worth a 4-part re-port (TI / MB / PL + checks) before the order.

## Part 2: cloud spec covers_rebuild_1215

Already OK:
- The inputs match MANIFEST.txt, and the source md5s in JOB.md match the files on disk.
- No input is over 10 MB.
- The covers26 / column_v2 side reads the same files that covers26_s5b read successfully (all in the ltnotch bundle or this bundle).
  - col.py `frusta()` (cad/lift/out listdir) is never called.
  - cqw_pkg is mirrored (200 KB).

### BLOCKER
1. **MISSING `/Users/yl526/helpfulcad/mobile_manipulator/cad/arm/out/kinematics.json`** (11.8 KB). It is not in the mirror (out/ is pruned) and not in any bundle.
   - Read path: `g2.py` line 5 exec-loads `carriage_v1/geom.py`, whose line 8 runs `KIN = json.load(open(CAD/arm/out/kinematics.json))` at import.
   - Every carriage_v2 import chain therefore dies with FileNotFoundError before anything runs: `sleeve2.py B`, `ledge/lead_plate.py` and `compare_lp.py` (via lead_plate -> g2). That is 3 of the 7 steps.
   - covers26 never imports g2 (only a comment), which is why no earlier cloud job hit this.
   - Fix: bundle it as `inputs/cad/arm/out/kinematics.json` and add its md5 to MANIFEST.txt.

### SHOULD-FIX
2. **print_files will write an incomplete PRINT.md.**
   - It loops base / column / carriage and silently skips any part whose `out/m_carriage_*.npz` is missing (`os.path.exists` -> continue). No bundle has them, and this job does not build the carriage, so shell_L/R, lid, deck_guard_L/R, curtain, collar and mast_boot drop out without an error.
   - It also deletes the out/print STLs first.
   - Fix: either bundle these, or mark the cloud PRINT.md "column only, do not replace the local one":
     - `/Users/yl526/helpfulcad/mobile_manipulator/cad/enclosure/covers26/out/m_carriage_{shell_L,shell_R,lid,deck_guard_L,deck_guard_R,curtain,collar,mast_boot}.npz`
3. **Stale-output trap.**
   - The ltnotch staging copies old `covers26/out/{crown,shroud_front,shroud_rear,front_panel,foot_bracket,tier_*}.step` and `m_column_*.npz` into out/.
   - If one part fails in `exact.py build column` (the error is caught per part, rc stays 0), `check column` checks the OLD solid, and run.sh copies the old STEP back as a result.
   - Fix: after staging, `rm -f out/m_column_*.npz` plus those column STEPs. Or make RESULT.md fail on any `ok: false` / `error` in build_column.json.
4. **run.sh always exits 0** (its last command is `cat rc.txt`), so `echo rc $?` in JOB.md means nothing. Add a final step: `! grep -v ' rc 0$' "$J/out/rc.txt"` (exit 1 if any step failed).
5. **Sources are not md5-checked in run.sh**, only the inputs.
   - The mirror worktree (hm_robot_order1) still has the pre-BS1 `column_v2/col.py` (3-line diff) and no `cloud_jobs/covers_rebuild_1215/` yet.
   - Run `handoff/github_sync.sh` before launch, and have run.sh check the JOB.md source md5s (K-CLOUDSYNC1).
6. **Silent degrade, does not affect geometry.** `cad/lift/params_lift.py` `_base_fe()` reads `cad/out/base_calcs.json`, which is not mirrored, and falls back to PROVISIONAL compliance.
   - Optional bundle: `/Users/yl526/helpfulcad/mobile_manipulator/cad/out/base_calcs.json`.
7. **JOB.md "Import closure" is incomplete** (C-IMPORTCLOSURE1). It leaves out `carriage_v1/geom.py`, `cad/params.py`, `cad/common/holes.py` (all mirrored .py) and the kinematics.json that geom.py opens.

### OK
- **run.sh bash:**
  - `set -u` is safe (`${PYTHONPATH:-}`, `${DISPLAY:-}`).
  - The `exit 2` inside `stage()` stops the whole script.
  - The split-file join and the MANIFEST `while read m f rest` (the SPLIT columns go into `rest`) are correct.
  - An empty `$X` drops out of the draw command, and `xvfb-run -a` splits into 2 words.
  - Every out dir is created (`$J/out`, carriage_v2 `out` and `ledge/out`, covers26 `out` and `renders`; print_files makes out/print).
- **compare_lp.py:**
  - The paths are absolute from `__file__`, so it does not depend on cwd.
  - The sys.path order (ledge, then carriage_v2) is right.
  - `.val()` on 1-solid exports is fine, and so are the z shift of -784.45 and the scale guard.
  - The drill-tip test is consistent: a 118 deg tip under a d2.8 pilot whose floor is at dz 4.5 gives a cone at dz 3.66..4.5 of 1.72 mm3, inside < 2.0 and inside dz 3.6..4.6, centred on M3_TOWER.
  - It writes `$J/out/compare_lp.json`.
  - Note: 1.72 is close to the 2.0 limit. A coarser tip angle in Onshape would still pass, but a pilot drilled deeper would not.
- **lead_plate.py:** it needs `carriage_v2/cache/lift.npz` (bundled) through `scene2.lift()`.
- **sleeve2:** its vendor STEPs (bundled) are reached relative to carriage_v2, are wrapped in try/except, and PS11 is off.
- **Other covers26 reads:** elec, lt_102, tess_r3, base / wheels / enc / fixed pkl, harness mesh, spacer_c3.json, slice/summary.json, lift53d_top.brep and j1leads json are all in the two bundles.
