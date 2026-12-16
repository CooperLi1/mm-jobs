# JOB v2_arm_soapcovers46: wrist covers rev 12, part B (the remaining pose rows: CV4 against the gripper, head against everything, park). About 65 min.

**Owner:** the arm covers session. Jobs 45 and 46 are ONE check split in two so each fits its time; main launches both at the same time. They supersede jobs 43 / 44. Steps, rules and verbatim line lists as `cloud_jobs/v2_arm_soapcovers38/JOB.md` and its text-only addendum (read it, and 37 / 36 / 34 which it builds on), except where this file differs. This job stands alone.

- J = `$R/cloud_jobs/v2_arm_soapcovers46`, branch `cloud/v2_arm_soapcovers46`, inputs / MANIFEST of THIS job. `soap_wrist.py` rev 12 has NEVER run (no CAD kernel; `ast.parse` + pyflakes + numpy). Crash-only patches; never a dimension, gate or tap.
- NEVER run two CAD runs at once in this job (job 41 lost its verdict that way). One process at a time, in the order below.
- NEVER set `W5=1`: that tap is dropped for good.
- HARD RULE: at 95 min wall time since the job started, stop waiting: kill what still runs and report what the logs hold (say which row was running and its last log line). Target is under 80 min.
- `all_true` is False in both jobs by design. The verdict of this job is the line `all_true_B ... | gates NOT evaluated in this job: [...] | pose rows in the other job: [...]`: copy it verbatim. The whole check is true only if all_true_A (job 45) and all_true_B (job 46) are both True.
- RESULT FORMAT: parts titled `R46 part k/N`. EACH PART IS ITS OWN ASSISTANT TURN: after each part run a trivial Bash `true` call, then write the next part (in jobs 40 / 41 the parts went out as one message and were cut at 1400 characters). Part 1 = the `all_true_B` line, the VERDICT line, and every False key with the log row it comes from, verbatim. Then the fenced blocks of the job 38 addendum, one or two per part.
- Step 1: forearm, as job 38 (about 7 min): the wrist script reads the CV3 STEPs.
- Step 2: NONE (no OWNONLY run here; job 45 does it).
- Step 3: `SWEEPS=B xvfb-run -a python3 -u soap_wrist.py > $J/out/soap_wrist_B.log 2>&1`. Runs: both own rows and the own gates again (about 7 min, needed as setup), then `CV4 vs link 6 over q5 x q6` (14144 poses, about 32 min in job 41 with a second run alongside: do NOT thin it), `CV5 vs link 4 + CV4 over q5`, `CV5 vs link 6 over q6`, `CV5 vs link 3 + CV3 over q4 x q5`, the two park rows and the two park-approach rows. Slide-off, cables and renders are NOT run here by design (`slide-off NOT RUN`, `cable check not run: SWEEPS=B` are expected lines, not failures).
- Step 4: none (no STL, no renders).
- No switch runs.
- RESULT RULE, added: write the numbered parts as PLAIN VISIBLE TEXT MESSAGES (in jobs 42-44 the parts did not show in the log; only the final summary did). The FINAL message must ITSELF hold: the `all_true_B` line, the VERDICT line, every False key with its full log row, and the five `SOLID` lines (volumes).
- Expected (job 44 figures): all ten rows pass: `CV4 vs link 6` min 2.04, `CV5 vs link 6` 2.2, `CV5 vs link 4 + CV4` 2.14. Changes since job 44 that touch these rows: hood slab front edge 562.5 -> 559.7 (further from the head), inboard pod bottom skirt 0.4 thinner, nut hood on CV5_R starts 0.3 further forward. `halves overlap ... shrunk`: both 0 expected, copy the line with its `overlap bbox (where)`.
- Part 1 must list `gates NOT evaluated in this job` exactly as printed.
