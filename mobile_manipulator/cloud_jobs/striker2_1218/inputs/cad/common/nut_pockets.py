"""Printed hex-nut pocket sizes, one table for every module (USER 2026-12-18: "8.15 on the M5s, 5.65 on the M3s").
Import: sys.path has cad/ -> `from common import nut_pockets as NP`; NP.af('M3') -> 5.65 (TRUE across flats of the cut, no clearance added on top).

Values are the DRAWN across-flats of the pocket (flats on the walls). Do not add + 0.3 to them. Height / depth rules are unchanged
(pocket height = nut thickness + 0.3, LESSONS E-NUTFIT1). M4 / M8 stay at the old AF + 0.3 (not re-tested); M2.5 likewise.

Why a check on the CUT geometry: 2026-12-18 the lift switch mount read nut_af 5.5 + 0.3 = 5.8 in every check, but two mirrored pockets 0.7 apart
merged into one 6.15 / 6.15 / 6.50 pocket (LESSONS E-NUTMERGE1). Run `python cad/common/nut_pockets.py part.stl [...]` (numpy only) on every
exported printed part with nut pockets: each hex pocket must show 3 equal AF values within 0.02 of one row of AF below.
"""
import sys, re, itertools

AF = {'M2.5': 5.3, 'M3': 5.65, 'M4': 7.3, 'M5': 8.15, 'M8': 13.3}      # drawn pocket across flats
NUT_AF = {'M2.5': 5.0, 'M3': 5.5, 'M4': 7.0, 'M5': 8.0, 'M8': 13.0}    # nut nominal (DIN 934 / 985)


def af(size):
    """drawn pocket across flats for 'M3' or 3"""
    return AF[size if isinstance(size, str) else f'M{size:g}']


def _read_stl(p):
    import numpy as np
    b = open(p, 'rb').read()
    if b[:5] == b'solid' and b'facet' in b[:400]:
        return np.array(re.findall(rb'vertex\s+(\S+)\s+(\S+)\s+(\S+)', b), dtype=float).reshape(-1, 3, 3)
    n = int.from_bytes(b[80:84], 'little'); r = np.frombuffer(b[84:84 + 50 * n], dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]); return r['v'].astype(float)


def hex_pockets(path, lo=4.5, hi=14.0, tol=0.02):
    """hex pockets in an STL: 3 pairs of facing flat faces 60 deg apart about one axis. Returns [(centre, [af1, af2, af3])]."""
    import numpy as np
    T = _read_stl(path); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1); m = a > 1e-9
    T, n, a = T[m], n[m] / a[m, None], a[m] / 2
    key = np.round(np.c_[n * 200, (n * T[:, 0]).sum(1) * 20]).astype(int); G = {}
    for i, k in enumerate(map(tuple, key)): G.setdefault(k, []).append(i)
    P = []
    def split(ix):      # coplanar faces of different pockets share a plane key: split each plane group into edge-connected patches
        par = list(range(len(ix))); vk = {}
        def f(i):
            while par[i] != i: par[i] = par[par[i]]; i = par[i]
            return i
        for j, t in enumerate(ix):
            for v in T[t]:
                k = tuple(np.round(v, 3));
                if k in vk: par[f(j)] = f(vk[k])
                else: vk[k] = j
        C = {}
        for j, t in enumerate(ix): C.setdefault(f(j), []).append(t)
        return C.values()
    for ix in [c for g in G.values() for c in split(g)]:
        ix = np.array(ix); A = a[ix].sum()
        if A < 1.0: continue
        nn = n[ix].mean(0); nn /= np.linalg.norm(nn); P.append((nn, (T[ix].mean(1) * a[ix, None]).sum(0) / A, T[ix].reshape(-1, 3)))
    pairs = []
    for (n1, c1, v1), (n2, c2, v2) in itertools.combinations(P, 2):
        if n1 @ n2 > -0.999: continue
        g = n1 @ (c2 - c1)
        if lo <= g <= hi and np.linalg.norm((c2 - c1) - n1 * g) < 8: pairs.append((n1, (c1 + c2) / 2, g, v1, v2))
    out = []
    for p, q, r in itertools.combinations(pairs, 3):
        ns = [abs(p[0] @ q[0]), abs(p[0] @ r[0]), abs(q[0] @ r[0])]
        if max(abs(x - 0.5) for x in ns) > 0.02: continue
        ax = np.cross(p[0], q[0]); ax /= np.linalg.norm(ax)
        if abs(r[0] @ ax) > 0.02: continue
        cs = [x[1] - ax * (x[1] @ ax) for x in (p, q, r)]
        if max(np.linalg.norm(cs[i] - cs[j]) for i, j in ((0, 1), (0, 2), (1, 2))) > 1.0: continue
        wmin = min(np.ptp(v @ np.cross(ax, x[0])) for x in (p, q, r) for v in (x[3], x[4]))
        if wmin < 0.4 * p[2] / 3 ** 0.5: continue      # each flat at least 40 % of a hex side wide: rejects tessellated cylinders
        k = (np.round(p[1], 1).tolist())
        if any(np.allclose(k, o[0], atol=0.3) for o in out): continue
        out.append((np.round(p[1], 2).tolist(), sorted(round(float(x[2]), 3) for x in (p, q, r))))
    return out


def check(path, tol=0.02):
    """True if every hex pocket has 3 equal AF values matching a row of AF; prints each pocket."""
    ok = True
    for c, g in hex_pockets(path):
        size = min(AF, key=lambda k: abs(AF[k] - g[1])); good = g[2] - g[0] <= tol and abs(g[1] - AF[size]) <= tol
        ok &= good; print(f"  {'OK ' if good else 'BAD'} {size} AF {g} at {c}" + ('' if g[2] - g[0] <= tol else '  MERGED / ELONGATED'))
    return ok


if __name__ == '__main__':
    bad = [p for p in sys.argv[1:] if not (print('==', p) or check(p))]
    print('FAIL' if bad else 'PASS', bad); sys.exit(1 if bad else 0)
