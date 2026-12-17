"""Exact OCC checks for crown_int r3 (second Mac; adapted from ci_chk.py, which is unchanged). usage: ci3_chk.py r3. Writes out/check_<TAG>.json / .log (stdout), out/tess_<TAG>.pkl, out/step_<TAG>/*.step"""
import os, sys, json, time, math, pickle, hashlib
import numpy as np
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
TAG = sys.argv[1] if len(sys.argv) > 1 else 'r3'
import importlib
M = importlib.import_module('ci_r3')
R2 = hasattr(M, 'c2s_half')
K, C5, A = M.K, M.C5, M.A
CAD = os.path.dirname(os.path.dirname(M.COLD)); OUT = os.path.join(HERE, 'out'); SD = os.path.join(OUT, 'step_' + TAG); os.makedirs(SD, exist_ok=True)
t0 = time.time()
sh = M.sh
def comp(lst): return cq.Compound.makeCompound([sh(o) for o in lst])
def dist(a, b):
    d = BRepExtrema_DistShapeShape(sh(a).wrapped, sh(b).wrapped); d.Perform(); return d.Value() if d.IsDone() else float('nan')
def ivol(a, b):
    try: return float(cq.Workplane('XY').add(sh(a)).intersect(cq.Workplane('XY').add(sh(b))).val().Volume())
    except Exception: return float('nan')
def mv(o, dz): return sh(o).translate(cq.Vector(0, 0, dz))
def bbl(s): b = sh(s).BoundingBox(); return [round(v, 2) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)]
R = dict(tag=TAG, time=time.strftime('%Y-%m-%d %H:%M:%S')); rows = []; fails = []
def rec(group, a, b, d, v=None, need=None, note=''):
    ok = None if need is None else bool(d >= need - 1e-6)
    if v is not None and v > 0.05 and 'by design' not in note: ok = False
    rows.append(dict(group=group, a=a, b=b, dist=round(d, 3), vol=None if v is None else round(v, 3), need=need, ok=ok, note=note))
    if ok is False: fails.append(rows[-1])
    print(f"{group:9s} {a:16s} {b:26s} dist {d:8.3f}" + (f" vol {v:9.3f}" if v is not None else '') + (f"  need {need} {'OK' if ok else 'FAIL'}" if need is not None else (' FAIL' if ok is False else '')) + ('  ' + note if note else ''), flush=True)
def flag(name, ok, info=''):
    print(f"check     {name:66s} {'OK' if ok else 'FAIL'}  {info}", flush=True)
    R.setdefault('flags', []).append(dict(name=name, ok=bool(ok), info=str(info)))
    if not ok: fails.append(dict(a=name, b=str(info)))

# ------------------------------------------------------------------ 0. crown
crown0 = A.load('col_crown'); crown = M.crown_new(); s = crown.val()
R['crown'] = dict(valid=bool(s.isValid()), solids=len(s.Solids()), vol=round(s.Volume(), 1), vol_col_ref=round(crown0.val().Volume(), 1), bbox=bbl(s))
flag('new crown valid, one solid', s.isValid() and len(s.Solids()) == 1, R['crown'])
cq.exporters.export(crown, os.path.join(SD, f'C2_crown_{TAG}.step'))
def inside(c, pt): return bool(sh(c).isInside(cq.Vector(*pt), 1e-4))
pr = [('core wall gone (inset 13, z 1265, +Y side)', (0.0, K.CHY - 13.0, 1265.0), False), ('shelf gone (inset 8, z 1276.5)', (0.0, K.CHY - 8.0, 1276.5), False),
      ('underside ring gone (inset 3, z 1252.7, +Y)', (0.0, K.CHY - 3.0, 1252.7), False), ('band skin kept (inset 0.5, z 1265)', (0.0, K.CHY - 0.5, 1265.0), True),
      ('wall kept above band (inset 1.25, z 1300)', (0.0, K.CHY - 1.25, 1300.0), True),
      ('S2 notch open mid-wall at the switch axis', (K.CX0 + 1.25, -55.0, 1310.0), False), ('S2 notch open at the crown bottom', (K.CX0 + 1.25, -55.0, 1254.0), False),
      ('wall solid beside the S2 notch (y -79)', (K.CX0 + 1.25, -79.0, 1310.0), True), ('wall solid above the S2 notch (z 1328)', (K.CX0 + 1.25, -55.0, 1328.0), True),
      ('r3: old S2 notch area closed (y -73, z 1310)', (K.CX0 + 1.25, -73.0, 1310.0), True), ('r3: old S2 notch area closed (y -37, z 1290)', (K.CX0 + 1.25, -37.0, 1290.0), True),
      ('r3: S2 notch open at y -42 (z 1290)', (K.CX0 + 1.25, -42.0, 1290.0), False),
      ('r3: e-stop y0 return wall (x -90, y 29.5, z 1340)', (-90.0, 29.5, 1340.0), True), ('r3: e-stop y1 return wall (x -90, y 115.25, z 1300)', (-90.0, 115.25, 1300.0), True),
      ('r3: e-stop x return wall above the bracket (x -55.75, y 70, z 1340)', (-55.75, 70.0, 1340.0), True), ('r3: e-stop x return wall (x -55.75, y 35, z 1300)', (-55.75, 35.0, 1300.0), True),
      ('r3: e-stop notch open (x -57.5, y 70, z 1350)', (-57.5, 70.0, 1350.0), False), ('r3: e-stop notch open (x -90, y 31.5, z 1300)', (-90.0, 31.5, 1300.0), False),
      ('r3: e-stop notch open (x -90, y 113.5, z 1300)', (-90.0, 113.5, 1300.0), False),
      ('new M5 hole open (45, 80)', (45.0, 80.0, K.CZ1 - 1.25), False), ('new M5 hole open (45, -80)', (45.0, -80.0, K.CZ1 - 1.25), False),
      ('roof solid beside the new hole', (45.0, 86.0, K.CZ1 - 1.25), True), ('handle hole still open (12, 80)', (12.0, 80.0, K.CZ1 - 1.25), False),
      ('mic port open', (33.0, 33.0, K.CZ1 - 1.25), False), ('old roof boss gone (26.6, 57.1, z 1353)', (26.63, 57.10, 1353.0), False),
      ('old cup wall boss gone (56, -143, 1297)', (56.0, -143.0, 1297.25), False), ('old S2 pad gone (x -114.6, y -55, z 1329)', (-114.6, -55.0, 1329.0), False),
      ('old holder boss gone (x -108, y -100.7, z 1313)', (-108.0, -100.7, 1313.0), False), ('old C2s tie boss gone (-20, 136, 1258)', (-20.0, 136.0, 1258.0), False),
      ('ANT1 pocket gone: wall solid at y 149.75 (x 80, z 1325)', (80.0, 149.75, 1325.0), True), ('grille slot open', (A.SPK['x'] + 3.0, -150.75, A.SPK['z']), False),
      ('left vent slot open', (A.SPK['x'] + 3.0, 150.75, A.SPK['z']), False)]
R['probes'] = []
for nm, pt, want in pr:
    got = inside(crown, pt); R['probes'].append(dict(name=nm, pt=pt, want=want, got=got))
    print(f"probe     {nm:60s} solid={got} want={want} {'OK' if got == want else 'FAIL'}", flush=True)
    if got != want: fails.append(dict(a='probe ' + nm, b=str(pt)))

# ------------------------------------------------------------------ parts
P, S = M.parts()
for k in ('screws_new', 'screws_amp', 'c8k_heads', 'screws_nylon'): P[k] = comp(P[k])
brd = sh(P['board']); sol = brd.Solids(); pcb = max(sol, key=lambda q: q.Volume()); comps_ = comp([q for q in sol if q is not pcb])
bb_ = brd.BoundingBox(); P['board_env'] = A.cyl_z(A.MIC['cx'], A.MIC['cy'], 50.3, bb_.zmin, bb_.zmax)
tube, Lr = M.usb_route(); P['usb_tube'] = tube; R['usb_route_len'] = round(Lr, 1); R['s2_lead_len'] = round(M.s2_lead()[1], 1)
P['s2_keepout'] = M.s2_keepout(); P['s2_spanner'] = M.s2_spanner(); P['c2s_ext'] = M.c2s_ext()
P['c2s_ring'] = comp([P['c2s_a'], P['c2s_b']])
R['estop_wall_reliefs'] = M.crown_new.relief
BED = sorted((340.0, 320.0, 340.0))
def overhang(q, down, tol=0.3):
    """area of faces pointing within 45 deg of the bed-down direction and not on the bed (mm2): supports needed there, unless they are bridges."""
    if down is None: return None
    dv = np.array(down, float); pts, tri = [], []
    v, t = q.tessellate(tol, 0.3); V = np.array([p.toTuple() for p in v]); T_ = np.array(t)
    a, b, c = V[T_[:, 0]], V[T_[:, 1]], V[T_[:, 2]]; n = np.cross(b - a, c - a); ar = 0.5 * np.linalg.norm(n, axis=1); n = n / np.maximum(2 * ar, 1e-12)[:, None]
    h = (V @ dv); hmax = h.max(); hc = ((a + b + c) / 3) @ dv
    m = (n @ dv > math.cos(math.radians(45))) & (hc < hmax - 0.2)
    return round(float(ar[m].sum()), 1)
for k in M.PRINTS:
    q = sh(P[k]); b = q.BoundingBox(); dims = sorted((b.xlen, b.ylen, b.zlen))
    R.setdefault('prints', {})[k] = dict(valid=bool(q.isValid()), solids=len(q.Solids()), vol_cm3=round(q.Volume() / 1e3, 2), bbox=bbl(q), fits_bed=all(d <= e for d, e in zip(dims, BED)),
                                         down=M.PRINT_DOWN.get(k), overhang_mm2=overhang(q, M.PRINT_DOWN.get(k)))
    flag(f'print {k}: valid, one solid, fits the H2S bed', q.isValid() and len(q.Solids()) == 1 and R['prints'][k]['fits_bed'], R['prints'][k])
    cq.exporters.export(cq.Workplane('XY').add(q), os.path.join(SD, k + '.step'))
for k in ('sw_head', 'sw_body', 'sw_nut', 'sw_lead'): cq.exporters.export(cq.Workplane('XY').add(sh(P[k])), os.path.join(SD, 'S2_' + k + '.step'))
ref = {k: A.load(k) for k in ('col_C2s_a', 'col_C2s_b', 'col_C2f', 'col_C2r', 'col_C2rw', 'col_C4_pY', 'col_C4_mY', 'col_C4w', 'col_H1', 'col_COAX', 'col_C3a', 'col_C3b')}
lift = cq.Shape.importBrep(os.path.join(A.REF, 'lift53d_top.brep'))
ref['col_C2s_a'] = P['c2s_a']; ref['col_C2s_b'] = P['c2s_b']
WRAP = comp([p.val() for _, p, _ in K._notch(K.wrap_parts())]); ref['wrap halves (C1)'] = WRAP
ref['col_C8a'] = A.load('col_C8a')
R['lift_ref_md5'] = json.load(open(os.path.join(A.REF, 'ref.json')))['lift']['md5']

INNER = ['cup', 'driver', 'amp_base', 'amp_cap', 'amp_board', 'amp_env', 'iso_env', 'screws_amp', 'tray', 'board_env', 'spider', 'gaskets', 'usb_plug', 'aux_plug',
         'sb_pY', 'sb_mY', 'sw_head', 'sw_body', 'sw_nut', 'sw_lead', 's2_keepout', 'lr_pY', 'lr_mY', 'strip_pY', 'strip_mY', 'ae1_fpc', 'ae2_fpc', 'ae_cover',
         'usb_tube', 'usb_joint', 'screws_new', 'screws_nylon', 'c8k_pY', 'c8k_mY', 'c8k_heads', 'spk_gasket', 'w51_joint', 'w60_joint', 'usb_hank',
         'spl_led', 'led_pY_lead', 'led_mY_lead', 'led_pY_flat']   # r3a: WAGO bundle deleted; SPL-LED + LED feed leads
CONTACT = {frozenset(p) for p in [('cup', 'driver'), ('cup', 'amp_base'), ('amp_base', 'amp_cap'), ('amp_base', 'amp_board'), ('amp_cap', 'amp_board'), ('amp_board', 'amp_env'),
           ('amp_base', 'amp_env'), ('amp_cap', 'amp_env'), ('screws_amp', 'amp_cap'), ('screws_amp', 'amp_base'), ('screws_amp', 'cup'), ('amp_cap', 'iso_env'), ('screws_amp', 'iso_env'),
           ('tray', 'board_env'), ('spider', 'board_env'), ('spider', 'tray'), ('gaskets', 'board_env'), ('gaskets', 'spider'), ('usb_plug', 'board_env'), ('aux_plug', 'board_env'),
           ('sb_pY', 'tray'), ('sb_mY', 'tray'), ('sw_head', 'sb_mY'), ('sw_body', 'sb_mY'), ('sw_nut', 'sb_mY'), ('sw_head', 'sw_body'), ('sw_body', 'sw_nut'),
           ('sw_lead', 'sw_body'), ('sw_lead', 'w51_joint'), ('s2_keepout', 'sw_body'), ('s2_keepout', 'sw_lead'),
           ('strip_pY', 'lr_pY'), ('strip_mY', 'lr_mY'), ('ae1_fpc', 'sb_pY'), ('ae2_fpc', 'sb_pY'), ('ae1_fpc', 'ae_cover'), ('ae2_fpc', 'ae_cover'), ('ae_cover', 'sb_pY'),
           ('usb_tube', 'usb_plug'), ('usb_tube', 'usb_joint'), ('usb_tube', 'board_env'),
           ('screws_new', 'cup'), ('screws_new', 'sb_mY'), ('screws_new', 'sb_pY'), ('screws_new', 'spider'), ('screws_new', 'tray'), ('screws_new', 'lr_pY'), ('screws_new', 'lr_mY'),
           ('screws_nylon', 'ae_cover'), ('screws_nylon', 'sb_pY'), ('screws_new', 'c8k_pY'), ('screws_new', 'c8k_mY'), ('c8k_heads', 'c8k_pY'), ('c8k_heads', 'c8k_mY'),
           ('spk_gasket', 'cup'), ('spk_gasket', 'driver'), ('w51_joint', 'sb_mY'), ('w60_joint', 'sb_mY'), ('usb_joint', 'sb_mY'), ('usb_hank', 'sb_mY'),
           ('spl_led', 'sb_mY'), ('usb_tube', 'usb_hank')]}   # r3a: SPL-LED tied up against the deck underside (0.1); R2ACR board leg ends at the hank
REF_CONTACT = {('cup', 'col_C4_mY'), ('sb_mY', 'col_C4_mY'), ('sb_pY', 'col_C4_pY'), ('lr_pY', 'col_C4_pY'), ('lr_mY', 'col_C4_mY'),
               ('screws_new', 'col_C4_mY'), ('screws_new', 'col_C4_pY'), ('screws_new', 'col_H1'), ('c8k_pY', 'col_C4_pY'), ('c8k_mY', 'col_C4_mY'), ('c8k_heads', 'col_C8a'),
               ('screws_new', 'col_C8a'), ('lr_pY', 'col_C2s_b'), ('lr_mY', 'col_C2s_a'), ('screws_new', 'col_C2s_a'), ('screws_new', 'col_C2s_b')}
NEED = dict(usb_tube=2.0, sw_lead=1.0, s2_keepout=1.0, led_pY_flat=0.4)   # r3a: pad leg, 3 wires flat in the 2.5 slot (0.45 each side, end zone)

# ------------------------------------------------------------------ 1. static: inner items vs references + lift; and inner pairs
for k in INNER:
    for rk, rs in list(ref.items()) + [('lift 5.3d top', lift)]:
        d = dist(P[k], rs)
        if d > 30.0 and not rk.startswith('lift'): continue
        if (k, rk) in REF_CONTACT:
            if k.startswith('lr_') and 'C2s' in rk:
                rec('fixed', k, rk, d, ivol(P[k], rs) if d < 1e-6 else 0.0, None, 'rail feet seated on the ring bosses (contact by design, vol must be 0)'); continue
            rec('fixed', k, rk, d, None, None, 'by design: seated on / screwed into C4 or into the ring nut (ref breps have no new holes)'); continue
        need = NEED.get(k, 0.25 if k.startswith('c8k') and rk == 'col_C8a' else 0.5)
        rec('fixed', k, rk, d, ivol(P[k], rs) if d < 1e-6 else None, need)
for i, a in enumerate(INNER):
    for b in INNER[i + 1:]:
        d = dist(P[a], P[b])
        if d > 20.0: continue
        c_ = frozenset((a, b)) in CONTACT
        if c_: rec('own', a, b, d, None if 'screws' in a + b else (ivol(P[a], P[b]) if d < 1e-6 else 0.0), None, 'touching pair (contact)' + (' by design' if any(t in a + b for t in ('screws', 'keepout', 'board_env', 'gaskets', 'sw_lead')) else ''))
        else: rec('own', a, b, d, ivol(P[a], P[b]) if d < 1e-6 else 0.0, max(NEED.get(a, 0.5), NEED.get(b, 0.5)))
rec('own', 'spider', 'board components', dist(P['spider'], comps_), ivol(P['spider'], comps_), 0.2, 'spider rests on the port face')
rec('own', 'ae_cover (clamp gap over the FPC)', 'sb_pY paddles', dist(P['ae_cover'], P['sb_pY']), None, None, 'by design: 0.2 = FPC thickness')

# ------------------------------------------------------------------ 1b. C2s ring vs the rest; rail keeper fingers in the nut slots (r2 checks, rails changed in r3)
for sg, rk in ((1, 'col_C2s_b'), (-1, 'col_C2s_a')):
    fing = sh(P['lr_pY' if sg > 0 else 'lr_mY']).intersect(sh(M.box((-300, 300), (-300, 300), (1200.0, K.CZ0 - 0.01))))
    rec('ring', f'rail {sg:+d} fingers', rk, dist(fing, ref[rk]), None, 0.5, 'keeper fingers inside the DIN 985 slots (0.5 all round)')
    rec('ring', rk, 'wrap halves (C1)', dist(ref[rk], ref['wrap halves (C1)']), ivol(ref[rk], ref['wrap halves (C1)']), 0.25, 'spigot / downstand 0.3 by design (as v41)')
    rec('ring', rk, 'lift 5.3d top', dist(ref[rk], lift), None, 0.5)

# ------------------------------------------------------------------ 2. crown vs everything, static and while lifted off (0..150): crown alone rises, all else fixed
fixed_all = {k: P[k] for k in INNER}
fixed_all['screws_new'] = comp([M.R1.screw(p, d, L) for g, lst in S.items() if g not in ('crown', 'c8k_pnl', 'ae_nylon') for p, d, L in lst])
fixed_all.update({rk: rs for rk, rs in ref.items() if rk not in ('col_H1', 'col_C2s_a', 'col_C2s_b')}); fixed_all['lift 5.3d top'] = lift
fixed_all['C2s ring'] = P['c2s_ring']
DZ = [0.0, 0.5, 1.0, 2.0, 3.0, 5.0, 8.0, 12.0, 20.0, 30.0, 45.0, 60.0, 80.0, 100.0, 125.0, 150.0]
lo = {}
for k, v in fixed_all.items():
    ds = [(dz, dist(mv(crown, dz), v)) for dz in DZ]; m = min(ds, key=lambda t: t[1]); lo[k] = dict(min=round(m[1], 3), at_dz=m[0], static=round(ds[0][1], 3))
    if k in ('col_C4_pY', 'col_C4_mY', 'gaskets', 'spk_gasket'): rec('liftoff', 'crown', k, m[1], None, None, 'by design: crown seated on the C4 tabs / foam rings compressed by the roof (contact at dz 0 only)' if m[0] == 0.0 else 'CONTACT AWAY FROM dz 0'); continue
    if k in ('col_C2f', 'col_C2r', 'col_C2rw'): rec('liftoff', 'crown', k, m[1], None, 0.399, f'camera shroud notch gaps 0.4 (v41 value, notches unchanged); min at dz {m[0]}'); continue
    if k.startswith('C2s'): rec('liftoff', 'crown', k, m[1], None, None, 'crown band rests on the widened C2s flange (contact by design); locating lip inside the band'); continue
    need = NEED.get(k, 0.5)
    rec('liftoff', 'crown', k, m[1], ivol(mv(crown, m[0]), v) if m[1] < 1e-6 else None, need, f'min over dz 0..150 at dz {m[0]}; static {ds[0][1]:.3f}' + ('  (< 1.5 moving)' if m[1] < 1.5 else ''))
R['liftoff'] = lo
for k in ('col_C3a', 'col_C3b'):
    flag(f'e-stop notch gap crown -> {k} is tight (0.5 <= static <= 1.25)', 0.5 - 1e-6 <= lo[k]['static'] <= 1.25, lo[k])
flag('S2 notch gap crown -> sb_mY tongue (0.5 <= static <= 0.75)', 0.5 - 1e-6 <= lo['sb_mY']['static'] <= 0.75, lo['sb_mY'])

# ------------------------------------------------------------------ 2b. speaker gasket, LED stops / feeds, antenna metal distances, tie slots
g = P['spk_gasket']; wall = crown.intersect(M.box((-60, 60), (-153, -149.0), (1276.6, 1350)))
rec('r2_5', 'spk_gasket (compressed 2.5)', 'crown -Y wall inner face', dist(g, wall), None, None, 'by design: 0 = gasket compressed 4.0 -> 2.5 by the wall')
rec('r2_5', 'cup lip pocket', 'crown -Y wall (static)', dist(P['cup'], crown), None, 0.5, 'lips 0.7 short of the wall')
for sg, k in ((1, 'strip_pY'), (-1, 'strip_mY')):
    yE = M.strip_end(sg); R.setdefault('strip_r3', {})[k] = dict(end_y=round(yE, 2), feed_xyz=M.feed_xyz(sg), cut_len=M.STRIP[sg], bbox=bbl(P[k]))
    stop_pt = (K.CX1 - 11.2, yE - 1.0 if sg > 0 else yE + 1.0, 1263.5)
    flag(f'rail {sg:+d} strip stop solid at {tuple(round(v, 2) for v in stop_pt)}', inside(P['lr_pY' if sg > 0 else 'lr_mY'], stop_pt), R['strip_r3'][k])
steel = comp([P['screws_new'], P['screws_amp'], P['c8k_heads'], P['sw_head'], P['sw_body'], P['sw_nut']])
for f in ('ae1_fpc', 'ae2_fpc'):
    for rk, o in (('lift 5.3d top (camera boards / brackets, all metal)', lift), ('C4w SMA bulkhead bracket', ref['col_C4w']), ('COAX (SMA adapters + leads)', ref['col_COAX']),
                  ('C4 +Y', ref['col_C4_pY']), ('steel screws + S2 metal', steel)):
        rec('rf15', f, rk, dist(P[f], o), None, 15.0, 'no metal within 15 of an FPC (cover screws are nylon)')
cb = sh(ref['col_C4w']).BoundingBox(); xs = cb.xmax
RT_ = dict(ae1_fpc=[(M.AE1['x'][0], M.ANT['wall']['y'][1] + 0.1, sum(M.AE1['z']) / 2), (55.0, 132.0, 1318.0), (xs, 128.0, 1290.0)],
           ae2_fpc=[(M.ANT['front']['x'][1] + 0.1, M.AE2['y'][0], sum(M.AE2['z']) / 2), (104.0, 96.0, 1312.0), (60.0, 118.0, 1312.0), (xs, 128.0, 1316.0)])
for f, pts in RT_.items():
    L = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    R.setdefault('fpc_lead', {})[f] = dict(route_mm=round(L, 1), waypoints=[[round(v, 1) for v in q] for q in pts])
    flag(f'{f} lead route to its C4w SMA bulkhead (waypoints) <= 130 (lead 150)', L <= 130.0, R['fpc_lead'][f])
R['led_lead_len'] = M.led_leads()[1]; R['tie_slots'] = M.TIE3; R['joints'] = {k: v for k, v in M.JOINTS3.items()}

# ------------------------------------------------------------------ 3. tool access (d4 x 60 blade from each screw head) with every inner part fitted, crown off
ALLOB = [k for k in INNER if k not in ('screws_new', 'screws_nylon', 'c8k_heads', 's2_keepout')]
obst = comp([P[k] for k in ALLOB] + [ref[k] for k in ('col_C2f', 'col_C2r', 'col_C2rw', 'col_C3a', 'col_C3b', 'col_C4w', 'col_COAX')] + [lift])
SPK_UNIT = ('cup', 'driver', 'amp_base', 'amp_cap', 'amp_board', 'amp_env', 'iso_env', 'screws_amp', 'spk_gasket')
for g_, lst in S.items():
    if g_ == 'crown': continue
    for i, (p, d, L) in enumerate(lst):
        tl = M.R1.tool(p, d, S=M.NYLON if g_ == 'ae_nylon' else M.M3); ob = obst; note = ''
        if g_ == 'c2s':
            ob = comp([P[k] for k in ALLOB if k not in SPK_UNIT] + [lift]); note = ' (before the speaker unit)'
        dd = dist(tl, ob)
        if dd < 0.3:
            hits = [k for k in ALLOB if dist(tl, P[k]) < 0.3] + (['lift'] if dist(tl, lift) < 0.3 else [])
            note += ' HITS ' + ','.join(hits)
        rec('tool', f'{g_} {i + 1}', 'd4 x 60 blade, all fitted' + note, dd, ivol(tl, ob) if dd < 1e-6 else 0.0, 0.3, f'head {tuple(round(v, 1) for v in p)} dir {d}')
sp = dist(P['s2_spanner'], P['sb_mY'])
rec('tool', 'S2 nut spanner 25 AF (BENCH: SB-Y + switch only)', 'sb_mY', sp, None, 0.15, 'spanner 3.6 thick on a 4.0 nut, 0.2 off the wall face; handle out along +y')

# ------------------------------------------------------------------ 4. lift moving solids at top of travel
try:
    lp = os.path.join(CAD, 'lift', 'out', 'released', 'lift_module_CHECKED_5.3d_67581772.step'); md5 = hashlib.md5(open(lp, 'rb').read()).hexdigest()
    sol = []
    for o in cq.importers.importStep(lp).vals(): sol += o.Solids()
    B = [q.BoundingBox() for q in sol]
    bar = [b for b in B if 590 < b.ylen < 650 and 30 < b.zlen < 50][0]; TS = bar.zmax
    kin = json.load(open(os.path.join(CAD, 'lift', 'out', 'kinematics.json')))['lift_joint']; top = kin['bar_top_z'][1]; over = kin['hard_stop_beyond_end']
    fixed_side = lambda b: b.xmin >= -30 and b.xmax <= 30 and 85 <= min(abs(b.ymin), abs(b.ymax)) and max(abs(b.ymin), abs(b.ymax)) <= 118 and b.zlen < 40
    mov = [q for q, b in zip(sol, B) if b.zmin >= TS - 260 and b.zmax <= TS + 120 and not fixed_side(b)]
    dz = top + over - TS; mc = comp(mov).translate(cq.Vector(0, 0, dz))
    d_new = dist(mc, comp([P[k] for k in INNER] + [crown]))
    R['top_of_travel'] = dict(md5=md5, shift=round(dz, 2), moving=len(mov), dist_to_inner_and_crown=round(d_new, 2))
    flag('lift moving solids at top of travel + overtravel >= 2 mm from every inner part and the crown', d_new >= 2.0, d_new)
    flag('frozen lift STEP md5 = 67581772...', md5.startswith('67581772'), md5)
except Exception as e:
    flag('top-of-travel check ran', False, repr(e))

# ------------------------------------------------------------------ 4b. r2: carriage_v2 sleeve + lift moving + arm over the full travel (mesh, column_v2 caches) vs C8k / heads / ring / rails
if True:
    try:
        sys.path.insert(0, M.COLD); import mesh as MS
        from scipy.spatial import cKDTree
        Mm = MS.mech(); L_ = K.L
        bars = [L_.Z_MIN - K.OVERTRAVEL_LO] + list(np.linspace(L_.Z_MIN, L_.Z_MAX, 9)) + [L_.Z_MAX + K.OVERTRAVEL_HI]
        Sl0 = MS.samples(*Mm['lift_moving'], 2.0); Sa0 = MS.samples(*Mm['arms'], 3.0)
        mvk = {k: MS.samples(*MS.tess(cq.Workplane('XY').add(sh(P[k])), 0.2, 0.3), 1.0) for k in ('c8k_pY', 'c8k_mY', 'c8k_heads', 'c2s_ring', 'lr_pY', 'lr_mY', 'sb_pY', 'sb_mY')}
        mres = {}
        for k, Sk in mvk.items():
            tr = cKDTree(Sk); m = (1e9, None)
            for bar in bars:
                for nm, Q in (('sleeve_v2', MS.samples(*MS.sleeve_v2(bar), 2.0)), ('lift_moving', Sl0 + [0, 0, bar - Mm['bar0']]), ('arms', Sa0 + [0, 0, bar - L_.Z_MIN])):
                    dd, _ = tr.query(Q, distance_upper_bound=60.0); v = float(dd.min())
                    if v < m[0]: m = (v, f'{nm} bar {bar:.0f}')
            mres[k] = m
            need = 25.0 if k == 'c8k_heads' else 0.5
            rec('moving', k, m[1] or '-', min(m[0], 60.0), None, need if k != 'c8k_heads' else None, 'mesh lower bound over the full travel' + ('; heads: REACH rule <= 4 or >= 25' if k == 'c8k_heads' else ''))
            if k == 'c8k_heads' and not (m[0] <= 4.0 or m[0] >= 25.0): fails.append(dict(a='c8k heads reach rule', b=m))
        R['moving_mesh'] = {k: [round(v[0], 2), v[1]] for k, v in mres.items()}
    except Exception as e:
        flag('moving mesh check ran', False, repr(e))

# ------------------------------------------------------------------ 5. camera view volumes ('fixed' tolerance) vs the new structure parts (vertex lower bound)
def verts(o, tol=0.3):
    q = sh(o); pts = []
    for s_ in (q.Solids() or [q]):
        v, t = s_.tessellate(tol, 0.3); pts += [p.toTuple() for p in v]
    return np.array(pts)
for k in ['c8k_pY', 'c8k_mY', 'c8k_heads', 'sb_pY', 'sb_mY', 'ae_cover', 'screws_nylon', 'lr_pY', 'lr_mY', 'strip_pY', 'strip_mY', 'sw_head', 'sw_body', 'sw_lead', 'spider', 'cup', 'usb_tube', 'usb_joint']:
    X = verts(P[k])
    for w in ('top', 'rear'):
        m = float(K.view_clear(X, w, 'fixed').min()); rec('view', k, f'{w} camera view volume (fixed tol + margin)', m, None, 0.0, 'lower-bound distance from part vertices')

# ------------------------------------------------------------------ 6. strip lengths (centre line of the strip, inset 11.4) and fastener counts
def path_len(sg, step=0.5):
    pts = K.rr(K.CX0, K.CX1, K.CHY, K.CRR, K.CRF, 11.4); L = 0.0
    for p, q in zip(pts, pts[1:] + pts[:1]):
        n = max(1, int(math.hypot(q[0] - p[0], q[1] - p[1]) / step))
        for i in range(n):
            a = (p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n); b = (p[0] + (q[0] - p[0]) * (i + 1) / n, p[1] + (q[1] - p[1]) * (i + 1) / n)
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            ok = (m[1] >= M.LR['ycut'] and not (m[0] < -60 and m[1] < M.LR['rear_py'])) if sg > 0 else (m[1] <= -M.LR['ycut'])
            if ok: L += math.hypot(b[0] - a[0], b[1] - a[1])
    return L
R['strip_path'] = {'+Y': round(path_len(1), 1), '-Y': round(path_len(-1), 1)}
R['strip_groups_50'] = {k: int(v // 50) for k, v in R['strip_path'].items()}
print('strip path lengths', R['strip_path'], 'groups of 50', R['strip_groups_50'], flush=True)
R['screws'] = {g: len(v) for g, v in S.items()}

# ------------------------------------------------------------------ meshes for the local renderer
def tess(o, tol=0.1, ang=0.2):
    Ps, Ts, off = [], [], 0
    q = sh(o)
    for s_ in (q.Solids() if q.Solids() else [q]):
        v, t = s_.tessellate(tol, ang)
        if not t: continue
        Ps.append(np.array([p.toTuple() for p in v], float)); Ts.append(np.array(t, np.int64) + off); off += len(v)
    return np.concatenate(Ps), np.concatenate(Ts)
Tm = dict(crown=tess(crown, 0.05, 0.1), pcb=tess(pcb, 0.05, 0.1), comps=tess(comps_, 0.1, 0.3), c2s_ext=tess(P['c2s_ext']), C3a=tess(ref['col_C3a']), C3b=tess(ref['col_C3b']))
for k in INNER:
    if k not in ('board_env', 's2_keepout'): Tm[k] = tess(P[k])
Tm['lift_top'] = tess(lift, 0.2, 0.3)
Tm['c2s_ring'] = tess(P['c2s_ring']); Tm['wrap'] = tess(ref['wrap halves (C1)'], 0.2, 0.3)
pickle.dump(Tm, open(os.path.join(OUT, f'tess_{TAG}.pkl'), 'wb'))
R['rows'] = rows; R['fails'] = fails; R['seconds'] = round(time.time() - t0)
json.dump(R, open(os.path.join(OUT, f'check_{TAG}.json'), 'w'), indent=1, default=str)
print('FAILS', len(fails), [(f.get('a'), f.get('b'), f.get('dist')) for f in fails], R['seconds'], 's', flush=True)
