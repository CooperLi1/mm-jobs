"""12-14 s5: the arm's J1 lead paths (v2_arm_r14/diag/j1leads_rot102_rise2.json, md5 0d313917 = s6) vs the built carriage covers, deck guards and both roof grommets. Prints every pair under 3 mm."""
import json, sys, cadquery as cq, numpy as np
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
def dist(a, b): d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped); d.Perform(); return d.Value(), d.PointOnShape1(1)
D = json.load(open('../../v2_arm_r14/diag/j1leads_rot102_rise2.json'))
O = 'out/'
parts = {k: cq.importers.importStep(f'out/{k}.step').val() for k in ('collar', 'shell_L', 'shell_R', 'lid', 'mast_boot')}
parts['guard_L'] = cq.importers.importStep(O + 'deck_guard_L.step').val(); parts['guard_R'] = cq.importers.importStep(O + 'deck_guard_R.step').val()
import importlib.util; sp = importlib.util.spec_from_file_location('K5', 'carriage.py'); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
G = cq.importers.importStep(O + 'curtain.step').val(); a_, (px, py) = K.GRM_ROT
parts['grommet_L'] = G; parts['grommet_R'] = G.rotate(cq.Vector(px, py, 0), cq.Vector(px, py, 1), a_)
print('keys per lead', list(D['leads']['AA2']['L']))
for n, v in D['leads'].items():
    for s in ('L', 'R'):
        P = np.array(v[s].get('full') or v[s]['under_bar']); r = v[s]['od'] / 2
        segs = []
        for a, b in zip(P, P[1:]):
            L = np.linalg.norm(b - a)
            if L > 1e-6: segs.append(cq.Solid.makeCylinder(r, L, cq.Vector(*a), cq.Vector(*(b - a))))
        segs += [cq.Solid.makeSphere(r, cq.Vector(*p)) for p in P[::4]]
        C = cq.Compound.makeCompound(segs)
        out = []
        for k, S in parts.items():
            if (s == 'L' and k.endswith('R') ) or (s == 'R' and ('_L' in k)) : continue
            d, p = dist(C, S)
            if d < 3.0: out.append(f'{k} {d:.2f} at ({p.X():.0f},{p.Y():.0f},{p.Z():.1f})')
        print(n, s, 'od', v[s]['od'], 'z', P[:, 2].min().round(1), '..', P[:, 2].max().round(1), '|', '; '.join(out) or 'all >= 3', flush=True)
