"""sleeve vs arm 7.1e parked STEP (07:23, parts only), coarse tessellation (1.5 mm): min distance per part + where."""
import numpy as np, json, os
from scipy.spatial import cKDTree
import g2 as G, scene2 as SC
z = np.load(os.path.join(G.HERE, 'cache', 'arm_parked_e.npz')); P, T, Sx, B = z['P'].astype(float), z['T'], z['S'], z['B']
bar = [i for i, b in enumerate(B) if 630 < b[3] - b[2] < 640 and 35 < b[5] - b[4] < 45]
keep = np.ones(len(B), bool); keep[bar] = False
btop = float(B[bar[0]][5]) if bar else 384.45
A = SC.samples(P - [0, 0, btop], T[keep[Sx]], 1.5); KA = cKDTree(A)
S = SC.sleeve('B'); R = {}
for p in S['parts'] + [dict(name='KIT ' + k, P=v[0], T=v[1]) for k, v in S['kit'].items()]:
    X = SC.samples(p['P'], p['T'], 1.5); d, i = KA.query(X, k=1); j = int(np.argmin(d))
    R[p['name']] = [round(float(d[j]), 1), A[i[j]].round().tolist()]; print(p['name'], R[p['name']], flush=True)
R['arm_width'] = round(float(2 * np.abs(A[:, 1]).max()), 1); print('arm width', R['arm_width'])
json.dump(R, open(os.path.join(G.HERE, 'out', 'qc_arm_e.json'), 'w'), indent=1)
