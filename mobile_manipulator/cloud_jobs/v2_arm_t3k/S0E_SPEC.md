# T3K stage S0e / S0f: all load cases on the S0d mesh (2026-12-16, arm session; main launches)

**Why:** S0d ran B1 = SPR1 only (by spec). The part-2 GO / NO-GO needs the governing CASE wrenches (they open the prop joint far more than spring 1).
S0e / S0f run every JOB.md case as chained runs, in parallel, on the same mesh and model settings as S0d.

## What stays exactly as S0d
- Mesh: the S0d mesh (SXq retry-3), same g (0.02), same PBC offset, same preload method and calibrated dT (re-use S0d's calibration if it exists; otherwise calibrate as S0d did, <= 2 trial solves).
- Model, contact, thread coupling, supports, *CONTROLS: as S0d. Combo **LLL**.
- Scripts: the cloud branch's current build_t3k.py / post_t3k.py / run.sh (the ones S0d used), not older copies.

## What changes
- `cases_t3k.json` must be the FULL set: **26 cases** (S4, CR, G1o, G1l, G2o, E1o, E1l, G1o-, G1l-, G2o-, E1o-, E1l-, G1o+90, G1o+90-, G1o-90, G1o-90-,
  G1l+90, G1l+90-, G1l-90, G1l-90-, PK3, PKA3, PK2, PKA2, SPR1, SPR1b). **Fail hard** (exit 2, no solve) if `build_t3k.py cases` errors or writes fewer than 26:
  no fallback case file. Check `meta.ncases == 26` before any inp.
- Load history (JOB.md "Step sequence", chained runs): steps A, B, C preload; then per case L (0 -> 1 in 4 increments, spring vector + wrench) and U (1 -> 0 in 4).
  Per-case values are read at that case's L step; residuals after its U step.

## Runs (parallel cloud sessions; one ccx job each, OMP / CCX threads = nproc; hard stop `timeout 170m` per session)
| run | chain (in this order) | cases |
|---|---|---|
| **S0e1** | SPR1, S4, CR, G1l, G1l-, E1l, E1l- | 7 |
| **S0e2** | SPR1, G1l+90, G1l+90-, G1l-90, G1l-90-, PK3, PKA3, PK2, PKA2 | 9 (SPR1 as lead-in, also gated) |
| **S0f** | G1o, G1o-, G2o, G2o-, E1o, E1o-, G1o+90, G1o+90-, G1o-90, G1o-90- | 10 |
| (SPR1b) | append to S0e1 after E1l- | +1 |

**Time:** a chain costs about (12 preload + 8 x cases) increments vs B1's about 40 (preload + 3 cycles + P15). So S0e1 ≈ 1.7, S0e2 ≈ 2.1, S0f ≈ 2.3 x the S0d B1 wall time, plus build / mesh.
- If S0d's B1 took **<= 60 min**: the three runs above fit 170 min. Launch S0e1, S0e2, S0f together.
- If S0d's B1 took **60..85 min**: split S0f into **S0f1** (G1o .. G2o-, 4) and **S0f2** (E1o .. G1o-90-, 6) and S0e2 into **S0e2a** (SPR1, G1l+90 .. G1l-90-, 5) and **S0e2b** (SPR1, PK3 .. PKA2, 5): 5 parallel runs.
- If B1 took **> 85 min**: one case per session for the 8 governing cases first (S4, CR, G1o+90, G1l-90, E1o, E1o-, PK2, PKA2), the rest after.
- Order inside every run is as listed (the most-failing T3H cases come early). If the stage clock runs out, the cases already done still count; mark the rest NOT RUN.

## Gates (per case, at its L step; the SX-alone GO rule, margins doubled)
1. **Converged:** every increment of every step converged (no cutback to failure). Not converged -> that case NO-GO.
2. **Post-B seat:** each 30 deg sector of the seat annulus has contact-closed area fraction **>= 0.3**.
3. **Prop joint B2c / PBC:** closed area fraction within 3 mm of each M5 axis **>= 0.5**.
4. **Stack (B2u / PBT, PBT / PBS):** contact pressure > 0 everywhere within 3 mm of each M4 axis.
5. **Slip:** irreversible tangential travel L -> U at the seat and bolted faces **<= 0.5 µm** per case.
6. **Preload retained** after the case's U step, every bolt (post B, 4 x M4, 2 x M5): **>= 0.97** of its post-preload value.
Report per case: the six numbers, PASS / FAIL each, plus the per-case max wall stress point (post_t3k linearised, report only).

## Verdict (written to `out/GO_S0e.txt` and pasted in the final message)
- **GO (part 2 metal)**: every case of every run PASSES 1-6.
- **NO-GO**: any case with B2c / PBC fully open at an M5 (fraction 0 within 3 mm), a seat sector fully lifted, preload loss > 10 % on any bolt, or not converged.
- **Between** (anything else): part 2 stays hardware-only; needs the W1-level stage.
- A run that hit the clock: its done cases count, its NOT RUN cases make the verdict at best "Between".

## Final message must carry (results return only as text)
`out/GO_S0e.txt`, the per-case gate table, `out/steps.txt`, `out/ENV.txt`, the `meta` line of cases_t3k.json (ncases), the S0d B1 wall time used for the split, and the last 30 lines of any ccx.log whose rc is not 0.

## Import closure (traced 2026-12-16 with an audit hook on `open` + sys.modules, `build_t3k.py cases` run from cloud_jobs/<job>/)
Every file below must be in the jobs repo at this path with this md5 (run.sh also md5-guards some of them):
```
3516bcce84dc4e00ff0aa68f62f0d50a  cad/arm_b/pb.py
652da5a03fcde3ad3a8cace04757cd89  cad/arm_b/loads_b.py
812744323db63238999d64c2a89e2514  cad/arm_b/fea_b.py
d69021c65ddca7499cc47cea93f7c209  cad/review/fea/fea_core.py
bab7c6ae317b61db2d5a9c17bf54ae53  cad/arm/params_arm.py
6032b1ab9dc500f3856968ee7640218d  cad/arm/balancer.py
d41d8cd98f00b204e9800998ecf8427e  cad/common/__init__.py
288ec774cd4e0fbd1cce1a510f4c7d16  cad/common/holes.py
bb47b11aac473c91138d568f627f2d8c  cad/lift/params_lift.py
117d923b77668acf927401b53e5398a1  cad/params.py
c9ab0681858238610d418fd0df74788f  cad/out/base_calcs.json
b0be876a42658eaf0735eec893440d55  cad/claw/out/variant_C.json
b0be876a42658eaf0735eec893440d55  cloud_jobs/v2_arm_spring2_fea/inputs/variant_C.json
5e34b7c6b06372aad44401afd10e7ede  cloud_jobs/v2_arm_spring2_fea/inputs/coupled_limits.json
6efedbaa3eb980c52d27c05f7544f3c5  cad/v2_arm_r14/seam_fuse.py          (run.sh md5 guard)
3178d6033dab3be9f5bac788c07b3377  cad/v2_arm_r14/tt3/read3.py          (run.sh md5 guard)
f59403d72c3dae80290038fdd579af18  cloud_jobs/v2_arm_t3h/inputs/fea_v2b_t3h.py   (run.sh md5 guard)
4f45fc1fa37f86c8d472c750f850578c  cloud_jobs/v2_arm_t3h/out_B2/v2b_B2_t3h_W1_tt3.json   (post_t3k J2 compare only; not needed by S0e)
```
Plus the job's own folder (build_t3k.py, post_t3k.py, run.sh, inputs/ per MANIFEST.txt). My local copies of the SA-stage scripts are build_t3k.py cb6a5e92,
post_t3k.py ea5328e8, run.sh 98365729; if the branch has later versions (S0b..S0d edits), use the branch's and say which md5 ran.
Not traced (they need gmsh / ccx / large runs): `build_t3k.py mesh|inp` and `post_t3k.py job`; a static scan finds no further repo paths in them
beyond the job folder and the T3H json above.
