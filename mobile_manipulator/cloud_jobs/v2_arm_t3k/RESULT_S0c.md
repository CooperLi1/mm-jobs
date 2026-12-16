# RESULT S0c (checkpoint): B1 running on reduced SXq (SXr OOM)
start 00:32 UTC 2026-12-16, hard stop 03:17 UTC. Order STEP md5 OK (320395c2, 0ba67abd).
Geocheck: B2c 6.1 mm3 at (264,162.2) = J3-centre M6 tap drawn at SCS pilot d5.16 (arm owner): class 'tap-pilot ring'; continuing.
## 01:00 checkpoint
- SXr as specified (SX field; contact 0.6 within r8 of M5 and M4 axes in a +-0.5 mm slab at B2c/PBC y-33.25, B2u/PBT y19.15, PBT/PBS y12.8; seat 0.3; neck 0.3; first thread 0.8): 165 854 nodes, 497 562 dof, 91 150 C3D10, 0 bad Jacobians, 0.7 min. B1 deck written; ccx **OOM-killed (15 GB limit)** in the first SPOOLES factorisation. SXr is NOT usable on this box.
- Retry 1 'SXq' (M5 r8, M4 r5): 391 914 dof; runs (peak ~6-9 GB) but ~100 s per Newton iteration with 1.15 M contact elements (SX: 24 s) -> A/B/C alone would not finish before the hard stop. Aborted after 4 iterations (logs in out/jobs/B1_r8m4_aborted).
- Retry 2 'SXq' (M5 r5.5, M4 r4.5; seat 0.3, neck 0.3, thread 0.8, contact 0.6 unchanged): 122 298 nodes, 366 894 dof, 67 598 C3D10, 0 bad Jac. B1 (SPR1 LLL, 3 cycles requested, no P15, 2 thr) started 00:59 UTC. DEVIATION: refinement radius cut from 8 to 5.5 (M5) / 4.5 (M4) because of memory and per-iteration cost; still covers the 3 mm gate radius.
- Retry 2 also ~100 s/iter (1.03 M contact elements); aborted. Retry 3 (current, started 01:03:25 UTC): 'SXq' = SX field + M5/PBC contact 0.6 within r5.5, seat 0.3, neck 0.3, first thread 0.8, **M4 plate contact faces NOT refined (SX 1.6)**: 107 992 nodes, 323 976 dof, 59 830 C3D10, 0 bad Jacobians, 0.56 min; 690 k contact elements; ~60 s per Newton iteration at 2 threads (peak RSS ~8 GB). Projection: A/B/C ~83 iterations -> ends ~02:30 UTC; only ~L1 can follow before the 03:17 hard stop. 3 (or 2) cycles are NOT reachable; will report the last completed step.
## 01:27 checkpoint
B1 step A at iteration 21 (60-63 s/iter, RSS ~8 GB, contact elements 690k -> 542k). Not yet converged; no gate numbers yet.
## 01:52 checkpoint
B1 step A converged (30 iterations, ~34 min). Step B at iteration 16. ~60 s/iter. Projected: B done ~02:10, C ~02:30, L1 would need ~50 more minutes (hard stop 03:17).
