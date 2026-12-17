"""2026-12-04 r4: one reach check under a LIFTED TI (service order: arm plugs off, TI lifted along the mast, then the XT30 plugs at TB J4 / J5).
Finger = d18 rod from above the +y side down to each XT30 boot top; obstacles = every sleeve / kit solid of out/sleeve2_B_pre_g0.step except TI, TI lifted by LIFT,
arm-module parts (cad/arm_b/out/module_*.step).   <cqw venv>/bin/python reach_g0.py -> out/reach_g0.json"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cadquery as cq, g2 as G, sleeve2 as S
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped); d.Perform(); p = d.PointOnShape2(1); return round(d.Value(), 2), (round(p.X(), 1), round(p.Y(), 1), round(p.Z(), 1))
sol = cq.importers.importStep(HERE + '/out/sleeve2_B_pre_g0.step').solids().vals()
def is_ti(s): b = s.BoundingBox(); return abs(b.zmin - (G.ZT - 3)) < 0.01 and abs(b.zmax - G.ZT) < 0.01 and b.xlen > 200
others = [s for s in sol if not is_ti(s)]; ti = S.T_inner().val()
mod = []
for k in ('AT06_plug', 'AT04_receptacle', 'CB1', 'MD', 'JBP', 'ABR', 'ABF'):
    f = os.path.join(G.CAD, 'arm_b', 'out', 'module_%s.step' % k)
    if os.path.exists(f): mod.append((k, cq.importers.importStep(f).val().translate(cq.Vector(G.J1X, G.J1Y, 0))))
R = dict(H0_above_TI_mm=dict(L=round(250 - (18 + 53 + 50.3 + 32.5), 0), R=round(330 - (29 + 63 + 68.8 + 27.9 + 32.5), 0), note='made length minus the polyline length to the TI top (corners not shortened)'), AT06_body_allow=45)
R['lift_available_mm'] = min(R['H0_above_TI_mm']['L'], R['H0_above_TI_mm']['R']) - R['AT06_body_allow']
for lift in (R['lift_available_mm'], 40.0):
    tl = ti.translate(cq.Vector(0, 0, lift)); r = {}
    for nm, (px, py) in (('J4 (H0 L)', (201.5, 103.0)), ('J5 (H0 R)', (233.5, 103.0))):
        best = None
        for (sx, sy, sz) in ((px, 150.0, G.ZT + lift - 12.0), (px - 30, 150.0, G.ZT + lift - 12.0), (px, 60.0, G.ZT + lift - 12.0), (150.0, py, G.ZT + lift - 12.0), (px + 30, 150.0, G.ZT + lift - 12.0)):
            f = S._rod((sx, sy, sz), (px, py, 6.0), 9.0).val()          # finger tip stops 9 above the boot top (dz -3)
            dd = [dist(f, o) + ('sleeve',) for o in others] + [dist(f, tl) + ('TI lifted',)] + [dist(f, m) + (k,) for k, m in mod]
            w = min(dd, key=lambda v: v[0]); c = dict(start=(sx, sy, round(sz, 1)), min_gap=w[0], at=w[1], nearest=w[2])
            if best is None or c['min_gap'] > best['min_gap']: best = c
        r[nm] = best
    R['lift_%d' % lift] = r
json.dump(R, open(HERE + '/out/reach_g0.json', 'w'), indent=1); print(json.dumps(R, indent=1))
