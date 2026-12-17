#!/bin/bash
# 2026-12-13 s17c = s17b with memory overrides for the 16 GB cloud boxes (s17b B4 c 1.48 M dof OOM-killed): H_OVR = global size outside the spheres, R_OVR = sphere radius, SZ_C / SZ_M / SZ_F = local sizes. Spheres still read from diag/s17b/<P>.rfp.
# 2026-12-13 s17c (main OK): memory-bounded convergence set at 159 MPa. The global mesh is FIXED at the s17 c level; only the refine spheres change.
# Spheres (r 9) = every coarse-envelope centroid with peak >= 0.5 x allowable (10 mm clusters) + every hot spot an s16/s17 log has printed (diag/hotspots.py; lists in diag/s17c/<P>.rfp).
# Local size c / m / f = 0.9 / 0.7 / 0.55 (P39 convergence on the local size). CHOLMOD on 15 GB: ok at 1.70 M dof (B3 s17c), OOM at 2.3 M: run 'dry' first.
# usage: bash s17c.sh <B1|B2|B3|B4> <g|dry-c|dry-m|dry-f|c|m|f>
#   g  = B1 only: global H 2.8, no spheres (B1 has never solved at r14): its envelope makes diag/s17c/B1.rfp (run hotspots.py make after it).
# After every solve: hotspots.py check -> any centroid with u >= 0.8 OUTSIDE the spheres is listed (must be none, else add spheres and re-run).
P=$1; L=$2; FEA=${FEA:-/Users/yl526/helpfulcad/mobile_manipulator/cad/review/fea/.venv/bin/python}; mkdir -p out/fea
export SEAMS='{"B1":["YKP"],"B2":["CAP"],"B3":["LID"]}' PADS=1 OUTD=out_seam TT3=1 TT3_N=30 MAT_SY=159
unset RF NX1 RFP FEA_DRY
m5() { md5 -q "$1" 2>/dev/null || md5sum "$1" | cut -c1-32; }
if [ "$(uname)" = Darwin ]; then TM="/usr/bin/time -l"; elif [ -x /usr/bin/time ]; then TM="/usr/bin/time -v"; else TM=""; fi
case $P in B1) export TTT=6.35 H=2.8;; B2) export TTT=4.75 H=3.0;; B3) export TTT=4.75 H=2.75;; B4) unset PADS SEAMS; export OUTD=out TTT=6.35 H=2.25;; esac
[ -n "${H_OVR:-}" ] && export H=$H_OVR
RFF=${RFPF:-diag/s17b/$P.rfp}; TX=${TAGX:-}      # s17d: RFPF = another sphere list, TAGX = suffix so two variants of one part do not share logs
M=${L#dry-}; [ "$L" != "$M" ] && export FEA_DRY=1
case $M in c) SZ=${SZ_C:-0.9};; m) SZ=${SZ_M:-0.7};; f) SZ=${SZ_F:-0.55};; g) SZ=;; *) echo "bad level $L"; exit 2;; esac
if [ -n "$SZ" ]; then
  [ -s $RFF ] && grep -q . $RFF || { echo "no spheres in $RFF (B1: run 'g' then hotspots.py make)"; exit 3; }
  export RFP=$(grep . $RFF | awk -F, -v s=$SZ -v r=${R_OVR:-0} '{if (r > 0) $4 = r; printf "%s%s,%s,%s,%s,%s", (NR>1?";":""), $1, $2, $3, $4, s}')
fi
export TAG=_s17c$M$TX; LOG=out/fea/${P}_s17c$L$TX.log
echo "s17c $P $L H=$H size=${SZ:-none} spheres $(grep -c . $RFF 2>/dev/null) fea_b md5 $(m5 ../arm_b/fea_b.py) fea_v2b md5 $(m5 fea_v2b.py) read3 md5 $(m5 tt3/read3.py)" > $LOG
( $TM $FEA -u fea_v2b.py $P ) >> $LOG 2>&1; rc=$?
grep -iE "tets|DRY|dofs|maximum resident" $LOG | head -6
[ -n "$FEA_DRY" ] && { echo "s17c $P $L dry done"; exit 0; }
grep -q "yield basis 159" $LOG || echo "WARNING: 159 MPa basis NOT confirmed in $LOG" | tee -a $LOG
E=out_seam/fea/v2b_${P}_s17c${M}${TX}_env.npz; [ -f $E ] || E=out/fea/v2b_${P}_s17c${M}${TX}_env.npz
[ -n "$SZ" ] && [ -f $E ] && $FEA diag/hotspots.py check $E "$RFP" | tee -a $LOG
echo "s17c $P $L rc $rc"; grep -E "^\s+\S+\s+need|TT3 " $LOG | cut -c1-200
exit $rc
