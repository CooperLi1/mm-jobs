import os, sys
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ci_r4 as M
A = M.A; sh = M.sh; C26 = os.path.join(HERE, '..', '..', 'covers26', 'out')
def dd(a, b):
    d = BRepExtrema_DistShapeShape(sh(a).wrapped, sh(b).wrapped); d.Perform(); p = d.PointOnShape2(1); return round(d.Value(), 2), [round(v, 1) for v in (p.X(), p.Y(), p.Z())]
def step(n): return cq.importers.importStep(os.path.join(C26, n)).val()
P, S = M.parts()
OB = {k: step(k + '.step') for k in ('led_rail_-Y', 'estop_frame', 'shroud_front', 'shroud_rear', 'tier_3', 'front_panel')}
OB.update({'C4-Y': A.load('col_C4_mY'), 'C4+Y': A.load('col_C4_pY'), 'COAX': A.load('col_COAX'), 'lift+camera unit': cq.Shape.importBrep(os.path.join(A.REF, 'lift53d_top.brep'))})
for k in ('carrier', 'sb_pY', 'lr_mY', 'strip_mY'): OB['part ' + k] = P[k]
yk = -104.75 + 1.65 + 16
for nm, b in [('hand column x 62..100', M.box((62, 100), (yk - 13, yk + 13), (1294, 1420))), ('fingers cup2', M.box((86, 106), (yk - 13, yk + 13), (1269, 1309))),
              ('fingers cup1', M.box((64, 84), (yk - 13, yk + 13), (1269, 1309)))]:
    for k, o in OB.items():
        r = dd(b, o)
        if r[0] < 3: print(nm, k, r)
# widest free x-window above the key plane: scan columns 10 wide
for x0 in range(56, 130, 4):
    c = M.box((x0, x0 + 10), (yk - 13, yk + 13), (1294, 1420)); hit = [k for k, o in OB.items() if dd(c, o)[0] < 0.3]
    print('column x', x0, x0 + 10, hit)
