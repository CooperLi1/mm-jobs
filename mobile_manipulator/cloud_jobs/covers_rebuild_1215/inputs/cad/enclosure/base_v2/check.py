"""Clearance check of every enclosure part against the real modules (base, fixed lift, moving lift at the bottom of travel, parked arms).
Moving gaps must be <= 4 or >= 25 mm, with the lift at the bottom of travel AND on its hard stop 4.8 mm lower (lift_moving_ot). Writes out/check.json and prints a table.
Fixed-part contacts below 1 mm are listed with their location so the intended ones (ribs on the plate edge, crescents under the plate,
frame feet on the plate) can be told from real clashes."""
import os, json
import numpy as np
from scipy.spatial import cKDTree
import mesh as M
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
OVERTRAVEL = 4.8
EXEMPT = {}            # (part, group): reason  -- none needed in v1.1

def main():
    E = M.enc(); G = M.mech(); res = {}
    P, T = G['lift_moving']; G['lift_moving_ot'] = (P - [0, 0, OVERTRAVEL], T)        # carriage on its hard stop, 4.8 below the bottom of travel
    allP = np.vstack([e['P'] for e in E]); lo, hi = allP.min(0) - 60, allP.max(0) + 60
    trees = {}
    for g, (P, T) in G.items():
        Q = M.samples(P, T, 2.5, (lo, hi)); m = np.all((Q > lo) & (Q < hi), axis=1); Q = Q[m]
        trees[g] = (cKDTree(Q), Q) if len(Q) else None
    for e in E:
        if e['mat'] == 'HW' and 'screw' not in e['name']: continue
        S = M.samples(e['P'].astype(float), e['T'], 2.5); r = {}
        for g, tr in trees.items():
            if tr is None: continue
            d, i = tr[0].query(S, distance_upper_bound=60.0, workers=-1); k = int(np.argmin(d)); dm = float(d[k])
            if g == 'lift_moving' and np.isfinite(dm):              # over-travel only closes vertical gaps above moving parts
                pass
            r[g] = dict(min=round(dm, 1) if np.isfinite(dm) else None, at=[round(float(v), 0) for v in S[k]] if np.isfinite(dm) else None)
            if g in ('base', 'lift_fixed') and np.isfinite(dm) and dm < 1.0:
                bad = S[d < 1.0]; r[g]['n_touch'] = int(len(bad)); r[g]['touch_bbox'] = [round(float(v), 0) for v in (*bad.min(0), *bad.max(0))]
        res[e['name'] + ('' if e['mat'] != 'HW' else ' %.0f,%.0f' % tuple(e['P'][:, :2].mean(0)))] = r
    viol = []
    for n, r in res.items():
        for g in ('lift_moving', 'lift_moving_ot', 'arms', 'wheels'):
            v = r.get(g, {}).get('min')
            if v is not None and 4.0 < v < 24.95 and (n, g) not in EXEMPT: viol.append((n, g, v, r[g]['at']))
    out = dict(exempt={' / '.join(k): v for k, v in EXEMPT.items()}, src={n: json.load(open(f'{M.C}/{n}.src.json')) for n in ('base', 'lift', 'arm')}, parts=res, moving_violations=viol)
    json.dump(out, open(os.path.join(HERE, 'out', 'check.json'), 'w'), indent=1)
    for n, r in res.items(): print('%-46s' % n[:46], '  '.join('%s %s%s' % (g[:6], r[g]['min'], ('(touch %d)' % r[g]['n_touch']) if 'n_touch' in r[g] else '') for g in r))
    print('EXEMPT:', EXEMPT); print('MOVING VIOLATIONS (gap in 4..25; lift at the bottom of travel and on its hard stop 4.8 lower; parked arms; wheels):', viol if viol else 'none')
if __name__ == '__main__': main()
