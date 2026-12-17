"""Exact (BRep) interference screen per pose for the 12-17 visual review. Run from cad/v2_arm/arm_covers:
   VJ=... SBB=... python3 -u check_asm.py <out dir>
Per scene: left arm items (metal, motors, gripper, covers, screws) vs body solids (lift, placed carriage, covers26 r5, C4), left arm vs right arm,
and covers vs arm items on OTHER links. HIT = common volume > 0.5 mm3; NEAR = no overlap but gap < 2.0 mm. Link-0 items touching
the carriage are reported apart (mounting contact by design). Base / wheel meshes (npz) are not BRep and are not checked."""
import os, sys, json, time
import numpy as np
import cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asm_load as A
from scenes import SCENES
DST = sys.argv[1]; os.makedirs(DST, exist_ok=True); log = A.log
LIMIT = float(os.environ.get('CHECK_MIN', 95)) * 60
off, _ = A.placement()
items = [(n, s, li, k) for n, s, li, k in A.arm_items() if k not in ('rotor', 'spring', 'loop')]
body = A.body_items(); bbb = [A.bb(s) for _, s, _, _ in body]
def vol(a, b):
    c = BRepAlgoAPI_Common(a.wrapped, b.wrapped); c.Build()
    if not c.IsDone(): return -1.0
    p = GProp_GProps(); BRepGProp.VolumeProperties_s(c.Shape(), p); return p.Mass()
def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped); d.Perform(); return d.Value() if d.IsDone() else -1.0
def gap(a, b): return max(a[0] - b[3], b[0] - a[3], a[1] - b[4], b[1] - a[4], a[2] - b[5], b[2] - a[5])
rows = []; t0 = time.time()
def rec(**r): rows.append(r); print('ROW', json.dumps(r), flush=True)
for tag, q, bar, label in SCENES:
    if time.time() - t0 > LIMIT: log('TIME LIMIT: stopped before', tag); break
    dz = bar - A.BAR0; ts = time.time()
    L = []; R = []
    for n, s, li, k in items:
        ps = A.posed_one(s, li, q)
        L.append((n, ps.translate(cq.Vector(off[0], off[1], off[2] + dz)), li, k))
        R.append((n, ps.mirror('XZ').translate(cq.Vector(off[0], -off[1], off[2] + dz)), li, k))
    Lb = [A.bb(s) for _, s, _, _ in L]; Rb = [A.bb(s) for _, s, _, _ in R]
    nh = 0
    for i, (n, s, li, k) in enumerate(L):
        for j, (bn, bs, grp, mv) in enumerate(body):
            b = bbb[j] + (np.array([0, 0, dz, 0, 0, dz]) if mv else 0)
            if gap(Lb[i], b) > 2.0: continue
            bsh = bs.translate(cq.Vector(0, 0, dz)) if mv and dz else bs
            v = vol(s, bsh)
            if v > 0.5:
                rec(scene=tag, kind='HIT' if li > 0 else 'link0_contact', arm=n, link=li, other=bn, group=grp, mm3=round(v, 1)); nh += 1
            elif k == 'cover' or li >= 2:
                d = dist(s, bsh)
                if 0 <= d < 2.0: rec(scene=tag, kind='NEAR', arm=n, link=li, other=bn, group=grp, gap=round(d, 2))
    for i, (n, s, li, k) in enumerate(L):
        for j, (n2, s2, l2, k2) in enumerate(R):
            if gap(Lb[i], Rb[j]) > 2.0: continue
            v = vol(s, s2)
            if v > 0.5: rec(scene=tag, kind='HIT_LR', arm=n, link=li, other='R:' + n2, mm3=round(v, 1)); nh += 1
            else:
                d = dist(s, s2)
                if 0 <= d < 2.0: rec(scene=tag, kind='NEAR_LR', arm=n, link=li, other='R:' + n2, gap=round(d, 2))
    for i, (n, s, li, k) in enumerate(L):
        if k != 'cover': continue
        for j, (n2, s2, l2, k2) in enumerate(L):
            if l2 == li or (k2 == 'cover' and j <= i): continue
            if gap(Lb[i], Lb[j]) > 0.5: continue
            v = vol(s, s2)
            if v > 0.5: rec(scene=tag, kind='HIT_SELF', arm=n, link=li, other=n2, other_link=l2, mm3=round(v, 1)); nh += 1
    log('SCENE', tag, 'bar', bar, 'hits', nh, round(time.time() - ts), 's')
json.dump(rows, open(os.path.join(DST, 'interference.json'), 'w'), indent=1)
log('DONE check rows', len(rows))
