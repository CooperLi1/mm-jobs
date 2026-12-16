#!/bin/bash
# covers_rebuild_1215 r3 (12-15 night, self-contained for the public job repo): rebuild carriage_v2 sleeve2.py B and the covers26 column
# (exact build / check column, conn column, print_files, draw column). Everything it reads is in inputs/ (MANIFEST.txt md5s), staged at the repo paths.
set -u
J=$(cd "$(dirname "$0")" && pwd); MM=$(cd "$J/../.." && pwd); rm -rf "$J/out"; mkdir -p "$J/out"
# 1. stage inputs/ at their repo paths, md5-check every file (exit 2 on any mismatch)
( cd "$J/inputs" && find . -type f | while read -r f; do mkdir -p "$MM/$(dirname "$f")"; cp "$f" "$MM/$f"; done )
bad=0; while read -r m f; do h=$( (md5sum "$MM/$f" 2>/dev/null || md5 -r "$MM/$f") | cut -d' ' -f1); [ "$h" = "$m" ] || { echo "MD5 MISMATCH $f ($h != $m)"; bad=1; }; done < "$J/MANIFEST.txt"
[ $bad = 0 ] || { echo "inputs bad: stop"; exit 2; }; echo "inputs OK ($(wc -l < "$J/MANIFEST.txt") files)" | tee "$J/out/stage.log"
export PYTHONPATH="$MM/cloud_jobs/v2_gripper/inputs/cqw_pkg:${PYTHONPATH:-}"
PY=${CQ_PY:-python3}; export CQ_PY=$PY
X=""; command -v xvfb-run >/dev/null && [ -z "${DISPLAY:-}" ] && X="xvfb-run -a"
FAIL=0; : > "$J/out/rc.txt"
step() { local n=$1; shift; echo "== $n: $*"; local t0=$(date +%s); "$@" > "$J/out/$n.log" 2>&1; local rc=$?; echo "== $n rc $rc ($(( $(date +%s) - t0 )) s)"; tail -5 "$J/out/$n.log"; echo "$n rc $rc $(( $(date +%s) - t0 ))s" >> "$J/out/rc.txt"; [ $rc = 0 ] || FAIL=1; }
gate() { local n=$1; shift; "$PY" -c "$@" > "$J/out/$n.log" 2>&1; local rc=$?; echo "$n rc $rc" >> "$J/out/rc.txt"; cat "$J/out/$n.log"; [ $rc = 0 ] || FAIL=1; }
# 2. sleeve2
cd "$MM/cad/enclosure/carriage_v2"; mkdir -p out
step sleeve2 "$PY" sleeve2.py B
gate sleeve2_valid "import json,sys;d=json.load(open('out/parts2_B.json'));d=d.get('parts',d) if isinstance(d,dict) else d;it=d.items() if isinstance(d,dict) else enumerate(d);b=[v.get('name',k) for k,v in it if isinstance(v,dict) and v.get('valid') is False];print('sleeve2 parts not valid:',b);sys.exit(1 if b else 0)"
cp out/parts2_B.json out/sleeve2_B.step "$J/out/" 2>/dev/null
# 3. column
C26="$MM/cad/enclosure/covers26"; cd "$C26"; mkdir -p out renders; rm -f out/build_column.json out/check_column.json out/check_column.log out/m_column_crown.npz out/m_column_shroud_front.npz out/m_column_shroud_rear.npz
step build_column "$PY" exact.py build column
gate build_ok "import json,sys;d=json.load(open('out/build_column.json'));b=[k for k,v in d.items() if isinstance(v,dict) and not (v.get('ok') and v.get('valid', True))];print('build_column not ok:',b);sys.exit(1 if b else 0)"
# the context meshes are clipped to the column region (clip_ctx.py): every rebuilt column mesh must lie >= 30 inside the clip box, else the checks are not exact
gate clip_guard "import json,glob,sys,numpy as np;c=json.load(open('$J/clip_box.json'));lo,hi=np.array(c['CLIP3'][0])+30,np.array(c['CLIP3'][1])-30;o=[];[o.append(f.split('/')[-1]) for f in glob.glob('out/m_column_*.npz') if ((np.load(f)['P'].min(0)<lo)|(np.load(f)['P'].max(0)>hi)).any()];n=[f for f in glob.glob('out/m_column_*.npz') if not f.endswith('_onshape.npz')];print('column meshes outside the clip box - 30:',o,'| rebuilt meshes',len(n));sys.exit(1 if o or not n else 0)"
step check_column "$PY" exact.py check column
step conn_column "$PY" conn.py column
step print_files "$PY" print_files.py
step draw_column $X "$PY" draw.py column
cp out/build_column.json out/check_column.json out/check_column.log PRINT.md "$J/out/" 2>/dev/null
for p in crown shroud_front shroud_rear front_panel foot_bracket tier_1 tier_2 tier_3 led_rail_+Y led_rail_-Y estop_frame estop_blank mic_disc; do cp out/$p.step "$J/out/" 2>/dev/null; done
cp renders/column*.png "$J/out/" 2>/dev/null
# 4. result text for the log viewer: out/RB.txt split into 'RB part k/N' blocks under 1300 characters (out/RB_parts/)
{ echo "covers_rebuild_1215 exit $FAIL"; cat "$J/out/rc.txt"; cat "$J/out/sleeve2_valid.log" "$J/out/build_ok.log" "$J/out/clip_guard.log"
  echo "-- check_column (overlap/check/sweep/bad/FAIL/Traceback lines)"; grep -h -i -E "overlap|pairs|bodies|bad rows|sweep|fail|error|traceback|not ok" "$J/out/check_column.log" "$J/out/build_column.log" "$J/out/sleeve2.log" 2>/dev/null | grep -v "^ *$" | head -80
  echo "-- conn"; tail -3 "$J/out/conn_column.log"; echo "-- print"; grep -h "Hours" "$C26/PRINT.md"; tail -2 "$J/out/print_files.log"; echo "-- draw"; tail -2 "$J/out/draw_column.log"; ls "$J/out" | tr '\n' ' '; echo; } > "$J/out/RB.txt" 2>&1
"$PY" - "$J/out" <<'PYEOF'
import sys, os
o = sys.argv[1]; L = open(os.path.join(o, 'RB.txt')).read().splitlines(); B = []; cur = ''
for l in L:
    l = l[:1100]
    if len(cur) + len(l) + 1 > 1200: B.append(cur); cur = ''
    cur += l + '\n'
if cur: B.append(cur)
d = os.path.join(o, 'RB_parts'); os.makedirs(d, exist_ok=True)
for k, b in enumerate(B, 1): open(os.path.join(d, f'part_{k:02d}.txt'), 'w').write(f'RB part {k}/{len(B)}\n' + b)
print('RB parts', len(B))
PYEOF
cat "$J/out/rc.txt"
exit $FAIL
