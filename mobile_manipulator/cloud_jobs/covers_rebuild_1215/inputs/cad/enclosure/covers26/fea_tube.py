"""Tier column (3 tiers as one shell, x_tube.step) held at the 4 C4 bosses and at the 4 ear pads (rigid): 50 N pushes. Seams taken as solid, so real values are higher. argv: step file"""
import os, sys, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..', '..', 'review', 'fea')]
import fea_core as fc, column as C
from fea_hand import hand_patch
f = sys.argv[1] if len(sys.argv) > 1 else 'x_tube.step'; ZP = os.environ.get('FT_ZONE', ''); FO = os.environ.get('FT_OUT', 'fea_tube_' + f.split('.')[0] + '.json')
p, t, vid, _ = fc.mesh_step([os.path.join(H, 'out', f)] + ([os.path.join(H, 'out', ZP)] if ZP else []), 13.0, hmin=4.0); R = {}
KE = 0.6      # walls print as two 1.6 skins with sparse infill: E x 0.6 against solid (bending of a 9 mm sandwich 0.73, rounded down for infill shear; estimate)
# 12-13: FT_ZONE = the solid-printed zone A2 (fea_zone.py, print_files SOLID_ZONES) as a 2nd bonded solid at E x 1.0; then E is set per solid, not divided out
D = fc.MAT; D['TIER'] = (D['PETG'][0] * KE,) + D['PETG'][1:]; MATS = ['TIER', 'PETG'] if ZP else 'PETG'; DIV = 1.0 if ZP else KE
if ZP: print('tets', t.shape[1], 'by solid', [int((vid == k).sum()) for k in range(2)], flush=True)
G = {'side wall, middle, in': ((0, 147, 0), (0, 1, 0), (0, -50, 0)), 'side wall near the front edge, in': ((90, 147, 0), (0, 1, 0), (0, -50, 0)), 'front lip, back': ((114, 140, 0), (1, 0, 0), (-50, 0, 0)), 'rear wall centre, forward': ((-108, 0, 0), (1, 0, 0), (50, 0, 0))}
for ears in (1, 0):
    for zc in (500.0, 780.0):
        for n, (q, nv, F) in G.items():
            q = (q[0], q[1], zc); M = fc.Model(p, t, vid, MATS)
            for s in (1, -1):
                for x, z in C.C4_XZ: M.fix(M.patch((x, s * 111.4, z), (0, 1, 0), 7.0, .4), name='C4')
                if ears:
                    for z in C.EAR_Z: M.fix(M.patch((C.EAR_X, s * C.EAR_PAD_Y, z), (0, 1, 0), 7.0, .4), name='ear')      # 12-13: pad face 142.5
            g = M.tie([hand_patch(M, q, nv, F)], q, F=F, name='hand'); M.solve(verbose=False); k = f'ears {ears} z {zc:g} {n}'; R[k] = round(float(np.linalg.norm(M.master[g][:3])) / DIV, 2); print(k, R[k], flush=True)
json.dump(R, open(os.path.join(H, 'out', FO), 'w'), indent=1)
