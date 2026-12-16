"""Front panel and foot bracket stiffness, project solver (5052-H32). Panel: held at its 4 screws, 50 N square on the middle. Bracket: held at the 2 M8, 25 N at each panel screw (half of the 50 N). The ears are checked in fea_joint.py."""
import os, sys, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..', '..', 'review', 'fea')]
import fea_core as fc, column as C
MAT = next((m for m in getattr(fc, 'MAT', getattr(fc, 'MATERIALS', {})) if '5052' in m), None); R = {}; print('material', MAT)
def go(step, h, cases):
    p, t, vid, _ = fc.mesh_step([os.path.join(H, 'out', step)], h, hmin=2.5)
    for n, fixes, (q, nv, r), F in cases:
        M = fc.Model(p, t, vid, MAT)
        for (c, nn, rr) in fixes: M.fix(M.patch(c, nn, rr, .4), name='screw')
        g = M.tie([M.patch(q, nv, r, .6)], q, F=F, name='hand'); M.solve(verbose=False); M.stress(); d = np.array(M.master[g][:3]); vm, at, _ = M.peak(exclude_r=6.0)
        R[n] = dict(disp_mm=round(float(np.linalg.norm(d)), 2), vm_MPa=round(float(vm), 1), at=[round(float(v), 1) for v in at]); print(n, R[n], flush=True)
X = (1, 0, 0); sc = [((C.XP, s * y, z), X, 5.0) for s in (1, -1) for y, z in C.PANEL_TOP + C.FOOT_P2]
go('front_panel.step', 10.0, [('panel: 50 N on the middle', sc, ((C.X1, 0.0, 800.0), X, 20.0), (-50.0, 0, 0))])
m8 = [((C.TABX, s * 80.0, 130.95), X, 8.5) for s in (1, -1)]
go('foot_bracket.step', 7.0, [('bracket: 25 N at one panel screw', m8, ((C.XP, 85.0, 346.0), X, 6.0), (-25.0, 0, 0))])
json.dump(R, open(os.path.join(H, 'out', 'fea_panel.json'), 'w'), indent=1)
