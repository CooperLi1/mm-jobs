"""Cable screen for the cover tap sites (2026-12-14, covers session; user via main: "think abt how covers interact with the wires").
The s18 cable model is exactly the one cable_fast.py uses: the FIX runs (link frame, diameter) and the loops in v2_arm_r14/diag/loops/*.npz.
For each skin, every cable is put into the skin link's frame over the joints between the two links (grid over the firmware ranges, q4 <= 85,
V2-FOLDWRIST: q3 < -140 blocked while q4 < 30). A tap site passes when the cable surface is >= 3 mm from its screw envelope, a d5.7 rod from the
head top (G + T + 1.65 out of the wall face) to the screw tip (t + 2 behind it). Re-picks the spread sites from the feasible ones that pass.
numpy / scipy only (no CAD). Run: python cable_screen.py tap_scan.json [tap_scan_part2.json ...] -> cable_screen.json"""
import os, sys, json, math, itertools, numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); AR = os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14'))
src = open(os.path.join(AR, 'cable_fast.py')).read(); src = src[:src.index('R = {}; SC = {}')]
class _Z: files = []
src = src.replace('Z = np.load(sys.argv[1])', 'Z = _Z()').replace('LIM = float(sys.argv[2]) if len(sys.argv) > 2 else 1.5', 'LIM = 1.5')
CF = {'__file__': os.path.join(AR, 'cable_fast.py'), '_Z': _Z, '__name__': 'cf'}
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, 'cable_fast.py', 'exec'), CF)
items, QR, fk = CF['items'], CF['QR'], CF['fk']
G, T, HEAD_H, HEAD_R, TIP, NEED = 2.6, 1.2, 1.65, 2.85, 2.0, 3.0
SKL = {'CV_YK base': 1, 'CV_YK cheek': 1, 'CV_UAo': 2, 'CV_UAi': 2, 'CV_FAo': 3, 'CV_FAi': 3, 'CV_WC': 4, 'CV_FL': 5, 'CV_WCo': 4, 'CV_WCi': 4}
def allowed(q): return not (q.get(3, 0) < -140 and q.get(4, 0) < 30) and q.get(4, 0) <= 85

def cloud_in(Ls):
    """all cable centre-line points, with radius, in link Ls's frame over the joints between"""
    P, Rr, N = [], [], []
    for n, L, d, x, own in items:
        lo, hi = min(L, Ls), max(L, Ls); js = [j for j in range(lo + 1, hi + 1) if j not in own]
        if len(js) > 2: continue                        # as cable_fast.py: only the joints next to the cable's link (far folds are the arm-level COMBO check)
        steps = 9
        grids = [np.unique(np.r_[0.0, np.linspace(*QR[j], steps)]) for j in js]
        for combo in itertools.product(*grids) if js else [()]:
            q = dict(own); q.update({j: float(v) for j, v in zip(js, combo)})
            if not allowed(q): continue
            Rc, tc = fk(L, q); Rs, ts = fk(Ls, q)
            w = x @ Rc.T + tc; loc = (w - ts) @ Rs          # world -> skin link frame (Rs orthonormal)
            P.append(loc); Rr.append(np.full(len(loc), d / 2)); N += [n] * len(loc)
    return np.vstack(P), np.concatenate(Rr), np.array(N)

def gap(tree, P, Rr, N, at, ax, t):
    a = np.array(at, float); u = np.array(ax, float)
    seg = np.array([a + u * s for s in np.arange(-(t + TIP), G + T + HEAD_H + 1e-6, 0.5)])
    d, i = tree.query(seg, k=64, distance_upper_bound=40.0)
    m = np.isfinite(d)
    if not m.any(): return (1e9, None)
    ii = np.where(m, i, 0); g_ = np.where(m, d - Rr[ii] - HEAD_R, 1e9); k = np.unravel_index(np.argmin(g_), g_.shape)
    return (float(g_[k]), str(N[ii[k]]))


# ---- site rules (main 12-14, K-BENDZONE1): tap centre to the nearest bend centreline >= 20 (.250) / 13 (.187). Sharp-bend model, so the CL is
# taken 1 mm past the perpendicular sheet's INNER face toward the flat (conservative; reproduces the 25.9 of the moved DBL taps).
# Bends as segments (axis 'y'/'z'/'x' plane value, extent on the other in-face axis). + LD drum (link 1, not in the arm model): r 46..73 under the base.
def _seg(v, lo, hi): return (v, lo, hi)
BENDS = {   # skin: [(label, coord index of the plane, CL value, other in-face coord index, extent lo, hi)], need
    'CV_YK base': ([('cheek', 1, -76.2 + 1.0, 0, -66.0, 66.0), ('lip -x', 1, 26.9 - 1.0, 0, -50.0, -14.0), ('lip +x', 1, 26.9 - 1.0, 0, 14.0, 50.0)], 20.0),
    'CV_YK cheek': ([], 20.0),
    'CV_UAo': ([('bottom web', 2, 118.13 + 4.75 + 1.0, 0, 0.0, 248.0)], 13.0),
    'CV_UAi': ([('top web', 2, 206.27 - 4.75 - 1.0, 0, 0.0, 264.0)], 13.0),
    'CV_FAo': ([('top web', 2, 336.2 - 4.75 - 1.0, 0, 240.0, 469.0)], 13.0),
    'CV_FAi': ([('bottom web', 2, 248.2 + 4.75 + 1.0, 0, 352.0, 505.0)], 13.0),
    'CV_WC': ([('outboard leg', 1, 62.65 - 1.0, 2, 247.2, 324.05), ('inboard leg', 1, -48.76 + 1.0, 2, 247.2, 324.05), ('J5 tab', 2, 317.7 - 1.0, 1, -55.11, 69.0)], 20.0),
    'CV_WCo': ([('web', 0, 509.0 + 46.0 - 1.0, 2, 247.2, 324.05)], 20.0),
    'CV_WCi': ([('web', 0, 509.0 + 46.0 - 1.0, 2, 247.2, 324.05)], 20.0),
    'CV_FL': ([('J6 flange', 0, 631.25 - 4.75 - 1.0, 1, -30.0, 30.0)], 13.0),
}
def bend_dist(name, p):
    best = (1e9, None)
    for lab, ci, v, oi, lo, hi in BENDS[name][0]:
        a = abs(p[ci] - v); o = p[oi]; b = 0.0 if lo <= o <= hi else min(abs(o - lo), abs(o - hi))
        d = math.hypot(a, b)
        if d < best[0]: best = (d, lab)
    return best

# FEA hot spots (main 12-14: every tap >= 10 mm from them): masked + unmasked peaks >= 40 % of the part's max masked peak, s17c / s17d / s18 fine runs
import ast as _ast
_HSF = {'B1': 'out_cloud_s17d/out/v2b_B1_s17cf_dbl_tt3.json', 'B2': 'out_cloud_s18_ac/fea/v2b_B2_s17cf_tt3.json',
        'B3': 'out_cloud_s17c/out_B3/v2b_B3_s17cf_tt3.json', 'B4': 'out_cloud_s17c/out_B4/out/fea/v2b_B4_s17cf_tt3.json'}
HSP = {}
for _k, _f in _HSF.items():
    _d = json.load(open(os.path.join(AR, _f))); _pts = []
    for _c in _d['cases'].values():
        for _key in ('masked', 'unmasked'):
            _v = _c.get(_key); _v = _ast.literal_eval(_v) if isinstance(_v, str) else _v
            for _e in (_v or []): _pts.append((_e['peak'], tuple(_e['at']), _key))
    _mx = max(q[0] for q in _pts if q[2] == 'masked'); HSP[_k] = np.array([q[1] for q in _pts if q[0] >= 0.4 * _mx])
PARTOF = {'CV_YK base': 'B1', 'CV_YK cheek': 'B1', 'CV_UAo': 'B2', 'CV_UAi': 'B2', 'CV_FAo': 'B3', 'CV_FAi': 'B3', 'CV_WC': 'B4', 'CV_WCo': 'B4', 'CV_WCi': 'B4', 'CV_FL': 'B5'}
def hs_dist(name, p):
    a = HSP.get(PARTOF[name]); return float(np.min(np.linalg.norm(a - np.array(p), axis=1))) if a is not None and len(a) else 1e9

def site_ok(name, p):
    bd, lab = bend_dist(name, p)
    if bd < BENDS[name][1]: return False, bd, lab
    if name == 'CV_YK base' and 46.0 - 3.5 < math.hypot(p[0], p[1]) < 73.0 + 3.5: return False, bd, 'LD drum below'
    if name == 'CV_YK base' and math.hypot(p[0], p[1]) < 40.0 + 6.0: return False, bd, 'DBL'
    if hs_dist(name, p) < 10.0: return False, bd, 'FEA hot spot'
    if name == 'CV_UAo' and math.hypot(p[0], p[2] - 162.2) < 56.0: return False, bd, 'under B1o (no hex-key reach, arm 12-14)'
    return True, bd, lab

def spread(pts, n):
    if not pts: return []
    A = np.array(pts); pick = [int(np.argmax(np.linalg.norm(A - A.mean(axis=0), axis=1)))]
    while len(pick) < min(n, len(A)):
        dm = np.min(np.stack([np.linalg.norm(A - A[k], axis=1) for k in pick]), axis=0); pick.append(int(np.argmax(dm)))
    return [pts[k] for k in pick]

if __name__ == '__main__':
    SK = {}
    for f in sys.argv[1:] or ['tap_scan.json']:
        SK.update(json.load(open(os.path.join(HERE, f)))['skins'])
    NWANT = {'CV_YK base': 2, 'CV_YK cheek': 1, 'CV_UAo': 2, 'CV_UAi': 2, 'CV_FAo': 3, 'CV_FAi': 3, 'CV_WC': 2, 'CV_FL': 2, 'CV_WCo': 2, 'CV_WCi': 2}
    OUT = {}; clouds = {}
    for name, r in SK.items():
        Ls = SKL[name]
        if Ls not in clouds: clouds[Ls] = cloud_in(Ls); clouds[Ls] = clouds[Ls] + (cKDTree(clouds[Ls][0]),)
        P, Rr, N, tree = clouds[Ls]
        old = [(tuple(p['at']), gap(tree, P, Rr, N, p['at'], r['axis'], r['t'])) for p in r['picks']]
        gg = {tuple(p): gap(tree, P, Rr, N, p, r['axis'], r['t'])[0] for p in r['feasible'] if site_ok(name, p)[0]}
        ok = [p for p, g_ in gg.items() if g_ >= NEED]; okp = [p for p in ok if gg[p] >= NEED + 2.0]
        if len(okp) >= NWANT[name]: ok = okp            # prefer >= 5 mm to the cable surface
        keep = [p for p, (g_, n_) in old if g_ >= NEED and site_ok(name, p)[0]]
        new = keep + [p for p in spread(ok, NWANT[name]) if p not in keep][:max(0, NWANT[name] - len(keep))] if len(keep) < NWANT[name] else keep
        # re-spread when an old pick failed: take the spread of the passing set (keeps sites apart)
        if len(keep) < len(old): new = spread(ok, NWANT[name])
        OUT[name] = dict(part=r['part'], link=Ls, t=r['t'], axis=r['axis'], feasible=len(r['feasible']), cable_ok=len(ok),
                         old=[dict(at=list(p), gap=round(float(g_), 2), cable=n_) for p, (g_, n_) in old],
                         picks=[dict(at=[round(v, 2) for v in p], gap=round(float(gap(tree, P, Rr, N, p, r['axis'], r['t'])[0]), 2), bend=round(bend_dist(name, p)[0], 1), bend_at=bend_dist(name, p)[1], hot=round(hs_dist(name, p), 1)) for p in new])
        print(f"{name:12s} feasible {len(r['feasible'])} rules+cable-ok {len(ok)}  old {[(o['at'], o['gap'], o['cable'], site_ok(name, o['at'])) for o in OUT[name]['old']]}  ->  {[(p['at'], p['gap'], p['bend'], p['bend_at']) for p in OUT[name]['picks']]}", flush=True)
    json.dump(OUT, open(os.path.join(HERE, 'cable_screen.json'), 'w'), indent=1)
