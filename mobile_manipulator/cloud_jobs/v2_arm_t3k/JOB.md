# Cloud spec T3K: preloaded frictional-contact FEA of the r10 post-B prop mount (replaces T3J)

**Status:** spec, not run. It addresses Astra r9 #12 and #13 point by point (see `t3k_notes.md`). Launch stage S0 (benchmark) first. **S1 and later stages run only if S0's gate G0 passes and writes `TIER.txt`.**
**Who launches:** main, in a cloud session on repo `CooperLi1/mm-cad`, account env "Default" (`env_01DSfXeeiyfmXgW3ZUe7HyZt`), branch `cloud/v2_arm_t3k`.
**Results:** each stage commits `out/` plus `RESULT_S<n>.md` to the branch and pushes. Main merges the results back. A stage that needs an earlier stage's selection reads it from the branch (`out/SELECT_S2.json`, `out/SELECT_S3.json`).
**Hard limits:** every stage runs under `timeout 170m`. No stage may exceed 3 h. Total wall time is about 9.8 h if main runs S3 and S4 as two parallel cloud sessions, and about 10.7 h if one session runs them in series. For a 07:00 PST finish on Wed 12-16, S0 must start by **20:00 PST Tue 12-15** (by 20:15 for the parallel route).
**Supersedes:** `cloud_spec_t3j.md` (r9 parts, rejected by Astra r9 #12/#13).

---

## What it must show

All gates are absolute FEA margins. Agreement with the hand models (`post_r9.py`, `mount_calc.py`) is reported, but it is **never** a pass criterion (Astra #13).

1. **Walls meet each case's need.**
   - **Parts covered:** B2u wall (bend ligament, slot web, the four d4.5 M4 holes and washer rims) and B2c wall (the 9.4 U-notch band, the two d6.4 M5 holes and the lower band).
   - **Criterion:** linearised Pm+Pb on fixed wall-normal sections, with the T3H basis: **5052-H32 yield 159 MPa** (ASTM B209 minimum, `MAT_SY=159`), model factor MC 1.035, and the per-case needs from `pb.py` / `fea_v2b_t3h.py extra()`.
   - **Needs:**

     | Need | Cases |
     |---|---|
     | **2.0** | S4 |
     | **1.2** | CR |
     | **1.5** | PK2 (not 1.0, which T3J had wrong), PK3, SPR1, every G1* and every E1* |
     | **1.0** | PKA2, PKA3, G2o, G2o− |

   - **304 plates:** PBT, PBS and PBC use Sy 205 MPa (A240 minimum) with the same needs.
2. **No separation, shown by a 1.5× proof.** Each governing run has a final step **P15** at 1.5 × (spring + case wrench). At the case load and at P15:
   - **Stack (B2u/PBT and PBT/PBS):** contact pressure > 0 everywhere within 3 mm of each of the four M4 axes. Total open area under 10 % of each face at the case load.
   - **Prop joint (B2c/PBC):** contact pressure > 0 within 3 mm of each M5 axis.
   - **Post-B seat annulus:** contact over at least 50 % of the annulus area, and never fully lifted on any 30° sector.
3. **Slip shakes down.** The cycle is load → unload, run at least 3 times (5 at most). At the seat, B2c/PBC, B2u/PBT and PBT/PBS:
   - **Irreversible slip** (tangential relative displacement minus the elastic stick part τ/λ):
     - drift per cycle at cycle 3 ≤ 0.05 µm;
     - drift per cycle at cycle 3 ≤ 25 % of the cycle-2 drift;
     - total residual after cycle 3 ≤ 5 µm.
   - **Sliding travel per stabilised cycle:** ≤ 5 µm at the seat (fretting flag at > 3 µm) and ≤ 1 µm at the bolted plate faces.
   - **Recoverable tangential compliance** is reported separately and is not gated.
   - If the shakedown criterion is still unmet at cycle 5, the result is **FAIL (ratchet)**.
4. **Post B and the screws carry the full cycle (fatigue ≥ 1.5 from FEA alone).**
   - **Stress ranges:** use the **stabilised** cycle (cycle 3). Take max − min over **every increment** of that cycle, not just the endpoints (Astra #8).
   - **Post neck:**
     - **Route (a):** nominal stress from the FEA section resultants (N, M) at the neck, × K_f 2.2, against σ_A = 0.45 Rm · 0.9 · 0.95 · (1 − σ_m/Rm), with Rm 1220.
     - **Route (b):** the local peak principal-stress amplitude at the r 0.53 fillet × K_f/K_t. Here K_t is the FEA local / nominal ratio and K_f = 1 + 0.891 (K_t − 1). This applies K_f once only (Astra #6).
     - **Gate** on the lower of (a) and (b).
   - **Threads:** nominal amplitude at the first engaged thread, from the section N and M on d3, against VDI σ_ASV = 0.85 (150/d + 45): **M6 59.5, M5 63.75, M4 70.1 MPa**.
   - **Seat:** mean seat pressure (FEA seat force / 13.534 mm²) ≤ p_G 624 MPa (304) at assembly HI. Local peak pressure and plastic indentation are reported separately (Astra #5).
   - **Post-B preload loss under loaded contact:** the pretension-section force after cycle 3 (unloaded) is at least 0.90 × its value after the preload steps.
   - **Assembly HI:** post von Mises ≤ Rp0.2 1080.
5. **The prop is quantified, not assumed.**
   - **Prop reaction R:** a vector, per case, from `*SECTION PRINT` on the PBC hole wall.
   - **kp, extracted** (Astra #7):
     - **Definition:** kp = ΔR / Δ(δ − g), where δ is the shoulder-axis displacement at the PBC mid-plane relative to the PBS seat centre, projected on R.
     - **Reported values:** the secant at peak and the tangent between 50 % and 100 % load.
     - **Breakdown of δ:**
       1. hole/shoulder contact compliance;
       2. PBC slip on B2c;
       3. B2c wall + seam deflection relative to B2u at the PBT.
   - **Hand-model check (report only):** after S2, re-run `post_r9.py` with the extracted kp and report it beside the FEA values.
6. **Assembly gap qualification.**
   - **Gap after torque:** after the three preload steps (assembly order post → M5 → M4), report the functional gap at the contact point. Report how much each torque step moved it.
   - **Gate:** the design case must still have gap ≤ 0.02 after all torques.
7. **Mesh and numerics are converged.** Rules (details under Model and Time):
   - W2/W3 spread ≤ 5 % on every governing quantity. For slip quantities: ≤ 10 % or ≤ 0.1 µm absolute.
   - Stick-slope sweep and Kn sweep within limits.
   - Zero-load and tie checks clean.
   - A step that does not converge is a **FAIL** for that run. The SEC rule, Richardson extrapolation or substitution from another mesh **cannot rescue an unconverged contact result**.

## Model

### Solver
- **Primary:** CalculiX `ccx` ≥ 2.21 (`apt-get install -y calculix-ccx`). Record `ccx -v`, `nproc` and `free -g` in `out/ENV.txt`.
  - Equation solver: SPOOLES, with `OMP_NUM_THREADS` / `CCX_NPROC_EQUATION_SOLVER` = 1 for W1 jobs (4 concurrent) and 4 for W3 (alone).
- **Optional speed-up:** if a PaStiX- or PARDISO-enabled `ccx` installs in ≤ 15 min from conda-forge, benchmark it in S0 next to SPOOLES. Use the faster one only if B1 results agree within 0.5 %.
- **Analysis:** nonlinear `*STATIC`, NLGEOM off.
  - Load and unload steps use fixed initial increments of 0.25 (`*STATIC` 0.25, 1.0, 1e-4, 0.25), so each ramp gives ≥ 4 output points. Cutbacks are allowed.
  - `*CONTROLS` defaults. Raise I_A / I_L only if S0 shows they are needed, and record the change.

### Mesher
- gmsh 4.15 from STEP; second-order tets (C3D10).
- Every interface that must share nodes, every section plane and every load band is created as a real face by OCC `fragment` (below).

### Frame and geometry
Left arm, link-2 frame (mm). The right arm is a mirror image and is not run.

| Body | Source | Material |
|---|---|---|
| B2u r8 | `lift_B2u_5052_187_qty1_r8.step` | 5052-H32, E 70.3 GPa, ν 0.33, linear elastic (walls are gated elastically) |
| B2c r10 | `lift_B2c_5052_187_qty1_r10.step` (9.4 U-notch open into LS2; 2 × **d6.4** at (110.0, 132.0) and (132.4, 132.0)) | as B2u |
| PBT r9 | `lift_PBT_304_250_qty1_r9.step` (M6 pilot 5.16) | 304 (below) |
| PBS r8 | `lift_PBS_304_250_qty1_r8.step` (post hole modelled at its **max d6.427** = 6.3 + 0.127) | 304 (below) |
| PBC r10 | `lift_PBC_304_125_qty2_r10.step` (3.175; y −33.25..−30.075; d8.2 prop hole; M5 pilots 4.32 at (110.0, 132.0) and (132.4, 132.0)) | 304 (below) |

- **304 material:** E 193 GPa, ν 0.29. In PBS, PBT and PBC: bilinear elastic-plastic, Sy 205 → 515 MPa at 0.40 strain, isotropic hardening. This captures seat indentation and preload loss (Astra #5).
- **Seam B2u/B2c, as T3H `seam_fuse.py` exactly** (md5 6efedbaa…):
  - R5 pads (**d10, not d6**; Astra #12 is right) at `v2b_geom.json` FAST['CAP'] points (6 pads);
  - a 0.5 mm skin gap elsewhere on the lap;
  - B2u side −1, B2c side +1;
  - the body is fused only through the pads.
  - **Seam-compliance sensitivity** (S2g): the same with R3 pads.
- **Geometry check:** the order STEPs replace T3H's `v2b_B2u` / `v2b_B2c`. Before meshing, compute the boolean difference of each order STEP against the T3H geometry (rebuilt by T3H `run.sh` step 1, md5-guarded as there). Volume outside the box x 60..170, z 115..200 must be < 1 mm³. Log the result. If it fails, stop.

### Fasteners (steel E 205 GPa, ν 0.29, elastic)

| Fastener | Geometry | Path | Engagement |
|---|---|---|---|
| **Post B**, ISO 7379 d8 × 50 / M6 12.9, minimum dimensions | Shoulder 7.951 with the 0.15 × 45° edge break at the seat end. Seat bearing width (7.651 − 6.427)/2 = **0.612**. Neck d_g2 4.40 × g2 2.5 with r2 **0.53**. Head dk 13.0 × 5.5. | Axis (123.25, y, 137.70), seat on PBS, thread in PBT | **3.40** (4.40 − 1 P) |
| **4 × M4 × 18** ISO 7380-1 10.9 + ISO 7089 M4 washer (OD 9, ID 4.3, 0.8 thick, 300 HV) | Head on the B2u outer face (y 23.9) | Through B2u + PBT, tapped in PBS, at x 73 / 89.5 / 106 / 140.5, z 138.2 | **4.95** |
| **2 × M5 × 10** ISO 7380-2 10.9 | Flange bearing **d9.99 min** (Astra #11) to dc 10.5, k 2.75. Shank d5 passes the B2c d6.4 holes with no contact unless they close. | Flange on the B2c outer face (y −38.0), tapped in PBC | **2.775** (3.175 − 0.4 tap entry) |

### Thread coupling (Astra #13, replaces T3J's d3-core `*TIE` across a 0.194 radial gap)
- **Construction:** over the engaged length, the screw is modelled as a solid cylinder at the tapped part's **pilot (minor) diameter**: M6 5.16, M5 4.32, M4 = PBS pilot from the STEP. It is OCC-`fragment`ed with the plate so the screw and the hole share one cylindrical face and **one set of nodes** (matched, merged, conformal). No `*TIE`, no position tolerance, no ADJUST.
- **Section planes:** the screw is split by OCC planes at:
  - the first engaged thread (the plate face the screw enters);
  - the post-B neck mid-plane;
  - each M4 at the PBT/PBS plane;
  - each M5 at the B2c/PBC plane;
  - a pretension plane in each free shank.
- **Stress at the first thread** comes from these section resultants on d3 (M6 4.773, M5 4.019, M4 3.141), not from local nodal stress in the coupling zone.
- **Checks** (S0, job J0; any failure stops the run):
  1. **Coupling node count:** the count of merged nodes on each coupled cylinder is printed and must be ≥ π · d · L_e / h² · 0.5.
  2. **Zero-load step** (all preloads 0, no load):
     - max |σ| < 0.5 MPa;
     - max |RF| < 0.05 N;
     - no contact pressure > 0.1 MPa anywhere;
     - any `ccx` warning containing "tied", "not connected", "overclosure" or "no master" fails the check.
  3. **After each preload step:**
     - each pretension section force equals its target within 1 %;
     - the section force at the first engaged thread equals it within 2 %;
     - every bolted interface carries a compressive force;
     - every "must stay open" pair carries 0 (list below).

### Preload
- **Method:** `*PRE-TENSION SECTION` on the shank plane. Each bolt's preload is force-controlled in its assembly step, then held with `*BOUNDARY, FIXED` on its reference node. If `ccx` rejects pretension on C3D10, use an axial-only thermal shrink of a 1 mm shank band, calibrated in ≤ 2 trial solves to ±2 %, then held. Record which method was used.
- **Assembly order** (Astra #7; this is the r10 S7c sequence):
  - **Step A:** post B to its preload, with all four M4 at a 50 N snug load. This removes the rigid-body modes of PBT/PBS before the M4 are torqued.
  - **Step B:** both M5.
  - **Step C:** the four M4 to their preload.
  - **Report:** the prop gap at the contact point after A, B and C ("final functional gap").
- **Preload values** (net of embedding; LO = −6 % torque, K 0.25, max embedding; HI = +6 %, K 0.15, 0 µm):

  | Bolt | LO | HI |
  |---|---:|---:|
  | Post B M6 at 5.9 N·m | **1016 N** (11 µm) | **6949 N** |
  | M4 at 3.0 N·m | **1302 N** | **5300 N** |
  | M5 at 4.0 N·m | **853 N** | **5653 N** |

- **M5 LO derivation:**
  - F_V,min = 4.0 · 0.94 / (0.25 · 5) = 3008 N.
  - Embedding: VDI 2230 Table 5, Rz 10–40 µm, transverse load: thread 3 + head 4.5 + one inner interface 2.5 = **10 µm**. These are steel values; on 5052 the true value may be higher, so this is not conservative for aluminium.
  - Joint stiffness (VDI, tapped joint, l_K 4.75, d_W 9.99, d_h 6.4, w 2, tan φ 0.550):
    - δ_S = 3.84e-6 mm/N;
    - δ_P(5052) = 7.99e-7 mm/N;
    - F_Z/f_Z = 215.5 N/µm.
  - Loss 2155 N → LO **853 N**.
  - For comparison, the brief's 9 µm at r9 stiffness gives 1014 N.
  - **853 N is below Astra #3's 940 N screening demand. The FEA measures the actual slip.**
- **Preload combinations** (P = post, S = M4 stack, C = M5 prop), fractional and worst-corner. Each gated quantity is monotone in each preload, and every gated quantity's worst corner is in the run set:

  | Combo | P S C | Worst corner for |
  |---|---|---|
  | **LLL** | L L L | seat slip, M6 first-thread fatigue, stack opening, M4/M5 slip, PBC hold |
  | **HLL** | H L L | Astra's named case: neck fatigue (Goodman mean highest), with the weak stack and prop feeding the most moment into the post |
  | **LLH** | L L H | maximum prop R and stiffest prop: B2c notch band, M5 bearing, seam load; the post slips most |
  | **HHH** | H H H | seat pressure and indentation, assembly von Mises, maximum M4/M5 bearing stress on 5052 |

  - **Monotonicity check** (S2a): SPR1 is also run at the other four combos (HHL, HLH, LHH, LHL). If any of these governs any gated quantity by more than 3 % over the four run combos, that combo is added for its governing cases in S3 and flagged in GATES.

### Prop gap and PBC offset (Astra #13)
- **What moves:** the **whole PBC assembly** (PBC + both M5 screws) is translated in the x-z plane. The B2c d6.4 holes stay put.
- **Offset:** e = (c − g) along **342.4°**, the reverse of the q2 −15 spring line, 162.4°. Here c = (8.2 − 7.951)/2 = **0.1245** radial at nominal hole and minimum shoulder. This puts the hole wall at distance g from the shoulder on the load side, as left by "push PBC to contact through LS2, torque, verify with a 0.02 feeler at the contact point".
- **Variants:**

  | g (mm) | Δx | Δz | Role |
  |---|---:|---:|---|
  | **0.02** | +0.0996 | −0.0316 | design |
  | **0** | +0.1187 | −0.0377 | |
  | **0.05** | +0.0710 | −0.0225 | sensitivity, reduced set |
  | **−0.005** | +0.1234 | −0.0392 | pre-bend / push lock-in sensitivity (Astra #7), SPR1 only |

- **SPR1b load direction:** the spring line at 179.0° makes the gap at its contact point c − (c − g) cos 16.6° = 0.0244 for g 0.02. The FEA finds the actual contact.
- **One mesh per g:** the offset is geometric, so each g has its own mesh. Meshing is cheap; S0 builds them all.

### Contact pairs (surface-to-surface, penalty)
- **Normal behaviour:** `*SURFACE BEHAVIOR, PRESSURE-OVERCLOSURE=LINEAR`, K_n = **1.0e7 N/mm³** steel/steel and **3.5e6 N/mm³** steel/5052. Add a small σ∞ only if this `ccx` version demands it.
  - **Penetration check:** max penetration ≤ 0.2 µm on bolted faces and ≤ 0.5 µm at the seat and prop.
  - **Sweep** (S0): K_n × 0.2 must change the governing quantities ≤ 5 %.
- **Friction:** `*FRICTION` μ **0.15** on every pair, with the **stick slope λ given explicitly**: nominal **1.0e6 N/mm³** (elastic stick travel at the seat ≈ 0.09 µm at μp 90 MPa).
  - **Sweep** (S0): λ 1e5 and 1e7 on B1.
  - **Rule:** if prop R, neck amplitude or the slip per cycle changes > 10 % between λ 1e6 and 1e7, use λ 1e7 for all later stages and flag it.
- **Irreversible slip** = |CDIS_t − CSTR_t/λ| (per node). Output is `*CONTACT FILE` CDIS, CSTR every increment.
- **Pairs that carry load:**
  - washer/B2u outer and M4 head/washer (×4);
  - B2u/PBT and PBT/PBS;
  - M5 flange/B2c outer (×2);
  - B2c inner/PBC;
  - post shoulder end/PBS (seat annulus);
  - post shoulder/PBC hole wall (gap g).
- **Pairs that must stay open** (report the minimum gap every increment; GATES FAIL if any closes):
  - post shoulder/B2c notch;
  - PBC/B2u (1.12 nominal);
  - M5 shank/B2c d6.4 hole;
  - post/B2u (1.45);
  - post head/CV2 (not modelled; the envelope check is in `make_r10.log`).

### Supports and loads (T3H B2 branch, `fea_v2b_t3h.py` lines 58–66 and 128–146 and the SPR2=6 branch, reproduced exactly; Astra #12)
- **J2 output: fixed.** Ring R12..24 at (0, wi0, 162.2), plus the `j2_out` spiders.
- **BRP 6808: RADIAL ONLY** (x, z), on the `brp[:4]` spiders.
- **J3 inboard bearing BRG3: RADIAL ONLY** (x, z), at the **translated** point.
  - `real_pin` moves the master from (264, 0, 162.2) to **(264, −51.75, 162.2)**; that is y = B3 fi[0] − 6.
  - Every case moment is carried over by F × Δr.
- **J3 output tie:** rigid (`*RIGID BODY`, reference node + rotation node) on the R31.5..38 ring at (264, wo0, 162.2) plus the `j3_sh` spiders. The case F, M are applied at the translated master.
- **The old T3H "tie2" post-B rigid patches are removed:** the post is now a solid.
- **Spring 1 load, pose-dependent as T3H** (SPR1_POSE=1, SPR1_QLEVEL=−15). The curve is the 81046CS fit 120.1 + 8.756 (L − 119), 0 when slack, scaled so its maximum = 377.4 N.
  - **Application:** `*DISTRIBUTING COUPLING` on a 3 mm-wide, 180° band of the shoulder surface centred on the load direction, at the loop plane y −13.5.
  - **Per-case vectors** (from the T3H W3 log lines 10–33; build_t3k must print the same):

    | Pose | Cases | Spring vector (N) |
    |---|---|---|
    | level and PK, q2 −15 (conservative; real level is q2 0 at 336 N) | S4, CR, G1l, G1l−, E1l, E1l−, G1l±90(−) ×4, PK2, PKA2, PK3, PKA3 | **(−359.8, 0, 113.9)**, 377.4 at 162.4° |
    | overhead, q2 90 (spring **slack**) | G1o, G1o−, G2o, G2o−, E1o, E1o−, G1o±90(−) ×4 | **0** |
    | spring only, q2 −15 | SPR1 | (−359.8, 0, 113.9) |
    | spring only, q2 190 (direction extreme, new) | SPR1b | 140.6 N at 179.0° = (−140.6, 0, 2.5) |

  - Over q2 −15..52 the loaded spring direction spans only 158.3–162.4°. It is slack from q2 ≈ 53 to ≈ 189. **T3J's 157° / 168° / 180° at 377.4 N is not a physical pose and is dropped.**
- **Case wrenches:** `build_t3k.py` writes `out/cases_t3k.json` by importing `pb.py` / `loads_b.py` (md5 as T3H `run.sh`) and reproducing `link_cases(X3, extra)` + `wrench_pitch` + `real_pin`. It must give 25 T3H cases + SPR1b = **26 load cases**.

### Mesh (dof caps; Astra #13 local refinement)

| Region | W1 | W2 | W3 |
|---|---:|---:|---:|
| far link (x < 40 or x > 195) | 5.0 | 5.0 | 5.0 |
| link box x 40..195 | 4.0 | 3.5 | 3.0 |
| mount bulk (plates; walls within r 30 of (118, −7, 140)) | 3.0 | 2.5 | 2.0 |
| gate spheres r 6 (list below) | 1.2 | 0.9 | 0.7 |
| contact faces (PBC hole wall, M4/M5 bearing rings, notch edges, d6.4 holes) | 0.6 | 0.45 | 0.3 |
| **seat annulus band 0.612 wide** (± 0.5 mm) | **0.15** | **0.10** | **0.07** (≥ 4 / 6 / 9 across) |
| **neck fillet r 0.53** and neck | **0.13** | **0.09** | **0.06** |
| first engaged thread planes (±1 mm) | 0.5 | 0.35 | 0.25 |

- **Dof targets:** W1 ≤ 350 k, W2 ≤ 600 k, W3 ≤ 900 k. Final caps are set in S0 from measured RSS: RSS × concurrency ≤ 0.8 × RAM.
  - If a cap is exceeded, raise the bulk sizes first, never the seat, fillet or gate-sphere sizes. Log the result.
- **Gate spheres** (from T3H governing points and the changed features):

  | Point | What |
  |---|---|
  | (109.8, 19.4, 131.5) | B2u ligament |
  | (90.5, 23.8, 144.0) | slot |
  | (87.0, 19.3, 144.3) | |
  | (106, 23.9, 138.2) | M4 rim |
  | (70.3, −33.1, 137.7) | B2c lower band |
  | (80.6, 19.1, 188.8) | G1o+90, which failed the T3H P39 spread |
  | (123.25, −35.6, 131.0) | notch band |
  | (132.4, −35.6, 132.0) | d6.4 hole web 2.88 |
  | (110.0, −35.6, 132.0) | |

- **Fixed sections for Pm+Pb** (17 points through the thickness, pb.py linearisation; reuse `tt3/read3.linearise`):
  - the T3H `SECB` grid and SEC_X × SEC_Z (`run.sh`);
  - the washer-rim ring at r 4.5 + 0.5 round each of the four M4 axes (every 30°);
  - one line at each gate point above;
  - the notch band at x 123.25, z 119 / 122 / 125 / 128 / 131;
  - the hole webs at mid-web of each d6.4 hole to the notch and to the bottom edge.
- **Far-field points** (x ≥ 190: (254.0, −33.5, 160.9), (261.7, −33.5, 192.1), (242.2, 23.7, 129.3), (206.5, 19.1, 191.7)):
  - They keep their **T3H** gate result; r10 changes nothing there.
  - The `ccx` value at W1 must match T3H TT3 within **15 %**. This is the boundary-condition and load-application check (J2).

## Load cases (all 25 T3H cases + SPR1b; nothing dropped; Astra #12)

### T3H standing, as the context for the gates

| T3H margin / need, governing point | Cases |
|---|---|
| **FAILED the T3H P39 rule** (spread > 5 %, SEC not eligible) | S4 (109.8, 19.4, 131.5); G1l−90 (90.5, 23.8, 144.0); SPR1 (109.8, …); **G1o+90 (80.6, 19.1, 188.8)**; CR (70.3, −33.1, 137.7) |
| Governs at the **B2c lower band** (70.3, −33.1, 137.7), which is near the r10 notch | G1l+90, G1l−90−, PK3, G1o+90−, CR, **E1o, E1o−** |
| Governs at the B2u ligament / slot | E1l−, PK2, PKA2, E1l, G1l+90− |
| Far-field (keep the T3H wall result; mount quantities still come from T3K) | G2o, G2o−, G1o, G1o−, G1l, G1l−, G1o−90, G1o−90−, PKA3 |

- **T3J errors corrected:**
  - T3J said E1o / E1o− govern "> 90 mm from any changed feature". They govern at (70.3, −33.1, 137.7), about 53 mm from the post axis.
  - T3J omitted G1o+90 although it failed T3H.

### Step sequence per run
1. **Steps A, B, C:** preload in assembly order.
2. **Cycle k = 1..n:** step L_k ramps the case load (spring vector + wrench) from 0 to 1 in 4 increments. Step U_k ramps it back to 0 in 4 increments.
3. **Proof step (governing runs only):** step P15 ramps from 0 to 1.5 × the case load.
4. **Chained runs (S1)** apply the cases one after another (L/U per case, n = 1). History carries over, which is conservative for drift. Per-case values are read at that case's L step, and the residual is read after its U step.
   - **Order:** SPR1, S4, CR, G1l, G1l−, E1l, E1l−, G1l+90, G1l+90−, G1l−90, G1l−90−, PK3, PKA3, PK2, PKA2.
   - **Overhead chain:** G1o, G1o−, G2o, G2o−, E1o, E1o−, G1o+90, G1o+90−, G1o−90, G1o−90−.

### Job plan, Tier A (honest count; tiers below)

| Stage | Mesh | Jobs | What |
|---|---|---:|---|
| **S0** benchmark | W1 (+ W3) | 7 | **J0** zero-load / tie checks (g 0.02); **J2** linear BC check (4 far-field cases, mount bonded), compared with T3H; **B1** = SPR1 LLL g 0.02, 3 cycles + P15 (the W1 nonlinear benchmark); **λ1, λ2** = B1 at λ 1e5 and 1e7; **Kn** = B1 at K_n × 0.2, 1 cycle; **B3** = SPR1 LLL g 0.02 at **W3**, 1 cycle (the W3 nonlinear benchmark, cap 90 min, alone, 4 threads) |
| **S1** W1 sweep | W1 | 8 chains (110 case-runs) | spring-on chain (15 cases) at **LLL, HLL, LLH, HHH × g 0.02** + **LLL, LLH × g 0**: 6 chains. Overhead chain (10 cases) at **LLL and HHH × g 0.02**: 2 chains. Spring off makes g and the mixed combos second-order there; checked by the LLL-vs-HHH spread, which must be ≤ 3 %, otherwise the combo is added in S2. |
| **S2** W1 stabilise + sensitivities | W1 | 25 | **S2a** combo check: SPR1 × HHL, HLH, LHH, LHL, g 0.02, 3 cycles (4). **S2b** stabilisation, 3 cycles + P15: SPR1 × HLL, LLH, HHH (3; LLL = B1) + **top-2** spring-on cases from S1 (lowest margin/need on any mount-local gate) × their 2 governing combos (4). **S2c** g 0: SPR1 × 4 combos, 3 cycles (4). **S2d** g 0.05: SPR1 + top-1 × LLL, HLL, 3 cycles (4). **S2e** g −0.005 pre-bend: SPR1 × LLL, HLL (2). **S2f** SPR1b × LLL, HLL, g 0.02 (2). **S2g** seam R3 pads: SPR1 + top-1, LLL g 0.02, 1 cycle + P15 (2). |
| **S3** W2 | W2 | 4 | the governing triples (case, combo, g) from S1/S2, one per gated quantity, de-duplicated to the top 4 (`SELECT_S3.json`), each 3 cycles + P15; 2 concurrent × 2 threads |
| **S4** W3 | W3 | 1–2 | governing triple 1: 3 cycles + P15. Triple 2: 1 cycle, only if the projected finish is < 170 min. Alone, 4 threads. |

- **Total: 45–46 ccx jobs, about 190 case-cycles.**
- T3J's "58 per mesh" was miscounted; Astra's 66 is the correct count of its literal matrix.

## Workdir, command, inputs

- **Workdir:** `mobile_manipulator/cloud_jobs/v2_arm_t3k/` (new). The cloud agent writes:
  - `build_t3k.py`: geometry check, seam pads, PBC offsets, gmsh fragments, meshes, `.inp` writer, `cases_t3k.json`;
  - `run.sh`;
  - `post_t3k.py`: `.frd` / `.dat` / contact readers, linearisation, gates, selections.
  - It reads the T3H B2 branch, `fea_core.py` and `fea_b.py` for the supports, without changing them.
- **Commands** (one per stage, each in a cloud session; each stage ends with `git add out RESULT_S<n>.md && git commit && git push`):

  ```
  bash run.sh S0   # build all meshes (W1/W2/W3 x g 0.02/0/0.05/-0.005; W2/W3 only g 0.02 + the S3/S4 g's), J0, J2, B1, λ1, λ2, Kn, B3 -> out/TIER.txt, out/G0.txt
  bash run.sh S1   # refuses to start unless out/TIER.txt says A or B
  bash run.sh S2   # reads out/SELECT_S2.json (written by post_t3k.py at the end of S1)
  bash run.sh S3   # reads out/SELECT_S3.json (end of S2); W2
  bash run.sh S4   # reads out/SELECT_S3.json; W3   (S3 and S4 may run as two parallel cloud sessions)
  python3 post_t3k.py final > out/GATES.txt
  ```

- **`run.sh` must:**
  - md5-guard every input (below) and every reused repo source (T3H list);
  - run `timeout 170m` per stage, with an inner per-job timeout = the stage remainder;
  - run W1 jobs 4 at a time with 1 thread each;
  - write `out/steps.txt` (job, start, end, rc, increments, iterations, peak RSS from `/usr/bin/time -v`).
- **Inputs not in git** (copy into `inputs/`; md5 at 2026-12-15 r10 build):

  | File | md5 |
  |---|---|
  | `lift_B2u_5052_187_qty1_r8.step` | 320395c28229b85ff263ca2eaf186609 |
  | `lift_B2c_5052_187_qty1_r10.step` | 0ba67abd9f774bb99cdb949da6457006 |
  | `lift_B2c_R_5052_187_qty1_r10.step` (not meshed; mirror reference) | af4af0988a4243505166674057cc70b1 |
  | `lift_PBC_304_125_qty2_r10.step` | 8d3f85f65f527907089099e2b81ec25c |
  | `lift_PBT_304_250_qty1_r9.step` | bca41bdc0b83bca375d275268b8f2a0a |
  | `lift_PBS_304_250_qty1_r8.step` | b914c2912ba9e9fde1d25c9ecd2534d5 |
  | `r10_postB_envelope.step` (ISO 7379 max dims; placement check only) | f2b14a2f97932b0ea5ec6e164d7ed48c |
  | `r10_prop_screws_envelope.step` (M5 × 10 max dims; placement check only) | db48cd623ca535373b84814e96497f7d |
  | `make_r10.log` (CAD gates) | c884d967b9c0cd2751555d97e6b73c33 |
  | `post_r9.py` (+ `../r6_postb/postb_joint.py` 0d20fa986e9ca75fed9aed11d16d9105) | fdb5e5ed03047c9bf106f7a5576faff2 |
  | `mount_calc.py` / `mount_calc.log` | 2b690caff33162f7ed5a9b73f0ce4e77 / *fill from RESULT.md r10* (if r10 updates it) |
  | T3H `out_B2/v2b_geom.json` (seam pads, supports, spring) | bc513e366709aebc97b22a96bcdcd78b |
  | T3H `out_B2/GATES.txt` (comparison) | 35c2a80be907f034ab8fa5b9b77fe199 |

  - **Source folders:** the STEPs and logs are in `cad/v2_arm_r14/diag/astra_triage/r8_postb_mount/`; the T3H files are in `cloud_jobs/v2_arm_t3h/`.
  - **Repo sources, md5 as T3H `run.sh`:**

    | File | md5 |
    |---|---|
    | `seam_fuse.py` | 6efedbaa… |
    | `fea_core.py` | d69021c6… |
    | `fea_b.py` | 81274432… |
    | `pb.py` | 3516bcce… |
    | `loads_b.py` | 652da5a0… |
    | `tt3/read3.py` | 3178d603… |
    | T3H inputs `fea_v2b_t3h.py` | f59403d7… |

  - **Size:** all STEPs are < 1 MB and can go through `github_sync`.

## Outputs

- **`out/GATES.txt`, per run (case × combo × g × mesh):**
  - Wall: margin / need at every fixed section, governing section, and the W1/W2/W3 spread.
  - **B2c notch-band section** force and moment, the Pm+Pb band margin, and the net-section check.
  - **Seam loads:** F and M vectors through each of the 6 pads (`*SECTION PRINT` on the pad mid-planes). Compared with the T3H seam basis; flagged, not gated.
  - **Vector reactions** at J2, BRP, BRG3 and the J3 tie.
  - **Prop:** R vector, gap after steps A/B/C, extracted kp (secant / tangent) and the δ breakdown.
  - **Seat:** force, mean and peak pressure, contact fraction per 30° sector, plastic indentation, slip (recoverable vs irreversible) per cycle, sliding travel per cycle.
  - **Stack:** open area per face (total, and within 3 mm of each M4 axis), M4 section forces, slip per face per cycle.
  - **M5 joint:** PBC/B2c slip per cycle (recoverable vs irreversible), contact within 3 mm of each M5, M5 section forces, shank-to-hole minimum gap.
  - **Post B:** section N, V, M at the neck and the first thread, and full-cycle ranges (max − min over all increments). Fatigue margins by route (a) and (b), the governing value, and the preload change over the cycles.
  - **M4 / M5 thread fatigue** margins.
  - **Must-stay-open pairs:** minimum gaps.
  - **Numerics:** convergence (increments, cutbacks, rc); λ / K_n sweep deltas; the J0 / J2 check results.
- **`out/kp_table.txt`:** kp per combo × g, plus `post_r9.py` re-run with each extracted kp (report only).
- **`out/*.json`:** per-job summaries. Raw `.frd` only for the mount nset (`*NODE FILE, NSET=` / `*EL FILE, ELSET=`), each ≤ 10 MB; no file over 90 MB is committed.
- **`RESULT_S<n>.md`:** command, wall time, tier, PASS/FAIL per check, and any error verbatim.
- **Final `RESULT.md`:** the overall gate.

## Pass

The overall **T3K GATE PASS** needs all of the following:
- checks 1–7 above for **every case × run combo at g ≤ 0.02**, on the governing mesh;
- no unconverged governing run;
- J0, J2, λ and K_n checks clean.

Reported but not gated: g 0.05, g −0.005, SPR1b, and the seam-R3 sensitivities. Any FAIL among them is listed as a design risk.

Chained-run (S1, n = 1) fatigue and slip for non-governing cases pass only with **1.1 × the need**. This 10 % allowance for cycle effects is valid only if S2's cycle-1 vs cycle-3 ranges differ by ≤ 10 %; otherwise those cases are flagged.

## Time

**Basis.** Nothing has been measured yet. These are estimates; S0 measures them.
- The T3H linear runs took about 8 min per mesh for 25 cases at 1.4 M dofs (CHOLMOD). That does not carry over to contact.
- Assumed step times:
  - **s1** ≈ 2.5 min per load or unload step at W1, ~330 k dofs, 1 thread, 4 concurrent;
  - **s2** ≈ 5 min at W2, 2 threads;
  - **s3** ≈ 12 min at W3, ~750 k dofs, 4 threads, alone.
  - A preload (3 steps) ≈ 3 step-equivalents.

| Stage | Estimate (Tier A) | Contents |
|---|---|---|
| S0 | **≈ 1.9 h** | meshing 15 min; W1 wave ≈ 35 min (B1 ≈ 25 min); B3 ≤ 90 min cap |
| S1 | **≈ 2.5 h** | 6 × 33 + 2 × 23 step-eq × 2.5 min / 4 slots |
| S2 | **≈ 2.6 h** | about 630 slot-min / 4 |
| S3 | **≈ 1.7 h** | 4 × 10 step-eq × 5 min / 2 |
| S4 | **≈ 2.0–2.8 h** | 10 step-eq × 12 min, + optional triple 2 |

- **Total:** about **9.8 h** with S3 ∥ S4 in two cloud sessions, about **10.7 h** in series.
- **Gate G0 (end of S0, automatic, written to `out/TIER.txt`).** First:
  - J0 and J2 must pass and B1/B3 must converge, or **STOP** (no S1).
  - **Memory:** W1 peak RSS × 4 must be ≤ 0.8 RAM; otherwise use 2 concurrent W1 jobs and drop one tier.
  - **W3:** if it runs out of memory, coarsen W3's bulk and gate-sphere sizes by one W-step and re-benchmark once.

  Then s1, s3 (measured means over B1's cycle steps and B3's steps) and RAM pick the tier:

  | Tier | Condition | Plan |
  |---|---|---|
  | **A** | s1 ≤ 2.5 min and s3 ≤ 12 min | the plan above |
  | **B** | s1 ≤ 5 and s3 ≤ 25 | S1: spring-on chains LLL, HLL, LLH, HHH at g 0.02 + LLL at g 0; overhead chain LLL only (6 jobs). S2: S2a only HLH and LHL; S2b SPR1 × 4 combos + top-1 × 1 combo; S2c SPR1 × LLL, HLL; S2d SPR1 LLL; S2f SPR1b LLL; no S2e/S2g (13 jobs). S3: 2 triples. S4: triple 1 only. Estimated ≈ 10 h. |
  | **C** | otherwise | run the Tier B S1 list on W1 only and stop. **The T3K gate cannot PASS in Tier C** (mesh convergence not shown). Report the benchmark, the tier and a re-plan request to main. |

- **Rules in every tier:**
  - Every stage stops new jobs when the projected finish exceeds 170 min, and writes what is finished.
  - Unfinished jobs are listed in RESULT as **NOT RUN**, never as PASS.
- **Order inside each stage (most important first):** SPR1/LLL-type runs, then the governing combos, then the sensitivities.
