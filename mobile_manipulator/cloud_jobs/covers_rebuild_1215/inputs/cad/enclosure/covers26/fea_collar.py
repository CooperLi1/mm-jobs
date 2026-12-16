"""Stiffness of the one-piece rear collar held only by its 6 M5 (worst case: the joint to the front shells carries nothing). Project solver, PETG E 2000. Needs out/collar.step. Run with $FEA_PY, alone."""
import os, sys, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..', '..', 'review', 'fea')]
import fea_core as fc, carriage as K
p, t, vid, _ = fc.mesh_step([os.path.join(H, 'out', 'collar.step')], 9.0, hmin=3.0); R = dict(tets=int(t.shape[1]), cases={})
CASES = {'rear centre pushed forward': ((-120.0, 0.0, -20.0), (1, 0, 0), (50.0, 0, 0)), 'lower rear edge pushed forward': ((-115.0, 0.0, -205.0), (1, 0, 0), (50.0, 0, 0)), 'lower side pushed in': ((0.0, 154.0, -205.0), (0, 1, 0), (0, -50.0, 0)), 'leaning on the rim': ((-114.0, 0.0, 20.5), (0, 0, 1), (0, 0, -50.0))}
for n, (c, nv, F) in CASES.items():
    M = fc.Model(p, t, vid, 'PETG')
    for q in (1, -1):
        for x, z in K.SB_T + [K.KEEL_T[0]]: M.fix(M.patch((x, q * (K.GUS + .5), z), (0, 1, 0), 7.5, .3), name='boss on the gusset')
    g = M.tie([M.patch(c, nv, 15.0, .6)], c, F=F, name='hand'); M.solve(verbose=False); M.stress(); d = float(np.linalg.norm(M.master[g][:3])); vm, at, _ = M.peak(exclude_r=4.0)
    R['cases'][n] = dict(disp_mm_at_50N=round(d, 2), vm_MPa=round(float(vm), 1), at=[round(float(v), 1) for v in at]); print(n, R['cases'][n], flush=True)
json.dump(R, open(os.path.join(H, 'out', 'fea_collar.json'), 'w'), indent=1)
