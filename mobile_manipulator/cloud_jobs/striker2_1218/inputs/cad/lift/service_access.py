"""DFA H1 (2026-12-02): can the lift's routine-service items be reached from the FRONT (crown + C8a off) without the battery out?
Read-only use of column_v2 (col.py, mesh.py caches: fixed.pkl, lift.npz = lift 5.2v CHECKED STEP, sleeve2.npz, base_v2_enc.pkl incl. the pack).
Mesh model: obstacles = sampled surface points (2 mm). Tool model per item:
  L-key   : short arm along the screw axis (r = key/2 + 1) + long arm perpendicular (r 3), searched every 15 deg about the axis;
            the hand = a d50 sphere-capsule over the outer 40 mm of the long arm; the FOREARM = a d60 capsule from the hand to a point
            outside the column (front opening plane x 125, |y| <= 105, z 300..1240, or top plane z 1262), length <= 380 (elbow outside).
            Pass = a contiguous >= 60 deg sector of key angles with every segment clear (ratchet by flipping the key).
  driver  : ball-end driver (tilt <= 25 deg from the axis), shaft r 2.5 x 150 + handle r 16 x 100, forearm from the handle end as above.
  coupler : grease coupler r 8 x 40 along the nipple axis (straight) or r 8 x 25 + 90 deg (angle coupler), hose r 5 straight to outside.
  hand    : finger/hand reach to a surface point: hand capsule r 25 over the last 90 mm + forearm r 30 to outside.
Scenario 'front' = crown C2 + C2s ring + H1 handle off, camera strip + both cameras + C2f / C2r off, C8a + C8b off; D1 / D2 / wrap / battery / dome ON.
python -I service_access.py [--render]  -> out/service_access.json (+ renders/svc_*.png)"""
import os, sys, json, math, pickle, time
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); CAD = os.path.dirname(HERE)
COL = os.path.join(CAD, 'enclosure', 'column_v2'); sys.path.insert(0, HERE)
import params_lift as P

OBS_BOX = (np.array([-160.0, -200.0, 40.0]), np.array([460.0, 200.0, 1600.0]))
REMOVED = ('C2 crown', 'C2s-a', 'C2s-b', 'H1 carry handle', 'C2f', 'C2r', 'C8a', 'C8b', 'render glow', 'LED COB', 'WIFI')
LIFT_NAMES = {402: 'carriage plate', 403: 'gusset -Y', 405: 'gusset +Y', 453: 'block -Y low', 455: 'block -Y up', 457: 'block +Y low', 459: 'block +Y up',
              462: 'nut housing', 463: 'ball nut', 408: 'draw-wire clamp', 461: 'striker', 0: 'upright -Y', 2: 'upright +Y', 1: 'rail -Y', 3: 'rail +Y',
              34: 'draw-wire sensor', 36: 'draw-wire bracket', 80: 'servo', 81: 'motor bracket', 12: 'BK12 support plate', 38: 'BK12', 73: 'BF12',
              78: 'ball screw', 82: 'lower switch', 90: 'lower switch mount', 91: 'upper switch', 99: 'upper switch mount', 37: 'top cap',
              23: 'e-stop bracket', 30: 'chain fixed adapter', 18: 'cable bundle', 5: 'foot bracket -Y', 9: 'foot bracket +Y'}


def samples(Pm, T, step=2.0):
    if len(T) == 0: return np.zeros((0, 3))
    a, b, c = Pm[T[:, 0]], Pm[T[:, 1]], Pm[T[:, 2]]; A = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    n = int(A.sum() / step ** 2) + 1; rng = np.random.default_rng(0); i = rng.choice(len(T), n, p=A / A.sum())
    u, v = rng.random(n), rng.random(n); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]
    pts = a[i] + u[:, None] * (b[i] - a[i]) + v[:, None] * (c[i] - a[i])
    return np.vstack([pts, Pm[np.unique(T)]])


def lift_mesh():
    z = np.load(os.path.join(COL, 'cache', 'lift.npz')); Pm, T, S, B = z['P'].astype(float), z['T'].astype(np.int64), z['S'], z['B'].copy()
    up = [b for b in B if b[5] - b[4] > 1000 and 35 < b[3] - b[2] < 45]; dz0 = P.PLATE_TOP_Z - min(b[4] for b in up)
    Pm = Pm + [0, 0, dz0]; B[:, 4:] += dz0
    bar = [i for i, b in enumerate(B) if 590 < b[3] - b[2] < 650 and 30 < b[5] - b[4] < 50][0]; TS = float(B[bar][5])
    fixed_side = lambda b: b[0] >= -30 and b[1] <= 30 and 85 <= min(abs(b[2]), abs(b[3])) and max(abs(b[2]), abs(b[3])) <= 118 and b[5] - b[4] < 40
    mov = np.array([b[4] >= TS - 260 and b[5] <= TS + 120 and not fixed_side(b) for b in B])
    cam = np.array([b[4] > P.CAP_Z0 + 4.0 and b[1] < 130 and b[0] > -140 and abs(b[2] + b[3]) < 60 for b in B])   # camera strip, standoffs, cameras
    return Pm, T, S, B, TS, mov, cam


class Scene:
    def __init__(self, bar, strip_off=True, keep=()):
        self.bar = bar; Pm, T, S, B, TS, mov, cam = lift_mesh(); self.TS = TS
        self.pts, self.lab = [], []
        def add(name, pts):
            lo, hi = OBS_BOX; m = np.all((pts >= lo) & (pts <= hi), axis=1)
            if m.any(): self.pts.append(pts[m]); self.lab += [name] * int(m.sum())
        for sid in np.unique(S):
            if strip_off and cam[sid]: continue
            Ts = T[S == sid]; Pp = Pm + ([0, 0, bar - TS] if mov[sid] else 0)
            add(('lift ' + LIFT_NAMES.get(int(sid), f'#{sid}')) + (' (carriage)' if mov[sid] else ''), samples(Pp, Ts))
        for f in pickle.load(open(os.path.join(COL, 'cache', 'fixed.pkl'), 'rb')):
            if f['P'] is None or any(f['name'].startswith(r) for r in REMOVED) and not any(f['name'].startswith(k) for k in keep): continue
            add('col ' + f['name'].split(' (')[0], samples(f['P'], f['T']))
        z = np.load(os.path.join(COL, 'cache', 'sleeve2.npz')); add('carriage_v2 sleeve', samples(z['P'].astype(float) + [0, 0, bar], z['T'].astype(np.int64), 2.5))
        for e in pickle.load(open(os.path.join(COL, 'cache', 'base_v2_enc.pkl'), 'rb')):
            add('base ' + e['name'], samples(e['P'].astype(float), e['T'].astype(np.int64), 3.0))
        za = np.load(os.path.join(CAD, 'enclosure', 'base_v1', 'cache', 'arm.npz')) if not os.path.exists(os.path.join(COL, 'cache', 'arm_b_full.npz')) else np.load(os.path.join(COL, 'cache', 'arm_b_full.npz'))
        add('arms (parked)', samples(za['P'].astype(float) + [0, 0, bar], za['T'].astype(np.int64), 4.0))
        self.pts = np.vstack(self.pts); self.lab = np.array(self.lab); self.tree = cKDTree(self.pts)

    def seg_hits(self, p0, p1, r, ignore=None):
        """obstacle points within r of segment p0-p1 (minus an ignore sphere (c, R)); returns (min clearance, nearest label)."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); d = p1 - p0; L = np.linalg.norm(d)
        if L < 1e-6: return 99.0, ''
        u = d / L; idx = self.tree.query_ball_point((p0 + p1) / 2, L / 2 + r + 15.0)
        if not idx: return 99.0, ''
        Q = self.pts[idx] - p0; s = np.clip(Q @ u, 0, L); dist = np.linalg.norm(Q - np.outer(s, u), axis=1)
        if ignore is not None:
            keep = np.linalg.norm(self.pts[idx] - ignore[0], axis=1) > ignore[1]; dist = np.where(keep, dist, 99.0)
        k = int(np.argmin(dist)); return float(dist[k] - r), self.lab[idx[k]]


def _perp(a):
    a = np.asarray(a, float); a /= np.linalg.norm(a); t = np.array([0, 0, 1.0]) if abs(a[2]) < 0.9 else np.array([1.0, 0, 0])
    e1 = np.cross(a, t); e1 /= np.linalg.norm(e1); return a, e1, np.cross(a, e1)


EXITS_FRONT = [np.array([125.0, y, z]) for y in np.arange(-100, 101, 20) for z in np.arange(300, 1241, 40)]
NEAR_EXITS = 16   # forearm: try the 16 nearest exit points only (speed)
EXITS_TOP = [np.array([x, y, 1262.0]) for x in np.arange(-100, 111, 20) for y in np.arange(-140, 141, 20)]


def forearm(sc, p, exits, r=28.0, Lmax=380.0, ign=None):
    best = (-99.0, '', None)
    ex = [e for e in exits if np.linalg.norm(e - p) <= Lmax]
    ex.sort(key=lambda e: np.linalg.norm(e - p))
    for e in ex[:NEAR_EXITS]:
        c, lab = sc.seg_hits(p, e, r, ign)
        if c > best[0]: best = (c, lab, e)
        if c > 0: return best
    return best


def lkey(sc, head, axis, key, short, long_, exits, sector=60.0):
    """head = head top point; axis = direction out of the head. Returns dict(ok, sector, angles...)."""
    a, e1, e2 = _perp(axis); head = np.asarray(head, float); s_end = head + a * short; ign = (head - a * 30.0, 30.9)
    c0, l0 = sc.seg_hits(head + a * 0.5, s_end, key / 2 + 1.0, ign)
    ok_ang, worst = [], {}
    for k in range(24):
        t = math.radians(15 * k); dvec = math.cos(t) * e1 + math.sin(t) * e2
        g = s_end + dvec * long_
        c1, l1 = sc.seg_hits(s_end, g, 3.0, ign); c2, l2 = sc.seg_hits(s_end + dvec * (long_ - 40), g, 20.0, ign)
        cf, lf, ex = forearm(sc, g, exits, ign=ign) if min(c1, c2) > 0 else (-99, '', None)
        ok = c0 > 0 and c1 > 0 and c2 > 0 and cf > 0; ok_ang.append(ok)
        worst[15 * k] = (round(min(c1, c2, cf), 1), l1 if c1 <= min(c2, cf) else (l2 if c2 <= cf else lf))
    run = best = 0
    for o in ok_ang + ok_ang:
        run = run + 1 if o else 0; best = max(best, run)
    sect = min(best, 24) * 15
    return dict(ok=bool(c0 > 0 and sect >= sector), short_arm_clear=round(c0, 1), short_arm_hit=l0, sector_deg=sect,
                blocked_by=sorted({v[1] for v in worst.values() if v[0] <= 0})[:5])


def driver(sc, head, axis, exits, r_shaft=2.5, L=150.0, tilt=25.0):
    a, e1, e2 = _perp(axis); head = np.asarray(head, float); ign = (head - a * 30.0, 30.9); best = None
    for tl in (0.0, 10.0, 18.0, 25.0):
        if tl > tilt: continue
        for k in range(1 if tl == 0 else 12):
            t = math.radians(30 * k); d = math.cos(math.radians(tl)) * a + math.sin(math.radians(tl)) * (math.cos(t) * e1 + math.sin(t) * e2)
            c1, l1 = sc.seg_hits(head + d * 0.5, head + d * L, r_shaft, ign); e = head + d * L
            c2, l2 = sc.seg_hits(e, e + d * 100.0, 16.0, ign) if c1 > 0 else (-99, '')
            cf, lf, ex = forearm(sc, e + d * 100.0, exits, ign=ign) if c2 > 0 else (-99, '', None)
            res = dict(ok=bool(c1 > 0 and c2 > 0 and cf > 0), tilt=tl, clear=round(min(c1, c2, cf), 1), hit=l1 if c1 <= 0 else (l2 if c2 <= 0 else lf))
            if res['ok']: return res
            if best is None or res['clear'] > best['clear']: best = res
    return best


def coupler(sc, tip, axis, exits):
    """grease coupler on a nipple: tip = nipple tip, axis = out of the nipple."""
    a, e1, e2 = _perp(axis); tip = np.asarray(tip, float); ign = (tip - a * 30.0, 30.9); out = {}
    c1, l1 = sc.seg_hits(tip, tip + a * 40.0, 8.0, ign)
    cf, lf, _ = forearm(sc, tip + a * 40.0, exits, r=5.0, Lmax=600, ign=ign) if c1 > 0 else (-99, '', None)
    out['straight'] = dict(ok=bool(c1 > 0 and cf > 0), clear=round(min(c1, cf), 1), hit=l1 if c1 <= 0 else lf)
    best = None
    for k in range(12):
        t = math.radians(30 * k); d = math.cos(t) * e1 + math.sin(t) * e2; c1, l1 = sc.seg_hits(tip, tip + a * 18.0, 8.0, ign)
        c2, l2 = sc.seg_hits(tip + a * 18.0, tip + a * 18.0 + d * 25.0, 8.0, ign)
        q = tip + a * 18.0 + d * 25.0; cf, lf, _ = forearm(sc, q, exits, r=5.0, Lmax=600, ign=ign) if min(c1, c2) > 0 else (-99, '', None)
        r_ = dict(ok=bool(min(c1, c2, cf) > 0), dir_deg=30 * k, clear=round(min(c1, c2, cf), 1), hit=l1 if c1 <= 0 else (l2 if c2 <= 0 else lf))
        if r_['ok']: best = r_; break
        if best is None or r_['clear'] > best['clear']: best = r_
    out['angle90'] = best; out['ok'] = out['straight']['ok'] or best['ok']; return out


def hand(sc, p, approach, exits):
    """fingertip at p, coming from direction approach (unit, pointing from p back toward the hand)."""
    p = np.asarray(p, float); a = np.asarray(approach, float); a /= np.linalg.norm(a)
    c1, l1 = sc.seg_hits(p + a * 25.0, p + a * 90.0, 20.0, (p, 20.0))
    cf, lf, _ = forearm(sc, p + a * 90.0, exits) if c1 > 0 else (-99, '', None)
    return dict(ok=bool(c1 > 0 and cf > 0), clear=round(min(c1, cf), 1), hit=l1 if c1 <= 0 else lf)


def slab_clear(sc, lo, hi, own=()):
    m = np.all((sc.pts > lo + 0.3) & (sc.pts < hi - 0.3), axis=1)
    labs = sorted({l for l in sc.lab[m] if not any(l.startswith(o) for o in own)})
    return labs


def _dump(R, grp):
    json.dump(R, open(os.path.join(HERE, 'out', 'service_access.json'), 'w'), indent=1, default=str)
    print('==', grp, flush=True)
    for k, v in R['items'][grp].items():
        ok = v.get('ok') if isinstance(v, dict) and 'ok' in v else (not v if isinstance(v, list) else None)
        print('  ', {True: 'OK ', False: '-- ', None: '   '}[ok], k, {kk: vv for kk, vv in v.items() if kk != 'ok'} if isinstance(v, dict) else v, flush=True)


def main(render=False):
    t0 = time.time(); import assembly as A
    H = dict(M8_7984=5.0, M3_4762=3.0, M5_7984=3.5, M4_4762=4.0, M8_4762=8.0, M5_7380=2.75, M3_7380=1.65, M4_7380=2.2)   # rev 5.2x: switch M3 and draw-wire M4 are ISO 7380 (consolidation L3 / L5)
    hk = lambda s: P.HEAD[(P.HW[s.spec][0].split()[-1], P.HW[s.spec][1])][1]   # head height from the spec (follows params)
    fx = {}
    for s in A.fixed_screws(): fx.setdefault(s.spec, []).append(s)
    cx = {}
    for s in A.carriage_screws(): cx.setdefault(s.spec, []).append(s)
    top = lambda s, h, bar=0.0: np.array(s.pos, float) + np.array(s.out, float) * h + [0, 0, bar if s.moving else 0.0]
    R = dict(meta=dict(lift_src=json.load(open(os.path.join(COL, 'cache', 'lift.src.json'))), run=time.strftime('%Y-%m-%d %H:%M:%S'),
                       scenario='crown + C2s + handle off, camera strip off, C8a + C8b off; D1 / D2 / wrap / battery ON'), items={})
    LO, HI = P.Z_MIN, P.Z_MAX
    # ---- 0. C8a removal (carriage at the BOTTOM) ----
    sc = Scene(LO); print('scene LOW', len(sc.pts), round(time.time() - t0), 's', flush=True)
    fr_low = [e for e in EXITS_FRONT]
    c8 = {}
    for sg in (1, -1):
        head = np.array([114.0 + 2.75, sg * 95.5, 140.0])
        c8[f'C8a bottom M5 y {sg * 95.5:+g} (3 mm L-key, D1 fitted)'] = lkey(sc, head, (1, 0, 0), 3.0, 20.0, 63.0, [np.array([x, sg * 95.5 + dy, z]) for x in (130.0, 145.0, 160.0) for dy in (-40.0, 0.0, 40.0) for z in (320.0, 360.0)])
    # slide-up path of C8a + C8b (strip off): every obstacle point inside the panel slabs over z 132 .. 1250 + 320
    c8['C8a slide-up 320 (obstacles in the slabs)'] = dict(acrylic=slab_clear(sc, np.array([111.0, -114.75, 132.0]), np.array([114.0, 114.75, 1250.0 + 320.0]), own=('col C8',)),
                                                          tubes=slab_clear(sc, np.array([85.6, -61.0, 132.0]), np.array([111.0, 61.0, 1236.0 + 320.0]), own=('col C8',)))
    c8['tilt-out zone x 114..420, |y| <= 115, z bar+25 .. 1570'] = slab_clear(sc, np.array([114.0, -115.0, LO + 25.0]), np.array([420.0, 115.0, 1570.0]))
    R['items']['0 C8a removal'] = c8; _dump(R, '0 C8a removal')
    # ---- items needing the carriage LOW (lower switch at its stop, draw-wire, coupler) ----
    it = {}
    sw = sorted(fx['sw'], key=lambda s: s.pos[2]); swm = sorted(fx['sw_mount'], key=lambda s: s.pos[2])
    ex_all = EXITS_FRONT + EXITS_TOP
    for s in sw[:2]: it[f'lower switch M3 {tuple(round(v, 1) for v in s.pos)} 2.5 L-key'] = lkey(sc, top(s, hk(s)), s.out, 2.5, 18.0, 56.0, ex_all)
    for s in swm[:2]: it[f'lower switch mount M8 {tuple(round(v, 1) for v in s.pos)} 5 L-key'] = lkey(sc, top(s, H['M8_7984']), s.out, 5.0, 28.0, 85.0, ex_all)
    it['lower switch: hand to the lever / feeler (from behind, x -75)'] = hand(sc, (-75.0, -70.0, 305.0), (1, 0, 0), ex_all)
    if not getattr(P, 'DW_TOP', None):                                   # pre-5.2x: sensor on the shelf in the bottom bay
        for s in fx.get('dwbody', []): it[f'draw-wire sensor M5 {tuple(round(v, 1) for v in s.pos)} ball-end 3'] = driver(sc, top(s, H['M5_7984']), s.out, ex_all)
        for s in fx.get('dwbase', []): it[f'draw-wire bracket M8 {tuple(round(v, 1) for v in s.pos)} 5 L-key'] = lkey(sc, top(s, H['M8_7984']), s.out, 5.0, 28.0, 85.0, ex_all)
        it['draw-wire sensor body: hand to its front face (x 12, y 20, z 120)'] = hand(sc, (12.0, 20.0, 120.0), (1, 0, 0.6), ex_all)
    R['items']['A carriage LOW'] = it; _dump(R, 'A carriage LOW')
    del sc
    # ---- items with the carriage HIGH ----
    sc = Scene(HI); print('scene HIGH', round(time.time() - t0), 's', flush=True); it = {}
    for s in sw[2:]: it[f'upper switch M3 {tuple(round(v, 1) for v in s.pos)} 2.5 L-key'] = lkey(sc, top(s, hk(s)), s.out, 2.5, 18.0, 56.0, ex_all)
    for s in swm[2:]: it[f'upper switch mount M8 {tuple(round(v, 1) for v in s.pos)} 5 L-key'] = lkey(sc, top(s, H['M8_7984']), s.out, 5.0, 28.0, 85.0, ex_all)
    it['upper switch: hand to the lever / feeler (from above)'] = hand(sc, (-75.0, -70.0, 1180.0), (0, 0, 1), ex_all)
    for s in sw[:2]: it[f'lower switch M3 {tuple(round(v, 1) for v in s.pos)} 2.5 L-key, carriage HIGH'] = lkey(sc, top(s, hk(s)), s.out, 2.5, 18.0, 56.0, ex_all)
    for s in swm[:2]: it[f'lower switch mount M8 {tuple(round(v, 1) for v in s.pos)} 5 L-key, carriage HIGH'] = lkey(sc, top(s, H['M8_7984']), s.out, 5.0, 28.0, 85.0, ex_all)
    it['lower switch: hand to the lever (carriage HIGH, via the middle bay)'] = hand(sc, (-62.0, -60.0, 305.0), (0.6, 0.8, 0), ex_all)
    for s in cx['dwend']: it['draw-wire end ring M4 (carriage HIGH) ball-end 2.5 ' + ('from above through the d11 cap hole (sensor lifted)' if getattr(P, 'DW_TOP', None) else 'from below')] = driver(sc, top(s, hk(s), HI), s.out, ex_all)
    if getattr(P, 'DW_TOP', None):                                       # rev 5.2x: sensor + C bracket on the top cap (crown off)
        for s in fx.get('dwfoot', []): it[f'draw-wire bracket foot M4 {tuple(round(v, 1) for v in s.pos)} 2.5 key from above'] = driver(sc, top(s, hk(s)), s.out, ex_all)
        for s in fx.get('dwbody', []): it[f'draw-wire sensor M5 {tuple(round(v, 1) for v in s.pos)} 3 key from above'] = driver(sc, top(s, H['M5_7984']), s.out, ex_all)
    for s in cx['dwclamp']: it[f'draw-wire clamp M4 {tuple(round(v, 1) for v in s.pos)} (front of the plate)'] = driver(sc, top(s, hk(s), HI), s.out, ex_all)
    for s in fx['chain_fix']: it[f'chain fixed bracket M8 {tuple(round(v, 1) for v in s.pos)} 5 L-key'] = lkey(sc, top(s, H['M8_7984']), s.out, 5.0, 28.0, 85.0, ex_all)
    for s in fx['chain']: it[f'chain fixed terminal M5 {tuple(round(v, 1) for v in s.pos)} 4 L-key'] = lkey(sc, top(s, 3.5), s.out, 4.0, 25.0, 70.0, ex_all)
    for z in (450.0, 600.0):
        it[f'chain fixed run, inner face (x -77, y 13, z {z:g}): hand'] = hand(sc, (-77.0, 13.0, z), (0.5, 0.86, 0), ex_all)
        it[f'chain moving run, inner face (x -77, y 83, z {z + 300:g}): hand'] = hand(sc, (-77.0, 83.0, z + 300.0), (0.5, -0.86, 0), ex_all)
    dzb = HI - P.Z_MIN - 400.0   # STEP carriage at mid travel: nipple z 560 / 672 at bar 784.45
    for sy in (-1, 1):
        it[f'rail block LOWER nipple y {sy * 83.6:+g} (carriage HIGH)'] = coupler(sc, (64.0, sy * 83.6, 560.0 + dzb), (0, 0, -1), ex_all)
        it[f'rail block UPPER nipple y {sy * 83.6:+g} (carriage HIGH)'] = coupler(sc, (64.0, sy * 83.6, 672.0 + dzb), (0, 0, -1), ex_all)
    for z in (450.0, 700.0):
        it[f'ball screw thread x 42, z {z:g}: brush / hand from the front'] = hand(sc, (42.0, -19.1, z), (1, 0.25, 0), ex_all)
    it['BF12 / screw top: hand from above (x 50, z 1225)'] = hand(sc, (50.0, -19.1, 1222.0), (0, 0, 1), ex_all)
    for s in fx['estop']: it[f'e-stop bracket M8 {tuple(round(v, 1) for v in s.pos)} 5 L-key'] = lkey(sc, top(s, H['M8_7984']), s.out, 5.0, 28.0, 85.0, ex_all)
    R['items']['B carriage HIGH'] = it; _dump(R, 'B carriage HIGH')
    json.dump(R, open(os.path.join(HERE, 'out', 'service_access.json'), 'w'), indent=1, default=str)
    for grp, d in R['items'].items():
        print('==', grp)
        for k, v in d.items(): print('  ', 'OK ' if (v.get('ok') if isinstance(v, dict) else not v) else '-- ', k, {kk: vv for kk, vv in v.items() if kk != 'ok'} if isinstance(v, dict) else v)
    print('done', round(time.time() - t0), 's')


if __name__ == '__main__':
    main('--render' in sys.argv)
