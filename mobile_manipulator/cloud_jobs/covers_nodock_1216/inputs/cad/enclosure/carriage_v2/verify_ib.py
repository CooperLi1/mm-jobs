"""2026-12-04 camera pass 4: injector board r1.4 (62 x 86, RECOM R-535.0PA 15 tall + 10 clear) ENVELOPE fit against the carriage covers, the lift and the
present electronics package. The RECOM position on the board is not in the files yet: the 15 mm body + 10 mm clear zone are taken over the WHOLE board.
-> out/verify_ib.json"""
import os, json, numpy as np, cadquery as cq
import g2 as G, sleeve2 as S, scene2 as SC
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
def sh(a): return a.val().wrapped if hasattr(a, 'val') else a.wrapped
def dist(a, b):
    d = BRepExtrema_DistShapeShape(sh(a), sh(b)); d.Perform(); p, q = d.PointOnShape1(1), d.PointOnShape2(1)
    return [round(d.Value(), 2), [round(q.X(), 1), round(q.Y(), 1), round(q.Z(), 1)]]
def V(w):
    try: return round(sum(s.Volume() for s in w.solids().vals()), 1)
    except Exception: return 0.0
def bb(s): b = s.BoundingBox(); return [round(v, 1) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)]
X = (236.0, 298.0); ZB = -110.0; T = 1.6; HR = 15.0; CL = 10.0
CASES = {'plus_y (robot y 12..98, assumed)': (12.0, 98.0, 78.0, 98.0), 'minus_y (robot y -8..78)': (-8.0, 78.0, -8.0, 12.0)}
P = S.parts('B'); LP, LT, LMOV, LBAR = SC.lift(); Q = LP - [0, 0, LBAR]; tri = Q[LT[LMOV]]
lo, hi = np.array([180.0, -60.0, -140.0]), np.array([350.0, 150.0, -40.0]); m = np.all(tri.max(1) >= lo, 1) & np.all(tri.min(1) <= hi, 1); pts = []
for a, b, c in tri[m]:
    n = int(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / 1.5) + 1
    u, v = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, n + 1)); k = (u + v) <= 1.0; pts.append(a + u[k][:, None] * (b - a) + v[k][:, None] * (c - a))
pts = np.vstack(pts)
def pbox(p, b0, b1): d = np.maximum(np.maximum(b0 - p, p - b1), 0.0); return np.linalg.norm(d, axis=1)
ep = os.path.join(G.CAD, '..', 'electrical', 'carriage', 'out', 'carriage_package.step')
try: EL = cq.importers.importStep(ep).solids().vals()
except Exception as e: EL = []; print('electronics not loaded', e)
R = dict(note='envelope check; RECOM position on the board unknown -> 15 mm body and 10 mm clear zone over the whole board', board=dict(x=X, pcb_dz=[ZB, ZB + T], body_top_dz=ZB + T + HR, clear_top_dz=ZB + T + HR + CL))
for tag, (y0, y1, s0, s1) in CASES.items():
    body = S.box(X[0], X[1], y0, y1, ZB, ZB + T + HR); clr = S.box(X[0], X[1], y0, y1, ZB + T + HR, ZB + T + HR + CL); strip = S.box(X[0], X[1], s0, s1, ZB, ZB + T + HR + CL)
    r = dict(board_y=[y0, y1], new_strip_y=[s0, s1], sleeve_parts={})
    for nm, key, mat, w, ex in P:
        d = dist(body, w)
        if d[0] < 80: r['sleeve_parts'][nm.split()[0]] = dict(mat=mat, dist_to_body_envelope=d, vol_in_clear_zone=V(w.intersect(clr)), vol_in_body=V(w.intersect(body)))
    b0, b1 = np.array([X[0], y0, ZB]), np.array([X[1], y1, ZB + T + HR]); d = pbox(pts, b0, b1); i = int(d.argmin())
    c0, c1 = np.array([X[0], y0, ZB + T + HR]), np.array([X[1], y1, ZB + T + HR + CL]); inc = np.all((pts > c0) & (pts < c1), 1); inb = np.all((pts > b0) & (pts < b1), 1)
    r['lift_moving_mesh'] = dict(min_dist_to_body_envelope=round(float(d[i]), 1), at=[round(float(v), 1) for v in pts[i]], points_inside_body=int(inb.sum()), points_inside_clear_zone=int(inc.sum()),
                                 clear_zone_intruder_bbox=([round(float(v), 1) for v in np.concatenate([pts[inc].min(0), pts[inc].max(0)])] if inc.any() else None),
                                 body_intruder_bbox=([round(float(v), 1) for v in np.concatenate([pts[inb].min(0), pts[inb].max(0)])] if inb.any() else None), note='triangles sampled at 1.5 mm')
    rows = []
    for s in EL:
        b = s.BoundingBox()
        if b.xmax < X[0] - 15 or b.xmin > X[1] + 15 or b.ymax < s0 - 15 or b.ymin > s1 + 15 or b.zmax < ZB - 15 or b.zmin > ZB + T + HR + CL + 15: continue
        w = cq.Workplane().add(s); rows.append(dict(dist=dist(strip, w)[0], vol_in_strip=V(w.intersect(strip)), bbox=bb(s)))
    rows.sort(key=lambda q: (q['dist'], -q['vol_in_strip'])); r['present_electronics_vs_new_strip'] = rows[:12]
    R[tag] = r
json.dump(R, open(os.path.join(G.HERE, 'out', 'verify_ib.json'), 'w'), indent=1)
print('IB envelope check written: cases', len(CASES), 'electronics solids', len(EL))
