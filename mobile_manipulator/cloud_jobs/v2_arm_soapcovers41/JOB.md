# JOB v2_arm_soapcovers41: wrist covers rev 10 (fixes after job 38; hood without the W5 screw by default). Supersedes job 38. About 100 min.

**Owner:** the arm covers session. Steps, rules and line lists as `cloud_jobs/v2_arm_soapcovers38/JOB.md` INCLUDING its text-only addendum (read it, and 37 / 36 / 34 which it builds on). This job stands alone. Differences:

- J = `$R/cloud_jobs/v2_arm_soapcovers41`, branch `cloud/v2_arm_soapcovers41`, inputs / MANIFEST of THIS job. `soap_wrist.py` rev 10 has NEVER run (no CAD kernel; `ast.parse` + pyflakes + numpy). Crash-only patches; never a dimension, gate or tap.
- Renders: `export CQW=$R/handoff/cqw_pkg; export PYTHONPATH=$CQW:$PYTHONPATH` (main puts the cqw package there). If `cqw.render` cannot be imported the script prints `renders skipped` and ends with its normal rc: that is not a failure; say so. If renders are made: VIEW every PNG and describe each in one line in the final message.
- Step 3 = default run (W5 off). NEW Step 3e, always, after Step 3 (~45 min; drop it only at the hard stop): `W5=1 OUTSUB=w5 xvfb-run -a python3 -u soap_wrist.py > $J/out/soap_wrist_w5.log 2>&1` (hood with the strap + W5 screw): its own fenced block.
- Other planned switches as job 38, only if needed: `HOOD=0`, `ROOF=0`, `XE_EXT=0`, `CV4_PODS=0`.
- New lines to copy verbatim (in addition to job 38's list): `FLUSH hood ...`, `MINWALL design ...`, `hood key (moved 0.45 ...)`, and the `tab wedge` line.
- What changed and what to expect (numpy / hand):
  - `CV4_out` now ends at x 502 at the rear (bbox x about 502.0..561.05); loop J6u against it: numpy +1.58 (job 38: -1.36). `CV4_in` cap: box to y -67.61 + round boss to -69.11 (bbox ymin still about -69.1); loop J6u numpy about +0.3 or better. New key `free_loops_no_penetration` (every free loop except J5u >= 0 against the pods / hood) and `hood_j5u_lift_le_13`.
  - Hub: `CV4 own` h_B4j4 expected about 0.8..0.9 (job 38: 0.6).
  - `CV4 vs link 3 + CV3 over q4`: h_SS4 expected about 2.3 (job 38: 1.5).
  - Cables CV4: USB T4u->C4b expected about 3.2..3.6 (job 38: 2.58).
  - `tab wedge`: two entries only (CV5_L, CV5_R), margin >= 0 expected.
  - Hood (default): no strap, no boss, no screw: `plate screws` has 4 entries; `tap gate` still lists W5 (not used, not gated). `hood key`: six directions > 0, nominal 0; key `hood_keyed_0p45`. Exact home overlaps between CV4_top and the pods: 0 expected (stop ribs 0.3 from the tongue ends).
  - Step 3e (W5=1): 5 plate screws; W5 tap gate entry: report every field (job 38 said 0.87 somewhere in it: say which field).
