"""r4d (2026-12-12): what blocks the inside cup-screw driver; free space for a hand / L-key under the tray; r4d carrier vs C4 at dy 0 / -0.5 / -1.0."""
import os, sys, math
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ci_r4 as M
A, R1 = M.A, M.R1; sh = M.sh; C26 = os.path.join(HERE, '..', '..', 'covers26', 'out')
def dd(a, b):
    d = BRepExtrema_DistShapeShape(sh(a).wrapped, sh(b).wrapped); d.Perform(); p1 = d.PointOnShape1(1); p2 = d.PointOnShape2(1)
    return round(d.Value(), 3), [round(v, 1) for v in (p1.X(), p1.Y(), p1.Z())]
def bbl(s): b = sh(s).BoundingBox(); return [round(v, 1) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)]
def step(n): return cq.importers.importStep(os.path.join(C26, n)).val()
def mvv(o, v): return sh(o).translate(cq.Vector(*v))
P, S = M.parts()
c4 = A.load('col_C4_mY'); lift = cq.Shape.importBrep(os.path.join(A.REF, 'lift53d_top.brep'))
OB = {k: step(k + '.step') for k in ('led_rail_-Y', 'led_rail_+Y', 'estop_frame', 'shroud_front', 'shroud_rear', 'tier_3', 'front_panel')}
OB.update({'C4-Y': c4, 'C4+Y': A.load('col_C4_pY'), 'COAX': A.load('col_COAX'), 'lift+camera unit': lift})
for k in ('carrier', 'sb_pY', 'ae_cover', 'lr_mY', 'lr_pY', 'strip_mY'):
    if k in P: OB['part ' + k] = P[k]
car = sh(P['carrier']); car_in = car.intersect(sh(M.box((-300, 300), (-110.6, 300), (1000, 1500))))
for dy in (0.0, -0.5, -1.0): print(f'r4d carrier inside vs C4-Y at dy {dy}', dd(mvv(car_in, (0, dy, 0)), c4))
pads = car.intersect(sh(M.box((-300, 300), (-111.6, -110.6), (1000, 1500)))); iv = sh(pads).intersect(sh(c4)); print('r4d pads ^ C4 vol', round(iv.Volume(), 3))
def cyl(p, axis, r, l):
    return cq.Workplane(cq.Plane(origin=p, xDir=(1, 0, 0) if axis[0] == 0 else (0, 1, 0), normal=axis)).circle(r).extrude(l)
for x, z in M.CUP_SCREW_PTS:
    h = -M.YI + 1.65
    parts = {'tip d2.3 x8': cyl((x, h, z), (0, 1, 0), 1.15, 8), 'shank d6 x72': cyl((x, h + 8, z), (0, 1, 0), 3, 72), 'handle d25 x100': cyl((x, h + 80, z), (0, 1, 0), 12.5, 100)}
    for pn, pv in parts.items():
        for k, o in OB.items():
            r = dd(pv, o)
            if r[0] < 0.3: print(f'straight driver x {x}: {pn} hits {k} at {r[1]} ({r[0]})')
    # free length along +y for d6 / d25 / d40 (hand) at the screw
    for rr, nm in ((3, 'd6'), (12.5, 'd25'), (20, 'd40 fist')):
        free = None
        for L in range(5, 200, 5):
            c = cyl((x, h, z), (0, 1, 0), rr, L)
            if any(dd(c, o)[0] < 0.2 for o in OB.values()): free = L - 5; break
        print(f'x {x}: {nm} cylinder free along +y from the head: {free} mm')
# space under the tray inside the column, z 1250..1300
box_ = sh(M.box((-21, 60), (-104.7, 104.7), (1250, 1300)))
for k, o in OB.items():
    q = box_.intersect(sh(o))
    if q.Volume() > 1: print('inside column x -21..60 z 1250..1300:', k, bbl(q), round(q.Volume()))
for side, xr in (('front', (60, 160)), ('rear', (-140, -21))):
    q0 = sh(M.box(xr, (-104.7, -60), (1262, 1300)))
    for k, o in OB.items():
        q = q0.intersect(sh(o))
        if q.Volume() > 1: print(f'{side} approach y -104.7..-60 z 1262..1300:', k, bbl(q), round(q.Volume()))
