# Cloud job: J1 inward-limit pictures (V2-J1IN), V2 arm session 2026-12-17; main launches
Same setup as the 12-17 visual review job (visual_1217, run 50114164301) and the J1 check run (fwrules, 50122987385): same VJ / SBB inputs, same SETUP.
Before running, copy `cloud_jobs/v2_arm_j1in_pics_1217/render_j1in.py` (md5 ba27435f200ebd3dfd50d4e66fff9e25) into `$VJ/scripts/` next to render_asm.py / asm_load.py / vcommon.py,
then from cad/v2_arm/arm_covers (as render_asm.py):
    VJ=$VJ SBB=$SBB xvfb-run -a python3 -u $VJ/scripts/render_j1in.py out_j1in $REPO/cloud_jobs/v2_arm_j1in_pics_1217/red_parts.json
red_parts.json md5 937ee6051ef8329555c2298ea135de8b (HIT rows of the fwrules run for the 3 poses). No checks, renders only. ~10-15 min (one model load, 3 scenes x 3 PNGs).
Return: out_j1in/*.png (9) + the log. Left arm posed, right arm at home; red = parts that overlap in the check run.
  work_q1m50  shoulder 50 deg inward, q2 20 / q3 -90 (no contact)        front_iso, top, front_iso_whole
  work_q1m90  shoulder 90 deg inward, same pose (mast, crossbar, other shoulder hat, other front shell)
  fold_q1m60  shoulder 60 deg inward, q2 45 / q3 -150 / q4 30: first contact (deck lid, top inner cover, front shells)
