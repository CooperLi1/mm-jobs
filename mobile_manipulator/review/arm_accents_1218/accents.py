"""Silver accent concepts for the bare (satin black) V2 arm, user 12-18: "lightly covered ... silver accents ... not full joints covered".
Concept renders only. Geometry is made here in the left-arm frame (arm_v2b: x forward, y outboard, z up; Design pose = home),
mirrored in y for the right arm, and placed with render2's arm frames so it follows the links (render2.articulate).
Usage:  python accents.py check            -> joint-range clearance table (check.txt)
        python accents.py render [V1,..]   -> sheets in this folder
"""
import os, sys, re, math, json, copy
import numpy as np
sys.path.insert(0, '@@ROOT@@/review/colour_schemes_1216/scripts')
import render2 as r
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
SILVER = ('#ACADAF', 's')
NSEG = 96

# ---------------- mesh builders (arm frame) ----------------
def lathe(prof, p0, ax, nseg=NSEG):
    """prof: closed polygon [(r, s)] revolved about the axis through p0 along unit ax"""
    ax = np.asarray(ax, float); ax /= np.linalg.norm(ax); a = np.cross(ax, [1, 0, 0] if abs(ax[0]) < 0.9 else [0, 0, 1]); a /= np.linalg.norm(a); b = np.cross(ax, a)
    prof = np.asarray(prof, float); m = len(prof); th = np.linspace(0, 2 * np.pi, nseg, endpoint=False)
    V = (np.asarray(p0, float)[None, None, :] + prof[None, :, 1:2] * ax[None, None, :]
         + prof[None, :, 0:1] * (np.cos(th)[:, None, None] * a[None, None, :] + np.sin(th)[:, None, None] * b[None, None, :])).reshape(-1, 3)
    F = []
    for i in range(nseg):
        i2 = (i + 1) % nseg
        for j in range(m):
            j2 = (j + 1) % m; A, B, C, D = i * m + j, i2 * m + j, i2 * m + j2, i * m + j2
            F += [(A, B, C), (A, C, D)]
    return V, np.array(F)
def rrect(w, h, rr, n=8):
    """rounded rectangle outline centred at 0, CCW"""
    rr = min(rr, w / 2 - 1e-3, h / 2 - 1e-3); pts = []
    for cx, cy, a0 in ((w / 2 - rr, h / 2 - rr, 0), (-w / 2 + rr, h / 2 - rr, 90), (-w / 2 + rr, -h / 2 + rr, 180), (w / 2 - rr, -h / 2 + rr, 270)):
        for k in range(n + 1): t = math.radians(a0 + 90 * k / n); pts.append((cx + rr * math.cos(t), cy + rr * math.sin(t)))
    return np.array(pts)
def ring_prof(r0, r1, s0, s1, rr=1.0, n=6):
    """closed (r, s) outline of a ring section with rounded corners"""
    return [(r + r0 + (r1 - r0) / 2, s + s0 + (s1 - s0) / 2) for r, s in rrect(r1 - r0, s1 - s0, rr, n)]
def dome_prof(R, t_edge, t_mid, n=24):
    """cap: flat back at s=0, domed face from t_edge at R to t_mid on the axis, rounded rim"""
    pts = [(0.0, 0.0), (R - 1.0, 0.0), (R, 1.0)]
    for k in range(n + 1):
        rr = R * (1 - k / n); pts.append((rr, t_edge + (t_mid - t_edge) * math.sqrt(max(0.0, 1 - (rr / R) ** 2))))
    return pts
def plate(outline_xz, y0, y1):
    """flat plate: outline in (x, z), extruded between y0 and y1 (convex outline)"""
    o = np.asarray(outline_xz, float); n = len(o); c = o.mean(0)
    V = np.vstack([np.c_[o[:, 0], np.full(n, y0), o[:, 1]], np.c_[o[:, 0], np.full(n, y1), o[:, 1]], [[c[0], y0, c[1]], [c[0], y1, c[1]]]])
    F = []
    for i in range(n):
        j = (i + 1) % n; F += [(i, j, n + j), (i, n + j, n + i), (2 * n, j, i), (2 * n + 1, n + i, n + j)]
    return V, np.array(F)
def strip_xz(x0, x1, zc, w, y0, y1):
    """trim strip with round ends, centre line z = zc from x0 to x1, width w, between y0 and y1"""
    o = rrect(x1 - x0, w, w / 2 - 0.01, 10) + [(x0 + x1) / 2, zc]; return plate(o, y0, y1)

# ---------------- accents (left arm frame; link = the link they are screwed to) ----------------
Z2 = 162.2; EL = (264.0, Z2); WP = (509.0, 292.2); ROLLZ = 291.4
PARTS = {}   # name -> (link, V, F, how it fixes)
def add(name, link, VF, how): PARTS[name] = (link, VF[0], VF[1], how)
# Small pieces only (user 12-18 refinement): rings, caps, short trims, spread shoulder -> elbow -> wrist -> hand.
SB = lambda: lathe(ring_prof(60.6, 65.0, -91.6, -84.6, 1.4), (0, 0, Z2), (0, 1, 0))                       # shoulder motor bezel (7 mm deep)
EB = lambda w=7.0: lathe(ring_prof(38.6, 41.4, 38.4 - w, 38.4, 1.0), (EL[0], 0, EL[1]), (0, 1, 0))        # elbow motor band
WB = lambda w=7.0: lathe(ring_prof(38.6, 41.4, 47.4, 47.4 + w, 1.0), (WP[0], 0, WP[1]), (0, 1, 0))        # wrist-pitch motor band
RC = lambda w=10.0: lathe(ring_prof(29.2, 33.0, 662.0 - w, 662.0, 1.0), (0, 0, ROLLZ), (1, 0, 0))         # wrist-roll collar
SCo = lambda R=20: lathe(dome_prof(R, 2.2, 4.2), (0, 39.6, Z2), (0, 1, 0))                                # shoulder outboard cap
ECo = lambda R=18: lathe(dome_prof(R, 2.2, 4.2), (EL[0], 45.6, EL[1]), (0, 1, 0))
ECi = lambda R=18: lathe(dome_prof(R, 2.2, 4.2), (EL[0], -45.8, EL[1]), (0, -1, 0))
WCo = lambda R=16: lathe(dome_prof(R, 2.0, 3.8), (WP[0], 69.0, WP[1]), (0, 1, 0))
WCi = lambda R=16: lathe(dome_prof(R, 2.0, 3.8), (WP[0], -55.1, WP[1]), (0, -1, 0))
F_RING = '3 M3 button screws into new tapped holes in the plate beside the motor'
F_CAP = '2 M3 countersunk screws into new tapped holes in the plate (positions to clear the hub bolts)'
F_TRIM = '2 M2.5 countersunk screws into new tapped holes in the plate'
# D1 rings: one thin ring at every joint
add('ACC_D1_shoulder_ring', 1, SB(), F_RING + ' (yoke inboard cheek)')
add('ACC_D1_elbow_ring', 2, EB(), F_RING + ' (upper-arm outboard plate)')
add('ACC_D1_wrist_ring', 3, WB(), F_RING + ' (forearm outboard plate)')
add('ACC_D1_roll_ring', 5, RC(), '2 M3 into new taps in the roll bracket (short flange arm)')
# D2 caps: one small cap per joint axis, both faces where the axis shows
add('ACC_D2_shoulder_cap', 1, SCo(), F_CAP)
add('ACC_D2_elbow_cap_out', 3, ECo(), F_CAP); add('ACC_D2_elbow_cap_in', 3, ECi(), F_CAP)
add('ACC_D2_wrist_cap_out', 4, WCo(), F_CAP); add('ACC_D2_wrist_cap_in', 4, WCi(), F_CAP)
add('ACC_D2_roll_ring', 5, RC(6.0), '2 M3 into new taps in the roll bracket')
# D3 dashes: short trim pieces, one per link, alternating with small caps
add('ACC_D3_shoulder_cap', 1, SCo(16), F_CAP)
add('ACC_D3_upper_dash_out', 2, strip_xz(90, 150, 197.0, 6.0, 23.9, 26.2), F_TRIM)
add('ACC_D3_upper_dash_in', 2, strip_xz(40, 100, 188.0, 6.0, -40.3, -38.0), F_TRIM)
add('ACC_D3_fore_dash_out', 3, strip_xz(360, 430, 302.0, 6.0, 45.6, 47.9), F_TRIM)
add('ACC_D3_fore_dash_in', 3, strip_xz(360, 430, 302.0, 6.0, -48.1, -45.8), F_TRIM)
add('ACC_D3_roll_ring', 5, RC(6.0), '2 M3 into new taps in the roll bracket')
# D4 one-per-joint mix: shoulder cap, elbow ring, wrist caps, roll collar
add('ACC_D4_shoulder_cap', 1, SCo(), F_CAP)
add('ACC_D4_elbow_ring', 2, EB(), F_RING + ' (upper-arm outboard plate)')
add('ACC_D4_wrist_cap_out', 4, WCo(), F_CAP); add('ACC_D4_wrist_cap_in', 4, WCi(), F_CAP)
add('ACC_D4_roll_ring', 5, RC(), '2 M3 into new taps in the roll bracket')
# D5 hairlines: the thinnest version of D1 (3 mm wide rings)
add('ACC_D5_shoulder_ring', 1, lathe(ring_prof(60.6, 63.4, -91.6, -88.6, 0.8), (0, 0, Z2), (0, 1, 0)), F_RING + ' (via a black printed spacer to the cheek)')
add('ACC_D5_elbow_ring', 2, EB(3.0), F_RING + ' (upper-arm outboard plate, black spacer)')
add('ACC_D5_wrist_ring', 3, WB(3.0), F_RING + ' (forearm outboard plate, black spacer)')
add('ACC_D5_roll_ring', 5, RC(3.0), '2 M3 into new taps in the roll bracket, black spacer')
VARIANTS = {
 'D1': ('Rings', 'one thin silver ring at each joint: shoulder motor, elbow motor, wrist motor, wrist roll'),
 'D2': ('Caps', 'one small silver cap on each joint axis (d32..40) + a narrow ring at the wrist roll'),
 'D3': ('Dashes', 'short silver trim dashes on the upper arm and forearm, small shoulder cap, narrow wrist-roll ring'),
 'D4': ('One per joint', 'shoulder cap, elbow ring, wrist caps, wrist-roll ring'),
 'D5': ('Hairlines', 'the thinnest rings: 3 mm silver lines at the shoulder, elbow, wrist and wrist roll'),
}
RECOLOR_V4 = r'^CAP pod cap'

def accent_items():
    out = []
    for side in ('L', 'R'):
        T = r.ARM_T[side]; R_, t_ = T[:3, :3], T[:3, 3] * 1000
        for nm, (li, V, F, how) in PARTS.items():
            P = V.copy(); FF = F
            if side == 'R': P[:, 1] *= -1; FF = F[:, ::-1]
            Vw = P @ R_.T + t_; r.TAGS[id(Vw)] = (side, li); out.append((f'{nm} {side}', 'accent', Vw, FF, None))
    return out

def vol(V, F):
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; return abs(np.einsum('ij,ij->i', a, np.cross(b, c)).sum() / 6.0)
def sample(V, F, h=2.0):
    A, B, C = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; e = np.maximum(np.maximum(np.linalg.norm(B - A, axis=1), np.linalg.norm(C - B, axis=1)), np.linalg.norm(A - C, axis=1))
    k = np.clip(np.ceil(e / h).astype(int), 1, 60); out = [V]
    for kk in np.unique(k):
        if kk == 1: continue
        m = k == kk; i, j = np.meshgrid(np.arange(kk + 1), np.arange(kk + 1)); s = (i + j) <= kk; w1 = i[s] / kk; w2 = j[s] / kk; w0 = 1 - w1 - w2
        out.append((A[m][:, None] * w0[None, :, None] + B[m][:, None] * w1[None, :, None] + C[m][:, None] * w2[None, :, None]).reshape(-1, 3))
    return np.vstack(out)

HIDE = re.compile(r'^(CV|CAP4|CAP5|CPG )')
RANGES = {1: (-90, 155), 2: (-30, 186), 3: (-167, 6), 4: (-88, 90), 5: (-90, 90), 6: (-135, 135)}
def check(items):
    from scipy.spatial import cKDTree
    pre = []
    for it in items:
        tg = r.TAGS.get(id(it[2]))
        if HIDE.search(it[0]) or (tg and tg[0] == 'R') or (it[1] == 'accent' and not it[0].endswith(' L')): continue
        S = sample(it[2], it[3], 1.5 if it[1] == 'accent' else (6.0 if not tg else 3.0))
        if not tg:
            S = S[(np.hypot(S[:, 0] - 299, S[:, 1] - 238) < 260) & (S[:, 2] > 591 + 20) & (S[:, 2] < 591 + 320)]
            if not len(S): continue
        else: r.TAGS[id(S)] = tg
        pre.append((it[0], it[1], S, None, None))
    print('check items', len(pre), 'points', sum(len(p[2]) for p in pre), flush=True)
    poses = [('home', {})] + [(f'J{j} {a:+d}', {j: a}) for j, (lo, hi) in RANGES.items() for a in list(range(lo, hi + 1, 15)) + [hi]]
    poses.append(('park', {2: 186, 3: -167, 4: 85})); poses.append(('fold', {2: 120, 3: -167}))
    worst = {it[0]: (1e9, '', '') for it in pre if it[1] == 'accent'}
    for pn, q in poses:
        P = r.articulate(pre, {'L': q})
        for it in P:
            if it[1] != 'accent': continue
            li = r.TAGS[id(it[2])][1]
            oth = [x for x in P if x[1] != 'accent' and (r.TAGS.get(id(x[2])) or ('', -1))[1] != li]
            TP = np.vstack([x[2] for x in oth]); lab = np.concatenate([np.full(len(x[2]), i) for i, x in enumerate(oth)])
            d, k = cKDTree(TP).query(it[2]); i = int(np.argmin(d))
            if d[i] < worst[it[0]][0]: worst[it[0]] = (round(float(d[i]), 1), pn, oth[lab[k[i]]][0][:40])
    return worst

if __name__ == '__main__':
    mode = sys.argv[1]
    items, miss = r.load_pose('Design'); items = items + accent_items()
    if mode == 'check':
        w = check(items); lines = []
        for nm, (d, pn, other) in sorted(w.items(), key=lambda x: x[1][0]):
            lines.append(f'{nm:30s} min {d:6.1f} mm at {pn:10s} to {other}  {"PASS" if d >= 2.0 else "FAIL"} (>= 2 mm to other links / body)')
        open(HERE + 'check.txt', 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
        mm = {nm: (round(vol(V, F) / 1000, 2)) for nm, (li, V, F, how) in PARTS.items()}; json.dump(mm, open(HERE + 'volumes.json', 'w'), indent=1); print(mm)

def arm_pts(items, side='R'):
    return np.concatenate([it[2] for it in items if (r.TAGS.get(id(it[2])) or ('', 0))[0] == side and not HIDE.search(it[0]) and (r.TAGS.get(id(it[2])) or ('', 0))[1] >= 1])
def cam_close(ren, items):
    r.cam_parallel(ren, arm_pts(items), (0.45, -1.0, 0.38), 1.12)

def render(want):
    base = copy.deepcopy(r.SCHEMES['X5nb']); base['c']['accent'] = SILVER; base['c']['metal_arm'] = ('#141415', 's')
    base['recolor'] = [(r'^LT', ('#161617', 'm'))]
    jobs = []
    for v in want:
        cs = [True]
        for silver_carriage in cs: jobs.append((v, silver_carriage))
    os.makedirs(HERE + 'img', exist_ok=True)
    ren, win, acts, ALL = r.build(items, base['bg'])
    for v, sc_ in jobs:
        key = v; sch = copy.deepcopy(base)
        sch['hide'] = r'^(CV|CAP4|CAP5|CPG |ACC_(?!' + v + r'_))'
        if sc_: sch['c']['carriage'] = (r.SVS, 's')
        nm, desc = VARIANTS[v]
        sch['title'] = sch['rule'] = f'{key} {nm}: {desc}' + ('; carriage Silver' if sc_ else '')
        r.SCHEMES[key] = sch; r.paint(acts, key)
        ps = []
        for vid, cm, lab in (('v1', 'front', '3/4 front'), ('v2', 'eye', 'eye level 1.1 m'), ('v3', 'close', 'close-up: right arm, outboard side')):
            if cm == 'front': r.cam_parallel(ren, ALL, (1.0, -0.82, 0.45))
            elif cm == 'eye': r.cam_eye(ren)
            else: cam_close(ren, items)
            p = HERE + f'img/{key}_{vid}.png'; r.snap(win, p); r.caption(p, f'{key} {nm}', lab); ps.append(p); print('wrote', p, flush=True)
        r.sheet(ps, 3, HERE + f'{key}_sheet.png', f'{key} {nm}' + ' (silver carriage)', sch['rule'] + '. Arm sheet metal satin black #141415, accents Bambu PLA Basic Silver #ACADAF, motors as bought, body as X5.')

if __name__ == '__main__' and sys.argv[1] == 'render':
    render(sys.argv[2].split(',') if len(sys.argv) > 2 else list(VARIANTS))
