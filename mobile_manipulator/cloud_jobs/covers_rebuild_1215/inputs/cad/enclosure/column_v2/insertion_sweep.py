"""Fitting / removal sweep of the C1 wrap (the one part that moves a long way): crown + handle off, lift at the bottom stop, carriage_v2 collar
REAR PIECE removed (agreed with carriage_v2, NOTE_TO_CARRIAGE.md); path = up 10 mm out of the shoe, then straight back 0 .. 260 mm over the deck.
Min clearance at every step to everything that stays on the robot. Writes out/check_sweep.json."""
import os, sys, json
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import col, mesh as M
L = col.L; bar = L.Z_MIN; Mm = M.mech(); F = M.fixed()
Sw = np.vstack([M.samples(f['P'], f['T'], 3.0) for f in F if f['name'].startswith('C1')])   # the wrap assembly (panels + posts) moves as one
obst = {}
P, T = Mm['lift_fixed']; obst['lift fixed (STEP 23:58, old e-stop dropped)'] = M.samples(P, T, 3.0)
P, T = Mm['lift_moving']; obst['lift carriage (bottom stop)'] = M.samples(P + [0, 0, bar - Mm['bar0']], T, 3.0)
for n, k, P, T in Mm['base_enc']:
    if not n.startswith('HW'): obst['base ' + n] = M.samples(P, T, 3.0)
for f in F:
    if f['mat'] in ('glow', 'led') or f['name'].startswith(('C1', 'C2', 'H1')): continue          # crown + handle are off, wrap is the mover
    if f['lift'] and not M.proxy_ok(f['name']): continue
    obst[f['name']] = M.samples(f['P'], f['T'], 3.0)
for m in M.moving(bar): obst[m['name']] = M.samples(m['P'], m['T'], 3.0)
Ps, Ts = M.sleeve_v2(bar); S = M.samples(Ps, Ts, 3.0); obst['carriage_v2 sleeve WITHOUT its collar rear piece (x < -60)'] = S[S[:, 0] > -60.0]
trees = {k: cKDTree(v) for k, v in obst.items() if len(v)}
res = {}
path = [(0.0, 0.0)] + [(0.0, dz) for dz in (2, 5, 10)] + [(-dx, 10.0) for dx in range(10, 261, 10)]
for dx, dz in path:
    A = Sw + [dx, 0, dz]
    for k, t in trees.items():
        d, _ = t.query(A, distance_upper_bound=30); j = int(np.argmin(d)); m = float(d[j])
        if k not in res or m < res[k][0]: res[k] = (round(m, 1), (dx, dz), A[j].round(0).tolist())
out = {k: dict(min_clearance=v[0] if np.isfinite(v[0]) else '>30', at_step=v[1], wrap_point=v[2]) for k, v in sorted(res.items(), key=lambda kv: kv[1][0])}
for k, v in out.items(): print(f"{str(v['min_clearance']):>6}  at {v['at_step']}  {k}  wrap pt {v['wrap_point']}")
json.dump(dict(path='up 10, then back 260 (x)', bar=bar, clearances=out), open(os.path.join(HERE, 'out', 'check_sweep.json'), 'w'), indent=1)
