"""Pictures for the user's J1 inward-limit choice (V2-J1IN), V2 arm session 2026-12-17. Same model as the J1 check run (cloud 50122987385:
visual_1217 inputs, check_asm placement). LEFT arm posed, RIGHT arm at home. Parts that overlap (HIT rows of that run) drawn red, arm and body.
Run from cad/v2_arm/arm_covers like render_asm.py:  VJ=<job dir> SBB=<sbB inputs> xvfb-run -a python3 -u render_j1in.py <out dir> red_parts.json"""
import os, sys, json
import numpy as np
import vtk
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asm_load as A
from vcommon import Scene, poly_from_shape, poly_from_arrays, transform
DST = sys.argv[1]; os.makedirs(DST, exist_ok=True); log = A.log
RED = json.load(open(sys.argv[2])); RC = (0.85, 0.08, 0.08)
SHOTS = [  # tag, check scene (red parts), q, title
    ('work_q1m50', 'J1_-50_a20_90', {1: -50, 2: 20, 3: -90}, 'Shoulder turned 50 degrees inward, arm working in front (no contact)'),
    ('work_q1m90', 'J1_-90_a20_90', {1: -90, 2: 20, 3: -90}, 'Shoulder turned 90 degrees inward, same arm pose (red = parts that collide)'),
    ('fold_q1m60', 'J1_-60_fold45', {1: -60, 2: 45, 3: -150, 4: 30}, 'Shoulder turned 60 degrees inward, arm folded: first contact (red)'),
]
off, _ = A.placement()
ML = np.eye(4); ML[:3, 3] = off
MIR = np.diag([1.0, -1.0, 1.0, 1.0]); MR = np.eye(4); MR[:3, 3] = off * np.array([1, -1, 1]); MR = MR @ MIR
SL = 1.0 if off[1] > 0 else -1.0
COL = dict(screw=(0.25, 0.25, 0.27), bracket=(0.62, 0.64, 0.68), motor=(0.16, 0.16, 0.18), rotor=(0.35, 0.35, 0.38), proxy=(0.62, 0.66, 0.72), bought=(0.8, 0.62, 0.35),
           spring=(0.55, 0.62, 0.2), print=(0.22, 0.22, 0.24), gripper=(0.55, 0.62, 0.75), cover=(0.96, 0.96, 0.94), loop=(0.30, 0.30, 0.32))   # r2: loop trays were near-red (read as contacts)
BCOL = dict(lift=(0.70, 0.72, 0.75), carriage=(0.80, 0.80, 0.84), cover_body=(0.90, 0.90, 0.92), c4=(0.55, 0.58, 0.62), base=(0.45, 0.47, 0.5), wheels=(0.2, 0.2, 0.22))
arm = []
for nm, s_, li, kind in A.arm_items():
    try: arm.append((nm, li, kind, poly_from_shape(s_, 0.1 if kind == 'cover' else 0.25, 0.3)))
    except Exception as e: log('tess fail', nm, repr(e))
body = A.body_items(); bmesh = {}
for nm, s_, grp, mv in body:
    try: bmesh[nm] = (poly_from_shape(s_, 0.4, 0.4), grp)
    except Exception as e: log('body tess fail', nm, repr(e))
npz = list(A.npz_meshes())
CB = [A.bb(s_) for nm, s_, grp, mv in body if grp == 'carriage']; CB = [[b[0], b[3], b[1], b[4], b[2], b[5]] for b in CB]   # vtk order
out = []
for tag, sc_name, q, title in SHOTS:
    rs = RED.get(sc_name, dict(arm=[], body=[])); ra, rb = set(rs['arm']), set(rs['body'])
    sc = Scene((1800, 1300))
    for nm, (pd, grp) in bmesh.items(): sc.add(pd, RC if nm in rb else BCOL[grp], opacity=0.55 if nm in rb else 1.0, feature=(grp in ('cover_body', 'carriage', 'c4')))   # r2: hit body parts see-through so the arm stays visible
    for nm, Pp, T in npz: sc.add(poly_from_arrays(Pp, T), BCOL[nm], feature=False)
    BND = list(CB)
    for side, M, qq in (('L', ML, q), ('R', MR, {})):
        for nm, li, kind, pd in arm:
            col = RC if (side == 'L' and nm in ra) else COL.get(kind, COL['bracket'])
            tp = transform(pd, M @ A.link_M(li, qq)); sc.add(tp, col, feature=(kind in ('cover', 'bracket')))
            if side == 'L': BND.append(list(tp.GetBounds()))
    for vn, d, kw in (('front_iso', (1, 0.9 * SL, 0.6), dict(bounds=BND, margin=1.12)), ('top', (0.001, 0.001, 1), dict(up=(1, 0, 0), bounds=BND, margin=1.12)),
                      ('front_iso_whole', (1, 0.9 * SL, 0.6), {})):
        txt = vtk.vtkTextActor(); txt.SetInput(title + ('  (from above)' if vn == 'top' else '')); tp = txt.GetTextProperty()
        tp.SetFontSize(30); tp.SetColor(0.08, 0.08, 0.25); tp.SetBackgroundColor(1, 1, 1); tp.SetBackgroundOpacity(0.92); txt.SetPosition(14, 14); sc.ren.AddActor2D(txt)   # r2: own label on a white box
        p = os.path.join(DST, f'{tag}__{vn}.png'); sc.shot(d, p, **kw); sc.ren.RemoveActor2D(txt); out.append(p); log('PNG', p)
log('DONE', len(out))
