"""Review 2026-11-29 MA-10: min distance from every sleeve part to the LIGHT-arm fixed turret base (cache/arm_b_base.npz, both arms,
co-moving with the carriage) + volume-free overlap test by sampling. Writes out/check_arm_b.json."""
import os, json, numpy as np
from scipy.spatial import cKDTree
import scene2 as SC
HERE = os.path.dirname(os.path.abspath(__file__))
z = np.load(os.path.join(HERE, 'cache', 'arm_b_base.npz')); A = SC.samples(z['P'].astype(float), z['T'].astype(np.int64), 2.0); t = cKDTree(A)
S = SC.sleeve('B'); out = {}
for p in S['parts']:
    d, _ = t.query(SC.samples(p['P'], p['T'], 2.0)); out[p['name']] = round(float(d.min()), 2)
for k, (P, T) in S['kit'].items():
    d, _ = t.query(SC.samples(P, T, 2.0)); out['KIT ' + k] = round(float(d.min()), 2)
for k, v in sorted(out.items(), key=lambda kv: kv[1]): print(f'{v:7.2f}  {k}')
json.dump(out, open(os.path.join(HERE, 'out', 'check_arm_b.json'), 'w'), indent=1)
