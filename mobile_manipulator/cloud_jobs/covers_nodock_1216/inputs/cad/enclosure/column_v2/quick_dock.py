"""Fast re-check of the well dock (D1) only: static vs base / wheels / lift, and over the low part of the travel vs lift_moving and the sleeve proxy
(as carriage_v1 has it, and with the requested pod change: deep part ends at x 175, pod rear face x >= 90). Writes out/check_dock.json."""
import os, sys, json
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import col, mesh as M
L = col.L; Mm = M.mech()
P, T = M.tess(col.dock()); S = M.samples(P, T, 2.5); tree = cKDTree(S); lo, hi = S.min(0) - 60, S.max(0) + 60
def mind(A):
    A = A[np.all((A >= lo) & (A <= hi), axis=1)]
    if not len(A): return np.inf, None
    d, _ = tree.query(A, distance_upper_bound=80); j = int(np.argmin(d)); return round(float(d[j]), 1), A[j].round(1).tolist()
res = {}
for k in ('base', 'wheels', 'lift_fixed'):
    res['static ' + k] = mind(M.samples(*Mm[k], 3.0))
sys.path.insert(0, os.path.join(col.ENC, 'carriage_v1')); import geom as G
def sleeve_req(bar): return M.sleeve_v2(bar)
Sl = M.samples(*Mm['lift_moving'], 3.0)
for bar in (L.Z_MIN - col.OVERTRAVEL_LO, L.Z_MIN, L.Z_MIN + 100):
    res[f'bar {bar:.1f} lift_moving'] = mind(Sl + [0, 0, bar - Mm['bar0']])
    res[f'bar {bar:.1f} sleeve (carriage_v2 proxy)'] = mind(M.samples(*M.sleeve_v2(bar), 3.0))
for k, v in res.items(): print(f'{v[0]!s:>7}  {k}  at {v[1]}')
json.dump(res, open(os.path.join(HERE, 'out', 'check_dock.json'), 'w'), indent=1)
