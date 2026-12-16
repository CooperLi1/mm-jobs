"""Column foot as it is really held: 3 separate tiers (PETG) + foot bracket (5052) + front panel (5052), tied to each other ONLY at their screws. Fixed: 4 C4 bosses, 2 M8 at the lift end angle.
Replaces the ear cases of fea_panel.py (free ear tip, and a circular support of the plate by the panel). The panel top hangs on tier 3. Laps touch nowhere but at their screws (worst case: in truth the laps also bear on each other). Tier stiffness x 0.6 for the sparse infill (estimate). 50 N each."""
import os, sys, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..', '..', 'review', 'fea')]
import fea_core as fc, column as C
from fea_hand import hand_patch
def both_sides(fl, name, z):      # 12-13 (P-TIEHALF1): every screw tie must hold facets on BOTH parts, or the screw is silently missing
    for f in fl:
        if len(f) == 0: raise RuntimeError(f'{name} tie at z {z}: one side has no facets (face moved?)')
    return fl
D = fc.MAT; AL = '5052-H32'; D['TIER'] = (D['PETG'][0] * float(os.environ.get('FJ_KE', '0.6')),) + D['PETG'][1:]
br = sys.argv[1] if len(sys.argv) > 1 else 'foot_bracket.step'
TI, FO = os.environ.get('FJ_TIER', 'x_tier'), os.environ.get('FJ_OUT', 'fea_joint.json')      # 12-12: variant tier solids (fea_wallvar.py)
ZP = os.environ.get('FJ_ZONE', ''); D['TIERZ'] = (D['PETG'][0] * float(os.environ.get('FJ_KEZ', '1.0')),) + D['PETG'][1:]      # 12-12: optional solid-printed zone, 3 more solids (fea_wallvar3.py), bonded
p, t, vid, _ = fc.mesh_step([os.path.join(H, 'out', f) for f in (TI + '1.step', TI + '2.step', TI + '3.step', br, 'x_panel.step') + ((ZP + '1.step', ZP + '2.step', ZP + '3.step') if ZP else ())], 14.0, hmin=3.0, boxes=(), refine=[((105.0, s * 85.0, 148.0), 22.0, 3.0) for s in (1, -1)] + [((C.EAR_X, s * 142.1, z), 10.0, 3.0) for s in (1, -1) for z in C.EAR_Z] + [((x, s * 142.4, C.Z[i][0] + 7.5), 10.0, 4.0) for s in (1, -1) for x in C.PADS[s] for i in (1, 2)]); R = {}
print('tets', t.shape[1], 'by solid', [int((vid == k).sum()) for k in range(8 if ZP else 5)], flush=True)
X, Y = (1, 0, 0), (0, 1, 0); DX = 0.3
CASE = [('cable side +Y, z 780 middle, in', (0, 147, 780), Y, (0, -50, 0)), ('cable side +Y, z 500 front edge, in', (100, 147, 500), Y, (0, -50, 0)), ('other side -Y, z 780 front edge, in', (90, -147, 780), Y, (0, 50, 0)), ('ear height, one side, back', (90, 147, 311), Y, (-50, 0, 0)), ('ear height, one side, in', (90, 147, 311), Y, (0, -50, 0)), ('bottom rear, forward', (-108, 0, 311), X, (50, 0, 0)),
        ('z 500 side near the front edge, in', (90, 147, 500), Y, (0, -50, 0)), ('z 780 side near the front edge, in', (90, 147, 780), Y, (0, -50, 0)), ('z 780 side middle, in', (0, 147, 780), Y, (0, -50, 0)), ('z 500 side, back', (90, 147, 500), Y, (-50, 0, 0)),
        ('panel bottom, back', (C.X1 + DX, 0, 380), X, (-50, 0, 0))]
CS = [c for c in os.environ.get('FJ_CASES', '').split(',') if c]; CASE = [c for c in CASE if not CS or any(k in c[0] for k in CS)]      # 12-12: variant runs pick cases
for n, q, nv, F in CASE:
    M = fc.Model(p, t, vid, ['TIER'] * 3 + [AL, AL] + (['TIERZ'] * 3 if ZP else []))
    for s in (1, -1):
        for x, z in C.C4_XZ: M.fix(M.patch((x, s * 111.4, z), Y, 7.0, .4), name='C4')
        M.fix(M.patch((C.TABX, s * 80.0, 130.95), X, 8.5, .4), name='M8')
        for y, z in C.PANEL_TOP: M.tie(both_sides([M.patch((C.XP, s * y, z), X, 5.0, .1), M.patch((C.XP + DX, s * y, z), X, 5.0, .1)], 'panel top', z), (C.XP, s * y, z), name='panel top')      # 12-13 adversarial review: guard (P-TIEHALF1)
        for i in (1, 2):
            for x in C.PADS[s]: z = C.Z[i][0] + 7.5; M.tie(both_sides([M.patch((x, s * 142.2, z), Y, 7.0, .05), M.patch((x, s * 142.6, z), Y, 7.0, .05)], 'seam', z), (x, s * 142.4, z), name='seam')
        for z in C.EAR_Z: M.tie(both_sides([M.patch((C.EAR_X, s * C.EAR_PAD_Y, z), Y, 6.0, .05), M.patch((C.EAR_X, s * 142.0, z), Y, 6.0, .05)], 'ear', z), (C.EAR_X, s * (C.EAR_PAD_Y + 142.0) / 2, z), name='ear')      # 12-13: pad face now C.EAR_PAD_Y (142.5); the old 142.2 found no tier facets and splash7 ran with the tier ears unscrewed
        for y, z in C.FOOT_P2: M.tie(both_sides([M.patch((C.XP, s * y, z), X, 5.0, .1), M.patch((C.XP + DX, s * y, z), X, 5.0, .1)], 'panel screw', z), (C.XP, s * y, z), name='panel screw')      # 12-13 adversarial review: guard (P-TIEHALF1)
    g = M.tie([hand_patch(M, q, nv, F)], q, F=F, name='hand'); M.solve(verbose=False); M.stress()
    al = M.peak(exclude_r=6.0, mask=M.vid == 3)
    R[n] = dict(disp_mm=round(float(np.linalg.norm(M.master[g][:3])), 2), bracket_MPa=round(float(al[0]), 1), at=[round(float(v), 1) for v in al[1]]); print(n, R[n], flush=True)
json.dump(R, open(os.path.join(H, 'out', FO), 'w'), indent=1)
