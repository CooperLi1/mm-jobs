# JOB v2_arm_soapcovers43: wrist covers rev 11, part A (own gates, CV4 against forearm and head, slide-off, cables, renders). About 60 min.

**Owner:** the arm covers session. Jobs 43 and 44 are ONE check split in two so each fits its time; main launches both at the same time. They supersede job 41. Steps, rules and verbatim line lists as `cloud_jobs/v2_arm_soapcovers38/JOB.md` and its text-only addendum (read it, and 37 / 36 / 34 which it builds on), except where this file differs. This job stands alone.

- J = `$R/cloud_jobs/v2_arm_soapcovers43`, branch `cloud/v2_arm_soapcovers43`, inputs / MANIFEST of THIS job. `soap_wrist.py` rev 11 has NEVER run (no CAD kernel; `ast.parse` + pyflakes + numpy). Crash-only patches; never a dimension, gate or tap.
- NEVER run two CAD runs at once in this job (job 41 lost its verdict that way). One process at a time, in the order below.
- NEVER set `W5=1`: that tap is dropped for good.
- HARD RULE: at 95 min wall time since the job started, stop waiting: kill what still runs and report what the logs hold (say which row was running and its last log line). Target is under 80 min.
- `all_true` is False in both jobs by design. The verdict of this job is the line `all_true_A ... | gates NOT evaluated in this job: [...] | pose rows in the other job: [...]`: copy it verbatim. The whole check is true only if all_true_A (job 43) and all_true_B (job 44) are both True.
- RESULT FORMAT: parts titled `R43 part k/N`. EACH PART IS ITS OWN ASSISTANT TURN: after each part run a trivial Bash `true` call, then write the next part (in jobs 40 / 41 the parts went out as one message and were cut at 1400 characters). Part 1 = the `all_true_A` line, the VERDICT line, and every False key with the log row it comes from, verbatim. Then the fenced blocks of the job 38 addendum, one or two per part.
- Step 1: forearm, as job 38 (`T14=1 xvfb-run -a python3 -u soap_forearm.py`, about 7 min): the wrist script reads the CV3 STEPs.
- Step 2: `OWNONLY=1 xvfb-run -a python3 -u soap_wrist.py > $J/out/soap_wrist_own.log 2>&1` (about 7 min). Report its `pass_own_only` line in part 1 as well.
- Step 3: `export CQW=$R/handoff/cqw_pkg; export PYTHONPATH=$CQW:$PYTHONPATH; SWEEPS=A xvfb-run -a python3 -u soap_wrist.py > $J/out/soap_wrist_A.log 2>&1`. Runs: both own rows, exact home overlaps, shrink, hood key, tap gate, screws / nuts, slide-off, `CV4 vs link 3 + CV3 over q4`, `CV4 vs link 5 + CV5 over q5`, cables + both CONTACT BLOCK lines, renders. The other pose rows print `NOT IN THIS JOB`.
- Renders: if `cqw.render` cannot be imported the script prints `renders skipped` and ends with its normal rc: not a failure; say so. If PNGs are made: VIEW each one and describe it in one line.
- Step 4: STL as job 38 (`inputs/to_stl.py`).
- No switch runs unless a part is invalid (then `HOOD=0` or `ROOF=0` with `SWEEPS=A OWNONLY=1` only).
- What changed since job 41 and what to expect (numpy / hand):
  - `exact home overlaps`: CV4_out against the fork-hub M4 heads (h_B4j4) was 24.3 mm3: expected 0. CV4_out bbox x about 488.7 .. 561.05 (round hub cap r 20.3 behind the rear cut at x 502), ymax 72.8. `CV4 own` h_B4j4 expected about 0.8 .. 0.9. Line `CV4 pods valid ... edges`: the new entry `CV4_out hub cap` should say fillet.
  - Both shrink lines: KP_J6T expected about 1.1 (was 0.91; roof underside raised 0.2). Own gated KP_J6T about 1.4.
  - `hood key`: all six directions > 0 (the -z one was 0), nominal 0. Pods now carry a ledge under each hood tongue.
  - `CV4 own`: the hood ends and the pod ribs / ledges are no longer declared seats (there is no B4 metal under them): every one must read >= 1.2 on its own. Report any that does not, with its points.
  - `CV4 vs link 3 + CV3 over q4` (job 43): was 1.97, need 2. The hole round the shoulder screw is 0.4 wider. Report the lowest eight entries with body names, poses and points whatever the value.
  - `free loops vs pods`: loop J6u against CV4_out expected about +0.9 (numpy), against CV4_in about +0.3.
