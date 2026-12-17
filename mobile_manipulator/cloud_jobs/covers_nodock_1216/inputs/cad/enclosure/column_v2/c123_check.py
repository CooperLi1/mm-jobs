"""2026-12-05 covers tier 3: clearances of the NEW column fixings (main's rulings C1-C3) -> out/c123_check.json
Items (exact solids built from col.py, then sampled at 0.5-1 mm): ring tabs / bosses + M3 heads (C1), D2 ears + D1 collar bosses + M4 heads (C2),
D1 x-seam bosses + M4 heads (C2), C8b Z stiffeners + C8a M4 heads (C3).
Against: carriage_v2 sleeve (cache/sleeve2.npz = sleeve2_B.step) and the lift moving group over the whole stroke incl. both hard stops (rule >= 1.5);
lift fixed (fresh lift.npz), base model + wheels + base_v2 enclosure (base_v2/cache: base.npz, wheels.npz, enc.pkl) static (rule >= 0.5);
the lift camera view volumes ('fixed' grown) for the heads (view_clear >= 0)."""
import os, sys, json, pickle, math
import numpy as np, cadquery as cq
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import col, mesh as M
B2 = os.path.join(os.path.dirname(HERE), 'base_v2', 'cache')

def cylx(p, d, r, h):
    return cq.Workplane('XY').add(cq.Solid.makeCylinder(r, h, cq.Vector(*p), cq.Vector(*d)))

def items():
    it = {}; HY, X1 = col.HY, col.X1
    R = col.WRAP_RING; yi = HY - col.T_WRAP - 0.3
    for sg in (1, -1):
        for x in R['x']:
            Y = lambda a, b: tuple(sorted((sg * a, sg * b)))
            it[f'C1 ring tab {x:g} {sg:+d}'] = col.box((x - R['w'] / 2, x + R['w'] / 2), Y(HY + 0.3, HY + 2.3), (R['tab_z0'], col.WZ1 - 3.5))
            it[f'C1 ring boss {x:g} {sg:+d}'] = col.box((x - R['w'] / 2, x + R['w'] / 2), Y(yi - R['boss_in'], yi), (R['tab_z0'] - 2.0, col.CZ0 - 0.5))
            it[f'C1 M3 head {x:g} {sg:+d}'] = cylx((x, sg * (HY + 2.3), R['z']), (0, sg, 0), 2.85, 1.65)
            it[f'C1 M3 tip {x:g} {sg:+d}'] = cylx((x, sg * (HY + 2.3 - R['L']), R['z']), (0, sg, 0), 1.5, 2.0)
    T = col.D2_TIES; e0, e1, eh = T['ear']; b = T['boss']
    for sg in (1, -1):
        for x in T['x']:
            Y = lambda a, c: tuple(sorted((sg * (HY - a), sg * (HY - c))))
            it[f'C2 D2 ear {x:g} {sg:+d}'] = col.box((x - T['w'] / 2, x + T['w'] / 2), Y(e1, e0), (col.SHOE_Z, col.SHOE_Z + eh))
            it[f'C2 D1 collar boss {x:g} {sg:+d}'] = col.box((x - T['w'] / 2, x + T['w'] / 2), Y(b['off'][1], b['off'][0]), (b['z0'], b['z_step'])).union(
                col.box((x - T['w'] / 2, x + T['w'] / 2), Y(b['off'][1], b['off_up']), (b['z_step'], col.SHOE_Z)))
            it[f'C2 D2 M4 head {x:g} {sg:+d}'] = cylx((x, sg * (HY - T['off']), col.SHOE_Z + eh), (0, 0, 1), 4.5, 2.2)
    T = col.D1_TIES; zl = col.FLOOR_Z - col.DOCK['t']
    for sg in (1, -1):
        for x, y in T['pts']:
            bz0 = zl - T['nut']['h'] - T['roof']
            it[f'C2 D1 x-seam boss {x:g} {sg:+d}'] = cq.Workplane('XY').center(x, sg * y).circle(T['boss_r']).extrude(zl - bz0).translate((0, 0, bz0))
            it[f'C2 D1 M4 head {x:g} {sg:+d}'] = cylx((x, sg * y, col.FLOOR_Z), (0, 0, 1), 4.5, 2.2)
            it[f'C2 D1 M4 tip {x:g} {sg:+d}'] = cylx((x, sg * y, col.FLOOR_Z - T['L']), (0, 0, 1), 2.0, 2.0)
    it['C3 C8b Z (both)'] = col.front_ribs()
    for sg in (1, -1):
        for z in col.C8B_Z['z']:
            it[f'C3 C8a M4 head {z:g} {sg:+d}'] = cylx((X1, sg * col.c8b_screw_y(), z), (1, 0, 0), 4.5, 2.2)
            it[f'C3 C8b nut {z:g} {sg:+d}'] = cylx((X1 - col.PANEL['t'] - col.C8B_Z['t'], sg * col.c8b_screw_y(), z), (-1, 0, 0), 4.05, 5.0 + 2.0)
    return it

def samp(shape, step=0.7):
    P, T = M.tess(shape, 0.05, 0.1); return M.samples(P, T, step)

def main():
    res = dict(rule=dict(moving='>= 1.5', static='>= 0.5', view='view_clear >= 0 (grown fixed view volume)'), moving={}, static={}, view={})
    it = items(); S = {k: samp(v) for k, v in it.items()}
    # ---- moving: sleeve + lift moving group over the stroke (as check.py: hard stop low .. hard stop high)
    L = col.L; Mm = M.mech()
    bars = [L.Z_MIN - col.OVERTRAVEL_LO] + list(np.arange(L.Z_MIN, L.Z_MAX + 0.1, 10.0)) + [L.Z_MAX + col.OVERTRAVEL_HI]
    Ps, Ts = M.sleeve_v2(0.0); Sl = M.samples(Ps, Ts, 1.5)
    Pm, Tm = Mm['lift_moving']; Lm = M.samples(Pm, Tm, 1.5); bar0 = Mm['bar0']
    for k, Q in S.items():
        t = cKDTree(Q); lo, hi = Q.min(0) - 30, Q.max(0) + 30; best = (1e9, None, None)
        for bar in bars:
            for nm, A in (('sleeve', Sl + [0, 0, bar]), ('lift_moving', Lm + [0, 0, bar - bar0])):
                A = A[np.all((A >= lo) & (A <= hi), axis=1)]
                if not len(A): continue
                d, _ = t.query(A); j = int(d.argmin())
                if d[j] < best[0]: best = (float(d[j]), nm, round(float(bar), 1), A[j].round(1).tolist())
        res['moving'][k] = dict(min=round(best[0], 2) if best[1] else None, what=best[1], bar=best[2] if best[1] else None, at=best[3] if best[1] else None,
                                ok=(best[1] is None) or best[0] >= 1.5)
    # ---- static: lift fixed, base model, wheels, base_v2 enclosure
    W = {}
    Pf, Tf = Mm['lift_fixed']; W['lift_fixed'] = M.samples(Pf, Tf, 1.0)
    for g in ('base', 'wheels'):
        f = os.path.join(B2, f'{g}.npz')
        if os.path.exists(f): z = np.load(f); W[g] = M.samples(z['P'].astype(float), z['T'].astype(np.int64), 1.0)
    f = os.path.join(B2, 'enc.pkl')
    if os.path.exists(f):
        for e in pickle.load(open(f, 'rb')):
            if e.get('P') is None or str(e.get('mat')) in ('HW',): continue
            W['base_v2 ' + e['name']] = M.samples(e['P'].astype(float), e['T'].astype(np.int64), 1.0)
    for k, Q in S.items():
        t = cKDTree(Q); lo, hi = Q.min(0) - 20, Q.max(0) + 20; row = {}
        for g, A in W.items():
            A = A[np.all((A >= lo) & (A <= hi), axis=1)]
            if not len(A): continue
            d, _ = t.query(A); j = int(d.argmin())
            if d[j] < 20: row[g] = (round(float(d[j]), 2), A[j].round(1).tolist())
        mn = min([v[0] for v in row.values()], default=None)
        res['static'][k] = dict(near=row, min=mn, ok=(mn is None) or mn >= 0.5)
    # ---- camera view volumes vs the heads / tabs near the crown
    for k, Q in S.items():
        if not any(s in k for s in ('C1', 'C3')): continue
        if Q[:, 2].max() < 1100: continue
        res['view'][k] = {w: round(float(col.view_clear(Q, w, 'fixed').min()), 2) for w in ('top', 'rear')}
        res['view'][k]['ok'] = all(v >= 0 for kk, v in res['view'][k].items() if kk != 'ok')
    bad = [k for sec in ('moving', 'static', 'view') for k, v in res[sec].items() if not v['ok']]
    res['verdict'] = 'C123_CHECK PASS' if not bad else f'C123_CHECK FAIL {bad}'
    json.dump(res, open(os.path.join(HERE, 'out', 'c123_check.json'), 'w'), indent=1)
    for sec in ('moving', 'static', 'view'):
        print('---', sec)
        for k, v in res[sec].items(): print(f"  {'OK ' if v['ok'] else 'BAD'} {k}: " + json.dumps({a: b for a, b in v.items() if a not in ('ok', 'near')}) + (('  near ' + json.dumps(v['near'])) if sec == 'static' and v['near'] else ''))
    print(res['verdict'])

if __name__ == '__main__': main()
