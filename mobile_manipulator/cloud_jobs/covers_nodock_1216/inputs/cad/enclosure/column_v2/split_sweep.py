"""2026-12-02 split wrap (column issue 17 / DFA H1): removal sweep of each wrap HALF (C1a half + C1c + C1b + C1d [+ C1e strip with the +Y half]):
crown + handle off, carriage collar pieces CL / CR / CB off (4 screws), lift at the bottom stop, arms parked; path = up 10 mm out of the D2 shoe,
then straight out sideways (+y for the +Y half, -y for the -Y half) 0 .. 320 mm. The other half stays in place for the first half's sweep.
Min clearance at every step to everything that stays on the robot. Writes out/check_split_sweep.json."""
import os, sys, json
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import col, mesh as M
L = col.L; bar = L.Z_MIN; Mm = M.mech(); F = M.fixed()
obst0 = {}
P, T = Mm['lift_fixed']; obst0['lift fixed'] = M.samples(P, T, 3.0)
P, T = Mm['lift_moving']; obst0['lift carriage (bottom stop)'] = M.samples(P + [0, 0, bar - Mm['bar0']], T, 3.0)
P, T = Mm['arms']; obst0['arms parked'] = M.samples(P + [0, 0, bar - L.Z_MIN], T, 4.0)
for n, k, P, T in Mm['base_enc']:
    if not n.startswith('HW'): obst0['base ' + n] = M.samples(P, T, 3.0)
for f in F:
    if f['mat'] in ('glow', 'led') or f['name'].startswith(('C1', 'C2', 'H1')): continue
    if f['lift'] and not M.proxy_ok(f['name']): continue
    obst0[f['name']] = M.samples(f['P'], f['T'], 3.0)
Ps, Ts = M.sleeve_v2(bar); S = M.samples(Ps, Ts, 3.0); obst0['carriage_v2 sleeve WITHOUT the collar (x >= 117)'] = S[S[:, 0] >= 117.0]
res = {}
for sg, tag in ((1, '+Y'), (-1, '-Y')):
    mine = [f for f in F if f['name'].startswith('C1') and (tag in f['name'] or (sg > 0 and f['name'].startswith('C1e')))]
    other = [f for f in F if f['name'].startswith('C1') and f not in mine and not f['name'].startswith('C1e')]
    Sw = np.vstack([M.samples(f['P'], f['T'], 3.0) for f in mine])
    obst = dict(obst0); obst['other wrap half'] = np.vstack([M.samples(f['P'], f['T'], 3.0) for f in other])
    trees = {k: cKDTree(v) for k, v in obst.items() if len(v)}
    path = [(0.0, 0.0)] + [(0.0, dz) for dz in (2, 5, 10)] + [(sg * dy, 10.0) for dy in range(10, 321, 10)]
    r = {}
    for dy, dz in path:
        A = Sw + [0, dy, dz]
        for k, t in trees.items():
            d, _ = t.query(A, distance_upper_bound=30); j = int(np.argmin(d)); m = float(d[j])
            if k not in r or m < r[k][0]: r[k] = (round(m, 1), (dy, dz), A[j].round(0).tolist())
    res[tag] = {k: dict(min_clearance=v[0] if np.isfinite(v[0]) else '>30', at_step=v[1], wrap_point=v[2]) for k, v in sorted(r.items(), key=lambda kv: kv[1][0])}
    print(tag, 'parts', [f['name'][:28] for f in mine])
    for k, v in list(res[tag].items())[:8]: print('  ', k[:60], v)
json.dump(res, open(os.path.join(HERE, 'out', 'check_split_sweep.json'), 'w'), indent=1); print('SPLIT_SWEEP_DONE')
