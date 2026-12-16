"""XT30 splitter bracket "SB-RACK" (site B, 2026-12-10): parametric geometry + numeric clearance check. NOT a released part.

  check  (numpy only, cached meshes, no CAD kernel):   python splitter_bracket_b.py [--n 4|6] [--pitch 20] [--json out.json]
  build  (CadQuery; NOT run on this Mac, 2nd Mac only): python splitter_bracket_b.py --build outdir

Frame: carriage (robot x forward, y left, z = dz above the crossbar top). mm.
Boards stand on edge (board plane = y-z), plug axis = y, one board every PITCH in x. Component side faces +x.
Obstacles: cache/lift.npz (frozen 5.3d) and cache/sleeve.npz (carriage covers of 12-05), exact point-to-triangle distances.
Top board, A6, Pi, EC1, chain tails, U0 / W10 / Ethernet: boxes and centrelines copied from carrier3.py,
spacing/carriage_fit_spacing.py and m17/wrist_exit_m17.py (A6 shifted y -40). See OBST_* below.
Tags: [M] read from a project file, [E] estimate."""
import argparse, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(os.path.dirname(HERE), 'cache'); TS = 784.45

# ------------------------------------------------------------------ parameters
BOARD = dict(ly=31.0, lz=33.0, t=1.6, conn_h=5.2, face=1.4, axis_h=2.6, hole_in=5.0, hole_z=12.5)   # [M] splitter README 3.1 / placement; holes 5 from the IN edge, +-12.5
ROW = 8.25                       # OUT plug centres +-8.25 about the board centre [M CPL +-0.2]; IN on the centre line
PLUG = dict(w=12.3, t=4.2, l=11.8, boot_w=13.0, boot_t=9.0, boot_l=15.0)        # [M] README 3.3 body; boot section [E]
LEAD, LEAD2 = 6.2, 6.9           # lead OD; 6.9 = lead with a second CAN pair (CABLES_V2B 00)
P = dict(x_last=236.0, pitch=20.0, yc=9.5, zb=-28.5, tb=4.0)                     # plug-axis x of the front board; board centre y; base top z; base thickness
TRAY = dict(plate=2.5, land=1.5, rim=1.2, foot=6.0, foot_h=12.0, zgap=1.5)
FOOT_DY = 3.0                    # foot M3x12 at y = yc +-3 (2026-12-13, Codex wave 2 E09: was +-10, which put a foot screw 0.5 mm from the lower PCB M3x8 at yc +-10.5)
TIE_AT = 35.5                    # tie post centre, from the board edge along the lead (28.2 = end of the rigid boot)
POST = dict(tx=5.0, ty=10.0)
ARM = dict(y=(66.0, 90.0), xb=226.0, x0=241.0, z=(-26.7, -22.5), x1=292.0, t=6.0, hole=(279.0, 78.0), d=8.5, rear=258.5, tr=7.5)     # over-bar arms: one M8 in the crossbar top slot (x 279) per side
# ---- sbB_release changes (2026-12-15, release session; original = ../splitter_bracket_b.py md5 d11f9086) ----
# R1 arm_mid was 4.2 thick (z -26.7..-22.5): 30 N down on one rear lead gave ~34 MPa there. Now 7.5 thick:
#    +y arm grows DOWN (U0 L passes 3.5 below), -y arm grows UP (U0 R is 0.8 below it, nothing close above).
ARM_MID_Z = {1: (-30.0, -22.5), -1: (-26.7, -19.2)}
# R2 the -y arm block met the base on a 1.5 mm strip (y -47.5..-46) and the +y block on 4.5 mm: arm blocks now reach
#    y 56 / -38, and an edge rib along each base y edge ties all posts and the arm block into one frame.
ARM_LO_Y = {1: 56.0, -1: -38.0}
RIB = {1: (56.0, 66.5, -26.0), -1: (-47.5, -38.0, -26.0)}    # (y0, y1, z top) on the base top (z -28.5); v2 (Astra 12-15 #3): tops -26.0 so the lower-row boots (bottom -25.25) can be pulled 15 along y over them
# ---- v2 fixes after the Astra review (2026-12-15) ----
# R7 (Astra #1) the -y arm block top rises to -19.2 so it meets the 7.5 bridge over its full depth (was a 4.2 overlap).
# R8 (Astra #3) +y arm block: lower part y 56..90 to -26.0, full height (-22.5) only for y >= 69.5, clear of the SB_L.OUT2 boot's 15 mm pull-out (to y 68.6).
ARM_LO_ZTOP = {1: (-26.0, 69.5, -22.5), -1: (-19.2, None, None)}    # (top of the main block, y where the full-height part starts, its top)
# R9 (Astra #3) tie posts move 1.25 further -x (lead gap 0.3 -> 1.55) so a boot (9 wide) passes the post when pulled out along y.
POST_GAP = 1.55
# R10 (Astra #2) M8 head seat sunk 1.5 (d17): flange 4.5 under the washer, M8x16 reaches 16 - 4.5 - 1.6 = 9.9 below the slot face (rule 8.9..11.8, CALCS l.588).
M8_SEAT = dict(d=17.0, depth=1.5)
# R3 M8 washer (DIN 125, 1.6) under each head on the PETG flange: head stack modelled 1.6 + 8.
M8_WASHER = 1.6
# ---- v3 (coordinator adversarial review of v2, 2026-12-15) ----
# V3-1 upright bears on the crossbar rear face through a 0.5 printed pad at dz -30..-26 (flat land under the rear slot, slot -15.9..-24.1 in the lift cache).
PAD = dict(x=(258.5, 258.98), z=(-30.0, -26.0))    # 0.02 = contact (as the flange seat)
# V3-2 upright runs down to the bed (dz -32.5); the bridge spans x 241..251 between block and upright.
# V3-6 +y bridge and block-high part lowered 1.0: -31.0..-23.5 (L3 0.65 -> 1.65 above it, U0 L 3.5 -> 2.5 below it). A global U0 re-dress to -38.5 was tried and
#      FAILS (U0 rides 0.5 over the gusset tops at |y| > 100 and would cross the re-dressed stereo USB), so U0 stays as modelled (-36.5) and its
#      0.62..1.0 gaps to the base are treated as static contact (same carriage, no relative motion; chamfered edges), see RELEASE_NOTES.
ARM_MID_Z = {1: (-31.0, -23.5), -1: (-25.5, -18.0)}         # V3-2: -y bridge raised 1.2 so U0 R (climbs to -30.5 under it) is 2.0 below
ARM_LO_ZTOP = {1: (-26.0, 69.5, -23.5), -1: (-18.0, None, None)}
U0R_RISE = (-55.0, -55.0)                    # (tried re-dress; unused) 
U0_Z = -36.5                                 # U0 as modelled (re-dress to -38.5 rejected, see V3-6)

def board_xs(n, pitch): return [P['x_last'] - pitch * (n - 1 - k) for k in range(n)]

# ------------------------------------------------------------------ primitives: ('box', x0,x1,y0,y1,z0,z1) / ('tube', pts, r)
def B(*a): return ('box', np.array([min(a[0], a[1]), min(a[2], a[3]), min(a[4], a[5])], float), np.array([max(a[0], a[1]), max(a[2], a[3]), max(a[4], a[5])], float))
def rounded(pts, R, log=None):
    """polyline with every corner replaced by an arc of radius R; a corner without room gets the radius that fits (logged)."""
    Q = [np.array(p[:3], float) for p in pts]; n = len(Q); L = [np.linalg.norm(Q[i + 1] - Q[i]) for i in range(n - 1)]
    th = [0.0] * n; t = [0.0] * n
    for i in range(1, n - 1):
        u, v = (Q[i] - Q[i - 1]) / L[i - 1], (Q[i + 1] - Q[i]) / L[i]; th[i] = np.arccos(np.clip(u @ v, -1, 1)); t[i] = (pts[i][3] if len(pts[i]) > 3 else R) * np.tan(th[i] / 2)
    for _ in range(4):
        for i in range(n - 1):
            s = t[i] + t[i + 1]
            if s > L[i] > 0: t[i] *= L[i] / s; t[i + 1] *= L[i] / s
    out = [Q[0]]
    for i in range(1, n - 1):
        if th[i] < 1e-3: out.append(Q[i]); continue
        u, v = (Q[i] - Q[i - 1]) / L[i - 1], (Q[i + 1] - Q[i]) / L[i]; r = t[i] / np.tan(th[i] / 2)
        if log is not None: log.append(round(float(r), 1))
        a = Q[i] - u * t[i]; nrm = v - (v @ u) * u; nrm /= np.linalg.norm(nrm); c = a + nrm * r
        for k in range(13): f = th[i] * k / 12; out.append(c + r * (-nrm * np.cos(f) + u * np.sin(f)))
    out.append(Q[-1]); d = []
    for a, b in zip(out, out[1:]):
        m = max(1, int(np.linalg.norm(b - a) / 1.0)); d += [a + (b - a) * k / m for k in range(m)]
    return np.array(d + [out[-1]])
BEND = {}
def T(name, pts, d, R): log = []; p = rounded(pts, R, log); BEND[name] = (R, log); return ('tube', p, d / 2)
def length(it): return float(np.linalg.norm(np.diff(it[1], axis=0), axis=1).sum())

# ------------------------------------------------------------------ the rack
def geometry(n=4, pitch=None):
    pitch = pitch or P['pitch']; xs = board_xs(n, pitch); zb = P['zb']; yc = P['yc']; G = {}
    zc = zb + TRAY['zgap'] + BOARD['lz'] / 2; y0, y1 = yc - BOARD['ly'] / 2, yc + BOARD['ly'] / 2
    for k, xa in enumerate(xs):
        bf = xa - BOARD['axis_h']; br = bf - BOARD['t']; tr = br - TRAY['land'] - TRAY['plate']
        G['board%d' % k] = B(br, bf, y0, y1, zc - 16.5, zc + 16.5)
        G['conn%d' % k] = B(bf, bf + BOARD['conn_h'], y0 - BOARD['face'], y1 + BOARD['face'], zc - 16.0, zc + 16.0)
        G['tray%d' % k] = B(tr, br, y0, y1, zb, zc + 16.5 + TRAY['rim'])
        G['foot%d' % k] = B(tr - TRAY['foot'], tr, y0 + 1, y1 - 1, zb, zb + TRAY['foot_h'])
    bx0 = xs[0] - 8.2 - TRAY['foot'] - 2.0; bx1 = 234.0; ty = BOARD['ly'] / 2 + TIE_AT + POST['ty'] / 2 + 1.0
    G['base'] = B(bx0, bx1, yc - ty, yc + ty, zb - P['tb'], zb)
    for s in (1, -1):
        ya, yb = sorted((s * ARM['y'][0], s * ARM['y'][1])); mz = ARM_MID_Z[s]
        G['arm_lo%+d' % s] = B(ARM['xb'], ARM['x0'], ARM_LO_Y[s], s * ARM['y'][1], zb - P['tb'], ARM_LO_ZTOP[s][0])     # block on the base end, beside the last board (R2, R7, R8)
        if ARM_LO_ZTOP[s][1] is not None: G['arm_lo_hi%+d' % s] = B(ARM['xb'], ARM['x0'], s * ARM_LO_ZTOP[s][1], s * ARM['y'][1], zb - P['tb'], ARM_LO_ZTOP[s][2])
        G['rib%+d' % s] = B(bx0, ARM['xb'], RIB[s][0], RIB[s][1], zb, RIB[s][2])                                       # base edge rib into the arm block (R2)
        G['arm_mid%+d' % s] = B(ARM['x0'], ARM['rear'], ya, yb, *mz)                                                   # bridge over the U0 wrist lead (x 242.6..248.6) to the bar (R1)
        G['arm_up%+d' % s] = B(ARM['rear'] - ARM['tr'], ARM['rear'], ya, yb, zb - P['tb'], ARM['t'])         # upright, 0.5 off the bar rear face, down to the bed (V3-2)
        G['arm_pad%+d' % s] = B(PAD['x'][0], PAD['x'][1], ya, yb, *PAD['z'])                                        # V3-1 bearing pad on the bar rear face (contact)
        G['arm_top%+d' % s] = B(ARM['rear'] - ARM['tr'], ARM['x1'], ya, yb, 0.02, ARM['t'])                        # flange seated on the bar top (0.02 = contact)
        G['m8head%+d' % s] = B(ARM['hole'][0] - 8.0, ARM['hole'][0] + 8.0, s * ARM['hole'][1] - 8.0, s * ARM['hole'][1] + 8.0, ARM['t'] - M8_SEAT['depth'], ARM['t'] - M8_SEAT['depth'] + M8_WASHER + 8.0)   # M8x16 SHCS + DIN 125 washer (d16), 8.4 below the slot face (R3)
        for k, xa in enumerate(xs):
            yp = yc + s * (BOARD['ly'] / 2 + TIE_AT)
            G['post%d%+d' % (k, s)] = B(xa - LEAD2 / 2 - POST_GAP - POST['tx'], xa - LEAD2 / 2 - POST_GAP, yp - POST['ty'] / 2, yp + POST['ty'] / 2, zb, zc + ROW + 5)
    return G, dict(xs=xs, zc=zc, y0=y0, y1=y1, zb=zb, pitch=pitch)

def plug(xa, z, yedge, s):
    e = yedge + s * BOARD['face']; m = e + s * PLUG['l']; f = m + s * PLUG['boot_l']
    return B(xa - PLUG['t'] / 2, xa + PLUG['t'] / 2, e, m, z - PLUG['w'] / 2, z + PLUG['w'] / 2), B(xa - PLUG['boot_t'] / 2, xa + PLUG['boot_t'] / 2, m, f, z - PLUG['boot_w'] / 2, z + PLUG['boot_w'] / 2), f

def wiring4(m):
    """4 boards, x order: SB_R, SA_L, SA_R, SB_L. IN side: SB_R +y, SA_L +y, SA_R +y, SB_L -y."""
    x = dict(zip(('SB_R', 'SA_L', 'SA_R', 'SB_L'), m['xs'])); IN = dict(SB_R=1, SA_L=1, SA_R=1, SB_L=-1); z, up, lo = m['zc'], m['zc'] + ROW, m['zc'] - ROW
    I = {}; e = {}
    for b, s in IN.items():
        for port, zz, ss in (('IN', z, s), ('OUT1', up, -s), ('OUT2', lo, -s)):
            a, c, f = plug(x[b], zz, m['y1'] if ss > 0 else m['y0'], ss); I['plug %s.%s' % (b, port)] = a; I['boot %s.%s' % (b, port)] = c; e[b, port] = (x[b], f, zz)
    tp = lambda b, p, d: (e[b, p][0], e[b, p][1] + d, e[b, p][2])          # a point d further along y
    for nm, xj in (('J4', 201.5), ('J5', 233.5)):                         # top board arm ports, plugs up [M carriage_fit: axis y 98.5, board edge dz -64 + 1.4]
        I['boot TB.' + nm] = B(xj - 6.5, xj + 6.5, 94.0, 103.0, -62.6, -35.8)
    R = 21.0; UJ, UL = -57.0, -50.0                                        # return lanes under the rack: J_R and L1 cross, so two levels
    I['H0_L'] = T('H0_L', [(201.5, 98.5, -35.8), (201.5, 98.5, z), (x['SA_L'], 70, z), e['SA_L', 'IN']], LEAD, 20)
    I['H0_R'] = T('H0_R', [(233.5, 98.5, -35.8), (233.5, 98.5, z), (x['SA_R'], 71, z), e['SA_R', 'IN']], LEAD, 20)
    yk = -75.0; q = e['SA_L', 'OUT2']
    I['J_L SA.OUT2-SB.IN'] = T('J_L', [q, (q[0], yk, lo), (x['SB_L'], yk, z), e['SB_L', 'IN']], LEAD, m['pitch'])
    q = e['SA_R', 'OUT2']; w = e['SB_R', 'IN']
    I['J_R SA.OUT2-SB.IN'] = T('J_R', [q, (q[0], -65.5, q[2]), (q[0], -65.5, UJ), (q[0], -20, UJ), (w[0], 40, UJ), (w[0], 85, UJ), (w[0], 85, w[2]), w], LEAD, 18.6)
    end = lambda s, k: (210.0 + 8.0 * k, s * 238.0, 5.0)
    q = e['SA_L', 'OUT1']
    I['L1 SA.OUT1'] = T('L1', [q, (q[0], -87, q[2]), (q[0], -87, UL), (q[0], 25, UL), (217.5, 70, UL), (217.5, 115, -27), (214, 170, -27), end(1, 0)], LEAD, R)
    q = e['SB_L', 'OUT1']; I['L2 SB.OUT1'] = T('L2', [q, (q[0], 110, q[2]), (228, 175, q[2]), end(1, 2)], LEAD2, R)
    q = e['SB_L', 'OUT2']; I['L3 SB.OUT2'] = T('L3', [q, (q[0], 70, q[2]), (q[0] + 8, 88, q[2]), (q[0] + 8, 108, q[2]), (222, 165, q[2]), end(1, 1)], LEAD, R)
    q = e['SA_R', 'OUT1']; I['R1 SA.OUT1'] = T('R1', [q, (q[0], -110, q[2]), (228, -170, q[2]), end(-1, 2)], LEAD, R)
    q = e['SB_R', 'OUT1']; I['R2 SB.OUT1'] = T('R2', [q, (q[0], -70, q[2]), (186, -108, q[2]), (219, -165, q[2]), end(-1, 1)], LEAD2, R)
    q = e['SB_R', 'OUT2']; I['R3 SB.OUT2'] = T('R3', [q, (q[0], -62, q[2]), (187, -108, q[2]), (212, -165, q[2]), end(-1, 0)], LEAD, R)
    return I

# ------------------------------------------------------------------ neighbours that are not in the caches
def obst_boxes():
    o = {}
    o['EC1 -Y wall'] = B(165, 290, -111, -106, -124, -56); o['EC1 -Y wall tab'] = B(165, 248.5, -111, -106, -56, -34); o['EC1 +Y wall'] = B(175.3, 266, 116.5, 120.5, -124, -58)   # [M carrier3]
    o['EC1 Ethernet lug'] = B(280, 290, -106, -90.5, -68, -54)                                                       # [M carriage_fit_spacing ETH_LUG]
    o['TB board + parts'] = B(176, 260, 86.9, 106.5, -120, -64); o['TB XT60 / XH plugs'] = B(176, 233, 76.9, 104.9, -102, -73.4)      # [M]
    o['Pi 5 + cooler'] = B(170, 258, -90, -34, -111, -93.5); o['A6 + parts'] = B(236, 298, -28, 62, -112.3, -94.5)                   # [M]
    for s in (1, -1): o['mast rear M8 head+washer %+d' % s] = B(246.23, 255.83, s * 30 - 8, s * 30 + 8, -28.0, -12.0)   # V3-8 mast web M8x16 + DIN 125 into the bar rear-face slot, axis x, d16
    return o
def obst_cables():
    o = {}; a = lambda n, d, R, p: o.__setitem__(n, ('tube', rounded(p, R), d / 2))
    a('chain bundle d23', 23.0, 30, [(125, 123, -3), (152, 80, -3), (152, 80, -34)])                                                   # [M carriage_fit CHAIN_CABLES]
    a('chain CAN L tail', 6.0, 24, [(158.3, 83.8, -34), (158.3, 83.8, -44), (178, 83.5, -76.5)]); a('chain CAN R tail', 6.0, 24, [(153.3, 87.2, -34), (153.3, 87.2, -48), (154, 86, -83)])
    a('arm L pair tail', 8.0, 16, [(158.5, 76.8, -34), (158.5, 76.8, -52), (168, 68, -74), (185, 79, -93.6)]); a('arm R pair tail', 8.0, 16, [(145.7, 76.3, -34), (145.7, 76.3, -40), (153, 70, -91), (205, 62, -94), (228, 63, -95)])
    a('Ethernet tail W7', 7.0, 28, [(152.2, 72.7, -34), (152.2, 72.7, -60), (220, 10, -74), (262, -45, -60), (268, -99, -50), (372, -99, -50)])  # [M ETH_ROUTE pass 2]
    a('W10 Pi 5 V', 4.0, 9, [(212, -97, -106.5), (218, -97, -65), (218, 48, -65), (218, 48, -103.9)])                                    # [M IB_DY -40]
    # V3-6 build re-dress of U0 (was at -36.5 under the rack, 0.62..1.0 from it): dz -38.5 under the rack; U0 R climbs to -30.5 only after the -y arm (over the EC1 -Y wall tab, top -34, at y -106..-111)
    a('U0 L wrist USB (M17, y -40)', 6.0, 24, [(196.6, 17.5, -104.7), (144, 17.5, -104.7), (144, 17.5, U0_Z), (245.6, 17.5, U0_Z), (245.6, 262, U0_Z), (195.5, 262, U0_Z)])
    a('U0 R wrist USB (M17, y -40)', 6.0, 24, [(196.6, -.5, -104.7), (144, -.5, -104.7), (144, -.5, U0_Z), (245.6, -.5, U0_Z), (245.6, -55, -30.5), (245.6, -135, -30.5), (245.6, -200, -36.5), (245.6, -262, -36.5), (195.5, -262, -36.5)])
    # as modelled it rises at x 225 through this rack; RE-DRESSED here: up at x 175, along dz -43, up behind the mast foot at x 248.5 (REQUIRED change)
    a('stereo USB (re-dressed)', 5.0, 18, [(196.6, -18.5, -104.7), (175, -18.5, -104.7, 15), (175, -18.5, -43), (248.3, 0, -43), (248.3, 0, -24)])
    return o

# ------------------------------------------------------------------ distances
def box_pts(b, st=2.0):
    lo, hi = b[1], b[2]; g = [np.linspace(lo[i], hi[i], max(2, int((hi[i] - lo[i]) / st) + 1)) for i in range(3)]; o = []
    for i in range(3):
        j, k = [q for q in range(3) if q != i]; a, c = np.meshgrid(g[j], g[k], indexing='ij')
        for v in (lo[i], hi[i]): p = np.empty((a.size, 3)); p[:, i] = v; p[:, j] = a.ravel(); p[:, k] = c.ravel(); o.append(p)
    return np.vstack(o)
def sd_box(p, b): q = np.maximum(b[1] - p, p - b[2]); return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0)
def pair(a, b):
    """signed gap between two primitives; returns (gap, point)"""
    if a[0] == 'box' and b[0] == 'box':
        q = np.maximum(a[1] - b[2], b[1] - a[2]); g = np.linalg.norm(np.maximum(q, 0)) + min(q.max(), 0); return float(g), (np.maximum(a[1], b[1]) + np.minimum(a[2], b[2])) / 2
    if a[0] == 'box': a, b = b, a
    if b[0] == 'box': d = sd_box(a[1], b) - a[2]; i = d.argmin(); return float(d[i]), a[1][i]
    best = (1e9, None)
    for i in range(0, len(a[1]), 400):
        d = np.linalg.norm(a[1][i:i + 400, None] - b[1][None], axis=2); j = np.unravel_index(d.argmin(), d.shape)
        if d[j] < best[0]: best = (d[j], a[1][i + j[0]])
    return float(best[0] - a[2] - b[2]), best[1]
def pt_tri(p, A, E0, E1):
    """exact distance, points (n,3) x triangles (m)"""
    d = A[None] - p[:, None]; a = (E0 * E0).sum(1); b = (E0 * E1).sum(1); c = (E1 * E1).sum(1); dd = np.einsum('nmk,mk->nm', d, E0); e = np.einsum('nmk,mk->nm', d, E1)
    det = np.maximum(a * c - b * b, 1e-12); s = (b * e - c * dd) / det; t = (b * dd - a * e) / det; ins = (s >= 0) & (t >= 0) & (s + t <= 1)
    best = np.where(ins, np.linalg.norm(d + s[..., None] * E0 + t[..., None] * E1, axis=2), 1e9)
    for o, ed in ((0 * E0, E0), (0 * E0, E1), (E0, E1 - E0)):
        q = d + o; u = np.clip(-np.einsum('nmk,mk->nm', q, ed) / np.maximum((ed * ed).sum(1), 1e-12), 0, 1); best = np.minimum(best, np.linalg.norm(q + u[..., None] * ed, axis=2))
    return best
class Mesh:
    SKIP = ('relay_board', 'drag_chain', 'bar_conn_bracket_L', 'bar_conn_bracket_R', 'usb_rcpt_L', 'usb_rcpt_R', 'usb_carrier_L', 'usb_carrier_R')   # placeholder / flexible / removal approved 2026-12-04 01:15
    def __init__(s, name):
        z = np.load(os.path.join(C, name + '.npz')); Pn = z['P'].astype(float); s.S = z['S']; tri = z['T'].astype(int); s.ids = [str(i) for i in range(len(z['B']))]
        if name == 'lift':
            Pn[:, 2] -= TS; nm = z['names'][z['part']]; ok = z['moving'].astype(bool) & ~np.isin(nm, s.SKIP); s.ids = list(nm); k = ok[s.S]; tri = tri[k]; s.S = s.S[k]
        s.name = name; s.V = Pn[tri]; s.lo = s.V.min(1); s.hi = s.V.max(1)
    def gap(s, it, reach=12.0):
        pts, r = (box_pts(it), 0.0) if it[0] == 'box' else (it[1], it[2]); lo, hi = pts.min(0) - reach - r, pts.max(0) + reach + r
        m = ((s.hi > lo) & (s.lo < hi)).all(1); V, S = s.V[m], s.S[m]; best = (reach, '-', None)
        if len(V) == 0: return best
        for i in range(0, len(pts), 60):
            q = pts[i:i + 60]; f = ((V.max(1) > q.min(0) - reach - r) & (V.min(1) < q.max(0) + reach + r)).all(1)
            if not f.any(): continue
            W = V[f]; d = pt_tri(q, W[:, 0], W[:, 1] - W[:, 0], W[:, 2] - W[:, 0]); j = np.unravel_index(d.argmin(), d.shape)
            if d[j] - r < best[0]: best = (float(d[j] - r), '%s:%s' % (s.name, s.ids[S[f][j[1]]]), q[j[0]])
        if it[0] == 'box':                                                  # mesh features smaller than the box sampling, and mesh inside the box
            p = V.reshape(-1, 3); d = sd_box(p, it); j = d.argmin()
            if d[j] < best[0]: best = (float(d[j]), '%s:%s' % (s.name, s.ids[S[j // 3]]), p[j])
        for c in (pts[0], pts[len(pts) // 2], pts[-1]):                     # item inside a solid (ray parity along +z, jittered)
            c = c + np.array([.0131, .0173, 0]); f = (s.lo[:, 0] < c[0]) & (s.hi[:, 0] > c[0]) & (s.lo[:, 1] < c[1]) & (s.hi[:, 1] > c[1]) & (s.hi[:, 2] > c[2]); W = s.V[f]; h = {}
            for w, sid in zip(W, s.S[f]):
                e0, e1 = w[1] - w[0], w[2] - w[0]; D = e0[0] * e1[1] - e0[1] * e1[0]
                if abs(D) < 1e-12: continue
                u = ((c[0] - w[0, 0]) * e1[1] - (c[1] - w[0, 1]) * e1[0]) / D; v = (e0[0] * (c[1] - w[0, 1]) - e0[1] * (c[0] - w[0, 0])) / D
                if u >= 0 and v >= 0 and u + v <= 1 and w[0, 2] + u * e0[2] + v * e1[2] > c[2]: h[sid] = h.get(sid, 0) + 1
            for sid, k in h.items():
                if k % 2: best = (-99.0, 'INSIDE %s:%s' % (s.name, s.ids[sid]), c)
        return best

def related(a, b):
    """pairs that touch by design"""
    if a.startswith(('board', 'conn', 'tray', 'foot', 'base', 'arm', 'post', 'm8', 'rib')) and b.startswith(('board', 'conn', 'tray', 'foot', 'base', 'arm', 'post', 'm8', 'rib')):
        return not (a[-1] != b[-1] and a[:4] in ('foot', 'tray') and b[:4] == 'conn' or b[:4] in ('foot', 'tray') and a[:4] == 'conn' and a[-1] != b[-1])
    return False

def screw_check(m):
    """installed screws (2026-12-13, Codex wave 2 E09): PCB M3x8 along x into the tray boss vs the foot M3x12 along z, both tray hands.
    Returns the smallest surface gap (axis distance minus 2 x 1.5 radius) between any PCB screw and any foot screw."""
    zb = P['zb']; yc = P['yc']; out = []
    for xa in m['xs']:
        br = xa - BOARD['axis_h'] - BOARD['t']
        pcb = []                                                            # segments (p0, p1)
        for hand in (1, -1):                                                # IN edge at +y (INpY) or -y (INmY, mirror part)
            for sz in (1, -1):
                y = yc + hand * (15.5 - BOARD['hole_in']); z = m['zc'] + sz * BOARD['hole_z']
                pcb.append((np.array([br + BOARD['t'] + 0.5, y, z]), np.array([br + BOARD['t'] - 8.0, y, z])))   # head on the component side; 8 long
        for dy in (-FOOT_DY, FOOT_DY):
            x = xa - 8.2 - 2.0; p0 = np.array([x, yc + dy, zb - P['tb'] + 2.0]); p1 = p0 + np.array([0, 0, 12.0])
            for a0, a1 in pcb:
                out.append(seg_seg(a0, a1, p0, p1) - 3.0)
    return min(out)

def seg_seg(p1, q1, p2, q2):
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2; a, e, f = d1 @ d1, d2 @ d2, d2 @ r; c = d1 @ r; b = d1 @ d2; den = a * e - b * b
    s = np.clip((b * f - c * e) / den, 0, 1) if den > 1e-12 else 0.0; t = (b * s + f) / e
    if t < 0: t, s = 0.0, np.clip(-c / a, 0, 1)
    elif t > 1: t, s = 1.0, np.clip((b - c) / a, 0, 1)
    return float(np.linalg.norm(p1 + d1 * s - (p2 + d2 * t)))

def check(n=4, pitch=None, wires=True, quiet=False):
    BEND.clear(); G, m = geometry(n, pitch); I = wiring4(m) if (wires and n == 4) else {}
    if n != 4 and wires:                                                   # plugs + boots + 5 straight on both sides of every board (port use not assigned)
        for k, xa in enumerate(m['xs']):
            for s in (1, -1):
                for r, z in (('u', m['zc'] + ROW), ('m', m['zc']), ('l', m['zc'] - ROW)):
                    a, c, f = plug(xa, z, m['y1'] if s > 0 else m['y0'], s); I['boot %d%s%+d' % (k, r, s)] = c
    M = [Mesh('lift'), Mesh('sleeve')]; ob = {**obst_boxes(), **obst_cables()}; R = []
    for nm, it in {**G, **I}.items():
        for me in M:
            g = me.gap(it)
            if nm.startswith(('arm_top', 'arm_pad')) and g[1] == 'lift:crossbar_4080' and abs(g[0]) < 0.05: continue        # seat / bearing pad (contact by design)
            if g[1] != '-': R.append((g[0], nm, g[1], g[2]))
        for on, o in ob.items():
            if nm.startswith('boot TB') and on.startswith('TB') or nm.startswith('H0') and on.startswith('TB'): continue
            g, p = pair(it, o)
            if g < 12: R.append((g, nm, on, p))
    allk = list({**G, **I}.items())
    for i, (a, ia) in enumerate(allk):
        for b, ib in allk[i + 1:]:
            if related(a, b): continue
            if n != 4 and a.startswith('boot') and b.startswith('boot') and a.split()[1][0] == b.split()[1][0]: continue
            if a.startswith(('plug', 'boot')) and b.startswith(('plug', 'boot')) and a.split(' ')[1] == b.split(' ')[1]: continue
            if a.startswith(('plug', 'boot')) and (b.startswith('conn') or a.startswith('plug') and b.startswith('board')): continue
            if b.startswith(('plug', 'boot')) and (a.startswith('conn') or a.startswith(('board', 'tray'))): continue     # own mating face; trays stop at the board edge
            g, p = pair(ia, ib)
            own = ia[0] == 'tube' and ib[0] == 'box' and b.startswith('boot') or ib[0] == 'tube' and ia[0] == 'box' and a.startswith('boot')
            if own:
                t, bx = (ia, ib) if ia[0] == 'tube' else (ib, ia)
                if min(sd_box(t[1][:1], bx)[0], sd_box(t[1][-1:], bx)[0]) < 0.2: continue                                  # lead leaves its own boot
            if g < 8: R.append((g, a, b, p))
    R.sort(key=lambda r: r[0])
    PO = []                                                                # R11 C23: every boot swept 15 further out along y vs the rack parts
    for nm, it in I.items():
        if not nm.startswith('boot ') or nm.startswith('boot TB'): continue
        lo, hi = it[1].copy(), it[2].copy()
        if (lo[1] + hi[1]) / 2 > P['yc']: hi[1] += 15.0
        else: lo[1] -= 15.0
        sw = ('box', lo, hi)
        g = min((pair(sw, v)[0], k) for k, v in G.items() if not k.startswith(('board', 'conn', 'm8')))
        PO.append((round(g[0], 2), nm, g[1]))
    PO.sort()
    U0 = []                                                                # V3-6: the re-dressed U0 leads vs everything else (not only the rack)
    for un in ('U0 L wrist USB (M17, y -40)', 'U0 R wrist USB (M17, y -40)'):
        u = ob[un]
        for on, o in ob.items():
            if on == un or on.startswith('U0'): continue
            U0.append((round(pair(u, o)[0], 2), un[:4], on))
        for me in M:
            g = me.gap(u, reach=6.0); U0.append((round(g[0], 2), un[:4], g[1]))
    U0.sort()
    col = np.load(os.path.join(C, 'column.npz'))['P']; f = (np.abs(col[:, 1]) < 330) & (col[:, 2] > 420) & (col[:, 2] < 1180); xmin = min(v[1][0] for v in G.values())
    res = dict(n=n, pitch=m['pitch'], xs=m['xs'], base=[G['base'][1].tolist(), G['base'][2].tolist()], zc=m['zc'], y=[m['y0'], m['y1']], column_front_x=float(col[f, 0].max()), rack_min_x=float(xmin),
               bends=dict(BEND), lengths={k: round(length(v), 0) for k, v in I.items() if v[0] == 'tube'}, worst=[(round(g, 2), a, b, None if p is None else np.round(p, 1).tolist()) for g, a, b, p in R[:60]], screw_gap=round(screw_check(m), 2), pullout=PO, u0=U0[:12])
    if not quiet:
        print('n %d pitch %.1f plug axes x %s  base x %.1f..%.1f y %.1f..%.1f  fixed column front x %.1f, rack rear x %.1f' % (n, m['pitch'], m['xs'], G['base'][1][0], G['base'][2][0], G['base'][1][1], G['base'][2][1], res['column_front_x'], xmin))
        for r in res['worst'][:40]: print('%7.2f  %-24s %-34s %s' % r)
        for k, (w, g) in BEND.items(): print('bend %-6s wanted R%.0f got %s' % (k, w, g))
        print('lengths', res['lengths'])
        print('U0 (as modelled) vs non-rack items (worst 6):', U0[:6])
        print('pull-out 15 along y, boot vs rack (worst 8):', PO[:8])
        print('screws: PCB M3x8 vs foot M3x12, smallest surface gap %.2f mm (both tray hands; must be >= 1.0)' % res['screw_gap'])
    return res

# ------------------------------------------------------------------ CadQuery build (sbB_release: run on this Mac via handoff/local_run.sh, light)
FOOT_CB = dict(d=6.5, depth=2.0, clr=3.4)    # R4 foot M3x12 is ISO 7380 button head (dk 5.7, k 1.65, the splitter README head): fully sunk in a 2.0 counterbore; ISO 273 medium clearance 3.4
PILOT = 2.5                                  # V3-4 (coordinator 12-15): M3 self-tapping pilot d2.5, foot and PCB screws; no inserts (F5)
TRAY_SEAT = dict(depth=0.6, clr=0.15)        # V3-3 tray locating pocket in the base top; trays grow 0.6 down so the board stays nominal
CH = 0.8                                     # V3-7 chamfer on free top edges
FILLET = 1.0                                 # R5 outer vertical edges (convex, >= 3.5 long) filleted 1.0; board seating face excluded

def _convex_vertical(cq, s, minlen=3.5, keep=lambda x, y: True):
    out = []
    for e in s.Edges():
        if e.geomType() != 'LINE': continue
        p0, p1 = e.startPoint(), e.endPoint()
        if abs(p0.x - p1.x) > 1e-4 or abs(p0.y - p1.y) > 1e-4 or abs(p1.z - p0.z) < minlen: continue
        if not keep(p0.x, p0.y): continue
        zm = (p0.z + p1.z) / 2
        n = sum(s.isInside(cq.Vector(p0.x + dx, p0.y + dy, zm), 1e-6) for dx in (-.3, .3) for dy in (-.3, .3))
        if n == 1: out.append(e)
    return out

def _fillet(cq, wp, r, keep=lambda x, y: True, log=None):
    s = wp.val(); E = _convex_vertical(cq, s, keep=keep)
    try:
        f = s.fillet(r, E)
        if f.isValid() and len(f.Solids()) == 1:
            if log is not None: log.append('fillet r%.1f on %d edges in one pass' % (r, len(E)))
            return cq.Workplane().add(f)
    except Exception as ex: pass
    ok = 0
    for e in E:                                                             # one edge at a time, skip any that fail
        try:
            e2 = [q for q in s.Edges() if q.isSame(e)]
            if not e2: continue
            f = s.fillet(r, e2)
            if f.isValid() and len(f.Solids()) == 1: s = f; ok += 1
        except Exception: pass
    if log is not None: log.append('fillet r%.1f: %d of %d edges (edge by edge)' % (r, ok, len(E)))
    return cq.Workplane().add(s)

def parts(n=4, fillet=True, log=None):
    """returns dict name -> Workplane, in the carriage frame. Trays are built at board0 (x 176); place copy k at +20 k in x."""
    import cadquery as cq
    log = [] if log is None else log
    G, m = geometry(n); bx = lambda b: cq.Workplane().box(*(b[2] - b[1]), centered=False).translate(tuple(b[1])); yc = P['yc']; zb = P['zb']
    def chamfer(wp, d, pred):                                               # chamfer the edges of a primitive whose midpoint passes pred(x, y, z)
        so = wp.val(); E = [e for e in so.Edges() if pred(*e.Center().toTuple())]
        return cq.Workplane().add(so.chamfer(d, None, E)) if E else wp
    def concave(xc, zc, sx, sz, r, y0, y1):                                 # fillet strip in the corner (xc, zc), empty side (sx, sz), along y
        x0, x1 = sorted((xc, xc + sx * r)); z0, z1 = sorted((zc, zc + sz * r))
        blk = cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
        cyl = cq.Workplane('XZ', origin=(0, y1 + 1, 0)).center(xc + sx * r, zc + sz * r).circle(r).extrude(y1 - y0 + 2)
        return blk.cut(cyl)
    base = bx(G['base'])
    b0 = G['base']; base = chamfer(base, CH, lambda x, y, z: abs(x - b0[2][0]) < 1e-6 and abs(z - b0[1][2]) < 1e-6)         # V3-6/7 +x bottom edge (U0 R bends under it)
    for k, v in G.items():
        if not k.startswith(('arm', 'post', 'rib')): continue
        w = bx(v); lo, hi = v[1], v[2]
        if k.startswith('post'): w = chamfer(w, CH, lambda x, y, z: abs(z - hi[2]) < 1e-6)                                  # V3-7 post tops
        if k.startswith('arm_top'): w = chamfer(w, CH, lambda x, y, z: abs(z - hi[2]) < 1e-6 and x > lo[0] + 1e-6)          # flange top (not the x 251 edge: the upright continues)
        if k.startswith('arm_up'): w = chamfer(w, CH, lambda x, y, z: abs(z - hi[2]) < 1e-6 and abs(x - lo[0]) < 1e-6)       # upright top back edge
        if k == 'arm_lo-1': w = chamfer(w, 1.5, lambda x, y, z: abs(z - hi[2]) < 1e-6 and abs(x - hi[0]) > 1e-6)            # V3-7 -y block: 1.5 on its free top edges
        if k == 'arm_mid-1': w = chamfer(w, CH, lambda x, y, z: abs(z - lo[2]) < 1e-6 and abs(y - (lo[1] + hi[1]) / 2) > 1)  # V3-6 underside edges over U0 R
        base = base.union(w)
    for s in (1, -1):                                                       # V3-1 fillets: R3 bridge top into the upright (x 251), R2 -y block into the bridge underside (x 241), R0.3 flange root
        ya, yb = sorted((s * ARM['y'][0], s * ARM['y'][1])); mz = ARM_MID_Z[s]
        base = base.union(concave(ARM['rear'] - ARM['tr'], mz[1], -1, 1, 3.0, ya, yb))
        if s < 0: base = base.union(concave(ARM['x0'], mz[0], 1, -1, 2.0, ya, yb))
        base = base.union(concave(ARM['rear'], 0.02, 1, -1, 0.3, ya, yb))
    if fillet: base = _fillet(cq, base, FILLET, log=log)
    for s in (1, -1):
        base = base.cut(cq.Workplane('XY', origin=(ARM['hole'][0], s * ARM['hole'][1], -1)).circle(ARM['d'] / 2).extrude(12))
        base = base.cut(cq.Workplane('XY', origin=(ARM['hole'][0], s * ARM['hole'][1], ARM['t'] - M8_SEAT['depth'])).circle(M8_SEAT['d'] / 2).extrude(5))   # R10 head + washer seat
        for k, xa in enumerate(m['xs']):                                    # two 1.6 x 3.0 tie slots per lead height, through the post in x
            yp = yc + s * (BOARD['ly'] / 2 + TIE_AT)
            for z in (m['zc'] - ROW, m['zc'], m['zc'] + ROW):
                for dy in (-3.0, 3.0): base = base.cut(cq.Workplane().box(POST['tx'] + 2, 1.6, 3.0).translate((xa - LEAD2 / 2 - POST_GAP - POST['tx'] / 2, yp + dy, z)))
    for xa in m['xs']:
        for dy in (-FOOT_DY, FOOT_DY):                                      # M3x12 button head from below, head sunk 2.0
            x = xa - 8.2 - 2.0; z0 = zb - P['tb']
            base = base.cut(cq.Workplane('XY', origin=(x, yc + dy, z0 - 1)).circle(FOOT_CB['clr'] / 2).extrude(P['tb'] + 2))
            base = base.cut(cq.Workplane('XY', origin=(x, yc + dy, z0 - 1)).circle(FOOT_CB['d'] / 2).extrude(1 + FOOT_CB['depth']))
    for xa in m['xs']:                                                      # V3-3 tray seat pockets
        tr_ = xa - BOARD['axis_h'] - BOARD['t'] - TRAY['land'] - TRAY['plate']; c = TRAY_SEAT['clr']
        x0, x1 = tr_ - TRAY['foot'] - c, xa - BOARD['axis_h'] - BOARD['t'] + c
        base = base.cut(cq.Workplane().box(x1 - x0, BOARD['ly'] + 2 * c, TRAY_SEAT['depth'] + 1, centered=False).translate((x0, m['y0'] - c, zb - TRAY_SEAT['depth'])))
    sink = lambda bb: ('box', bb[1] - np.array([0, 0, TRAY_SEAT['depth']]), bb[2])
    tb = bx(sink(G['tray0'])); tb = tb.edges('|Z').edges('<X').fillet(0.8)                                                 # V3-7 tray back corners (the v2 fillet missed one)
    t = tb.union(bx(sink(G['foot0']))); b = G['board0']; br = b[1][0]; tr = br - TRAY['land'] - TRAY['plate']
    hc = lambda s: (yc + 15.5 - BOARD['hole_in'], m['zc'] + s * BOARD['hole_z'])
    for s in (1, -1):                                                       # IN edge at +y; the IN at -y tray is the mirror part
        cy, cz = hc(s)
        t = t.union(cq.Workplane('YZ', origin=(br - 6.5, cy, cz)).circle(4.0).extrude(6.5))
        # V3-4: tray now prints board face down (PCB pilots vertical, round), so the v2 teardrop is gone
    if fillet: t = _fillet(cq, t, FILLET, keep=lambda x, y: x < br - 0.5, log=log)
    pocket = cq.Workplane().box(TRAY['land'], 31 - 3, 33 - 3).translate((br - TRAY['land'] / 2, yc, m['zc']))             # 1.5 pocket under the tails, 1.5 land round the edge
    for s in (1, -1):                                                       # 2026-12-13 (E09): the pocket is cut AFTER the bosses, leaving only a 6 mm land under each hole
        cy, cz = hc(s)
        pocket = pocket.cut(cq.Workplane('YZ', origin=(br - TRAY['land'] - 0.1, cy, cz)).circle(3.0).extrude(TRAY['land'] + 0.2))
    t = t.cut(pocket)
    for s in (1, -1):
        cy, cz = hc(s)
        t = t.cut(cq.Workplane('YZ', origin=(br - 7.0, cy, cz)).circle(PILOT / 2).extrude(8))
    for dy in (-FOOT_DY, FOOT_DY): t = t.cut(cq.Workplane('XY', origin=(m['xs'][0] - 8.2 - 2.0, yc + dy, zb - 1)).circle(PILOT / 2).extrude(11.5))
    return dict(SB_base=base, SB_tray_INpY=t, SB_tray_INmY=t.mirror('XZ', (0, yc, 0))), m, G, log

def build(out, n=4):
    import cadquery as cq, hashlib
    os.makedirs(out, exist_ok=True)
    W, m, G, log = parts(n)
    for l in log: print(l)
    res = {}
    for nm, w in W.items():
        v = w.val(); sol = w.solids().vals()
        print('%s valid %s solids %d volume %.1f' % (nm, v.isValid(), len(sol), v.Volume()))
        assert v.isValid() and len(sol) == 1, nm
        st = os.path.join(out, nm + '.step'); cq.exporters.export(w, st)
        r = cq.importers.importStep(st); rv = r.val(); bb = rv.BoundingBox()                       # P29: measured from the exported STEP
        stl = os.path.join(out, nm + '_print.stl')
        cq.exporters.export(r.translate((0, 0, -bb.zmin)), stl, tolerance=0.02, angularTolerance=0.1)
        res[nm] = dict(valid=rv.isValid(), solids=len(r.solids().vals()), volume_mm3=round(rv.Volume(), 1), mass_g_PETG=round(rv.Volume() * 1.27e-3, 1),
                       bbox=[round(bb.xmin, 2), round(bb.ymin, 2), round(bb.zmin, 2), round(bb.xmax, 2), round(bb.ymax, 2), round(bb.zmax, 2)],
                       faces=len(rv.Faces()), md5_step=hashlib.md5(open(st, 'rb').read()).hexdigest(), md5_stl=hashlib.md5(open(stl, 'rb').read()).hexdigest())
        print(nm, res[nm])
    # assembly in the carriage frame: base + 4 trays (board 3 = SB_L uses the IN-at-minus-y tray), for the cloud clearance job
    asm = cq.Assembly(name='SB_rack')
    asm.add(W['SB_base'], name='SB_base', color=cq.Color(0.85, 0.45, 0.1))
    hands = ('SB_tray_INpY', 'SB_tray_INpY', 'SB_tray_INpY', 'SB_tray_INmY')
    for k, xa in enumerate(m['xs']):
        asm.add(W[hands[k]].translate((xa - m['xs'][0], 0, 0)), name='tray%d_%s' % (k, hands[k][8:]), color=cq.Color(0.2, 0.4, 0.8))
    ap = os.path.join(out, 'SB_rack_asm_carriage.step'); asm.save(ap)
    res['assembly'] = dict(file=os.path.basename(ap), md5=hashlib.md5(open(ap, 'rb').read()).hexdigest(), placements={'tray%d' % k: dict(part=hands[k], dx=xa - m['xs'][0]) for k, xa in enumerate(m['xs'])})
    # all-pairs exact overlap of the 5 placed bodies (P46)
    bodies = [('SB_base', W['SB_base'].val())] + [('tray%d' % k, W[hands[k]].translate((xa - m['xs'][0], 0, 0)).val()) for k, xa in enumerate(m['xs'])]
    ov = {}
    for i in range(len(bodies)):
        for j in range(i + 1, len(bodies)):
            ov['%s/%s' % (bodies[i][0], bodies[j][0])] = round(bodies[i][1].intersect(bodies[j][1]).Volume(), 3)
    res['overlap_mm3'] = ov; print('overlap', ov)
    json.dump(res, open(os.path.join(out, 'build.json'), 'w'), indent=1)
    render(W, m, G, out)

def render(W, m, G, out):
    import cadquery as cq, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    def tris(shape):
        v, f = shape.tessellate(0.05, 0.2); V = np.array([(p.x, p.y, p.z) for p in v]); return V[np.array(f)]
    def draw(ax, T, col, alpha=1.0, light=np.array([0.4, -0.5, 0.75])):
        nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); nrm /= np.maximum(np.linalg.norm(nrm, axis=1)[:, None], 1e-9)
        sh = 0.35 + 0.65 * np.abs(nrm @ (light / np.linalg.norm(light)))
        c = np.clip(np.array(col)[None] * sh[:, None], 0, 1)
        ax.add_collection3d(Poly3DCollection(T, facecolors=np.c_[c, np.full(len(c), alpha)], edgecolors='none'))
    views = dict(iso=(28, -125), iso_back=(28, 55), top=(90, -90), front_x=(0, 0), side_y=(0, -90), bottom=(-60, -125))
    def shoot(items, name, vs):
        A = np.vstack([T.reshape(-1, 3) for T, c, a in items]); lo, hi = A.min(0), A.max(0); c0 = (lo + hi) / 2; h = (hi - lo).max() / 2 * 1.02
        for vn in vs:
            fig = plt.figure(figsize=(8, 8)); ax = fig.add_subplot(projection='3d')
            for T, c, a in items: draw(ax, T, c, a)
            ax.set_xlim(c0[0] - h, c0[0] + h); ax.set_ylim(c0[1] - h, c0[1] + h); ax.set_zlim(c0[2] - h, c0[2] + h); ax.set_box_aspect((1, 1, 1))
            ax.view_init(*views[vn]); ax.set_xlabel('x'); ax.set_ylabel('y'); ax.set_zlabel('z'); ax.set_title('%s  %s' % (name, vn))
            fig.savefig(os.path.join(out, 'renders', '%s_%s.png' % (name, vn)), dpi=110, bbox_inches='tight'); plt.close(fig)
    os.makedirs(os.path.join(out, 'renders'), exist_ok=True)
    for nm, w in W.items(): shoot([(tris(w.val()), (0.85, 0.5, 0.15), 1.0)], nm, ('iso', 'iso_back', 'top', 'front_x', 'side_y', 'bottom'))
    hands = ('SB_tray_INpY', 'SB_tray_INpY', 'SB_tray_INpY', 'SB_tray_INmY'); it = [(tris(W['SB_base'].val()), (0.85, 0.5, 0.15), 1.0)]
    for k, xa in enumerate(m['xs']):
        it.append((tris(W[hands[k]].translate((xa - m['xs'][0], 0, 0)).val()), (0.3, 0.5, 0.9), 1.0))
        b = G['board%d' % k]; it.append((tris(cq.Workplane().box(*(b[2] - b[1]), centered=False).translate(tuple(b[1])).val()), (0.1, 0.6, 0.2), 1.0))
    shoot(it, 'rack_assembly', ('iso', 'iso_back', 'top', 'side_y'))

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--n', type=int, default=4); a.add_argument('--pitch', type=float); a.add_argument('--json'); a.add_argument('--build'); z = a.parse_args()
    if z.build: build(z.build, z.n)
    else:
        r = check(z.n, z.pitch)
        if z.json: json.dump(r, open(z.json, 'w'), indent=1)
