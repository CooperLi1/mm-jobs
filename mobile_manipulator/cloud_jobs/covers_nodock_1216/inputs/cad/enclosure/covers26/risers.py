"""12-14 (LT notch): the V2 arm's J1 lead risers (carriage.RISERS, d6.2, vertical z -5..8.8, both sides) against every built carriage part (out/<part>.step).
Replaces leads.py for the turned J1 tray (the old side-exit lead paths are gone). A riser must clear every part by >= 1.0, except the grommet it passes (ALLOW). usage: risers.py"""
import os, cadquery as cq, carriage as K
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
H = os.path.dirname(os.path.abspath(__file__)); N = ('USB', 'AC1', 'AB1', 'AA2'); bad = 0
def dist(a, b): d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped); d.Perform(); return d.Value()
for k in K.parts():
    f = os.path.join(H, 'out', k + '.step')
    if not os.path.exists(f): print('NOT BUILT', k); bad += 1; continue
    S = cq.importers.importStep(f).val()
    for q in (1, -1):
        Sq = S.mirror('XZ') if (k == 'curtain' and q < 0) else S
        for (x, y), n in zip(K.RISERS, N):
            d = dist(cq.Solid.makeCylinder(3.1, getattr(K, 'RISER_Z', (-5.0, 8.8))[1] - getattr(K, 'RISER_Z', (-5.0, 8.8))[0], cq.Vector(x, q * y, getattr(K, 'RISER_Z', (-5.0, 8.8))[0])), Sq); ok = d >= 1.0 or k == 'curtain'
            if not ok: bad += 1
            if d < 3.0: print(f'riser {n} {"+Y" if q > 0 else "-Y"} vs {k}: {d:.2f}', 'ok' if ok else 'FAIL')
# 12-14: the lift structure too (electrical found the risers inside crossbar_4080; it is in fitting's context, but nothing checked it against the risers).
# Every lift body that rides with the carriage (moving), plus the uprights, as its mesh bounding box in the carriage frame (z - BAR0): conservative.
import numpy as np, ctx as C_
RZ = getattr(K, 'RISER_Z', (-5.0, 8.8))
for n_, mov, P_, T_ in C_.lift():
    if not (mov or 'upright' in n_): continue
    q_ = P_[np.unique(T_)]; lo, hi = q_.min(0), q_.max(0); lo[2] -= C_.BAR0; hi[2] -= C_.BAR0
    if hi[0] - lo[0] < 1e-6: continue
    B = cq.Solid.makeBox(*(hi - lo), cq.Vector(*lo))
    for q in (1, -1):
        for (x, y), n in zip(K.RISERS, N):
            d = dist(cq.Solid.makeCylinder(3.1, RZ[1] - RZ[0], cq.Vector(x, q * y, RZ[0])), B)
            if d < 1.0: bad += 1
            if d < 3.0: print(f'riser {n} {"+Y" if q > 0 else "-Y"} vs lift {n_} (bbox): {d:.2f}', 'ok' if d >= 1.0 else 'FAIL')
print('risers: parts closer than 1.0:', bad)
