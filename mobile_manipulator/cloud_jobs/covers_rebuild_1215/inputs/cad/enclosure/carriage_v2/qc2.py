"""quick post-fix re-check (2 mm samples): sleeve parts vs arms parked (7.1d), lift moving (04:33) and the column fixed parts at the two stops."""
import json, os, numpy as np
from scipy.spatial import cKDTree
import g2 as G, scene2 as SC
S = SC.sleeve('B', force=True); Pa, Ta = SC.arm('parked'); A = SC.samples(Pa, Ta, 2.0)
LP, LT, LM, LB = SC.lift(); M = SC.samples(LP, LT[LM], 2.0) - [0, 0, LB]
CF = [(n, SC.samples(P, T, 3.0)) for n, P, T in SC.column_fixed()]
R = {}
for p in S['parts']:
    X = SC.samples(p['P'], p['T'], 2.0); kt = cKDTree(X); r = {}
    for nm, B in (('arms parked', A), ('lift moving', M)):
        d, _ = kt.query(B, k=1); j = int(np.argmin(d)); r[nm] = [round(float(d[j]), 1), B[j].round().tolist()]
    for bar in (G.B_LOW - G.OT_LO, G.B_HIGH + G.OT_HI):
        kb = cKDTree(X + [0, 0, bar])
        for n, B in CF:
            d, _ = kb.query(B, k=1); j = int(np.argmin(d))
            key = 'column ' + n.split(' (')[0]
            if key not in r or d[j] < r[key][0]: r[key] = [round(float(d[j]), 1), B[j].round().tolist(), round(bar)]
    R[p['name']] = r; print(p['name'], {k: v[0] for k, v in r.items() if v[0] < 5}, flush=True)
json.dump(R, open(os.path.join(G.HERE, 'out', 'qc2.json'), 'w'), indent=1)
