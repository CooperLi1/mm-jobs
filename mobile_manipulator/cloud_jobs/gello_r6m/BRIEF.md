# Cloud job gello_r6m: GELLO leader rev6m = rev6k + zip-tie slots instead of cable keepers (rev6l) + hub set screws, J6 lid tongue, right board orientation, 5.7 nut slots, M3x14 lap, J1 frame relief, board post relief (rev6m). Supersedes gello_r6k.
**GELLO moved:** sources are now in `mobile_manipulator/gello/` (cq/, pcb/), not cad/gello.
Toolchain: the CLOUD_JOBS install line (pip cadquery==2.8.0 vtk matplotlib numpy scipy; xvfb-run).

From the repo root, start ONE stage per worker (or all in one worker; they're independent):
    bash mobile_manipulator/cloud_jobs/gello_r6m/run_A.sh   # build, check_arm, check_assembly, sweep2, mass / gravity / springs / hand_force, renders (~50 min)
    bash mobile_manipulator/cloud_jobs/gello_r6m/run_B.sh   # build, sweep_check part 1, fine (~30 min)
    bash mobile_manipulator/cloud_jobs/gello_r6m/run_C.sh   # build, sweep_check part 2, fine (~30 min)
    bash mobile_manipulator/cloud_jobs/gello_r6m/run_D.sh   # build, pair.py (~60-80 min)

- **Each run_X.sh starts its stage DETACHED** (setsid nohup) and returns at once, so harness background limits can't kill it. Then poll every few minutes with short foreground commands: `cat mobile_manipulator/cloud_jobs/gello_r6m/stage_X/steps.txt`. The stage is finished when `stage_X/DONE` exists.
- **Hard stops:** A, B and C 75 min; D 100 min. If time runs out, commit what exists and say which step was still running.
- Change no design sources. Commit ONLY `mobile_manipulator/cloud_jobs/gello_r6m/stage_<X>/` to branch `cloud/gello_r6m_<X>` and push. Never touch main.
- **RESULT_<X>.md:** command, run time, rc per step, errors verbatim (tail of any failing log), and every line with 'hits', 'clashing', 'ACCEPTED', 'interferences', 'blocked', 'canary' or 'PARK gravity', copied verbatim.
- Inputs not in git (inputs/): joint_chain.step md5 6f9330f67b6d700af2507db5313e13e3, nunchuk_scan_sections.json md5 b841ac275c9502317c8f8bc28d511bfc.
