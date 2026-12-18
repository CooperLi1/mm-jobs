# Cloud job: new park pose + fold-hump rule edge (V2 arm session 2026-12-17; main launches)
Same setup as visual_1217 (run 50114164301) / fwrules (50122987385). Before SETUP 6 copies `$VJ/scripts/*.py`, copy `cloud_jobs/v2_arm_foldhump_park_1217/scenes_park.py` over `$VJ/scripts/scenes.py`.
1. check_asm.py, one part (13 scenes; CHECK_MIN 100) -> check/interference.json + SUMMARY.txt
2. render_asm.py with ONLY_SCENES=park_new,park_old,park_new_barLO (pictures for the user: what park looks like now vs before), SCENE_PART unset.
~60-90 min in all. Return check/ + renders (the 3 scenes' PNGs and sheets) + logs.
Questions: does the new park (shoulder 186 / elbow -167 / wrist 85) clear the lift tower, crossbar, carriage covers, mast and the other arm at bar LO / MID / HI?
Does any edge pose of the new rule (elbow -167 at shoulder 120..186, wrist 30 / 85) hit or come within 2 mm of the body?
