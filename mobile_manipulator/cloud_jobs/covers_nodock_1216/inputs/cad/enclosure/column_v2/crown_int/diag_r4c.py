"""r4c stage-3 fail diagnosis (2026-12-12): where the pads overlap C4, whether covers26 C4 -Y has the cup holes, what blocks the cup-screw driver, what the carrier touches at the dy -0.5 / SB+Y -1.5 extremes."""
import os, sys, time
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ci_r4 as M
A, R1 = M.A, M.R1; sh = M.sh; C26 = os.path.join(HERE, '..', '..', 'covers26', 'out')
def dd(a, b):
    d = BRepExtrema_DistShapeShape(sh(a).wrapped, sh(b).wrapped); d.Perform()
    if not d.IsDone(): return None
    p1 = d.PointOnShape1(1); p2 = d.PointOnShape2(1)
    return round(d.Value(), 3), [round(v, 2) for v in (p1.X(), p1.Y(), p1.Z())], [round(v, 2) for v in (p2.X(), p2.Y(), p2.Z())]
def bbl(s): b = sh(s).BoundingBox(); return [round(v, 2) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)]
def step(n): return cq.importers.importStep(os.path.join(C26, n)).val()
def mvv(o, v): return sh(o).translate(cq.Vector(*v))
P, S = M.parts()
c4 = A.load('col_C4_mY'); c4p = A.load('col_C4_pY'); coax = A.load('col_COAX'); lift = cq.Shape.importBrep(os.path.join(A.REF, 'lift53d_top.brep'))
print('C4 -Y bbox', bbl(c4))
for x, z in [(24, 1284), (46, 1284), (40, 1331), (24, 1290), (10, 1284)]:
    print('C4 -Y solid at', (x, -108, z), sh(c4).isInside(cq.Vector(x, -108.0, z), 0.01))
car = sh(P['carrier']); pads = car.intersect(sh(M.box((-300, 300), (-111.6, -110.6), (1000, 1500))))
print('pads bbox', bbl(pads), 'solids', len(pads.Solids()))
for s_ in pads.Solids(): print('  pad', bbl(s_))
iv = sh(pads).intersect(sh(c4)); print('pads ^ C4 vol', round(iv.Volume(), 3), 'bbox', bbl(iv) if iv.Volume() > 0 else None)
car_in = car.intersect(sh(M.box((-300, 300), (-110.6, 300), (1000, 1500))))
print('carrier inside vs C4 at dy 0', dd(car_in, c4))
print('carrier inside vs C4 at (-53.6,-0.5,3)', dd(mvv(car_in, (-53.6, -0.5, 3.0)), c4))
print('carrier inside vs C4 at (0,-0.5,0.3)', dd(mvv(car_in, (0, -0.5, 0.3)), c4))
cup = car.intersect(sh(M.box((-300, 300), (-300, -111.6), (1000, 1500))))
C26P = {k: step(k + '.step') for k in ('led_rail_-Y', 'estop_frame', 'shroud_rear', 'tier_3')}
SBPY = cq.Compound.makeCompound([sh(P[k]) for k in ('sb_pY', 'ae1_fpc', 'ae2_fpc', 'ae_cover')])
obs = dict(C26P); obs.update({'C4+Y': c4p, 'COAX': coax, 'lift': lift, 'SB+Y -1.5': mvv(SBPY, (0, 0, -1.5))})
for k, o in obs.items():
    r = dd(mvv(cup, (0, 0, -1.2)), o)
    if r and r[0] < 3: print('cup at final dz -1.2 vs', k, r)
print('cup nominal vs tier_3', dd(cup, C26P['tier_3']), 'vs led_rail_-Y', dd(cup, C26P['led_rail_-Y']))
# cup screw driver: what blocks along +y
for x, z in M.CUP_SCREW_PTS:
    ray = sh(M.box((x - 3, x + 3), (-104.7, 110), (z - 3, z + 3)))
    for k, o in [('lift', lift), ('C4+Y', c4p), ('COAX', coax)] + list(C26P.items()):
        q = ray.intersect(sh(o))
        if q.Volume() > 0.01: print(f'driver corridor x {x} z {z}: {k} from y', bbl(q)[2], 'bbox', bbl(q))
    for k in ('sb_mY', 'sb_pY', 'lr_mY', 'carrier', 'strip_mY'):
        if k in P:
            q = ray.intersect(sh(P[k]))
            if q.Volume() > 0.01: print(f'driver corridor x {x} z {z}: part {k} from y', bbl(q)[2])
# vertical access from above to the head at y -104.75..-98
for x, z in M.CUP_SCREW_PTS:
    col = sh(M.box((x - 4, x + 4), (-104.7, -96.0), (z, 1500)))
    for k, o in [('lift', lift), ('C4-Y', c4), ('COAX', coax)] + list(C26P.items()) + [(k, P[k]) for k in ('carrier', 'sb_pY', 'lr_mY') if k in P]:
        q = col.intersect(sh(o))
        if q.Volume() > 0.01: print(f'from above x {x}: {k} bbox', bbl(q))
