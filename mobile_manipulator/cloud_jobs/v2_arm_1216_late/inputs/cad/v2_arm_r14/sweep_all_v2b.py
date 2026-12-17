"""Every moving pair (neighbouring links included), exact ends of every range (C188). Point clouds find the close poses, OCC gives the exact gap.
links k/k+1: joint k+1 every 3 deg + min, 0, max.  k/k+2: two joints.  k/k+3: three joints (coarser).  Farther pairs = folding the arm onto its own base: planner / self-collision model."""
import os, sys, json, itertools, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); os.environ['LIB'] = '1'; g = {'__file__': os.path.join(HERE, 'arm_v2b.py'), '__name__': 'arm_lib'}
try: exec(compile(open(g['__file__']).read(), g['__file__'], 'exec'), g)
except SystemExit: pass
import numpy as np
from scipy.spatial import cKDTree
P, cyl, posed_one, dist, cq, AXES = (g[k] for k in ('P', 'cyl', 'posed_one', 'dist', 'cq', 'AXES'))
B = {k: (v[0], v[1], v[2]) for k, v in P.items() if v[2] not in ('keepout', 'spring', 'screw')}; B['GRIP'] = (g['GRIP_REAL'], 6, 'proxy')
for k, v in P.items():
    if v[2] == 'screw': B[k] = (v[0], v[1], 'screw')
for n, l in (('LT', 0), ('LD', 1)):
    p = os.path.join(HERE, 'out_loops', n + '_L.step')
    if os.path.exists(p): B[n] = (cq.importers.importStep(p).val(), l, 'print')
RNG = {1: (-90, 155), 2: (-10, 186), 3: (-181.5, 5), 4: (-88, 92), 5: (-90, 90), 6: (-135, 135)}
def ax(j, st):
    a, b = RNG[j]; return sorted({float(a), 0.0, float(b)} | {float(v) for v in np.arange(math.ceil(a / st) * st, b, st)})
def cloud(s, h=1.5):
    vs, ts = s.tessellate(0.3, 0.3); v = np.array([(p.x, p.y, p.z) for p in vs]); out = [v]
    for a, b, c in ts:
        A, B_, C = v[a], v[b], v[c]; n = int(max(np.linalg.norm(A - B_), np.linalg.norm(B_ - C), np.linalg.norm(A - C)) / h) + 1
        if n < 2: continue
        i, j = np.meshgrid(range(n + 1), range(n + 1)); m = i + j <= n; i, j = i[m] / n, j[m] / n
        out.append(A + i[:, None] * (B_ - A) + j[:, None] * (C - A))
    o = np.vstack(out); return np.unique(np.round(o / (h / 2)), axis=0) * (h / 2)
C = {k: cloud(v[0]) for k, v in B.items()}; print('clouds', sum(map(len, C.values())), flush=True)
for k, v in list(P.items()) + [(f, None) for f in ('CV_SH', 'CV_UAR', 'CV_FAR')]:      # clouds for cable_fast.py (runs on the desk Mac, no CAD)
    if v is None:
        q_ = os.path.join(HERE, 'out_cov', k + '.step')
        if os.path.exists(q_): B[k] = (cq.importers.importStep(q_).val(), dict(CV_SH=1, CV_UAR=2, CV_FAR=3)[k], 'cover')
CF = {k: np.unique(np.round(cloud(v[0], 1.0) / 0.5), axis=0).astype(np.float32) * 0.5 for k, v in B.items()}
np.savez_compressed(os.path.join(HERE, 'out', 'clouds.npz'), **{f'{B[k][1]}|{B[k][2]}|{k}': c for k, c in CF.items()}); print('clouds saved', flush=True)
for k in [k for k in B if B[k][2] == 'cover']: del B[k]
if os.environ.get('CLOUDS_ONLY'): sys.exit(0)
def rot(j, d):
    p, a = AXES[j]; p, a = np.array(p, float), np.array(a, float); t = math.radians(d); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    R = np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K; return R, p - R @ p
def tf(js, qs):                                        # link la fixed; moving link frame = product of the joint turns
    R, t = np.eye(3), np.zeros(3)
    for j, d in zip(js, qs): r, s = rot(j, d); t = R @ s + t; R = R @ r
    return R, t
T = {k: cKDTree(c) for k, c in C.items()}; BB = {k: (c.min(0), c.max(0)) for k, c in C.items()}; res = []; t0 = time.time()
for span, steps in ((1, (3,)), (2, (10, 10)), (3, (30, 20, 30))):
    for la in range(0, 7 - span):
        js = list(range(la + 1, la + span + 1)); grid = list(itertools.product(*[ax(j, s) for j, s in zip(js, steps)]))
        A = [k for k in B if B[k][1] == la]; M = [k for k in B if B[k][1] == la + span]; best = {}
        for q in grid:
            R, t = tf(js, q)
            for m in M:
                X = None; lo, hi = BB[m]; cs = np.array(list(itertools.product(*zip(lo, hi)))) @ R.T + t; l2, h2 = cs.min(0), cs.max(0)
                for a in A:
                    if np.any(BB[a][0] - h2 > 6) or np.any(l2 - BB[a][1] > 6): continue
                    if X is None: X = C[m] @ R.T + t
                    d = T[a].query(X, distance_upper_bound=6.0)[0].min()
                    if d < 5: best.setdefault((a, m), []).append((float(d), q))
        for (a, m), L in best.items():
            L.sort(); n = sum(1 for d, q in L if d < 1.2); ex = []
            for d, q in L[:1] + [x for x in L if x[1] == tuple(0.0 for _ in js)][:1]:
                qd = dict(zip(js, q)); ex.append((round(dist(B[a][0], posed_one(B[m][0], la + span, qd)), 2), q))
            res.append(dict(span=span, a=a, b=m, ka=B[a][2], kb=B[m][2], gap=ex[0][0], at=ex[0][1], home=ex[-1][0] if len(ex) > 1 else None, close=n, of=len(grid), poses=[q for d, q in L if d < 1.2][:400]))
        print('links', la, la + span, 'pairs near', len(best), round(time.time() - t0), 's', flush=True)
        json.dump(res, open(os.path.join(HERE, 'out', 'sweep_all.json'), 'w'))
for s in (1, 2, 3):
    print('== span', s)
    for r in sorted((r for r in res if r['span'] == s), key=lambda r: r['gap']):
        if r['gap'] < 3: print('SW', r['a'], r['b'], 'gap', r['gap'], 'at', r['at'], 'home', r['home'], 'close', r['close'], '/', r['of'])
print('SWEEP_DONE')
