"""Battery dome clearances (mesh, 0.5-1 mm sampling): to the carriage_v2 sleeve over the WHOLE lift stroke (rule >= 25), to the column_v2 fixed
parts, to the arms (parked) and to every base-STEP / electrical keep-out solid inside it. -> out/dome_sweep.json"""
import os, sys, json
import numpy as np
from scipy.spatial import cKDTree
import mesh as M
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'lift')); import params_lift as L
def main():
    dms = [e for e in M.enc() if e['name'].startswith('DM')]; Q = np.vstack([M.samples(e['P'].astype(float), e['T'], 1.5) for e in dms]); tq = cKDTree(Q); Qf = Q[Q[:, 0] > -200]; tf = cKDTree(Qf)   # 2026-12-05: 2 halves; front part faces the carriage
    G = M.mech(); res = {}
    P, T = G['sleeve']; S = M.samples(P, T, 2.0, box=([-200, -260, 0], [0, 260, 2000])); stroke = L.Z_MAX - L.Z_MIN; best = (1e9, None)
    for dz in np.arange(0, stroke + 1, 5.0):
        d, i = tf.query(S + [0, 0, dz], distance_upper_bound=80.0); k = int(d.argmin())
        if d[k] < best[0]: best = (float(d[k]), float(dz), (S[k] + [0, 0, dz]).round(1).tolist(), Qf[min(i[k], len(Qf) - 1)].round(1).tolist())
    res['sleeve_over_stroke'] = dict(min_mm=round(best[0], 1), at_dz=best[1], sleeve_pt=best[2], dome_pt=best[3], rule='>= 25', ok=best[0] >= 25)
    for g in ('column', 'arms', 'lift_fixed', 'lift_moving'):
        if g in G:
            P, T = G[g]; S = M.samples(P, T, 2.0, box=([-420, -260, 250], [-100, 260, 560])); d, i = tq.query(S) if len(S) else (np.array([1e9]), [0])
            k = int(np.argmin(d)); res[g] = dict(min_mm=round(float(d[k]), 1), at=S[k].round(1).tolist() if len(S) else None)
    json.dump(res, open(os.path.join(HERE, 'out', 'dome_sweep.json'), 'w'), indent=1); print(json.dumps(res, indent=1))
if __name__ == '__main__': main()
