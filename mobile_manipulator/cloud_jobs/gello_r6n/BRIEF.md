# Cloud job gello_r6n: GELLO leader rev6n = rev6m + forward park (tool line level, J5 = J6 = 0, PARK J2 96 / J3 -176 / J4 80) on a separate rest stand on the 2020 bar (bars 300 -> 500), base cradle removed, handle C moved to the inboard side (C_SIDE -1: hand on the open side). Supersedes gello_r6m.
**GELLO moved:** sources are now in `mobile_manipulator/gello/` (cq/, pcb/), not cad/gello.
Toolchain: the CLOUD_JOBS install line (pip cadquery==2.8.0 vtk matplotlib numpy scipy; xvfb-run).

From the repo root, start ONE stage per worker (or all in one worker; they're independent):
    bash mobile_manipulator/cloud_jobs/gello_r6n/run_A.sh   # build, check_arm, check_assembly, sweep2, mass / gravity / springs / hand_force, renders (~50 min)
    bash mobile_manipulator/cloud_jobs/gello_r6n/run_B.sh   # build, sweep_check part 1, fine (~30 min)
    bash mobile_manipulator/cloud_jobs/gello_r6n/run_C.sh   # build, sweep_check part 2, fine (~30 min)
    bash mobile_manipulator/cloud_jobs/gello_r6n/run_D.sh   # build, pair.py (~60-80 min)

- **Each run_X.sh starts its stage DETACHED** (setsid nohup) and returns at once, so harness background limits can't kill it. Then poll every few minutes with short foreground commands: `cat mobile_manipulator/cloud_jobs/gello_r6n/stage_X/steps.txt`. The stage is finished when `stage_X/DONE` exists.
- **Hard stops:** A, B and C 75 min; D 100 min. If time runs out, commit what exists and say which step was still running.
- Change no design sources. Commit ONLY `mobile_manipulator/cloud_jobs/gello_r6n/stage_<X>/` to branch `cloud/gello_r6n_<X>` and push. Never touch main.
- **RESULT_<X>.md:** command, run time, rc per step, errors verbatim (tail of any failing log), and every line with 'hits', 'clashing', 'ACCEPTED', 'interferences', 'blocked', 'canary' or 'PARK gravity', copied verbatim.
- Inputs not in git (inputs/): joint_chain.step md5 6f9330f67b6d700af2507db5313e13e3, nunchuk_scan_sections.json md5 b841ac275c9502317c8f8bc28d511bfc.

rev6n notes for the result writer: also copy every line of `r6n_tools/out/pk.json`'s `entry_path` hits, `hold_probe_overlap_mm3` and `park_gravity_torque_Nm` into RESULT_A.md. The 'side' / 'ready' sweeps now include the separate `rest_stand` (link 0) at x ~282..368 on the bar.
