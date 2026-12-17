"""crown r4c stage 3 (2026-12-12, Astra review via main; one job < 3 h). usage: ci4_chk3.py r4c -> out/check_r4c.json, out/tess_r4c.pkl, out/step_r4c/
  A. r4c carrier (LS1 bosses, cup screw bosses, end block 0.5 off) + gasket + washers: validity, beds, speaker air, thread lengths
  B. static: carrier / LS1 screws + washers / cup screws vs covers26 crown, C4, driver, gasket
  C. carrier slide sweep vs the COVERS26 parts (rails, e-stop frame, shrouds, tier 3, front panel, crown not present), C4 +-Y, COAX, lift + camera
     unit, SB+Y (+ae parts, screws); tolerance variants: carrier dz -1 / 0 / +1, dy 0 / +0.5 (the whole y play), SB+Y dz -1.5 / 0 / +1.5
  D. driver = 2.0 hex tip d2.3 x 8 + shank d6 x 72 + handle d25 x 100, at each screw's fit step, both C4 legs, covers26 parts, amp cap included
  E. meshes for render_ci4.py (tess_r4c.pkl = tess_r4.pkl with the changed parts replaced; C2s ring / C8k dropped)"""
import os, sys, json, time, pickle
import numpy as np
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
TAG = sys.argv[1] if len(sys.argv) > 1 else 'r4c'
import ci_r4 as M
K, C5, A, R1 = M.K, M.C5, M.A, M.R1
OUT = os.path.join(HERE, 'out'); SD = os.path.join(OUT, 'step_' + TAG); os.makedirs(SD, exist_ok=True); C26 = os.path.join(HERE, '..', '..', 'covers26', 'out')
t0 = time.time(); sh = M.sh
def comp(lst): return cq.Compound.makeCompound([sh(o) for o in lst])
def dist(a, b):
    d = BRepExtrema_DistShapeShape(sh(a).wrapped, sh(b).wrapped); d.Perform(); return d.Value() if d.IsDone() else float('nan')
def ivol(a, b):
    try: return float(cq.Workplane('XY').add(sh(a)).intersect(cq.Workplane('XY').add(sh(b))).val().Volume())
    except Exception: return float('nan')
def mvv(o, v): return sh(o).translate(cq.Vector(*v))
def bbl(s): b = sh(s).BoundingBox(); return [round(v, 2) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)]
def step(n): return cq.importers.importStep(os.path.join(C26, n)).val()
R = dict(tag=TAG); rows = []; fails = []
def rec(g, a, b, d, need=None, note='', v=None):
    ok = None if need is None else bool(d >= need - 1e-6)
    if v is not None and v > 0.05: ok = False
    rows.append(dict(group=g, a=a, b=b, dist=round(d, 3), need=need, ok=ok, vol=v, note=note))
    if ok is False: fails.append(rows[-1])
    print(f"{g:8s} {a:34s} {b:40s} {d:8.3f}" + (f" vol {v:.3f}" if v is not None else '') + (f" need {need} {'OK' if ok else 'FAIL'}" if need is not None else '') + f" {note}", flush=True)
def tl(msg): print(f'--- {msg} ({round(time.time() - t0)} s)', flush=True)

# ------------------------------------------------------------------ A
P, S = M.parts()
for k in ('screws_new', 'screws_amp', 'c8k_heads', 'screws_nylon', 'washers'): P[k] = comp(P[k])
car = sh(P['carrier']); R['carrier'] = dict(valid=bool(car.isValid()), solids=len(car.Solids()), vol_cm3=round(car.Volume() / 1e3, 2), bbox=bbl(car))
print('carrier', R['carrier'], flush=True)
if not (car.isValid() and len(car.Solids()) == 1): fails.append(dict(a='carrier valid one solid'))
for k in ('carrier', 'spk_gasket'): cq.exporters.export(cq.Workplane('XY').add(sh(P[k])), os.path.join(SD, k + '.step'))
b = car.BoundingBox(); dims = sorted((b.xlen, b.ylen, b.zlen)); R['carrier_beds'] = {n: all(d <= e for d, e in zip(dims, sorted(bed))) for n, bed in M.BEDS.items()}
print('carrier beds', [round(d, 1) for d in dims], R['carrier_beds'], flush=True)
R['engagements'] = M.engagements(); print('thread lengths', R['engagements'], flush=True)
for k, v in R['engagements'].items():
    if v < 4.5: fails.append(dict(a='thread ' + k, b=v))
c = A.CUP; sx = A.SPK['x']; env = M.box((sx - c['hx'] + 0.01, sx + c['hx'] - 0.01), (A.Y_FB + 0.01, c['back_y'] - 0.01), (c['z'][0] + 0.01, c['z'][1] - 0.01)); ev = sh(env).Volume()
R['speaker'] = dict(air_r3_L=round((ev - ivol(env, M.R2.cup_new())) / 1e6, 4), air_r4c_L=round((ev - ivol(env, P['carrier'])) / 1e6, 4)); print('speaker air', R['speaker'], flush=True)
R['cap_screw_z'] = [round(z, 2) for _, z in C5.COLS]; R['ls1_pts'] = [[round(v, 2) for v in p] for p in M.LS1_PTS]; print('cap screw z', R['cap_screw_z'], 'LS1 pts', R['ls1_pts'], flush=True)
tl('A done')

# ------------------------------------------------------------------ references (covers26)
crown = step('crown.step')
C26P = {'led_rail_+Y': step('led_rail_+Y.step'), 'led_rail_-Y': step('led_rail_-Y.step'), 'estop_frame': step('estop_frame.step'), 'shroud_front': step('shroud_front.step'),
        'shroud_rear': step('shroud_rear.step'), 'tier_3': step('tier_3.step'), 'front_panel': step('front_panel.step')}
ref = {k: A.load(k) for k in ('col_C4_pY', 'col_C4_mY', 'col_COAX')}
lift = cq.Shape.importBrep(os.path.join(A.REF, 'lift53d_top.brep'))
scr_by = {g: comp([R1.screw(p, d, L) for p, d, L in S[g]]) for g in S if g not in ('crown', 'c8k_pnl', 'c8k_c4', 'c2s', 'ae_nylon', 'amp_pad', 'amp_cap')}
scr_by['ae_nylon'] = comp([R1.screw(p, d, L, M.NYLON) for p, d, L in S['ae_nylon']])

# ------------------------------------------------------------------ B. static
rec('static', 'LS1 screws + washers', 'covers26 crown (static)', dist(comp([scr_by['ls1'], P['washers']]), crown), 0.25, 'head + washer 2.15 in the 2.5 gasket gap')
lo = min(dist(mvv(crown, (0, 0, dz)), comp([scr_by['ls1'], P['washers']])) for dz in (0.0, 0.5, 1.0, 2.0, 5.0, 12.0, 30.0, 80.0, 150.0))
rec('liftoff', 'LS1 screws + washers', 'covers26 crown dz 0..150', lo, 0.25)
rec('static', 'LS1 screws + washers', 'spk_gasket (2 d8 holes)', dist(comp([scr_by['ls1'], P['washers']]), P['spk_gasket']), 0.3)
rec('static', 'LS1 screws', 'driver (frame holes, cone)', dist(scr_by['ls1'], P['driver']), None, 'shank in the frame slot: contact by design')
rec('static', 'carrier', 'covers26 crown (static)', dist(P['carrier'], crown), 0.5)
rec('static', 'carrier end block', 'C4 -Y inner face', dist(sh(P['carrier']).intersect(sh(M.box((-16, 33), (-105, -98), (1299, 1343)))), ref['col_C4_mY']), 0.45, 'end block 0.5 off')
pads = sh(P['carrier']).intersect(sh(M.box((15, 55), (-111.6, -110.0), (1275, 1340))))
rec('static', 'cup bosses', 'C4 -Y outer face', dist(pads, ref['col_C4_mY']), None, 'bearing contact by design', ivol(pads, ref['col_C4_mY']))
rec('static', 'cup screws', 'C4 -Y (through the old holes)', dist(scr_by['cup'], ref['col_C4_mY']), None, 'heads on the inner face, shanks in the d3.2 holes', ivol(sh(scr_by['cup']).intersect(sh(M.box((-200, 200), (-111.0, -104.8), (1200, 1400)))), ref['col_C4_mY']))
for k in ('carrier', 'driver', 'spk_gasket'):
    for rk, rs in list(C26P.items()) + [('lift (camera unit)', lift)]:
        d = dist(P[k], rs)
        if d < 20: rec('static', k, rk, d, 0.5 if not (k == 'spk_gasket' and rk == 'led_rail_-Y') else 0.25)
tl('B done')

# ------------------------------------------------------------------ C. slide sweep with tolerance variants
moving0 = {'carrier (inside the leg)': sh(P['carrier']).intersect(sh(M.box((-300, 300), (-110.6, 300), (1000, 1500)))),
           'carrier (cup, off the pads)': sh(P['carrier']).intersect(sh(M.box((-300, 300), (-300, -111.6), (1000, 1500)))),
           'driver + gasket + LS1 screws': comp([P['driver'], P['spk_gasket'], scr_by['ls1'], P['washers']]),
           'S2 + lead': comp([P['sw_head'], P['sw_body'], P['sw_nut'], P['sw_lead']])}
PADS = sh(P['carrier']).intersect(sh(M.box((-300, 300), (-111.6, -110.6), (1000, 1500))))
SBPY = comp([P['sb_pY'], P['ae1_fpc'], P['ae2_fpc'], P['ae_cover'], scr_by['sb_p'], scr_by['ae_nylon']])
OB0 = dict(C26P); OB0.update(ref); OB0['lift (camera unit)'] = lift; OB0['rail screws'] = scr_by['lr']
sw = [sh(o) for o in moving0.values()]; bb = comp(sw).BoundingBox()
def near(o):
    q = sh(o).BoundingBox(); m = 25.0
    return not (q.xmax < bb.xmin - 55 - m or q.xmin > bb.xmax + m or q.ymax < bb.ymin - m or q.ymin > bb.ymax + m or q.zmax < bb.zmin - m or q.zmin > bb.zmax + 150 + m)
OB = {k: v for k, v in OB0.items() if near(v)}; print('sweep obstacles', list(OB) + ['SB+Y'], flush=True)
VAR = [(0.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, -1.0, 0.0), (-0.5, 0.0, 0.0), (0.0, 0.0, 1.5), (0.0, 0.0, -1.5), (-0.5, -1.0, 1.5), (0.0, -1.0, 1.5), (-0.5, 1.0, -1.5)]
# dy: the carrier can only move -y (end block to the leg, cup bosses 0.5 off); +y is blocked by the bosses on the leg face.
# dzc: carrier height error during the slide (bow / print); the carrier SEATS on the SB+Y bosses, so the last pose is SB+Y dz + 0.3.
R['sweep'] = []
for dy, dzc, dzs in VAR:
    obs = dict(OB); obs['SB+Y'] = mvv(SBPY, (0, 0, dzs)); hard = {k: v for k, v in obs.items() if k != 'col_C4_mY'}
    hc = comp(list(hard.values())); c4 = ref['col_C4_mY']
    path = [(-55.0, dy, 150.0), (-55.0, dy, 3.0 + dzc), (0.0, dy, 3.0 + dzc), (0.0, dy, dzs + 0.3)]
    res = {k: (1e9, None) for k in moving0}; res['pads vs C4 -Y (ivol)'] = (0.0, None); res['carrier vs C4 -Y (excl. pads)'] = (1e9, None); n = 0
    for a, b_ in zip(path[:-1], path[1:]):
        a = np.array(a, float); b_ = np.array(b_, float); L = float(np.linalg.norm(b_ - a)); u = (b_ - a) / max(L, 1e-9); s_ = 0.0
        while True:
            pos = tuple(a + u * min(s_, L)); n += 1; dmin = 1e9
            for k, o in moving0.items():
                m = mvv(o, pos); d = dist(m, hc); dmin = min(dmin, d)
                if d < res[k][0]: res[k] = (d, [round(v, 2) for v in pos])
                if k.startswith('carrier'):
                    dc = dist(m, c4)
                    if dc < res['carrier vs C4 -Y (excl. pads)'][0]: res['carrier vs C4 -Y (excl. pads)'] = (dc, [round(v, 2) for v in pos])
                    dmin = min(dmin, dc)
            if n % 6 == 0 or s_ >= L:
                v_ = ivol(mvv(PADS, pos), c4)
                if v_ > res['pads vs C4 -Y (ivol)'][0]: res['pads vs C4 -Y (ivol)'] = (v_, [round(v, 2) for v in pos])
            if s_ >= L: break
            s_ += max(0.9 * dmin, 0.5)
    for k, (d, at) in res.items():
        if k.startswith('pads'): rec('sweep', f'dy {dy:+.1f} dz {dzc:+.1f} SB+Y {dzs:+.1f}', k, d, None, f'at {at} (contact by design, vol must be 0)', d); continue
        need = 0.25
        rec('sweep', f'dy {dy:+.1f} dz {dzc:+.1f} SB+Y {dzs:+.1f}', k, d, need, f'at {at}; steps {n}')
    R['sweep'].append(dict(var=[dy, dzc, dzs], res={k: [round(v[0], 3), v[1]] for k, v in res.items()}, steps=n))
tl('C done')

# ------------------------------------------------------------------ D. driver + handle at each screw's step
def driver(p, d, Sx=M.M3, tip_l=8.0, shank_l=72.0, hd=25.0, hl=100.0):
    o = tuple(p[i] - d[i] * Sx['head_h'] for i in range(3)); n_ = tuple(-v for v in d)
    pl = lambda q: cq.Plane(origin=q, xDir=(1, 0, 0) if abs(d[0]) < 0.9 else (0, 1, 0), normal=n_)
    q1 = tuple(o[i] + n_[i] * tip_l for i in range(3)); q2 = tuple(q1[i] + n_[i] * shank_l for i in range(3))
    return (cq.Workplane(pl(o)).circle(1.15).extrude(tip_l).union(cq.Workplane(pl(q1)).circle(3.0).extrude(shank_l)).union(cq.Workplane(pl(q2)).circle(hd / 2).extrude(hl)))
SOFT = ('usb_tube', 'sw_lead', 'spl_led', 'led_pY_lead', 'led_mY_lead', 'led_pY_flat', 'w51_joint', 'w60_joint', 'usb_joint', 'usb_hank', 'iso_env')
STEPS = [('rails', ['lr_pY', 'lr_mY', 'strip_pY', 'strip_mY', 'led_pY_flat', 'led_pY_lead', 'led_mY_lead', 'spl_led']), ('SB+Y', ['sb_pY', 'ae1_fpc', 'ae2_fpc', 'ae_cover']),
         ('carrier', ['carrier', 'driver', 'spk_gasket', 'washers', 'sw_head', 'sw_body', 'sw_nut', 'sw_lead']), ('amp base', ['amp_base']),
         ('amp board + cap', ['amp_board', 'amp_env', 'amp_cap']), ('board + spider', ['board', 'spider', 'gaskets', 'usb_plug', 'aux_plug'])]
ORDER = [s_ for s_, _ in STEPS]; SP = dict(STEPS)
GSTEP = dict(lr='rails', sb_p='SB+Y', ae_nylon='SB+Y', cup='carrier', ls1='carrier', amp_pad='amp base', amp_cap='amp board + cap', lug='board + spider')
BASEOB = list(C26P.values()) + [ref['col_C4_pY'], ref['col_C4_mY'], ref['col_COAX'], lift]
R['tools'] = []
for g_, lst in S.items():
    if g_ not in GSTEP: continue
    st = GSTEP[g_]; names = [k for s_ in ORDER[:ORDER.index(st) + 1] for k in SP[s_]]
    hard = [k for k in names if k not in SOFT]; soft = [k for k in names if k in SOFT]
    for i, (p, d, L) in enumerate(lst):
        tv = driver(p, d, M.NYLON if g_ == 'ae_nylon' else M.M3)
        ob = [P[k] for k in hard if not (g_ == 'amp_cap' and k == 'amp_cap')] + BASEOB
        dd = dist(tv, comp(ob)); hits = [k for k in hard if dist(tv, P[k]) < 0.3] if dd < 0.3 else []
        if g_ == 'amp_cap': own = dist(tv, P['amp_cap']); rec('tool', f'amp_cap {i + 1} vs its own counterbore', 'd6 shank in d6.6 x 1.8 (tip d2.3 x 8 first)', own, 0.25)
        sf = {k: round(dist(tv, P[k]), 2) for k in soft}; sf = {k: v for k, v in sf.items() if v < 1.0}
        R['tools'].append(dict(group=g_, i=i + 1, step=st, head=[round(v, 2) for v in p], min=round(dd, 2), hits=hits, soft=sf))
        rec('tool', f'{g_} {i + 1} ({st})', 'hex 2.0 tip + d6 shank + d25 handle' + (' HITS ' + ','.join(hits) if hits else ''), dd, 0.3, f'head {tuple(round(v, 1) for v in p)}' + (f' soft {sf}' if sf else ''))
tl('D done')

# ------------------------------------------------------------------ E. meshes
def tess(o, tol=0.1, ang=0.2):
    Ps, Ts, off = [], [], 0
    for s_ in (sh(o).Solids() or [sh(o)]):
        v, t = s_.tessellate(tol, ang)
        if not t: continue
        Ps.append(np.array([p.toTuple() for p in v], float)); Ts.append(np.array(t, np.int64) + off); off += len(v)
    return np.concatenate(Ps), np.concatenate(Ts)
Tm = pickle.load(open(os.path.join(OUT, 'tess_r4.pkl'), 'rb'))
for k in ('c2s_ring', 'c8k_pY', 'c8k_mY', 'c8k_heads'): Tm.pop(k, None)
for k in ('carrier', 'spk_gasket', 'spider', 'washers', 'screws_new'): Tm[k] = tess(P[k])
Tm['usb_tube'] = tess(M.usb_route()[0]); Tm['crown'] = tess(crown, 0.05, 0.1)
pickle.dump(Tm, open(os.path.join(OUT, f'tess_{TAG}.pkl'), 'wb'))
R['rows'] = rows; R['fails'] = fails; R['seconds'] = round(time.time() - t0); R['screws'] = {g: len(v) for g, v in S.items()}
json.dump(R, open(os.path.join(OUT, f'check_{TAG}.json'), 'w'), indent=1, default=str)
print('FAILS', len(fails), [(f.get('a'), f.get('b'), f.get('dist')) for f in fails], R['seconds'], 's', flush=True)
