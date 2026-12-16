#!/bin/bash
# ss4_park: J4 shoulder-screw head (real 6.0 mm head) vs lift carriage in park. Text-only result: RESULT.txt.
set -u; J="$(cd "$(dirname "$0")" && pwd)"; cd "$J"
while read -r h f; do [ -z "$h" ] && continue; m=$(md5sum "$f" | cut -c1-32); [ "$m" = "$h" ] || { echo "MD5 MISMATCH $f got $m want $h" | tee RESULT.txt; exit 2; }; done < MANIFEST.txt
echo "md5 OK ($(wc -l < MANIFEST.txt) files)"
cd inputs/cad/v2_arm_r14 && OUTD=out_ss4 timeout 60m python3 diag/ss4_park/ss4_park.py > "$J/run.log" 2>&1; rc=$?
cd "$J"; { echo "rc=$rc"; grep -E "^SS4|^park" run.log; cat inputs/cad/v2_arm_r14/diag/ss4_park/ss4_park.json 2>/dev/null; [ $rc -ne 0 ] && tail -30 run.log; } > RESULT.txt; cat RESULT.txt
