# JOB v2_arm_soapcovers45: wrist covers rev 12, part A (own gates, CV4 against forearm and head, slide-off, cables, renders). About 60 min.

**Owner:** the arm covers session. Jobs 45 and 46 are ONE check split in two so each fits its time; main launches both at the same time. They supersede jobs 43 / 44. Steps, rules and verbatim line lists as `cloud_jobs/v2_arm_soapcovers38/JOB.md` and its text-only addendum (read it, and 37 / 36 / 34 which it builds on), except where this file differs. This job stands alone.

- J = `$R/cloud_jobs/v2_arm_soapcovers45`, branch `cloud/v2_arm_soapcovers45`, inputs / MANIFEST of THIS job. `soap_wrist.py` rev 12 has NEVER run (no CAD kernel; `ast.parse` + pyflakes + numpy). Crash-only patches; never a dimension, gate or tap.
- NEVER run two CAD runs at once in this job (job 41 lost its verdict that way). One process at a time, in the order below.
- NEVER set `W5=1`: that tap is dropped for good.
- HARD RULE: at 95 min wall time since the job started, stop waiting: kill what still runs and report what the logs hold (say which row was running and its last log line). Target is under 80 min.
- `all_true` is False in both jobs by design. The verdict of this job is the line `all_true_A ... | gates NOT evaluated in this job: [...] | pose rows in the other job: [...]`: copy it verbatim. The whole check is true only if all_true_A (job 45) and all_true_B (job 46) are both True.
- RESULT FORMAT: parts titled `R45 part k/N`. EACH PART IS ITS OWN ASSISTANT TURN: after each part run a trivial Bash `true` call, then write the next part (in jobs 40 / 41 the parts went out as one message and were cut at 1400 characters). Part 1 = the `all_true_A` line, the VERDICT line, and every False key with the log row it comes from, verbatim. Then the fenced blocks of the job 38 addendum, one or two per part.
- Step 1: forearm, as job 38 (`T14=1 xvfb-run -a python3 -u soap_forearm.py`, about 7 min): the wrist script reads the CV3 STEPs.
- Step 2: `OWNONLY=1 xvfb-run -a python3 -u soap_wrist.py > $J/out/soap_wrist_own.log 2>&1` (about 7 min). Report its `pass_own_only` line in part 1 as well.
- Step 3: `export CQW=$R/handoff/cqw_pkg; export PYTHONPATH=$CQW:$PYTHONPATH; SWEEPS=A xvfb-run -a python3 -u soap_wrist.py > $J/out/soap_wrist_A.log 2>&1`. Runs: both own rows, exact home overlaps, shrink, hood key, tap gate, screws / nuts, slide-off, `CV4 vs link 3 + CV3 over q4`, `CV4 vs link 5 + CV5 over q5`, cables + both CONTACT BLOCK lines, renders. The other pose rows print `NOT IN THIS JOB`.
- Renders: if `cqw.render` cannot be imported the script prints `renders skipped` and ends with its normal rc: not a failure; say so. If PNGs are made: VIEW each one and describe it in one line.
- Step 4: STL as job 38 (`inputs/to_stl.py`).
- No switch runs unless a part is invalid (then `HOOD=0` or `ROOF=0` with `SWEEPS=A OWNONLY=1` only).
- RESULT RULE, added: write the numbered parts as PLAIN VISIBLE TEXT MESSAGES (in jobs 42-44 the parts did not show in the log; only the final summary did). The FINAL message must ITSELF hold: the `all_true_A` line, the VERDICT line, every False key with its full log row, and the five `SOLID` lines (volumes).
- What changed since job 43 and what to expect (numpy / hand; nothing was run):
  - `CV4 vs link 3 + CV3 over q4`: CV4_in against CV3_in was 1.966 at q4 -89. The inboard pod's bottom skirt is 0.4 thinner (CV4_in bbox zmin 245.0, was 244.6). Expected about 2.33. NEW lines `  row pts CV4 vs link 3 | ...` (eight of them): copy all verbatim.
  - `halves overlap mm3 with one half shrunk`: both 0 expected (CV5_R was 0.224). The line now ends with `overlap bbox (where)`: copy it; if a value is not 0 the bbox is the finding.
  - `free loops vs pods (CONTACT ALLOWANCE)`: loop J5u `surface_inside_cover_zone` 0, fraction 0, min_gap about +0.3 (was -2.47). CV4_top bbox x 553.5 .. 566.4 still (arch), slab front at 559.7; line `CV4_top hood valid ... edges`: every entry must say R3 (the slab is now 6.2 wide with two R3 edges: if `slab top long edges` says square, report it first).
  - `slide-off vs cables`: loop J5u against CV5_R about -0.43 with `need -13.0`, ok True (definition changed for this one free loop; every other entry keeps need 1.4).
  - `hood key`: six directions > 0, nominal 0, as job 43.
