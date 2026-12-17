"""2026-12-04 lift INSIDE the printed covers (volume test). Mesh-distance checks (check2) read a pass-through as 0.0 contact and the all-pairs volume check has no
lift body, so a lift part standing inside a cover wall was invisible (seat tab / plate end in the band wall, seat screw heads in the wings). For every cover part:
lift moving-part surface samples (about 1 per mm2, vectorised) within 3 mm of the part surface are classified against the exact solid; samples more than 0.3 mm
inside are clustered (single link 6 mm); r2: 'more than 0.3 inside' = inside at the point and at 6 points 0.3 mm round it and listed. -> out/verify_pen.json"""
import os, json, time, numpy as np, cadquery as cq
import g2 as G, sleeve2 as S, scene2 as SC, carrier3 as C1
from scipy.spatial import cKDTree
from scipy.cluster.hierarchy import fcluster, linkage
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt
from OCP.TopAbs import TopAbs_IN
T0 = time.time(); rng = np.random.default_rng(1)
def samp(tri, step):
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]; A = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1); n = np.ceil(A / step ** 2).astype(int) + 1; i = np.repeat(np.arange(len(tri)), n)
    u, v = rng.random(len(i)), rng.random(len(i)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]
    return np.vstack([a[i] + u[:, None] * (b[i] - a[i]) + v[:, None] * (c[i] - a[i]), tri.reshape(-1, 3)])
LP, LT, LMOV, LBAR = SC.lift(); mov = (LP - [0, 0, LBAR])[LT[LMOV]]
B = [(n.split()[0], w) for n, k, m, w, e in S.parts('B') if m in ('PETG', 'TPU', 'acrylic') and n[:2] != 'GP'] + [('KIT_' + k, w) for k, w in S.camera_kit().items() if k in ('hood', 'mask')] + [('EC1_carrier', C1.carrier())]
R = {}
for nm, w in B:
    b = w.val().BoundingBox(); lo, hi = np.array([b.xmin, b.ymin, b.zmin]), np.array([b.xmax, b.ymax, b.zmax]); m = np.all(mov.max(1) >= lo, 1) & np.all(mov.min(1) <= hi, 1)
    if not m.any(): R[nm] = dict(tested=0, inside_deeper_than_0p3=0, clusters=[]); continue
    lp = samp(mov[m], 1.0); lp = lp[np.all((lp >= lo) & (lp <= hi), 1)]; pp, pt = SC.tess(w, 0.3, 0.3); sp = samp(pp[pt], 1.0); tr = cKDTree(sp); d, _ = tr.query(lp); cand = lp[d < 3.0]
    if len(cand) > 40000: cand = cand[rng.choice(len(cand), 40000, replace=False)]
    ins = []; deep = []; OFF = 0.3 * np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]])
    def IN(c, q): c.Perform(gp_Pnt(float(q[0]), float(q[1]), float(q[2])), 1e-6); return c.State() == TopAbs_IN
    for so in w.solids().vals():
        c = BRepClass3d_SolidClassifier(so.wrapped)
        for q in cand:
            if IN(c, q):
                ins.append(q)
                if all(IN(c, q + o) for o in OFF): deep.append(q)   # r2: DEEP = still inside 0.3 mm away along all 6 axis directions (a point on a face shared with the lift, e.g. the wing top under the seat plate, is not)
    ins = np.array(ins).reshape(-1, 3); deep = np.array(deep).reshape(-1, 3); cl = []
    if nm == 'EC1_carrier' and len(deep):   # the lift's placeholder body RELAY and the old standoffs on the 8 hole axes are replaced by the carrier
        rb = C1.RELAY_BOX; k = (deep[:, 0] > rb[0]) & (deep[:, 0] < rb[1]) & (deep[:, 1] > rb[2]) & (deep[:, 1] < rb[3]) & (deep[:, 2] > rb[4]) & (deep[:, 2] < rb[5])
        for x, z, s_ in C1.OLD_AX: k |= (np.abs(deep[:, 0] - x) < 4.5) & (np.abs(deep[:, 2] - z) < 4.5) & (s_ * deep[:, 1] > 105)
        deep = deep[~k]
    if len(deep) > 1:
        q = deep if len(deep) <= 6000 else deep[rng.choice(len(deep), 6000, replace=False)]; lab = fcluster(linkage(q, 'single'), 6.0, 'distance')
        for i in sorted(set(lab), key=lambda i: -int((lab == i).sum())):
            p = q[lab == i]; cl.append(dict(n=len(p), bbox=[[round(float(v), 1) for v in p.min(0)], [round(float(v), 1) for v in p.max(0)]], deepest=round(float(tr.query(p)[0].max()), 2)))
    elif len(deep) == 1: cl.append(dict(n=1, bbox=[[round(float(v), 1) for v in deep[0]]] * 2))
    R[nm] = dict(tested=len(cand), inside=len(ins), inside_deeper_than_0p3=len(deep), clusters=cl[:25])
    print('t %4.0f s  %-12s tested %6d  inside %5d  deeper than 0.3: %5d  clusters %d' % (time.time() - T0, nm, len(cand), len(ins), len(deep), len(cl)), flush=True)
    for c_ in cl[:25]: print('      ', c_, flush=True)
json.dump(R, open(os.path.join(G.HERE, 'out', 'verify_pen2.json'), 'w'), indent=1)
print('LIFT INSIDE COVERS (samples deeper than 0.3 mm):', {k: v['inside_deeper_than_0p3'] for k, v in R.items() if v['inside_deeper_than_0p3']} or 'none')
