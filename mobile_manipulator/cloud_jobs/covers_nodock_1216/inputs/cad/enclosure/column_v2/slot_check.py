"""Fixed front with open slots: (1) static clearances of C8 / C9 / C4 / C1 to the fixed lift, (2) moving-to-fixed gaps at the slots over the travel,
(3) what a finger can reach THROUGH a slot (ISO 13857: a 12 < e <= 20 mm slot admits a finger to about 120 mm): nearest lift parts behind each slot
when the carriage is away (top / bottom stop), with distance from the slot face. Writes out/check_slots.json."""
import os, sys, json
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import col, mesh as M
L = col.L; Mm = M.mech(); F = {f['name']: f for f in M.fixed()}
pick = lambda k: [f for n, f in F.items() if n.startswith(k)]
def S(f, st=2.0): return M.samples(f['P'], f['T'], st)
res = dict(static={}, travel={}, reach={})
Pf, Tf = Mm['lift_fixed']; tf = cKDTree(M.samples(Pf, Tf, 2.0))
for k in ('C1', 'C2', 'C3', 'C4', 'C7', 'C8', 'C9', 'C10', 'WIFI', 'H1', 'LED', 'D1', 'D2'):
    for f in pick(k): res['static'][f['name']] = round(float(tf.query(S(f))[0].min()), 2)
Pm, Tm = Mm['lift_moving']; Sm0 = M.samples(Pm, Tm, 2.0)
bars = [L.Z_MIN - col.OVERTRAVEL_LO, L.Z_MIN, (L.Z_MIN + L.Z_MAX) / 2, L.Z_MAX, L.Z_MAX + col.OVERTRAVEL_HI]
Ss0 = {b: M.samples(*M.sleeve_v2(b), 3.0) for b in bars}
for k in ('C1', 'C2', 'C3', 'C7', 'C8', 'C9', 'C10', 'WIFI', 'C4', 'D1', 'D2', 'H1'):
    for f in pick(k):
        t = cKDTree(S(f)); best = (1e9, None)
        bs = (1e9, None)
        for b in bars:
            d, i = t.query(Ss0[b]); j = int(np.argmin(d))
            if d[j] < bs[0]: bs = (round(float(d[j]), 2), dict(bar=round(b, 1), at=Ss0[b][j].round(1).tolist()))
        res['travel'][f['name'] + ' | sleeve (carriage_v2 short collar)'] = bs
        for b in bars:
            d, i = t.query(Sm0 + [0, 0, b - Mm['bar0']]); j = int(np.argmin(d))
            if d[j] < best[0]: best = (round(float(d[j]), 2), dict(bar=round(b, 1), at=(Sm0[j] + [0, 0, b - Mm['bar0']]).round(1).tolist()))
        res['travel'][f['name'] + ' | carriage'] = best
# reach through the slot: slot mouth = plane x 87, |y| 113.25..130.35, z over the travel; parts behind (x < 87) within 120 mm
z = np.load(os.path.join(HERE, 'cache', 'lift.npz')); B = z['B']; Bz = B.copy(); dz0 = M._lift_dz(B); Bz[:, 4:] += dz0
Pall = z['P'].astype(float) + [0, 0, dz0]; Tall = z['T']; Sidx = z['S']
for sg, nm in ((1, '+Y slot'), (-1, '-Y slot')):
    ys = np.linspace(col.SLOT_IN, col.LIP_Y, 6) * sg; zs = np.linspace(200, 1150, 60)
    mouth = np.array([[col.X1, y, zz] for y in ys for zz in zs]); tm = cKDTree(mouth)
    rows = []
    for i, b in enumerate(Bz):
        if b[0] > col.X1 or b[5] < 150: continue
        tri = Tall[Sidx == i]
        if not len(tri): continue
        v = Pall[np.unique(tri)]
        d, _ = tm.query(v); dm = float(d.min())
        if dm < 120: rows.append((round(dm, 1), [round(float(q)) for q in b]))
    rows.sort(); res['reach'][nm] = rows[:14]
json.dump(res, open(os.path.join(HERE, 'out', 'check_slots.json'), 'w'), indent=1)
for k, v in res['static'].items(): print(f'static {v:7.2f}  {k}')
for k, v in res['travel'].items(): print(f'travel {v[0]:7.2f}  {k}  {v[1]}')
for k, v in res['reach'].items():
    print(k); [print('   ', r) for r in v]
