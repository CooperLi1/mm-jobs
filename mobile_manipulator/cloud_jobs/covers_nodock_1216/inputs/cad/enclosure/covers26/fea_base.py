"""The 6 base shells as one assembly: each shell on its own screw feet, shells tied to each other ONLY at their seam screws (rigid 8 mm spots), domes left out (they add stiffness). 50 N square on the skin or down on the deck.
Skins print as two 1.6 skins with sparse infill where they are 8 thick: E x 0.65 for the whole part (estimate, also covers infill shear)."""
import os, sys, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..', '..', 'review', 'fea')]
import fea_core as fc, importlib.util as IU
FB = os.environ.get('FB_BASE')      # 12-12: variant runs (fea_basevar.py): base module file, STEP prefix, output, case filter
if FB: _s = IU.spec_from_file_location('base', os.path.join(H, FB)); B = IU.module_from_spec(_s); sys.modules['base'] = B; _s.loader.exec_module(B)
else: import base as B
EXP = [e for e in os.environ.get('FB_EXP', '').split(',') if e]
PRE, FO, CS = os.environ.get('FB_STEP', ''), os.environ.get('FB_OUT', 'fea_base.json'), [c for c in os.environ.get('FB_CASES', '').split(',') if c]
KE, KB = 0.65, 0.65; R = {}; X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); N = ['base_FL', 'base_ML', 'base_RL']
def _vol(p, t): return np.linalg.det(np.stack([p[:, t[k]] - p[:, t[0]] for k in (1, 2, 3)], axis=1).transpose(2, 0, 1))
def mesh(names, sgn):
    STEPS = [os.path.join(H, 'out', PRE + k + '.step') for k in names]
    for h_, hm_ in ((15.0, 5.0), (14.0, 4.5)):      # 12-13: a zero-volume tet (cloud run, other gmsh) makes the element Jacobian singular -> remesh once, then drop what is left
        p, t, vid, bb = fc.mesh_step(STEPS, h_, hmin=hm_); v_ = np.abs(_vol(p, t)); bad = v_ < 1e-9 * np.median(v_)
        print('tets', t.shape[1], 'solids', len(bb), 'h', h_, 'min vol/median %.2e' % (v_.min() / np.median(v_)), 'degenerate', int(bad.sum()), flush=True)
        if not bad.any(): break
    if bad.any(): print('DROPPING degenerate tets at', p[:, t[:, bad]].mean(1).T.round(1).tolist(), flush=True); t, vid = t[:, ~bad], np.asarray(vid)[~bad]
    if sgn < 0: p = p * np.array([[1.0], [-1.0], [1.0]])      # 12-13: the -Y shells are mirrored onto +Y, so every load, tie and support below is the +Y one (|det| is used, so the flipped tets are fine)
    return p, t, vid
def off_bond(p, t, vid, r=6.0):
    """12-13: tets farther than r from a node shared by two shells. mesh_step fragments the solids, so shells that merely touch are BONDED there
    (in truth they are tied only at their screws); a small touching patch then carries load and makes a local peak (-Y: 64 MPa at the base_MR / base_RR deck seam)"""
    from scipy.spatial import cKDTree
    vid = np.asarray(vid); own = {}
    for k in range(4):
        for n_, v_ in zip(t[k], vid): own.setdefault(int(n_), set()).add(int(v_))
    sh = np.array([n_ for n_, v_ in own.items() if len(v_) > 1], int)
    if not len(sh): return np.ones(t.shape[1], bool)
    d, _ = cKDTree(p[:, sh].T).query(p[:, t].mean(1).T); return d > r
SIDES = [('', ['base_FL', 'base_ML', 'base_RL'], 1), ('-Y ', ['base_FR', 'base_MR', 'base_RR'], -1)]      # 12-13: both sides; +Y keys unchanged, -Y keys prefixed '-Y ' (same loads mirrored)
SIDES = [S_ for S_ in SIDES if all(os.path.exists(os.path.join(H, 'out', PRE + k + '.step')) for k in S_[1]) or print('SKIP side', S_[0] or '+Y', ': no', PRE + S_[1][0] + '.step', flush=True)]
SEAM = [s for s in B.screws() if s[0].startswith('side seam') and s[3][1] > 0]; assert len(SEAM) == 2 * len(B.SIDE_ZZ), SEAM      # +Y half only (FL, ML, RL): front + rear seam, one screw per SIDE_ZZ height (12-17: 1 with OPT.SCREWS fewer, 2 with all)
W = 2 ** .5; D_ = (1 / W, 1 / W, 0); E_ = (-1 / W, 1 / W, 0)      # 45 deg corner faces, plan offset 426: nothing stands behind them, so they count
CASE = [('front corner, low', (341.2, 261.2, 60), D_, (-35.36, -35.36, 0)), ('rear corner, low', (-341.2, 261.2, 60), E_, (35.36, -35.36, 0)),
        ('side, middle', (0, 322.5, 190), Y, (0, -50, 0)), ('side above the shoe window', (-60, 322.5, 112), Y, (0, -50, 0)), ('side hem, middle shell', (100, 322.5, 45), Y, (0, -50, 0)), ('side hem, front shell', (230, 322.5, 45), Y, (0, -50, 0)),
        ('front', (402.5, 100, 120), X, (-50, 0, 0)), ('rear', (-402.5, 150, 130), X, (50, 0, 0)), ('rear side above the window', (-260, 322.5, 112), Y, (0, -50, 0)), ('rear hem', (-402.5, 150, 40), X, (50, 0, 0)), ('deck, rear', (-250, 230, 291.95), Z, (0, 0, -50)), ('deck, middle', (60, 250, 291.95), Z, (0, 0, -50))]
if B.OPT.DOCK == 'none':      # 12-16 no dock: the closed side windows (3 mm skin at x < -185, + 5 mm band at x >= -185), pushed mid-height of the old window
    CASE += [('closed window, rear part', (-260, 322.5, 75), Y, (0, -50, 0)), ('closed window, middle', (-60, 322.5, 75), Y, (0, -50, 0))]
def tie_free(M, fl, c, name, **kw):
    """12-13: M.tie, minus facets whose dofs already sit in an earlier rigid group (fea_core prepare() raises on shared DOFs). Every patch must keep a facet."""
    used = np.concatenate([r['dofs'] for r in M.rigid]) if M.rigid else np.zeros(0, int); out = []
    for f in fl:
        f = np.asarray(f); k = np.array([not np.isin(M.dofs(f[i:i + 1]), used).any() for i in range(len(f))], bool) if len(f) else np.zeros(0, bool); out.append(f[k])
    if any(len(f) == 0 for f in out): print('skip tie (no free facets)', name, [len(f) for f in fl], flush=True); return None
    if sum(map(len, out)) < sum(map(len, fl)): print('tie', name, 'facets', [len(f) for f in fl], '->', [len(f) for f in out], flush=True)
    return M.tie(out, c, name=name, **kw)
CASE = [c for c in CASE if not CS or any(k in c[0] for k in CS)]
for SN, NM, SG in SIDES:
  p, t, vid = mesh(NM, SG); OB = off_bond(p, t, vid); print('tets near a bonded shell contact (kept out of vm_off_bond)', int((~OB).sum()), flush=True)
  for n, q, nv, F in CASE:
    n = SN + n; M = fc.Model(p, t, vid, 'PETG')
    for seg in 'FMR':
        for x, y in B.COLS[seg]: M.fix(M.patch((x, y, B.PT), Z, 9.0, .4), name='post')
    M.fix(M.patch((B.FOOT6[0], B.FOOT6[1], B.PT), Z, 9.0, .4), name='foot')
    for s in SEAM:      # side seam M4s at x +-(XS - 8) (base.screws); faces: base_M skin relief y 319.5, base_F / R lap y 319.2 (12-12: was x +-(XS + 8), off the lap -> empty group)
        x, z = s[3][0], s[3][2]; M.tie([M.patch((x, 319.5, z), Y, 6.0, .1), M.patch((x, 319.2, z), Y, 6.0, .1)], (x, 319.35, z), name='seam ' + s[0])
    for e in (EXP if SG > 0 else []):      # 12-12 bisect, FEA-only rigid ties on today's geometry (FB_EXP): 'seamfull' = side seams tied every 15 mm in z along the lap; 'web' = base_M skin tied rigidly to its post (-145, 278) like the 12-11 web (y 287.45 -> 319.5)   (12-13: after the screw ties, and only on facets no earlier group holds: the R 8 spots 15 apart on an h 15 mesh shared nodes -> "a DOF belongs to two rigid groups")
        if e == 'seamfull':
            for x in (-140.0, 140.0):
                for z in [z for z in np.arange(110.0, 256.0, 15.0) if min(abs(z - q) for q in B.SIDE_ZZ) > 12.0]: tie_free(M, [M.patch((x, 319.5, z), Y, 8.0, .1), M.patch((x, 319.2, z), Y, 8.0, .1)], (x, 319.35, z), f'exp seam {x:g} {z:g}')
        if e == 'web':
            for z in [z for z in np.arange(110.0, 266.0, 15.0) if min(abs(z - q) for q in B.SIDE_ZZ) > 12.0]: tie_free(M, [M.patch((-145.0, 287.45, z), Y, 4.0, .6), M.patch((-145.0, 319.5, z), Y, 8.0, .1)], (-145.0, 303.5, z), f'exp web {z:g}')
    for x, z in ((399.2, B.FRONT_Z), (-399.2, B.REAR_Z)):       # centre seam: the mirrored half holds it in y
        try: M.fix(M.patch((x, -4.5 * SG, z), X, 8.0, .5), comps=(1,), name='centre')      # -Y: the right shell's centre screw, mirrored to +4.5
        except RuntimeError as e: print(e)
    g = tie_free(M, [M.patch(q, nv, 15.0, .8)], q, 'hand', F=F); M.solve(verbose=False); M.stress(); pk = M.peak(exclude_r=6.0); R[n] = dict(disp_mm=round(float(np.linalg.norm(M.master[g][:3])) / KE, 2), vm_MPa=round(float(pk[0]), 1), at=[round(float(pk[1][0]), 1), round(float(pk[1][1]) * SG, 1), round(float(pk[1][2]), 1)]); pb = M.peak(exclude_r=6.0, mask=OB); R[n].update(vm_off_bond_MPa=round(float(pb[0]), 1), at_off_bond=[round(float(pb[1][0]), 1), round(float(pb[1][1]) * SG, 1), round(float(pb[1][2]), 1)]); print(n, R[n], flush=True)      # 12-13: peak location, real y
json.dump(R, open(os.path.join(H, 'out', FO), 'w'), indent=1)
