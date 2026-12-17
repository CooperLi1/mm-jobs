"""Crown fit / removal sweep (2026-11-30): the crown (+ bonded C2s ring) goes on and comes off STRAIGHT DOWN / UP over everything fixed on the lift top
(lift cameras + brackets, cap, e-stop + C3 bezel, C4 / C4w, coax, C2f / C2r shrouds). A crown point collides when a fixed part lies above it in plan
(within the lift-off height). Method: vertical rays up from every crown mesh vertex + face centroid against the fixed meshes; report the first hit
distance; hits < 200 mm are collisions. Writes out/crown_drop_check.json."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import col, mesh as M
from shroud_check import tri_of

def up_hits(pts, tris, hmax, cell=4.0):
    """vertical ray (+z) from each point: first triangle above it within hmax. xy-bucketed point-in-triangle test (fast for vertical rays)."""
    lo = tris[:, :, :2].min(1); hi = tris[:, :, :2].max(1)
    t = np.full(len(pts), np.inf); idx = np.full(len(pts), -1)
    key = lambda ix, iy: ix * 100003 + iy
    buckets = {}
    for k in range(len(tris)):
        for ix in range(int(np.floor(lo[k, 0] / cell)), int(np.floor(hi[k, 0] / cell)) + 1):
            for iy in range(int(np.floor(lo[k, 1] / cell)), int(np.floor(hi[k, 1] / cell)) + 1): buckets.setdefault(key(ix, iy), []).append(k)
    pc = np.floor(pts[:, :2] / cell).astype(int)
    order = {}
    for j, (ix, iy) in enumerate(pc): order.setdefault(key(ix, iy), []).append(j)
    for kk, js in order.items():
        cand = buckets.get(kk)
        if not cand: continue
        T = tris[cand]; P = pts[js]
        a, b, c = T[:, 0], T[:, 1], T[:, 2]
        v0 = (b - a)[None, :, :2]; v1 = (c - a)[None, :, :2]; v2 = P[:, None, :2] - a[None, :, :2]
        d00 = (v0 * v0).sum(-1); d01 = (v0 * v1).sum(-1); d11 = (v1 * v1).sum(-1); d20 = (v2 * v0).sum(-1); d21 = (v2 * v1).sum(-1)
        den = d00 * d11 - d01 * d01; ok = np.abs(den) > 1e-12; den = np.where(ok, den, 1.0)
        v = (d11 * d20 - d01 * d21) / den; w = (d00 * d21 - d01 * d20) / den; u = 1 - v - w
        inside = ok & (u >= -1e-9) & (v >= -1e-9) & (w >= -1e-9)
        z = u * a[None, :, 2] + v * b[None, :, 2] + w * c[None, :, 2]; dz = z - P[:, None, 2]
        dz = np.where(inside & (dz > 0) & (dz < hmax), dz, np.inf); m = dz.argmin(1); best = dz[np.arange(len(js)), m]
        js = np.array(js); t[js] = best; idx[js] = np.where(np.isfinite(best), np.array(cand)[m], -1)
    return t, idx

def main(lift_h=200.0):
    crown = col.crown().val().fuse(col.cap_ring().val())
    P, T = M.tess(crown, 0.3); pts = np.vstack([P, P[T].mean(1)])
    fixed = dict(C2f=col.shroud('top'), C2r=col.shroud('rear'), C2rw=col.rear_plug(), C4p=col.crown_bracket(1), C4m=col.crown_bracket(-1), C4w=col.rf_bracket(),
                 coax=col.coax_runs(), bezel=col.bezel())
    names, tris = [], []
    for k, v in fixed.items():
        t = tri_of(v); tris.append(t); names += [k] * len(t)
    z = np.load(os.path.join(HERE, 'cache', 'lift.npz')); LP = z['P'].astype(float); LT = z['T']; LS = z['S']; dz = M._lift_dz(z['B'].copy())
    lt = LP[LT] + [0, 0, dz]; c = lt.mean(1); bb = crown.BoundingBox()
    keep = (c[:, 0] > bb.xmin - 5) & (c[:, 0] < bb.xmax + 5) & (np.abs(c[:, 1]) < bb.ymax + 5) & (c[:, 2] > bb.zmin - 5)
    tris.append(lt[keep]); names += [f'lift_solid_{s}' for s in LS[keep]]
    tris = np.concatenate(tris); names = np.array(names)
    e1, e2 = tris[:, 1, :2] - tris[:, 0, :2], tris[:, 2, :2] - tris[:, 0, :2]
    flat = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) > 1e-3; tris, names = tris[flat], names[flat]   # drop vertical triangles (no plan area)
    t, i = up_hits(pts + [0, 0, 0.02], tris, lift_h)
    hit = np.isfinite(t)
    res = dict(rule='crown + C2s lowered / lifted straight; nothing fixed may lie above a crown point within %.0f mm' % lift_h,
               crown_points=int(len(pts)), colliding_points=int(hit.sum()))
    by = {}
    for k in np.where(hit)[0]:
        n = names[i[k]]; e = by.setdefault(n, dict(points=0, min_gap=1e9, x=[1e9, -1e9], y=[1e9, -1e9], z=[1e9, -1e9]))
        e['points'] += 1; e['min_gap'] = min(e['min_gap'], round(float(t[k]), 2))
        for j, a in enumerate('xyz'): e[a] = [round(min(e[a][0], float(pts[k, j])), 1), round(max(e[a][1], float(pts[k, j])), 1)]
    res['by_part'] = by; res['ok'] = not by
    for n, e in by.items(): print(f'  {n:16s}', e)
    json.dump(res, open(os.path.join(HERE, 'out', 'crown_drop_check.json'), 'w'), indent=1)
    print('CROWN_DROP', 'PASS' if res['ok'] else 'FAIL', res['colliding_points'], 'of', res['crown_points'])

if __name__ == '__main__':
    main()
