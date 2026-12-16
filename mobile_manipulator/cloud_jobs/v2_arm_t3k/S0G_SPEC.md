# T3K stage S0g: post-seat lift vs post preload (arm session, 2026-12-16 ~14:30 UTC; main launches if the user picks it)

**Why.** S0f finished all 8 cases at L = 1.0. Plate joints (gates 3/4) pass everywhere and wall margins are ≥ 4.4. What failed is gate 2, the post-B seat: the 330–360° sector lifts fully in PK2, PKA2, S4 and G1l-90. CR's minimum sector is 0.171. The overhead cases E1o, E1o- and G1o+90 have the spring slack, and their seat stays closed at 1.000.
- The SA smoke test showed the same lift with spring 1 alone (B1s, sectors ... 0.25, 0.0). So spring 1's 377 N side pull on the post lifts the seat. The arm case loads don't.
- All S0f runs used post preload LO = 1016 N. That is 5.9 N·m with K 0.25, −6 % torque and 11 µm embedding, so a 2681 N loss.
- Seat lift falls as post preload rises. If a higher post torque closes the seat, part 2 metal is unchanged (only the assembly torque changes). If it doesn't, the fix is in the PBS seat geometry and part 2 must wait.

## Sessions (3, parallel, one case each, exactly as S0F_SPEC except the preload edit)
| Session | CASE | Post LO preload | Torque it stands for (LO, K 0.25, −6 %, 2681 N loss) |
|---|---|---|---|
| S0g-1 | PK2 | **2000 N** | 7.5 N·m |
| S0g-2 | PK2 | **3000 N** | 9.1 N·m |
| S0g-3 | G1l-90 | **3000 N** | 9.1 N·m (worst seat in S0f: two sectors at 0) |

Everything else is the same as S0F_SPEC items 1–5:
- repo, md5 checks (build_t3k.py 0c05b44a…, post_t3k.py fa8bd0d7…, run.sh fbb6727e…, checked BEFORE the edit below);
- cases (ncases 26);
- seam 5;
- `MESH_THREADS=1` mesh SXq 0.02 (expect 107 972 nodes);
- inp `RUN case=<CASE> combo=LLL ncyc=1 p15=0 pre=mpc`;
- the two `*STATIC` edits (B and L1 → `0.1, 1.0, 1e-5, 0.25`);
- 4 threads, `timeout 165m`;
- 20-min partial posts;
- annulus gates 3/4.

**The one extra edit, made after the md5 check and before `cases`/`inp`:**
```
grep -c "P=dict(L=1016.0, H=6949.0)" build_t3k.py   # must print 1, else STOP and report
sed -i 's/P=dict(L=1016.0, H=6949.0)/P=dict(L=<PRELOAD>, H=6949.0)/' build_t3k.py
grep -n "^PRE = " build_t3k.py; md5sum build_t3k.py
```
`<PRELOAD>` = 2000.0 or 3000.0 per the table. The final message must say:
- after C, the POST band force (must be within 1 % of `<PRELOAD>`);
- the POST "gap after torque" (gap_after_torque gate, must stay ≤ 0.02);
- seat peak pressure and seat_mean_pressure (must be ≤ 624 MPa).

## Verdict per session
- **Seat closed:** at L = 1.0 every 30° seat sector closed fraction ≥ 0.3 (gate 2), and gates 3/4 pass.
- **Seat lifts:** any sector at 0.
- Report all 12 sector values, the slip table (gate 5) and preload retained (gate 6) as in S0f.

## Final message
`# RESULT S0g <CASE> P<PRELOAD>: seat closed / seat lifts / Between`. Then give:
- node count;
- the PRE line and the md5 after the edit;
- the changed `*STATIC` lines;
- per-step iterations and wall time;
- highest converged L;
- the gate table 1–6;
- POST force after C and after U;
- seat mean and peak pressure.

Keep it under 1300 characters, or use numbered parts. Do not commit or push. Never call anything ready.

## Time
Each session runs about 2 h 30 min to 2 h 45 min of ccx (S0f: 1 h 49 min to 2 h 40 min). Peak RSS is about 7.4 GB.

## After S0g (arm session)
- **Seat closed at 3000 N:** the 9 N·m torque must still be checked against the shoulder-screw vendor's torque limit (ISO 7379 limits torque at the small shoulder seat; no number found yet). HI at 9.1 N·m ≈ 10.7 kN in the d4.4 neck ≈ 700 MPa before torsion, against 12.9 yield 1080 MPa.
  - Torque OK: order part 2 unchanged and change the build-sheet torque.
- **Lifts at 3000 N:** the seat or post geometry must change (PBS), and part 2 waits.
