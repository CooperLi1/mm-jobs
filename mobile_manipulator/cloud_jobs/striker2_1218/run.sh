#!/bin/bash
# striker2_1218: build + measure striker v2 (2 mm off the extrusion, M5 pocket 8.15), then full lift checks.py.
set -u
J=$(cd "$(dirname "$0")" && pwd); MM=$(cd "$J/../.." && pwd); mkdir -p "$OUT"
( cd "$J/inputs" && find . -type f ! -name .DS_Store | while read -r f; do mkdir -p "$MM/$(dirname "$f")"; cp "$f" "$MM/$f"; done )
bad=0; while read -r m f; do h=$(md5sum "$MM/$f" | cut -d' ' -f1); [ "$h" = "$m" ] || { echo "MD5 MISMATCH $f"; bad=1; }; done < "$J/MANIFEST.txt"
[ $bad = 0 ] || exit 2
export PYTHONPATH="$J/cqw_pkg:${PYTHONPATH:-}"
cd "$MM/cad/lift"; mkdir -p out
t0=$(date +%s); python3 -B striker2_1218/build.py > "$OUT/build.log" 2>&1; echo "build rc $? $(( $(date +%s) - t0 ))s" | tee -a "$OUT/rc.txt"
cp -r striker2_1218/out "$OUT/build_out"
python3 "$MM/cad/common/nut_pockets.py" striker2_1218/out/striker_v2.stl > "$OUT/nut_pockets.log" 2>&1
t0=$(date +%s); python3 -B checks.py > "$OUT/checks.log" 2>&1; echo "checks rc $? $(( $(date +%s) - t0 ))s" | tee -a "$OUT/rc.txt"
cp out/checks.json out/hole_reg.md "$OUT/" 2>/dev/null
tail -40 "$OUT/checks.log"
