# T3K notes: how cloud_spec_t3k.md handles each point of Astra r9 #12 and #13, plus the errors found in T3J (2026-12-15)

Every Astra claim below was checked against the files it cites:
- `cloud_jobs/v2_arm_t3h/out_B2/GATES.txt` (md5 35c2a80b…)
- `inputs/fea_v2b_t3h.py`
- `run.sh`
- `out_B2/B2_t3h_W3.log`
- `cad/v2_arm_r14/seam_fuse.py` (md5 6efedbaa…)

## Astra #12 (case selection and boundary conditions)

| Claim | Verified? | Evidence | T3K |
|---|---|---|---|
| PK2 needs 1.5, not 1.0 | **TRUE** | GATES.txt line 20 (PK2 need 1.50); `fea_v2b_t3h.py extra()` gives `('PK2', ..., 1.5)` | PK2 at 1.5. PKA2, PKA3, G2o and G2o− stay at 1.0. |
| G1o+90 was omitted, and it failed T3H convergence at (80.6, 19.1, 188.8) | **TRUE** | GATES line 24 is a P39 rule fail: spread 5.4 % > 5 %, SEC not eligible (no section within 2 mm). Its margin, 2.88 against 1.5, is high, but the case is unqualified. | All 25 cases are restored. A gate sphere and fixed section are added at (80.6, 19.1, 188.8). |
| Both E1o cases govern at (70.3, −33.1, 137.7) | **TRUE** | GATES lines 29–30. Margins are 8.36 and 12.12, so it is low risk, but T3J's "> 90 mm from any changed feature" was false. The point is ~53 mm from the post axis, on the B2c band that T3J itself listed as changed. | Restored, in the overhead chain. |
| `seam_fuse.py:17` uses R5 pads, not d6 | **TRUE** | Line 17 gives `'B2': ('B2u', -1, 'B2c', 1, 5.0)`. The pads are radius 5 (d10), and the PADS reader also uses `_rp` 5.0. T3J said "d6 patches". | T3H seam model reproduced exactly (R5, 0.5 skin gap). An R3 sensitivity (S2g) covers "check seam compliance". |
| Restore actual pose-dependent spring loads, including the slack overhead state | **TRUE as a criticism of T3J's text** | T3H already did this (SPR1_POSE=1, SPR1_QLEVEL=−15). The W3 log gives 377.4 N at (−359.8, 0, 113.9) for the level/PK cases and **0 N** for every overhead case. T3J's "377.4 N at the case's pull angle" would have put 377 N on the overhead cases. | Per-case vectors are tabled, and `build_t3k` must reproduce the log lines. |
| Restore the 159 MPa yield basis | **TRUE** | `run.sh` sets MAT_SY=159; the log prints "yield basis 159.0 MPa". T3J only said "as T3H". | Stated explicitly. 304 is taken at 205. |
| Restore radial-only BRP support | **TRUE** | `fea_v2b_t3h.py` l.131–132; log "6808 BRP support RADIAL-ONLY x,z". | Stated. |
| Restore the translated J3 bearing point | **TRUE** | `real_pin` (l.58–66): log "real pin: master [264 0 162.2] -> [264 -51.75 162.2]". The BRG3 pin is also radial-only, since `real_pin`'s default comps are (0, 2). | Stated, including the moment transfer. |
| Include mixed preload extremes, esp. HI post / LO M4 / LO M5 | Valid | — | HLL is run. The fractional set is LLL / HLL / LLH / HHH, each the worst corner of a gated quantity. The other 4 combos are checked on SPR1 (S2a); any combo that governs by > 3 % is added. |

## Astra #13 (contact and convergence)

| Claim / ask | Verified? | T3K |
|---|---|---|
| The M6 d3 core 4.773 has a 0.194 mm radial gap to the 5.16 pilot, so the tie is unreliable | **TRUE**: (5.16 − 4.773)/2 = 0.1935 | The engaged length is modelled at the pilot diameter and fragmented, so screw and plate share nodes; no `*TIE`. Thread stress comes from section resultants on d3. J0 checks: zero load gives zero stress, merged-node counts are printed, pretension and first-thread forces match the targets, and the ccx warnings are grepped. |
| Model the d6.427 seat limit | TRUE (6.3 + 0.127; with the 7.651 effective shoulder this gives the 0.612 band) | PBS hole at d6.427; 0.15 shoulder edge break; seat band meshed at 0.15 / 0.10 / 0.07. |
| Offset the entire PBC assembly | Valid | PBC + both M5 are translated by (c − g) along 342.4°. The B2c d6.4 holes stay fixed. |
| Refine at the 0.612 bearing width and the 0.53 fillet | Valid | Local sizes per mesh level are tabled. |
| Specify and sweep the friction stick slope | Valid | λ nominal 1e6 N/mm³, swept over 1e5 and 1e7, with a rule for switching. K_n is also specified and swept ×0.2. |
| Separate recoverable tangential compliance from irreversible slip | Valid | Irreversible = CDIS_t − CSTR_t/λ per node. Drift per cycle, sliding travel and the recoverable part are reported separately. |
| Enough cycles to show stabilisation | Valid | ≥ 3 cycles on every governing run, up to 5. A shakedown criterion is stated; failing it is FAIL (ratchet). S1 chained runs are 1 cycle with a 1.1× need allowance, verified by S2. |
| Gate separation and fatigue at ≥ 1.5 independently of correlation | Valid | P15 proof step for separation. Fatigue comes from FEA section ranges over all increments of the stabilised cycle, with two routes for the neck (K_f applied once). The hand comparison is report-only. |
| SEC cannot rescue unconverged contact | Valid | Stated: an unconverged step is FAIL for that run. |
| The SPR1 sweep implies 66 jobs per mesh, not 58 | **TRUE** for T3J's literal matrix | (12 × 2 × 2) + (3 angles × 2 × 2) + (3 angles × 2 for g 0.06) = 66. T3K gives a full job table: 45–46 ccx jobs, ~190 case-cycles. |
| Benchmark one nonlinear W1 and one W3 case before committing | Valid | S0 runs B1 (W1, 3 cycles) and B3 (W3, 1 cycle, 90 min cap). Gate G0 picks tier A, B or C from the measured s1, s3 and RSS; Tier C cannot pass. |

## Errors found in T3J beyond Astra's list

1. **The SPR1 angles 157°, 168° and 180° at 377.4 N each are not physical.** The T3H spring curve is in `v2b_geom.json` SPRING (`f1_` in `fea_v2b_t3h.py`):

   | q2 | Spring load | Direction |
   |---|---|---|
   | −15 | 377.4 N | 162.4° |
   | 50 | 150.3 N | 158.4° |
   | ≈ 53 to ≈ 189 | **0** (slack) | — |
   | 190 | 140.6 N | 179.0° |

   The loaded direction never reaches 168°, and 180° is never reached at 377 N. T3K uses SPR1 (q2 −15) and SPR1b (q2 190).

2. **The PBC offset direction was 348.5°.** The load line at q2 −15 is 162.4°, so the push direction is 342.4°. The ~6° difference changes the contact-point gap by under 1 µm, but the spec now uses the real load line.

3. **T3J offset only the PBC hole centre, not the PBC and its screws.** This is fixed.

4. **T3J used r9 values throughout.** It had:
   - M5 × 8 with 2.12 mm engagement;
   - PBC .119;
   - B2c d6.5 holes;
   - M5 LO 638 N at 9 µm.

   The r10 values are now used:
   - M5 × 10 with 2.775 mm engagement;
   - PBC .125;
   - B2c d6.4 holes (per the coordinator; the brief said d6.2);
   - M5 at 4.0 N·m, giving LO 853 N with VDI 10 µm (shear) and HI 5653 N.

5. **The pass criterion was "agree with `post_r9` within 25 %".** It is replaced by absolute FEA margins.

6. **Slip was checked at cycle 2 only.** It is now checked over ≥ 3 cycles, with full-cycle ranges.

7. **T3J ran three meshes globally (1.1 / 0.6 mm) on a contact model.** Its 5 h estimate was not benchmarked, and the meshes would exceed the memory budget. T3K uses capped dofs, local refinement and a benchmark gate.

8. **T3J's preload step tightened all fasteners at once.** T3K follows the real assembly order (post → M5 → M4, with an M4 snug load) and reports the gap after each torque, as Astra #7 asks.

9. **T3J had no proof step for separation, no plasticity for the seat indentation or preload loss (Astra #5), and no check of the pairs that must stay open.** All three are added.

## Design risks seen while writing (not FEA-spec items; for main)

- **M5 LO preload 853 N** (VDI 10 µm) is below Astra #3's ≥ 940 N per screw screening demand. With the brief's 9 µm it would be 1014 N. The PBC/B2c slip result from T3K decides this, but the hand screen fails at 10 µm.
- **M5 strip at 4.0 N·m.** Astra #2 needs ≥ 2.402 mm engagement at F 4947 N. At HI 5653 N the need scales to 2.745 mm, against 2.775 available: margin ≈ 1.52, borderline.
- **Process.** LESSONS.md was not edited; this task was limited to these two files. Main may want an entry: "a cloud FEA spec that drops cases must check every governing point against the T3H GATES table, and must copy the seam / support / spring basis verbatim".
