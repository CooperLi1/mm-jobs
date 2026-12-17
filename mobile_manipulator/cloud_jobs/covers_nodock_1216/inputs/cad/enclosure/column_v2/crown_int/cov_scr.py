"""Extra cover screws (main relay 2026-12-06, user: "some of these covers probably would benefit from having like 2 extra screws") + the
'every cover thread is held before the cover goes on' fix for the D1h hatch nuts. Second Mac. usage: cov_scr.py <TAG>
Patches col.py constants IN MEMORY ONLY (col.py is not edited):
  D1h hatch     : 2 -> 4 x M4x10 (+ (205, -73), (290, +73)); nut pockets turned TOP-OPEN (DIN 985 M4 dropped in from above, capped by the hatch)
  D1 x-seam     : 1 -> 2 ties per side (candidates evaluated, best kept)
  D2 shoe -> D1 : 1 -> 2 ties per side (candidates evaluated, best kept)
Checks: every new feature (nut boss, ear, screw head) vs base / wheels / base enclosure / fixed lift / other column parts (static, > 0.5) and vs the
lift moving solids + carriage_v2 sleeve over the low part of the travel (> 0.5 internal; heads also listed); patched parts valid single solids.
Writes out/cov_<TAG>.json, out/step_<TAG>/D1*.step, D2.step."""
import os, sys, json, math, time, pickle
import numpy as np
from scipy.spatial import cKDTree
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); COLD = os.path.dirname(HERE); sys.path.insert(0, COLD)
import col as K
import mesh as MS
TAG = sys.argv[1] if len(sys.argv) > 1 else 'c1'
OUT = os.path.join(HERE, 'out'); SD = os.path.join(OUT, 'step_' + TAG); os.makedirs(SD, exist_ok=True)
t0 = time.time(); R = dict(tag=TAG); box = K.box
M4H = dict(d=9.5, h=2.2)            # ISO 7380-2 M4 flange head
d = K.DOCK; t = d['t']; L = K.L

def cylz(x, y, r, z0, z1): return cq.Workplane('XY').center(x, y).circle(r).extrude(z1 - z0).translate((0, 0, z0))
def tess(w, tol=0.2): return MS.tess(w, tol, 0.3)
def samp(w, step=1.0): P, T = tess(w); return MS.samples(P, T, step)

# ------------------------------------------------------------------ others (meshes)
Mm = MS.mech()
F = pickle.load(open(os.path.join(COLD, 'cache', 'fixed.pkl'), 'rb'))
others = {k: MS.samples(*Mm[k], 2.0) for k in ('base', 'wheels', 'lift_fixed')}
for n, key, P, T in Mm['base_enc']: others['base_enc ' + n] = MS.samples(P, T, 2.0)
colp = {f['name']: MS.samples(f['P'], f['T'], 2.0) for f in F if f['P'] is not None and f['mat'] != 'glow'}
trees = {k: cKDTree(v) for k, v in list(others.items()) + list(colp.items()) if len(v)}
SL = MS.samples(*Mm['lift_moving'], 2.0)
BARS = [L.Z_MIN - K.OVERTRAVEL_LO + k for k in (0.0, 10.0, 25.0, 50.0, 100.0, 200.0)]
def mov_sets():
    for bar in BARS:
        yield f'lift_moving bar {bar:.1f}', SL + [0, 0, bar - Mm['bar0']]
        yield f'sleeve_v2 bar {bar:.1f}', MS.samples(*MS.sleeve_v2(bar), 2.0)

def clear(feat, skip=()):
    """min distance (mesh lower-bound, samples 1.0) from feature to every other thing; skip = names of the parts the feature belongs to / bolts to."""
    S = samp(feat); lo, hi = S.min(0) - 40, S.max(0) + 40; res = {}
    for k, tr in trees.items():
        if any(s in k for s in skip): continue
        dd, _ = tr.query(S, distance_upper_bound=40.0); m = float(dd.min())
        if m < 40: res[k] = round(m, 2)
    for k, Q in mov_sets():
        Q = Q[np.all((Q >= lo) & (Q <= hi), axis=1)]
        if len(Q): dd, _ = cKDTree(Q).query(S, distance_upper_bound=40.0); m = float(dd.min())
        else: m = np.inf
        if m < 40: res[k] = round(m, 2)
    return res

def worst(res): return min(res.values()) if res else 99.0

# ------------------------------------------------------------------ candidates
H = K.DOCK_HATCH
def hatch_feat(x, y):
    fz = d['mid_z'] if x < d['x_deep'] else d['shallow_z']; zb = fz - 2 * t; n = dict(af=7.2, h=5.2)
    boss = cylz(x, y, 7.0, fz - t - n['h'] - 1.0, zb + 0.01)                      # top-open DIN 985 pocket: 5.2 deep from the ledge top + 1.0 floor
    head = cylz(x, y, M4H['d'] / 2, fz, fz + M4H['h'])
    return boss, head, fz
def d1tie_feat(x, y):
    zl = K.FLOOR_Z - t; n = K.D1_TIES['nut']
    boss = cylz(x, y, K.D1_TIES['boss_r'], zl - n['h'] - K.D1_TIES['roof'], zl); head = cylz(x, y, M4H['d'] / 2, K.FLOOR_Z, K.FLOOR_Z + M4H['h'])
    return boss, head
def d2tie_feat(x, sg):
    T = K.D2_TIES; b = T['boss']; e0, e1, eh = T['ear']; HY = K.HY; Y = lambda a, c: tuple(sorted((sg * (HY - a), sg * (HY - c))))
    boss = box((x - T['w'] / 2, x + T['w'] / 2), Y(b['off'][1], b['off'][0]), (b['z0'], b['z_step'])).union(box((x - T['w'] / 2, x + T['w'] / 2), Y(b['off'][1], b['off_up']), (b['z_step'], K.SHOE_Z)))
    ear = box((x - T['w'] / 2, x + T['w'] / 2), Y(e1, e0), (K.SHOE_Z, K.SHOE_Z + eh))
    head = cylz(x, sg * (HY - T['off']), M4H['d'] / 2, K.SHOE_Z + eh, K.SHOE_Z + eh + M4H['h'])
    return boss, ear, head

R['hatch'] = {}
for (x, y) in ((205.0, -73.0), (290.0, 73.0), (205.0, 73.0), (290.0, -73.0)):
    boss, head, fz = hatch_feat(x, y)
    R['hatch'][f'{x:.0f},{y:.0f}'] = dict(boss=clear(boss, ('D1 well dock front', 'D1h')), head=clear(head, ('D1 well dock front', 'D1h')))
    print('hatch', x, y, 'boss worst', worst(R['hatch'][f'{x:.0f},{y:.0f}']['boss']), 'head worst', worst(R['hatch'][f'{x:.0f},{y:.0f}']['head']), flush=True)

R['d1tie'] = {}
for y in (60.0, 90.0, 110.0, 165.0):
    r_ = {}
    for sg in (1, -1):
        boss, head = d1tie_feat(132.0, sg * y)
        r_[sg] = dict(boss=clear(boss, ('D1 well dock',)), head=clear(head, ('D1 well dock',)))
    R['d1tie'][f'132,{y:.0f}'] = r_
    print('d1 tie y', y, {sg: (worst(v['boss']), worst(v['head'])) for sg, v in r_.items()}, flush=True)

R['d2tie'] = {}
for x in (20.0, 50.0, 70.0, 90.0, -80.0):
    r_ = {}
    for sg in (1, -1):
        boss, ear, head = d2tie_feat(x, sg)
        r_[sg] = dict(boss=clear(boss, ('D1 well dock rear', 'D2 wrap shoe')), ear=clear(ear, ('D2 wrap shoe', 'D1 well dock rear')),
                      head=clear(head, ('D2 wrap shoe',)))
    R['d2tie'][f'{x:.0f}'] = r_
    print('d2 tie x', x, {sg: (worst(v['boss']), worst(v['ear']), worst(v['head'])) for sg, v in r_.items()}, flush=True)

# ------------------------------------------------------------------ pick + rebuild patched parts (validity), with the hatch pockets turned top-open
def ok_all(dct, need=0.5): return all(worst(v) >= need for v in dct.values())
d1c = [k for k, v in R['d1tie'].items() if all(ok_all(v[sg]) for sg in (1, -1))]
d2c = [k for k, v in R['d2tie'].items() if all(ok_all({kk: vv for kk, vv in v[sg].items()}) for sg in (1, -1))]
R['d1_ok'] = d1c; R['d2_ok'] = d2c
print('D1 tie candidates OK:', d1c, ' D2 tie candidates OK:', d2c, flush=True)
pick1 = [k for k in ('132,60', '132,90', '132,110', '132,165') if k in d1c][:1]   # spread: the existing tie is at |y| 145
pick2 = [k for k in ('50', '70', '20', '90', '-80') if k in d2c][:1]
R['pick'] = dict(d1=pick1, d2=pick2)
if pick1: K.D1_TIES = dict(K.D1_TIES, pts=K.D1_TIES['pts'] + ((132.0, float(pick1[0].split(',')[1])),))
if pick2: K.D2_TIES = dict(K.D2_TIES, x=K.D2_TIES['x'] + (float(pick2[0]),))
K.DOCK_HATCH = dict(H, screws=((205.0, 73.0), (290.0, -73.0), (205.0, -73.0), (290.0, 73.0)))
Q = K.dock_parts()
# hatch pockets: col.py cuts a DIN 934 pocket open at the BOSS BOTTOM (nut pressed in from below: not held) -> fill it and cut a top-open DIN 985 pocket
n9 = dict(af=7.2, h=5.2)
for (x, y) in K.DOCK_HATCH['screws']:
    fz = d['mid_z'] if x < d['x_deep'] else d['shallow_z']; zb = fz - 2 * t; q = 'FL' if y > 0 else 'FR'
    nb = H['nut']; z0 = zb - nb['h'] - nb['roof']; zdeep = fz - t - n9['h'] - 1.0
    fill = cylz(x, y, 7.0, min(z0, zdeep), zb + 0.01)
    Q[q] = Q[q].union(fill)
    Q[q] = Q[q].cut(cylz(x, y, H['hole'] / 2 - 0.15, zdeep - 10, fz + 5))                                      # d4.2 (studio M4)
    Q[q] = Q[q].cut(cq.Workplane('XY').center(x, y).polygon(6, n9['af'] / math.cos(math.pi / 6)).extrude(n9['h']).translate((0, 0, fz - t - n9['h'])))
hatch = K.dock_hatch(); shoe = K.shoe()
R['parts'] = {}
for nm, w in list(Q.items()) + [('D1h', hatch), ('D2', shoe)]:
    s = w.val(); b = s.BoundingBox()
    R['parts'][nm] = dict(valid=bool(s.isValid()), solids=len(w.vals()) if len(w.vals()) > 1 else len(s.Solids()), vol=round(s.Volume(), 1))
    print('part', nm, R['parts'][nm], flush=True)
    cq.exporters.export(w, os.path.join(SD, f'{nm}.step'))
R['seconds'] = round(time.time() - t0)
json.dump(R, open(os.path.join(OUT, f'cov_{TAG}.json'), 'w'), indent=1, default=str)
print('done', R['seconds'], 's', flush=True)
