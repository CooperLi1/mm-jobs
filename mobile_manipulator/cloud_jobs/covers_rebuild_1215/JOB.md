# Cloud job covers_rebuild_1215 (r3, self-contained): rebuild the 12-15 night sleeve2 + column source edits

**Owner:** covers session (local_fb1c24a6), for main. Date: 2026-12-15 night.
- Runs from a clone of the public job repo: the clone root holds `mobile_manipulator/cloud_jobs/covers_rebuild_1215/`. No mm-cad mirror is needed.
- **Everything the steps read is in `inputs/`**: 387 files, 59 MB, none over 50 MB, so nothing is split. All of it is md5-listed in MANIFEST.txt.
- Change no design sources. Write only under `mobile_manipulator/` of the clone; outputs go to this folder's `out/`.

## What it rebuilds
- **`cad/enclosure/carriage_v2/sleeve2.py B`:**
  - K1 cuts moved into g2;
  - S2 USB-C plug envelope and hood notch;
  - mask notch;
  - 4 spare M4 taps.
- **covers26 column:**
  - `column.py` SCS A2–A6;
  - `column_v2/col.py` shroud B1–B3 + BS1.
- Steps:
  - `exact.py build column`, then `exact.py check column` (light static / slide / sweep + boolean pairs);
  - `conn.py column`;
  - `print_files.py`;
  - `draw.py column`.
- The lead plate is gone from V2 (main 12-15): no lead_plate step.

## Command (from the clone root)
```
bash mobile_manipulator/cloud_jobs/covers_rebuild_1215/run.sh; echo rc $?
```
- Standard env (cadquery 2.8.0, numpy, scipy, vtk for draw.py; xvfb-run is used if there is no DISPLAY). **No FEA.**
- run.sh copies `inputs/` to the repo paths under `mobile_manipulator/` and md5-checks all 387 files; exit 2 on any mismatch.
- It puts the bundled `cloud_jobs/v2_gripper/inputs/cqw_pkg` on PYTHONPATH.
- **Exit:** 0 only if every step rc is 0 and every gate below passes; otherwise 1.

## What's in inputs/ and how it was found
**Sources:**
- every non-backup `.py` in:
  - covers26;
  - column_v2, crown_int, crown_av, audio_prop;
  - base_v2;
  - carriage_v2, carriage_v2/ledge, carriage_v1;
  - cad/lift, cad/common;
- plus cad/params.py.

The closure was checked three ways:
1. A transitive AST scan of all 5 entry scripts, including function-level imports and importlib loads: 33 modules, all bundled. The only one not bundled is `arm_v2b`, used only by `exact.py arm`, which this job does not run.
2. An import trace with cadquery / OCP / vtk stubbed and an audit hook on `open`.
3. A run in a clean copy of `inputs/` alone. It:
   - imported every closure module (col and ci_r1..r3 included) and sleeve2;
   - ran light.groups('column'), light.carriage_ctx, ctx.lift, column._mesh, column.parts (stubbed) and print_files main;
   - every file it opened was in the bundle, none was missing, and nothing was read from outside it.

**Data:**
- **Kept whole:**
  - kinematics.json, base_calcs.json, spacer_c3.json, fixed.pkl, enc.pkl, the lift / sleeve meshes, elec.json, mesh_base_optB.json, lt_102;
  - slice/summary.json, build_base / build_src / fea_*.json;
  - the m_base_* and m_carriage_* print meshes;
  - the 3 m_column_*_onshape print masters;
  - the 2 Pololu STEPs, the crown brep, j1leads_rot102_rise2.json.
  - Those taken from the covers26_ltnotch bundle match its md5s (31 checked, 0 differ).
- **Clipped (`clip_ctx.py`, provenance only; not run in the cloud):** the 4 context meshes that light reads.
  - mesh_base_optB.npz: 7.3 M → 267 k triangles.
  - base.npz: 2.47 M → 21.8 k triangles.
  - wheels.npz: 1.69 M → 79 triangles.
  - covers26 cache/elec.npz: clipped in x/y only, because sweep uses all z.
  - Each is clipped to the column box ± 80 mm (`clip_box.json`).
  - This is exact for the column checks: light.static samples only triangles touching the column parts' box, and sweep keeps points within each part's x/y box ± 2. Triangle order is kept.
  - It was verified on the Mac: ctx.sample(…, LIM) gives identical points from the original and clipped meshes, 0 differing bodies out of 3.0 M points.
- **Left out:** all old STEPs; old m_column_*.npz, build_column.json and check_column.json (the job rebuilds these, and stale copies would hide a failed build); tess_r3.pkl (read only by fitting.py, not run here).

## Gates (in run.sh, each one is a line in out/rc.txt)
| gate | pass |
|---|---|
| sleeve2 | rc 0 |
| sleeve2_valid | every part in parts2_B.json `valid: true` |
| build_column | rc 0 |
| build_ok | every build_column.json row `ok` (and `valid` where present) |
| clip_guard | ≥ 1 rebuilt m_column mesh, and every rebuilt column mesh ≥ 30 inside the clip box (otherwise the clipped context would not be exact) |
| check_column | rc 0; expect "overlapping pairs column 0" and "sweep column bad rows 0" |
| conn_column, print_files, draw_column | rc 0 |

**Time:** about 1.25 h [E]. Column build + check about 1 h, sleeve2 about 10 min. Keep it under 3 h.

## Return: text only
The log viewer cuts each message at about 1400 characters.
- run.sh writes `out/RB.txt` and splits it into `out/RB_parts/part_kk.txt`. Each part is under 1300 characters and starts with "RB part k/N".
- **Post every part as its own message, in order, verbatim.** Parts contain:
  - the exit code;
  - every rc / gate line;
  - the check / overlap / sweep / FAIL / Traceback lines;
  - conn, the PRINT.md Hours line, draw, and the out/ file list.
- **Then post one last message, "RB deviations"** (under 1300 characters), listing anything that differed from this JOB.md:
  - a setup step you had to add;
  - a step you reran;
  - a gate that failed and why;
  - the wall time.
  Write "none" if nothing differed.
- Also commit `out/` (logs, JSONs, STEPs, PRINT.md, renders) to the job branch if the worker can push. The text messages are the required return.

## md5s
- run.sh, MANIFEST.txt, clip_box.json and clip_ctx.py: see the reply to main.
- Key sources inside inputs/ (also in MANIFEST.txt):
  - column.py 68a32f34;
  - col.py b550cadf;
  - sleeve2.py af4d6bce;
  - g2.py 4a6cfbb7;
  - print_files.py 8523e1ea;
  - exact.py ddb80e12.

## r5 (2026-12-16, covers)
- r4 (cse_01TPfLdiBYxw77KrvSCr9R4p) ended rc 1: build_column and check_column crashed in exact.py srcsum() on the missing covers26/stage_splash.sh (LESSONS C-IMPORTCLOSURE2). sleeve2, sleeve2_valid, build_ok, clip_guard (13 rebuilt meshes), conn, print_files and draw were rc 0.
- inputs/ now adds covers26/stage_splash.sh, the current carriage_v2/sleeve2.py (md5 85cd3a35: camera spacers are bosses on the hood, 12-16) and the current covers26/out/slice/summary.json (crown + shrouds re-sliced 12-16). MANIFEST.txt has 388 entries, all md5s checked. Nothing else changed; same command, same pass table.
