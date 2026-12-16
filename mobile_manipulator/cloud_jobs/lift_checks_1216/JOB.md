# Cloud job lift_checks_1216: full lift checks with the 3.175 mm stereo mast web (mechanical fork, 2026-12-16)

Goal: re-run `cad/lift/checks.py` (screw stack / slot-nut tip rule, hole register, clearances) after `params_lift.CV2_BRIDGE` changed from t 6.35 to t 3.175 + washer 1.6 (stereo mast web + DIN 125 M8 washer). Expect the row "carriage_v2 stereo mast web (+ DIN 125-A washer) -> crossbar rear-face slot": M8x16, tip 11.22, yes. No design change: report only.

Self-contained (12-16, for the public job repo): every source checks.py imports (all cad/lift/*.py it can reach, cad/params.py, cad/common/holes.py), the vendor STEP models and base_calcs.json are under `inputs/` at their repo paths; md5s in `MANIFEST.txt` (40 files). `cqw_pkg/cqw` is bundled: checks.py needs only `cqw.vendor.load_step` (vendor STEP loader); it makes no renders, so nothing is skipped and the result is the same as on the Mac.

Run: `bash mobile_manipulator/cloud_jobs/lift_checks_1216/run.sh` (stages inputs/, checks md5s, runs `python3 -B checks.py` in cad/lift). About 20-40 min, one process, under 6 GB. Needs cadquery only.

Outputs in `out/`: `checks.log`, `checks.json`, `hole_reg.json`, `hole_reg.md`, `rc.txt`, `mast_rows.txt`. Then write `RESULT.md`: run time, rc, PASS / FAIL count, every FAIL line verbatim, and the lines in mast_rows.txt. Commit only this job folder to branch `cloud/lift_checks_1216`. Change no source.

Key md5s: params_lift.py bb47b11aac473c91138d568f627f2d8c, assembly.py e0e086582db6f541495874f3fcb801bb, hole_reg.py 012d2de56917f16e3d62f357fbfacbd6, checks.py 0df294f2a964edb136aff62ba178f54e, cad/params.py 117d923b77668acf927401b53e5398a1.
