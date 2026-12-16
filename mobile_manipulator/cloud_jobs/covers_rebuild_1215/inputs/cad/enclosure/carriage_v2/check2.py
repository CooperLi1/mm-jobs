"""v2 checks: (1) min distance of every sleeve / camera-kit part to every assembly group at 11 heights (both stops incl. over-travel);
(2) camera FoV solids (top front / rear from cad/lift/out/fov_top_*.step, stereo, wrist cameras in the named poses) vs the sleeve; (3) e-stop reach;
(4) insertion paths swept against the assembled robot; (5) width; (6) mast strength. Writes out/check2_<v>.json.
Distances are sampled-surface distances (2.5-3 mm sampling: about +-1.5 mm)."""
import os, sys, json, math
import numpy as np
from scipy.spatial import cKDTree, ConvexHull
import g2 as G, scene2 as SC

V = sys.argv[1] if len(sys.argv) > 1 else 'B'
S = SC.sleeve(V)
STEP = 3.0
def pts(P, T, step=STEP): return SC.samples(np.asarray(P, float), np.asarray(T), step)
def rule(d): return 'OK <= 4' if d <= 4.0 else ('OK >= 25' if d >= 25.0 else 'TRAP RANGE')
R = dict(variant=V, heights=[], pairs={}, notes=[])

# ---- sleeve + kit samples (carriage coords), labelled
SP, LAB = [], []
for p in S['parts']:
    if p['name'].startswith('PL'): continue          # blank plug only replaces the stereo module
    a = pts(p['P'], p['T']); SP.append(a); LAB += [p['name']] * len(a)
for k, (P, T) in S['kit'].items():
    a = pts(P, T); SP.append(a); LAB += ['KIT ' + k] * len(a)
SP = np.vstack(SP); LAB = np.array(LAB); NAMES = list(dict.fromkeys(LAB))
SLEEVE_ONLY = ~np.char.startswith(LAB.astype(str), 'KIT')
INTERNAL = {'SBL sleeve bracket', 'SBR sleeve bracket', 'FBL front deck bracket', 'FBR front deck bracket', }       # enclosed by the sleeve: not reachable
print('samples', len(SP), flush=True)

# ---- assembly groups
LP, LT, LMOV, LBAR = SC.lift()
lift_fixed = pts(LP, LT[~LMOV]); lift_mov = pts(LP, LT[LMOV]) - [0, 0, LBAR]          # moving group in carriage coords
def _reprofile(A):     # NOTE_TO_LIFT item 2 applied to the STEP: drop flange / gusset material below the chamfer line (130,-210)-(172.75,-150)-(189,-125)
    x, y, z = A[:, 0], np.abs(A[:, 1]), A[:, 2]
    line = np.interp(x, G.GUSSET_REPROFILE['xs'], G.GUSSET_REPROFILE['zs'])
    cut = (y > 115.5) & (y < 128.0) & (x > 165.0) & (x < 189.0) & (z < line - 0.5)
    return A[~cut]
R['notes'].append('lift moving group: real STEP 04:33 gussets / flanges (no re-profile)')
colF = [(n, pts(P, T)) for n, P, T in SC.column_fixed()]
benc, bmech, bwheels = SC.base()
base_enc = np.vstack([pts(P, T, 4.0) for n, k, P, T in benc]); base_mech = pts(*bmech, 5.0)
Pa, Ta = SC.arm('parked'); arms_p = pts(Pa, Ta)
crop = lambda A, bar: A[(A[:, 0] > -260) & (A[:, 0] < 520) & (np.abs(A[:, 1]) < 400) & (A[:, 2] > bar - 300) & (A[:, 2] < bar + 560)]
heights = list(np.linspace(G.B_LOW - G.OT_LO, G.B_HIGH + G.OT_HI, 11))
def upd(key, d, idx, bar, kind):
    for nm in NAMES:
        m = LAB[idx] == nm
        if not m.any(): continue
        dm = np.where(m, d, 1e9)
        if kind == 'moving-fixed' and FIXP is not None:          # a fixed point inside the wrap or behind the blind plane is not reachable
            fx = FIXP; inner = ((fx[:, 0] > G.COL['x0'] + 1) & (fx[:, 0] < G.COL['x1'] - 1) & (np.abs(fx[:, 1]) < G.COL['hy'] - 1)) | ((fx[:, 0] < 81) & (np.abs(fx[:, 1]) < G.COL['lip']))
            d_reach = np.where(inner, 1e9, dm)
        else:
            d_reach = dm
        j = np.argmin(dm); dd = float(dm[j]); jr = np.argmin(d_reach); dr = float(d_reach[jr])
        k = f'{nm} | {key}'
        internal = nm in INTERNAL
        if k not in R['pairs'] or dd < R['pairs'][k]['d']:
            R['pairs'][k] = dict(d=round(dd, 1), bar=round(bar, 1), kind=kind)
        if kind == 'moving-fixed':
            q = R['pairs'][k]; q.setdefault('d_reachable', 1e9)
            if dr < q['d_reachable']: q['d_reachable'] = round(dr, 1); q['bar_reachable'] = round(bar, 1)
            q['rule'] = 'internal part (enclosed)' if internal else (rule(q['d_reachable']) if q['d_reachable'] < 1e8 else 'only behind the wrap / blind')

# co-moving (independent of height): lift moving group, arms parked, column moving parts at one height (rollers ride on the carriage)
FIXP = None
KT = cKDTree(SP)
for key, A in (('lift moving (carriage, blocks, nut housing, chain end, gussets)', lift_mov), ('arms parked (STEP)', arms_p)):
    d, idx = KT.query(A[(A[:, 0] > -260) & (A[:, 0] < 520) & (A[:, 2] > -300) & (A[:, 2] < 560)], k=1); upd(key, d, idx, 0.0, 'co-moving')
print('co-moving done', flush=True)
for bar in heights:
    KT = cKDTree(SP + [0, 0, bar]); R['heights'].append(round(bar, 1))
    groups = [('lift fixed (uprights, rails, screw, BK/BF, cap, cameras, e-stop, chain fixed run)', lift_fixed, 'moving-fixed'),
              ('base_v1 enclosure', base_enc, 'moving-fixed'), ('base STEP (plate, wheel modules, electronics)', base_mech, 'moving-fixed')]
    groups += [('column ' + n, A, 'moving-fixed') for n, A in colF]
    for n, P, T in SC.column_moving(bar):
        groups.append(('column moving ' + n, pts(P, T), 'co-moving' if 'roller' in n or 'bracket' in n or 'hem' in n else 'moving (blind)'))
    for key, A, kind in groups:
        A = crop(A, bar)
        if len(A) == 0: continue
        d, idx = KT.query(A, k=1); FIXP = A; upd(key, d, idx, bar, kind); FIXP = None
    print('height', round(bar), flush=True)

# ---- FoV solids
def hull_of(P):
    h = ConvexHull(P); return h.equations
def inside(eq, X, tol=0.0): return np.all(X @ eq[:, :3].T + eq[:, 3] <= -tol, axis=1)
import cadquery as cq
fov = {}
for nm in ('fov_top_front', 'fov_top_rear'):
    fn = os.path.join(G.CAD, 'lift', 'out', nm + '.step')
    if os.path.exists(fn):
        sh = cq.importers.importStep(fn).val(); fov[nm] = np.array([v.toTuple() for v in sh.Vertices()])
st = {}
for nm, V_ in fov.items():
    eq = hull_of(V_); worst = 0
    for bar in heights:
        n = int(inside(eq, SP + [0, 0, bar], 0.5).sum()); worst = max(worst, n)
    st[nm] = dict(sleeve_points_inside_max=worst, source=nm + '.step (fixed, robot frame)')
fe = hull_of(S['frustum'][0])
st['stereo'] = dict(sleeve_points_inside=int(inside(fe, SP[SLEEVE_ONLY], 0.5).sum()), parked_arm_points_inside=int(inside(fe, arms_p, 0.5).sum()),
                    source='own frustum 65 x 43 deg, 1.5 m, from the AR0144 lens plane, 40 deg down')
# wrist cameras: square 90 x 90 deg pyramid, 1 m, from 30 mm beyond J6 along the tool axis (conservative), named poses, both arms
wr = {}
for pose in ('table_top', 'floor_ahead', 'floor_pick', 'forward_reach', 'bimanual', 'park'):
    q = G.G1.POSES[pose]; cnt = 0
    for side in (1, -1):
        qq = q if side > 0 else [-q[0], q[1], q[2], q[3], -q[4], -q[5]]
        p = G.G1.fk(qq, 0.0, side); d = (p[6] - p[5]); d /= np.linalg.norm(d); o = p[5] + 30 * d
        u = np.cross(d, [0, 0, 1.0]); u = u / np.linalg.norm(u) if np.linalg.norm(u) > 1e-6 else np.array([0, 1.0, 0]); w = np.cross(u, d)
        Vv = [o] + [o + 1000 * (d + a * u + b * w) for a in (-1, 1) for b in (-1, 1)]
        cnt += int(inside(hull_of(np.array(Vv)), SP[SLEEVE_ONLY], 0.5).sum())
    wr[pose] = cnt
st['wrist_cameras_sleeve_points_inside'] = wr
def coverage(o, ax, up, hh, vv, groups, W=240, H=180):
    ax = ax / np.linalg.norm(ax); up = up - ax * (up @ ax); up /= np.linalg.norm(up); rt = np.cross(ax, up)
    zb = np.full((H, W), 1e9); lab = np.full((H, W), -1)
    for gi, A in enumerate(groups):
        v = A - o; z = v @ ax; m = z > 20; v, z = v[m], z[m]
        u_ = (v @ rt) / z / math.tan(math.radians(hh)); w_ = (v @ up) / z / math.tan(math.radians(vv))
        m = (np.abs(u_) < 1) & (np.abs(w_) < 1); ix = ((u_[m] + 1) / 2 * (W - 1)).astype(int); iy = ((1 - w_[m]) / 2 * (H - 1)).astype(int); zz = z[m]
        order_ = np.argsort(-zz); ix, iy, zz = ix[order_], iy[order_], zz[order_]
        closer = zz < zb[iy, ix]; zb[iy[closer], ix[closer]] = zz[closer]; lab[iy[closer], ix[closer]] = gi
    return [round(100.0 * float((lab == g).mean()), 2) for g in range(len(groups))]
cov = {}
for nm in ('fov_top_front', 'fov_top_rear'):
    if nm not in fov: continue
    Vv = fov[nm]; cam = np.array([100.0, 0, 1300.0]) if 'front' in nm else np.array([-120.0, 0, 1300.0])
    dist = np.linalg.norm(Vv - cam, axis=1); near = Vv[np.argsort(dist)[:4]]; far = Vv[np.argsort(dist)[-4:]]
    o = near.mean(0); ax = far.mean(0) - o; up = np.array([0, 0, 1.0])
    fr = far - far.mean(0); hh = math.degrees(math.atan(np.abs(fr @ np.cross(ax / np.linalg.norm(ax), up / 1)).max() / np.linalg.norm(ax))) if False else 45.0
    rows = []
    for bar in heights[::2]:
        bare = [arms_p + [0, 0, bar], lift_mov + [0, 0, bar]]
        a = coverage(o, ax, up, 45.0, 35.0, bare + [SP[SLEEVE_ONLY] + [0, 0, bar]])
        b = coverage(o, ax, up, 45.0, 35.0, bare)
        rows.append(dict(bar=round(bar), image_pct_sleeve=a[2], image_pct_bare_carriage_arms=round(b[0] + b[1], 2), image_pct_with_sleeve_total=round(a[0] + a[1] + a[2], 2)))
    cov[nm] = rows
st['image_coverage'] = cov
R['fov'] = st
# ---- e-stop reach (lift STEP e-stop = fixed solids with x < -110 and z > 1250 in the lift fixed group)
es = lift_fixed[(lift_fixed[:, 0] < -100) & (lift_fixed[:, 2] > 1250) & (np.abs(lift_fixed[:, 1] - 70) < 45)]
if len(es):
    top = SP[SLEEVE_ONLY] + [0, 0, G.B_HIGH + G.OT_HI]; d, _ = cKDTree(top).query(es, k=1)
    c = es.mean(0); ax = np.array([-1, 0, 1.0]) / math.sqrt(2)
    tt = np.linspace(0, 250, 51)[:, None]; cyl_pts = c + tt * ax            # approach line of a palm along the head axis
    dd, _ = cKDTree(top).query(cyl_pts, k=1)
    R['estop'] = dict(min_dist_sleeve_at_top_stop=round(float(d.min()), 1), head_centre=[round(v, 1) for v in c],
                      approach_axis_clear_radius=round(float(dd.min()), 1), note='palm approach along the head axis up-back 45 deg; needs >= 60 mm radius free')
print('fov done', flush=True)

json.dump(R, open(os.path.join(G.HERE, 'out', f'check2_{V}.json'), 'w'), indent=1, default=str)   # partial save
# ---- insertion paths (bar at B_LOW + 400, arms parked), sweeping each part along its path against what is already there
BAR = G.B_LOW + 400.0
obst = [crop(lift_fixed, BAR) - [0, 0, BAR], lift_mov, arms_p] + [crop(A, BAR) - [0, 0, BAR] for n, A in colF] + \
       [pts(P, T) - [0, 0, BAR] for n, P, T in SC.column_moving(BAR)] + [pts(*S['kit'][k]) for k in ('mast',)]   # 2026-11-30: mast + gussets on the bar first; stereo module (bracket, camera, hood, mask) OFF while fitting
OBN = ['lift fixed', 'lift moving', 'arms parked'] + ['column ' + n for n, A in colF] + ['column moving ' + n for n, P, T in SC.column_moving(BAR)] + ['kit mast']
OBL = np.concatenate([[i] * len(a) for i, a in enumerate(obst)]); OB = np.vstack(obst)
paths = {'SBL': [((0, 60, 0), (0, 0, 0))], 'SBR': [((0, -60, 0), (0, 0, 0))],
         'KL': [((0, 0, -260), (0, 0, 0))], 'KR': [((0, 0, -260), (0, 0, 0))], 'WL': [((0, 0, -160), (0, 0, 0))], 'WR': [((0, 0, -160), (0, 0, 0))],
         'CL': [((0, 220, 30), (0, 0, 30)), ((0, 0, 30), (0, 0, 0))], 'CR': [((0, -220, 30), (0, 0, 30)), ((0, 0, 30), (0, 0, 0))],
         'TI': [((0, 0, 440), (0, 0, 0))],   # 2026-12-04: MB / PL deleted (TI opening = mast section + 2.0; TI path lengthened 260 -> 440 so the sweep starts above the mast top dz 430)
         'TCLr': [((-110, 0, 0), (0, 0, 0))], 'TCRr': [((-110, 0, 0), (0, 0, 0))], 'TCLf': [((110, 0, 0), (0, 0, 0))], 'TCRf': [((110, 0, 0), (0, 0, 0))],
         'BL': [((0, 200, 0), (0, 0, 0))], 'BR': [((0, -200, 0), (0, 0, 0))]}
order = ['SBL', 'SBR', 'WL', 'WR', 'KL', 'KR', 'CL', 'CR', 'TI', 'TCLr', 'TCRr', 'TCLf', 'TCRf', 'BL', 'BR']   # 2026-11-30 tool access: wings BEFORE the keel (the keel cove covers the wing screw heads)
byname = {p['name'].split()[0]: p for p in S['parts']}
installed = []; ins = {}
for key in order:
    if key not in byname: continue
    p = byname[key]; A = pts(p['P'], p['T'], 4.0)
    O = np.vstack([OB] + installed) if installed else OB
    OL = np.concatenate([OBL] + [np.full(len(a), 1000 + i) for i, a in enumerate(installed)]) if installed else OBL
    msk = (O[:, 0] > A[:, 0].min() - 300) & (O[:, 0] < A[:, 0].max() + 300) & (np.abs(O[:, 1]) < 420) & (O[:, 2] > A[:, 2].min() - 300) & (O[:, 2] < A[:, 2].max() + 80)
    OL = OL[msk]
    O = O[(O[:, 0] > A[:, 0].min() - 300) & (O[:, 0] < A[:, 0].max() + 300) & (np.abs(O[:, 1]) < 420) & (O[:, 2] > A[:, 2].min() - 300) & (O[:, 2] < A[:, 2].max() + 80)]
    KO = cKDTree(O); worst = (1e9, None, None, None)
    for a, b in paths[key]:
        a, b = np.array(a, float), np.array(b, float); L_ = np.linalg.norm(b - a); n = max(2, int(L_ / 5) + 1)
        for t in np.linspace(0, 1, n):
            off = a + t * (b - a)
            if np.linalg.norm(off) < 1.5: continue           # final seat: contacts by design (tabs, ledges)
            d, ii = KO.query(A + off, k=1); jm = int(np.argmin(d)); m = float(d[jm])
            if m < worst[0]:
                gi = int(OL[ii[jm]]); worst = (m, [round(v) for v in off], OBN[gi] if gi < 1000 else 'installed ' + order[gi - 1000], [round(v) for v in (A[jm] + off)])
    ins[key] = dict(path=[[list(a), list(b)] for a, b in paths[key]], min_clearance_on_path=round(worst[0], 1), at_offset=worst[1],
                    nearest=worst[2] if len(worst) > 2 else None, at_point=worst[3] if len(worst) > 3 else None)
    installed.append(A); print('path', key, ins[key]['min_clearance_on_path'], worst[1], worst[2], worst[3], flush=True)
mod = np.vstack([pts(*S['kit'][k], 4.0) for k in ('bracket', 'standoffs', 'camera', 'hood', 'mask') if k in S['kit']]); O = np.vstack([OB] + installed[:-1]); KO = cKDTree(O[(O[:, 0] > 100) & (O[:, 0] < 420) & (np.abs(O[:, 1]) < 200)])   # 2026-11-30: module = bracket + board + hood + mask onto the fixed mast tab; blank plug PL off
worst = (1e9, None)
for zoff in np.arange(400.0, 1.4, -5.0):
    d, _ = KO.query(mod + [0, 0, zoff], k=1)
    if d.min() < worst[0]: worst = (float(d.min()), zoff)
ins['STEREO module'] = dict(path=[[[0, 0, 400], [0, 0, 0]]], min_clearance_on_path=round(worst[0], 1), at_offset=[0, 0, worst[1]])
R['insertion'] = dict(bar=BAR, order=order + ['STEREO module'], parts=ins)

# ---- envelope + strength
allp = np.vstack([p['P'] for p in S['parts']])
R['envelope'] = dict(x=[round(allp[:, 0].min(), 1), round(allp[:, 0].max(), 1)], width=round(2 * np.abs(allp[:, 1]).max(), 1),
                     dz=[round(allp[:, 2].min(), 1), round(allp[:, 2].max(), 1)],
                     kit_top_dz=round(max(P[:, 2].max() for P, T in S['kit'].values()), 1))
# mast (2026-12-01, user option A): ONE 5052 .125 channel, web 64 (y) on the bar rear face + 2 flanges 32 deep bent FORWARD, feet folded off the flanges;
#   100 N at the camera (z 445) in x and in y. Centre-line section; flanges from the bar top (dz 0) to 390.
t, b, d = G.MAST['t'], 2 * G.MAST['hy'], G.MAST['depth']
A_w, A_f = b * t, (d - t) * t; xc = (A_w * t / 2 + 2 * A_f * (t + (d - t) / 2)) / (A_w + 2 * A_f)
Iy = b * t ** 3 / 12 + A_w * (t / 2 - xc) ** 2 + 2 * (t * (d - t) ** 3 / 12 + A_f * (t + (d - t) / 2 - xc) ** 2)
Ix = t * b ** 3 / 12 + 2 * ((d - t) * t ** 3 / 12 + A_f * (b / 2 - t / 2) ** 2)
L_m = 445.0; M = 100.0 * L_m
R['mast'] = dict(section=f'channel 64 x 32 x {t} (5052-H32 .125, yield 193 MPa)', Iy_mm4=round(Iy), Ix_mm4=round(Ix), lever_mm=round(L_m), moment_Nm=round(M / 1000, 1),
                 stress_foreaft_MPa=round(M * max(xc, d - xc) / Iy, 1), stress_side_MPa=round(M * b / 2 / Ix, 1), margin_on_yield=round(193.0 / (M * max(xc, d - xc) / Iy), 2),
                 tip_deflection_foreaft_mm=round(100.0 * L_m ** 3 / (3 * 70300.0 * Iy), 2),
                 foot='2 x M8 + washer through the feet into the top-slot T-nuts (279, +-50) + 2 x M8 web -> rear-slot T-nuts (dz -20, +-30)')
json.dump(R, open(os.path.join(G.HERE, 'out', f'check2_{V}.json'), 'w'), indent=1, default=str)
bad = {k: v for k, v in R['pairs'].items() if v['kind'] == 'moving-fixed' and v['rule'] == 'TRAP RANGE'}
print('TRAP-range pairs:', bad); print(json.dumps({k: R[k] for k in ('fov', 'envelope', 'mast', 'insertion')}, indent=0, default=str)[:4000])
