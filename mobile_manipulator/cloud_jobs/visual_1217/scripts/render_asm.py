"""Whole-robot renders in many arm poses and lift heights (12-17 visual review). Run from cad/v2_arm/arm_covers:
   VJ=<job dir> SBB=<sbB inputs> xvfb-run -a python3 -u render_asm.py <out dir>
Both arms take the same joint angles (right arm = mirror in XZ, as arm_v2b.py says). Read-only."""
import os, sys, json, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asm_load as A
from vcommon import Scene, poly_from_shape, poly_from_arrays, transform, sheets
import vtk
DST = sys.argv[1]; os.makedirs(DST, exist_ok=True); log = A.log
from scenes import SCENES, STATIC
ONLY = os.environ.get('ONLY_SCENES'); DO_STATIC = os.environ.get('SCENE_PART', '1') == '1'

off, pinfo = A.placement(); json.dump(pinfo, open(os.path.join(DST, 'placement.json'), 'w'), indent=1)
ML = np.eye(4); ML[:3, 3] = off
MIR = np.diag([1.0, -1.0, 1.0, 1.0]); MR = np.eye(4); MR[:3, 3] = off * np.array([1, -1, 1]); MR = MR @ MIR
SL = 1.0 if off[1] > 0 else -1.0
log('left arm on side y', SL)

COL = dict(screw=(0.25, 0.25, 0.27), bracket=(0.62, 0.64, 0.68), motor=(0.16, 0.16, 0.18), rotor=(0.35, 0.35, 0.38), proxy=(0.62, 0.66, 0.72), bought=(0.8, 0.62, 0.35),
           spring=(0.55, 0.62, 0.2), print=(0.22, 0.22, 0.24), gripper=(0.55, 0.62, 0.75), cover=(0.96, 0.96, 0.94), loop=(0.85, 0.3, 0.25))
BCOL = dict(lift=(0.70, 0.72, 0.75), carriage=(0.80, 0.80, 0.84), cover_body=(0.90, 0.90, 0.92), c4=(0.55, 0.58, 0.62), base=(0.45, 0.47, 0.5), wheels=(0.2, 0.2, 0.22))

# arm meshes in arm frame, once
arm = []
for nm, s_, li, kind in A.arm_items():
    try: arm.append((nm, li, kind, poly_from_shape(s_, 0.1 if kind == 'cover' else 0.25, 0.3)))
    except Exception as e: log('tess fail', nm, repr(e))
log('arm meshes', len(arm))
# sanity: numpy link transform == posed_one for one part per link at a test pose
qt = {1: 20, 2: 50, 3: -100, 4: 40, 5: 30, 6: 60}
for nm, s_, li, kind in A.arm_items():
    if kind != 'bracket': continue
    b1 = A.bb(A.posed_one(s_, li, qt)); pd = transform(poly_from_shape(s_, 0.2), A.link_M(li, qt)); b = pd.GetBounds()
    b2 = np.array([b[0], b[2], b[4], b[1], b[3], b[5]]); log('POSECHECK', nm, 'link', li, 'max bbox diff', round(float(np.abs(b1 - b2).max()), 2))
    if li == 6: break

body = A.body_items(); log('body items', len(body))
def gb(pred):
    bs = np.array([A.bb(s_) for nm, s_, grp, mv in body if pred(nm, grp)])
    lo, hi = bs[:, :3].min(0), bs[:, 3:].max(0); return (lo + hi) / 2, float(max(hi - lo) * 0.6)
CB = {}
for k, pred in (('base', lambda n, g: n.startswith(('cov_base', 'cov_dome', 'cov_pc_cap', 'cov_well', 'cov_cb1'))), ('column', lambda n, g: n.startswith(('cov_tier', 'cov_skirt'))),
                ('crown', lambda n, g: n.startswith(('cov_crown', 'cov_shroud', 'cov_estop', 'cov_mic', 'cov_led'))), ('carriage', lambda n, g: g == 'carriage')):
    try: CB[k] = gb(pred); log('GROUP', k, CB[k][0].round(1).tolist(), round(CB[k][1], 1))
    except Exception as e: log('group bounds fail', k, repr(e))
sc = Scene((1800, 1300))
moving = []
for nm, s_, grp, mv in body:
    try:
        acts = sc.add(poly_from_shape(s_, 0.4, 0.4), BCOL[grp], feature=(grp in ('cover_body', 'carriage', 'c4')))
        if mv: moving += acts
    except Exception as e: log('body tess fail', nm, repr(e))
for nm, Pp, T in A.npz_meshes(): sc.add(poly_from_arrays(Pp, T), BCOL[nm], feature=False)
log('body in scene')

def joint_pts(q):
    pts = dict(shoulder=((0, 0, A.g['Z2']), 1), elbow=((A.g['X3'], 0, A.g['Z3']), 2), wrist=((A.g['X4'], 0, A.g['Z4']), 3), gripper=((A.g['X6F'] + 40, 0, A.g['Z4'] - 10), 6))
    return {k: (ML @ A.link_M(li, q) @ np.array([*p, 1.0]))[:3] for k, (p, li) in pts.items()}

def set_arms(q, dz):
    for a in getattr(sc, '_arm', []): sc.ren.RemoveActor(a)
    sc._arm, right = [], []
    for side, M in (('L', ML), ('R', MR)):
        for nm, li, kind, pd in arm:
            T = M.copy(); T[2, 3] += dz
            acts = sc.add(transform(pd, T @ A.link_M(li, q)), COL.get(kind, COL['bracket']), feature=(kind in ('cover', 'bracket')))
            sc._arm += acts
            if side == 'R': right += acts
    for a in moving: a.SetPosition(0, 0, dz)
    return right

pngs = []
def views(tag, q, bar, label):
    dz = bar - A.BAR0; right = set_arms(q, dz); jp = joint_pts(q); jp = {k: v + np.array([0, 0, dz]) for k, v in jp.items()}
    out = []
    def S(vn, d, **kw):
        p = os.path.join(DST, f'{tag}__{vn}.png'); sc.shot(d, p, label=f'{tag}: {label} | bar {bar} | {vn}', **kw); out.append(p)
    S('iso_front', (1, 0.9 * SL, 0.6)); S('side', (0.001, SL, 0.001)); S('top', (0.001, 0.001, 1), up=(1, 0, 0))
    S('iso_front_right', (1, -0.9 * SL, 0.6))
    for j, sz in (('shoulder', 170), ('elbow', 150), ('wrist', 150)):
        S(j + '_close', (0.8, 1.0 * SL, 0.6), focal=jp[j], scale=sz)
    for a in right: a.SetVisibility(False)
    S('leftarm_inboard', (0.6, -1.0 * SL, 0.55), focal=(jp['shoulder'] + jp['wrist']) / 2, scale=330)
    S('wrist_inboard_close', (0.6, -1.0 * SL, 0.4), focal=jp['wrist'], scale=150)
    for a in right: a.SetVisibility(True)
    return out

if DO_STATIC and (not ONLY or 'static' in ONLY):
    right = set_arms({}, 0.0); jp = joint_pts({})
    for vn, d, kw in STATIC(SL, jp, CB):
        p = os.path.join(DST, f'static_home_mid__{vn}.png'); sc.shot(d, p, label=f'static home, bar {A.BAR0}: {vn}', **kw); pngs.append(p)
for tag, q, bar, label in SCENES:
    if ONLY and tag not in ONLY.split(','): continue
    try: pngs += views(tag, q, bar, label)
    except Exception:
        import traceback; traceback.print_exc(); log('SCENE FAILED', tag)
os.makedirs(os.path.join(DST, 'sheets'), exist_ok=True)
groups = {}
for p in pngs: groups.setdefault(os.path.basename(p).split('__')[0], []).append(p)
for k, ps in groups.items(): sheets(ps, os.path.join(DST, 'sheets', k), cols=3, rows=2)
log('DONE asm pngs', len(pngs))
