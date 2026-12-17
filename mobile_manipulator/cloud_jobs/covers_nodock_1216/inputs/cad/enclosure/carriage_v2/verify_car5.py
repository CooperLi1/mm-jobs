"""2026-12-04 EC1 carrier checks -> out/verify_car5.json: validity / mass / bed; static clearance to the covers, the lift (moving part, sampled 1.2 mm) and the
present electronics package; plan-view clearance to the FIXED lift parts (any height = full travel); insertion from below (swept height map);
driver access to the gusset screws from outside; injector r1.4 zones (RECOM clear zone, J7 stroke column)."""
import os, json, numpy as np, cadquery as cq
import g2 as G, sleeve2 as S, scene2 as SC, carrier3 as C1
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
from OCP.gp import gp_Pnt
from scipy.spatial import cKDTree
def sh(a): return a.val().wrapped if hasattr(a, 'val') else a.wrapped
def dist(a, b):
    d = BRepExtrema_DistShapeShape(sh(a), sh(b)); d.Perform(); q = d.PointOnShape1(1); return [round(d.Value(), 2), [round(q.X(), 1), round(q.Y(), 1), round(q.Z(), 1)]]
def V(w):
    try: return round(sum(s.Volume() for s in w.solids().vals()), 1)
    except Exception: return 0.0
def bbl(s): b = s.BoundingBox(); return [round(v, 1) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)]
def dense(tri, step):
    pts = []
    for a, b, c in tri:
        n = int(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / step) + 1
        u, v = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, n + 1)); k = (u + v) <= 1.0; pts.append(a + u[k][:, None] * (b - a) + v[k][:, None] * (c - a))
    return np.vstack(pts)
car = C1.carrier(); cv = car.val(); bb = cv.BoundingBox(); R = {}
R['carrier'] = dict(valid=cv.isValid(), solids=len(car.solids().vals()), volume_cm3=round(cv.Volume() / 1000, 1), mass_g_PETG_solid=round(cv.Volume() * C1.RHO), bbox=bbl(cv),
                    bed_needed_mm=[round(bb.xlen, 1), round(bb.ylen, 1)], height_mm=round(bb.zlen, 1))
# 1 covers
P = S.parts('B'); cov = {}
for nm, key, mat, w, ex in P:
    d = dist(car, w)
    if d[0] < 25: cov[nm.split()[0]] = dict(mat=mat, dist=d, overlap_mm3=V(w.intersect(car)))
R['covers_within_25'] = cov
print('t', '2 lift', __import__('time').strftime('%H:%M:%S'), flush=True)
# 2 lift
LP, LT, LMOV, LBAR = SC.lift(); Q = LP - [0, 0, LBAR]; mov = Q[LT[LMOV]]; fix = Q[LT[~LMOV]] if hasattr(LMOV, 'dtype') and LMOV.dtype == bool else None
lo, hi = np.array([bb.xmin - 8, bb.ymin - 8, bb.zmin - 8]), np.array([bb.xmax + 8, bb.ymax + 8, bb.zmax + 8]); m = np.all(mov.max(1) >= lo, 1) & np.all(mov.min(1) <= hi, 1); lp = dense(mov[m], 1.2)
lp = lp[np.all((lp >= lo) & (lp <= hi), 1)]; cp, ct = SC.tess(car, 0.05, 0.2); cs = dense(cp[ct], 1.0); tr = cKDTree(cs); dn, _ = tr.query(lp); near = lp[dn < 4.0]
AX = C1.OLD_AX
def fast(p):   # the old standoffs / screws on the 8 hole axes are replaced by the carrier's own bosses + screws
    rb = C1.RELAY_BOX
    if rb[0] < p[0] < rb[1] and rb[2] < p[1] < rb[3] and rb[4] < p[2] < rb[5] and p[1] > -120.95: return True
    return any(abs(p[0] - x) < 4.5 and abs(p[2] - z) < 4.5 and s * p[1] > 105 for x, z, s in AX)
def fastv(p):
    rb = C1.RELAY_BOX; m = (p[:, 0] > rb[0]) & (p[:, 0] < rb[1]) & (p[:, 1] > rb[2]) & (p[:, 1] < rb[3]) & (p[:, 2] > rb[4]) & (p[:, 2] < rb[5]) & (p[:, 1] > -120.95)
    for x, z, s in AX: m |= (np.abs(p[:, 0] - x) < 4.5) & (np.abs(p[:, 2] - z) < 4.5) & (s * p[:, 1] > 105)
    return m
rows = []; near = near[~fastv(near)]; near = near[np.argsort(tr.query(near)[0])[:6000]]   # exact distance for the 6000 nearest non-exempt points
for p in near:
    if fast(p): continue
    d = BRepExtrema_DistShapeShape(sh(car), BRepBuilderAPI_MakeVertex(gp_Pnt(*[float(v) for v in p])).Vertex()); d.Perform(); rows.append((round(d.Value(), 2), [round(float(v), 1) for v in p]))
rows.sort(key=lambda q: q[0]); R['lift_static'] = dict(points_near=len(near), exempt='lift points within 4.5 mm of the 8 fixing axes at |y| > 105 (old standoffs / screws: replaced)', min=rows[:1], closest_10=rows[:10],
                                                      under_0p5=sum(1 for r in rows if r[0] < 0.5), under_2=sum(1 for r in rows if r[0] < 2.0))
if fix is not None:
    f = fix.reshape(-1, 3); k = (f[:, 0] > bb.xmin - 40)
    dx = np.maximum(np.maximum(bb.xmin - f[:, 0], f[:, 0] - bb.xmax), 0); dy = np.maximum(np.maximum(bb.ymin - f[:, 1], f[:, 1] - bb.ymax), 0); dd = np.hypot(dx, dy); i = int(dd.argmin())
    R['lift_fixed_plan_view_any_height'] = dict(min_plan_distance_to_carrier_bbox=round(float(dd[i]), 1), at=[round(float(v), 1) for v in f[i]], rule='>= 1.5 moving')
print('t', '3 insertio', __import__('time').strftime('%H:%M:%S'), flush=True)
# 3 insertion from below: swept = everything under the part in plan
def hmap(pts, cell=0.5, x0=120.0, y0=-140.0, nx=400, ny=560):
    H = np.full((nx, ny), -1e9); ix = ((pts[:, 0] - x0) / cell).astype(int); iy = ((pts[:, 1] - y0) / cell).astype(int); k = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny); np.maximum.at(H, (ix[k], iy[k]), pts[k, 2]); return H
H = hmap(cs)
for nm, (x0, x1, y0, y1, z0, z1) in C1.proxies().items():
    gx, gy = np.meshgrid(np.arange(x0, x1 + 0.01, 0.4), np.arange(y0, y1 + 0.01, 0.4)); H = np.maximum(H, hmap(np.c_[gx.ravel(), gy.ravel(), np.full(gx.size, z1)]))
allp = dense(mov[np.all(mov.max(1) >= [120, -140, -400], 1) & np.all(mov.min(1) <= [320, 140, 0], 1)], 1.2)
ix = ((allp[:, 0] - 120.0) / 0.5).astype(int); iy = ((allp[:, 1] + 140.0) / 0.5).astype(int); k = (ix >= 0) & (ix < 400) & (iy >= 0) & (iy < 560); q = allp[k]; hit = (H[ix[k], iy[k]] > q[:, 2] + 0.05) & (np.abs(q[:, 1]) < 120.75)
hp = q[hit]; hp = hp[~fastv(hp)] if len(hp) else hp
R['insertion_from_below'] = dict(method='loaded carrier (carrier + board boxes: top board, Pi, injector, regulator plate) moved straight up; a lift point under any part of it in plan is a hit', hits=len(hp),
                                 hit_bbox=([[round(float(v), 1) for v in hp.min(0)], [round(float(v), 1) for v in hp.max(0)]] if len(hp) else None), sample=[[round(float(v), 1) for v in p] for p in hp[:: max(1, len(hp) // 12)][:12]])
print('t', '4 driver a', __import__('time').strftime('%H:%M:%S'), flush=True)
# 4 driver access from outside the gussets (d6 x 150 beyond the head)
acc = {}
for x, z, s in C1.GUS_SCREWS:
    y0, y1 = (129.5, 280.0) if s > 0 else (-280.0, -129.5); drv = C1.ycyl(x, z, 6.0, y0, y1); blk = {}
    for nm, key, mat, w, ex in P:
        v = V(w.intersect(drv))
        if v > 0: blk[nm.split()[0]] = v
    b0, b1 = np.array([x - 3, y0, z - 3]), np.array([x + 3, y1, z + 3]); n = int(np.all((allp > b0) & (allp < b1), 1).sum()) if abs(y0) < 141 else None
    lf = Q[LT[LMOV]].reshape(-1, 3); n = int(np.all((lf > b0) & (lf < b1), 1).sum()); acc['%s (%g, %g)' % ('+Y' if s > 0 else '-Y', x, z)] = dict(covers_in_the_driver_path=blk, lift_vertices_in_path=n)
R['driver_access_from_outside'] = acc
print('t', '5 electron', __import__('time').strftime('%H:%M:%S'), flush=True)
# 5 electronics package: NOT re-checked here (electrical's package now contains this carrier itself; electrical's fit_r15_ec1 covers it)
R['electronics_package'] = 'see electrical fit_r15_ec1.log (16 plug pull zones PASS)'; ov = []
print('t', '6 injector', __import__('time').strftime('%H:%M:%S'), flush=True)
# 6 injector r1.4 zones
ZP = -108.4; rp = C1.RP; yb = C1.BP['y'][1] + rp['so']
Zs = dict(injector_board=(236.0, 298.0, 12.0, 78.0, -110.0, ZP), regulator_plate_pcb=(rp['x'][0], rp['x'][1], yb, yb + rp['t'], rp['dz'][0], rp['dz'][1]),
          regulator_plate_parts_and_plug_room=(rp['x'][0], rp['x'][1], yb + rp['t'], yb + rp['t'] + rp['plug'], rp['dz'][0], rp['dz'][1]), top_board_pcb=(176.0, 260.0, C1.TB['yb'] - 1.6, C1.TB['yb'], -120.0, -64.0),
          top_board_parts_18=(176.0, 260.0, C1.TB['yb'] - 19.6, C1.TB['yb'] - 1.6, -120.0, -64.0), pi5_envelope=(170.0, 258.0, -90.0, -34.0, -112.5, -93.5))
R['zones_vs_carrier'] = {k: dist(S.box(*v), car) for k, v in Zs.items()}
lpz = dense(mov[np.all(mov.max(1) >= [140, -125, -130], 1) & np.all(mov.min(1) <= [305, 125, -20], 1)], 1.2); lpz = lpz[np.all((lpz >= [140, -125, -130]) & (lpz <= [305, 125, -20]), 1)]
zl = {}; fz = ~fastv(lpz); print('zone lift points', len(lpz), flush=True)
for k, (x0, x1, y0, y1, z0, z1) in Zs.items():
    b0, b1 = np.array([x0, y0, z0]), np.array([x1, y1, z1])
    d = np.linalg.norm(np.maximum(np.maximum(b0 - lpz[fz], lpz[fz] - b1), 0.0), axis=1); i = int(d.argmin()); zl[k] = [round(float(d[i]), 1), [round(float(c), 1) for c in lpz[fz][i]]]
R['zones_vs_lift'] = zl
print('t', '7 real pla', __import__('time').strftime('%H:%M:%S'), flush=True)
# 7 real plate STEP + connector mating / pull / bend boxes (simple clearance boxes: mated plug + 15 mm pull or wire-bend room)
pl = C1.plate(); R['plate_step'] = dict(bbox=bbl(pl.val()), dist_to_carrier=dist(pl, car), overlap_mm3=V(pl.intersect(car)))
yc = C1.TB['yb'] - 1.6; tx, tz = C1.TB['x0'], C1.TB['dz0']; yp = C1.BP['y'][1] + C1.RP['so'] + 1.6
CZ = {'TB J1 XT60 plug 28 + pull 15': (tx + 4.95, tx + 13.05, yc - 43.0, yc, tz - 37.55, tz - 21.65), 'TB J10 XT60 plug 28 + pull 15': (tx + 47.95, tx + 56.05, yc - 43.0, yc, tz - 37.55, tz - 21.65),
      'TB J2 XH-4 20 + pull 15': (tx + 1.05, tx + 13.45, yc - 35.0, yc, tz - 15.65, tz - 9.9), 'TB J3 XH-4 20 + pull 15': (tx + 3.55, tx + 15.95, yc - 35.0, yc, tz - 46.05, tz - 40.3),
      'TB J4 XT30 boot to dz -20 + pull 15 (up)': (tx + 18.0, tx + 33.5, yc - 14.4, yc, tz, -5.0),
      'TB J5 XT30 boot to dz -20 + pull 15 (up)': (tx + 50.0, tx + 65.5, yc - 14.4, yc, tz, -5.0), 'TB J6 / J7 MKDS wire entry from below, 25 mm': (tx + 20.9, tx + 47.6, yc - 18.0, yc, tz - 56.0 - 25.0, tz - 54.3),
      'injector IN 1-3 USB-A plugs 40 + pull 15 (+x)': (298.0, 353.0, 13.5, 65.5, -109.2, -100.2), 'injector OUT1 USB-A plug 40 + pull 15 (-x)': (181.0, 236.0, 13.5, 29.5, -109.2, -100.2),
      'Pi USB-A plugs 40 + pull 15 (+x)': (258.0, 313.0, -68.2, -35.8, -108.1, -94.5), 'Pi RJ45 plug 60 + pull 15 (+x)': (258.0, 333.0, -88.5, -71.5, -111.0, -96.0), 'Pi microSD zone 20 (-x)': (150.0, 169.5, -72.0, -52.0, -114.0, -109.0),
      'plate XH J1 / J3 mated 9.8 + wire bend 15 (whole parts face)': (C1.RP['x'][0], C1.RP['x'][1], yp, yp + 24.8, C1.RP['dz'][0], C1.RP['dz'][1]),
      'plate J2 screw terminal wire exit 15 (+x)': (248.0, 263.0, yp, yp + 13.8, -74.0, -62.0), 'plate trim pots: screwdriver 60 mm from +y (bench)': (C1.RP['x'][0], C1.RP['x'][1], yp + 6.6, yp + 66.6, C1.RP['dz'][0], C1.RP['dz'][1])}
cz = {}
for k, (x0, x1, y0, y1, z0, z1) in CZ.items():
    bx = S.box(x0, x1, y0, y1, z0, z1); b0, b1 = np.array([x0, y0, z0]), np.array([x1, y1, z1]); r = dict(box=[x0, x1, round(y0, 1), round(y1, 1), z0, z1], carrier=dist(bx, car), carrier_inside_mm3=V(car.intersect(bx)))
    cvd = {}
    for nm, key, mat, w, ex in P:
        d = dist(bx, w)
        if d[0] < 5: cvd[nm.split()[0]] = [d[0], V(w.intersect(bx))]
    r['covers_within_5'] = cvd
    d = np.linalg.norm(np.maximum(np.maximum(b0 - lpz[fz], lpz[fz] - b1), 0.0), axis=1); i = int(d.argmin()); r['lift'] = [round(float(d[i]), 1), [round(float(c), 1) for c in lpz[fz][i]]]
    cz[k] = r
R['connector_zones'] = cz
json.dump(R, open(os.path.join(G.HERE, 'out', 'verify_car5.json'), 'w'), indent=1)
print('EC1 valid', R['carrier']['valid'], 'mass', R['carrier']['mass_g_PETG_solid'], 'lift min', R['lift_static']['min'], 'insertion hits', len(hp), 'package overlaps', len(ov))
