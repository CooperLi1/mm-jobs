"""Meshes for the v2 checks and renders (cached in cache/*.pkl).
Sleeve v2 parts + camera kit (carriage coords); full assembly: lift STEP 02:25 (own cache, fixed / moving split), column_v1 fixed + moving parts
(its mesh.py, read only), base_v1 enclosure + base STEP meshes, arms parked (arm STEP 22:17) and forward."""
import os, sys, pickle, importlib.util
import numpy as np
import g2 as G
HERE = G.HERE; C = os.path.join(HERE, 'cache'); ENC = G.ENC
BV1 = os.path.join(ENC, 'base_v1', 'cache')

def tess(w, tol=0.4, ang=0.3):
    Ps, Ts, n = [], [], 0
    for s in (w.vals() if hasattr(w, 'vals') else [w]):
        for so in (s.Solids() or [s]):
            v, t = so.tessellate(tol, ang)
            if not t: continue
            Ps.append(np.array([q.toTuple() for q in v])); Ts.append(np.array(t) + n); n += len(v)
    return np.vstack(Ps), np.vstack(Ts).astype(np.int64)

def sleeve(v='B', force=False):
    fn = f'{C}/sleeve_{v}.pkl'; src = max(os.path.getmtime(os.path.join(HERE, f)) for f in ('sleeve2.py', 'g2.py'))
    if not force and os.path.exists(fn) and os.path.getmtime(fn) > src: return pickle.load(open(fn, 'rb'))
    import sleeve2 as S
    out = dict(parts=[], kit={})
    for name, key, mat, w, ex in S.parts(v):
        P, T = tess(w); out['parts'].append(dict(name=name, key=key, P=P, T=T, ex=np.array(ex, float)))
    for k, w in S.camera_kit().items():
        P, T = tess(w); out['kit'][k] = (P, T)
    out['frustum'] = tess(S.cam_frustum(), 1.0, 0.5)   # 2026-12-04: PL blank plug deleted (no 'plug' mesh)
    pickle.dump(out, open(fn, 'wb')); return out

def lift():
    """fresh lift STEP (02:25): (P, T, moving-mask per tri, bar-top z of the STEP)."""
    z = np.load(f'{C}/lift.npz'); P, T, S, B = z['P'].astype(float), z['T'].astype(np.int64), z['S'], z['B'].copy()
    up = [b for b in B if b[5] - b[4] > 1000 and 35 < b[3] - b[2] < 45]
    dz0 = G.L.PLATE_TOP_Z - min(b[4] for b in up); P = P + [0, 0, dz0]; B[:, 4:] += dz0
    bar = [i for i, b in enumerate(B) if 590 < b[3] - b[2] < 650 and 30 < b[5] - b[4] < 50][0]; TS = float(B[bar][5])
    mov = np.array([b[4] >= TS - 260 and b[5] <= TS + 120 for b in B])[S]
    return P, T, mov, TS

_col = None
def column():
    global _col
    if _col is None:
        d = os.path.join(ENC, 'column_v2'); sys.path.insert(0, d)
        sp = importlib.util.spec_from_file_location('col_mesh_v2', os.path.join(d, 'mesh.py')); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        sys.path.remove(d); _col = m
    return _col
def column_fixed():
    return [(e['name'], e['P'], e['T']) for e in column().fixed() if e['P'] is not None and 'render' not in e['name']]
def column_moving(bar):
    return [(e['name'], e['P'], e['T']) for e in column().moving(bar)]

def base():
    _v2 = os.path.join(ENC, 'column_v2', 'cache', 'base_v2_enc.pkl')         # review 2026-11-29 CR-2: base_v2 + battery pack
    enc = pickle.load(open(_v2 if os.path.exists(_v2) else f'{BV1}/enc.pkl', 'rb'))
    _b = os.path.join(ENC, 'column_v2', 'cache', 'base.npz'); z = np.load(_b if os.path.exists(_b) else f'{BV1}/base.npz'); Pb, Tb, Sb, Bb = z['P'].astype(float), z['T'].astype(np.int64), z['S'], z['B']
    wh = np.array([150 < b[5] - b[4] < 215 and b[4] < 5 for b in Bb])[Sb]
    return [(e['name'], e['key'], e['P'].astype(float), e['T'].astype(np.int64)) for e in enc if not e['name'].startswith('HW')], (Pb, Tb[~wh]), (Pb, Tb[wh])

def arm(which):
    _b = os.path.join(ENC, 'column_v2', 'cache', 'arm_b_full.npz')             # coordinator 2026-11-29: the CURRENT light arm (arm_b STEP pose)
    if os.path.exists(_b):
        z = np.load(_b); return z['P'].astype(float), z['T'].astype(np.int64)
    if which == 'parked':
        fn = os.path.join(C, 'arm_parked.npz')                     # arm 7.1d STEP (04:04), own cache
        z = np.load(fn if os.path.exists(fn) else f'{BV1}/arm.npz')
    else:
        z = np.load(os.path.join(ENC, 'carriage_v1', 'cache', 'arm_forward.npz'))
    P, T, Sx, B = z['P'].astype(float), z['T'], z['S'], z['B']
    bar = [i for i, b in enumerate(B) if 630 < b[3] - b[2] < 640 and 35 < b[5] - b[4] < 45]
    keep = np.ones(len(B), bool)
    if bar: keep[bar] = False
    btop = float(B[bar[0]][5]) if bar else float(B[:, 4].min())
    P = P - [0, 0, btop]; T = T[keep[Sx]]
    if not bar:
        P2 = P * [1, -1, 1]; T = np.vstack([T, T[:, ::-1] + len(P)]); P = np.vstack([P, P2])
    return P, T

def samples(P, T, step=3.0):
    if len(T) == 0: return np.zeros((0, 3))
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; A = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    n = int(A.sum() / step ** 2) + 1; rng = np.random.default_rng(0); i = rng.choice(len(T), n, p=A / A.sum())
    u, v = rng.random(n), rng.random(n); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]
    return np.vstack([P[np.unique(T)], a[i] + u[:, None] * (b[i] - a[i]) + v[:, None] * (c[i] - a[i])])
