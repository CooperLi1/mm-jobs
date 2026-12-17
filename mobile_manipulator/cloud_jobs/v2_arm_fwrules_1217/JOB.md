# Cloud job: firmware joint-rule sweep (2026-12-17, V2 arm session; main launches)
Reuses the 12-17 visual review job (visual_1217, run 50114164301) unchanged except the scene list: before SETUP 6 copies `$VJ/scripts/*.py`,
copy `cloud_jobs/v2_arm_fwrules_1217/scenes_fw.py` over `$VJ/scripts/scenes.py`. Run PART=C1 and PART=C2 (check_asm.py only, no renders), CHECK_MIN 100 each.
94 scenes split in 2 (47 each). Clean scenes ~15 s; scenes with hits 60-230 s, so plan ~45-80 min per part.
Return `check/interference.json` + `SUMMARY.txt` from both parts.
Questions it answers:
1. V2-FOLDWRIST / V2-FOLDLOW rule edge: does any ALLOWED fold pose (q3 -141..-181.5 with q2 >= 25 and q4 >= 30) hit or come within 2 mm of the shoulder hat, the carriage shell, the crossbar or the other arm?
2. J1: for each arm pose, the most negative J1 with no HIT / HIT_LR -> the 'forearm out of the centre below J1 -60' rule.
