#!/bin/bash
# covers_nodock_1216 r6 (12-17: base side seams back to 2 M4 (r5: 1 screw failed the base skin limit), fea_limits now gating; r5 12-17: tier seams back to 2 screws (TIERSCREWS), fea_joint as printed (fea_zone), fea_base fixed for 1 base seam screw, + COVERS_SPLASH spill: CB1 hood and e-stop blank dropped (user: rain no, spill yes); r4 12-17: + simplify 1-3 (hood merged, fewer seam screws, gated by fea_joint), estop_plate print table fix + recentre, skirt fit path; r2 12-16, self-contained for the public job repo): rebuild + check the covers26 BASE and COLUMN covers, robot #1 "no dock" variant (COVERS_DOCK=none):
# exact.py build/check base, exact.py build/check column (incl. the new tier-1 skirt), fitting.py on the fresh base + column meshes, fea_base.py, print_files.py, draw.py base.
# Everything it reads is in inputs/ (MANIFEST.txt md5s), staged at the repo paths.
# STAGE_ONLY=1: stage + md5-check, then exit 0 (used for the Mac dry check; runs nothing heavy).
set -u
J=$(cd "$(dirname "$0")" && pwd); MM=$(cd "$J/../.." && pwd); rm -rf "$J/out"; mkdir -p "$J/out"
# 1. stage inputs/ at their repo paths (join the 9 MB .part_* splits), md5-check every file (exit 2 on any mismatch)
( cd "$J/inputs" && find . -type f ! -name '*.part_*' | while read -r f; do mkdir -p "$MM/$(dirname "$f")"; cp "$f" "$MM/$f"; done
  for p in $(find . -name '*.part_aa'); do b=${p%.part_aa}; mkdir -p "$MM/$(dirname "$b")"; cat "$b".part_* > "$MM/$b"; done )
bad=0; while read -r m f rest; do h=$( (md5sum "$MM/$f" 2>/dev/null || md5 -r "$MM/$f") | cut -d' ' -f1); [ "$h" = "$m" ] || { echo "MD5 MISMATCH $f ($h != $m)"; bad=1; }; done < "$J/MANIFEST.txt"
[ $bad = 0 ] || { echo "inputs bad: stop"; exit 2; }; echo "inputs OK ($(wc -l < "$J/MANIFEST.txt") files)" | tee "$J/out/stage.log"
[ "${STAGE_ONLY:-0}" = 1 ] && exit 0
export PYTHONPATH="$MM/cloud_jobs/v2_gripper/inputs/cqw_pkg:${PYTHONPATH:-}"
export COVERS_DOCK=none; unset COVERS_TRAY COVERS_SHROUDS COVERS_STRIPS COVERS_HOOD COVERS_SCREWS COVERS_SPLASH COVERS_TIERSCREWS COVERS_SMOOTH      # robot #1: no dock; the other switches at their approved defaults
PY=${CQ_PY:-python3}; export CQ_PY=$PY; FEA=${FEA_PY:-$PY}
X=""; command -v xvfb-run >/dev/null && [ -z "${DISPLAY:-}" ] && X="xvfb-run -a"
FAIL=0; : > "$J/out/rc.txt"
step() { local n=$1; shift; echo "== $n: $*"; local t0=$(date +%s); "$@" > "$J/out/$n.log" 2>&1; local rc=$?; echo "== $n rc $rc ($(( $(date +%s) - t0 )) s)"; tail -5 "$J/out/$n.log"; echo "$n rc $rc $(( $(date +%s) - t0 ))s" >> "$J/out/rc.txt"; [ $rc = 0 ] || FAIL=1; return $rc; }
gate() { local n=$1; shift; "$PY" -c "$@" > "$J/out/$n.log" 2>&1; local rc=$?; echo "$n rc $rc" >> "$J/out/rc.txt"; cat "$J/out/$n.log"; [ $rc = 0 ] || FAIL=1; return $rc; }
info() { local n=$1; shift; "$PY" -c "$@" > "$J/out/$n.log" 2>&1; echo "$n (info, not gating) rc $?" >> "$J/out/rc.txt"; cat "$J/out/$n.log"; }
C26="$MM/cad/enclosure/covers26"; cd "$C26"; mkdir -p out renders
# stale-output trap (REVIEW_r1 #3): no base solid, mesh, STEP, check, fitting, FEA or print file from an earlier run may survive into this one
BP="base_FL base_ML base_RL base_FR base_MR base_RR dome_L dome_R pc_cap well_tray cb1_hood guard_L guard_R strip_L strip_R"
for p in $BP; do rm -f out/m_base_$p.npz out/$p.step out/$p.stl renders/part_${p}_a.png renders/part_${p}_b.png; done
rm -rf out/build_base.json out/check_base.json out/check_base.log out/fitting.json out/fitting.log out/fea_base.json out/print renders/base_*.png
# same for the column (r2): every built column mesh / STEP / STL and the column build / check results go; only the 3 Onshape print masters (m_column_*_onshape.npz, from inputs/) stay
CP="tier_1 tier_2 tier_3 skirt estop_plate front_panel foot_bracket crown shroud_front shroud_rear estop_frame estop_blank mic_disc led_rail_+Y led_rail_-Y"
for f in out/m_column_*.npz; do case "$f" in *_onshape.npz) ;; *) rm -f "$f";; esac; done
for p in $CP; do rm -f out/$p.step out/$p.stl; done; rm -f out/x_tube.step out/build_column.json out/check_column.json out/check_column.log out/x_panel.step out/x_tier1.step out/x_tier2.step out/x_tier3.step out/x_tierA2_z1.step out/x_tierA2_z2.step out/x_tierA2_z3.step out/x_tierA2_r1.step out/x_tierA2_r2.step out/x_tierA2_r3.step out/x_tubeA2_z.step out/x_tubeA2_r.step out/fea_joint.json out/fea_joint_all.json
# 2. variant + toolchain preflight
gate dock_none "import sys, options, base; p = list(base.parts()); print('DOCK', options.DOCK, '| base parts', p); sys.exit(0 if options.DOCK == 'none' and 'guard_L' not in p and 'guard_R' not in p else 1)"
"$FEA" -c "import gmsh, skfem, pyamg; from sksparse.cholmod import cho_factor; print('FEA toolchain OK (gmsh, skfem, pyamg, CHOLMOD)')" > "$J/out/fea_env.log" 2>&1; FE=$?; echo "fea_env rc $FE" >> "$J/out/rc.txt"; cat "$J/out/fea_env.log"; [ $FE = 0 ] || FAIL=1
# 3. build base + gate
step build_base "$PY" exact.py build base
gate build_ok "import json,sys;d=json.load(open('out/build_base.json'));import base;want=set(base.parts());b=[k for k,v in d.items() if isinstance(v,dict) and not (v.get('ok') and v.get('valid', True))];m=sorted(want-set(d));print('build_base parts',len(d),'| not ok/valid:',b,'| missing:',m);[print(' ',k,{q:v.get(q) for q in ('ok','valid','solids','volume_cm3','volume_light_cm3','same_as_light','mesh_closed','fits','error')}) for k,v in d.items()];sys.exit(1 if b or m else 0)"
# 4. check base (light static + sweep on the built solids, boolean pairs)
step check_base "$PY" exact.py check base
# 4b. build column + gate (every part of column.parts() + internals() present and ok/valid, incl. skirt; every built part has a fresh out/m_column_<k>.npz,
#     because fitting.py silently falls back to a voxel / old mesh when one is missing; C4_+Y / C4_-Y are existing parts (Ext, no fn): ok without a mesh)
step build_column "$PY" exact.py build column
gate build_column_ok "import json,sys,os,column,prims;d=json.load(open('out/build_column.json'));P={**column.parts(),**column.internals()};want=set(P);b=[k for k,v in d.items() if isinstance(v,dict) and not (v.get('ok') and v.get('valid', True))];m=sorted(want-set(d));ext=[k for k in want if isinstance(P[k]['s'],prims.Ext) and P[k]['s'].fn is None];nm=sorted(k for k in want if k not in ext and not os.path.exists('out/m_column_'+k+'.npz'));print('build_column parts',len(d),'of',len(want),'| skirt in column.parts():','skirt' in want,'| not ok/valid:',b,'| missing:',m,'| no fresh mesh:',nm,'| existing (no mesh):',sorted(ext));[print(' ',k,{q:v.get(q) for q in ('ok','valid','solids','volume_cm3','volume_light_cm3','same_as_light','mesh_closed','fits','note','error')}) for k,v in d.items()];sys.exit(1 if b or m or nm or 'skirt' not in want else 0)"
# 4c. check column (boolean pairs on the STEPs, light static + slide + sweep on the built solids; base meshes fresh from step 3)
step check_column "$PY" exact.py check column
# 4d. (r5) side-wall / seam stiffness, tiers as printed (12-13 method, stage_fea.sh): fea_zone.py splits each tier into its 100 % infill zone (E x 1.0) and the sparse rest (x 0.6).
#     Tier seams keep 2 M4 per side (options TIERSCREWS two; r4: 1 screw is ~20 % softer). Gating: every 'near the front edge' case touches at >= 25 N (user rule; 12-13 baseline 29.7 / 27.2 N), bracket <= 128 MPa.
#     Info: the same tiers all-sparse (r4's model) in fea_joint_all.json.
step x_export "$PY" x_export.py
step fea_zone "$PY" fea_zone.py
if [ $FE = 0 ]; then step fea_joint env FJ_TIER=x_tierA2_r FJ_ZONE=x_tierA2_z "$FEA" fea_joint.py; step fea_joint_all env FJ_OUT=fea_joint_all.json "$FEA" fea_joint.py; else echo "fea_joint rc SKIPPED (fea_env failed)" >> "$J/out/rc.txt"; FAIL=1; fi
gate fea_joint_ok "import json,sys,os;R=json.load(open('out/fea_joint.json'));A=json.load(open('out/fea_joint_all.json')) if os.path.exists('out/fea_joint_all.json') else {};TF=lambda v:50*2.7/v['disp_mm'];bad=[]
for k,v in R.items():
    a=A.get(k,{});print(k,'| as printed:',v['disp_mm'],'mm',v['bracket_MPa'],'MPa','| all sparse:',a.get('disp_mm'),'mm',a.get('bracket_MPa'),'MPa'+(' | touches at about %.1f N (all sparse %.1f N)'%(TF(v),TF(a) if a else 0) if 'near the front edge' in k else ''))
    if 'near the front edge' in k and TF(v)<25.0: bad.append(k+' touches below 25 N')
    if v['bracket_MPa']>128.0: bad.append(k+' bracket over 128 MPa')
print('fea_joint cases',len(R),'| FAIL:',bad);sys.exit(1 if bad or len(R)<11 else 0)"
# 5. fitting (assembly + service, every cover; base AND column meshes fresh from steps 3 / 4b, carriage meshes from inputs/)
step fitting "$PY" fitting.py
info fitting_hits "import json;X=json.load(open('out/fitting.json'));E=('BMPP','J1 M4x22','J1 dock');ex=[];ot=[]
for m in X['moves']:
    for h in m['hits']: (ex if any(e in ' '.join(h) for e in E) and any(s in ' '.join(h) for s in ('base_RL','base_RR')) else ot).append(m['step'][:60]+': '+' / '.join(h)[:150])
print('fitting fit',X['fit'],'service',X['service'],'| not fitted',X['not_fitted']);print('EXPECTED (J1/BMPP standoffs still in the Base asm context vs the closed rear shells):',len(ex));[print('  ',l) for l in ex];print('OTHER hits:',len(ot));[print('  ',l) for l in ot]"
# 6. FEA (skipped if the toolchain preflight failed: without CHOLMOD fea_core falls back to AMG-CG, which gave garbage on 12-12)
if [ $FE = 0 ]; then step fea_base "$FEA" fea_base.py; else echo "fea_base rc SKIPPED (fea_env failed)" >> "$J/out/rc.txt"; FAIL=1; fi
gate fea_cases "import json,sys,math;R=json.load(open('out/fea_base.json'));C=['front corner, low','rear corner, low','side, middle','side above the shoe window','side hem, middle shell','side hem, front shell','front','rear','rear side above the window','rear hem','deck, rear','deck, middle','closed window, rear part','closed window, middle'];want=C+['-Y '+c for c in C];m=[k for k in want if k not in R];bad=[k for k,v in R.items() if not all(math.isfinite(v[q]) for q in ('disp_mm','vm_MPa')) or v['disp_mm']>100];print('fea_base cases',len(R),'of',len(want),'| missing:',m,'| non-finite or > 100 mm (solver garbage):',bad);sys.exit(1 if m or bad else 0)"
gate fea_limits "import json;R=json.load(open('out/fea_base.json'));print('base skin limit (exact.py gate): disp > 10 mm or vm > 25 MPa at 50 N, hem cases not counted');[print(('OVER ' if 'hem' not in k and (v['disp_mm']>10 or v['vm_MPa']>25) else 'ok   ' if 'hem' not in k else 'hem  ')+k+':',v['disp_mm'],'mm',v['vm_MPa'],'MPa at',v.get('at'),'| off-bond',v.get('vm_off_bond_MPa')) for k,v in R.items()];import sys;bad=[k for k,v in R.items() if 'hem' not in k and (v['disp_mm']>10 or v['vm_MPa']>25)];print('OVER (gating since r6):',bad);sys.exit(1 if bad else 0)"
# 7. print files + renders
step print_files "$PY" print_files.py
step draw_base $X "$PY" draw.py base
# 8. collect
cp out/build_base.json out/check_base.json out/check_base.log out/fitting.json out/fea_base.json out/build_src.json PRINT.md "$J/out/" 2>/dev/null
for p in $BP; do cp out/$p.step out/$p.stl "$J/out/" 2>/dev/null; done
cp out/build_column.json out/check_column.json out/check_column.log out/x_tube.step out/fea_joint.json out/fea_joint_all.json "$J/out/" 2>/dev/null
for p in $CP; do cp out/$p.step out/$p.stl "$J/out/" 2>/dev/null; done
mkdir -p "$J/out/print"; for p in $BP $CP; do for q in H2S P1P; do [ -f out/print/$q/$p.stl ] && mkdir -p "$J/out/print/$q" && cp out/print/$q/$p.stl "$J/out/print/$q/"; done; done
cp renders/base_*.png "$J/out/" 2>/dev/null; for p in $BP; do cp renders/part_${p}_*.png "$J/out/" 2>/dev/null; done
# 9. result text for the log viewer: out/RESULT.txt split into 'ND part k/N' blocks under 1300 characters (out/RESULT_parts/)
{ echo "covers_nodock_1216 exit $FAIL"; cat "$J/out/rc.txt"; cat "$J/out/dock_none.log" "$J/out/fea_env.log"; cat "$J/out/build_ok.log"
  echo "-- check_base (overlap / bodies / sweep / FAIL / Traceback lines)"; grep -h -i -E "overlap|pairs|bodies|bad rows|sweep|moving|fail|error|traceback" "$J/out/check_base.log" "$J/out/build_base.log" 2>/dev/null | grep -v ": 0 bodies" | head -80
  echo "-- column"; cat "$J/out/build_column_ok.log"; echo "check_column (overlap / bodies / slide / sweep / FAIL / Traceback lines):"; grep -h -i -E "overlap|pairs|bodies|bad rows|slide|sweep|moving|fail|error|traceback" "$J/out/check_column.log" "$J/out/build_column.log" 2>/dev/null | grep -v ": 0 bodies" | head -80
  echo "-- fea_joint (r5: as printed, 2 screws per tier seam side)"; cat "$J/out/fea_joint_ok.log"; echo "-- fitting"; grep -h -E "in the way|fitting|Traceback|Error" "$J/out/fitting.log" | grep -v ": 0 in the way" | head -60; cat "$J/out/fitting_hits.log"
  echo "-- fea"; cat "$J/out/fea_cases.log" "$J/out/fea_limits.log"; grep -h -i -E "traceback|error|SKIP|DROPPING|tets" "$J/out/fea_base.log" | head -10
  echo "-- print"; grep -h "Hours" "$C26/PRINT.md"; grep -h -E "^\| (base_|tier_|skirt )|DOES NOT FIT" "$C26/PRINT.md"; tail -2 "$J/out/print_files.log"; echo "-- draw"; tail -2 "$J/out/draw_base.log"; ls "$J/out" | tr '\n' ' '; echo; } > "$J/out/RESULT.txt" 2>&1
"$PY" - "$J/out" <<'PYEOF'
import sys, os
o = sys.argv[1]; L = open(os.path.join(o, 'RESULT.txt')).read().splitlines(); B = []; cur = ''
for l in L:
    l = l[:1100]
    if len(cur) + len(l) + 1 > 1200: B.append(cur); cur = ''
    cur += l + '\n'
if cur: B.append(cur)
d = os.path.join(o, 'RESULT_parts'); os.makedirs(d, exist_ok=True)
for k, b in enumerate(B, 1): open(os.path.join(d, f'part_{k:02d}.txt'), 'w').write(f'ND part {k}/{len(B)}\n' + b)
print('RESULT parts', len(B))
PYEOF
cat "$J/out/rc.txt"
exit $FAIL
