#!/bin/bash
# lift_checks_1216 (self-contained for the public job repo): cad/lift/checks.py after CV2_BRIDGE = stereo mast web 3.175 + washer 1.6.
# Everything it reads is in inputs/ (MANIFEST.txt md5s), staged at the repo paths. cqw (vendor STEP loader, no renders) is in cqw_pkg/.
set -u
J=$(cd "$(dirname "$0")" && pwd); MM=$(cd "$J/../.." && pwd); rm -rf "$J/out"; mkdir -p "$J/out"
( cd "$J/inputs" && find . -type f ! -name .DS_Store | while read -r f; do mkdir -p "$MM/$(dirname "$f")"; cp "$f" "$MM/$f"; done )
bad=0; while read -r m f; do h=$( (md5sum "$MM/$f" 2>/dev/null || md5 -r "$MM/$f") | cut -d' ' -f1); [ "$h" = "$m" ] || { echo "MD5 MISMATCH $f ($h != $m)"; bad=1; }; done < "$J/MANIFEST.txt"
[ $bad = 0 ] || { echo "inputs bad: stop"; exit 2; }; echo "inputs OK ($(wc -l < "$J/MANIFEST.txt") files)" | tee "$J/out/stage.log"
export PYTHONPATH="$J/cqw_pkg:${PYTHONPATH:-}"; PY=${CQ_PY:-python3}
cd "$MM/cad/lift"; mkdir -p out
t0=$(date +%s); "$PY" -B checks.py > "$J/out/checks.log" 2>&1; rc=$?; echo "checks rc $rc $(( $(date +%s) - t0 ))s" | tee "$J/out/rc.txt"
cp out/checks.json out/hole_reg.json out/hole_reg.md "$J/out/" 2>/dev/null
grep -n "stereo mast web\|stereo-mast gusset foot" "$J/out/checks.log" out/*.md 2>/dev/null | cut -c1-400 > "$J/out/mast_rows.txt"
tail -30 "$J/out/checks.log"; exit $rc
