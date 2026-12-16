"""Arm sweep vs the sleeve envelope, compared with the bare carriage. Capsule model of the arm (FK from kinematics.json), joint grid over the
full J1..J4 limits (J5/J6 0). Reports the poses that are free of the bare carriage but touch the sleeve (that is what the sleeve costs the arm).
Also: park / named poses distances, and the fixed-gap table. Output: out/check.json + printed summary."""
import os, json, itertools
import numpy as np
import geom as G

def boxes(kind):
    b = G.B_LOW
    col = (G.COL['x'][0], G.COL['x'][1], -G.COL['hy'], G.COL['hy'], -1e4, 1e4)
    if kind == 'sleeve':
        return [(G.STEP_X, G.FRONT_X, -G.HY_WING, G.HY_WING, G.DZ_BOTTOM, G.DZ_DECK_TOP),
                (G.REAR_X, G.STEP_X, -G.HY_COLLAR, G.HY_COLLAR, G.DZ_BOTTOM, G.DZ_COLLAR_TOP), col]
    return [(G.BAR['x'][0], G.BAR['x'][1], -G.BAR['hy'], G.BAR['hy'], -40.0, 0.0),
            (G.JB['x'][0], G.JB['x'][1], -318.0, -148.0, 0.0, 16.35), (G.JB['x'][0], G.JB['x'][1], 148.0, 318.0, 0.0, 16.35),
            (214.0, 384.0, -196.0, 196.0, -125.0, -40.0), (68.0, 172.75, -127.4, 127.4, -210.0, -15.0), col]

def dist_boxes(P, bxs):
    """P (..., 3) relative to bar top -> min distance to any box (negative inside, approx)."""
    out = np.full(P.shape[:-1], 1e9)
    for x0, x1, y0, y1, z0, z1 in bxs:
        lo, hi = np.array([x0, y0, z0]), np.array([x1, y1, z1])
        d = np.maximum(lo - P, P - hi); outside = np.linalg.norm(np.maximum(d, 0), axis=-1); inside = np.minimum(d.max(-1), 0)
        out = np.minimum(out, outside + inside)
    return out

SEGS = [(0, 1, 35.0), (1, 2, 35.0), (2, 3, 35.0), (3, 4, 35.0), (4, 5, 35.0), (5, 6, 40.0)]
SPH = [(1, 60.0)]   # J3 RS04 can (d120)

def arm_clear(q, bxs, side=1):
    pts = G.fk(q, 0.0, side); best = 1e9
    for a, b, r in SEGS:
        t = np.linspace(0, 1, 25)[:, None]; P = pts[a] + t * (pts[b] - pts[a])
        best = min(best, dist_boxes(P, bxs).min() - r)
    for i, r in SPH: best = min(best, dist_boxes(pts[i][None], bxs).min() - r)
    return best

if __name__ == '__main__':
    os.makedirs(os.path.join(G.HERE, 'out'), exist_ok=True)
    S, B0 = boxes('sleeve'), boxes('bare')
    res = dict(poses={})
    for name, q in G.POSES.items():
        res['poses'][name] = dict(q=q, sleeve=round(arm_clear(q, S), 1), bare=round(arm_clear(q, B0), 1))
    # sanity: park FK tip vs arm STEP (tip ~ z 955 at bar 384.45, x ~241)
    tip = G.fk(G.POSES['park'], G.B_LOW)[-1]; res['park_tip'] = [round(v, 1) for v in tip]
    grid = itertools.product(range(-90, 171, 20), range(-25, 186, 10), range(-180, 6, 15), range(-100, 91, 30))
    n = free_bare = lost0 = lost25 = 0; worst = []
    for q1, q2, q3, q4 in grid:
        q = (q1, q2, q3, q4, 0, 0); n += 1
        db = arm_clear(q, B0)
        if db <= 0: continue
        free_bare += 1; ds = arm_clear(q, S)
        if ds <= 0: lost0 += 1; worst.append((round(ds, 1), round(db, 1), q))
        elif ds < 25 and db >= 25: lost25 += 1
    worst.sort()
    res['grid'] = dict(poses=n, free_of_bare_carriage=free_bare, touch_sleeve_only=lost0, under25_sleeve_only=lost25,
                       pct_lost=round(100.0 * lost0 / max(free_bare, 1), 2), worst=worst[:12])
    json.dump(res, open(os.path.join(G.HERE, 'out', 'check.json'), 'w'), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != 'grid'}, indent=1)); print({k: v for k, v in res['grid'].items() if k != 'worst'}); print(res['grid']['worst'][:12])
