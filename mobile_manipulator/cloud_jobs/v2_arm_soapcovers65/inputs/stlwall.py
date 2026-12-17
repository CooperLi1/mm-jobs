"""STL wall probe (job 65, Astra finding 8). numpy only.
For N points spread by area over a binary STL: a ray from the surface point along the inward normal; the first triangle it meets gives the plastic thickness there.
Only pairs of faces that are close to parallel count as a WALL (the exit face's outward normal within PAR_DEG of the ray): a fillet, chamfer or sharp edge thins to
zero by nature and is not a wall. Gate: no wall reading under NEED (0.75 for the 0.8 skins; an 0.01 STL reads a 0.8 skin 0.78 .. 0.80).
Run alone: python3 stlwall.py <a.stl> [more.stl]     (prints one STLWALL line per file; exit 0 always: the caller gates)"""
import sys, struct, json
import numpy as np
NEED, PAR_DEG, NPTS, REACH, SEED = 0.75, 25.0, 4000, 3.0, 17
def load(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[80:84])[0]
    assert len(b) == 84 + 50 * n, 'not a binary STL: %s' % p
    a = np.frombuffer(b, dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]), count=n, offset=84)
    return np.array(a['v'], dtype=np.float64)
def probe(T, npts=NPTS, need=NEED, par_deg=PAR_DEG, reach=REACH, seed=SEED, skip=()):
    """skip: boxes [xmin, xmax, ymin, ymax, zmin, zmax] of declared non-wall features (crush ribs): readings that start inside one are counted apart, not gated"""
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; e1, e2 = b - a, c - a; nn = np.cross(e1, e2); ar = np.linalg.norm(nn, axis=1); ok = ar > 1e-12
    vol = float(np.einsum('ij,ij->i', a, np.cross(b, c)).sum() / 6.0); sgn = 1.0 if vol >= 0 else -1.0          # outward normals whatever the winding
    N = np.zeros_like(nn); N[ok] = nn[ok] / ar[ok, None] * sgn
    rng = np.random.default_rng(seed); pick = rng.choice(len(T), size=npts, p=ar / ar.sum()); u, v = rng.random(npts), rng.random(npts); m = u + v > 1; u[m], v[m] = 1 - u[m], 1 - v[m]
    P = a[pick] + e1[pick] * u[:, None] + e2[pick] * v[:, None]; D = -N[pick]
    lo, hi = T.min(1), T.max(1); cpar = np.cos(np.radians(par_deg)); th = np.full(npts, np.nan); par = np.zeros(npts, bool)
    for i in range(npts):
        o = P[i] + D[i] * 1e-4; q = o + D[i] * reach; smin, smax = np.minimum(o, q), np.maximum(o, q)
        k = np.nonzero(np.all((hi >= smin) & (lo <= smax), axis=1))[0]; k = k[k != pick[i]]
        if not len(k): continue
        pv = np.cross(D[i], e2[k]); det = np.einsum('ij,ij->i', e1[k], pv); g = np.abs(det) > 1e-12; k, pv, det = k[g], pv[g], det[g]
        tv = o - a[k]; uu = np.einsum('ij,ij->i', tv, pv) / det; qv = np.cross(tv, e1[k]); vv = (qv @ D[i]) / det; tt = np.einsum('ij,ij->i', e2[k], qv) / det
        h = (uu >= -1e-9) & (vv >= -1e-9) & (uu + vv <= 1 + 1e-9) & (tt > 1e-6) & (tt <= reach)
        if not h.any(): continue
        j = int(np.argmin(np.where(h, tt, np.inf))); th[i] = tt[j] + 1e-4; par[i] = float(N[k[j]] @ D[i]) >= cpar
    sk = np.zeros(npts, bool)
    for bx in skip: sk |= (P[:, 0] >= bx[0]) & (P[:, 0] <= bx[1]) & (P[:, 1] >= bx[2]) & (P[:, 1] <= bx[3]) & (P[:, 2] >= bx[4]) & (P[:, 2] <= bx[5])
    wall = par & np.isfinite(th) & ~sk; low = wall & (th < need); w = th[wall]
    out = dict(triangles=int(len(T)), points=int(npts), wall_readings=int(wall.sum()), no_face_within_reach=int(np.isnan(th).sum()), not_parallel_skipped=int((np.isfinite(th) & ~par).sum()), need=need, parallel_within_deg=par_deg, in_declared_non_wall_boxes=int(sk.sum()), under_need_in_those_boxes=int((sk & par & np.isfinite(th) & (th < need)).sum()),
               min_wall=round(float(w.min()), 3) if len(w) else None, under_need=int(low.sum()), share_0p75_to_0p85=round(float(((w >= 0.75) & (w < 0.85)).mean()), 3) if len(w) else None,
               histogram_under_1p3={'%.2f' % x: int(((w >= x) & (w < x + 0.05)).sum()) for x in np.arange(0.0, 1.3, 0.05)})
    idx = np.nonzero(low)[0]; idx = idx[np.argsort(th[idx])][:12]
    out['lowest'] = [dict(wall=round(float(th[i]), 3), at=[round(float(x), 2) for x in P[i]], inward=[round(float(x), 2) for x in D[i]]) for i in idx]
    out['ok'] = bool(len(w) > npts // 4 and not low.any()); return out
if __name__ == '__main__':
    for p in sys.argv[1:]:
        r = probe(load(p)); print('STLWALL', p.split('/')[-1], json.dumps(r), flush=True)
