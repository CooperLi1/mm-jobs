#!/bin/bash
# stereo camera pan/tilt gimbal concept: build (CadQuery) + checks + renders
set -x
cd $ROOT
grep -rl "@@ROOT@@" --include=*.py . | xargs sed -i "s#@@ROOT@@#$ROOT#g"
B=$(fc-list | grep -i "DejaVuSans-Bold.ttf" | head -1 | cut -d: -f1); Rg=$(fc-list | grep -i "DejaVuSans.ttf" | head -1 | cut -d: -f1); echo fonts $B $Rg
sed -i "s#/System/Library/Fonts/Supplemental/Arial Bold.ttf#$B#; s#/System/Library/Fonts/Supplemental/Arial.ttf#$Rg#" review/colour_schemes_1216/scripts/render2.py
cd review/stereo_cam_1218 && python3 -u scripts/gimbal.py; rc=$?
cp -r out/gimbal* $OUT/ 2>/dev/null; exit $rc
