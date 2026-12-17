"""r4e vs the REAL C4 (cad/lift/c4/out_cloud_c4/C4_mY.step, inside bend R6.35): the carrier's leg-side zone, static + slide (2026-12-12)."""
import os, sys, json, time
import numpy as np, cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ci_r4 as M
sh = M.sh; t0 = time.time()
def dist(a, b):
    d = BRepExtrema_DistShapeShape(sh(a).wrapped, sh(b).wrapped); d.Perform(); p = d.PointOnShape1(1); return d.Value(), [round(v, 2) for v in (p.X(), p.Y(), p.Z())]
def ivol(a, b):
    try: return float(sh(a).intersect(sh(b)).Volume())
    except Exception: return float('nan')
def mvv(o, v): return sh(o).translate(cq.Vector(*v))
C4P = next(f for f in [os.path.join(HERE, '..', '..', '..', 'lift', 'c4', k, 'C4_mY.step') for k in ('out', 'out_cloud_c4')] if os.path.exists(f))   # lift/c4/out first (r4e taps)
print('C4 file', os.path.relpath(C4P, HERE), flush=True)
c4 = cq.importers.importStep(C4P).val()
b = c4.BoundingBox(); print('real C4 -Y bbox', [round(v, 2) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)])
car = sh(M.carrier_r4e()); out = dict(rows=[])
POSTB = M.box((-33.5, -20.5), (-111.0, -104.9), (1224.0, 1283.5)); post = car.intersect(sh(POSTB)); rest = car.cut(sh(POSTB))
pads = rest.intersect(sh(M.box((-20.9, 60), (-111.6, -110.6), (1250, 1352)))); inside = rest.intersect(sh(M.box((-300, 300), (-110.6, 300), (1000, 1500))))
cupz = rest.intersect(sh(M.box((-300, 300), (-300, -111.6), (1000, 1500))))
def row(a, v):
    out['rows'].append([a, v]); print(a, v, flush=True)
row('static inside vs real C4 (need 1.45)', dist(inside, c4))
row('static cup (off pads) vs real C4', dist(cupz, c4))
row('static pads ivol vs real C4 (must be 0)', round(ivol(pads, c4), 3))
row('static post vs real C4 (contact) / ivol', (dist(post, c4), round(ivol(post, c4), 3)))
for x in (-32.0, -25.0):   # C4 13:10: r1.6 shoulder relief, foot seat x -40..-24.2
    for y in (-110.0, -106.0): row(f'post corner ({x}, {y}) over foot material', sh(c4).isInside(cq.Vector(x, y, 1224.4), 0.001))
row('tunnel bosses at (55.5, 1297/1327) over real C4 plate', [sh(c4).isInside(cq.Vector(55.5, -108.0, z), 0.001) for z in (1297.0, 1327.0)])
zone = inside.intersect(sh(M.box((-22, 61), (-107, -95), (1320, 1356))))
VAR = [(-0.8, 0.0), (-0.8, 1.0), (-0.8, -1.0), (-0.3, 0.0), (-1.3, 0.0), (-1.3, 1.0), (-0.3, 1.0)]
for dy, dzc in VAR:
    path = [(-55.0, dy, 3.0 + dzc), (0.0, dy, 3.0 + dzc), (0.0, dy, 0.3)]; best = (1e9, None)
    for a, b_ in zip(path[:-1], path[1:]):
        a = np.array(a); b_ = np.array(b_); L = float(np.linalg.norm(b_ - a))
        for s_ in np.arange(0.0, L + 1e-9, 0.5):
            pos = tuple(a + (b_ - a) * (s_ / max(L, 1e-9))); d, p = dist(mvv(zone, pos), c4)
            if d < best[0]: best = (round(d, 3), [round(v, 2) for v in pos], p)
    row(f'slide dy {dy:+.2f} dz {dzc:+.1f}: leg-side zone vs real C4 (need 0.25)', best)
row('seconds', round(time.time() - t0))
json.dump(out, open(os.path.join(HERE, 'out', 'fillet_r4e.json'), 'w'), indent=1, default=str)
