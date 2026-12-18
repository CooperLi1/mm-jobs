"""Leader (this folder) vs the real follower arm (cad/arm_b, frozen: imported READ ONLY, nothing written there) scaled by LA.S.
Run on the remote Mac:  python compare_follower.py [poses...]   -> out/compare_<tag>_<pose>_<view>.png + out/compare_<tag>.json
The follower is drawn as a translucent orange ghost in the same frame (both frame A: J1 axis at x = y = 0, x fwd, z up).
Numbers: joint-centre and grip-point positions of both, per pose (leader stick axis vs follower grip point x S)."""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
ARMB = os.path.abspath(os.path.join(HERE, '..', '..', 'arm_b'))
poses = sys.argv[1:] or ['zero', 'ready', 'reach']
sys.argv = sys.argv[:1]
import leader_arm as LA
sys.path.insert(0, ARMB)
import assemble as AB
import pb
import numpy as np
import cadquery as cq
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

S = LA.S
def tess(shape, tol):
    vs, fs = shape.tessellate(tol, 0.8)
    return np.array([[v.x, v.y, v.z] for v in vs]), fs

def fol_points(q):
    F = AB.frames(q)
    pts = {'J2': F['J2'][:3, 3], 'J3': F['F3'][:3, 3], 'J4': F['F4'][:3, 3],
           'J5': (F['F5'] @ np.array([pb.D45, 0, 0, 1]))[:3],
           'grip': (F['F5'] @ AB.Rx(q.get('J6', 0.0)) @ np.array([pb.D45 + LA.F_GRIP_PT, 0, 0, 1]))[:3]}
    return {k: (v * S).tolist() for k, v in pts.items()}

def lead_points(q):
    locs = LA.pose_locs(q); out = {}
    for j, li in (('J2', 1), ('J3', 2), ('J4', 3), ('J5', 4)):
        p = LA.J[j]['O']
        a = {'J2': (0, 0, p[2]), 'J3': (p[0], 0, p[2]), 'J4': (p[0], 0, p[2]), 'J5': (p[0], 0, LA.ZJ4)}[j]   # on the arm plane y 0
        v = cq.Vertex.makeVertex(*a).moved(locs[li]); out[j] = [v.X, v.Y, v.Z]
    v = cq.Vertex.makeVertex(LA.XS, 0, LA.ZJ4).moved(locs[6]); out['grip'] = [v.X, v.Y, v.Z]
    return out

report = {}
for pose in poses:
    q = LA.POSES[pose]
    sys.argv = [sys.argv[0], pose]
    placed = LA.main()
    fol = AB.placed(q)
    meshes = []
    for k, (s, li) in placed.items():
        if any(t in k for t in ('m2', 'washer', 'm3', 'nut', 'nyloc', 'magnet', 'spring')):
            continue
        V, F = tess(s, 1.0)
        if len(F):
            col = (0.15, 0.35, 0.85) if (k.startswith('link') and li % 2 == 1) else (0.25, 0.25, 0.28) if k.startswith('link') \
                else (0.85, 0.86, 0.9) if 'tube' in k else (0.1, 0.45, 0.95) if k.endswith('clip') else (0.1, 0.5, 0.2) if 'board' in k \
                else (0.12, 0.12, 0.14) if any(t in k for t in ('shell', 'trigger', 'cap', 'clamp')) else (0.7, 0.7, 0.72)
            meshes.append((V, F, col, 1.0))
    for n, (s, ck, g, lk) in fol.items():
        try:
            V, F = tess(s.scale(S), 2.0)
        except Exception:
            continue
        if len(F):
            meshes.append((V, F, (1.0, 0.55, 0.1), 0.12))
    lp, fp = lead_points(q), fol_points(q)
    err = {k: round(float(np.linalg.norm(np.array(lp[k]) - np.array(fp[k]))), 1) for k in lp}
    report[pose] = dict(q=q, leader=lp, follower_x_S=fp, distance_mm=err)
    print(pose, 'leader-vs-follower distance (mm):', err)
    allv = np.vstack([m[0] for m in meshes if m[3] == 1.0]); lo, hi = allv.min(0), allv.max(0); c = (lo + hi) / 2; r = (hi - lo).max() / 2 * 0.62
    for name, el, az in (('side', 0, -90), ('iso', 25, -60)):
        fig = plt.figure(figsize=(10, 8), dpi=120); ax = fig.add_subplot(111, projection='3d')
        L = np.array([0.4, -0.5, 0.75]); L = L / np.linalg.norm(L)
        for V, F, col, al in meshes:
            T = np.array([V[list(f)] for f in F])
            nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); nn = np.linalg.norm(nrm, axis=1, keepdims=True); nn[nn == 0] = 1
            k = 0.35 + 0.65 * np.abs((nrm / nn) @ L)
            fc = np.clip(np.outer(k, col), 0, 1); fc = np.hstack([fc, np.full((len(fc), 1), al)])
            ax.add_collection3d(Poly3DCollection(T, facecolors=fc, edgecolors='none' if al < 1 else fc, linewidths=0.1, shade=False))
        for nm, P, mk in (('leader', lp, 'o'), ('follower x S', fp, 'x')):
            A = np.array([P[k] for k in ('J2', 'J3', 'J4', 'J5', 'grip')])
            ax.plot(A[:, 0], A[:, 1], A[:, 2], mk + '-', color='k' if mk == 'o' else 'r', lw=1.2, ms=5, label=nm)
        ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
        ax.set_box_aspect((1, 1, 1)); ax.view_init(el, az); ax.set_axis_off(); ax.legend(loc='upper left', fontsize=8)
        ax.set_title('leader %s (solid) vs follower x %.1f (orange ghost)  pose=%s %s  q=%s\nmax point distance %.1f mm'
                     % (LA.TAG, S, pose, name, q, max(err.values())), fontsize=9)
        fig.savefig(os.path.join(LA.OUT, 'compare_%s_%s_%s.png' % (LA.TAG, pose, name)), bbox_inches='tight'); plt.close(fig)
json.dump(report, open(os.path.join(LA.OUT, 'compare_%s.json' % LA.TAG), 'w'), indent=1)
print('done')
