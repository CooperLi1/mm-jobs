"""Exact OCC checks for crown_int r4 (crown carrier, option b), second Mac only. Adapted from ci3_chk.py (unchanged).
usage: ci4_chk.py r4. Writes out/check_r4.json / stdout log, out/tess_r4.pkl, out/step_r4/*.step.
New vs ci3_chk: one carrier part; feature carry-over (r3 union vs carrier); support grams (column z-buffer) for 6 orientations and H2S + A2L beds;
d6 x 80 driver paths with only the parts fitted up to that screw's step; lowering paths (sphere-traced, exact OCC distance) for SB+Y, carrier, amp
unit and board + spider, with the soft harness (covers26/cache/elec.npz) listed, not counted."""
import os, sys, json, time, math, pickle, hashlib
import numpy as np
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
TAG = sys.argv[1] if len(sys.argv) > 1 else 'r4'
import ci_r4 as M
K, C5, A, R1, R3 = M.K, M.C5, M.A, M.R1, M.R3
CAD = os.path.dirname(os.path.dirname(M.COLD)); OUT = os.path.join(HERE, 'out'); SD = os.path.join(OUT, 'step_' + TAG); os.makedirs(SD, exist_ok=True)
t0 = time.time(); sh = M.sh
def comp(lst): return cq.Compound.makeCompound([sh(o) for o in lst])
def dist(a, b):
    d = BRepExtrema_DistShapeShape(sh(a).wrapped, sh(b).wrapped); d.Perform(); return d.Value() if d.IsDone() else float('nan')
def ivol(a, b):
    try: return float(cq.Workplane('XY').add(sh(a)).intersect(cq.Workplane('XY').add(sh(b))).val().Volume())
    except Exception: return float('nan')
def mvv(o, v): return sh(o).translate(cq.Vector(*v))
def bbl(s): b = sh(s).BoundingBox(); return [round(v, 2) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)]
R = dict(tag=TAG, time=time.strftime('%Y-%m-%d %H:%M:%S')); rows = []; fails = []
def rec(group, a, b, d, v=None, need=None, note=''):
    ok = None if need is None else bool(d >= need - 1e-6)
    if v is not None and v > 0.05 and 'by design' not in note: ok = False
    rows.append(dict(group=group, a=a, b=b, dist=round(d, 3), vol=None if v is None else round(v, 3), need=need, ok=ok, note=note))
    if ok is False: fails.append(rows[-1])
    print(f"{group:9s} {a:22s} {b:30s} dist {d:8.3f}" + (f" vol {v:9.3f}" if v is not None else '') + (f"  need {need} {'OK' if ok else 'FAIL'}" if need is not None else (' FAIL' if ok is False else '')) + ('  ' + note if note else ''), flush=True)
def flag(name, ok, info=''):
    print(f"check     {name:70s} {'OK' if ok else 'FAIL'}  {info}", flush=True)
    R.setdefault('flags', []).append(dict(name=name, ok=bool(ok), info=str(info)))
    if not ok: fails.append(dict(a=name, b=str(info)))
def inside(c, pt): return bool(sh(c).isInside(cq.Vector(*pt), 1e-4))

OBSOLETE = ('c2s', 'c8k_c4', 'c8k_pnl')   # A35: covers26 deleted the C2s ring and the C8k keepers
# ------------------------------------------------------------------ 0. crown (r3 crown, unchanged)
crown = M.crown_new(); s = crown.val()
R['crown'] = dict(valid=bool(s.isValid()), solids=len(s.Solids()), vol=round(s.Volume(), 1), bbox=bbl(s))
flag('crown (r3, unchanged) valid, one solid', s.isValid() and len(s.Solids()) == 1, R['crown'])

# ------------------------------------------------------------------ 1. parts, validity, prints, support grams, beds
P, S = M.parts()
for k in ('screws_new', 'screws_amp', 'c8k_heads', 'screws_nylon'): P[k] = comp(P[k])
brd = sh(P['board']); sol = brd.Solids(); pcb = max(sol, key=lambda q: q.Volume()); comps_ = comp([q for q in sol if q is not pcb])
bb_ = brd.BoundingBox(); P['board_env'] = A.cyl_z(A.MIC['cx'], A.MIC['cy'], 50.3, bb_.zmin, bb_.zmax)
tube, Lr = M.usb_route(); P['usb_tube'] = tube
P['s2_keepout'] = M.s2_keepout(); P['c2s_ring'] = comp([P['c2s_a'], P['c2s_b']])
R['engagements'] = M.engagements(); print('thread lengths', R['engagements'], flush=True)
for k, v in R['engagements'].items(): flag(f'thread length {k} >= 1.5 d (4.5)', v >= 4.5, v)

def tri_mesh(q, tol=0.2):
    v, t = q.tessellate(tol, 0.3); return np.array([p.toTuple() for p in v], float), np.array(t, np.int64)
def support(q, down, cell=1.0, ang=45.0):
    """support estimate by vertical columns in the print frame: for every grid column, every down-facing surface (within ang of the bed normal)
    that is not on the bed gets a support column down to the next up-facing surface below it, or to the bed. Returns (area mm2, volume mm3)."""
    V, T = tri_mesh(q); dv = np.array(down, float)
    e1 = np.cross(dv, [1, 0, 0] if abs(dv[0]) < 0.9 else [0, 1, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(dv, e1)
    h = V @ dv; H = h.max() - h                                                          # height above the bed
    U = np.c_[V @ e1, V @ e2]
    a, b, c = T[:, 0], T[:, 1], T[:, 2]
    n = np.cross(V[b] - V[a], V[c] - V[a]); nl = np.linalg.norm(n, axis=1); ok = nl > 1e-9; n[ok] /= nl[ok][:, None]
    nd = n @ dv                                                                          # > 0: faces the bed (down-facing)
    u0, u1 = U.min(0), U.max(0); nx, ny = int((u1[0] - u0[0]) / cell) + 2, int((u1[1] - u0[1]) / cell) + 2
    hits = [[] for _ in range(nx * ny)]
    for i in np.nonzero(ok & (np.abs(nd) > 1e-3))[0]:
        p = U[T[i]]; hz = H[T[i]]
        lo = np.floor((p.min(0) - u0) / cell).astype(int); hi = np.ceil((p.max(0) - u0) / cell).astype(int)
        gx, gy = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1), indexing='ij'); gx = gx.ravel(); gy = gy.ravel()
        q_ = u0 + (np.c_[gx, gy] + 0.5) * cell
        d = (p[1, 1] - p[2, 1]) * (p[0, 0] - p[2, 0]) + (p[2, 0] - p[1, 0]) * (p[0, 1] - p[2, 1])
        if abs(d) < 1e-12: continue
        l1 = ((p[1, 1] - p[2, 1]) * (q_[:, 0] - p[2, 0]) + (p[2, 0] - p[1, 0]) * (q_[:, 1] - p[2, 1])) / d
        l2 = ((p[2, 1] - p[0, 1]) * (q_[:, 0] - p[2, 0]) + (p[0, 0] - p[2, 0]) * (q_[:, 1] - p[2, 1])) / d
        l3 = 1 - l1 - l2; m = (l1 >= 0) & (l2 >= 0) & (l3 >= 0)
        z = l1[m] * hz[0] + l2[m] * hz[1] + l3[m] * hz[2]
        for gi, gj, zz in zip(gx[m], gy[m], z): hits[gi * ny + gj].append((zz, 1 if nd[i] > 0 else -1, nd[i]))
    cth = math.cos(math.radians(ang)); area = 0.0; vol = 0.0
    for col in hits:
        if not col: continue
        col.sort()
        for j, (zz, sgn, ndv) in enumerate(col):
            if sgn > 0 and ndv > cth and zz > 0.3:
                below = [z_ for z_, s_, _ in col[:j] if s_ < 0]
                hgt = zz - (below[-1] if below else 0.0)
                if hgt > 0.3: area += cell * cell; vol += cell * cell * hgt
    return round(area, 0), round(vol, 0)
G_PER_MM3 = 1.27e-3 * 0.20        # PETG 1.27 g/cm3 x 0.20 support fill fraction [E: tree / grid support at slicer defaults]
DIRS = [(0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)]
for k in M.PRINTS:
    q = sh(P[k]); b = q.BoundingBox(); dims = sorted((b.xlen, b.ylen, b.zlen))
    fit = {nm: all(d <= e for d, e in zip(dims, sorted(bed))) for nm, bed in M.BEDS.items()}
    down = M.PRINT_DOWN.get(k); opts = {}
    for dv in (DIRS if down is None else [down]):
        ar, vo = support(q, dv); opts[str(dv)] = dict(area_mm2=ar, support_g_est=round(vo * G_PER_MM3, 1))
    best = min(opts, key=lambda s_: opts[s_]['support_g_est'])
    R.setdefault('prints', {})[k] = dict(valid=bool(q.isValid()), solids=len(q.Solids()), vol_cm3=round(q.Volume() / 1e3, 2), part_g_est=round(q.Volume() * 1.27e-3 * 0.6, 0),
                                         bbox=bbl(q), dims=[round(d, 1) for d in dims], fits=fit, down=best, support=opts)
    flag(f'print {k}: valid, one solid, fits H2S and A2L', q.isValid() and len(q.Solids()) == 1 and all(fit.values()), dict(dims=R['prints'][k]['dims'], fits=fit, down=best, support=opts[best]))
    cq.exporters.export(cq.Workplane('XY').add(q), os.path.join(SD, k + '.step'))
    try:                                                                                    # STEP round trip
        rq = cq.importers.importStep(os.path.join(SD, k + '.step')).val()
        flag(f'STEP round trip {k} (volume within 0.1 %)', abs(rq.Volume() - q.Volume()) <= 1e-3 * q.Volume(), round(rq.Volume() - q.Volume(), 2))
    except Exception as e: flag(f'STEP round trip {k}', False, repr(e))

# ------------------------------------------------------------------ 2. feature carry-over: r3 union (SB-Y + tray + cup) vs carrier
r3u = M.r3_union(); car = P['carrier']
add = sh(cq.Workplane('XY').add(sh(car)).cut(cq.Workplane('XY').add(sh(r3u))).val()); rem = sh(cq.Workplane('XY').add(sh(r3u)).cut(cq.Workplane('XY').add(sh(car))).val())
def zone_of(bb):
    for nm, x, y, z in M.DIFF_ZONES:
        if bb.xmin >= x[0] - 0.6 and bb.xmax <= x[1] + 0.6 and bb.ymin >= y[0] - 0.6 and bb.ymax <= y[1] + 0.6 and bb.zmin >= z[0] - 0.6 and bb.zmax <= z[1] + 0.6: return nm
    return None
R['carry'] = []
for lab, shp in (('added', add), ('removed', rem)):
    for q in shp.Solids():
        if q.Volume() < 0.02: continue
        bb = q.BoundingBox(); z_ = zone_of(bb)
        R['carry'].append(dict(kind=lab, vol=round(q.Volume(), 2), bbox=bbl(q), zone=z_))
        flag(f'carry-over: {lab} solid {round(q.Volume(), 1)} mm3 lies in an allowed zone', z_ is not None, dict(bbox=bbl(q), zone=z_))
# point features, today's coordinates: must read the same in r3 and in the carrier (or the stated r4 value)
FEAT = []
FEAT += [(f'end-block slot ({x}, {z})', (x, -101.75, z), False) for x, z in M.EB['holes']]
FEAT += [('S2 hole axis', (-113.4, M.S2C[0], M.S2C[1]), False), ('S2 panel solid beside hole', (-113.4, M.S2C[0], M.S2C[1] + 12.0), True),
         ('tongue bottom (z 1253)', (-112.0, -55.0, 1253.0), True), ('rear wall (x -112, y -80, z 1300)', (-112.0, -80.0, 1300.0), True),
         ('LEAD_WIN open', (-56.0, -55.0, 1339.0), False), ('LED_WIN open', (-103.0, -90.0, 1339.0), False), ('deck solid (x -80, y -60)', (-80.0, -60.0, 1339.0), True),
         ('rib solid (x -60, y -101, z 1320)', (-60.0, -101.0, 1320.0), True)]
FEAT += [(f'tie slot ({x}, {y})', (x, y, 1339.0), False) for x, y, _ in M.TIE3]
FEAT += [(f'-Y lug pilot ({x:.1f}, {y:.1f})', (x, y, 1345.0), False) for x, y in R1.lug_pts(-1)]
FEAT += [(f'-Y lug solid round pilot ({x:.1f}, {y:.1f})', (x + 3.2, y, 1345.0), True) for x, y in R1.lug_pts(-1)]
FEAT += [('tray ring solid (r 53.5, +x)', (53.5, 0.0, 1352.0), True), ('tray inside open (centre)', (0.0, 0.0, 1352.0), False),
         ('cup cavity open (SPK centre, y -125)', (A.SPK['x'], -125.0, A.SPK['z']), False), ('cup bore open (y -144.5)', (A.SPK['x'], -144.5, A.SPK['z']), False),
         ('cup back wall solid (x 0, y -114, z 1300)', (0.0, -114.0, 1300.0), True), ('2-wire exit open (x -40)', (A.SPK['x'] - 40.0, -114.1, A.CUP['z'][0] + 10.0), False)]
FEAT += [(f'amp pad pilot ({y}, {z})', (55.0, y, z), False) for y, z in C5.PAD_SCR]
FEAT += [(f'cup bearing pad ({x}, {z}) solid at y -112', (x, -112.0, z), True) for x, z in R1.CUPB['pts']]
FEAT += [(f'cup bearing pad ({x}, {z}) gone at y -111.3', (x, -111.3, z), False) for x, z in R1.CUPB['pts']]
FEAT += [('bridge solid (x -28, y -108, z 1320)', (-28.0, -108.0, 1320.0), True), ('bridge clear of leg rear edge (x -21.5)', (-21.5, -108.0, 1320.0), False)]
R4ONLY = ('-Y lug pilot', '-Y lug solid', 'cup bearing pad', 'bridge')
R['features'] = []
for nm, pt, want in FEAT:
    g4 = inside(car, pt); g3 = inside(r3u, pt)
    ok = g4 == want and (g3 == want or nm.startswith(R4ONLY))
    R['features'].append(dict(name=nm, pt=pt, want=want, r4=g4, r3=g3, ok=ok))
    print(f"feature   {nm:52s} {str(pt):34s} r3={g3} r4={g4} want={want} {'OK' if ok else 'FAIL'}", flush=True)
    if not ok: fails.append(dict(a='feature ' + nm, b=str(pt)))
R['sb_pY_vs_r3'] = dict(added_vol=round(sh(cq.Workplane('XY').add(sh(P['sb_pY'])).cut(cq.Workplane('XY').add(sh(M.R3.sb_pY()))).val()).Volume(), 1))

# ------------------------------------------------------------------ 3. references
ref = {k: A.load(k) for k in ('col_C2f', 'col_C2r', 'col_C2rw', 'col_C4_pY', 'col_C4_mY', 'col_C4w', 'col_H1', 'col_COAX', 'col_C3a', 'col_C3b', 'col_C8a')}
lift = cq.Shape.importBrep(os.path.join(A.REF, 'lift53d_top.brep'))
ref['col_C2s_a'] = P['c2s_a']; ref['col_C2s_b'] = P['c2s_b']
ref['wrap halves (C1)'] = comp([p.val() for _, p, _ in K._notch(K.wrap_parts())])
R['lift_ref_md5'] = json.load(open(os.path.join(A.REF, 'ref.json')))['lift']['md5']
for k, rk in (('col_C4_mY', 'C4 -Y'),):                                                   # leg rear / front edge (bridge clearance basis)
    b = sh(ref[k]).BoundingBox(); R['C4_mY_bbox'] = bbl(ref[k])

INNER = ['carrier', 'driver', 'spk_gasket', 'amp_base', 'amp_cap', 'amp_board', 'amp_env', 'iso_env', 'screws_amp', 'board_env', 'spider', 'gaskets', 'usb_plug', 'aux_plug',
         'sb_pY', 'sw_head', 'sw_body', 'sw_nut', 'sw_lead', 's2_keepout', 'lr_pY', 'lr_mY', 'strip_pY', 'strip_mY', 'ae1_fpc', 'ae2_fpc', 'ae_cover',
         'usb_tube', 'usb_joint', 'screws_new', 'screws_nylon', 'c8k_pY', 'c8k_mY', 'c8k_heads', 'w51_joint', 'w60_joint', 'usb_hank',
         'spl_led', 'led_pY_lead', 'led_mY_lead', 'led_pY_flat']
SOFT = ('usb_tube', 'sw_lead', 'spl_led', 'led_pY_lead', 'led_mY_lead', 'led_pY_flat', 'w51_joint', 'w60_joint', 'usb_joint', 'usb_hank', 'iso_env')
CONTACT = {frozenset(p) for p in [('carrier', 'driver'), ('carrier', 'amp_base'), ('amp_base', 'amp_cap'), ('amp_base', 'amp_board'), ('amp_cap', 'amp_board'), ('amp_board', 'amp_env'),
           ('amp_base', 'amp_env'), ('amp_cap', 'amp_env'), ('screws_amp', 'amp_cap'), ('screws_amp', 'amp_base'), ('screws_amp', 'carrier'), ('amp_cap', 'iso_env'), ('screws_amp', 'iso_env'),
           ('carrier', 'board_env'), ('spider', 'board_env'), ('spider', 'carrier'), ('gaskets', 'board_env'), ('gaskets', 'spider'), ('usb_plug', 'board_env'), ('aux_plug', 'board_env'),
           ('sb_pY', 'carrier'), ('sw_head', 'carrier'), ('sw_body', 'carrier'), ('sw_nut', 'carrier'), ('sw_head', 'sw_body'), ('sw_body', 'sw_nut'),
           ('sw_lead', 'sw_body'), ('sw_lead', 'w51_joint'), ('s2_keepout', 'sw_body'), ('s2_keepout', 'sw_lead'),
           ('strip_pY', 'lr_pY'), ('strip_mY', 'lr_mY'), ('ae1_fpc', 'sb_pY'), ('ae2_fpc', 'sb_pY'), ('ae1_fpc', 'ae_cover'), ('ae2_fpc', 'ae_cover'), ('ae_cover', 'sb_pY'),
           ('usb_tube', 'usb_plug'), ('usb_tube', 'usb_joint'), ('usb_tube', 'board_env'),
           ('screws_new', 'carrier'), ('screws_new', 'sb_pY'), ('screws_new', 'spider'), ('screws_new', 'lr_pY'), ('screws_new', 'lr_mY'),
           ('screws_nylon', 'ae_cover'), ('screws_nylon', 'sb_pY'), ('screws_new', 'c8k_pY'), ('screws_new', 'c8k_mY'), ('c8k_heads', 'c8k_pY'), ('c8k_heads', 'c8k_mY'),
           ('spk_gasket', 'carrier'), ('spk_gasket', 'driver'), ('w51_joint', 'carrier'), ('w60_joint', 'carrier'), ('usb_joint', 'carrier'), ('usb_hank', 'carrier'),
           ('spl_led', 'carrier'), ('usb_tube', 'usb_hank')]}
REF_CONTACT = {('carrier', 'col_C4_mY'), ('sb_pY', 'col_C4_pY'), ('lr_pY', 'col_C4_pY'), ('lr_mY', 'col_C4_mY'),
               ('screws_new', 'col_C4_mY'), ('screws_new', 'col_C4_pY'), ('screws_new', 'col_H1'), ('c8k_pY', 'col_C4_pY'), ('c8k_mY', 'col_C4_mY'), ('c8k_heads', 'col_C8a'),
               ('screws_new', 'col_C8a'), ('lr_pY', 'col_C2s_b'), ('lr_mY', 'col_C2s_a'), ('screws_new', 'col_C2s_a'), ('screws_new', 'col_C2s_b')}
NEED = dict(usb_tube=2.0, sw_lead=1.0, s2_keepout=1.0, led_pY_flat=0.4)

# ------------------------------------------------------------------ 4. static clash
for k in INNER:
    for rk, rs in list(ref.items()) + [('lift 5.3d top', lift)]:
        d = dist(P[k], rs)
        if d > 30.0 and not rk.startswith('lift'): continue
        if (k, rk) in REF_CONTACT:
            v = ivol(P[k], rs) if d < 1e-6 and k == 'carrier' else None
            rec('fixed', k, rk, d, v, None, 'by design: seated on / screwed into C4 or the ring' + ('' if v is None else ' (vol must be 0)')); continue
        need = NEED.get(k, 0.25 if k.startswith('c8k') and rk == 'col_C8a' else 0.5)
        rec('fixed', k, rk, d, ivol(P[k], rs) if d < 1e-6 else None, need)
rec('fixed', 'carrier cup bearing pads', 'col_C4_mY outer face (gap)', dist(sh(P['carrier']).intersect(sh(M.box((15, 55), (-112.5, -111.0), (1275, 1340)))), ref['col_C4_mY']), None, 0.45, 'pads 0.5 off the leg: the crown gasket closes it')
rec('fixed', 'carrier bridge', 'col_C4_mY rear edge', dist(sh(M.bridge()), ref['col_C4_mY']), None, 0.5, 'bridge behind the leg rear edge')
for i, a in enumerate(INNER):
    for b in INNER[i + 1:]:
        d = dist(P[a], P[b])
        if d > 20.0: continue
        if frozenset((a, b)) in CONTACT: rec('own', a, b, d, None if 'screws' in a + b else (ivol(P[a], P[b]) if d < 1e-6 else 0.0), None, 'touching pair (contact)' + (' by design' if any(t in a + b for t in ('screws', 'keepout', 'board_env', 'gaskets', 'sw_lead')) else ''))
        else: rec('own', a, b, d, ivol(P[a], P[b]) if d < 1e-6 else 0.0, max(NEED.get(a, 0.5), NEED.get(b, 0.5)))
rec('own', 'spider', 'board components', dist(P['spider'], comps_), ivol(P['spider'], comps_), 0.2, 'spider rests on the port face')

# ------------------------------------------------------------------ 5. crown lift-off 0..150
fixed_all = {k: P[k] for k in INNER}
fixed_all['screws_new'] = comp([R1.screw(p, d, L) for g, lst in S.items() if g not in OBSOLETE + ('crown', 'c8k_pnl', 'ae_nylon', 'amp_pad', 'amp_cap') for p, d, L in lst])   # A35
fixed_all.update({rk: rs for rk, rs in ref.items() if rk not in ('col_H1', 'col_C2s_a', 'col_C2s_b')}); fixed_all['lift 5.3d top'] = lift; fixed_all['C2s ring'] = P['c2s_ring']
DZ = [0.0, 0.5, 1.0, 2.0, 3.0, 5.0, 8.0, 12.0, 20.0, 30.0, 45.0, 60.0, 80.0, 100.0, 125.0, 150.0]
lo = {}
for k, v in fixed_all.items():
    ds = [(dz, dist(mvv(crown, (0, 0, dz)), v)) for dz in DZ]; m = min(ds, key=lambda t: t[1]); lo[k] = dict(min=round(m[1], 3), at_dz=m[0], static=round(ds[0][1], 3))
    if k in ('col_C4_pY', 'col_C4_mY', 'gaskets', 'spk_gasket'): rec('liftoff', 'crown', k, m[1], None, None, 'by design: seated on the C4 tabs / foam compressed (contact at dz 0 only)' if m[0] == 0.0 else 'CONTACT AWAY FROM dz 0'); continue
    if k in ('col_C2f', 'col_C2r', 'col_C2rw'): rec('liftoff', 'crown', k, m[1], None, 0.399, f'shroud notch gaps 0.4; min at dz {m[0]}'); continue
    if k.startswith('C2s'): rec('liftoff', 'crown', k, m[1], None, None, 'crown band rests on the C2s flange (contact by design)'); continue
    rec('liftoff', 'crown', k, m[1], ivol(mvv(crown, (0, 0, m[0])), v) if m[1] < 1e-6 else None, NEED.get(k, 0.5), f'min over dz 0..150 at dz {m[0]}; static {ds[0][1]:.3f}')
R['liftoff'] = lo
for k in ('col_C3a', 'col_C3b'): flag(f'e-stop notch gap crown -> {k} tight (0.5..1.25 static)', 0.5 - 1e-6 <= lo[k]['static'] <= 1.25, lo[k])
flag('S2 notch gap crown -> carrier tongue (0.5..0.75 static)', 0.5 - 1e-6 <= lo['carrier']['static'] <= 0.75, lo['carrier'])
g = P['spk_gasket']; wall = crown.intersect(M.box((-60, 60), (-153, -149.0), (1276.6, 1350)))
rec('speaker', 'spk_gasket (compressed 2.5)', 'crown -Y wall inner face', dist(g, wall), None, None, 'by design: 0 = gasket compressed by the wall')

# ------------------------------------------------------------------ 6. antenna RF15 (cup screws gone; amp screws now M3x12)
steel = comp([P['screws_new'], P['screws_amp'], P['c8k_heads'], P['sw_head'], P['sw_body'], P['sw_nut']])
for f in ('ae1_fpc', 'ae2_fpc'):
    for rk, o in (('lift 5.3d top (metal)', lift), ('C4w SMA bracket', ref['col_C4w']), ('COAX', ref['col_COAX']), ('C4 +Y', ref['col_C4_pY']), ('steel screws + S2 metal', steel)):
        rec('rf15', f, rk, dist(P[f], o), None, 15.0, 'no metal within 15 of an FPC (cover screws nylon)')

# ------------------------------------------------------------------ 7. speaker air volume: r3 cup vs carrier, same cavity envelope
c = A.CUP; sx = A.SPK['x']; env = M.box((sx - c['hx'] + 0.01, sx + c['hx'] - 0.01), (A.Y_FB + 0.01, c['back_y'] - 0.01), (c['z'][0] + 0.01, c['z'][1] - 0.01))
ev = sh(env).Volume()
air3 = ev - ivol(env, M.R2.cup_new()); air4 = ev - ivol(env, P['carrier'])
R['speaker'] = dict(air_r3_L=round(air3 / 1e6, 4), air_r4_L=round(air4 / 1e6, 4), C5_cup_net_volume_L=[round(v, 4) for v in C5.cup_net_volume()])
flag('speaker cavity air unchanged r3 -> r4 (within 0.5 cm3)', abs(air3 - air4) <= 500.0, R['speaker'])

# ------------------------------------------------------------------ 8. driver paths d6 x 80, crown off, parts fitted up to the screw's step
STEP_PARTS = {'rails': ['lr_pY', 'lr_mY', 'strip_pY', 'strip_mY', 'led_pY_flat', 'led_pY_lead', 'led_mY_lead', 'spl_led'],
              'SB+Y': ['sb_pY', 'ae1_fpc', 'ae2_fpc', 'ae_cover'],
              'carrier': ['carrier', 'driver', 'spk_gasket', 'sw_head', 'sw_body', 'sw_nut', 'sw_lead'],
              'amp unit': ['amp_base', 'amp_cap', 'amp_board', 'amp_env'],
              'board + spider': ['board_env', 'spider', 'gaskets', 'usb_plug', 'aux_plug'],
              'harness / ISO1': ['iso_env', 'w51_joint', 'w60_joint', 'usb_joint', 'usb_hank', 'usb_tube']}
ORDER = ['rails', 'SB+Y', 'carrier', 'amp unit', 'board + spider', 'harness / ISO1']
GSTEP = dict(lr='rails', sb_p='SB+Y', ae_nylon='SB+Y', sb_m='carrier', amp_pad='amp unit', amp_cap='amp unit', lug='board + spider', c8k_c4=None, c8k_pnl=None, c2s=None)
REFOB = [ref[k] for k in ('col_C2f', 'col_C2r', 'col_C2rw', 'col_C3a', 'col_C3b', 'col_C4w', 'col_COAX')] + [lift]
def fitted(step): return [k for s_ in ORDER[:ORDER.index(step) + 1] for k in STEP_PARTS[s_]]
def tool(p, d, S_=M.M3): return R1.tool(p, d, L=80.0, r=3.0, S=S_)
R['tools'] = []
for g_, lst in S.items():
    if g_ == 'crown' or g_ in OBSOLETE: continue
    st = GSTEP.get(g_)
    for i, (p, d, L) in enumerate(lst):
        tl = tool(p, d, M.NYLON if g_ == 'ae_nylon' else M.M3)
        names = fitted(st) if st else [k for k in INNER if k not in ('screws_new', 'screws_nylon', 'screws_amp', 'c8k_heads', 's2_keepout')]
        names = [k for k in names if not (g_ == 'amp_cap' and k == 'amp_cap')]
        hard = [k for k in names if k not in SOFT]; soft = [k for k in names if k in SOFT]
        dd = dist(tl, comp([P[k] for k in hard] + REFOB))
        hits = [k for k in hard if dist(tl, P[k]) < 0.3] if dd < 0.3 else []
        sh_ = {k: round(dist(tl, P[k]), 2) for k in soft}; sh_ = {k: v for k, v in sh_.items() if v < 1.0}
        R['tools'].append(dict(group=g_, i=i + 1, head=[round(v, 2) for v in p], dir=d, step=st, min=round(dd, 2), hits=hits, soft=sh_))
        rec('tool', f'{g_} {i + 1} ({st or "as r3"})', 'd6 x 80, fitted so far' + (' HITS ' + ','.join(hits) if hits else ''), dd, None, 0.3,
            f'head {tuple(round(v, 1) for v in p)} dir {d}' + (f'; soft (held aside): {sh_}' if sh_ else ''))
# the held-aside +Y LED lead at the -Y end-block screw (-8, 1328): lead moved 6.0 toward -x
tl = tool(S['sb_m'][0][0], S['sb_m'][0][1]); lead = sh(P['led_pY_lead'])
R['hold_aside'] = dict(as_routed=round(dist(tl, lead), 2), moved_minus_x_6=round(dist(tl, lead.translate(cq.Vector(-6.0, 0, 0))), 2))
flag('+Y LED lead hairpin pushed 6.0 toward -x clears the (-8, 1328) driver by >= 1.0', R['hold_aside']['moved_minus_x_6'] >= 1.0, R['hold_aside'])

# ------------------------------------------------------------------ 9. lowering paths (sphere tracing on exact OCC distance) + soft harness
try:
    from scipy.spatial import cKDTree
    EZ = np.load(os.path.join(HERE, '..', '..', 'covers26', 'cache', 'elec.npz')); EJ = json.load(open(os.path.join(HERE, '..', '..', 'covers26', 'cache', 'elec.json')))
    HP = [(n, EZ['P%d' % i]) for i, (gname, n) in enumerate(EJ) if 'P%d' % i in EZ.files and gname in ('harness_crown', 'harness_column')]
    HP = [(n, p[(p[:, 2] > 1180)]) for n, p in HP]; HP = [(n, p) for n, p in HP if len(p)]
except Exception as e:
    HP = []; print('soft harness not loaded', repr(e), flush=True)
def verts_of(o, tol=0.4):
    q = sh(o); pts = []
    for s_ in (q.Solids() or [q]):
        v, _ = s_.tessellate(tol, 0.4); pts += [p.toTuple() for p in v]
    return np.array(pts)
def sweep(name, moving, obst, path, contact=(), need=0.5, min_step=0.25):
    """moving: dict name -> shape (at its final place); obst: dict name -> shape; path: translations from the final place.
    Contact obstacles (seated at the end / sliding face-on, by design) are measured but checked by intersection volume at the closest samples."""
    mv_ = comp(list(moving.values())); hard = {k: v for k, v in obst.items() if k not in contact}; hc = comp(list(hard.values()))
    out = dict(path=path, min=1e9, at=None, nearest=None, contact={}, steps=0, soft={})
    X = verts_of(mv_)
    for a, b in zip(path[:-1], path[1:]):
        a = np.array(a, float); b = np.array(b, float); L = float(np.linalg.norm(b - a)); u = (b - a) / max(L, 1e-9); s_ = 0.0
        while True:
            pos = a + u * min(s_, L); m = mvv(mv_, tuple(pos)); d = dist(m, hc); out['steps'] += 1
            final = s_ >= L and np.allclose(b, path[-1])
            if d < out['min'] and not final:
                out['min'] = d; out['at'] = [round(v, 2) for v in pos]
            for ck in contact:
                dc = dist(m, obst[ck]); r_ = out['contact'].setdefault(ck, dict(min=1e9, at=None, ivol=0.0))
                if dc < r_['min']: r_['min'] = round(dc, 3); r_['at'] = [round(v, 2) for v in pos]
                if dc < 1e-6 and (out['steps'] % 8 == 0 or final): r_['ivol'] = max(r_['ivol'], round(ivol(m, obst[ck]), 3))
            if HP:
                Xp = X + pos; tr = cKDTree(Xp)
                for n, p in HP:
                    dd, _ = tr.query(p, distance_upper_bound=5.0); v = float(dd.min())
                    if v < 1.0: out['soft'][n] = min(out['soft'].get(n, 9.9), round(v, 2))
            if s_ >= L: break
            s_ += max(0.9 * d, min_step) if d > need else min_step
    if out['at'] is not None:
        m = mvv(mv_, tuple(out['at'])); out['nearest'] = sorted(((k, round(dist(m, v), 3)) for k, v in hard.items()), key=lambda t: t[1])[:4]
    rec('path', name, 'min over the path (hard parts)', out['min'], None, need, f"at {out['at']}; nearest {out['nearest']}; steps {out['steps']}")
    for ck, r_ in out['contact'].items(): rec('path', name, f'{ck} (contact by design)', r_['min'], r_['ivol'], None, f"slides / seats face-on; vol must stay 0; at {r_['at']}")
    if out['soft']: print('path soft harness within 1.0 (held aside, not counted):', name, out['soft'], flush=True)
    return out
BASE = {k: v for k, v in ref.items() if k not in ('col_H1',)}; BASE['lift 5.3d top (camera unit in)'] = lift; BASE['C2s ring'] = P['c2s_ring']
for k in ('c8k_pY', 'c8k_mY', 'c8k_heads'): BASE[k] = P[k]
def obst_upto(step):
    o = dict(BASE)
    for k in fitted(step):
        if k not in SOFT: o[k] = P[k]
    return o
scr_sbp = comp([R1.screw(p, d, L) for p, d, L in S['sb_p']] + [R1.screw(p, d, L, M.NYLON) for p, d, L in S['ae_nylon']])
scr_lr = comp([R1.screw(p, d, L) for p, d, L in S['lr']])
R['paths'] = {}
o = obst_upto('rails'); o['rail screws'] = scr_lr
R['paths']['SB+Y'] = sweep('SB+Y (r3 path)', {k: P[k] for k in ('sb_pY', 'ae1_fpc', 'ae2_fpc', 'ae_cover')}, o, M.SBPY_PATH, contact=('col_C4_pY',))
o = obst_upto('SB+Y'); o['rail + SB+Y screws'] = comp([scr_lr, scr_sbp])
R['paths']['carrier'] = sweep('carrier (behind, +x 55 at +3)', {k: P[k] for k in STEP_PARTS['carrier']}, o, M.CARRIER_PATH, contact=('col_C4_mY', 'sb_pY'))
o = obst_upto('carrier'); o['screws so far'] = comp([scr_lr, scr_sbp] + [R1.screw(p, d, L) for p, d, L in S['sb_m']])
amp_cs = comp([M._screw_x(p, M.SCR12) for p, d, L in S['amp_cap']])
R['paths']['amp unit'] = sweep('amp unit (down 120)', dict(amp_base=P['amp_base'], amp_cap=P['amp_cap'], amp_board=P['amp_board'], amp_env=P['amp_env'], cap_screws=amp_cs), o, M.AMP_PATH, contact=('carrier',))
o = obst_upto('amp unit'); o['screws so far'] = comp([scr_lr, scr_sbp] + [R1.screw(p, d, L) for p, d, L in S['sb_m']] + [M._screw_x(p, M.SCR12) for g in ('amp_pad', 'amp_cap') for p, d, L in S[g]])
R['paths']['board + spider'] = sweep('board + spider (down 80)', dict(board=P['board'], spider=P['spider']), o, M.BOARD_PATH, contact=('carrier',))
R['paths'] = {k: {kk: vv for kk, vv in v.items()} for k, v in R['paths'].items()}

# ------------------------------------------------------------------ 10. lift moving solids at top of travel (as ci3_chk)
try:
    lp = os.path.join(CAD, 'lift', 'out', 'released', 'lift_module_CHECKED_5.3d_67581772.step'); md5 = hashlib.md5(open(lp, 'rb').read()).hexdigest()
    sol = []
    for o_ in cq.importers.importStep(lp).vals(): sol += o_.Solids()
    B = [q.BoundingBox() for q in sol]
    bar = [b for b in B if 590 < b.ylen < 650 and 30 < b.zlen < 50][0]; TS = bar.zmax
    kin = json.load(open(os.path.join(CAD, 'lift', 'out', 'kinematics.json')))['lift_joint']; top = kin['bar_top_z'][1]; over = kin['hard_stop_beyond_end']
    fixed_side = lambda b: b.xmin >= -30 and b.xmax <= 30 and 85 <= min(abs(b.ymin), abs(b.ymax)) and max(abs(b.ymin), abs(b.ymax)) <= 118 and b.zlen < 40
    mov = [q for q, b in zip(sol, B) if b.zmin >= TS - 260 and b.zmax <= TS + 120 and not fixed_side(b)]
    dz = top + over - TS; mc = comp(mov).translate(cq.Vector(0, 0, dz))
    d_new = dist(mc, comp([P[k] for k in INNER] + [crown]))
    R['top_of_travel'] = dict(md5=md5, shift=round(dz, 2), moving=len(mov), dist=round(d_new, 2))
    flag('lift moving solids at top of travel + overtravel >= 2 mm from every inner part and the crown', d_new >= 2.0, d_new)
except Exception as e:
    flag('top-of-travel check ran', False, repr(e))

# ------------------------------------------------------------------ 11. camera view volumes (vertex lower bound), new / changed parts
for k in ['carrier', 'sb_pY', 'amp_base', 'amp_cap', 'spider', 'sw_head', 'sw_body', 'sw_lead']:
    X = verts_of(P[k], 0.3)
    for w in ('top', 'rear'):
        m = float(K.view_clear(X, w, 'fixed').min()); rec('view', k, f'{w} camera view volume', m, None, 0.0, 'lower bound from vertices')

# ------------------------------------------------------------------ counts
R['screws'] = {g: len(v) for g, v in S.items()}; R['screw_len'] = {g: sorted({L for _, _, L in v}) for g, v in S.items()}

# ------------------------------------------------------------------ meshes for the local renderer
def tess(o, tol=0.1, ang=0.2):
    Ps, Ts, off = [], [], 0
    q = sh(o)
    for s_ in (q.Solids() if q.Solids() else [q]):
        v, t = s_.tessellate(tol, ang)
        if not t: continue
        Ps.append(np.array([p.toTuple() for p in v], float)); Ts.append(np.array(t, np.int64) + off); off += len(v)
    return np.concatenate(Ps), np.concatenate(Ts)
Tm = dict(crown=tess(crown, 0.05, 0.1), pcb=tess(pcb, 0.05, 0.1), comps=tess(comps_, 0.1, 0.3), C3a=tess(ref['col_C3a']), C3b=tess(ref['col_C3b']), bridge=tess(M.bridge()))
for k in INNER:
    if k not in ('board_env', 's2_keepout'): Tm[k] = tess(P[k])
Tm['lift_top'] = tess(lift, 0.2, 0.3); Tm['c2s_ring'] = tess(P['c2s_ring']); Tm['C4_mY'] = tess(ref['col_C4_mY']); Tm['C4_pY'] = tess(ref['col_C4_pY'])
pickle.dump(Tm, open(os.path.join(OUT, f'tess_{TAG}.pkl'), 'wb'))
R['rows'] = rows; R['fails'] = fails; R['seconds'] = round(time.time() - t0)
json.dump(R, open(os.path.join(OUT, f'check_{TAG}.json'), 'w'), indent=1, default=str)
print('FAILS', len(fails), [(f.get('a'), f.get('b'), f.get('dist')) for f in fails], R['seconds'], 's', flush=True)
