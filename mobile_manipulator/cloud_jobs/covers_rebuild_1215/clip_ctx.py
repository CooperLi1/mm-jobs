"""Provenance (run on the Mac, not in the cloud): clip the context meshes that light.static / sweep read to the column region, so the job fits the public repo.
Exact for the column checks: light.static samples only triangles whose box touches LIM (the column parts' box) and skips bodies outside a part box;
light.sweep keeps carriage points within each part's x/y box +-2 (all z). Triangles are kept in order (ctx.sample / thin give the same points);
vertices are re-indexed (only unused ones dropped). run.sh checks every rebuilt m_column_*.npz lies >= 30 inside CLIP3 (x/y for CLIPXY)."""
import os, sys, json, numpy as np
MM = '/Users/yl526/helpfulcad/mobile_manipulator'; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'inputs')
COL = (np.array([-136.5, -152.0, 119.0]), np.array([124.0, 152.0, 1436.0])); M = 80.0
CLIP3 = (COL[0] - M, COL[1] + M)
def keep(P, T, xy_only=False):
    A = P[T]; lo, hi = A.min(1), A.max(1); ax = slice(0, 2) if xy_only else slice(0, 3)
    return ((hi[:, ax] >= CLIP3[0][ax]) & (lo[:, ax] <= CLIP3[1][ax])).all(1)
def reindex(P, T):
    u, inv = np.unique(T, return_inverse=True); return P[u], inv.reshape(T.shape).astype(T.dtype)
def save(rel, d):
    f = os.path.join(OUT, rel); os.makedirs(os.path.dirname(f), exist_ok=True); np.savez_compressed(f, **d); print(rel, round(os.path.getsize(f) / 1e6, 1), 'MB')
# ctx.electronics: per-body P%d / T%d, json list kept whole (names); origin-vertex rule (ctx 12-12) preserved: the origin is kept when a kept triangle uses it
z = np.load(os.path.join(MM, 'electrical/packaging/harness/out/mesh_base_optB.npz')); d = {}; nt0 = nt1 = 0
for k in z.files:
    if not k.startswith('P'): continue
    i = k[1:]; P, T = z['P' + i], z['T' + i]; nt0 += len(T)
    T = T[keep(P, T)] if len(T) else T; nt1 += len(T)
    P2, T2 = reindex(P, T) if len(T) else (P[:0], T[:0]); d['P' + i], d['T' + i] = P2, T2
save('electrical/packaging/harness/out/mesh_base_optB.npz', d); print(' triangles', nt0, '->', nt1)
# ctx.basis: P, T, S (body per triangle), B (body boxes, used in names): clip T and S together, keep B whole
for f in ('base.npz', 'wheels.npz'):
    z = np.load(os.path.join(MM, 'cad/enclosure/base_v2/cache', f)); P, T, S, B = z['P'], z['T'], z['S'], z['B']; k = keep(P, T)
    P2, T2 = reindex(P, T[k]); save('cad/enclosure/base_v2/cache/' + f, dict(P=P2, T=T2, S=S[k], B=B)); print(' triangles', len(T), '->', int(k.sum()))
# light.carriage_ctx (sweep, all z): covers26/cache/elec.npz per-body, clip in x/y only
z = np.load(os.path.join(MM, 'cad/enclosure/covers26/cache/elec.npz')); d = {}
for k in z.files:
    if not k.startswith('P'): continue
    i = k[1:]; P, T = z['P' + i], z['T' + i]
    T = T[keep(P.astype(float), T, True)] if len(T) else T
    P2, T2 = reindex(P, T) if len(T) else (P[:0], T[:0]); d['P' + i], d['T' + i] = P2, T2
extra = [k for k in z.files if not k[:1] in 'PT']; d.update({k: z[k] for k in extra})
save('cad/enclosure/covers26/cache/elec.npz', d)
json.dump(dict(CLIP3=[c.tolist() for c in CLIP3], COL=[c.tolist() for c in COL], margin_check=30.0), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'clip_box.json'), 'w'), indent=1)
