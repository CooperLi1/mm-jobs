# Cloud job v2_arm_b4w5: does the W5 cover tap weaken B4? (2026-12-16, arm session; main launches)

**Question:** W5 is a new M3 cover tap (d2.60 pilot) in the B4 tab top at (584, +24.5) on the left arm (mirror on the right). It sits about 9 mm from the
tab-flank stress peak of the old B4 FEA, and that FEA predates the SH5 shim (it bore the tab on the J5 rim r 16..28; the real tab bears on SH5 r 15..25).

**Runs (sequential; each takes most of the box):** `bash run.sh` (PY=python3; needs gmsh, scikit-fem, scipy, numpy; the repo's cad/ tree at the scripts.md5 versions).
1. `_w5loc`: B4 with W1-W5 (= the shipped order STEP ed9d593f), H 1.8 + the s15 local refinement (0.7 at the 3 hot spots) + 0.5 within r 7 of W5.
2. `_ctlloc`: the same with W1-W4 only (control, 44406724), same settings.
3. `_w5h16`, 4. `_ctlh16`: global H 1.6 + the 0.5 W5 refinement.
All four: J5 support = SH5 annulus r 15..25 (b4w5_fea.py patches the tie in process; design sources untouched), fea_v2b.py B4 load cases (S4 link cases + PK5 / PKA5 / PK4 / PKA4), 5052-H32 basis as fea_b.
Expected time: about 25 + 25 + 30 + 30 min (local r14kp5 loc 11 min, h16 25 min; the 0.5 refinement adds some). Each run is capped at 150 min.

**Final message must carry `out/RESULT.md` verbatim** (results come back only as text). Per load case:
- peak von Mises and factored utilisation (vm x need / SY) within 2 / 4 / 10 mm of the W5 hole edge, for W5 and for the control;
- the global peak, its location and its distance to the W5 edge; fea_b's own linearised verdict;
- per mesh: max W5 utilisation within 4 mm and the max W5 / control ratio, with the KEEP / DROP line.
Also paste `out/steps.txt` and the last 20 lines of any log whose step rc is not 0.

**Decision rule (main, 2026-12-16):** W5 stays if utilisation near W5 is <= 1.0 in every case AND within 5 % of the control. Otherwise drop W5
(B4 / B4_R back to W1-W4). No result by 12:00 PST 12-16 -> drop W5.

Inputs (inputs.md5): B4_W1to4.step, B4_W1to5.step, v2b_geom.json. Scripts (scripts.md5, relative to cad/): fea_v2b.py, fea_b.py, fea_core.py, read2.py, pb.py, loads_b.py.
Writes only cad/arm_b/out/fea/, cad/v2_arm_r14/out/v2b_geom.json (copied in) and this folder's out/.
