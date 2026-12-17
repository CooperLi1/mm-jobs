"""Job 64 export + wall probe (new, never ran; it builds no cover: crashes may be fixed freely, the gate number 0.75 may not be changed).
1. Every cover STEP named below that is in <src> is written as a binary STL at 0.01 mm / 0.05 rad (job 59 used 0.05 / 0.3: its hub STL lost 0.23 of a 0.8 skin, Astra 59 finding 7).
2. WALL PROBE on that STL, numpy only: N random points on the mesh (area-weighted), a ray from each along the INWARD normal; the first triangle it meets gives the thickness there.
   A sample counts as a SKIN sample when the face it meets is parallel to the face it left (normals within 26 deg of opposite): two faces of one wall. Other samples (edges, cut
   ends, bosses seen at an angle) are counted but not gated. Gate per part: every skin sample >= 0.75 (0.8 skins; the mesh may lose 0.02).
Run: python3 -u export64.py <src out/soap> <dst stl folder> [N per part, default 4000]. Exit 0 = gate true for every part found, 2 = a part under 0.75, 3 = a part missing."""
import os, sys, json, time
import numpy as np
src, dst = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 4000; os.makedirs(dst, exist_ok=True); t0 = time.time()
PARTS = ('CV1_hub', 'CV1_front', 'CV1_rear', 'CV1_cheek', 'CV2_knuckle_shield'); NEED = 0.75; TOL, ANG = 0.01, 0.05; RAY = 6.0
def tess(path):
    import cadquery as cq
    s = cq.importers.importStep(path).val(); vs, ts = s.tessellate(TOL, ANG); v = np.array([(p.x, p.y, p.z) for p in vs], float); t = np.array(ts, int)
    return s, v[t]                                                  # triangles n x 3 x 3, outward winding (as OCC gives them for a valid solid)
def write_stl(T, path):
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); l = np.linalg.norm(n, axis=1); n = n / np.where(l > 0, l, 1.0)[:, None]
    rec = np.zeros(len(T), dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])); rec['n'] = n; rec['v'] = T
    with open(path, 'wb') as f: f.write(b'job64 export 0.01 / 0.05'.ljust(80, b' ')); f.write(np.uint32(len(T)).tobytes()); f.write(rec.tobytes())
def probe(T, n_s, seed=1):
    A, B, C = T[:, 0], T[:, 1], T[:, 2]; nr = np.cross(B - A, C - A); ar = np.linalg.norm(nr, axis=1) / 2.0; ok = ar > 1e-9; nr = nr / np.where(ok, 2.0 * ar, 1.0)[:, None]
    vol = float(np.einsum('ij,ij->i', A, np.cross(B, C)).sum() / 6.0); sgn = 1.0 if vol > 0 else -1.0     # outward normals if the signed volume is positive
    rng = np.random.default_rng(seed); idx = rng.choice(len(T), size=n_s, p=ar / ar.sum()); u = rng.random(n_s); w = rng.random(n_s); fl = u + w > 1.0; u[fl] = 1.0 - u[fl]; w[fl] = 1.0 - w[fl]
    O = A[idx] + u[:, None] * (B[idx] - A[idx]) + w[:, None] * (C[idx] - A[idx]); D = -sgn * nr[idx]; O = O + D * 1e-4
    lo = T.min(1); hi = T.max(1); E1 = B - A; E2 = C - A; th = np.full(n_s, np.inf); hn = np.zeros((n_s, 3))
    for i in range(n_s):
        o, d = O[i], D[i]; e = o + d * RAY; m = np.all((hi >= np.minimum(o, e) - 1e-6) & (lo <= np.maximum(o, e) + 1e-6), axis=1); m[idx[i]] = False
        if not m.any(): continue
        e1, e2, a = E1[m], E2[m], A[m]; pv = np.cross(d, e2); det = np.einsum('ij,ij->i', e1, pv); g = np.abs(det) > 1e-12; inv = np.where(g, 1.0 / np.where(g, det, 1.0), 0.0)
        tv = o - a; uu = np.einsum('ij,ij->i', tv, pv) * inv; qv = np.cross(tv, e1); vv = (qv @ d) * inv; tt = np.einsum('ij,ij->i', e2, qv) * inv
        h = g & (uu >= -1e-9) & (vv >= -1e-9) & (uu + vv <= 1.0 + 1e-9) & (tt > 1e-6) & (tt <= RAY)
        if h.any(): j = int(np.argmin(np.where(h, tt, np.inf))); th[i] = tt[j] + 1e-4; hn[i] = sgn * nr[m][j]
    skin = np.isfinite(th) & (np.einsum('ij,ij->i', hn, sgn * nr[idx]) < -0.9)
    return O, th, skin, vol * sgn
RES = {}; bad = []; miss = []
for nm in PARTS:
    p = os.path.join(src, nm + '.step')
    if not os.path.exists(p): print('WALLPROBE', nm, 'MISSING STEP', p, flush=True); miss.append(nm); continue
    s, T = tess(p); out = os.path.join(dst, nm + '.stl'); write_stl(T, out); O, th, skin, vol = probe(T, N)
    ts_ = th[skin]; low = np.flatnonzero(skin & (th < NEED)); e = dict(triangles=int(len(T)), stl_bytes=os.path.getsize(out), mesh_vol_mm3=round(vol, 1), step_vol_mm3=round(float(s.Volume()), 1), samples=N, skin_samples=int(skin.sum()), no_hit_within_6=int((~np.isfinite(th)).sum()),
                                                                skin_min=round(float(ts_.min()), 3) if len(ts_) else None, skin_p01=round(float(np.percentile(ts_, 1)), 3) if len(ts_) else None, skin_median=round(float(np.median(ts_)), 3) if len(ts_) else None,
                                                                skin_under_need=int(len(low)), worst=[dict(at=[round(float(c), 1) for c in O[i]], t=round(float(th[i]), 3)) for i in low[np.argsort(th[low])][:8]])
    e['ok'] = bool(len(ts_) >= N // 4 and len(low) == 0 and abs(e['mesh_vol_mm3'] - e['step_vol_mm3']) <= 0.01 * e['step_vol_mm3']); RES[nm] = e
    if not e['ok']: bad.append(nm)
    print('WALLPROBE', nm, e, round(time.time() - t0), 's', flush=True)
json.dump(RES, open(os.path.join(dst, 'wallprobe64.json'), 'w'), indent=1)
print('WALLPROBE gate skin >= %g on the 0.01 / 0.05 STL: %s | under need: %s | missing: %s' % (NEED, bool(not bad and not miss), bad, miss), flush=True)
sys.exit(3 if miss else 2 if bad else 0)
