"""Cover-to-cover gaps (user 2026-12-01: "too much clearance between covers"): min surface distance between every pair of sleeve cover parts that
come within 8 mm of each other, sampled at 1.0 mm. Writes out/cover_gaps_<tag>.json and prints the table.   python cover_gaps.py [tag]"""
import os, sys, json
import numpy as np
from scipy.spatial import cKDTree
import scene2 as SC
TAG = sys.argv[1] if len(sys.argv) > 1 else 'now'
S = SC.sleeve('B')
P = {p['name'].split()[0]: SC.samples(p['P'], p['T'], 1.0) for p in S['parts'] if not p['name'].startswith(('PL', 'GP', 'TP', 'SB', 'FB'))}
names = sorted(P); res = {}
for i, a in enumerate(names):
    ta = cKDTree(P[a])
    for b in names[i + 1:]:
        d, _ = ta.query(P[b], distance_upper_bound=8.0)
        if np.isfinite(d).any():
            k = np.isfinite(d); res[f'{a}|{b}'] = dict(min=round(float(d[k].min()), 2), p50=round(float(np.median(d[k])), 2), n=int(k.sum()))
for k, v in sorted(res.items(), key=lambda kv: kv[1]['min']): print(f'{k:12s} min {v["min"]:5.2f}  median-in-8mm {v["p50"]:5.2f}  n {v["n"]}')
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', f'cover_gaps_{TAG}.json'), 'w'), indent=1)
