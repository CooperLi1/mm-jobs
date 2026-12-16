# T3K stage S0f: rerun the 7 unfinished S0e cases with solver fixes + corrected gates 3/4 (arm session, 2026-12-16 ~08:30 UTC; main launches)

**Why.** S0e (8 one-case sessions, 04:38-07:40 UTC) finished only E1o. The other 7 stopped on the solver, not on the joint:
- PK2, E1o-, G1o+90: diverged in preload step **B**. Steps A/B/C are the same for every case (no case load yet), and B converged in 5 other sessions. The only difference is the mesh: gmsh meshed with 4 threads, so every session got a slightly different mesh (107 913 to 108 011 nodes). This is numerical luck, not physics.
- PKA2: first L increment (0.25) diverged, displacements of 1e3-1e4 mm (a body lost its constraint while the contact set flickered).
- G1l-90, S4, CR: L converging slowly. They reached load 0.25, 0.25 and 0.75 when the 170-min cap hit. They ran on **2 threads on a 4-core box**.
- E1o converged (147 iterations, 2 h 10 min). Gates 1, 2, 5 and 6 PASS. Seats closed 1.000 in all 12 sectors. Slip ≤ 0.19 µm. Preload retained ≥ 0.998. Gates 3 and 4 "failed" only because of how they were written (below).

**Gate 3/4 error (arm session's spec error, S0E_SPEC).** "Within 3 mm of each axis" measured a disc from the bolt axis. On the PBC face, the ring r 2.16-3.2 sits under the B2c d6.4 clearance hole, so it has no mating surface and is always "open". The same holds for the PBS tap-hole edge (r 1.70) under the PBT clearance hole. E1o: 7-12 open nodes per M4 axis, all at r 1.70-1.99; PBT/PBS annulus r 3.2-6.2 closed 1.000. post_t3k's `separation` check has the same flaw (disc r < 3 + hole radius). Both are replaced below.

## Per session (one case each; same as S0E_ONECASE.md except the 6 changes)
Cases: **PK2, E1o-, G1o+90, PKA2, G1l-90, S4, CR** (7 sessions, launch in parallel). Same repo, md5 checks, `build_t3k.py cases` (ncases must be 26, else stop), seam, mesh SXq g0.02, `inp ... RUN case=<CASE> combo=LLL ncyc=1 p15=0 pre=mpc`.

1. **Deterministic mesh:** run the mesh step with `MESH_THREADS=1` (`MESH_THREADS=1 python3 build_t3k.py mesh SXq 0.02`). Report the node count. It should be the same in all 7 sessions; if it isn't, say so, but don't stop.
2. **All 4 cores:** `apt-get install -y time` first (S0e lost minutes to this). Then `OMP_NUM_THREADS=4 CCX_NPROC_EQUATION_SOLVER=4 CCX_NPROC_STIFFNESS=4 CCX_NPROC_RESULTS=4 /usr/bin/time -v -o time.log timeout 165m ccx <job>`.
3. **Smaller first increments, in the written .inp only** (don't edit build_t3k.py). In `<job>.inp`, for the steps whose comment line is `** --- step B` and `** --- step L1_<CASE>`, replace the data line right after `*STATIC` with `0.1, 1.0, 1e-5, 0.25`. Leave steps A, C and U as written. Print the 2 changed lines with 2 lines of context before running, and put them in the final message.
4. **Partial results on timeout:** every 20 min run `post_t3k.py job` on a copy of the job folder (as several S0e sessions did) and keep the newest partial gate lines, so a timeout still reports the highest converged L fraction.
5. **Gates 3/4 by annulus (replaces S0E_SPEC gates 3 and 4):** use the contact pressure of the slave face at the last converged L increment (L = 1.0 if reached) and report per axis:
   - **Gate 3, B2c/PBC:** closed fraction of PBC-face nodes in the annulus **r 3.2-6.2 mm** about each M5 axis (B2c clearance-hole edge + 3 mm). Pass ≥ 0.5.
   - **Gate 4, B2u/PBT and PBT/PBS:** contact pressure > 0 at every node in the annulus **r_c to r_c + 3 mm** about each M4 axis, where r_c is the clearance-hole radius of the upper part (B2u for B2u/PBT, PBT for PBT/PBS); read r_c from the mesh: the smallest radius at which the upper part has material. Report r_c, node count, closed fraction and min pressure per axis.
   - Also report, as info only, the old disc numbers (r < 3 mm) for comparison with E1o.
6. **Verdict per case (replaces S0E_SPEC "Verdict" for non-convergence):**
   - **PASS:** L = 1.0 and U converged, and gates 2-6 pass (gate 3/4 by annulus).
   - **NO-GO:** at a converged L increment: annulus closed fraction 0 at any M5, a seat sector closed fraction 0, or preload loss > 10 % on any bolt.
   - **Between:** anything else, including non-convergence and timeout. Report the highest converged L fraction and the gate numbers there.

## Final message (the only deliverable)
`# RESULT S0f <CASE>: PASS / Between / NO-GO`, then: node count; the 2 changed `*STATIC` lines; per-step iterations, cutbacks and wall time; highest converged L fraction; gate table 1-6 (annulus per axis for gates 3/4, disc numbers as info); preload table after C and after U; max wall stress point (info); last 30 lines of ccx.log if rc ≠ 0. Do not commit or push.

## Expected
- Time: one case ≤ 165 min of ccx. E1o took 130 min on 2 threads; expect 70-110 min on 4.
- Memory: 7.3 GB peak RSS in S0e; fits 15 GB.

## After S0f (arm session)
- All 8 cases PASS (E1o counts as PASS on the annulus gates once its annulus number for B2c/PBC is in: rerun E1o as an 8th session if main has a slot, same settings; its S0e message truncated that number).
- Then: the remaining 18 cases as a second wave (same per-session settings), or the user decides to order part 2 on the 8.
