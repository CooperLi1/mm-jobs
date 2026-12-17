"""Cable clearance from part point clouds (numpy / scipy, runs on the desk Mac in under a minute). Input: clouds.npz from sweep_all_v2b.py (link|kind|name), loop shapes diag/loops/*.npz.
Gap = distance from the cable centre line to the part surface minus the cable radius (point spacing 1 mm: reads up to 0.1 high).
Every fixed run and loop is checked in its own link frame with the NEXT joint at 8 steps and the PREVIOUS joint at 8 steps. Hits where the bare arm is already in self-collision are dropped.
usage: cable_fast.py clouds.npz [max gap to list]"""
import sys, os, glob, math, itertools, collections, numpy as np
from scipy.spatial import cKDTree
H = '/Users/yl526/helpfulcad/mobile_manipulator/cad/v2_arm_r14'; Z = np.load(sys.argv[1]); LIM = float(sys.argv[2]) if len(sys.argv) > 2 else 1.5
C = {}
for k in Z.files: l, kd, n = k.split('|', 2); C[n] = (int(l), kd, Z[k].astype(float))
T = {n: cKDTree(c[2]) for n, c in C.items()}
Z2, X3, Z3, X4, Z4, X5 = 162.2, 264., 162.2, 509., 292.2, 595.
AX = {1: ((0, 0, 0), (0, 0, 1)), 2: ((0, 0, Z2), (0, -1, 0)), 3: ((X3, 0, Z3), (0, -1, 0)), 4: ((X4, 0, Z4), (0, -1, 0)), 5: ((X5, 0, 0), (0, 0, 1)), 6: ((0, 0, Z4), (1, 0, 0))}
QR = {1: (-90, 155), 2: (-10, 186), 3: (-181.5, 5), 4: (-90, float(os.environ.get('Q4MAX', 92))), 5: (-90, 90), 6: (-135, 135)}      # q4 -90: the firmware limit
def rot(j, d):
    p, a = np.array(AX[j][0], float), np.array(AX[j][1], float); t = math.radians(d); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); R = np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K; return R, p - R @ p
def fk(l, q):
    R, t = np.eye(3), np.zeros(3)
    for j in range(l, 0, -1):
        if q.get(j): r, s = rot(j, q[j]); t = r @ t + s; R = r @ R
    return R, t
def u_(v): return v / np.linalg.norm(v)
def fil(P, Rr):
    Q = [np.array(p, float) for p in P]; o = [Q[0]]; rs = []
    for i in range(1, len(Q) - 1):
        a, b, c = Q[i - 1], Q[i], Q[i + 1]; u, v = u_(b - a), u_(c - b); th = math.acos(np.clip(u @ v, -1, 1))
        if th < .02: o.append(b); continue
        la, lc = np.linalg.norm(b - a) * (1 if i == 1 else .5), np.linalg.norm(c - b) * (1 if i == len(Q) - 2 else .5); rr = min(Rr, min(la, lc) / math.tan(th / 2)); rs.append(round(float(rr), 1))
        p0 = b - u * rr * math.tan(th / 2); w = u_(v - (v @ u) * u); cc = p0 + w * rr; o += [cc + rr * (-w * math.cos(k / 8 * th) + u * math.sin(k / 8 * th)) for k in range(9)]
    return np.array(o + [Q[-1]]), rs
def dens(x, h=.8):
    o = []
    for a, b in zip(x[:-1], x[1:]): n = max(1, int(np.linalg.norm(b - a) / h)); o.append(a + (b - a) * np.arange(n)[:, None] / n)
    return np.vstack(o + [x[-1:]])
pol = lambda r, t, z: (r * math.cos(math.radians(t)), r * math.sin(math.radians(t)), z)
FIX = {}
for k, (n, (x, y), z) in enumerate((('USB', (-76.5, -66), 27.8), ('AC1', (-76.5, -73.5), 34.1), ('AB1', (-68.5, -73.5), 40.4), ('AA2', (-64, -82), 46.7))):      # lowest = nearest the way out, so no lead crosses a riser
    FIX['rise ' + n] = (0, 6.2, [(x, y, -5), (x, y, z), pol(138, 183, z), pol(138, 170, z)], 19)
    x1, y1, y2, z2, x2 = ((-71.3, -55.3, -31.4, 89.7, -68.6), (-73.3, -33.0, -43.2, 74.4, -77.3), (-73.4, -33.9, -26.9, 96.6, -74.2), (-75.7, -19.4, -25.8, 80.0, -84.4))[k]
    b = ((-75.2, -69.2), (-68.8, -69.2), (-68.8, -62.8), (-75.2, -62.8))[(2, 1, 3, 0)[k]]      # found by search (opt2): up past the B1 base edge (x -66), inside the tray rim (r < 85 below z 57), no crossings, R 19
    FIX['drum up ' + n] = (1, 6.2, [pol(76.4, 183, z), (x1, y1, z + 1), (x2, y2, z2), (*b, 112), (*b, 128)], 19)
FIX['AB1 to J3-A'] = (2, 6.2, [(150, -46, 183), (166, -40, 177), (178, -17.8, 162.2), (190.3, -17.8, 162.2)], 20)
FIX['AC1+USB to J3 tie'] = (2, 12.4, [(150, -46, 183), (166, -46, 169), (166, 32.4, 155), (220, 32.4, 120), (220, 32.4, 162.2)], 25)
FIX['J3 tie to Y'] = (3, 12.4, [(316.3, 32.4, 214.5), (347, 32.4, 226), (262, -8, 322), (317, -8, 322)], 25); FIX['Y body'] = (3, 11., [(317, -8, 322), (377, -8, 322)], 25)
FIX['Y to J5 tie'] = (3, 6.2, [(377, -5, 324), (385, -2, 324), (394, -1, 322)], 19); FIX['Y to J6 tie'] = (3, 6.2, [(377, -11, 324), (385, -14, 324), (394, -15, 322)], 19)
FIX['AB2 to J4-A'] = (3, 6.2, [(300, 34, 270), (326, 34, 296), (400, 4, 292.2), (436.3, 4, 292.2)], 25); FIX['J6 lead B4 tie'] = (4, 6.2, [(545, -24, 258), (547.5, -24, 249)], 19)
FIX = {}; exec(open(os.environ['FIXF']).read()) if os.environ.get('FIXF') else None
st = lambda j, n: sorted({0., *map(float, QR[j]), *np.linspace(*QR[j], n).round(1).tolist()})
items = []                                             # name, link, d, centre line, own-joint pose
for n, (L, d, p, r) in FIX.items(): x, rs = fil(p, r); items.append((n, L, d, dens(x), {})); print('FIX', n, 'R', rs, 'length', round(float(np.linalg.norm(np.diff(x, axis=0), axis=1).sum())))
for f in sorted(glob.glob(os.environ.get('LOOPG', '/nonexistent/*.npz'))):
    z = np.load(f); n = 'loop ' + os.path.basename(f)[:-4]; j = int(z['joint']); d = {'loop J2': 13.4, 'loop J3': 12.4}.get(n, float(z['d']))
    for q, x in zip(z['q'], z['pts']):
        if q < QR[j][0] - .1: continue
        for dz in ([-3.2, 3.1, 9.4, 15.7] if j == 1 else [0]): items.append((n, j - 1, 6.2 if j == 1 else d, dens(x + np.array([0, 0, dz])), {j: float(q)}))
R = {}; SC = {}
def selfhit(q):
    k = tuple(sorted(q.items()))
    if k not in SC:
        near = [n for n, c in C.items() if c[1] in ('bracket', 'motor', 'proxy', 'bought')]; SC[k] = False
        for a, b in itertools.combinations(near, 2):
            la, lb = C[a][0], C[b][0]
            if abs(la - lb) < 2: continue
            if la > lb: a, b, la, lb = b, a, lb, la
            Ra, ta = fk(la, q); Rb, tb = fk(lb, q); X = ((C[b][2][::25] @ Rb.T + tb) - ta) @ Ra
            if T[a].query(X, distance_upper_bound=3.)[0].min() < 1.5: SC[k] = True; break
    return SC[k]
for n, L, d, x, own in items:
    j = L + 1 if not own else next(iter(own)); poses = [own] if own else [{}] + [{j: a} for a in st(j, 8)] if j <= 6 else [{}]
    ex = [{}] + ([{L: a} for a in st(L, 8)] if L else []) + ([{j + 1: a} for a in st(j + 1, 4)] if j < 6 else [])
    if os.environ.get('COMBO') and L in (3, 4):
        def q2s(a): return [0.] if a >= -155 else ([120., 186.] if a >= -175 else [130., 186.])
        Q4 = [own[4]] if 4 in own else st(4, 6)
        cmb = [{2: c, 3: a, 4: b} for a in st(3, 8) for b in Q4 for c in q2s(a)]
        cmb = [d for d in cmb if not (d[3] < -105 and d[4] < 0)]          # A11 (|q5| <= 60 handled below)
        ex = ex + [{k: v for k, v in d.items() if not (k == 4 and 4 in own)} for d in cmb]
    for p in poses:
        for e in ex:
            q = {**p, **e}
            if q.get(3, 0) < -105 and (q.get(4, 0) < 0 or abs(q.get(5, 0)) > 60): continue
            if q.get(3, 0) < -155 and q.get(2, 0) < 120: continue
            if q.get(4, 0) > QR[4][1] + .01: continue
            RL, tL = fk(L, q); X = x @ RL.T + tL
            for m, (l, kd, c) in C.items():
                Rm, tm = fk(l, q); Y = (X - tm) @ Rm; i = T[m].query(Y, distance_upper_bound=d / 2 + LIM)[0]; g = i.min() - d / 2
                if g < LIM:
                    if abs(l - L) >= 2 and g < .5 and selfhit(q): continue
                    r = R.setdefault((n, m), [99, None, 0]); r[2] += g < -.3
                    if g < r[0]: r[0] = round(float(g), 1); r[1] = {k: v for k, v in q.items() if v}; r.append(Y[i.argmin()].round(0).tolist())
for (n, m), r in sorted(R.items(), key=lambda t: t[1][0]): print('GAP', f'{n} | {m}', r[0], 'at', r[1], 'poses inside', int(r[2]), 'spot', r[-1])
S = [(a, b) for a, b in itertools.combinations([i for i in items if i[0].startswith(('rise', 'drum'))], 2) if a[1] == b[1]]
for a, b in S:
    v = cKDTree(a[3]).query(b[3])[0].min() - 6.2
    if v < -.15: print('LEADS', a[0], b[0], round(float(v), 1))
print('DONE')
