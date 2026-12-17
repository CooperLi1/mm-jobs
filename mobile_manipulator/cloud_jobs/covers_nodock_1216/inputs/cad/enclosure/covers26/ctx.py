"""Context meshes (read only) for the light checks: lift (fixed / moving), base, wheels, base electronics. No CadQuery. Robot frame, mm."""
import os, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); ENC = os.path.dirname(H); ROOT = os.path.abspath(os.path.join(ENC, '..', '..'))
BAR0, LO, HI, OT_LO, OT_HI = 784.45, 384.45, 1184.45, 4.8, 8.0
COVER = ('enclosure', 'cover', 'BF', 'BM', 'BR', 'DM', 'TC1', 'D1', 'spacer', 'LF', 'LS', 'LB')
def lift():
    """[(name, moving, P, T)]; carriage at the cached bar height (shift moving parts by bar - BAR0)"""
    z = np.load(os.path.join(ROOT, 'electrical/carriage/cache/lift.npz')); P, T, S, part, names, mov = [z[k] for k in ('P', 'T', 'S', 'part', 'names', 'moving')]
    out = []; P = P.astype(float)
    for s in range(len(part)):
        t = T[S == s]
        if len(t) and str(names[part[s]]) != 'estop_ring': out.append((str(names[part[s]]), bool(mov[s]), P, t))      # 12-16 night (user-approved): the lift's yellow e-stop ring is replaced by the covers estop_plate (column.py)
    return out
def basis(f):
    z = np.load(os.path.join(ENC, 'base_v2/cache', f)); P, T, S, B = z['P'], z['T'], z['S'], z['B']; o = np.argsort(S, kind='stable'); c = np.searchsorted(S[o], np.arange(len(B) + 1))
    return P, T[o], c, B
def v1_arm_lead(n):
    """True for the V1 arm leads through the old lid bushings (H0 robot lead, U0a wrist USB lead at the H0 riser (251, +-50)).
    Electrical 12-12: on robot #1 (V2 arm) nothing passes there and the lid holes are deleted, so the carriage checks leave them out."""
    return 'cable: H0 ' in n or 'cable: U0a ' in n

def electronics(old=False):
    """[(group, name, P, T)] of the packaging session's base bodies (mesh_base_optB, 2026-12-08)"""
    d = os.path.join(ROOT, 'electrical/packaging/harness/out'); m = json.load(open(os.path.join(d, 'mesh_base_optB.json'))); z = np.load(os.path.join(d, 'mesh_base_optB.npz'))
    out = []
    for i, (g, n) in enumerate(m):      # 12-12: drop triangles that use a vertex at exactly (0, 0, 0): both fan meshes carried one to the origin, and 2 gutter cut-outs had been made for it
        P, T = z['P%d' % i], z['T%d' % i]; o = np.where((P == 0).all(1))[0]
        if len(o): T = T[~np.isin(T, o).any(1)]
        out.append((g, n, P, T))
    return out
def sample(P, T, step=2.0, lim=None):
    """points on the triangles, spacing <= step (lim = (lo, hi) keeps only triangles whose box touches it)"""
    A = np.asarray(P, float)[T]
    if lim is not None:
        k = (A.max(1) >= lim[0]).all(1) & (A.min(1) <= lim[1]).all(1); A = A[k]
    if not len(A): return np.zeros((0, 3))
    L = np.max([np.linalg.norm(A[:, i] - A[:, j], axis=1) for i, j in ((0, 1), (1, 2), (2, 0))], 0); n = np.clip(np.ceil(L / step).astype(int), 1, 400); out = []
    for k in np.unique(n):
        a = A[n == k]; u = np.array([(i, j) for i in range(k + 1) for j in range(k + 1 - i)], float) / k; w = np.c_[u, 1 - u.sum(1)]
        for c in range(0, len(a), max(1, 200000 // len(w))):
            q = np.einsum('kc,ncd->nkd', w, a[c:c + max(1, 200000 // len(w))]).reshape(-1, 3)
            if lim is not None: q = q[((q >= lim[0]) & (q <= lim[1])).all(1)]
            out.append(q)
    return np.vstack(out) if out else np.zeros((0, 3))
