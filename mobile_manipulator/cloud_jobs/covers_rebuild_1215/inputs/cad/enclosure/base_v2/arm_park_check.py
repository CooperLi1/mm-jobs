"""base_v2 vs the LIGHT arm (cad/arm_b) at its PARK pose, both arms, lift at the bottom of travel (bar top 384.45) and on its hard stop
(379.65). Park q = (0, 186, -181.5, 92, 0, 0) (cad/assembly ARMCP.park(), coordinator 2026-12-01). Turret + upper: frozen STEPs (out/turret_*,
out/upper_*). Forearm: out/fx_rev12 (NOT frozen), wrist + gripper: current (NOT frozen), arm covers v2: out/covers_v2 (NOT frozen) -> provisional.
Mesh distances (arm parts sampled vs enclosure meshes from cache/enc.pkl); rule for moving parts: gap <= 4 or >= 25.
-> out/arm_park_check.json, renders/arm_park_*.png"""
import os, sys, json, time, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ARMB = os.path.abspath(os.path.join(HERE, '..', '..', 'arm_b'))
sys.path.insert(0, HERE); import mesh as M
sys.path.insert(0, ARMB); os.chdir(ARMB); import assemble as A, pb
import cadquery as cq
from scipy.spatial import cKDTree
C = os.path.join(HERE, 'cache', 'armb'); t0 = time.time()
Q = dict(J1=0.0, J2=186.0, J3=-181.5, J4=92.0, J5=0.0)
FX = os.path.join(ARMB, 'out', 'fx_rev12')
COVER_FRAME = dict(B1='A', T1F='F1', T1R='F1', T2='F1', T3='F1', U1Ba='F2', U1Bb='F2', U1Ta='F2', U1Tb='F2', F1='F3', F2='F3', W1H='F4', W1S='F4', W2='F5')
def tess(path, key, tol=0.6):
    f = os.path.join(C, key + '.npz')
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(path): z = np.load(f); return z['P'], z['T']
    s = A._step(path); v, t = s.tessellate(tol, 0.5); P = np.array([p.toTuple() for p in v], np.float32); T = np.array(t, np.int32)
    np.savez(f, P=P, T=T); return P, T
items = []                                 # (name, frame, P, T, provisional)
for n, lk, sk, Ml, ck, g in A.parts():
    if sk.startswith('forearm_'):
        p = os.path.join(FX, sk + '.step')
        if not os.path.exists(p): print('missing', p); continue
        P, T = tess(p, 'fx12_' + sk); P = A._xf(Ml, P)
    else:
        P, T, _ = A.mesh(sk); P = A._xf(Ml, P)
    items.append((n, lk, np.asarray(P, float), T, g in ('forearm', 'wrist', 'gripper') or sk.startswith('gl:')))
for p in sorted(os.listdir(os.path.join(ARMB, 'out', 'covers_v2'))):
    if not p.endswith('.step'): continue
    k = p.split('_')[0]; fr = COVER_FRAME.get(k)
    if fr is None: continue
    P, T = tess(os.path.join(ARMB, 'out', 'covers_v2', p), 'cv2_' + p[:-5]); items.append(('cover ' + p[:-5], fr, np.asarray(P, float), T, True))
print('arm items', len(items), round(time.time() - t0), 's', flush=True)
E = M.enc(); enc = [(e['name'], e['P'].astype(float), e['T']) for e in E if e['mat'] not in ('DOCK',)]
trees = {n: cKDTree(M.samples(P, T, 2.0)) for n, P, T in enc}
F = A.frames(Q); res = {}; scene = []
for zb in (384.45, 379.65):
    for sgn, side in ((1, 'L'), (-1, 'R')):
        base = A.Tr(pb.J1_X, sgn * pb.J1_Y, zb); Mm = np.diag([1, sgn, 1, 1.0])
        for n, lk, P, T, prov in items:
            W = base @ Mm @ F[lk]; Pw = A._xf(W, P)
            if zb == 384.45: scene.append((Pw, T[:, [0, 2, 1]] if sgn < 0 else T, n))
            S = M.samples(Pw, T, 2.5)
            for en, tr in trees.items():
                d, _ = tr.query(S, distance_upper_bound=80.0); k = int(np.argmin(d))
                if not np.isfinite(d[k]): continue
                key = (en, f'{side} {n}')
                r = res.setdefault(key, dict(min=1e9))
                if d[k] < r['min']: r.update(min=round(float(d[k]), 1), at=[round(float(v), 0) for v in S[k]], bar_top=zb, provisional=prov)
viol = sorted([(v['min'], e, a, v) for (e, a), v in res.items() if 4.0 < v['min'] < 24.95 or v['min'] <= 0.5], key=lambda r: r[0])
near = sorted([(v['min'], e, a) for (e, a), v in res.items()])[:25]
out = dict(q=Q, bar_tops=[384.45, 379.65], sources=dict(turret_upper='cad/arm_b/out (FROZEN)', forearm='cad/arm_b/out/fx_rev12 (provisional)', wrist_gripper='current (provisional)', covers='cad/arm_b/out/covers_v2 (provisional)'),
           nearest=[dict(gap=g, enclosure=e, arm=a) for g, e, a in near], violations=[dict(gap=g, enclosure=e, arm=a, **v) for g, e, a, v in viol])
json.dump(out, open(os.path.join(HERE, 'out', 'arm_park_check.json'), 'w'), indent=1)
for g, e, a in near[:15]: print('%6.1f  %-34s %s' % (g, e[:34], a), flush=True)
print('VIOLATIONS (gap 4..25 or touching):', [(round(g, 1), e[:20], a) for g, e, a, _ in viol] or 'none', flush=True)
np.save(os.path.join(C, 'scene_ok.npy'), np.array([1]))
import pickle; pickle.dump([(P.astype(np.float32), T) for P, T, n in scene], open(os.path.join(C, 'scene.pkl'), 'wb'))
print('DONE', round(time.time() - t0), 's', flush=True)
