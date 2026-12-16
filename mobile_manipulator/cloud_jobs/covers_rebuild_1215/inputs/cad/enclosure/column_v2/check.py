"""Clearance checks over the FULL lift travel (hard stop low -4.8 .. top +8) for the column enclosure.
REACHABLE moving-to-fixed gaps must be <= 4 or >= 25; INTERNAL gaps (behind the closed wrap / blinds / inside the sleeve) only must not collide (> 0.5).
Static: every fixed enclosure part against the fixed lift, base, base enclosure and the requested camera / e-stop poses (no contact < 1).
Writes out/check.json.   <cqw venv>/bin/python check.py"""
import os, sys, json, time
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import col, mesh as M
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)

def mind(A, treeB, bb=None):
    if bb is not None and len(A):
        A = A[np.all((A >= bb[0]) & (A <= bb[1]), axis=1)]
    if len(A) == 0: return np.inf, None
    d, i = treeB.query(A, k=1, distance_upper_bound=80.0); j = int(np.argmin(d)); return float(d[j]), A[j].round(1).tolist()

INTENDED = {('C6 upper hook bar', 'C6 upper blind'), ('C6 lower roller (fixed)', 'C6 lower blind')}   # the blind ends ARE fixed there
def main():
    t0 = time.time(); F = M.fixed(); Mm = M.mech(); L = col.L
    enc = {f['name']: M.samples(f['P'], f['T'], 2.5) for f in F if f['mat'] not in ('glow',)}
    trees = {k: cKDTree(v) for k, v in enc.items()}
    # 2026-12-05 v41c: REACH (finger) rule only on EXPOSED points: a point strictly inside the closed column skin (wrap / C8a inner faces, inset
    # T_WRAP - 0.05 so the panel inner faces count, z SHOE_Z .. WZ1) and not in a front-slot corridor (x > 90, |y| > SLOT_IN - 0.5) sits behind 3 mm of panel: internal rule (> 0.5) there
    _poly = np.array(col.rr(col.X0, col.X1, col.HY, col.R_REAR, col.R_FRONT, col.T_WRAP - 0.05))
    def _inside(XY):                                                         # even-odd ray casting, plan
        x, y = XY[:, 0][:, None], XY[:, 1][:, None]; a = _poly; b = np.roll(_poly, -1, axis=0)
        c = ((a[:, 1] > y) != (b[:, 1] > y)) & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / (b[:, 1] - a[:, 1] + 1e-12) + a[:, 0])
        return (c.sum(1) % 2) == 1
    def exposed(Q):
        cov = _inside(Q[:, :2]) & (Q[:, 2] > col.SHOE_Z) & (Q[:, 2] < col.WZ1) & ~((Q[:, 0] > 90.0) & (np.abs(Q[:, 1]) > col.SLOT_IN - 0.5))
        return Q[~cov]
    exp = {k: exposed(v) for k, v in enc.items()}
    trees_exp = {k: (cKDTree(v) if len(v) else None) for k, v in exp.items()}
    bbs = {k: (v.min(0) - 60, v.max(0) + 60) for k, v in enc.items()}
    res = dict(static={}, travel={}, slots={}, src=Mm['src'], removed_stale_lift_solids=Mm['removed_stale'], lift_fresh=M.FRESH,
               note='fresh lift STEP (cache/lift.src.json) incl. its real cameras / e-stop when lift_fresh; sleeve = carriage_v2 proxy (mesh.sleeve_v2: g2.py numbers on the v2 wrap)')
    # ---- static: enclosure part vs fixed world
    world = dict(lift_fixed=Mm['lift_fixed'], base=Mm['base'])
    for n, k, P, T in Mm['base_enc']:
        if not n.startswith('HW'): world['base_enc ' + n] = (P, T)
    for f in F:
        if f['lift'] and M.proxy_ok(f['name']): world[f['name']] = (f['P'], f['T'])
    wsamp = {k: M.samples(P, T, 3.0) for k, (P, T) in world.items()}
    for f in F:
        if f['lift'] or f['mat'] == 'glow' or f['name'].startswith('LED'): continue
        row = {}
        for k, S in wsamp.items():
            d, at = mind(S, trees[f['name']], bbs[f['name']])
            if d < 40: row[k] = (round(d, 1), at)
        res['static'][f['name']] = row
    # ---- travel
    bars = [L.Z_MIN - col.OVERTRAVEL_LO] + list(np.linspace(L.Z_MIN, L.Z_MAX, 9)) + [L.Z_MAX + col.OVERTRAVEL_HI]
    Pl, Tl = Mm['lift_moving']; Sl0 = M.samples(Pl, Tl, 4.0); Pa, Ta = Mm['arms']; Sa0 = M.samples(Pa, Ta, 4.0)
    REACH = ('sleeve', 'arms')
    worst = {}
    for bar in bars:
        dz = bar - Mm['bar0']; movs = dict(lift_moving=Sl0 + [0, 0, dz], arms=Sa0 + [0, 0, bar - L.Z_MIN])
        Ps, Ts = M.sleeve_v2(bar); movs['sleeve'] = M.samples(Ps, Ts, 3.0)
        for m in M.moving(bar): movs[m['name']] = M.samples(m['P'], m['T'], 2.5)
        for f in F:
            if f['mat'] == 'glow' or f['name'].startswith('LED') or (f['lift'] and not M.proxy_ok(f['name'])): continue
            for k, S in movs.items():
                d, at = mind(S, trees[f['name']], bbs[f['name']])
                if not np.isfinite(d): continue
                reach = k in REACH and f['name'][:2] in ('C1', 'C2', 'C3', 'D1', 'D2', 'H1')   # brackets / hook bar / rollers / trough sit behind the wrap or the blind
                if reach:                                                    # v41c: finger rule on the exposed points, internal rule on all
                    te = trees_exp[f['name']]; de, ate = mind(S, te, bbs[f['name']]) if te is not None else (np.inf, None)
                    ki = (f['name'], k + ' (internal pts)')
                    if d < de and (ki not in worst or d < worst[ki][0]): worst[ki] = (round(d, 1), round(float(bar), 1), at, False)
                    if not np.isfinite(de): continue
                    d, at = de, ate
                key = (f['name'], k)
                if key not in worst or d < worst[key][0]: worst[key] = (round(d, 1), round(float(bar), 1), at, reach)
    for (fn, k), (d, bar, at, reach) in sorted(worst.items(), key=lambda kv: kv[1][0]):
        intended = (fn, k) in INTENDED
        ok = intended or ((d > 0.5) if not reach else ((0.5 < d <= 4.0) or d >= 25.0))
        res['travel'][f'{fn} | {k}'] = dict(min_gap=d, at_bar=bar, at=at, reachable=reach, ok=bool(ok), intended_contact=intended)
    # ---- named slots (analytic, plan)
    res['slots'] = {'blind edge -> lip edge (|y|)': round(col.LIP_Y - col.BLIND_HY, 2), 'gusset outer face -> lip edge (|y|)': round(col.LIP_Y - (L.YF_OUT + L.GUS_T), 2),
                    'crown bottom - sleeve top at the top hard stop': round(col.CZ0 - (L.Z_MAX + col.OVERTRAVEL_HI + col.SLEEVE_TOP_DZ), 1), 'gusset outer face -> lip edge (|y|) v2': round(col.LIP_Y - (L.YF_OUT + L.GUS_T), 2),
                    'strip pieces (path A, B) / cut total': [[round(v, 1) for v in col.strip_length()], col.STRIP_L]}
    json.dump(res, open(f'{OUT}/check_final.json', 'w'), indent=1)
    print('STATIC (fixed enclosure part vs fixed world, < 40 mm):')
    for p, row in res['static'].items():
        for k, (d, at) in sorted(row.items(), key=lambda kv: kv[1][0])[:4]: print(f'  {d:7.1f}  {p:38s} <> {k:50s} at {at}')
    print('TRAVEL (min over', len(bars), 'heights incl. both hard stops):')
    for k, v in res['travel'].items():
        if v['min_gap'] < 40: print(f"  {'OK ' if v['ok'] else 'BAD'} {v['min_gap']:7.1f} {'REACH' if v['reachable'] else 'int  '} bar {v['at_bar']:7.1f}  {k}  at {v['at']}")
    print('SLOTS', res['slots']); print(round(time.time() - t0), 's')

if __name__ == '__main__':
    main()
