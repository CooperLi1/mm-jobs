"""r4d cup-screw L-key check (2026-12-12): 2.0 L-key [E: short leg 16, long leg 50, d2], gripped at 35 from the bend; fingers [E] 20 x 26 x 40 at the grip;
hand comes down from above through the window x 62..98 between the C4 -Y leg front (x 60) and shroud_front (x 100). Obstacles = everything fitted at the carrier step."""
import os, sys, math, json
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ci_r4 as M
A, R1 = M.A, M.R1; sh = M.sh; C26 = os.path.join(HERE, '..', '..', 'covers26', 'out')
def dist(a, b):
    d = BRepExtrema_DistShapeShape(sh(a).wrapped, sh(b).wrapped); d.Perform(); return d.Value()
def step(n): return cq.importers.importStep(os.path.join(C26, n)).val()
P, S = M.parts()
OB = [step(k + '.step') for k in ('led_rail_+Y', 'led_rail_-Y', 'estop_frame', 'shroud_front', 'shroud_rear', 'tier_3', 'front_panel')]
OB += [A.load(k) for k in ('col_C4_mY', 'col_C4_pY', 'col_COAX')] + [cq.Shape.importBrep(os.path.join(A.REF, 'lift53d_top.brep'))]
OB += [P[k] for k in ('carrier', 'sb_pY', 'ae1_fpc', 'ae2_fpc', 'ae_cover', 'lr_mY', 'lr_pY', 'strip_mY', 'strip_pY', 'driver', 'spk_gasket', 'sw_head', 'sw_body', 'sw_nut') if k in P]
OB += [R1.screw(p, d, L) for g in ('lr', 'sb_p', 'ls1') for p, d, L in S[g]]
hc = cq.Compound.makeCompound([sh(o) for o in OB]); out = []
for i, (p, d, L) in enumerate(S['cup']):
    x, y0, z = p; yh = y0 + M.M3['head_h']; yk = yh + 16.0
    for ang in (-20.0, -10.0, 0.0, 10.0, 20.0):
        a_ = math.radians(ang); gx, gz = x + 35 * math.cos(a_), z + 35 * math.sin(a_)
        short = cq.Workplane(cq.Plane(origin=(x, yh - 1.3, z), xDir=(1, 0, 0), normal=(0, 1, 0))).circle(1.0).extrude(16.3)
        lng = cq.Workplane(cq.Plane(origin=(x, yk, z), xDir=(0, 1, 0), normal=(math.cos(a_), 0, math.sin(a_)))).circle(1.0).extrude(50.0)
        dk = dist(short.union(lng), hc); df = dist(M.box((gx - 10, gx + 10), (yk - 13, yk + 13), (gz - 15, gz + 25)), hc)
        out.append(dict(screw=i + 1, ang=ang, key=round(dk, 2), fingers=round(df, 2))); print(out[-1], flush=True)
    dc = dist(M.box((62.0, 98.0), (yk - 13, yk + 13), (z + 26, 1420.0)), hc); out.append(dict(screw=i + 1, hand_window=round(dc, 2))); print(out[-1], flush=True)
json.dump(out, open(os.path.join(HERE, 'out', 'lkey_r4d.json'), 'w'), indent=1)
