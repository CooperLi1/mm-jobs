"""base_v2 meshes: enclosure parts (cache/enc.pkl, rebuilt when enclosure.py / enc_params.py change) and the assembly groups from asm.py load."""
import os, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(HERE, 'cache')

def enc(force=False):
    fn = f'{C}/enc.pkl'; src = max(os.path.getmtime(os.path.join(HERE, f)) for f in ('enclosure.py', 'enc_params.py'))
    if not force and os.path.exists(fn) and os.path.getmtime(fn) > src: return pickle.load(open(fn, 'rb'))
    import enclosure as EN
    out = []
    for p in EN.parts():
        ok = p['shape'].isValid()                                  # BEFORE tessellating: BRepCheck flags the triangulated torus faces (2026-11-30)
        v, t = p['shape'].tessellate(0.3, 0.25)
        out.append(dict(name=p['name'], P=np.array([q.toTuple() for q in v], np.float32), T=np.array(t, np.int32), key=p['key'], mat=p['mat'], ex=p['ex'],
                        vol=p['shape'].Volume(), bb=[p['shape'].BoundingBox().xlen, p['shape'].BoundingBox().ylen, p['shape'].BoundingBox().zlen], valid=ok, com=list(p['shape'].Center().toTuple())))
    for h in EN.hardware():
        v, t = h['shape'].tessellate(0.3, 0.3)
        out.append(dict(name='HW ' + h['name'], P=np.array([q.toTuple() for q in v], np.float32), T=np.array(t, np.int32), key=h['key'], mat='HW', ex=(0, 0, 0), vol=h['shape'].Volume(), bb=None, valid=True, com=list(h['shape'].Center().toTuple())))
    out += shoe_meshes()
    pickle.dump(out, open(fn, 'wb')); return out
def shoe_meshes():
    """electrical dock rev 1.2 guide-shoe stacks (not ours; shown + checked with the enclosure), key 'alu', mat 'DOCK'."""
    import enclosure as EN; o = []
    for i, s in enumerate(EN.dock_shoes()):
        v, t = s.tessellate(0.3, 0.3)
        o.append(dict(name=f'DOCK shoe layer {i}', P=np.array([q.toTuple() for q in v], np.float32), T=np.array(t, np.int32), key='alu', mat='DOCK', ex=(0, 0, 0), vol=s.Volume(), bb=None, valid=s.isValid(), com=list(s.Center().toTuple())))
    return o

GROUPS = ('base', 'wheels', 'lift_fixed', 'lift_moving', 'arms', 'sleeve', 'column')
def mech():
    """group -> (P, T) from asm.py load (current STEPs; lift moving group, sleeve and arms already at the bottom stop)."""
    out = {}
    for g in GROUPS:
        f = f'{C}/{g}.npz'
        if os.path.exists(f): z = np.load(f); out[g] = (z['P'].astype(float), z['T'])
    return out
def mech_solids(g):
    z = np.load(f'{C}/{g}.npz'); return z['P'].astype(float), z['T'], z['S'], z['B']

def samples(P, T, step=3.0, box=None):
    """surface point samples, about one per step^2 of area (area-weighted random, seeded) plus every vertex; optional crop box (lo, hi) by triangle."""
    if box is not None:
        lo, hi = (np.asarray(v, float) for v in box); tri = P[T]; m = np.all((tri.max(1) > lo) & (tri.min(1) < hi), axis=1); T = T[m]
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; A = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    n = int(A.sum() / step ** 2) + 1; rng = np.random.default_rng(0); i = rng.choice(len(T), n, p=A / A.sum()) if A.sum() > 0 else np.zeros(0, int)
    u, v = rng.random(n), rng.random(n); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]
    Q = a[i] + (b[i] - a[i]) * u[:, None] + (c[i] - a[i]) * v[:, None]
    return np.vstack([P[np.unique(T)], Q])
