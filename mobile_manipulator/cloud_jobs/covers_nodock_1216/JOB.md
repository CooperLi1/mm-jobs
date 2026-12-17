# Cloud job covers_nodock_1216 r7b (self-contained): rebuild and check the covers26 BASE and COLUMN covers, robot #1 "no dock" variant

**Owner:** covers session, for main. Date: 2026-12-16 evening (r2 late evening: column folded in, so main runs ONE job).
- Runs from a clone of the job repo: the clone root holds `mobile_manipulator/cloud_jobs/covers_nodock_1216/`. No other mirror content is needed.
- **Self-contained:** everything the steps read is in `inputs/`: 365 files (384 on disk, because 5 files are split into 9 MB parts), 217 MB. No file on disk is over 9 MB. MANIFEST.txt lists every file's md5 (for a split file, the md5 of the joined file); run.sh checks all of them before anything runs.
- Change no design sources. Write only under `mobile_manipulator/` of the clone. Outputs go to this folder's `out/`.

## r7b (2026-12-17): one fix after r7
- r7 fitting (run 50125231789) had 2 new OTHER hits: base_ML / base_FL in fit and in service. The lowered deck flap kept its bottom 0.5 over the front shell's post-collar island at (165, 200); the clearance holes started 1 below the deck top. Both sides had it (6.7 mm3 each).
- `base.py` deck_flap: the 2 holes now start below the lowered flap. Local exact check: base_ML/FL and base_MR/FR intersections are empty. Expect fitting OTHER hits back to r6's 4.

## r7 (2026-12-17, covers session): smoothing (user "1-3 is fine") + e-stop blank kept
Same command, steps and gates as r6. Source changes (4 files, md5s in MANIFEST.txt):
- `options.py`: new switch `COVERS_SMOOTH` (default `r7`; `none` = the r6 shapes). run.sh unsets it like the others.
- `prims.py`: new node `Fin` (CadQuery fillets on a node; the light point test stays the node's own).
- `base.py`: PC cap roof edges R4, flange blended into the box R5, rim R1.2, flat d9 head seats (fillets made on the solid outer shape, then cavity / groove / holes cut); middle-shell deck flap lowered flush into a 2.0 rebate in the front / rear deck, capillary groove moved into the rebate floor; R3 on the deck's inner edge along the well opening (front and middle shells).
- `column.py`: tier front-lip ends R3 and the +Y band's ends fully rounded; crown rear camera bay with equal R10 top / vertical rounds (was R20 over R10: ran out to a point) and blended into the crown R6; e-stop blank back in by default (option c is not possible: the frame's tongue hangs 20 into tier 3, so the frame is lowered in, and its cut-out is what clears the lift's e-stop bracket).
- Local (Mac) builds: every changed part valid, 1 solid; tiers -1.4 cm3 each, shells -0.1 .. -1.5 cm3, PC cap +0.7 cm3, crown 801.5 cm3 (r6 804.0).
- Watch: fitting OTHER hits should stay the 4 middle / rear seam laps; check_column (crown internals vs the new bay); fea_base deck cases (the rebate leaves 3.0 of deck, 2.0 under the groove).

## Command (from the clone root)
```
bash mobile_manipulator/cloud_jobs/covers_nodock_1216/run.sh; echo rc $?
```
**Toolchain:** start the cloud prompt with the CLOUD_JOBS.md install line. It **must include the FEA extras**:
```
apt-get update -qq && apt-get install -y -qq libgl1 libglu1-mesa libxrender1 libxcursor1 libxft2 libxinerama1 libxi6 libxkbcommon0 libsuitesparse-dev xvfb && python3 -m pip install -q "cadquery==2.8.0" "gmsh==4.15.2" scikit-fem meshio numpy scipy vtk pyamg scikit-sparse
```
- Python is `$CQ_PY`, else `python3`. FEA uses `$FEA_PY`, else the same Python.
- run.sh puts `cloud_jobs/v2_gripper/inputs/cqw_pkg` (bundled) on PYTHONPATH.
- `STAGE_ONLY=1 bash .../run.sh` only stages and md5-checks the inputs, then exits 0.
- **Exit:** 0 only if every step rc is 0 and every gate passes. 1 otherwise. 2 on bad inputs.

## What it runs (cwd `cad/enclosure/covers26`, `COVERS_DOCK=none` exported, the other COVERS_* switches unset = approved defaults)
1. **Stage:** copy `inputs/` to the repo paths, join `*.part_*`, md5-check all 365 files. **Exit 2 on any mismatch.**
   Then the **stale-output trap** deletes every base AND column output an earlier run could leave: m_base_*.npz, base STEPs/STLs, build/check_base, fitting.*, fea_base.json, out/print, base renders; every `m_column_*.npz` except the 3 Onshape print masters (`*_onshape.npz`, from inputs/), every column STEP/STL, x_tube.step, build/check_column. So a failed part cannot fall back to an old solid or mesh.
2. **Preflight:** `dock_none` gate (options.DOCK is none, no guard_L/R in base.parts()); `fea_env` (gmsh, skfem, pyamg, CHOLMOD import).
3. `exact.py build base` → gate `build_ok` (all 11 base parts present, every row `ok` and `valid`).
4. `exact.py check base` (boolean pairs on the STEPs, light static + sweep on the built solids).
5. **New in r2:** `exact.py build column` → gate `build_column_ok`:
   - every part of `column.parts()` + `column.internals()` is in out/build_column.json (17: tier_1/2/3, **skirt** (new 12-16, z 262..281.6 under tier 1), **estop_plate** (r3, 12-16 night: 1.0 face plate replacing the lift's yellow e-stop ring, user-approved; ctx.lift() drops estop_ring), front_panel, foot_bracket, C4_+Y, C4_-Y, crown, shroud_front, shroud_rear, estop_frame, estop_blank, mic_disc, led_rail_+Y, led_rail_-Y);
   - every row `ok` and `valid`; `skirt` is in column.parts();
   - every built part has a fresh `out/m_column_<part>.npz` (fitting.py silently falls back to a voxel model when a mesh is missing, so a missing mesh fails here). C4_+Y / C4_-Y are existing metal parts (Ext, no build fn): ok with no mesh, as before.
6. **New in r2:** `exact.py check column` (boolean pairs on the column STEPs; light static + slide + sweep on the built solids, with the fresh base meshes as context).
7. `fitting.py` → out/fitting.json (assembly and service of every cover). **Base and column meshes are both fresh** from steps 3 and 5 (tier_1 is fitted together with the skirt); only the carriage meshes come from inputs/.
8. `fea_base.py` (14 cases × ±Y = 28 rows). Skipped (and the job fails) if `fea_env` failed: without CHOLMOD, fea_core falls back to AMG-CG, which gave garbage on 12-12.
9. `print_files.py`, then `draw.py base` (under `xvfb-run -a` when there is no DISPLAY).
10. Copy outputs to `out/` and write `out/RESULT.txt` plus `out/RESULT_parts/`.

## Expected outputs (all in this folder's out/)
- `RESULT.txt` and `RESULT_parts/part_kk.txt`; `rc.txt` (one line per step / gate); every step / gate log (`stage, dock_none, fea_env, build_base, build_ok, check_base, build_column, build_column_ok, check_column, fitting, fitting_hits, fea_base, fea_cases, fea_limits, print_files, draw_base`).
- **Base:** build_base.json, check_base.json / .log, STEP + STL of the 11 base parts (base_FL/FR/ML/MR/RL/RR, dome_L/R, pc_cap, well_tray, cb1_hood).
- **Column:** build_column.json, check_column.json / .log, x_tube.step, STEP + STL of the 14 built column parts (tier_1/2/3, skirt, front_panel, foot_bracket, crown, shroud_front, shroud_rear, estop_frame, estop_blank, mic_disc, led_rail_+Y, led_rail_-Y).
- fitting.json, fea_base.json, build_src.json, PRINT.md, `print/{H2S,P1P}/<part>.stl` for every base and column part that has one, base renders (base_*.png, part_<base part>_*.png).
- RESULT.txt sections: header + rc lines, dock_none, fea_env, build_ok, `-- check_base`, **`-- column`** (build_column_ok + check_column overlap / bodies / slide / sweep / fail lines), `-- fitting`, `-- fea`, `-- print` (Hours, base / tier / skirt rows), `-- draw`, file list.

## Time [E]
| step | estimate |
|---|---|
| stage + md5 | under 1 min |
| build base | 2 to 5 min (12-12 cloud: 1 min 19 s; Mac 12-12: 3.6 min) |
| check base | 15 to 45 min (not timed before; full base electronics mesh, 7.3 M triangles, as context) |
| build column | 15 to 30 min (not timed alone; covers_rebuild_1215 gave about 1 h for build + check column on clipped context) |
| check column | 30 to 60 min (full, unclipped context meshes here, so likely slower than 1215) |
| fitting | 10 to 20 min (12-14 ltnotch: 15 to 17 min) |
| fea_base | 8 to 15 min (12-12 cloud: 12 one-side cases in 4 min 10 s; now 28 rows) |
| print_files + draw base | 3 to 6 min |
| **total** | **about 1.5 h to 3 h.** If the worker has a 3 h limit, this is near it: say so in "ND deviations" rather than dropping a step. Peak RSS about 4.6 GB in the 12-14 fitting runs. |

## Gates (each is a line in out/rc.txt)
| line | pass |
|---|---|
| dock_none | DOCK none; no guard_L/R in base.parts() |
| fea_env | gmsh, skfem, pyamg and sksparse.cholmod import |
| build_base | rc 0 |
| build_ok | all 11 base parts present; every row `ok` and `valid` (ok = valid, 1 solid, closed mesh, same as light, H2S spare ≥ 3) |
| check_base | rc 0 |
| build_column | rc 0 |
| build_column_ok | all 16 column parts present (incl. skirt); every row `ok` and `valid`; every built part has a fresh m_column npz |
| check_column | rc 0 |
| fitting | rc 0 |
| fea_base | rc 0 |
| fea_cases | all 28 rows present (14 cases × ±Y); every disp and vm finite; no disp over 100 mm (solver garbage) |
| print_files, draw_base | rc 0 |

**Reported, not gating** (design results for main to read):
- **`fitting_hits`:** every fitting/service hit, split into EXPECTED (base_RL / base_RR against the J1 / BMPP standoffs, still in the Base asm context but not fitted on robot #1, so they sit inside the closed rear skin at x -402.5..-399.5) and OTHER.
- **`fea_limits`:** the exact.py gate limit (disp > 10 mm or vm > 25 MPa at 50 N, hems not counted). Each case is marked OVER / ok / hem.
- **check_base / check_column:** the overlap, static bodies, slide and sweep lines are quoted in RESULT.txt. The J1 / BMPP standoffs may show up in check_base too, inside base_RL/RR, for the same reason.

## What's in inputs/ and how it was found
**Sources (all equal to the live Mac files at r2 staging):**
- every non-backup .py in covers26, column_v2 (+ audio_prop, crown_av, crown_int), base_v2, carriage_v2 (+ ledge), carriage_v1, cad/lift, cad/common, plus cad/params.py and cqw_pkg;
- `cad/review/fea/fea_core.py` (fea_base.py imports it);
- `covers26/stage_splash.sh` (exact.py srcsum() reads it, LESSONS C-IMPORTCLOSURE2).

**Data:**
- **Base context:** `electrical/packaging/harness/out/mesh_base_optB.{npz,json}`; `base_v2/cache/{base.npz, wheels.npz, enc.pkl}`; `base_v2/out/ledge/spacer_c3.json`; `cad/out/base_plate_hole_table.json` (base_v2/enc_params.py reads it at import).
- **Lift / carriage / crown context:** `electrical/carriage/cache/{lift.npz, sleeve.npz}`; `covers26/cache/{elec.npz, elec.json, lt_102.npz}`; `column_v2/cache/fixed.pkl` (column.py's fixed-part meshes, incl. C4); `column_v2/crown_int/out/tess_r3.pkl`.
- **Added in r2 for the column build:**
  - `column_v2/audio_prop/ref/lift53d_top.brep` (ci_r3._lift_solids(), called by crown_new(): the crown e-stop walls are relieved around the lift top);
  - `cad/out/base_calcs.json` (lift/params_lift.py reads it at import, via col.py; without it params_lift silently uses PROVISIONAL compliance values);
  - `cad/arm/out/kinematics.json` (carriage_v1/geom.py reads it at import; not on this job's traced path, bundled as covers_rebuild_1215 did, LESSONS C-IMPORTCLOSURE1 repeat).
  All three have the same md5 as in the covers_rebuild_1215 bundle, whose r4 cloud run built all 13 column meshes (build_ok + clip_guard rc 0).
- **Built meshes of the modules this job does not rebuild:** `m_carriage_{collar, curtain, deck_guard_L/R, lid, mast_boot, shell_L/R}.npz`; the 3 Onshape print masters `m_column_{crown, shroud_front, shroud_rear}_onshape.npz` (print_files prints those three from them, 12-15 main); `covers26/out/slice/summary.json`.
- **Removed in r2:** the 13 built 12-13 `m_column_*.npz` meshes. The job rebuilds them; a stale copy would hide a failed column build (LESSONS K-STALEMESH1).
- **Not clipped:** all context meshes are whole, split into 9 MB parts.
- **Left out on purpose:** every old base / column output; the guard_*_onshape meshes (no guards with DOCK none); the Pololu STEPs and j1leads_rot102_rise2.json (only sleeve2.py / lead_sweep.py read them, not run here); lift/out/fov_*.step and the lift e-stop vendor STEP (only col.frusta() / col.fixed_parts(), which column.py does not call: it reads fixed.pkl); audio_prop/ref col_*.brep and the vendor xvf3800 brep (only prop.crown_mod(base=None) / prop.board(), reached from ci_r1/ci_r3.parts(), which the column build does not call).

**Closure (r2):** an AST import scan from exact, column, light, fitting, fea_base, print_files, draw, gaps and tools (31 modules, all bundled; no new imports from the 12-16 skirt edits), plus a grep of every quoted data-file literal in those modules, each marked bundled / written by an earlier step / not on this job's path (list above). The column build was not executed on the Mac (no heavy jobs here); its file needs were traced by call chain (column.py → col.handle / rf_bracket, ci_r3.crown_new → R2/R1.crown_new + _lift_solids, ci_r3.R2.rail, cams) and cross-checked against the covers_rebuild_1215 bundle that built the column in the cloud.

## Return: text only
- run.sh writes `out/RESULT.txt` and splits it into `out/RESULT_parts/part_kk.txt`. Each part is under 1300 characters and starts with "ND part k/N".
- **Post every part as its own message, in order, verbatim.**
- **Then post one last message, "ND deviations"** (under 1300 characters): any setup step you added, any rerun, any gate that failed and why, and the wall time. Write "none" if nothing differed.
- Also commit `out/` to the job branch `cloud/covers_nodock_1216` if the worker can push: logs, JSONs, the base and column STEPs/STLs, x_tube.step, print STLs, PRINT.md, base renders.

## Key source md5s (all also in MANIFEST.txt)
- base.py 386339b7; column.py b04895ab; options.py d64e20c8; fitting.py 219a41c9; light.py f3735de9; print_files.py ee8f07b2; gaps.py 07627941; tools.py 7319bf4c;
- exact.py ddb80e12; fea_base.py b469a103; draw.py 7c61eae2; col.py b550cadf; fea_core.py d69021c6.


## r3 (12-16 night)
- column.py d0a6f3a0: + estop_plate (Ext part, 1.0 mm, in the old ring's plane under the same nut). ctx.py dde58e82: the lift context no longer includes `estop_ring` (replaced). run.sh CP list + estop_plate. Nothing else changed.

## r4 (12-17)
- r3 (run 49992916350) result: base 11/11, check sweeps 0 bad, fea_base 28/28; build_column_ok failed only on estop_plate (no print_files.DOWN entry -> KeyError). Fitting: the skirt's lower edge met the domes + 3 carriage cable ties on tier 1's lift-out (236) and the well tray's rear lip on its way in (140).
- Fixes: print_files.DOWN['estop_plate'] (tilted plate, face-normal turn); estop_plate recentred on the Onshape ring (-99.415, 70.0, 1301.025), bore 22.4; fitting/light: tier 1 + skirt lift 262, tray slides in at 115 (both clear in a local test on the r3 meshes).
- Simplify (user "can u also simplify cover geometry", main approved items 1-3), options.py defaults HOOD=merged, SCREWS=fewer: CB1 hood printed onto base_RR (base parts 11 -> 10, no hood screws); one M4 per base side seam (z 226); one M4 per side per tier seam (x 82).
- New gate fea_joint_ok: x_export.py + fea_joint.py with one seam screw (gating: every 'near the front edge' case touches at >= 25 N, bracket <= 128 MPa) and with two (fea_joint_all.json, info). 12-13 baseline: 29.7 / 27.2 N.
- Expected: build_base 10 parts (no cb1_hood), build_column 17 incl. estop_plate ok, fitting 'OTHER hits' 0 apart from the base_ML/base_RL, base_MR/base_RR seam laps (as r3).

## r5 (12-17)
- Same as r4, plus options.py SPLASH=spill (default). User 12-16 late: "dont need to worry abt rain, but maybe spill" (main: keep spill features from the tray and the top, drop rain / side-splash-only ones).
- Dropped: the CB1 hood (F5, incl. the r4 merge into base_RR) and the e-stop blank (F8), plus its 2 pilots in the e-stop frame. Base 10 parts, column 14; screws base 30, column 40 (local).
- Kept (spill paths from the tray and the top, or dust too): F1 base louvers, F2 well tray pan / dams, F3 deck shingle + PC dam, F7 crown louvers + mic drip rings, F10 lid skirts + lead grommets, F11 mast rim + boot, F12 lid lap ring, F13 carriage exhaust louvers, lid drip lip under the tray notch.
- Expected: build_base 10 (no cb1_hood), build_column without estop_blank, fitting / fea gates as r4.
- r4 (run 50011048997) read: everything passed except fea_joint_ok and fea_base.
  - fea_joint: the r4 gate modelled all-sparse tiers (E x 0.6 everywhere), not the 12-13 baseline method, which puts the 100 % infill zone at E x 1.0 via fea_zone.py. On that sparse model even 2 screws give 20.6 / 17.4 N, matching DESIGN_NOTES' "18-21 N with 15 % infill". 1 screw is ~20 % softer (16.4 / 13.8 N), which predicts ~22 N on the printed model, below 25.
  - Decision: tier seams keep 2 M4 per side (options TIERSCREWS two; Onshape already has them). The r5 gate runs the printed-zone model (FJ_TIER=x_tierA2_r FJ_ZONE=x_tierA2_z), with the all-sparse run kept as info.
  - fea_base asserted 4 +Y side-seam screws; it now expects 2 x len(SIDE_ZZ) (base side seams: 1 M4 each, OPT.SCREWS fewer). fea_cases / fea_limits now get their input.
- Expected r5: fea_joint_ok near-front cases at >= 25 N (about 29.7 / 27.2 as 12-13 unless the 12-16 skirt seat changed tier 1), fea_base 28/28 with 1 side-seam screw, base 10 parts, column 14.

## r6 (12-17)
- r5 (run 50016941527) read: builds, sweeps, fitting (only the expected standoffs + seam laps) and fea_joint (printed model, 2 tier screws: 29.7 / 27.2 N, the 12-13 baseline exactly) all ok.
- r5 base skin (fea_limits, then info only): 1 M4 per base side seam fails. 10 non-hem cases are over 10 mm / 25 MPa, e.g. "rear corner, low" 12.3 mm / 101 MPa vs r3 (2 screws) 3.0 / 10.0, and "rear" 17.9 vs 7.1 mm. r3 had every case within the limit.
- Change: options.py SCREWS default back to 'all' (2 M4 per base side seam, z 226 + 125). Simplification 3 is dropped entirely: tier seams were already back to 2 in r5.
- fea_limits is now a gate (no non-hem case over 10 mm / 25 MPa).
- Expected: base 10 parts / 34 screws, column 14 / 44, fea_limits within limits (about the r3 values), everything else as r5.
