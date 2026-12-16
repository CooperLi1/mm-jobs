#!/bin/bash
# sbB_exact_clearance (cloud). Run from anywhere; reads ./inputs, writes ./out. Relative paths only.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out
if command -v md5sum >/dev/null; then MD5="md5sum"; else MD5="md5 -r"; fi
( cd inputs && find . -type f ! -name MD5.txt | sort | xargs $MD5 ) | sed 's#  \./#  #; s# \./# #' > out/inputs_md5_got.txt
if diff <(awk '{print $1, $2}' inputs/MD5.txt | sort -k2) <(awk '{print $1, $2}' out/inputs_md5_got.txt | sort -k2) > out/md5_diff.txt; then echo OK > out/md5_check.txt; else echo FAIL > out/md5_check.txt; echo "input md5 mismatch, see out/md5_diff.txt"; exit 2; fi
PY=${PY:-python3}
( command -v /usr/bin/time >/dev/null && /usr/bin/time -v $PY run.py || $PY run.py ) 2> out/time_stderr.log | tee out/run_stdout.log
head -1 out/RESULT.md
