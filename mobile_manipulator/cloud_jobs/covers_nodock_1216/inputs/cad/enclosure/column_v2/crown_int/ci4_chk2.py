"""crown r4 stage 2 (2026-12-12, one job < 3 h): spider driver relief; A35 fixes. Runs ONLY: spider validity / beds, crown lift-off vs the
non-crown screws and the new spider, d6 x 80 tool rows (obsolete C2s / C8k groups dropped), print bed fit H2S + P1P for all 12 prints (bbox only).
usage: ci4_chk2.py r4b -> out/check_r4b.json"""
import os, sys, json, time
import numpy as np
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
TAG = sys.argv[1] if len(sys.argv) > 1 else 'r4b'
import ci_r4 as M
K, C5, A, R1 = M.K, M.C5, M.A, M.R1
OUT = os.path.join(HERE, 'out'); t0 = time.time(); sh = M.sh
def comp(lst): return cq.Compound.makeCompound([sh(o) for o in lst])
def dist(a, b):
    d = BRepExtrema_DistShapeShape(sh(a).wrapped, sh(b).wrapped); d.Perform(); return d.Value() if d.IsDone() else float('nan')
R = dict(tag=TAG); rows = []; fails = []
def rec(g, a, b, d, need, note=''):
    ok = d >= need - 1e-6; rows.append(dict(group=g, a=a, b=b, dist=round(d, 3), need=need, ok=ok, note=note))
    if not ok: fails.append(rows[-1])
    print(f"{g:8s} {a:28s} {b:34s} {d:8.3f} need {need} {'OK' if ok else 'FAIL'} {note}", flush=True)
crown = M.crown_new(); P, S = M.parts()
OBSOLETE = ('c2s', 'c8k_c4', 'c8k_pnl')
sp = sh(P['spider']); R['spider'] = dict(valid=bool(sp.isValid()), solids=len(sp.Solids()), vol=round(sp.Volume(), 1), vol_r3=round(sh(R1.spider()).Volume(), 1), wall_left=M.spider_wall_left())
print('spider', R['spider'], flush=True)
if not (sp.isValid() and len(sp.Solids()) == 1): fails.append(dict(a='spider valid one solid'))
cq.exporters.export(cq.Workplane('XY').add(sp), os.path.join(OUT, 'step_r4', 'spider.step'))
brd = sh(P['board']); sol = brd.Solids(); pcb = max(sol, key=lambda q: q.Volume()); comps_ = comp([q for q in sol if q is not pcb])
rec('own', 'spider', 'board components', dist(P['spider'], comps_), 0.2, 'rests on the port face')
# beds, from bboxes of all 12 prints
R['beds'] = {}
for k in M.PRINTS:
    b = sh(P[k]).BoundingBox(); dims = sorted((b.xlen, b.ylen, b.zlen))
    R['beds'][k] = dict(dims=[round(d, 1) for d in dims], **{n: all(d <= e for d, e in zip(dims, sorted(bed))) for n, bed in M.BEDS.items()})
    print('bed', k, R['beds'][k], flush=True)
# W44 tube (starts 0.5 inside the plug boot) and the W62 spare-loop envelope
tube, _ = M.usb_route(); W62 = M.w62_loop()
for k in ('usb_plug', 'usb_joint', 'usb_hank', 'board'):
    print('usb_tube vs', k, 'dist', round(dist(tube, P[k]), 3), '(contact by design: plug boot / joint / hank / board leg)' , flush=True)
oth = [k for k in ('carrier', 'driver', 'spider', 'sb_pY', 'amp_base', 'amp_cap', 'aux_plug', 'w51_joint', 'w60_joint', 'spl_led', 'led_pY_lead', 'led_mY_lead', 'sw_lead', 'sw_body')]
for k in oth: rec('usb', 'usb_tube r4 (0.5 in boot)', k, dist(tube, P[k]), 2.0 if k not in ('led_pY_lead', 'led_mY_lead', 'sw_lead', 'spl_led') else 0.5)
for k in ('carrier', 'driver', 'spk_gasket', 'lr_mY', 'strip_mY', 'led_mY_lead', 'amp_base', 'screws_new'):
    o = comp(P[k]) if isinstance(P[k], list) else P[k]
    rec('w62loop', 'W62 loop envelope', k, dist(W62, o), 0.0 if k == 'carrier' else 0.5, 'loop lies against the cup -x end face' if k == 'carrier' else '')
lft = min(dist(sh(crown).translate(cq.Vector(0, 0, dz)), W62) for dz in (0.0, 1.0, 3.0, 8.0, 20.0, 45.0, 80.0, 150.0))
rec('w62loop', 'W62 loop envelope', 'crown, lift-off dz 0..150', lft, 0.5)
lift0 = cq.Shape.importBrep(os.path.join(A.REF, 'lift53d_top.brep')); rec('w62loop', 'W62 loop envelope', 'lift top', dist(W62, lift0), 0.5)
rec('w62loop', 'W62 loop envelope', 'C4 -Y', dist(W62, A.load('col_C4_mY')), 0.5)
# lift-off: crown vs non-crown screws and the new spider
scr = comp([R1.screw(p, d, L) for g, lst in S.items() if g not in OBSOLETE + ('crown', 'c8k_pnl', 'ae_nylon', 'amp_pad', 'amp_cap') for p, d, L in lst] + list(P['screws_amp']))
DZ = [0.0, 0.5, 1.0, 2.0, 3.0, 5.0, 8.0, 12.0, 20.0, 30.0, 45.0, 60.0, 80.0, 100.0, 125.0, 150.0]
for nm, o in (('screws (no crown M5)', scr), ('spider r4', P['spider'])):
    ds = [(dz, dist(sh(crown).translate(cq.Vector(0, 0, dz)), o)) for dz in DZ]; m = min(ds, key=lambda t: t[1])
    rec('liftoff', 'crown', nm, m[1], 0.5, f'at dz {m[0]}')
# tools, d6 x 80, parts fitted up to the step
SOFT = ('usb_tube', 'sw_lead', 'spl_led', 'led_pY_lead', 'led_mY_lead', 'led_pY_flat', 'w51_joint', 'w60_joint', 'usb_joint', 'usb_hank', 'iso_env')
STEP_PARTS = {'rails': ['lr_pY', 'lr_mY', 'strip_pY', 'strip_mY', 'led_pY_flat', 'led_pY_lead', 'led_mY_lead', 'spl_led'], 'SB+Y': ['sb_pY', 'ae1_fpc', 'ae2_fpc', 'ae_cover'],
              'carrier': ['carrier', 'driver', 'spk_gasket', 'sw_head', 'sw_body', 'sw_nut', 'sw_lead'], 'amp base': ['amp_base'], 'amp board + cap': ['amp_board', 'amp_env', 'amp_cap'],
              'board + spider': ['board', 'spider', 'gaskets', 'usb_plug', 'aux_plug']}
ORDER = list(STEP_PARTS)
GSTEP = dict(lr='rails', sb_p='SB+Y', ae_nylon='SB+Y', sb_m='carrier', amp_pad='amp base', amp_cap='amp board + cap', lug='board + spider')
ref = {k: A.load(k) for k in ('col_C2f', 'col_C2r', 'col_C2rw', 'col_C3a', 'col_C3b', 'col_C4w', 'col_COAX')}
lift = cq.Shape.importBrep(os.path.join(A.REF, 'lift53d_top.brep'))
REFOB = list(ref.values()) + [lift]
R['tools'] = []
for g_, lst in S.items():
    if g_ == 'crown' or g_ in OBSOLETE: continue
    st = GSTEP[g_]; names = [k for s_ in ORDER[:ORDER.index(st) + 1] for k in STEP_PARTS[s_]]
    if g_ == 'amp_cap': names = [k for k in names if k != 'amp_cap']
    hard = [k for k in names if k not in SOFT]; soft = [k for k in names if k in SOFT]
    for i, (p, d, L) in enumerate(lst):
        tl = R1.tool(p, d, L=80.0, r=3.0, S=M.NYLON if g_ == 'ae_nylon' else M.M3)
        dd = dist(tl, comp([P[k] for k in hard] + REFOB))
        hits = [k for k in hard if dist(tl, P[k]) < 0.3] if dd < 0.3 else []
        sf = {k: round(dist(tl, P[k]), 2) for k in soft}; sf = {k: v for k, v in sf.items() if v < 1.0}
        R['tools'].append(dict(group=g_, i=i + 1, step=st, min=round(dd, 2), hits=hits, soft=sf))
        rec('tool', f'{g_} {i + 1} ({st})', 'd6 x 80' + (' HITS ' + ','.join(hits) if hits else ''), dd, 0.3, f'head {tuple(round(v, 1) for v in p)}' + (f' soft {sf}' if sf else ''))
tl = R1.tool(S['sb_m'][0][0], S['sb_m'][0][1], L=80.0, r=3.0); lead = sh(P['led_pY_lead'])
R['hold_aside'] = dict(as_routed=round(dist(tl, lead), 2), moved_minus_x_6=round(dist(tl, lead.translate(cq.Vector(-6.0, 0, 0))), 2)); print('hold aside', R['hold_aside'])
R['rows'] = rows; R['fails'] = fails; R['seconds'] = round(time.time() - t0)
json.dump(R, open(os.path.join(OUT, f'check_{TAG}.json'), 'w'), indent=1, default=str)
print('FAILS', len(fails), [(f.get('a'), f.get('b'), f.get('dist')) for f in fails], R['seconds'], 's', flush=True)
