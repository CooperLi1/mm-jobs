"""2026-12-04 r7: injector board r1.4 PLACED check (electrical's robot-frame positions): RECOM body + its 10 mm clear zone, J7 (JST B2B-XH-A vertical) plug
stroke + wire bend column, C7 free height, against the carriage covers, the lift (mesh sampled 1.5 mm) and the present electronics package. -> out/verify_ib2.json
JST XH catalogue (electrical/datasheets/jst/jst_XH.pdf md5 1217f6f3): top entry header 7 high, assembled height 9.8, depth 5.75."""
import os, json, numpy as np, cadquery as cq
import g2 as G, sleeve2 as S, scene2 as SC
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
def sh(a): return a.val().wrapped if hasattr(a, 'val') else a.wrapped
def dist(a, b):
    d = BRepExtrema_DistShapeShape(sh(a), sh(b)); d.Perform(); q = d.PointOnShape2(1); return [round(d.Value(), 2), [round(q.X(), 1), round(q.Y(), 1), round(q.Z(), 1)]]
def V(w):
    try: return round(sum(s.Volume() for s in w.solids().vals()), 1)
    except Exception: return 0.0
def bb(s): b = s.BoundingBox(); return [round(v, 1) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)]
ZP = -108.4                                                                    # PCB top
Z = dict(board=(236.0, 298.0, 12.0, 98.0, -110.0, ZP), recom_body=(249.9, 282.1, 84.0, 93.1, ZP, -93.4), recom_clear_zone=(249.9, 282.1, 84.0, 93.1, -93.4, -83.4),
         J7_header=(240.55, 247.95, 90.62, 96.38, ZP, ZP + 7.0), J7_mated_plug=(240.55, 247.95, 90.62, 96.38, ZP + 7.0, ZP + 9.8),
         J7_unplug_stroke_and_wire_bend=(240.55, 247.95, 90.62, 96.38, ZP + 9.8, ZP + 16.8), J7_column_to_dz_m40=(240.55, 247.95, 90.62, 96.38, ZP + 16.8, -40.0),
         C7_column_to_dz_m40=(238.0, 249.5, 78.5, 86.5, ZP, -40.0), new_strip=(236.0, 298.0, 78.0, 98.0, -110.0, -83.4))
P = S.parts('B'); LP, LT, LMOV, LBAR = SC.lift(); Q = LP - [0, 0, LBAR]; tri = Q[LT[LMOV]]
lo, hi = np.array([200.0, 40.0, -130.0]), np.array([330.0, 140.0, -30.0]); m = np.all(tri.max(1) >= lo, 1) & np.all(tri.min(1) <= hi, 1); pts = []
for a, b, c in tri[m]:
    n = int(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / 1.5) + 1
    u, v = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, n + 1)); k = (u + v) <= 1.0; pts.append(a + u[k][:, None] * (b - a) + v[k][:, None] * (c - a))
pts = np.vstack(pts)
ep = os.path.join(G.CAD, '..', 'electrical', 'carriage', 'out', 'carriage_package.step')
try: EL = cq.importers.importStep(ep).solids().vals()
except Exception as e: EL = []
R = dict(frame='robot x = 298 - board x, robot y = 12 + board y; PCB dz -110..-108.4', electronics_solids=len(EL), JST='header 7.0, mated 9.8 above the PCB (catalogue); unplug stroke taken as 7.0; wire bend 3 x d1.6 = 4.8')
for tag, (x0, x1, y0, y1, z0, z1) in Z.items():
    bx = S.box(x0, x1, y0, y1, z0, z1); b0, b1 = np.array([x0, y0, z0]), np.array([x1, y1, z1]); r = dict(box=[x0, x1, y0, y1, round(z0, 1), round(z1, 1)])
    sp = {}
    for nm, key, mat, w, ex in P:
        d = dist(bx, w)
        if d[0] < 60: sp[nm.split()[0]] = dict(mat=mat, dist=d, vol_inside=V(w.intersect(bx)))
    r['covers'] = sp
    d = np.linalg.norm(np.maximum(np.maximum(b0 - pts, pts - b1), 0.0), axis=1); i = int(d.argmin()); ins = np.all((pts > b0) & (pts < b1), 1)
    r['lift'] = dict(min_dist=round(float(d[i]), 1), at=[round(float(v), 1) for v in pts[i]], points_inside=int(ins.sum()), lowest_dz_inside=(round(float(pts[ins][:, 2].min()), 1) if ins.any() else None))
    rows = []
    for s in EL:
        b = s.BoundingBox()
        if b.xmax < x0 - 12 or b.xmin > x1 + 12 or b.ymax < y0 - 12 or b.ymin > y1 + 12 or b.zmax < z0 - 12 or b.zmin > z1 + 12: continue
        w = cq.Workplane().add(s); dd = dist(bx, w); rows.append(dict(dist=dd[0], vol_inside=V(w.intersect(bx)), bbox=bb(s)))
    rows.sort(key=lambda q: (q['dist'], -q['vol_inside'])); r['present_electronics'] = rows[:8]
    R[tag] = r
json.dump(R, open(os.path.join(G.HERE, 'out', 'verify_ib2.json'), 'w'), indent=1); print('IB placed check written:', len(Z), 'zones, electronics solids', len(EL))
