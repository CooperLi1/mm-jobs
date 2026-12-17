"""Meshes for checks and renders (column_v2). Enclosure parts from col.py (cached in cache/fixed.pkl, rebuilt when col.py changes);
real module meshes read from ../base_v1/cache/*.npz (lift STEP 20:34, base 22:32, arms parked 22:36; read only)."""
import os, sys, pickle, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ENC = os.path.dirname(HERE); BC = os.path.join(ENC, 'base_v1', 'cache')
C = os.path.join(HERE, 'cache'); os.makedirs(C, exist_ok=True)
sys.path.insert(0, HERE)
import col

def tess(shape, tol=0.12, ang=0.1):          # fine: no visible faceting on arcs / fillets
    s = shape.val() if hasattr(shape, 'val') else shape
    v, t = s.tessellate(tol, ang)
    return np.array([p.toTuple() for p in v], float), np.array(t, np.int64)

def fixed(force=False):
    fn = f'{C}/fixed.pkl'
    if not force and os.path.exists(fn) and os.path.getmtime(fn) > os.path.getmtime(os.path.join(HERE, 'col.py')): return pickle.load(open(fn, 'rb'))
    out = []
    for p in col.fixed_parts():
        P, T = tess(p['shape']); s = p['shape'].val(); bb = s.BoundingBox()
        out.append(dict(name=p['name'], P=P, T=T, mat=p['mat'], lift=p.get('lift', False), vol=s.Volume(), valid=s.isValid(),
                        bb=[bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax]))
    out.append(dict(name='render glow band', P=None, T=None, mat='glow', lift=False, vol=0, valid=True, bb=None))
    g = col.ringc(-0.25, 0.3, col.CZ0 + 1.6, col.BAND1 - 0.4)
    nf = col.NOTCH['front']                       # 2026-12-01: the front U-notch now runs through the band to below the crown bottom: cut the render
    g = g.cut(col.box(nf['x'], nf['y'], (nf['z'][0] - 5.0, nf['z'][1])))   # glow band too (it was drawn ACROSS the notch: eye_front showed a grey bar in the image)
    out[-1]['P'], out[-1]['T'] = tess(g)
    pickle.dump(out, open(fn, 'wb')); return out

_MOV_CACHE = {}
def moving(bar):
    """my moving parts at bar height: built once at Z_MIN and translated (blinds rebuilt: their length changes)."""
    return [dict(name=p['name'], mat=p['mat'], P=tess(p['shape'])[0], T=tess(p['shape'])[1]) for p in col.moving_parts(bar)]   # none since the fixed front

def _load(n):
    z = np.load(f'{BC}/{n}.npz'); return z['P'].astype(float), z['T'].astype(np.int64), z['S'], z['B']

LIFT_DZ = col.L.PLATE_TOP_Z - 55.0          # lift STEP drawn at plate top 55 (20:34 STEP; re-checked for the fresh one below)
FRESH = os.path.exists(os.path.join(C, 'lift.npz'))   # own cache of the CURRENT lift STEP (cache_lift.py): real cameras / e-stop, no proxies
USE_PROXIES = not FRESH
def proxy_ok(name): return not FRESH          # proxies deleted from col.py (audit F05); the fresh lift STEP carries the real cameras + e-stop
def mech():
    """dict: base (no wheels), wheels, lift_fixed (stale top items removed), lift_moving (at its STEP height) + bar0 = its bar-top z, arms."""
    if FRESH:
        z = np.load(f'{C}/lift.npz'); P, T, S, B = z['P'].astype(float), z['T'].astype(np.int64), z['S'], z['B'].copy()
        dz0 = _lift_dz(B); P = P + [0, 0, dz0]; B[:, 4:] += dz0
    else:
        P, T, S, B = _load('lift'); P = P + [0, 0, LIFT_DZ]; B = B.copy(); B[:, 4:] += LIFT_DZ
    bar = [i for i, b in enumerate(B) if 590 < b[3] - b[2] < 650 and 30 < b[5] - b[4] < 50][0]; TS = float(B[bar][5])
    fixed_side_ = lambda b: b[0] >= -30 and b[1] <= 30 and 85 <= min(abs(b[2]), abs(b[3])) and max(abs(b[2]), abs(b[3])) <= 118 and b[5] - b[4] < 40
    # 2026-12-05 v41c: the HGR15 RAIL screws (M5, heads in the rail counterbores x 49..52.5, shanks into the upright x 29..49, |y| 75.8..84.2) are FIXED;
    # the bar-window rule took the ones in z TS-260..TS+120 as moving, and at the low hard stop they landed 0.2 inside C9 (a false BAD row)
    rail_screw = lambda b: b[0] >= 28.0 and b[1] <= 57.6 and 70.0 <= min(abs(b[2]), abs(b[3])) and max(abs(b[2]), abs(b[3])) <= 90.0 and b[5] - b[4] < 12.0
    fixed_side = lambda b: fixed_side_(b) or rail_screw(b)
    mov = np.array([b[4] >= TS - 260 and b[5] <= TS + 120 and not fixed_side(b) for b in B])   # 5.2n: the side cable clips / ties / T-nuts on the +Y upright are FIXED (they fall in the bar window)
    stale = np.array([((not FRESH) and ((b[4] >= col.L.TOP_Z + 0.5) or (b[0] < -50 and abs(b[2] + b[3]) < 10 and b[4] > 1150))) or
                      False for b in B])   # fresh STEP (04:33): keep its real e-stop + cameras   # old cameras / mast / top e-stop
    tm, ts = mov[S], stale[S]
    if os.path.exists(f'{C}/base.npz'):                                       # review 2026-11-29: the CURRENT base assembly (cache_lift.py base)
        z = np.load(f'{C}/base.npz'); Pb, Tb, Sb, Bb = z['P'].astype(float), z['T'].astype(np.int64), z['S'], z['B']
    else: Pb, Tb, Sb, Bb = _load('base')
    Pa, Ta, _, _ = _load('arm')
    if os.path.exists(f'{C}/arm_b_full.npz'):                                 # coordinator 2026-11-29: the CURRENT light arm (arm_b) in the renders / checks
        za = np.load(f'{C}/arm_b_full.npz'); Pa = za['P'].astype(float) + [0, 0, col.L.Z_MIN]; Ta = za['T'].astype(np.int64)
    wh = np.array([150 < b[5] - b[4] < 215 and b[4] < 5 for b in Bb])[Sb]
    _v2 = os.path.join(C, 'base_v2_enc.pkl')                                   # review 2026-11-29 CR-2: base_v2 (+ battery pack) when cached
    enc = pickle.load(open(_v2 if os.path.exists(_v2) else f'{BC}/enc.pkl', 'rb'))
    return dict(base=(Pb, Tb[~wh]), wheels=(Pb, Tb[wh]), lift_fixed=(P, T[~tm & ~ts]), lift_moving=(P, T[tm & ~ts]), bar0=TS, arms=(Pa, Ta),
                base_enc=[(e['name'], e['key'], e['P'].astype(float), e['T'].astype(np.int64)) for e in enc],
                src=dict({n: json.load(open(f'{BC}/{n}.src.json')) for n in ('base', 'arm')}, lift=json.load(open(f'{C}/lift.src.json')) if FRESH else json.load(open(f'{BC}/lift.src.json'))),
                removed_stale=int(stale.sum()))

def _lift_dz(B):
    """the fresh STEP's datum: shift so its upright bottoms sit on the current plate top."""
    up = [b for b in B if b[5] - b[4] > 1000 and 35 < b[3] - b[2] < 45]
    return col.L.PLATE_TOP_Z - min(b[4] for b in up) if up else 0.0

def sleeve_v2(bar):
    if os.path.exists(f'{C}/sleeve2.npz'):          # carriage_v2 FINAL out/sleeve2_A.step, carriage coordinates (z above the crossbar top)
        z = np.load(f'{C}/sleeve2.npz'); return z['P'].astype(float) + [0, 0, bar], z['T'].astype(np.int64)
    """carriage_v2 PROXY from its g2.py numbers (02:31), rescaled to the column_v2 wrap: tall collar (wrap + 3 .. + 7, dz -216 .. +20.5, front edge x 112),
    keel in front of the column (|y| <= 134, x 90..390, bottom variant A), top sheets / hull (dz -61 .. +20.5), wings x 200..390 to |y| 322."""
    import math
    ci, co = col.RR(col.X0 - 3, 140.0, col.HY + 3, col.R_REAR + 3, 0.5), col.RR(col.X0 - 7, 112.0, col.HY + 7, col.R_REAR + 7, 5.0)
    s = col.prism(co, bar - 62.0, bar + 20.5).cut(col.prism(ci, bar - 66.0, bar + 25.0))   # SHORT-COLLAR fallback (audit F09/F10): collar bottom dz -62, above the deck
    for x0, x1 in ((90.0, 130.0), (130.0, 150.0), (150.0, 170.0), (170.0, 190.0), (190.0, 205.0), (205.0, 390.0)):
        xm = (x0 + x1) / 2; zb = -216.0 if xm <= 130 else (-131.0 if xm >= 205 else -216.0 + 85.0 * (1 - math.cos(math.pi * (xm - 130) / 75.0)) / 2)
        s = s.union(col.box((x0, x1), (-134.0, 134.0), (bar + zb, bar - 55.0)))
    s = s.union(col.box((112.0, 390.0), (-col.HY - 7, col.HY + 7), (bar - 61.0, bar + 20.5)))
    s = s.union(col.box((200.0, 390.0), (-322.0, 322.0), (bar - 61.0, bar + 20.5)))
    return tess(s, 0.5, 0.4)

def sleeve(bar, requested=False):
    if os.path.exists(f'{C}/sleeve.npz') and not requested:       # carriage_v1 out/sleeve.step: carriage coordinates (z above the crossbar top)
        z = np.load(f'{C}/sleeve.npz'); return z['P'].astype(float) + [0, 0, bar], z['T'].astype(np.int64)
    """carriage_v1 sleeve PROXY (its geom.py numbers: deck/collar prism + keel pod), for checks and renders only."""
    import cadquery as cq
    sys.path.insert(0, os.path.join(ENC, 'carriage_v1')); import geom as G
    d = cq.Workplane('XY').polyline(G.deck_plan()).close().extrude(G.DZ_DECK_TOP - G.DZ_BOTTOM).translate((0, 0, bar + G.DZ_BOTTOM))
    p = G.POD
    if requested:            # column_v1 request: pod rear face x >= 90 (clear of the wrap lips by 3), deep part (bar-216) ends at x 160, bar-175 to x 190, then bar-131 (needs the gusset lower-front corners trimmed)
        d = d.union(col.box((90.0, 160.0), (-p['hy'], p['hy']), (bar + p['dz_deep'], bar + G.DZ_BOTTOM + 1)))
        d = d.union(col.box((159.0, 190.0), (-p['hy'], p['hy']), (bar - 175.0, bar + G.DZ_BOTTOM + 1)))
        d = d.union(col.box((189.0, p['x1']), (-p['hy'], p['hy']), (bar + p['dz_front'], bar + G.DZ_BOTTOM + 1)))
        return tess(d, 0.5, 0.4)
    d = d.union(col.box((p['x0'], p['deep_x1']), (-p['hy'], p['hy']), (bar + p['dz_deep'], bar + G.DZ_BOTTOM + 1)))
    d = d.union(col.box((p['deep_x1'] - 1, p['x1']), (-p['hy'], p['hy']), (bar + p['dz_front'], bar + G.DZ_BOTTOM + 1)))
    return tess(d, 0.5, 0.4)

def samples(P, T, step=3.0):
    if len(T) == 0: return np.zeros((0, 3))
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; A = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    n = int(A.sum() / step ** 2) + 1; rng = np.random.default_rng(0); i = rng.choice(len(T), n, p=A / A.sum())
    u, v = rng.random(n), rng.random(n); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]
    return np.vstack([a[i] + u[:, None] * (b[i] - a[i]) + v[:, None] * (c[i] - a[i]), P[np.unique(T)]])
