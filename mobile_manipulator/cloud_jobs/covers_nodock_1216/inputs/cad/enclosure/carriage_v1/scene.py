"""Meshes for the CAD checks and renders (cached in cache/scene.pkl, rebuilt when enclosure.py / geom.py change).
Sleeve parts + carriage proxy + column wrap / glow / crown + tub in carriage or robot coordinates; base_v1 enclosure + base/lift STEP meshes;
arms: parked (base_v1 cache, arm STEP 22:17) and forward (cache/arm_forward.npz, arm_forward.step)."""
import os, sys, pickle
import numpy as np
import geom as G
HERE = G.HERE; C = os.path.join(HERE, 'cache'); BV1 = os.path.join(G.ENC, 'base_v1')

def tess(w, tol=0.3, ang=0.25):
    Ps, Ts, n = [], [], 0
    for s in w.vals():
        for so in (s.Solids() or [s]):
            v, t = so.tessellate(tol, ang)
            if not t: continue
            Ps.append(np.array([q.toTuple() for q in v])); Ts.append(np.array(t) + n); n += len(v)
    return np.vstack(Ps), np.vstack(Ts).astype(np.int32)

def build(force=False):
    fn = f'{C}/scene.pkl'; src = max(os.path.getmtime(os.path.join(HERE, f)) for f in ('enclosure.py', 'geom.py'))
    if not force and os.path.exists(fn) and os.path.getmtime(fn) > src: return pickle.load(open(fn, 'rb'))
    import importlib.util as iu
    sp = iu.spec_from_file_location('carriage_enclosure', os.path.join(HERE, 'enclosure.py')); EN = iu.module_from_spec(sp); sp.loader.exec_module(EN)
    S = dict(parts=[], screws=None, carriage=None)
    for name, key, mat, w, ex in EN.sleeve_parts():
        P, T = tess(w); S['parts'].append(dict(name=name, key=key, P=P, T=T, ex=np.array(ex, float)))
    import cadquery as cq
    def merge(ws):
        Ps, Ts, n = [], [], 0
        for w in ws:
            P, T = tess(w); Ps.append(P); Ts.append(T + n); n += len(P)
        return np.vstack(Ps), np.vstack(Ts)
    S['screws'] = merge(EN.screws()); S['carriage'] = merge(EN.carriage()); S['rollers'] = merge(EN.rollers()); S['payload'] = merge(EN.payload())
    wrap, glow, crown = EN.column(); S['wrap'] = tess(wrap); S['glow'] = tess(glow); S['crown'] = tess(crown); S['tub'] = tess(EN.tub())
    pickle.dump(S, open(fn, 'wb')); return S

def base_v1():
    """base_v1 enclosure meshes (its own cache) + base / wheels / lift_fixed STEP meshes."""
    sys.path.insert(0, BV1)
    cwd = os.getcwd(); os.chdir(BV1)
    try:
        import mesh as BM
        E = BM.enc(); Mx = BM.mech()
    finally:
        os.chdir(cwd)
    return E, Mx

def arm(which):
    if which == 'parked':
        z = np.load(os.path.join(BV1, 'cache', 'arm.npz'))
    else:
        z = np.load(os.path.join(C, 'arm_forward.npz'))
    P, T, Sx, B = z['P'].astype(float), z['T'], z['S'], z['B']
    bar = [i for i, b in enumerate(B) if 630 < b[3] - b[2] < 640 and 35 < b[5] - b[4] < 45]
    keep = np.ones(len(B), bool)
    if bar: keep[bar] = False                                  # the crossbar is in the arm STEP: drawn by the carriage proxy instead
    btop = float(B[bar[0]][5]) if bar else float(B[:, 4].min())   # forward STEP: left arm only, JB spacers stand on the bar top
    P = P - [0, 0, btop]; T = T[keep[Sx]]
    if not bar:                                                   # add the right arm as the mirror image (render / check only)
        P2 = P * [1, -1, 1]; T = np.vstack([T, T[:, ::-1] + len(P)]); P = np.vstack([P, P2])
    return P, T                                                   # carriage coordinates (z from the bar top)

def samples(P, T, step=3.0):
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; A = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    n = int(A.sum() / step ** 2) + 1; rng = np.random.default_rng(0); i = rng.choice(len(T), n, p=A / A.sum())
    u, v = rng.random(n), rng.random(n); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]
    return np.vstack([P[np.unique(T)], a[i] + u[:, None] * (b[i] - a[i]) + v[:, None] * (c[i] - a[i])])
