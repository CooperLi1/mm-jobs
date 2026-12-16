"""v36: exact (ray-parity) penetration test of each wrap half along its removal path vs every lift solid near it + the column fixed parts that stay
(crown / handle / C2 ring off; C3a/C3b, shoe, dock, trough, C8 stay). Prints one line per (half, obstacle) and INSIDE when any sample is inside."""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import col, mesh as M
from split_inside_lib import inside
F = M.fixed()
z = np.load(f'{M.C}/lift.npz'); P, T, S, B = z['P'].astype(float), z['T'].astype(np.int64), z['S'], z['B'].copy()
dz = M._lift_dz(B); P = P + [0, 0, dz]; B[:, 4:] += dz
obs = {f'lift solid {i}': (P, T[S == i]) for i in range(len(B)) if B[i][5] > 1150 or B[i][4] < 330}
for f in F:
    n = f['name']
    if n.startswith(('C1', 'C2', 'H1')) or f['mat'] in ('glow', 'led'): continue
    obs['col ' + n[:40]] = (f['P'], f['T'])
for sg, tag in ((1, '+Y'), (-1, '-Y')):
    mine = [f for f in F if f['name'].startswith('C1') and (tag in f['name'] or (sg > 0 and f['name'].startswith('C1e')))]
    Sw = np.vstack([M.samples(f['P'], f['T'], 1.0) for f in mine])
    path = [(0, 0, d) for d in (0.5, 2, 5, 10)] + [(0, sg * dy, 10) for dy in range(10, 321, 10)]
    for k, (V, Tr) in obs.items():
        if len(Tr) == 0: continue
        u = np.unique(Tr); lo, hi = V[u].min(0) - 1, V[u].max(0) + 1; bad = []
        for st in path:
            Q = Sw + st; m = np.all((Q > lo) & (Q < hi), 1)
            if not m.any(): continue
            n = int(inside(Q[m], V, Tr).sum())
            if n: bad.append((st, n))
        if bad: print(tag, k, f'INSIDE at {len(bad)} steps, first {bad[0]}, last {bad[-1]}', flush=True)
    print(tag, 'done', flush=True)
print('SPLIT_INSIDE2_DONE')
