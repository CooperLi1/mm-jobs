# JOB v2_arm_soapcovers44: wrist covers rev 11, part B (the remaining pose rows: CV4 against the gripper, head against everything, park). About 65 min.

**Owner:** the arm covers session. Jobs 43 and 44 are ONE check split in two so each fits its time; main launches both at the same time. They supersede job 41. Steps, rules and verbatim line lists as `cloud_jobs/v2_arm_soapcovers38/JOB.md` and its text-only addendum (read it, and 37 / 36 / 34 which it builds on), except where this file differs. This job stands alone.

- J = `$R/cloud_jobs/v2_arm_soapcovers44`, branch `cloud/v2_arm_soapcovers44`, inputs / MANIFEST of THIS job. `soap_wrist.py` rev 11 has NEVER run (no CAD kernel; `ast.parse` + pyflakes + numpy). Crash-only patches; never a dimension, gate or tap.
- NEVER run two CAD runs at once in this job (job 41 lost its verdict that way). One process at a time, in the order below.
- NEVER set `W5=1`: that tap is dropped for good.
- HARD RULE: at 95 min wall time since the job started, stop waiting: kill what still runs and report what the logs hold (say which row was running and its last log line). Target is under 80 min.
- `all_true` is False in both jobs by design. The verdict of this job is the line `all_true_B ... | gates NOT evaluated in this job: [...] | pose rows in the other job: [...]`: copy it verbatim. The whole check is true only if all_true_A (job 43) and all_true_B (job 44) are both True.
- RESULT FORMAT: parts titled `R44 part k/N`. EACH PART IS ITS OWN ASSISTANT TURN: after each part run a trivial Bash `true` call, then write the next part (in jobs 40 / 41 the parts went out as one message and were cut at 1400 characters). Part 1 = the `all_true_B` line, the VERDICT line, and every False key with the log row it comes from, verbatim. Then the fenced blocks of the job 38 addendum, one or two per part.
- Step 1: forearm, as job 38 (about 7 min): the wrist script reads the CV3 STEPs.
- Step 2: NONE (no OWNONLY run here; job 43 does it).
- Step 3: `SWEEPS=B xvfb-run -a python3 -u soap_wrist.py > $J/out/soap_wrist_B.log 2>&1`. Runs: both own rows and the own gates again (about 7 min, needed as setup), then `CV4 vs link 6 over q5 x q6` (14144 poses, about 32 min in job 41 with a second run alongside: do NOT thin it), `CV5 vs link 4 + CV4 over q5`, `CV5 vs link 6 over q6`, `CV5 vs link 3 + CV3 over q4 x q5`, the two park rows and the two park-approach rows. Slide-off, cables and renders are NOT run here by design (`slide-off NOT RUN`, `cable check not run: SWEEPS=B` are expected lines, not failures).
- Step 4: none (no STL, no renders).
- No switch runs.
- Expected (job 41 figures where seen): `CV4 vs link 6` min about 2.05; `CV5 vs link 6` about 2.2 (job 38); park approach 99 (far-field figure). The outboard pod has a new round hub cap (r 20.3, top y 72.8, 2.04 under the gripper plane): report the lowest eight of `CV4 vs link 6` with poses and points.
- Part 1 must list `gates NOT evaluated in this job` exactly as printed.
