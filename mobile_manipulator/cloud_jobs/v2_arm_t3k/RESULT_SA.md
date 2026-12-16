# RESULT SA (final): NOT READY: code written and coarse smoke passes (J0 PASS, B1 cycle converges), but the JOB.md geometry check FAILS and S0 would stop; numerics deviations need main's OK

Stage SA (authoring) of `JOB.md`. Started 21:20 UTC 2026-12-15, finished 23:25 UTC (hard stop 00:10).
Environment: ccx 2.21 (apt calculix-ccx), gmsh 4.15.2, cadquery 2.8.0, 4 cores, 15 GB RAM.

## Verdict in one paragraph
The pipeline is written and the coarse smoke test passed : J0 PASS, J2 runs, B1 (SPR1 LLL, preload A/B/C + 1 load/unload cycle) converged in 68 min. The `.inp` is accepted, the frictional contact converges through preload A/B/C and a load/unload cycle, preload is applied to target, and `post_t3k.py` reads the `.dat`/`.frd`/contact output and writes gate lines.
It is **NOT READY to launch S0 as written**, for three reasons:
1. **The JOB.md geometry check FAILS.** The order STEPs differ from the rebuilt T3H B2u/B2c outside the x 60..170, z 115..200 box by 7459 / 14414 mm³ (limit 1 mm³); details below. The spec says "if it fails, stop", so S0 stops there until main decides.
2. **Several spec numerics had to change to make ccx converge.** These are listed under Deviations; main should accept or reject them.
3. **Some outputs are not implemented yet** (listed below), and S1..S4 job lists are not wired. run.sh refuses those stages.

## Files written (all in this folder)
- `build_t3k.py`:
  - `cases`: 26 load cases. The T3H `link_cases` + `extra` + `wrench_pitch` + `real_pin` (master (264, 0, 162.2) → (264, −51.75, 162.2)) + the pose-dependent spring curve. The spring vectors print exactly as the JOB.md table: (−359.8, 0, 113.9) for the level/PK cases, 0 for overhead, SPR1b (−140.6, 0, 2.5) at 179.0°. The PBC offsets are checked against the table.
  - `seam`: the T3H `seam_fuse.py` B2 logic verbatim: R5 pads at FAST['CAP'], 0.5 skin, B2u −1 / B2c +1. R3 is available for S2g.
  - `geocheck`: as specified.
  - `mesh`: OCC fragments only between each fastener and its tapped plate (shared nodes on the pilot cylinder, no `*TIE`), so contact faces stay separate.
    - Post B (min dims, 0.15 edge break, d4.40 neck with the r0.53 fillet, d3 free thread, pilot 5.16 × 3.40 engaged), 4 × M4 + washers, 2 × M5 (flange d9.99) on the translated PBC.
    - Per-level size callback (W1/W2/W3 tables + SX/SM smoke levels), C3D10 with high-order optimisation, Jacobian check, coupling node counts.
  - `inp`: kinds J0 (zero load), J2 (linear, mount tied, far-field check) and RUN (preload A/B/C, n cycles of L/U at 0.25 increments, P15, chains).
    - Supports: T3H B2 branch. J2 ring + `j2_out` spiders fixed, BRP `brp[:4]` radial (x, z), J3 tie on R31.5..38 + `j3_sh` at the translated master, BRG3 pin radial-only at the translated master.
    - 12 contact pairs (Kn 1e7 / 3.5e6, μ 0.15, λ 1e6; knf= / lam= sweeps).
    - Spring as `*COUPLING` / `*DISTRIBUTING` on the 3 mm × 180° shoulder band at y −13.5.
    - SECTION PRINTs at the band (preload) planes, first engaged threads, neck mid-plane, M5 B2c/PBC plane, PBC hole wall, seat, and PBS / PBC interfaces.
- `post_t3k.py`:
  - `.frd` (DISP/STRESS/CONTACT per increment) and `.dat` (totals, SECTION PRINT) readers.
  - Checks: J0 zero-load, preload targets, first-thread vs section force, interfaces compressive, must-stay-open minimum gaps (every output increment), prop gap after A/B/C (radial), contact per pair (pressure, closed fraction, irreversible slip = CSLIP − CSHEAR/λ, drift, travel, residual), seat 30° sectors, stack / M5 contact within 3 mm of each axis, shakedown rule, neck route (a) and thread fatigue over the last cycle (all increments), post preload loss, seat mean pressure, linearised wall Pm+Pb on the fixed sections (17 points, read3 rule, 159 / MC 1.035), J2 far-field vs T3H TT3 W1 (15 %).
  - Modes: `g0` (G0 + tier from steps.txt), `select`, `final`.
- `run.sh`:
  - md5 guards on every MANIFEST entry + the T3H repo sources; ENV.txt; `timeout` per job = remainder of the 170 min stage; steps.txt (job start end rc increments iterations peak RSS); post after each job.
  - S0 wired: geocheck, meshes, J0, J2, B1, λ1, λ2, Kn, B3, G0. SMOKE wired. S1..S4 refuse (exit 4) after the TIER check.

## Smoke test (SX mesh = coarser than W1: far 10 / box 8 / bulk 5 / gate 4 / contact 1.6 / seat 0.45 / neck 0.45 / thread 1.6; g 0.02, LLL)
Mesh: 75 403 nodes, 226 209 dof, 39 204 C3D10, 0 bad Jacobians, 22 s to mesh. Coupling merged-node counts are 82..142 against needs of 7.4..10.8.

| Job | Threads | Wall | Peak RSS | Result |
|---|---|---|---|---|
| J0 zero load (Z0) | 2 | 1:44 | 3.7 GB | **PASS**: max\|S\| 1.1e-9 MPa, max\|RF\| 1.4e-12 N, max p 7e-8 MPa, no tie / overclosure / no-master warnings, coupling counts PASS, must-open gaps OK |
| J2 linear, 4 far-field cases (G2o−, G2o, G1o−, G1l) | 2 | 0:52 | 1.7 GB | runs. Far-field vs T3H: only 1 of 8 lines resolves on the 10 mm SX far mesh (ratio 0.83), so the gate prints FAIL. This is expected at SX and must be judged at W1. |
| B1s = SPR1 LLL g 0.02: A, B, C, L1, U1 | 2 | 1:08:09 | 4.0 GB | **converged, rc 0** (169 Newton iterations, no cutbacks). Gate lines below; the FAILs are SX-mesh smoke results, not design verdicts |

B1s per step (iterations; one increment for A/B/C, 4 × 0.25 for L/U): A 32 | B 30 | C 21 | L1 17 + 9 + 13 + 9 | U1 18 + 7 + 5 + 8 (from B1s.sta); about 24 s per iteration on average

Preload (section force at the pretension cut / at the first engaged thread, N):
- after A: POST 1015.0 / 1010.3 (target 1016); M4_0 50.0 / 47.7 (target 50); M4_1 50.0 / 47.6 (target 50); M4_2 50.0 / 47.6 (target 50); M4_3 50.0 / 47.5 (target 50); M5_0 50.2 / 45.5 (target 50); M5_1 50.4 / 45.7 (target 50); interface F_y {'P_S_PBS_U': -1227.3, 'P_S_PBC_D': 106.2, 'P_S_SEAT': -957.9}
- after B: POST 1015.0 / 1010.3 (target 1016); M4_0 50.0 / 47.7 (target 50); M4_1 50.0 / 47.6 (target 50); M4_2 50.0 / 47.6 (target 50); M4_3 50.0 / 47.5 (target 50); M5_0 857.0 / 775.4 (target 853); M5_1 859.2 / 779.1 (target 853); interface F_y {'P_S_PBS_U': -1227.4, 'P_S_PBC_D': 1811.1, 'P_S_SEAT': -957.9}
- after C: POST 1015.7 / 1010.8 (target 1016); M4_0 1302.9 / 1241.6 (target 1302); M4_1 1302.4 / 1238.6 (target 1302); M4_2 1302.3 / 1240.6 (target 1302); M4_3 1300.9 / 1236.3 (target 1302); M5_0 857.2 / 775.6 (target 853); M5_1 859.4 / 779.3 (target 853); interface F_y {'P_S_PBS_U': -6888.9, 'P_S_PBC_D': 1811.2, 'P_S_SEAT': -958.8}

Selected B1s gate lines:
```
GATE B1s converged: PASS
GATE B1s preload_force: PASS (max |section/target - 1| 0.0075; tolerance 1 %, method mpc)
GATE B1s first_thread: FAIL (max |thread/band - 1| 0.0952)
GATE B1s interfaces_compressive: PASS
GATE B1s must_stay_open: PASS {'post/B2c notch': 0.7144, 'PBC/B2u': 1.1183, 'post/B2 (B2u lap side, y > -33.25)': 0.7201, 'M5 shank/B2c hole 0': 0.6009, 'M5 shank/B2c hole 1': 0.5975}
GATE B1s seat_contact: FAIL (closed 0.768, sectors [0.118, 0.806, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 0.972, 0.25, 0.0])
GATE B1s separation: FAIL {'B2u/PBT@L1_SPR1': {'all_closed_near_axes': True, 'frac_open': 0.234}, 'PBT/PBS@L1_SPR1': {'all_closed_near_axes': True, 'frac_open': 0.138}, 'B2c/PBC@L1_SPR1': {'all_closed_near_axes': False, 'frac_open': 0.464}}
GATE B1s shakedown: n/a (fewer than 3 cycles)
GATE B1s fatigue: PASS (min 3.0; route (b) fillet K_t: not evaluated in SA)
GATE B1s post_preload_loss: PASS (F_after_last_U / F_after_C = 0.9833)
GATE B1s seat_mean_pressure: PASS (70.8 <= 624 MPa)
GATE B1s wall: PASS {'L1_SPR1': (4.34, 1.5)}
GATE B1s gap_after_torque: PASS (0.0196 <= 0.02; radial gap hole-wall nodes to the deformed shoulder axis; initial 0.0200)
GATE B1s overall: FAIL (failed: first_thread, seat_contact, separation)
```

### Smoke-level physics indications (SX mesh, LLL, g 0.02, SPR1; NOT gate results, for main's awareness)
- **Seat:** lifts fully on the 330..360° sector at the SPR1 load (sector closed fractions [0.12, 0.81, 1, 1, 1, 1, 1, 1, 1, 0.97, 0.25, 0.0], from 0°). That is the side opposite the 162° spring line. The JOB.md rule ("never fully lifted on any 30° sector") would fail if W1 confirms it.
- **Seat slip:** irreversible slip of about 2.8 µm in cycle 1, with 2.9 µm travel.
- **B2c/PBC:** 46 % of the face is open at load, including within 3 mm of an M5 axis.
- **Slip at the bolted faces:** B2u/PBT travel 1.39 µm (gate 1 µm at the bolted faces).
- **Prop:** the prop reaction peaks at |R| ≈ 145 N at L1 end, (−142.5, −1.4, 26.8) N. The prop gap is 0.0196 mm after C.
- **Post preload retained after U1:** 0.983.
- **Fatigue / wall:** thread fatigue at the post first thread has margin 3.0 (route a only). The wall margin at L1 is 4.34 against need 1.5.

### Measured cost (for the S0 tier estimate)
- **About 15–25 s per Newton iteration** at 226 k dof, 2 threads, with 2 jobs sharing 4 cores.
- **Preload steps need 20–32 iterations.** Each load increment needs 9–17 iterations.
- **Surface-to-surface contact creates about 275 k–420 k ccx contact elements at SX.** This drives both the RSS (3.7 GB) and the per-iteration time.
- **W1 will be much heavier.** The SM level (480 k dof) needed 40–70 s per zero-load iteration at 4 threads (J0_SM, stopped).
- **The JOB.md assumptions look optimistic.** "4 W1 jobs concurrent" and "s1 ≈ 2.5 min per step" are likely out of reach; expect Tier B/C or a re-plan.

## Geometry check (JOB.md: stop if it fails) — FAIL
The T3H geometry was rebuilt exactly as T3H run.sh step 1 (`arm_v2b_t3h.py` with STEP_ONLY=1, gripper STEP md5 b7ec89ef OK). The repo `arm_v2b.py` was restored afterwards. Then `build_t3k.py geocheck`:
- **B2u r8 vs T3H v2b_B2u:**
  - Symmetric difference: 14147 mm³ in total, **7459 mm³ outside the box**.
  - Where: the lower flange band z 118..129 at x 0..60 and x 170..243.5, on both the y 12.8..23.9 and y −33.3..−22.1 sides. The order part has less material there: T3H volume 168485 vs order 161199 mm³.
- **B2c r10 vs T3H v2b_B2c:**
  - Symmetric difference: 16035 mm³ in total, **14414 mm³ outside the box**.
  - Where: the upper flange band z 195..206 over x 0..264 and x 42..219, plus 9 small 4 mm³ differences on the J2 bolt circle near x 0, z 141..183.
- Details: `out/geocheck.log`, `out/geocheck_detail.log`.

These look like real flange (lightening / trim) changes between the T3H model and the order parts. A rebuild artefact is also possible: the STEP md5s cannot be compared because STEP headers carry timestamps, and `arm_v2b_t3h.py`'s own imports are not all md5-guarded. **Main must decide**: accept the order STEPs (then T3H far-field results no longer transfer unchanged), or fix the order parts.

## Deviations from JOB.md (honest list)
1. **Preload method.**
   - `*PRE-TENSION SECTION` on C3D10 is accepted by ccx 2.21, but wrong: in a clamped C3D10 bar, a 1000 N pretension gave 64.8 N reaction (6.5 %).
   - The JOB.md fallback (axial-only thermal shrink of a 1 mm band, `*EXPANSION, TYPE=ORTHO`) works mechanically (bar test 2604 N vs 2576 N estimate). But the preload is then purely internal, ccx's average-force reference is ~0.004 N, and the residual criterion was unreachable: step A did not converge in 17+ iterations.
   - **Used:** an explicit pretension cut. At the bottom plane of each 1 mm band, nodes above are duplicated and joined by linear `*EQUATION`s (u_x, u_z equal; u_y jump = reference node dof 1). Each bolt is force-controlled by a CLOAD on its reference node in its assembly step, then held with `*BOUNDARY, FIXED`. These are the mechanics of the spec's primary method, written by hand.
   - Bar test: 1000.0 N exact, held after FIXED. In B1s every bolt is within 0.75 % of target (spec 1 %).
   - The thermal fallback is still available (`pre=thermal`, with ≤ 2-trial calibration in run.sh).
2. **Rigid groups (J3 tie and BRG3 pin) are linear rigid `*EQUATION`s, not `*RIGID BODY`.**
   - Why: with contact, the nonlinear `*RIGID BODY` MPC diverged at the pin's rotation node.
   - Same constraint for small rotations (NLGEOM off). Case moments go on the rotation node.
   - The pin's x, z equal the master's; y and the rotations are free.
3. **Weak grounding springs.**
   - 0.1 N/mm on 10 nodes × 3 dof per contact-held group (washers, PBT+post, PBS+M4, PBC+M5): 210 springs.
   - They make the zero-pressure start non-singular. Force at µm displacements is < 0.01 N.
4. **M5 snug load of 50 N in step A** (the spec has a snug load only for the M4). It removes the PBC rigid-body modes before step B.
5. **Preload steps A/B/C use one increment (cutbacks allowed).** JOB.md fixes 0.25 increments only for load/unload steps, which are kept.
6. **J0 zero-load step controls.**
   - Change: `*CONTROLS, PARAMETERS=FIELD` C_n 10 and `PARAMETERS=CONTACT` delcon 1.0, for step Z0 only.
   - Why: with zero load the residual is 0 and the displacements are 1e-15 noise. The contact-element count still flickers, so ccx never converged: 60 iterations, then a cutback and restart (`out/jobs/J0/J0_defaultcontrols.cvg`).
   - All other steps use **default** `*CONTROLS`. A delcon 0.01 trial and an R_n relaxation trial were tried and dropped (no gain).
7. **J0 split.** J0 = the zero-load step only. The "after each preload step" checks (targets, first thread, compressive interfaces, must-open) are evaluated on B1's A/B/C steps by the same post code.
8. **Node-to-surface contact was tried and rejected.** It gave 4.1 k contact elements but cut back 3 times on step A. Surface-to-surface is kept (`ctype=n2s` option exists).
9. **Smoke mesh.** SX is not a spec level. W1/W2/W3 are coded but not meshed or run here (the S0 job). The dof caps vs RSS are not measured at W1.
10. **Simplified fastener geometry.**
    - Heads and the M5 flange are plain cylinders: M4 head d7.6 × 2.2; M5 flange d9.99 × 2.75, the min bearing diameter.
    - The M4 shank is at d3; the post free thread is at d3 4.773.
    - The M5 shank is d5 to y −33.35, then d3 into the tapped hole.
    - The post head is modelled at dk 13.0 × 5.5 and is free.
11. **Not implemented yet:**
    - neck fatigue route (b) (fillet K_t from FEA local / nominal), so the gate uses route (a) only;
    - kp extraction (secant / tangent) and the δ breakdown;
    - `post_r9.py` re-run and `kp_table.txt`;
    - seam pad section forces;
    - plastic indentation report;
    - the assembly-HI von Mises check;
    - the λ / Kn sweep comparison in G0;
    - the S1..S4 job lists in run.sh;
    - the P15 separation check is coded but untested (no P15 in the smoke).
12. **Must-stay-open pairs** are checked as geometric minimum node distances on the deformed mesh (every output increment), not as contact pairs. Post head/CV2 is not modelled, as in the spec.
13. **First-thread check.** On SX the section force at the first engaged thread reads 5–9.5 % below the cut-plane force (M4 / M5; post 0.5 %). With only 18–41 faces on a load-transfer plane, this looks like SECTION PRINT resolution, not a code bug. It is reported as FAIL and must be re-checked at W1.
14. **Output size.** Raw `.frd` (> 40 MB at SX) and `.inp` are not committed (`.gitignore`); `.dat`, `.cvg`, `.sta`, logs, meta and summaries are.

## Not run
- The full S0. W1/W2/W3 meshes. λ / Kn sweeps. B3. P15. Cycles 2–3.
