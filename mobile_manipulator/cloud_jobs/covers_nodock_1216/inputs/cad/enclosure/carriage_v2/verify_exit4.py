"""2026-12-04 wrist cable exits (g2.WRIST_EXIT) -> out/verify_exit.json. Changed parts valid; exits / tongue / saddle sizes; both cable centre lines (wrist_exit.py)
against every cover part, the camera kit, the EC1 carrier, its board boxes and connector pull boxes, the lift (moving part, 1.2 mm samples), the arm base and the MD
decks. Cable surface distance = centre-line distance - d / 2 (exact BRepExtrema for solids; sampled for meshes)."""
import os, json, time, numpy as np, cadquery as cq
import g2 as G, sleeve2 as S, scene2 as SC, render2 as R2, carrier3 as C1, wrist_exit as WX
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from scipy.spatial import cKDTree
E = G.WRIST_EXIT; RC = E['d'] / 2; R = {}; T0 = time.time()
def tick(s): print('t %5.0f s  %s' % (time.time() - T0, s), flush=True)
def sh(a): return a.val().wrapped if hasattr(a, 'val') else a.wrapped
def dist(a, b):
    d = BRepExtrema_DistShapeShape(sh(a), sh(b)); d.Perform(); q = d.PointOnShape1(1); return round(d.Value(), 2), [round(q.X(), 1), round(q.Y(), 1), round(q.Z(), 1)]
def V(w):
    try: return round(sum(s.Volume() for s in w.solids().vals()), 2)
    except Exception: return 0.0
def dense(tri, step):
    pts = []
    for a, b, c in tri:
        n = int(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / step) + 1
        u, v = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, n + 1)); k = (u + v) <= 1.0; pts.append(a + u[k][:, None] * (b - a) + v[k][:, None] * (c - a))
    return np.vstack(pts)
PA = WX.paths(); W = {}
for k, v in PA.items():
    p = v['pts'][::2]; W[k] = cq.Workplane().add(cq.Wire.makePolygon([cq.Vector(*[float(c) for c in q]) for q in p], close=False))
R['cables'] = {k: dict(length_mm=v['length'], marks=v['marks'], min_bend_R=E['bend_R'], loop_R=E['loop_R']) for k, v in PA.items()}
# 1 changed parts
P = S.parts('B'); ch = {}
for nm, key, mat, w, ex in P:
    if nm[:2] in ('BL', 'BR', 'WL', 'WR'):
        s_ = w.val(); ch[nm.split()[0]] = dict(valid=s_.isValid(), solids=len(w.solids().vals()), volume_cm3=round(s_.Volume() / 1000, 2))
R['changed_parts'] = ch
bw = {n.split()[0]: w for n, k, m, w, e in P}
R['exit'] = dict(wall='band wing rear wall x %.0f..%.0f (outer face x %.0f, facing -x)' % (*E['wall_x'], E['wall_x'][0]), centre_L=[E['wall_x'][0], E['y'], E['zc']], centre_R=[E['wall_x'][0], -E['y'], E['zc']],
                 notch_width=2 * E['rn'], notch_top_radius=E['rn'], jacket_d=E['d'], radial_clearance=E['clr'], tongue_top_dz=E['z_seat'], tongue_play_each_side=E['tongue']['play'], edge_radius_tongue_and_saddle=E['tongue']['r'],
                 tongue_in_band_overlap_mm3=V(bw['WL'].intersect(bw['BL'])), saddle_tie_centre_from_exit_face=round(E['saddle']['tie_x'] - E['wall_x'][0], 1),
                 tie_slots='2 x %.1f x %.1f at +-%.1f, tunnel dz %.1f..%.1f (bridge %.1f thick)' % (*E['saddle']['slot'], E['saddle']['off'], *E['saddle']['tunnel_z'], E['z_seat'] - E['saddle']['tunnel_z'][1]))
tick('parts')
# 2 cables vs solids
car = C1.carrier(); kit = S.camera_kit(); B = [(n.split()[0], w) for n, k, m, w, e in P] + [('KIT_' + k, w) for k, w in kit.items()] + [('EC1_carrier', car)]
B += [('standoff_%d' % i, w) for i, w in enumerate(C1.standoffs())] + [('BOX ' + k, S.box(*b)) for k, b in C1.proxies().items()]
yc = C1.TB['yb'] - 1.6; tx, tz = C1.TB['x0'], C1.TB['dz0']; yp = C1.BP['y'][1] + C1.RP['so'] + 1.6
CZ = {'TB J1 XT60 plug 28 + pull 15': (tx + 4.95, tx + 13.05, yc - 43.0, yc, tz - 37.55, tz - 21.65), 'TB J10 XT60 plug 28 + pull 15': (tx + 47.95, tx + 56.05, yc - 43.0, yc, tz - 37.55, tz - 21.65),
      'TB J2 XH-4 20 + pull 15': (tx + 1.05, tx + 13.45, yc - 35.0, yc, tz - 15.65, tz - 9.9), 'TB J3 XH-4 20 + pull 15': (tx + 3.55, tx + 15.95, yc - 35.0, yc, tz - 46.05, tz - 40.3),
      'TB J4 XT30 boot to dz -20 + pull 15 (up)': (tx + 18.0, tx + 33.5, yc - 14.4, yc, tz, -5.0), 'TB J5 XT30 boot to dz -20 + pull 15 (up)': (tx + 50.0, tx + 65.5, yc - 14.4, yc, tz, -5.0),
      'TB J6 / J7 MKDS wire entry from below, 25 mm': (tx + 20.9, tx + 47.6, yc - 18.0, yc, tz - 56.0 - 25.0, tz - 54.3),
      'injector IN 1-3 USB-A plugs 40 + pull 15 (+x)': (298.0, 353.0, 13.5, 65.5, -109.2, -100.2), 'injector OUT1 USB-A plug 40 + pull 15 (-x)': (181.0, 236.0, 13.5, 29.5, -109.2, -100.2),
      'Pi USB-A plugs 40 + pull 15 (+x)': (258.0, 313.0, -68.2, -35.8, -108.1, -94.5), 'Pi RJ45 plug 60 + pull 15 (+x)': (258.0, 333.0, -88.5, -71.5, -111.0, -96.0),
      'plate XH J1 / J3 mated 9.8 + wire bend 15 (whole parts face)': (C1.RP['x'][0], C1.RP['x'][1], yp, yp + 24.8, C1.RP['dz'][0], C1.RP['dz'][1]), 'plate J2 screw terminal wire exit 15 (+x)': (248.0, 263.0, yp, yp + 13.8, -74.0, -62.0)}
B += [('ZONE ' + k, S.box(*b)) for k, b in CZ.items()]
for s_ in (1, -1):   # H0 lead proxy: sleeved riser on the collar axis (owner electrical; only the straight part under the collar is known)
    B.append(('H0 riser proxy %s (d 8.65, dz -8..10)' % ('L' if s_ > 0 else 'R'), S.cyl(251.0 + G.ARM_MODULE['collar']['off_x'], s_ * 50.0, 4.33, -8.0, 10.0)))
cab = {}
for k in ('L', 'R'):
    rows = {}; wb = W[k].val().BoundingBox()
    for nm, w in B:
        b = w.val().BoundingBox()
        if b.xmin > wb.xmax + 12 or b.xmax < wb.xmin - 12 or b.ymin > wb.ymax + 12 or b.ymax < wb.ymin - 12 or b.zmin > wb.zmax + 12 or b.zmax < wb.zmin - 12: continue
        d, q = dist(W[k], w)
        if d - RC < 8.0: rows[nm] = [round(d - RC, 2), q]
    cab[k] = dict(sorted(rows.items(), key=lambda kv: kv[1][0])); tick('cable %s vs %d solids' % (k, len(B)))
R['cable_surface_to_solids_under_8'] = cab
R['cable_L_to_cable_R'] = round(dist(W['L'], W['R'])[0] - 2 * RC, 2)
# 3 meshes: lift (moving part), arm base, MD decks
LP, LT, LMOV, LBAR = SC.lift(); Q = LP - [0, 0, LBAR]; mov = Q[LT[LMOV]]
z = np.load(os.path.join(G.HERE, 'cache', 'arm_b_base.npz')); arm = SC.samples(z['P'].astype(float), z['T'].astype(np.int64), 1.5)
md = [dense(Pm[Tm], 1.0) for Pm, Tm in R2._module_md()]; md = np.vstack(md) if md else np.zeros((0, 3))
msh = {}
for k, v in PA.items():
    p = v['pts']; lo, hi = p.min(0) - 12, p.max(0) + 12; m = np.all(mov.max(1) >= lo, 1) & np.all(mov.min(1) <= hi, 1); lp = dense(mov[m], 1.2); tr = cKDTree(p); row = {}
    for nm, pts in (('lift (moving part)', lp), ('arm base (arm_b_base cache)', arm), ('MD module decks', md)):
        if not len(pts): row[nm] = 'not loaded'; continue
        d, i = tr.query(pts); j = int(d.argmin()); row[nm] = dict(min_surface_distance=round(float(d[j]) - RC, 2), at_body=[round(float(c), 1) for c in pts[j]], at_cable=[round(float(c), 1) for c in p[i[j]]], points_under_0p5=int((d - RC < 0.5).sum()), points_under_1p5=int((d - RC < 1.5).sum()))
    msh[k] = row
R['cable_surface_to_meshes'] = msh; tick('meshes')
# 4 new wing features vs the lift and the arm base
add, cut = S.wrist_exit_adds(1); ap, at = SC.tess(add.cut(cut), 0.05, 0.2); asmp = dense(ap[at], 0.8); tr = cKDTree(asmp); lo, hi = asmp.min(0) - 10, asmp.max(0) + 10
m = np.all(mov.max(1) >= lo, 1) & np.all(mov.min(1) <= hi, 1); lp = dense(mov[m], 1.0) if m.any() else np.zeros((0, 3)); nf = {}
for nm, pts in (('lift (moving part)', lp), ('arm base', arm), ('MD module decks', md)):
    if not len(pts): nf[nm] = 'none within 10'; continue
    d, i = tr.query(pts); j = int(d.argmin()); nf[nm] = dict(min=round(float(d[j]), 2), at=[round(float(c), 1) for c in pts[j]])
R['tongue_and_saddle_L'] = dict(volume_cm3=round(V(add.cut(cut)) / 1000, 2), bbox=[round(float(c), 1) for c in np.r_[asmp.min(0), asmp.max(0)]], to=nf, mirrored='R side is the mirror; lift is symmetric here to the sampling (see cable R rows)')
json.dump(R, open(os.path.join(G.HERE, 'out', 'verify_exit4_part.json'), 'w'), indent=1, default=float)
# 5 lift INSIDE the covers (volume test; mesh distances read a pass-through as 0.0 contact): lift points more than 0.3 mm inside each +y cover part, and the seat envelope overlap
x0, x1, y0, y1, z0, z1 = G.SEAT_RELIEF['box']; sb = S.box(x0, x1, y0, y1, z0, z1)
R['seat_envelope'] = dict(box=G.SEAT_RELIEF['box'], relief_gap=G.SEAT_RELIEF['gap'], overlap_mm3={nm: V(bw[nm].intersect(sb)) for nm in ('BL', 'WL', 'KL')}, distance={nm: dist(bw[nm], sb)[0] for nm in ('BL', 'WL')},
                         plate_end_proud_of_band_outer_face=round(G.X_WING - x0, 2), window_in_band_rear_wall=[round(y1 + G.SEAT_RELIEF['gap'] - (G.CU['hy'] + G.R_CONC), 1), round(z1 + G.SEAT_RELIEF['gap'] - G.ZSEAM, 1)])
tick('seat envelope')
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt
from OCP.TopAbs import TopAbs_IN
pen = {}
for nm in ('BL', 'WL', 'KL'):   # +y parts (the -y parts are mirrors); 3 mm lift samples, at most 2000 classified per part (the classifier costs ~25 ms a point on the band)
    w = bw[nm]; b = w.val().BoundingBox(); lo, hi = np.array([b.xmin, b.ymin, b.zmin]), np.array([b.xmax, b.ymax, b.zmax])
    m = np.all(mov.max(1) >= lo, 1) & np.all(mov.min(1) <= hi, 1); lp = dense(mov[m], 3.0); lp = lp[np.all((lp >= lo) & (lp <= hi), 1)]
    pp, pt = SC.tess(w, 0.3, 0.3); sp = dense(pp[pt], 1.5); d, _ = cKDTree(sp).query(lp); cand = lp[d < 3.0]
    if len(cand) > 2000: cand = cand[:: len(cand) // 2000 + 1]
    ins = []; c = BRepClass3d_SolidClassifier(sh(w)); t1 = time.time()   # ONE classifier per part (building it per point took ~0.3 s a point on the band)
    for n_, q in enumerate(cand):
        c.Perform(gp_Pnt(*[float(v) for v in q]), 1e-6)
        if c.State() == TopAbs_IN: ins.append(q)
        if n_ == 50: print('   ', nm, 'classifier s/point', round((time.time() - t1) / 51, 4), 'points', len(cand), flush=True)
    ins = np.array(ins); deep = ins
    if len(ins): dd, _ = cKDTree(sp).query(ins); deep = ins[dd > 0.3]
    pen[nm] = dict(lift_points_tested=len(cand), inside=len(ins), inside_deeper_than_0p3=len(deep), bbox_of_deep=([[round(float(v), 1) for v in deep.min(0)], [round(float(v), 1) for v in deep.max(0)]] if len(deep) else None))
    tick('penetration ' + nm)
R['lift_inside_covers'] = pen
json.dump(R, open(os.path.join(G.HERE, 'out', 'verify_exit4.json'), 'w'), indent=1, default=float)
worst = min([min([v[0] for v in cab[k].values()] or [99]) for k in cab] + [msh[k][n]['min_surface_distance'] for k in msh for n in msh[k] if isinstance(msh[k][n], dict)])
print('LIFT INSIDE COVERS', {k: v['inside_deeper_than_0p3'] for k, v in pen.items()}, 'seat overlap', R['seat_envelope']['overlap_mm3'])
print('EXIT parts valid', all(v['valid'] for v in ch.values()), 'tongue/band overlap', R['exit']['tongue_in_band_overlap_mm3'], 'cable lengths', {k: v['length'] for k, v in PA.items()}, 'smallest cable clearance', worst)
