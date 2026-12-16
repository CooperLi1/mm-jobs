"""v36 (LESSONS K29): every column fixed part vs every lift solid, exact ray-parity both ways (samples 1.0 mm), final pose. Prints overlaps; last line = summary."""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import mesh as M
from split_inside_lib import inside
F = M.fixed()
z = np.load(f'{M.C}/lift.npz'); P, T, S, B = z['P'].astype(float), z['T'].astype(np.int64), z['S'], z['B'].copy()
dz = M._lift_dz(B); P = P + [0, 0, dz]; B[:, 4:] += dz
bad = []
for f in F:
    if f['mat'] in ('glow', 'led'): continue
    fp = f['P'][np.unique(f['T'])]; flo, fhi = fp.min(0), fp.max(0); Qf = None
    for i, b in enumerate(B):
        if b[1] < flo[0] or b[0] > fhi[0] or b[3] < flo[1] or b[2] > fhi[1] or b[5] < flo[2] or b[4] > fhi[2]: continue
        Ti = T[S == i]
        if len(Ti) == 0: continue
        if Qf is None: Qf = M.samples(f['P'], f['T'], 1.0)
        m = np.all((Qf > b[[0, 2, 4]] - 1) & (Qf < b[[1, 3, 5]] + 1), 1); n1 = int(inside(Qf[m], P, Ti).sum()) if m.any() else 0
        Ql = M.samples(P, Ti, 1.0); m2 = np.all((Ql > flo - 1) & (Ql < fhi + 1), 1); n2 = int(inside(Ql[m2], f['P'], f['T']).sum()) if m2.any() else 0
        if n1 + n2 > 3: bad.append((f['name'][:40], i, np.round(b, 0).tolist(), n1, n2)); print('OVERLAP', bad[-1], flush=True)
print(f'COL_LIFT_SCAN overlaps={len(bad)}', [(a, b) for a, b, *_ in bad][:20])
