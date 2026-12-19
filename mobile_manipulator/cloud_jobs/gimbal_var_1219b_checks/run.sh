#!/bin/bash
# enclosed + protected cantilever stereo head, 4 variants: build + checks + renders
set -x
cd $ROOT
grep -rl "@@ROOT@@" --include=*.py . | xargs sed -i "s#@@ROOT@@#$ROOT#g"
B=$(fc-list | grep -i "DejaVuSans-Bold.ttf" | head -1 | cut -d: -f1); Rg=$(fc-list | grep -i "DejaVuSans.ttf" | head -1 | cut -d: -f1)
sed -i "s#/System/Library/Fonts/Supplemental/Arial Bold.ttf#$B#; s#/System/Library/Fonts/Supplemental/Arial.ttf#$Rg#" review/colour_schemes_1216/scripts/render2.py
cd review/stereo_cam_1218 && SAMP=2.0 PSTEP=15 TSTEP=10 NRA=800 timeout 9300 python3 -u scripts/gimbal_variants.py; rc=$?
cp -r out/gimbal_variant* out/gimbal_enclosed* $OUT/ 2>/dev/null; exit $rc
