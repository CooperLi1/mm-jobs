#!/usr/bin/env bash
# T3K stage dispatcher (JOB.md; written in stage SA 2026-12-15).  usage: bash run.sh S0|S1|S2|S3|S4|SMOKE
#   every stage: md5 guards (MANIFEST.txt + the T3H repo sources), timeout 170m for the whole stage, per-job timeout = stage remainder,
#   W1 jobs 4 at a time x 1 thread, out/steps.txt rows: job start end rc increments iterations peakRSS_kB.
#   SMOKE = the SA smoke test (SX mesh: J0 + one short B1 cycle); not a JOB.md stage.
set -uo pipefail
STAGE=${1:?stage S0..S4 or SMOKE}
J="$(cd "$(dirname "$0")" && pwd)"; MM="$(cd "$J/../.." && pwd)"; PY="${PY:-python3}"; O="$J/out"; mkdir -p "$O/jobs" "$O/mesh"
PRE=${PRE:-mpc}; CC=${CC:-}   # preload method (mpc = explicit pretension cut, default; thermal = JOB.md fallback); CC = ccx field-control override (see RESULT_SA.md)
T0=$(date +%s); LIMIT=$((${STAGE_MIN:-170}*60)); [ "$STAGE" = SMOKE ] && LIMIT=$((${SMOKE_MIN:-90}*60))
left() { echo $(( LIMIT - ($(date +%s) - T0) )); }
log() { echo "[$(date -u +%H:%M:%S)] $*" | tee -a "$O/run_$STAGE.log"; }
m5() { md5sum "$1" | cut -c1-32; }
# ---- md5 guards
while read -r h s p; do
  [ -z "$h" ] && continue
  [ "$(m5 "$J/$p")" = "$h" ] || { log "md5 MISMATCH $p (want $h)"; exit 2; }
done < "$J/MANIFEST.txt"
chk() { [ "$(m5 "$1")" = "$2" ] || { log "md5 $1 != $2"; exit 2; }; }
A="$MM/cad/v2_arm_r14"; T3H="$MM/cloud_jobs/v2_arm_t3h"
chk "$A/seam_fuse.py" 6efedbaa3eb980c52d27c05f7544f3c5
chk "$A/tt3/read3.py" 3178d6033dab3be9f5bac788c07b3377
chk "$MM/cad/arm_b/fea_b.py" 812744323db63238999d64c2a89e2514
chk "$MM/cad/arm_b/pb.py" 3516bcce84dc4e00ff0aa68f62f0d50a
chk "$MM/cad/arm_b/loads_b.py" 652da5a03fcde3ad3a8cace04757cd89
chk "$MM/cad/review/fea/fea_core.py" d69021c65ddca7499cc47cea93f7c209
chk "$T3H/inputs/fea_v2b_t3h.py" f59403d72c3dae80290038fdd579af18
log "md5 guards OK (MANIFEST + T3H sources)"
command -v ccx >/dev/null || apt-get install -y calculix-ccx >/dev/null 2>&1
[ -x /usr/bin/time ] || apt-get install -y time >/dev/null 2>&1
{ echo "ccx: $(ccx -v 2>&1 | tr -d '\n')"; echo "nproc: $(nproc)"; free -g; } > "$O/ENV.txt"
[ -f "$O/steps.txt" ] || echo "job start end rc increments iterations peakRSS_kB" > "$O/steps.txt"
# ---- one ccx job: runjob <job> <threads>
runjob() {
  local jb=$1 th=$2 d="$O/jobs/$1" s e rc rss inc it
  local tl=$(left); [ "$tl" -le 60 ] && { log "NOT RUN $jb (stage time up)"; echo "$jb 0 0 NOTRUN 0 0 0" >> "$O/steps.txt"; return 9; }
  s=$(date +%s); log "start $jb ($th thr, timeout ${tl}s)"
  ( cd "$d" && OMP_NUM_THREADS=$th CCX_NPROC_EQUATION_SOLVER=$th /usr/bin/time -v -o time.log timeout "$tl" ccx "$jb" > ccx.log 2>&1 ); rc=$?
  e=$(date +%s); rss=$(grep "Maximum resident" "$d/time.log" 2>/dev/null | awk '{print $NF}')
  inc=$(awk 'NR>4 && NF>=8 {print $1"_"$2}' "$d/$jb.cvg" 2>/dev/null | sort -u | wc -l); it=$(awk 'NR>4 && NF>=8' "$d/$jb.cvg" 2>/dev/null | wc -l)
  echo "$jb $s $e $rc $inc $it ${rss:-0}" >> "$O/steps.txt"; log "end $jb rc $rc $((e-s)) s inc $inc it $it RSS ${rss:-?} kB"
  "$PY" "$J/post_t3k.py" job "$d" > "$d/post.log" 2>&1; grep "^GATE" "$d/post.log" | tee -a "$O/run_$STAGE.log" | tail -1
  find "$d" -name '*.frd' -size +10M -exec sh -c 'gzip -f "$1"' _ {} \;   # keep raw frd small (JOB.md: <= 10 MB each)
  return $rc; }
inp() { "$PY" "$J/build_t3k.py" inp "$@" >> "$O/build.log" 2>&1 || { log "inp FAIL $*"; return 1; }; }
# preload calibration (thermal-shrink fallback, <= 2 trial solves to +-2 %): calib <mesh> <job> <combo> -> prints the dT json
calib() {
  local mesh=$1 jb=$2 combo=$3 dt=""
  for k in 1 2; do
    inp "$mesh" "${jb}_cal$k" RUN combo=$combo preonly=1 ${dt:+dT=$dt} || return 1
    runjob "${jb}_cal$k" ${CAL_THR:-4} >/dev/null
    dt=$("$PY" - "$O/jobs/${jb}_cal$k" <<'EOF'
import sys, json, os
d = sys.argv[1]; m = json.load(open(os.path.join(d, 'meta.json'))); s = json.load(open(os.path.join(d, os.path.basename(d) + '_summary.json')))
out = {}
for st, v in s['preload'].items():
    for b, r in v.items():
        if b.startswith('_'): continue
        key = '%s@%s' % (b, st); t0 = m['dT'][key]
        out[key] = t0 * (r['target'] / r['band']) if r['band'] else t0
print(json.dumps(out))
EOF
)
    log "calib $jb trial $k -> dT $(echo "$dt" | cut -c1-200)"
  done
  echo "$dt" > "$O/jobs/${jb}_dT.json"; }
mesh() { [ -f "$O/mesh/$1_g$2.npz" ] || { log "mesh $1 g $2"; "$PY" "$J/build_t3k.py" mesh "$1" "$2" >> "$O/build.log" 2>&1 || { log "mesh FAIL $1 $2"; return 1; }; }; }
common() {
  "$PY" "$J/build_t3k.py" cases > "$O/cases.log" 2>&1 || { log "cases FAIL"; exit 1; }
  "$PY" "$J/build_t3k.py" seam 5 > "$O/seam.log" 2>&1 || { log "seam FAIL"; exit 1; }; }
case "$STAGE" in
SMOKE)
  common; mesh SX 0.02 || exit 1
  inp SX_g0.02 J0 J0 preload=1 && runjob J0 4
  inp SX_g0.02 J2 J2 chain=G2o-,G2o,G1o-,G1l && runjob J2 4
  inp SX_g0.02 B1s RUN case=SPR1 combo=LLL ncyc=1 p15=0 $CC && runjob B1s 4
  ;;
S0)
  common
  # S0b: explained-difference geocheck (S0_RELAUNCH_SPEC 1). A FAIL is logged and the run CONTINUES (meshes use the order STEPs directly); see RESULT_S0b.md.
  if [ -s "$A/out/v2b_B2u.step" ]; then "$PY" "$J/build_t3k.py" geocheck "$A/out" > "$O/geocheck.log" 2>&1 && log "GEOCHECK PASS" || log "GEOCHECK FAIL (see geocheck.log): continuing, flagged"
  else log "GEOCHECK: T3H geometry not built"; fi
  mesh W1 0.02 || exit 1
  # S0b order: B1 (3 threads) first, with J0 then J2 serially on 1 thread beside it; then B3; sweeps only if time remains
  inp W1_g0.02 J0 J0 preload=1; inp W1_g0.02 J2 J2 chain=G2o-,G2o,G1o-,G1l
  inp W1_g0.02 B1 RUN case=SPR1 combo=LLL ncyc=3 p15=1 pre=$PRE $CC
  ( runjob J0 1; runjob J2 1 ) &
  runjob B1 3
  wait
  mesh W3 0.02 && inp W3_g0.02 B3 RUN case=SPR1 combo=LLL ncyc=1 p15=0 pre=$PRE $CC && runjob B3 4
  for g in 0 0.05 -0.005; do mesh W1 $g; done
  inp W1_g0.02 lam1 RUN case=SPR1 combo=LLL ncyc=3 p15=1 lam=1e5 pre=$PRE $CC; inp W1_g0.02 lam2 RUN case=SPR1 combo=LLL ncyc=3 p15=1 lam=1e7 pre=$PRE $CC
  inp W1_g0.02 Kn RUN case=SPR1 combo=LLL ncyc=1 p15=0 knf=0.2 pre=$PRE $CC
  for jb in lam1 lam2 Kn; do runjob $jb 1 & done; wait
  "$PY" "$J/post_t3k.py" g0 "$O" | tee -a "$O/run_S0.log"
  ;;
S0B)
  # S0b fallback: W1 (2.05 M dof) does not fit this 15 GB box -> B1 at SX (226 k dof), 3 cycles, 4 threads, no P15. Then B3 / J2 at SX if time remains.
  common
  mesh SX 0.02 || exit 1
  inp SX_g0.02 B1 RUN case=SPR1 combo=LLL ncyc=3 p15=0 pre=$PRE $CC && runjob B1 4
  inp SX_g0.02 J2 J2 chain=G2o-,G2o,G1o-,G1l && runjob J2 4
  inp SX_g0.02 B3 RUN case=SPR1 combo=LLL ncyc=1 p15=0 pre=$PRE $CC && runjob B3 4
  ;;
S1|S2|S3|S4)
  grep -qE '^(A|B)$' "$O/TIER.txt" 2>/dev/null || { log "$STAGE refused: out/TIER.txt is not A or B"; exit 3; }
  log "$STAGE: job lists per JOB.md are not yet wired in SA (S0 must pass first); stop"; exit 4
  ;;
*) echo "unknown stage $STAGE"; exit 2;;
esac
log "stage $STAGE done in $(( $(date +%s) - T0 )) s"
