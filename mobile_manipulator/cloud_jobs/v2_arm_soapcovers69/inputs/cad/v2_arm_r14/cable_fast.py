"""Cable clearance from part point clouds (numpy / scipy, runs on the desk Mac in under a minute). Input: clouds.npz from sweep_all_v2b.py (link|kind|name), loop shapes diag/loops/*.npz.
Gap = distance from the cable centre line to the part surface minus the cable radius (point spacing 1 mm: reads up to 0.1 high).
Every fixed run and loop is checked in its own link frame with the NEXT joint at 8 steps and the PREVIOUS joint at 8 steps. Hits where the bare arm is already in self-collision are dropped.
usage: cable_fast.py clouds.npz [max gap to list]"""
import sys, os, glob, math, itertools, collections, numpy as np
from scipy.spatial import cKDTree
H = os.path.dirname(os.path.abspath(__file__)); Z = np.load(sys.argv[1]); LIM = float(sys.argv[2]) if len(sys.argv) > 2 else 1.5
C = {}
for k in Z.files: l, kd, n = k.split('|', 2); C[n] = (int(l), kd, Z[k].astype(float))
if os.environ.get('CARR', os.path.join(H, 'diag', 'carriage_static_j1L.npz')) and os.path.exists(os.environ.get('CARR', os.path.join(H, 'diag', 'carriage_static_j1L.npz'))):    # 2026-12-14: crossbar, gusset, sliders, carriage hardware, deck guard (grommets cut), left-arm J1 frame, static (link 0)
    _cz = np.load(os.environ.get('CARR', os.path.join(H, 'diag', 'carriage_static_j1L.npz')))
    for k in _cz.files: C['CAR_' + k] = (0, 'carriage', _cz[k].astype(float))
T = {n: cKDTree(c[2]) for n, c in C.items()}
Z2, X3, Z3, X4, Z4, X5 = 162.2, 264., 162.2, 509., 292.2, 595.
AX = {1: ((0, 0, 0), (0, 0, 1)), 2: ((0, 0, Z2), (0, -1, 0)), 3: ((X3, 0, Z3), (0, -1, 0)), 4: ((X4, 0, Z4), (0, -1, 0)), 5: ((X5, 0, 0), (0, 0, 1)), 6: ((0, 0, Z4), (1, 0, 0))}
QR = {1: (-90, 155), 2: (-10, 186), 3: (-181.5, 5), 4: (-88, float(os.environ.get('Q4MAX', 85))), 5: (-90, 90), 6: (-135, 135)}      # q4 -90 / +85: the firmware limits (2026-12-13 A11 option 1, USER via main: V2-Q4MAX q4 <= 85, was 90; the hard stop stays 92 for the part sweeps)
def rot(j, d):
    p, a = np.array(AX[j][0], float), np.array(AX[j][1], float); t = math.radians(d); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); R = np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K; return R, p - R @ p
def fk(l, q):
    R, t = np.eye(3), np.zeros(3)
    for j in range(l, 0, -1):
        if q.get(j): r, s = rot(j, q[j]); t = r @ t + s; R = r @ R
    return R, t
def u_(v): return v / np.linalg.norm(v)
def fil(P, Rr):
    Q = [np.array(p, float) for p in P]; o = [Q[0]]; rs = []
    for i in range(1, len(Q) - 1):
        a, b, c = Q[i - 1], Q[i], Q[i + 1]; u, v = u_(b - a), u_(c - b); th = math.acos(np.clip(u @ v, -1, 1))
        if th < .02: o.append(b); continue
        la, lc = np.linalg.norm(b - a) * (1 if i == 1 else .5), np.linalg.norm(c - b) * (1 if i == len(Q) - 2 else .5); rr = min(Rr, min(la, lc) / math.tan(th / 2)); rs.append(round(float(rr), 1))
        p0 = b - u * rr * math.tan(th / 2); w = u_(v - (v @ u) * u); cc = p0 + w * rr; o += [cc + rr * (-w * math.cos(k / 8 * th) + u * math.sin(k / 8 * th)) for k in range(9)]
    return np.array(o + [Q[-1]]), rs
def dens(x, h=.8):
    o = []
    for a, b in zip(x[:-1], x[1:]): n = max(1, int(np.linalg.norm(b - a) / h)); o.append(a + (b - a) * np.arange(n)[:, None] / n)
    return np.vstack(o + [x[-1:]])
pol = lambda r, t, z: (r * math.cos(math.radians(t)), r * math.sin(math.radians(t)), z)
FIX = {}
LT_ROT = float(os.environ.get('LT_ROT', '102'))          # 2026-12-14 K-PARKW1: J1 tray LT / drum LD turned 102 deg CCW (loops_v2b.py LT_ROT, cloud v2_arm_j1loop_inboard); 0 = the 12-10..13 routes
J1LEADS = (('USB', 27.8), ('AC1', 33.95), ('AB1', 40.55), ('AA2', 47.15))       # stacked on edge in the tray / on the drum, lowest first. 2026-12-14 s6: real ODs (electrical) USB 6.0 / AC1 6.2 / AB1 6.9 / AA2 6.2, pitch = mean OD + 0.05 (was 27.8 / 34.1 / 40.4 / 46.7 at 6.2: AB1 -0.25 to its neighbours); AA2 top 50.25 < LT wall 51
J1OD = {'USB': 6.0, 'AC1': 6.2, 'AB1': 6.9, 'AA2': 6.2}
if LT_ROT == 0:
    for k, (n, (x, y), z) in enumerate((('USB', (-76.5, -66), 27.8), ('AC1', (-76.5, -73.5), 34.1), ('AB1', (-68.5, -73.5), 40.4), ('AA2', (-64, -82), 46.7))):      # lowest = nearest the way out, so no lead crosses a riser
        FIX['rise ' + n] = (0, 6.2, [(x, y, -5), (x, y, z), pol(138, 183, z), pol(138, 170, z)], 19)
        x1, y1, y2, z2, x2 = ((-71.3, -55.3, -31.4, 89.7, -68.6), (-73.3, -33.0, -43.2, 74.4, -77.3), (-73.4, -33.9, -26.9, 96.6, -74.2), (-75.7, -19.4, -25.8, 80.0, -84.4))[k]
        b = ((-75.2, -69.2), (-68.8, -69.2), (-68.8, -62.8), (-75.2, -62.8))[(2, 1, 3, 0)[k]]      # found by search (opt2): up past the B1 base edge (x -66), inside the tray rim (r < 85 below z 57), no crossings, R 19
        FIX['drum up ' + n] = (1, 6.2, [pol(76.4, 183, z), (x1, y1, z + 1), (x2, y2, z2), (*b, 112), (*b, 128)], 19)
else:
    # ---- 2026-12-14 J1 leads re-routed for the turned tray (LT_ROT 102). Static tie theta TS = 170 + ROT (r 138.3), drum tie 185 + ROT + q1 (link 1), window theta TS+6..TS+24, r 97..128.
    # RISE (link 0, static): the 4 risers stand on one line through the window pointing at the tie, concentric vertical -> horizontal bends (centre z 8.8 below the floor,
    # R 19 / 25.3 / 31.6 / 37.9: USB lowest and nearest the tie, so no lead crosses a riser), then one R 20 plan turn onto the fold wall (r 138.3) into the loop start at TS heading -theta.
    # Search (diag/j1leads_rot102.py): plan corner 12 beyond the tie (>= its R 19 tangent 11.0), line at 62 deg, bend centre 13 from the corner: every riser + the sloped part through the floor (z 20.5..27.5) >= 1.0 inside the window (tight: the window is just big enough).
    TS = 170.0 + LT_ROT; _tie = np.array(pol(138.3, TS, 0)[:2]); _td = np.array((math.sin(math.radians(TS)), -math.cos(math.radians(TS))))
    # 2026-12-14 (electrical: old riser bases sat inside crossbar_4080, Main x 259..339, J1 z -40..0): risers moved just behind the bar's rear face, line at 19 deg
    # (USB / AC1 / AB1 / AA2 at Main L x 344.4 / 350.3 / 356.3 / 362.2, y 110.6..116.8), vertical from J1 z -30 (electrical hand-off) to the bend centre z 8.5; window theta TS+8.5..TS+27.5, r 130.5..141.3.
    # Search: scratchpad rise2/sb2.py with carriage clouds (crossbar, gusset, sliders, heads, deck guard with grommets): bar 2.3, guard 2.2, LT walls 2.5, J1 loop 18.8. Was (12, 62, 13, 8.8) with risers from z -5.
    _lam, _ang, _sc, _zc = 10.0, 19.0 + (LT_ROT - 102.0), 13.0, 8.5
    _C = _tie - _lam * _td; _u = np.array((math.cos(math.radians(_ang)), math.sin(math.radians(_ang))))
    _th = math.acos(float(np.clip(-_u @ _td, -1, 1))); _tl = 20.0 * math.tan(_th / 2); _a0 = _C + _tl * _u
    _nr = np.array((_u[1], -_u[0])) * (1 if (-_u[0] * _td[1] + _u[1] * _td[0]) > 0 else -1); _ct = _a0 + 20.0 * _nr
    def _turn(v, a): c, s = math.cos(a), math.sin(a); return np.array((c * v[0] - s * v[1], s * v[0] + c * v[1]))
    _sg = 1 if (-_u[0] * _td[1] + _u[1] * _td[0]) > 0 else -1
    # 2026-12-14 s6 (electrical re-measure): hand-off spacing >= 7.2 c-c (USB / AC1 / AB1 at 7.2 along the riser line from the old USB point, z -30), each riser S-jogs
    # (cosine, R >= 19) back to its nested-bend position by z -14; AA2 is no longer handed off: it starts at the J1 +x socket (electrical: J1 (52.7, 0, 9.9) heading +x, KP_J1p2 tunnel),
    # runs out to x 78, along -y and down to z -13, through the deck guard's inner wall (y -98..-101: covers pass-through at the AA2 crossing) and turns up R 21 into its riser.
    _z0 = float(os.environ.get('RISE_Z0', -30.0)); _HP, _ZJ = 7.2, -14.0; _s0 = _sc + J1LEADS[0][1] - _zc
    for k, (n, z) in enumerate(J1LEADS):
        R = z - _zc; sr = _sc + R; Pr = _C + sr * _u
        if n == 'AA2':
            zh = _zc - 21.0; P = [(52.7, 0.0, 9.9), (78.0, 0.0, 9.9), (78.0, -45.0, 9.9), (Pr[0], -70.0, zh), (Pr[0], Pr[1] + 30.0, zh)]
            P += [(Pr[0], Pr[1] + 21.0 - 21.0 * math.sin(math.radians(a)), zh + 21.0 - 21.0 * math.cos(math.radians(a))) for a in range(0, 90, 5)] + [(*Pr, _zc)]
        else:
            sh = _s0 + _HP * k; P = [(*(_C + sh * _u), _z0), (*(_C + sh * _u), _z0 + 2.0)]
            P += [(*(_C + (sh + (sr - sh) * (1 - math.cos(math.pi * f)) / 2) * _u), _z0 + 2.0 + (_ZJ - _z0 - 2.0) * f) for f in np.linspace(.1, 1, 10)] + [(*Pr, _zc)]
        P += [(*(_C + (sr - R * (1 - math.cos(math.radians(f)))) * _u), _zc + R * math.sin(math.radians(f))) for f in range(5, 91, 5)]
        P += [(*(_ct + _turn(_a0 - _ct, _sg * f)), z) for f in np.linspace(0, _th, 16)[1:]] + [(*_tie, z)]
        FIX['rise ' + n] = (0, J1OD[n], P, 19)
    # DRUM UP (link 1): the leads leave the drum tie heading +theta (theta 183 + ROT, r 76.4). No R >= 19 path goes straight up: below z 55.6 the LT narrow wall (r 90, top z 51,
    # link 0, any q1) needs r <= 85.4, and up to z 65.4 the yoke base (z 68.57, |x| <= 66, y >= -82.55) is overhead; the hood channel (y <= -85.65) is 4 wide, so a 180 deg turn
    # back to the rear does not fit. Instead they wrap on: a ramp to the band z 56 / 62.4 under the base (above the loop, top z 49.8; below the base and the LD flange),
    # 2 x 2 (r 77 / 83.4), ~270 deg round the drum to theta 195, then up past the base REAR edge (x <= -69.6 through z 68.6..74.9) to the old J2-loop start grid at z 112..128.
    # Pairing (no crossings): inner r 77 = USB (lower) + AC1 (upper), outer r 83.4 = AB1 (lower) + AA2 (upper); upper leads bend up R 19, lower R 25.4 (concentric).
    # Held by 4 ties through LD slot pairs (loops_v2b.py LDT: theta 10 / 70 / 130 / 190, slots z 51.3..53.3 + 63.6..66.6). No sheet-metal change.
    TX = 183.0 + LT_ROT; RI, RO, ZL, ZU, YS = 77.0, 83.6, 56.0, 62.7, -43.8
    XC, BX = {'i': -69.6, 'o': -76.3}, {'i': -68.8, 'o': -75.5}
    TJ, T1, T2, TE = TX + 22.0, TX + 14.0, TX + 74.0, 360.0 + 200.0          # radial move TX..TJ, ramp T1..T2 (both cosine-blended: R >= 19; upper leads 8 deg ahead so the sloped pair keeps 6.4 square to the slope), wrap to TE
    cb = lambda f: (1 - math.cos(math.pi * min(1.0, max(0.0, f)))) / 2
    for n, z0 in J1LEADS:
        col, zb = {'USB': ('i', ZL), 'AC1': ('i', ZU), 'AB1': ('o', ZL), 'AA2': ('o', ZU)}[n]; r = RI if col == 'i' else RO; Rb = 19.0 + (ZU - zb)
        P = [pol(76.4 + (r - 76.4) * cb((t - TX) / (TJ - TX)), t, z0 + (zb - z0) * cb((t - T1 + 8.0 * (zb == ZU)) / (T2 - T1))) for t in np.arange(TX, T2 + .1, 2.5)] + [pol(r, t, zb) for t in np.arange(T2 + 10, TE + .1, 10)]
        P += [(XC[col], YS + 8.0, zb)]
        P += [(XC[col], YS - Rb * math.sin(math.radians(f)), zb + Rb * (1 - math.cos(math.radians(f)))) for f in range(0, 91, 5)]
        by = YS - Rb; P += [(XC[col], by, 100.0), (BX[col], by, 112.0), (BX[col], by, 128.0)]
        FIX['drum up ' + n] = (1, J1OD[n], P, 19)
FIX['AB1 to J3-A'] = (2, 6.2, [(150, -46, 183), (166, -40, 177), (178, -17.8, 162.2), (190.3, -17.8, 162.2)], 20)
FIX['AC1+USB to J3 tie'] = (2, 12.4, [(150, -46, 183), (166, -46, 169.45), (166, 31.4, 155.45), (220, 31.4, 120), (220, 32.4, 162.2)], 25)   # 2026-12-17 (covers Astra 66 #2): middle 0.45 up + 1.0 inboard, J3 tie end unchanged: 3.26 to the T04 sleeve (was 3.08), 0.70 to B2c
FIX['J3 tie to Y'] = (3, 12.4, [(316.3, 32.4, 214.5), (347, 32.4, 226), (262, -8, 322), (317, -8, 322)], 25); FIX['Y body'] = (3, 11., [(317, -8, 322), (377, -8, 322)], 25)
FIX['Y to J5 tie'] = (3, 6.2, [(377, -5, 324), (385, -2, 322.3), (394, -1, 322)], 19)   # 2026-12-13 s16c: 385 point 324 -> 322.3 (was -0.7 into the KP_SD3 underside z 325.5; now as the USB run)
# 2026-12-13 A11 option 1: the J6 lead leaves the saddle SD3 tongue at (395, -15, 314), -48 deg (was the (394, -15, 322) web tie); the USB leaves the AC1+USB bundle at the Y start,
# runs beside the Y body (tied with it) to SD3 at (394, -21.4, 322), then the J4u loop to the T4u plate on KP_J5, static over the B4 web top to the C4b riser, J5u loop, taped to AC2 at T6, J6u loop to the camera.
FIX['Y to J6 tie (saddle, exit -48)'] = (3, 6.2, [(377, -11, 324), (386, -14, 323.5), (395, -15, 314)], 19)
FIX['USB Y to saddle'] = (3, 6.2, [(317, -8, 322), (332, -17.5, 325.5), (376, -17.5, 325.5), (386, -21.4, 322.3), (394, -21.4, 322)], 19)
FIX['USB T4u to C4b (over web top)'] = (4, 6.2, [(548, -30, 330), (566, -31, 332), (578, -22, 333.5), (588, -6, 333.5), (597, 4, 334.5), (603, 10, 341)], 19)
FIX['AC2 plug tail to T6'] = (5, 6.2, [(640.2, 0, 366.2), (640.2, 0, 385)], 19)
FIX['AB2 to J4-A'] = (3, 6.2, [(300, 34, 270), (326, 34, 296), (400, 4, 292.2), (436.3, 4, 292.2)], 25); FIX['J6 lead B4 tie'] = (4, 6.2, [(545, -24, 258), (547.5, -24, 249)], 19)
st = lambda j, n: sorted({0., *map(float, QR[j]), *np.linspace(*QR[j], n).round(1).tolist()})
items = []                                             # name, link, d, centre line, own-joint pose
for n, (L, d, p, r) in FIX.items(): x, rs = fil(p, r); items.append((n, L, d, dens(x), {})); print('FIX', n, 'R', rs, 'length', round(float(np.linalg.norm(np.diff(x, axis=0), axis=1).sum())))
for f in sorted(glob.glob(os.path.join(H, 'diag', 'loops', '*.npz'))):
    z = np.load(f); n = 'loop ' + os.path.basename(f)[:-4]; j = int(z['joint']); d = {'loop J2': 13.4, 'loop J3': 12.4}.get(n, float(z['d']))
    for q, x in zip(z['q'], z['pts']):
        if q < QR[j][0] - .1: continue
        for dz, dd in ([(zz - 31.0, J1OD[nn]) for nn, zz in J1LEADS] if j == 1 else [(0, d)]): items.append((n, j - 1, dd, dens(x + np.array([0, 0, dz])), {j: float(q)}))      # s6: real ODs / new stack
# 2026-12-13 s16c: own-cable parts of the gripper body (cable points dropped there, in the GRIP frame). J6u = the camera USB, whose first 37 mm are
# modelled in gv2_closed as a d6 stub (GRIP solid 50: G x 1.9..7.9, y 63.5..88.7, z -18.2..19.4 = arm x 670..707.5, y 2..8, z 356..381);
# J6 = AC2, which ends in the gripper-top plug mouth at (692, 0, 367.7). Both read as GRIP -2.9 / -1.1 in s16b.
OWN = {('loop J6u', 'GRIP'): lambda Y: (Y[:, 0] > 667) & (Y[:, 0] < 711) & (Y[:, 1] > -1) & (Y[:, 1] < 11) & (Y[:, 2] > 352) & (Y[:, 2] < 385),
       ('loop J6', 'GRIP'): lambda Y: np.linalg.norm(Y - np.array([692.0, 0.0, 367.7]), axis=1) < 8.0}
if os.environ.get('ONLY'): items = [i for i in items if i[0].startswith(tuple(os.environ['ONLY'].split(',')))]      # quick local subset, e.g. ONLY='rise,drum,loop J1'
R = {}; SC = {}
def selfhit(q):
    k = tuple(sorted(q.items()))
    if k not in SC:
        near = [n for n, c in C.items() if c[1] in ('bracket', 'motor', 'proxy', 'bought')]; SC[k] = False
        for a, b in itertools.combinations(near, 2):
            la, lb = C[a][0], C[b][0]
            if abs(la - lb) < 2: continue
            if la > lb: a, b, la, lb = b, a, lb, la
            Ra, ta = fk(la, q); Rb, tb = fk(lb, q); X = ((C[b][2][::25] @ Rb.T + tb) - ta) @ Ra
            if T[a].query(X, distance_upper_bound=3.)[0].min() < 1.5: SC[k] = True; break
    return SC[k]
for n, L, d, x, own in items:
    j = L + 1 if not own else next(iter(own)); poses = [own] if own else [{}] + [{j: a} for a in st(j, 8)] if j <= 6 else [{}]
    ex = [{}] + ([{L: a} for a in st(L, 8)] if L else []) + ([{j + 1: a} for a in st(j + 1, 4)] if j < 6 else [])
    if os.environ.get('COMBO') and L in (3, 4):                                                     # q2 x q3 x q4 combos for the forearm / clevis runs (A11 work)
        q2s = lambda a: [0.] if a >= -140 else ([25.] if a >= -155 else ([120., 186.] if a >= -175 else [130., 186.]))   # 2026-12-17 V2-FOLDLOW: q3 < -140 only at q2 >= 25 (its boundary)
        cmb = [{2: c, 3: a, 4: b} for a in st(3, 8) for b in ([own[4]] if 4 in own else st(4, 6)) for c in q2s(a)]
        ex = ex + [{k: v for k, v in d.items() if not (k == 4 and 4 in own)} for d in cmb if not (d[3] < -105 and d[4] < 0)]
    for p in poses:
        for e in ex:
            q = {**p, **e}
            if q.get(3, 0) < -105 and (q.get(4, 0) < 0 or abs(q.get(5, 0)) > 60): continue          # firmware A11
            if q.get(3, 0) < -155 and q.get(2, 0) < 120: continue                                   # firmware A9 (1)
            if q.get(3, 0) < -140 and 2 in q and q[2] < 25: continue                              # V2-FOLDLOW (2026-12-17, FIRMWARE_REQUIREMENTS; bare forearm vs the riser leads)
            if q.get(3, 0) < -140 and q.get(4, 0) < 30: continue                                    # V2-FOLDWRIST (2026-12-13 s16c: J5 loop through J1 / LT / B1 / B2c in deep folds, wrist straight)
            if q.get(4, 0) > QR[4][1] + .01: continue                                               # V2-Q4MAX
            RL, tL = fk(L, q); X = x @ RL.T + tL
            for m, (l, kd, c) in C.items():
                Rm, tm = fk(l, q); Y = (X - tm) @ Rm
                if (n, m) in OWN:
                    Y = Y[~OWN[(n, m)](Y)]
                    if not len(Y): continue
                i = T[m].query(Y, distance_upper_bound=d / 2 + LIM)[0]; g = i.min() - d / 2
                if g < LIM:
                    if abs(l - L) >= 2 and g < .5 and selfhit(q): continue
                    r = R.setdefault((n, m), [99, None, 0]); r[2] += g < -.3
                    if g < r[0]: r[0] = round(float(g), 1); r[1] = {k: v for k, v in q.items() if v}; r.append(Y[i.argmin()].round(0).tolist())
for (n, m), r in sorted(R.items(), key=lambda t: t[1][0]): print('GAP', f'{n} | {m}', r[0], 'at', r[1], 'poses inside', int(r[2]), 'spot', r[-1])
S = [(a, b) for a, b in itertools.combinations([i for i in items if i[0].startswith(('rise', 'drum'))], 2) if a[1] == b[1]]
for a, b in S:
    v = cKDTree(a[3]).query(b[3])[0].min() - (a[2] + b[2]) / 2
    if v < -.15: print('LEADS', a[0], b[0], round(float(v), 1))
# 2026-12-14 (LT_ROT): J1 leads against each other across the J1 joint: drum up (link 1) vs rise (link 0) and vs the J1 loop shape, q1 at every solved pose; min bend R of the J1 runs.
_J1 = [i for i in items if i[0].startswith('rise') or i[0].startswith('drum')]; _LP = [i for i in items if i[0] == 'loop J1']
for qq in sorted({float(o[4][1]) for o in _LP} | set(st(1, 8))):
    R1, t1 = fk(1, {1: qq}); w = 99
    for a in [i for i in _J1 if i[1] == 1]:
        X = a[3][int(20 / .8):] @ R1.T + t1                                   # drop the first 20 mm: the drum up starts on the loop end (same lead)
        for b in [i for i in _J1 if i[1] == 0] + [o for o in _LP if abs(o[4][1] - qq) < .1]: w = min(w, float(cKDTree(b[3]).query(X)[0].min() - (a[2] + b[2]) / 2))
    print('XLEADS q1', qq, 'min centre gap - d', round(w, 2))
print('DONE')
