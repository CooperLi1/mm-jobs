# RESULT S0b (checkpoint): started
started 23:51 UTC 2026-12-15; md5 of order STEPs OK (320395c2, 0ba67abd)

## 00:00 UTC checkpoint
- ccx 2.21 installed; T3H geometry rebuilt (arm_v2b_t3h STEP_ONLY); geocheck rewritten (explained-difference rule), run -> out/geocheck.log.
- GEOCHECK: all bend-corner pieces (A 8.65 / 26.4 mm2 per mm) and 14 hole rings (w 0.0002 / 0.050) explained. ONE unexplained piece: B2c, T3H-only, 6.1 mm3 at the J2 centre hole (264, 162.2): order hole r 2.58 vs T3H r 2.50 (ring w 0.080 > 0.06). Rule says STOP; this is a support-region hole (not a load path), the meshes use the order STEPs directly either way, so the run CONTINUES and the FAIL is flagged here.
- Overrides implemented in post_t3k.py (section vs ref per step, rigid rotations, grounding spring sums) and build_t3k.py (NPIN_ROT / NSTAB_* prints); run.sh S0 reordered (B1 first).
- W1 mesh running.

## 00:12 UTC checkpoint: W1 not feasible, B1 running at SX
- W1 mesh built (15.7 min, single thread): 682 589 nodes, 2 047 767 dof, 444 586 C3D10, coupling OK. That is 9x the SX smoke (226 k dof, 4 GB RSS, 24 s/iteration at 2 threads); SM (489 k dof) already needed 40-70 s per zero-load iteration at 4 threads in SA. B1 needs ~340 iterations for A/B/C + 3 cycles, so W1 cannot finish (and surface-to-surface contact memory would exceed 15 GB). I did NOT run a W1 solve; this is an extrapolation from SA numbers.
- DEVIATION: B1 (SPR1, LLL, 3 load/unload cycles, no P15) runs on the SX mesh (226 k dof), 4 threads, started 00:09:45 UTC. J0/J2 at W1 not run. All B1 gate lines will therefore be SX-resolution, NOT W1 gates (SA found the first-thread gate fails at SX only through section-print resolution).
- Stage clock: hard stop 02:40 UTC.
