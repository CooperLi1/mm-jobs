"""crown r4e check (2026-12-12; Astra r4d review + user "make the crown easy"). usage: ci4_chk5.py r4e -> out/check_r4e.json, out/tess_r4e.pkl, out/step_r4e/
  A. carrier validity / beds / speaker air / thread lengths
  B. static: LS1 heads vs crown + crown pocket spec, inside faces vs C4, pads + tunnel bosses vs C4 (ivol 0), post on the C4 foot-top edge and on the
     up-leg rear edge (x stop), real C4 inside bend R6.35 (mechanical c4.py) vs carrier, cup vs -Y rail at the seat, carrier vs covers26 parts
  C. module slide sweep (carrier + LS1 + gasket + LS1 screws + S2) vs covers26 parts, C4 +-Y (+ bend fill), COAX, lift, rail screws, SB+Y;
     variants dy -0.75 (centre) / -0.25 / -1.25, carrier dz +-1, SB+Y dz +-1.5; seat rows at the exact seat
  D. straight 2.0 driver (tip d2.3 x 8 + d6 x 72 + d25 x 100) at each in-place screw's step; cup screws also with the amp fitted (service)
  E. meshes for render_ci4.py"""
import os, sys, json, time, pickle
import numpy as np
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
TAG = sys.argv[1] if len(sys.argv) > 1 else 'r4e'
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
def runs(S, x, z, y0, y1, st=0.02):
    S = sh(S); ys = np.arange(y0, y1, st); out = []; cur = None
    for y in ys:
        i = S.isInside(cq.Vector(x, float(y), z), 0.001)
        if i and cur is None: cur = y
        if not i and cur is not None: out.append((round(float(cur), 2), round(float(y), 2))); cur = None
    if cur is not None: out.append((round(float(cur), 2), round(float(ys[-1]), 2)))
    return out
R = dict(tag=TAG); rows = []; fails = []
def rec(g, a, b, d, need=None, note='', v=None):
    ok = None if need is None else bool(d >= need - 1e-6)
    if v is not None and v > 0.05: ok = False
    rows.append(dict(group=g, a=a, b=b, dist=round(d, 3), need=need, ok=ok, vol=v, note=note))
    if ok is False: fails.append(rows[-1])
    print(f"{g:8s} {a:36s} {b:44s} {d:8.3f}" + (f" vol {v:.3f}" if v is not None else '') + (f" need {need} {'OK' if ok else 'FAIL'}" if need is not None else '') + f" {note}", flush=True)
def tl(msg): print(f'--- {msg} ({round(time.time() - t0)} s)', flush=True)

# ------------------------------------------------------------------ A
P, S = M.parts()
for k in ('screws_new', 'screws_amp', 'c8k_heads', 'screws_nylon', 'washers'):
    if k in P: P[k] = comp(P[k])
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
R['speaker'] = dict(air_r3_L=round((ev - ivol(env, M.R2.cup_new())) / 1e6, 4), air_new_L=round((ev - ivol(env, P['carrier'])) / 1e6, 4)); print('speaker air', R['speaker'], flush=True)
if R['speaker']['air_new_L'] < R['speaker']['air_r3_L'] - 0.0005: fails.append(dict(a='speaker air below r3', b=R['speaker']))
R['tun_pts'] = M.TUN_PTS; R['ls1_pts'] = [[round(v, 2) for v in p] for p in M.LS1_PTS]
tl('A done')

# ------------------------------------------------------------------ references
crown = step('crown.step')
C26P = {'led_rail_+Y': step('led_rail_+Y.step'), 'led_rail_-Y': step('led_rail_-Y.step'), 'estop_frame': step('estop_frame.step'), 'shroud_front': step('shroud_front.step'),
        'shroud_rear': step('shroud_rear.step'), 'tier_3': step('tier_3.step'), 'front_panel': step('front_panel.step')}
ref = {k: A.load(k) for k in ('col_C4_pY', 'col_C4_mY', 'col_COAX')}
RC4 = next(d for d in [os.path.join(HERE, '..', '..', '..', 'lift', 'c4', k) for k in ('out', 'out_cloud_c4')] + [''] if not d or os.path.exists(os.path.join(d, 'C4_mY.step')))   # REAL C4: lift/c4/out first (r4e taps, mechanical 12-12 22:43), then out_cloud_c4 (stale for -Y)
if RC4:
    ref['col_C4_mY'] = cq.importers.importStep(os.path.join(RC4, 'C4_mY.step')).val(); ref['col_C4_pY'] = cq.importers.importStep(os.path.join(RC4, 'C4_pY.step')).val(); R['c4_ref'] = 'real ' + os.path.relpath(RC4, HERE)
else: R['c4_ref'] = 'box col_C4 + bend fill'
print('C4 reference:', R['c4_ref'], flush=True)
R['c4_vol'] = dict(mY=round(sh(ref['col_C4_mY']).Volume(), 2), pY=round(sh(ref['col_C4_pY']).Volume(), 2)); print('C4 volumes (12-13 13:10 STEPs: mY 110165.80 / pY 109919.80)', R['c4_vol'], flush=True)
lift = cq.Shape.importBrep(os.path.join(A.REF, 'lift53d_top.brep'))
# real C4 inside bend R6.35 (cad/lift/c4/c4.py: centre |y| 98.4, z 1344.8): the corner fill the sharp reference lacks, both legs
def bend_fill(sg):
    blk = M.box((-21.0, 60.0), tuple(sorted((sg * 104.75, sg * 98.4))), (1344.8, 1351.15))
    cy = cq.Workplane('YZ').center(sg * 98.4, 1344.8).circle(6.35).extrude(81.0).translate((-21.0, 0, 0))
    return sh(blk).cut(sh(cy))
BEND = comp([bend_fill(-1), bend_fill(1)])
scr_by = {g: comp([R1.screw(p, d, L) for p, d, L in S[g]]) for g in S if g not in ('crown', 'c8k_pnl', 'c8k_c4', 'c2s', 'ae_nylon', 'amp_pad', 'amp_cap')}
scr_by['ae_nylon'] = comp([R1.screw(p, d, L, M.NYLON) for p, d, L in S['ae_nylon']])
c4m = ref['col_C4_mY']

# ------------------------------------------------------------------ B. static
ls1hw = comp([scr_by['ls1'], P['washers']])
g0 = dist(ls1hw, crown); rec('static', 'LS1 screws + washers', 'covers26 crown (static, no pocket)', g0, None, 'r4d value 0.256')
pocket = []
for x, z in M.LS1_PTS:
    rr = runs(crown, x, z, -175.0, -135.0); hy = A.Y_GF - M.WASHER['t'] - M.M3['head_h']
    inner = max(r_[1] for r_ in rr if r_[1] <= hy + 0.01) if rr else None; outer = min(r_[0] for r_ in rr if r_[1] <= hy + 0.01) if rr else None
    pocket.append(dict(x=round(x, 2), z=round(z, 2), crown_runs=rr, head_top_y=round(hy, 2), crown_inner_y=inner, wall=round(inner - outer, 2) if inner else None))
R['crown_pocket'] = dict(pts=pocket, d=10.0, depth=1.0, gap_after=round(g0 + 1.0, 3), note='d10 x 1.0 deep, centred on each LS1 point, into the crown inner -Y wall; washer d7 + 1.5 radial')
print('crown pocket', R['crown_pocket'], flush=True)
rec('static', 'LS1 heads after a 1.0 crown pocket', 'gap = static gap + 1.0', g0 + 1.0, 1.0)
rec('static', 'LS1 screws + washers', 'spk_gasket (2 d8 holes)', dist(ls1hw, P['spk_gasket']), 0.3)
rec('static', 'carrier', 'covers26 crown (static)', dist(P['carrier'], crown), 0.5)
inside = sh(P['carrier']).intersect(sh(M.box((-20.9, 60.5), (-105.0, -98.0), (1252, 1352))))   # faces beside the leg (behind its rear edge x -21 the bridge wraps round: 0.707 to the corner, by design)
rec('static', 'carrier inside faces', 'C4 -Y inner face', dist(inside, c4m), 1.55, 'inside faces 1.6 off (r4e)')
padz = sh(P['carrier']).intersect(sh(M.box((-20.9, 60), (-111.6, -110.6), (1250, 1352))))
rec('static', 'pads + tunnel bosses', 'C4 -Y outer face', dist(padz, c4m), None, 'bearing contact by design', ivol(padz, c4m))
POSTB = M.box((-33.5, -20.5), (-111.0, -104.9), (1224.0, 1283.5)); post = sh(P['carrier']).intersect(sh(POSTB))
rec('static', 'post', 'C4 -Y (foot-top edge z 1224.55 + up-leg rear edge x -21)', dist(post, c4m), None, 'seat + x stop: contact by design', ivol(post, c4m))
R['post_on_foot'] = [sh(c4m).isInside(cq.Vector(x, y, 1224.4), 0.001) for x in (-32.0, -25.0) for y in (-110.0, -106.0)]   # x -25: C4 13:10 has an r1.6 relief at the leg shoulder (foot seat x -40..-24.2)
print('post corners over C4 foot material', R['post_on_foot'], flush=True)
if not all(R['post_on_foot']): fails.append(dict(a='post not over the foot-top edge', b=R['post_on_foot']))
rec('static', 'carrier', 'real C4 R6.35 inside-bend fill (both legs)', dist(P['carrier'], BEND), 0.5)
cup = sh(P['carrier']).intersect(sh(M.box((-300, 300), (-300, -111.6), (1000, 1500))))
rec('static', 'cup (off the pads) at the seat', 'led_rail_-Y top', dist(cup, C26P['led_rail_-Y']), 1.5, 'need >= 1.5 (Astra 3)')
rec('static', 'carrier (all)', 'led_rail_-Y', dist(P['carrier'], C26P['led_rail_-Y']), 0.5)
rec('static', 'cup screws (tunnels)', 'C4 -Y (ref has no taps; info)', dist(scr_by['cup'], c4m), None, 'shank in the tap zone')
rec('static', 'cup screws + washers', 'carrier tunnel walls', dist(comp([scr_by['cup']]), sh(P['carrier']).cut(sh(comp([M.cyl_y(x, z, 3.6, -140, -116.36) for x, z in M.TUN_PTS])))), None, 'heads in d8 tunnels (radial 1.15)')
for k in ('carrier', 'driver', 'spk_gasket'):
    for rk, rs in list(C26P.items()) + [('lift (camera unit)', lift)]:
        d = dist(P[k], rs)
        if d < 20: rec('static', k, rk, d, 0.5 if not (k == 'spk_gasket' and rk == 'led_rail_-Y') else 0.25)
tl('B done')
if os.environ.get('STOP_AFTER') == 'B':
    json.dump(dict(R, rows=rows, fails=fails), open(os.path.join(OUT, f'check_{TAG}_AB.json'), 'w'), indent=1, default=str); print('FAILS', len(fails), [(f.get('a'), f.get('b'), f.get('dist')) for f in fails]); sys.exit(0)

# ------------------------------------------------------------------ C. module slide sweep
carS = sh(P['carrier']); postS = carS.intersect(sh(POSTB)); restS = carS.cut(sh(POSTB))
moving0 = {'carrier inside the leg': restS.intersect(sh(M.box((-300, 300), (-110.6, 300), (1000, 1500)))),
           'carrier cup (off the pads)': restS.intersect(sh(M.box((-300, 300), (-300, -111.6), (1000, 1500)))),
           'LS1 + gasket + LS1 screws': comp([P['driver'], P['spk_gasket'], scr_by['ls1'], P['washers']]),
           'S2 + lead': comp([P['sw_head'], P['sw_body'], P['sw_nut'], P['sw_lead']])}
PADS = restS.intersect(sh(M.box((-300, 300), (-111.6, -110.6), (1000, 1500))))
SBPY = comp([P['sb_pY'], P['ae1_fpc'], P['ae2_fpc'], P['ae_cover'], scr_by['sb_p'], scr_by['ae_nylon']])
OB0 = dict(C26P); OB0.update(ref); OB0['lift (camera unit)'] = lift; OB0['rail screws'] = scr_by['lr']; OB0['C4 bend fill'] = BEND
sw = [sh(o) for o in moving0.values()] + [postS]; bb = comp(sw).BoundingBox()
def near(o):
    q = sh(o).BoundingBox(); m = 25.0
    return not (q.xmax < bb.xmin - 55 - m or q.xmin > bb.xmax + m or q.ymax < bb.ymin - m or q.ymin > bb.ymax + m or q.zmax < bb.zmin - m or q.zmin > bb.zmax + 150 + m)
OB = {k: v for k, v in OB0.items() if near(v)}; print('sweep obstacles', list(OB) + ['SB+Y'], flush=True)
VAR = [(-0.8, 0.0, 0.0), (-0.8, 1.0, 0.0), (-0.8, -1.0, 0.0), (-0.3, 0.0, 0.0), (-1.3, 0.0, 0.0), (-0.8, 0.0, 1.5), (-0.8, 0.0, -1.5)]
# y play 1.6 (pads at 0 / inside faces 1.6 at the screwed pose): the slide runs centred at dy -0.8; dy -0.3 / -1.3 = +-0.5 (main 12-12).
R['sweep'] = []
for dy, dzc, dzs in VAR:
    obs = dict(OB); obs['SB+Y'] = mvv(SBPY, (0, 0, dzs)); c4set = comp([c4m, BEND]); hard = {k: v for k, v in obs.items() if k not in ('col_C4_mY', 'C4 bend fill')}
    hc = comp(list(hard.values()))
    zend = max(dzs + 0.3, 0.0)   # K-SWEEPSTOP1: the post bottoms on the C4 foot at dz 0, so the carrier never goes lower than that
    path = [(-55.0, dy, 150.0), (-55.0, dy, 3.0 + dzc), (0.0, dy, 3.0 + dzc), (0.0, dy, zend), (0.0, 0.0, zend)]   # last leg: the cup screws pull it in to the screwed pose (dy 0)
    res = {k: (1e9, None) for k in moving0}; res['post (slide, x <= -0.5)'] = (1e9, None); res['pads vs C4 -Y (ivol)'] = (0.0, None); res['post vs C4 -Y (ivol, every step)'] = (0.0, None); res['carrier vs C4 -Y + bend (excl. pads, post)'] = (1e9, None); n = 0
    for a, b_ in zip(path[:-1], path[1:]):
        a = np.array(a, float); b_ = np.array(b_, float); L = float(np.linalg.norm(b_ - a)); u = (b_ - a) / max(L, 1e-9); s_ = 0.0
        while True:
            pos = tuple(a + u * min(s_, L)); n += 1; dmin = 1e9
            for k, o in moving0.items():
                m = mvv(o, pos); d = dist(m, hc); dmin = min(dmin, d)
                if d < res[k][0]: res[k] = (d, [round(v, 2) for v in pos])
                if k.startswith('carrier'):
                    dc = dist(m, c4set); dmin = min(dmin, dc)
                    if dc < res['carrier vs C4 -Y + bend (excl. pads, post)'][0]: res['carrier vs C4 -Y + bend (excl. pads, post)'] = (dc, [round(v, 2) for v in pos])
            mp = mvv(postS, pos); dp = min(dist(mp, hc), dist(mp, c4set)) if pos[0] <= -0.5 else dist(mp, hc); dmin = min(dmin, dp)
            if dp < res['post (slide, x <= -0.5)'][0]: res['post (slide, x <= -0.5)'] = (dp, [round(v, 2) for v in pos])
            vp = ivol(mp, c4m)                                                                   # K-SWEEPSTOP1: the stop feature's overlap at every step
            if vp > res['post vs C4 -Y (ivol, every step)'][0] or res['post vs C4 -Y (ivol, every step)'][1] is None: res['post vs C4 -Y (ivol, every step)'] = (max(vp, res['post vs C4 -Y (ivol, every step)'][0]), [round(v, 2) for v in pos])
            if n % 6 == 0 or s_ >= L:
                v_ = ivol(mvv(PADS, pos), c4m)
                if v_ > res['pads vs C4 -Y (ivol)'][0]: res['pads vs C4 -Y (ivol)'] = (v_, [round(v, 2) for v in pos])
            if s_ >= L: break
            s_ += max(0.9 * dmin, 0.5)
    tag = f'dy {dy:+.2f} dz {dzc:+.1f} SB+Y {dzs:+.1f}'
    for k, (d, at) in res.items():
        if k.startswith('pads') or k.startswith('post vs C4'): rec('sweep', tag, k, d, None, f'at {at} (vol must be 0)', d); continue
        rec('sweep', tag, k, d, 0.25, f'at {at}; steps {n}')
    seat = mvv(moving0['carrier cup (off the pads)'], (0.0, 0.0, max(dzs, 0.0))); ds = dist(seat, C26P['led_rail_-Y'])   # screwed pose; the post holds dz >= 0
    rec('seat', tag, 'cup vs -Y rail at the screwed seat (dy 0, dz max(SB+Y, 0))', ds, 0.25)
    R['sweep'].append(dict(var=[dy, dzc, dzs], res={k: [round(v[0], 3), v[1]] for k, v in res.items()}, seat_rail=round(ds, 3), steps=n))
    print(f'  ({round(time.time() - t0)} s)', flush=True)
tl('C done')
if os.environ.get('STOP_AFTER') == 'C':   # stages under 3 h (CLAUDE.md): A-C here, D (tools) separately if needed
    R['seconds'] = round(time.time() - t0); json.dump(dict(R, rows=rows, fails=fails), open(os.path.join(OUT, f'check_{TAG}_ABC.json'), 'w'), indent=1, default=str)
    print('FAILS', len(fails), [(f.get('a'), f.get('b'), f.get('dist'), f.get('vol')) for f in fails], round(time.time() - t0), 's', flush=True); sys.exit(0)

# ------------------------------------------------------------------ D. straight driver at each in-place screw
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
GSTEP = dict(lr='rails', sb_p='SB+Y', cup='carrier', amp_pad='amp base', amp_cap='amp board + cap', lug='board + spider')   # ls1 + ae_nylon: bench
BASEOB = list(C26P.values()) + [ref['col_C4_pY'], c4m, ref['col_COAX'], lift, BEND]
R['tools'] = []
def tool_rows(g_, lst, st, extra=()):
    names = [k for s_ in ORDER[:ORDER.index(st) + 1] for k in SP[s_]] + list(extra)
    hard = [k for k in names if k not in SOFT]; soft = [k for k in names if k in SOFT]
    for i, (p, d, L) in enumerate(lst):
        tv = driver(p, d, M.M3)
        ob = [P[k] for k in hard if not (g_ == 'amp_cap' and k == 'amp_cap') and not (g_ == 'cup' and k == 'washers')] + BASEOB
        dd = dist(tv, comp(ob)); hits = [k for k in hard if k in P and dist(tv, P[k]) < 0.3] if dd < 0.3 else []
        if g_ == 'amp_cap': rec('tool', f'amp_cap {i + 1} vs its own counterbore', 'd6 shank in d6.6 x 1.8', dist(tv, P['amp_cap']), 0.25)
        sf = {k: round(dist(tv, P[k]), 2) for k in soft}; sf = {k: v for k, v in sf.items() if v < 1.0}
        lab = f'{g_} {i + 1} ({st}' + (' + ' + ','.join(extra) if extra else '') + ')'
        R['tools'].append(dict(group=g_, i=i + 1, step=st, extra=list(extra), head=[round(v, 2) for v in p], min=round(dd, 2), hits=hits, soft=sf))
        rec('tool', lab, 'straight 2.0 driver + d6 shank + d25 handle' + (' HITS ' + ','.join(hits) if hits else ''), dd, 0.3, f'head {tuple(round(v, 1) for v in p)}' + (f' soft {sf}' if sf else ''))
for g_, lst in S.items():
    if g_ in GSTEP: tool_rows(g_, lst, GSTEP[g_])
tool_rows('cup', S['cup'], 'board + spider')                      # service: cup screws with everything else fitted
tl('D done')

# ------------------------------------------------------------------ E. meshes
def tess(o, tol=0.1, ang=0.2):
    Ps, Ts, off = [], [], 0
    for s_ in (sh(o).Solids() or [sh(o)]):
        v, t = s_.tessellate(tol, ang)
        if not t: continue
        Ps.append(np.array([p.toTuple() for p in v], float)); Ts.append(np.array(t, np.int64) + off); off += len(v)
    return np.concatenate(Ps), np.concatenate(Ts)
TP = os.path.join(OUT, 'tess_r4.pkl')
if os.path.exists(TP):                                   # 16 MB: not in cloud bundles; renders then need a local E-only run
    Tm = pickle.load(open(TP, 'rb'))
    for k in ('c2s_ring', 'c8k_pY', 'c8k_mY', 'c8k_heads'): Tm.pop(k, None)
    for k in ('carrier', 'spk_gasket', 'spider', 'washers', 'screws_new'): Tm[k] = tess(P[k])
    Tm['usb_tube'] = tess(M.usb_route()[0]); Tm['crown'] = tess(crown, 0.05, 0.1)
    pickle.dump(Tm, open(os.path.join(OUT, f'tess_{TAG}.pkl'), 'wb'))
else: print('tess_r4.pkl missing: meshes skipped', flush=True)
R['rows'] = rows; R['fails'] = fails; R['seconds'] = round(time.time() - t0); R['screws'] = {g: len(v) for g, v in S.items()}
json.dump(R, open(os.path.join(OUT, f'check_{TAG}.json'), 'w'), indent=1, default=str)
print('FAILS', len(fails), [(f.get('a'), f.get('b'), f.get('dist')) for f in fails], R['seconds'], 's', flush=True)
