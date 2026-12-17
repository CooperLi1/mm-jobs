"""KP_J5 rev A (2026-12-16 late, user-approved "Yes, redesign it" via main; option A chosen by main): the printed J5 plug keeper,
trimmed so the arm covers' wrist lid can close its flat top over the inboard bay (y -41..+4.5, x 469.6..486, underside z 334.6).
Changes from the released KP_J5 (out/prints_extra/KP_J5_PETG_qty1_L_b4relief.step, arm_v2b.py block (b)/(e)):
  - T4u USB tie plate removed (the USB leaves the web top: wrist re-route stages A/B tie it at the web rear beside the J6 lead).
  - C4b riser removed (same reason: the J5u loop is re-solved in stage B).
  - J5 lead tongue ABOVE the lead removed; replaced by a FIN BESIDE the lead (local y -8.6..-5.6, lead +-3.1), from the block cheek
    (s 41.1) to s 56, at lead height, with 2 tie notches: one 2.5 tie around lead + fin at s ~49.6. Nothing rises above the lead.
  - rear-top corner chamfer on the block (the only trimmed-keeper point that touched the lid band, q4 84.5..85).
  Screws, plug block, slot, cap CP_J5, B4 taps: unchanged. Print only, no metal change.
Frame A (left arm); right = mirror XZ. Writes out/kp_j5_A/KP_J5A_{L,R}.step/.stl + check.json."""
import os, sys, json, math, hashlib
import numpy as np, cadquery as cq
V = cq.Vector
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out', 'kp_j5_A'); os.makedirs(OUT, exist_ok=True)
SRC = os.path.join(HERE, 'out', 'prints_extra', 'KP_J5_PETG_qty1_L_b4relief.step')
X4, Z4 = 509.0, 292.2
C5 = (595.0, 0.0, 317.7); PHI = 195.0; ZC5 = -3.9 - 0.762; XW5 = 26.6 + 10.0 + 0.5   # J5 axis x = X4 + 86 (from the released KP_J5 screw holes)
PL = cq.Plane(origin=C5, xDir=(math.cos(math.radians(PHI)), math.sin(math.radians(PHI)), 0), normal=(0, 0, 1))
def lbox(s0, s1, y0, y1, z0, z1): return cq.Solid.makeBox(s1 - s0, y1 - y0, z1 - z0, V(s0, y0, z0)).transformShape(PL.rG)
FIN = dict(s0=XW5 + 2.0, s1=56.0, y0=-8.6, y1=-5.6, z0=ZC5 - 3.1, z1=ZC5 + 3.1, notch=(48.0, 51.2), nd=0.8)
CHAMF = float(os.environ.get('CHAMF', 0.0))
RCUT = dict(s0=38.5, y1=-4.0, z0=-1.5)     # rear corner over the lid band (scan: s >= 39 needs z <= -0.8 for local y <= -5)
T4 = 6.35
def build():
    """arm_v2b.py block (b) recipe without the tongue, T4u, C4b riser and its strip extension; + fin; + B4 bend relief (as released)."""
    k = lbox(6.0, 25.0, -9.0, 9.0, T4, T4 + 3.0).fuse(lbox(25.0, XW5 + 4.0, -13.0, 13.0, T4, T4 + 3.0))
    k = k.fuse(lbox(XW5, XW5 + 4.0, -8.6, 8.6, ZC5 - 3.5 - 0.3, T4 + 3.0).cut(lbox(XW5 - 1, XW5 + 5, -5.0, 5.0, ZC5 - 5.0, ZC5 + 1.6 + 0.4)))
    for yl in (-5.5, 5.5):
        k = k.cut(cq.Solid.makeCylinder(1.7, 10, V(11.0, yl, T4 - 1)).transformShape(PL.rG))
    f = lbox(FIN['s0'], FIN['s1'], FIN['y0'], FIN['y1'], FIN['z0'], FIN['z1'])
    n0, n1 = FIN['notch']
    f = f.cut(lbox(n0, n1, FIN['y0'] - 1, FIN['y1'] + 1, FIN['z1'] - FIN['nd'], FIN['z1'] + 1)).cut(lbox(n0, n1, FIN['y0'] - 1, FIN['y1'] + 1, FIN['z0'] - 1, FIN['z0'] + FIN['nd']))
    k = k.fuse(f).clean()
    k = k.cut(cq.Solid.makeBox(561.89 - 556.86, 19.44 - 17.29, 322.87 - (309.5 - 0.762), V(556.86, -19.44, 309.5 - 0.762))).clean()   # released B4 bend relief
    k = k.cut(lbox(RCUT['s0'], 60.0, -20.0, RCUT['y1'], RCUT['z0'], 20.0)).clean()
    if CHAMF > 0:
        top = T4 + 3.0
        w = cq.Workplane('XZ').polyline([(XW5 - 1.0, top + 1), (XW5 + 4.0 + 1, top + 1), (XW5 + 4.0 + 1, top - CHAMF), (XW5 + 4.0 - CHAMF - 1.0, top + 1)]).close().extrude(30, both=True).val()
        w = cq.Workplane('XZ').polyline([(XW5 + 4.0 - CHAMF, top + 0.01), (XW5 + 4.0 + 1, top + 0.01), (XW5 + 4.0 + 1, top - CHAMF - 1)]).close().extrude(30, both=True).val()
        k = k.cut(w.transformShape(PL.rG)).clean()
    return k
def pts_of(s, tol=0.05):
    vs, _ = s.tessellate(tol, 0.2); P = np.array([[v.x, v.y, v.z] for v in vs])
    E = [np.array([[p.x, p.y, p.z] for p in (e.positionAt(t) for t in np.linspace(0, 1, 30))]) for e in s.Edges()]
    return np.vstack([P] + E)
def lpts(s0, s1, y0, y1, z0, z1, N=16):
    g = np.stack(np.meshgrid(np.linspace(s0, s1, N), np.linspace(y0, y1, N), np.linspace(z0, z1, N)), -1).reshape(-1, 3)
    return np.array([list(PL.toWorldCoords(tuple(p))) for p in g])
def lid_gate(P, qs=np.arange(-89, 85.01, 0.5)):
    """covers' closed flat over the bay: fork-fixed point (y -43..6.5) fails if at some q4 it has x in [467.6, 488.0] and h >= 40.4 (underside 42.4 - 2)."""
    P = P[(P[:, 1] >= -43) & (P[:, 1] <= 6.5)]
    r = np.hypot(P[:, 0] - X4, P[:, 2] - Z4); th = np.arctan2(P[:, 2] - Z4, P[:, 0] - X4)
    worst = dict(n=0, q=[], rear_x=999.0, max_h_under=-99.0)
    for q in qs:
        ph = th + math.radians(q); x = X4 + r * np.cos(ph); h = r * np.sin(ph)
        und = (x >= 467.6) & (x <= 488.0)
        bad = und & (h >= 40.4) & (h <= 45.6)
        if und.any(): worst['max_h_under'] = max(worst['max_h_under'], float(h[und & (h <= 45.6)].max())) if (und & (h <= 45.6)).any() else worst['max_h_under']
        if bad.any(): worst['n'] += int(bad.sum()); worst['q'].append(float(q))
        band = (h >= 40.4) & (h <= 45.6)
        if band.any() and (x[band] >= 467.6).any(): worst['rear_x'] = min(worst['rear_x'], float(x[band & (x >= 467.6)].min()))
    worst['q'] = [min(worst['q']), max(worst['q'])] if worst['q'] else None
    worst['rear_x'] = round(worst['rear_x'], 2); worst['max_h_under'] = round(worst['max_h_under'], 2)
    return worst
if __name__ == '__main__':
    k = build(); R = {}
    b = k.BoundingBox(); R['bbox'] = [round(v, 2) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)]
    R['valid'], R['solids'], R['vol'], R['grams_PETG'] = k.isValid(), len(k.Solids()), round(k.Volume(), 1), round(k.Volume() * 1.27e-3, 2)
    b4 = cq.importers.importStep(os.path.join(HERE, 'out', 'param_onshape', 'B4.step')).val()
    R["overlap_B4_mm3"] = round(k.intersect(b4).Volume(), 3); R["released_overlap_B4_mm3"] = round(cq.importers.importStep(SRC).val().intersect(b4).Volume(), 3)
    for nm_ in ("lift_B4_5052_250_qty1.step",):
        b4o = cq.importers.importStep(os.path.join(HERE, "out", "scs_order", nm_)).val(); R["overlap_order_B4_mm3"] = round(k.intersect(b4o).Volume(), 3)
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    d = BRepExtrema_DistShapeShape(k.wrapped, b4.wrapped); d.Perform(); R['gap_B4'] = round(d.Value(), 3)
    lead = lpts(26.6, 39.3, -6.65, 6.65, ZC5 - 2.25, ZC5 + 2.25); slv = lpts(39.3, 42.5, -7.5, 7.5, ZC5 - 3.5, ZC5 + 3.5); ld = lpts(42.5, 58, -3.1, 3.1, ZC5 - 3.1, ZC5 + 4.1)   # lead + 1.0 tie strap on top
    fin_lead_gap = FIN['y1'] - (-3.1); R['fin_to_lead_surface'] = round(-(FIN['y1']) - 3.1, 2)
    R['lid_gate'] = {'KP_J5A': lid_gate(pts_of(k)), 'J5 plug': lid_gate(lead), 'sleeve PS3': lid_gate(slv), 'J5 lead s42.5..58 + tie strap': lid_gate(ld),
                     'all fork-fixed': lid_gate(np.vstack([pts_of(k), lead, slv, ld]))}
    old = cq.importers.importStep(SRC).val(); R['released_KP_J5_lid_gate'] = lid_gate(pts_of(old))
    for sd, m in (('L', lambda s: s), ('R', lambda s: s.mirror('XZ', V(0, 0, 0)))):
        cq.exporters.export(cq.Workplane().add(m(k)), os.path.join(OUT, f'KP_J5A_{sd}.step'))
        cq.exporters.export(cq.Workplane().add(m(k)), os.path.join(OUT, f'KP_J5A_{sd}.stl'), tolerance=0.02, angularTolerance=0.1)
    for f in sorted(os.listdir(OUT)):
        if f.endswith(('.step', '.stl')): R[f + '_md5'] = hashlib.md5(open(os.path.join(OUT, f), 'rb').read()).hexdigest()[:8]
    json.dump(R, open(os.path.join(OUT, 'check.json'), 'w'), indent=1); print(json.dumps(R, indent=1))
