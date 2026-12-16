# JOB v2_arm_soapcovers38: wrist covers rev 9 (rev 8 + fork-top hood CV4_top on tap W5 + roof lid corners R3). About 95 min.

**Owner:** the arm covers session. Everything as `cloud_jobs/v2_arm_soapcovers37/JOB.md` (which builds on 36 and 34: read them). This job stands alone. Differences:

- J = `$R/cloud_jobs/v2_arm_soapcovers38`, branch `cloud/v2_arm_soapcovers38`, inputs / MANIFEST of THIS job. `soap_wrist.py` rev 9 has NEVER run (no CAD kernel; `ast.parse` + pyflakes + hand numbers). Crash-only patches; never a dimension, gate or tap.
- Steps 0 .. 4 as job 37 (to_stl.py now also writes CV4_top.stl). `out/soap/CV4_top.step` MUST be copied to `$J/out/soap/`: the arm session re-solves loop J5u against it.
- Planned switches, each only if needed and time allows: `XE_EXT=0 OUTSUB=xe0`; `ROOF=0 OUTSUB=noroof`; `CV4_PODS=0 OUTSUB=plates` (also drops the hood); NEW `HOOD=0 OUTSUB=nohood` (pods + roof without the hood, if the hood is invalid / multi-solid).
- New in rev 9, expected (hand numbers only):
  - Part `CV4_top`, 1 valid solid, about 6 .. 8 cm3: slab x 553.5..562.5, y -48.4..62.3, z 328.25..331.45; arch x 554.1..566.4, y -39.9..-20.2, top z 343.0 with a tunnel for the USB; strap y 20.5..28.5 to a boss at (584, 24.5); legs + tongues at both ends (tongues z 324.3..325.2 under the pods' top skirts). Line `CV4_top hood valid ... edges {...}`: copy it (every entry should say R3; `square` = that radius failed).
  - `tap gate`: W5 entry; `plate screws`: 5 entries (W1..W4 + W5, dir (0, 0, -1)).
  - `CV4 own`: hood against KP_J5 about 1.2 (slab underside over the strip, arch walls over the T4u plate), B4 >= 1.2 away from the boss / tongue seats. Exact home overlaps: none expected between CV4_top and CV4_out / CV4_in (0.25 / 0.3 play).
  - Cables CV4 (fixed >= 3): `USB T4u to C4b` about 3.0 in the tunnel (marginal by design), loops J4a / J4b / J4u against the arch rear and the slab rear edge: unknown, report gap + pose + points for each.
  - Two `CONTACT BLOCK` lines + the `free loops vs pods (CONTACT ALLOWANCE)` line: copy all three verbatim (hood to riser exit, need 15: hand 40; loop J5u penetration into the hood = its accepted lift; no pinch need 13; roof corner against link 4).
  - `CV4 vs link 3 + CV3 over q4`: the slab's rear edge (x 553.5) and the arch stand over the fork gap: report the lowest eight with poses (forearm walls at the q4 ends are the risk). `CV4 vs link 5 + CV5 over q5`: hood against the head roof / keeper sweep.
  - New verdict keys: `hood_riser_exit_ge_15`, `hood_edges_r3`, `roof_corner_no_pinch_13`. `cables_ge_3` no longer counts loop J5u against the roof.
- Renders new: `CV5_CV4_top_alone_outside` / `_inside`, `CV5_fork_top_closeup`, `CV5_fork_top_iso_in`. LOOK and say: do hood + pods read as one shell from above (gap between the hood legs and the pod skirt ends), what of the tab top is still bare (expected: KP_J5 strip, J5 rear screw heads, USB from x 566 to the riser, the riser), does anything cut through KP_J5, the USB or the pods.

## Addendum 12-16: results return ONLY as text in the run's final message (no file comes back: no PNG, STEP, STL, log)
Do every step as above (the files still go to `$J/out/` in the session), but the FINAL MESSAGE is the deliverable. Keep it complete rather than short. Print ONE fenced block per step (Step 1 forearm, Step 2 OWNONLY, Step 3 full run, Step 4 STL, and one per planned switch run that was made: HOOD=0, ROOF=0, XE_EXT=0, CV4_PODS=0), each with, verbatim from that step's log:
- the `script soap_wrist.py md5` and `arm` lines (Step 1: the forearm script md5 line), rc;
- every `SOLID <name> vol <mm3> bbox <6 numbers> valid <bool> solids <n>` line (one per part: CV5_L, CV5_R, CV4_out, CV4_in, CV4_top) and the part table lines;
- every gate line: `VERDICT own`, `pass_own_only`, `VERDICT`, `all_true ... not True now`, both `CONTACT BLOCK` lines, the `free loops vs pods (CONTACT ALLOWANCE)` line, `tap gate`, `plate screws`, every `screw` and `nut` line, `clamp`, `keys on B5`, `tab wedge`, `halves overlap`, both shrink lines, `exact home overlaps`, both `slide-off` lines + `slide-off hooks`, `slide-off vs cables`;
- every `own` line, every `  row` line, `sweep rows that did NOT run`, every `neighbour exact` line, `neighbours under their need`, every `verdict row` line, `cable gaps CV4`, `cable gaps CV5`, every `CABLE UNDER` line, `cable clouds`, `cable poses`;
- the `CV4 pods valid`, `CV4_top hood valid`, `head shell valid ... roof` lines, every NOTE line;
- every `FILLET FAILED` / WARNING / `D22 FAIL` / Traceback line with 20 lines of context before and after;
- Step 4: every line of to_stl.log.
After the blocks: the list of PNGs viewed with one line each (what is seen), since the pictures themselves do not come back.
`RENDER_ONLY=1` (new switch in soap_wrist.py: build + render, no sweeps / cables / exact overlaps / slide-off; its verdict is not a result) is for the local re-render afterwards: do NOT use it in this job.
