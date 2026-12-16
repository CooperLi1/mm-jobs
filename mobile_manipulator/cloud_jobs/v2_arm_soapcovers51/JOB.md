# JOB v2_arm_soapcovers51: diagnosis only. Why are CV4_in / CV4_out 1.1 / 13.2 mm3 smaller after STEP export + re-read than in memory (job 50 finding)? About 22 min.

**Owner:** the arm covers session. Main launches (GitHub Actions route as job 50 is fine). Same bundle as job 50 minus export50.py / views50.py, plus ONE new file `cad/v2_arm/arm_covers/cv4_roundtrip.py`.

- R, J = `$R/cloud_jobs/v2_arm_soapcovers51`, W = `$R/cad/v2_arm/arm_covers`, O = `$J/out`. Step 0 exactly as job 50 (inputs, gripper gz 77984c8b, MANIFEST, `rm -rf $W/out/soap; mkdir -p $W/out/soap $O/logs`, `export CQW=/nonexistent`).
- The cover scripts and arm_v2b.py are FROZEN: no edits. `cv4_roundtrip.py` has never run: crashes in it may be fixed (on Actions: send the log back instead).
- Step 1 (~9 min): `cd $W; T14=1 xvfb-run -a python3 -u soap_forearm.py > $O/logs/soap_forearm.log 2>&1; echo "rc $?" >> $O/logs/soap_forearm.log` (rc 1 with the one cqw traceback is expected; CV3_in / CV3_out must exist).
- Step 2 (~12 min): `xvfb-run -a python3 -u cv4_roundtrip.py $O/roundtrip > $O/logs/cv4_roundtrip.log 2>&1; echo "rc $?" >> $O/logs/cv4_roundtrip.log`. It runs soap_wrist.py (OWNONLY=1) inside itself, then compares each wrist part in memory against its STEP.
- Return `$O` (logs + roundtrip folder: `*_lost.step`, `*_added.step`, `*_again.step`, `*_from_memory.stl`). The deliverable is `logs/cv4_roundtrip.log`: every line from the first `PART` line on.
- Decides nothing. Call nothing ready.
