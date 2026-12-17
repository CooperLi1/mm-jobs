"""Base covers (11 for robot #1 with OPT.DOCK none, 13 with shoes), all PETG (user 12-12: no TPU on the base): 6 shells, 2 window guards (DOCK shoes only), 2 dome halves, 1 well tray, 1 PC cap, 1 CB1 hood (splash fixes 12-12). TPU strips dropped (options STRIPS = none) (the bought PC stands 6 above the deck: option B, 12-07). White PETG, printed deck-down. Holes used: plate M8 taps and M6 ledge taps (existing)."""
import os, sys, json, math, numpy as np
from prims import *
import options as OPT
H = os.path.dirname(os.path.abspath(__file__)); ENC = os.path.dirname(H)
PT, DECK, DIN = 50.95, 291.95, 286.95          # plate top, deck top, deck underside: 5 thick, no ribs (wires reach z 284, side panels z 286)
T, HEM = 3.0, 25.95                            # wall, lower edge (as today)
XS, G = 148.0, 0.25                            # side seam x, half seam gap
WI, WO = 178.5, 181.5                          # inner well wall |y|
DIP, OPEN_R, LINTEL = 221.95, 98.0, 185.95     # front mouth rim, rear opening half width, rear lintel
HOLE, PILOT, HEAD = 4.2, 3.8, 9.5              # M4: clearance, self-threading pilot, ISO 7380-2 flange head
M8 = dict(L=16.0, head=13.0, h=8.0, hole=8.5, seat=6.5, bore=14.2, od=18.9)     # ISO 4762 M8 x 16 on a 6.5 foot: 9.5 in the .375 plate tap
COLS = {'F': [(165.0, 200.0)], 'M': [(0.0, 200.0), (-145.0, 278.0)], 'R': [(-165.0, 166.0)]}
WEB_B1 = [(-137.0, -129.5, 280.0, 291.0), (-132.5, -129.5, 280.0, 314.7)]      # 12-13 b1: base_M +Y arm off the post (-145, 278) + web to the 8 mm skin (inner face 314.5) just forward of the seam relief (x > -132.5).
WEB_B1_Z = [(103.5, 188.0), (264.0, None)]      # skips the 'lift drive L' louvers (z 192..~261 from x -132.25); None = deck underside. FEA (splash5): window 16.4 -> 3.4 mm, rear 11.6 -> 6.8. -Y: WEB_B1_ZR
WEB_B1_ZR = [(106.0, None)]      # 12-13 -Y web (same plan, mirrored): no louver field there at x < -118, so one piece; starts at z 106 = 4.0 above the XB3 pole 2a -> D12 A1 10 AWG route (it passes under at z ~102, y -292); D12 -> PS1 route 5.7, TC1-R cover 5.3
FOOT6 = (390.25, 45.0)                         # existing M6 ledge tap: front shell foot, ISO 4762 M6 x 16
def edge_profile(top, R=26.0, bl=5.0):
    """(inset, z) of the top edge: R26 roll to 45 deg, 45 deg chamfer, R5 into the flat (same language as the battery dome; prints deck-down without support)"""
    z0 = top - R; P = [(R * (1 - math.cos(a)), z0 + R * math.sin(a)) for a in np.linspace(0, math.pi / 4, 5)]; i45, z45 = P[-1]; ic = i45 + top - z45; d = bl * math.tan(math.pi / 8)
    cx, cz = ic + d, top - bl; P.append((ic - d / math.sqrt(2), top - d / math.sqrt(2))); return P + [(cx + bl * math.cos(a), cz + bl * math.sin(a)) for a in np.linspace(3 * math.pi / 4, math.pi / 2, 4)[1:]]
def skin(o_out, o_in):
    """closed shell: outer surface offset o_out with the rolled top at DECK, cavity offset o_in under the deck"""
    E = edge_profile(DECK); out = Oct([(o_out, HEM)] + [(o_out - i, z) for i, z in E])
    lift = 1.3; F = [(i, z - lift) for i, z in E if z - lift < DIN - 0.01]; F.append((np.interp(DIN + lift, [z for _, z in E], [i for i, _ in E]), DIN))
    return out, Oct([(o_in, HEM - 5)] + [(o_in - i, z) for i, z in F])
OUT, CAV = skin(T, 0.0)
VENTS = [(1, (35.0, 141.0), (112.0, 262.0)), (1, (159.0, 195.0), (112.0, 262.0)), (1, (-96.0, -16.0), (110.0, 184.0)), (1, (-137.0, 3.0), (192.0, 262.0)),
         (-1, (-118.0, 98.0), (112.0, 178.0)), (-1, (91.0, 141.0), (203.0, 262.0)), (-1, (159.0, 171.0), (203.0, 262.0))]      # enc_params.VENT_FIELDS (final), outlines kept
VENT_NAME = ['DDR / brake L (rear of seam)', 'DDR L (front of seam)', 'fan L intake', 'lift drive L', 'PS1 intake R', 'fan R exhaust (rear of seam)', 'fan R exhaust (front of seam)']
VENT_FLOOR = [7755.0, 2983.0, 2926.0, 4978.0, 7035.0, 1395.0, 465.0]       # electrical 12-12: today's slots (4 x field height x n), thermal_check_pre_csbr1h.md; side floors L 18642 / R 8896
# F1 (splash audit, 12-12): horizontal louvers rising 45 deg inward through the 8 mm band. LW = normal (throat) width, LR = rib normal thickness >= 3 lines of a 0.4 nozzle.
# Vertical opening LW * sqrt 2 = 9.97 against an 8 mm rise: every ray falling 13.8 deg or more below horizontal hits the slot floor (rule: 30 deg = 60 deg from vertical).
# The outline is the throat (mid-plane y 318.5) outline; the outer opening sits 4 lower, the inner 4 higher. Slots never cross the side-seam lap band |x| 132.5..157 (M shell relief, F / R laps).
LW, LR, LMID, LZMAX, LPOST, LSPAN = 7.05, 1.2, 318.5, 260.5, 3.0, 55.0
FIELD_X0 = {1: 157.25, 6: 157.25}         # the two fields just in front of the x 148 seam start 1.75 mm further back (x 157.25, the end of the seam lap; fan R front still in front of fan R x 91..171): their 12 / 36 mm widths cannot reach the floors with louvers otherwise
def louver_rows(z0, z1):
    hv = LW * math.sqrt(2); H = min(z1, LZMAX) - z0; n = int((H - hv) // ((LW + LR) * math.sqrt(2))) + 1
    p = (H - hv) / (n - 1) if n > 1 else 0.0; return [z0 + i * p for i in range(n)], hv
def louver_segs(i, seg_ok, zlo):
    """x segments of one row: field x range, shell range, seam band, thin band below z 121 outside |x| 185; posts every LSPAN"""
    s, (x0, x1), _ = VENTS[i]; x0 = FIELD_X0.get(i, x0); xs = np.arange(x0, x1 + 1e-6, 0.25)
    ok = np.array([seg_ok(x) and not (132.5 <= abs(x) <= 157.0) and (zlo >= 121.0 or abs(x) < 185.0) for x in xs]); out = []; a = None
    for x, k in zip(xs, ok):
        if k and a is None: a = x
        if (not k or x == xs[-1]) and a is not None: b = x if k else x - 0.25; out.append((a, b)) if b - a > 4.0 else None; a = None
    res = []
    for a, b in out:
        m = int(math.ceil((b - a + LPOST) / (LSPAN + LPOST))); L = (b - a - (m - 1) * LPOST) / m
        res += [(a + j * (L + LPOST), a + j * (L + LPOST) + L) for j in range(m)]
    return res
def louvers(side, seg_ok):
    """[(field index, x0, x1, zm)] for this shell; zm = throat bottom at the mid-plane"""
    out = []
    for i, (s, _, (z0, z1)) in enumerate(VENTS):
        if s != side: continue
        rows, hv = louver_rows(z0, z1)
        for zm in rows: out += [(i, a, b, zm) for a, b in louver_segs(i, seg_ok, zm - 4.0)]
    return out
def louver_cut(a, b, zm):
    hv = LW * math.sqrt(2); d = LMID - 313.0; e = 324.0 - LMID       # z rises 1 per mm inward (y down)
    return Prism([(324.0, zm - e), (324.0, zm - e + hv), (313.0, zm + d + hv), (313.0, zm + d)], 'x', a, b)
def vents(side, seg):
    return [louver_cut(a, b, zm) for i, a, b, zm in louvers(side, seg)]
def vent_table(measure=True):
    """free area at the throat, normal to the air, per field (formula) and measured on the built shells (mid-plane open area x cos 45)"""
    shells = {}; R = []
    for i, (s, (x0, x1), (z0, z1)) in enumerate(VENTS):
        segs = {}
        for g, (a0, a1) in (('F', (XS + G, 500.0)), ('M', (-XS + G, XS - G)), ('R', (-500.0, -XS - G))):
            for _, a, b, zm in [r for r in louvers(s, lambda x, a0=a0, a1=a1: a0 + 3 < x < a1 - 3 and abs(abs(x) - (XS - 8)) > 7.5) if r[0] == i]: segs.setdefault(g, []).append((a, b, zm))
        f = sum(LW * (b - a) for v in segs.values() for a, b, zm in v); m = None
        if measure:
            m = 0.0; st = 0.25
            for g, v in segs.items():
                k = (g, s); shells[k] = shells.get(k) or shell(g, s); sh = shells[k]
                xa, xb = min(a for a, b, z in v) - 1, max(b for a, b, z in v) + 1; za, zb = min(z for a, b, z in v) - 1, max(z for a, b, z in v) + LW * 1.5 + 1
                X, Z = np.meshgrid(np.arange(xa, xb, st) + st / 2, np.arange(za, zb, st) + st / 2); Q = np.c_[X.ravel(), np.full(X.size, s * LMID), Z.ravel()]
                Q = Q[(Q[:, 0] >= x0 - 3) & (Q[:, 0] <= x1 + 3)]; m += (~sh.inside(Q.copy())).sum() * st * st / math.sqrt(2)
        R.append(dict(field=VENT_NAME[i], side='L' if s > 0 else 'R', x=(FIELD_X0.get(i, x0), x1), z=(z0, min(z1, LZMAX)), rows=len(louver_rows(z0, z1)[0]), formula_mm2=round(f), measured_mm2=None if m is None else round(m), floor_mm2=VENT_FLOOR[i]))
    return R
WIRE_CUT = [((0.0, 200.0), 116.0, 128.0), ((0.0, 200.0), 69.0, 82.5), ((0.0, -200.0), 104.0, 128.0), ((165.0, -200.0), 179.0, 194.0)]     # posts opened towards the well where routed wires pass (RF2; wheel w1; PS1, KT1 A2; KT1 -> J12)
C3 = json.load(open(os.path.join(ENC, 'base_v2/out/ledge/spacer_c3.json')))['sites']
def column(x, y, side):
    """hollow screw post: M8 x 16 at the bottom, 13.6 bore up to the deck for a 6 mm hex on a long extension; clipped by electrical's wire / panel reliefs"""
    ys = y * side; d = C3['%g,%g' % (x, ys)]; foot = 17.0 if abs(y) == 278.0 else M8['od']
    p = Cyl('z', (x, y), PT, 57.0, foot) + Cyl('z', (x, y), 57.0, DIN + 0.5, M8['od'])
    cut = Cyl('z', (x, y), PT - 1, DECK + 1, M8['hole']) + Cyl('z', (x, y), PT + M8['seat'], DECK + 1, 13.6 if x == 165.0 else M8['bore'])      # front posts: the side panel reliefs leave 1.0 of wall, no room for the wider bore
    for b in d['reliefs'] + d['hard_reliefs']:
        ya, yb = sorted((b[2] * side, b[3] * side)); cut = cut + Box(b[0], b[1], ya, yb, b[4], b[5])
    for c in d['cyl_reliefs']:
        if c[3] >= 250.0: continue      # 12-16 (cover inspection item 6): base_v2's 'tool access cylinder r7' at (-127, 271) cut a d14 hole through the deck; the deck shell is off before that fastener is touched, so the deck stays closed
        cut = cut + Cyl('z', (c[0], c[1] * side), c[3], c[4], 2 * c[2])
    return p, cut
def gutter(x0, x1, yb, zb):
    """well wall 178.5..181.5 from the deck down, then 45 deg inward to |y| yb at height zb (underside); no overhang when printed deck-down"""
    k = 3.0 * math.sqrt(2); z1 = zb + (WI - yb); return Prism([(WI, DIN + 0.5), (WO, DIN + 0.5), (WO, z1 - k + 3.0), (yb, zb - k), (yb, zb), (WI, z1)], 'x', x0, x1)
STEPS = [(148.0, 182.0, 131.0), (182.0, 222.0, 150.0), (222.0, 399.6, 221.0)]   # well floor tops = today's D1 (25 under the collar, whose bottom is z 156.1 at the low stop; wheels under the last one)
HUMP = (-80.0, -56.0, 135.0)                                                      # local 4 mm raise over wire W37 (top z 131.0), y range and top
TR = 2.5
TRAY_H, LIP_H = 157.7, 4.0                                                        # F2: tray half width; PETG lip / dam height over each floor (user 12-12: base covers all PETG, no TPU seal)
UPSTAND = 10.0                                                                    # F2: tray rear edge turned up 10 (top z 141). Retry 3: 12 reached tier_1's bottom (z 282) on the tray's 140 lift
LIP, SHELF_X = 147.6, -108.6                                                      # F2 (B13): gutter lip at |y| 147.6 (was 148), shelf to x -108.6 (was -110): 0.6 outside tier_1 (|y| 147, x -108) so base_M still lifts out past it (retry 3: 144 / -106 sat under tier_1). A drop leaving the tier face hangs about 2 outside it, so it lands on the lip
LIP_O = (-71.5, 92.5, 149.1)                                                      # Codex C01 (12-13): +Y only, the tiers are 1.5 thicker outward (|y| 148.5) at x -70..91 (column.OUTY): lip 0.6 outside that band so base_ML still lifts straight out;
                                                                                  # x ends only 1.5 past the band (the lift is straight up), so a drop from the plain |y| 147 face beside the band still lands on the 147.6 lip
TRAY_X0 = 112.5                                                                   # rear edge 2.4 in front of the foot bracket plate (x 109.9), so nothing drops into the base in front of the column
TABS = [(154.5, 152.0, 131.0), (372.0, 152.0, 221.0)]                             # tray screws (x, |y|, floor top)
TAN_K = -8.6                                                                      # x - y at the end of the 45 deg face (arc tangent point)
def front_zone(y0, k): return Prism([(y0 + k, y0), (800.0, y0), (800.0, 800.0 - k)], 'z', 20.0, 75.0)
RAIL = (Oct([(6.0, 38.0), (6.0, 54.0)]) - Oct([(6.0, 38.0), (1.7, 42.3), (1.7, 49.7), (6.0, 54.0)])) & front_zone(5.0, TAN_K + 0.13)      # 5.0, not 5.25: with the strip's own end plane CadQuery left the rail as a loose second solid
GROOVE = Oct([(6.5, 36.934), (6.5, 55.066)]) - Oct([(6.5, 36.934), (3.0, 40.434), (3.0, 51.566), (6.5, 55.066)])
STRIP_Y, STRIP_Z = (20.0, 100.0), 56.5                                             # 2 screws per strip, above the plate edge
def strip():
    s = (Oct([(7.0, 31.95), (9.0, 33.95), (9.0, 57.95), (7.0, 59.95)]) - Oct([(3.05, 20), (3.05, 80)]) - GROOVE) & front_zone(5.25, TAN_K + 0.7)
    return s - usum([Cyl('x', (y, STRIP_Z), 400, 410, HOLE) for y in STRIP_Y] + [Cyl('x', (y, STRIP_Z), 399.5 + 6.6, 410, 10.5) for y in STRIP_Y])
def slot_s1():
    """self-plug opening S1 in the left 45 deg face (x 318.4..381, z 91.9..232.1), cut normal to the face"""
    r = math.sqrt(2); a, b = 412 * r, 432 * r; uh = S1_UHI * r; return Prism([(318.4, a - 318.4), ((a + uh) / 2, (a - uh) / 2), ((b + uh) / 2, (b - uh) / 2), (318.4, b - 318.4)], 'z', 91.9, 232.1)      # front end square to the face at u = (x - y)/sqrt2 = S1_UHI (12-16: was slanted 381 -> 387, u 118.8 at the face: an 8.8 mm ring beside the pod flange, inspection item 5). The pod still goes in along the face normal (fitting.py)
S1_UHI = 116.2      # 12-16: pod body in the wall reaches u 115.2 (Main asm cache), its proud flange u 17.4..110.2 covers the low edge (u 24.3); 1.0 clear
MZ = (-144.5, 192.75)                                                             # the middle shell stops at x -144.5 for |y| < 192.75 (rear shell's well wall, dome above)
SIDE_ZZ = (226.0, 125.0) if OPT.SCREWS == 'all' else (226.0,)                      # 12-16 night simplify: one screw per side seam (z 226); was two
BAND = 5.0                                                                        # skins grow 5 inward below the roll: 8 thick, printed as two skins with sparse infill (a lone 3 mm skin moved 30 to 300 mm at 50 N)
FRONT_Z, REAR_Z = 120.0, 212.0                                     # seam screws
DOME_PAD, DOME_REAR = (-152.2, 166.0), (130.0, 258.0)
DOME_RND = (-173.83, 129.4, 26.26)      # dome front corner round in plan (x, y, r), fitted to dome_L.stl at z 300 (12-16, resid 0.03)                             # dome screws (x, y) down into the shell; (y, z) from behind into the dome
def clip_x(seg):
    """x range of a shell; the deck edge is a 45 deg scarf so no line of sight passes the seam and nothing overhangs when printed deck-down.
    One plain slope with the MIDDLE shell on top (12-11 rework: a middle shell lifts off alone for the side fuses), and behind the column (|y| < 192.5, under the
    battery dome) the rear shell owns the rear well wall, so the middle shell stops at x -144.5 there. The old V scarf could not be lowered past at all."""
    e = lambda q, g: [(q * (XS + g), 0.0), (q * (XS + g), DIN), (q * (XS + g + 5.0), DECK), (q * (XS + g + 5.0), 400.0)]
    if seg == 'M': return Prism(e(1, -G) + e(-1, -G)[::-1], 'y', G, 400) - Box(-160.0, MZ[0], -1, MZ[1], -10, 400)
    q = 1 if seg == 'F' else -1; c = Prism(e(q, G) + [(q * 500, 400.0), (q * 500, 0.0)], 'y', G, 400)
    return c + Box(-148.75, MZ[0] - 0.5, G, MZ[1] - 0.5, 0, 400) if seg == 'R' else c
PCUT = [(-219.5, -214.0), (-64.0, -214.0), (-64.0, -267.5), (-138.0, -267.5), (-138.0, -265.5), (-219.5, -265.5)]     # deck opening over the PC = optb.py CUT
CAP_SEAL = 0.0                                                                    # (the TPU gasket of the first splash pass is gone: user 12-12, base all PETG)
CAPF, CAP_SCREWS = (-232.0, -51.0, -287.0, -199.5), [(-226.0, -205.0), (-57.5, -205.0), (-226.0, -272.0), (-57.5, -274.0)]
def pc_cap():
    """raised lid over the PC (cavity underside z 302 = optb.py Z_CAV: PC top 298.25, clamp 300.78); joins base_MR and base_RR; gives PC access. Its flange also hides the M8 bore at (-145, -278)"""
    a, b, c, d = CAPF; off = [(-222.0, -211.5), (-61.5, -211.5), (-61.5, -270.0), (-222.0, -270.0)]
    z = DECK + CAP_SEAL; o = Prism([(a, c), (b, c), (b, d), (a, d)], 'z', z, z + 2.5, 5.0) + Prism(off, 'z', z, 305.0 + CAP_SEAL, 4.0)
    cut = usum([Prism(PCUT, 'z', DECK - 1, 302.0 + CAP_SEAL), Prism(PC_GROOVE, 'z', DECK - 1, DECK + 3.3)] + [Cyl('z', (x, y), 280, 310, HOLE) for x, y in CAP_SCREWS])
    return Fin(o - cut, lambda q: pc_cap_finish(q, z).cut(cut.cq()), o) if OPT.SMOOTH == 'r7' else o - cut
CAP_R = dict(top=4.0, blend=5.0, rim=1.2, spot=9.0)     # r7 smoothing (user 12-17 item 2): roof edges R4 (= its plan corners: ball corners), flange blended into the box R5, flange rim R1.2, flat d9 seats for the 4 heads
def pc_cap_finish(q, z):
    """fillets on the solid outer shape (cavity, groove and holes are cut after)"""
    import cadquery as cq; R = CAP_R; zt, zf = 305.0 + CAP_SEAL, z + 2.5
    on_box = lambda e: -222.5 <= e.Center().x <= -61.0 and -270.5 <= e.Center().y <= -211.0
    at = lambda h: q.edges(cq.selectors.BoxSelector((-500, -500, h - 0.1), (500, 500, h + 0.1))).vals()
    q = q.newObject(at(zt)).fillet(R['top'])
    q = q.newObject([e for e in at(zf) if on_box(e)]).fillet(R['blend'])
    q = q.newObject([e for e in at(zf) if not on_box(e)]).fillet(R['rim'])
    for x, y in CAP_SCREWS: q = q.cut(Cyl('z', (x, y), zf, zt + 1, R['spot']).cq())
    return q
FLAP_T, FLAP_Y1, COLLAR, FLAP_GAP = 1.5, 296.0, 2.0, 0.5                                         # F3: deck flap thickness, outer end (the roll starts outside), post-bore collar height
def deck_flap(side):
    """F3: the middle shell's deck edge laps 4.75 over the front / rear shell's deck (shingle over the 45 deg scarf), round the post collars and the PC cap"""
    y0 = (193.0 if side > 0 else 288.0) + FLAP_GAP; yf = WO + FLAP_GAP      # 12-13: inner ends 0.5 short of the deck recess end (base.shell)
    L = [Box(150.5, 157.5, yf, FLAP_Y1, DECK, DECK + FLAP_T), Box(150.5, 151.5, yf, FLAP_Y1, DECK - 0.5, DECK), Box(-157.5, -150.5, y0, FLAP_Y1, DECK, DECK + FLAP_T), Box(-151.5, -150.5, y0, FLAP_Y1, DECK - 0.5, DECK)]
    if OPT.SMOOTH == 'r7': L = [Box(150.5, 157.5, yf, FLAP_Y1, DECK - FLAP_T, DECK), Box(-157.5, -150.5, y0, FLAP_Y1, DECK - FLAP_T, DECK)]      # r7 (user 12-17 item 3): flush, in a 2.0 rebate in the neighbour's deck (FLUSH)      # starts 2.25 inboard on the M deck and keys 0.5 down into it: one solid (a face contact built 3 solids, 12-12)
    return usum(L) - Cyl('z', (165.0, 200.0), DECK - FLAP_T - 1, DECK + 5, 13.6 + 6.0) - Cyl('z', (-145.0, 278.0), DECK - FLAP_T - 1, DECK + 5, M8['bore'] + 6.0)      # r7b: holes from below the lowered flap (r7 left its bottom 0.5 over the front shell's collar island)
def shell(seg, side, raw=False):
    """one base shell, modelled on the +y side (side = -1: right-hand vents / reliefs) and mirrored at the end"""
    x0, x1 = {'F': (XS + G, 500.0), 'M': (-XS + G, XS - G), 'R': (-500.0, -XS - G)}[seg]; clip = clip_x(seg); inner, over, cut = [], [], []
    # 'inner' is clipped to the part's own x range and the outer surface; 'over' reaches over a seam
    win = Box(-332.0, 31.0, 150, 500, 0.0, 102.75)       # open down to the hem: the shoes stand 8.5 outside the skin, a closed strip below them could not pass on the way down (review B1)
    # 12-16 no dock on robot #1 (OPT.DOCK 'none'): the window is closed again by its own skin (offset 0..3) down to the hem, plus the 5 mm inner band where it clears
    # the wheel bearing brackets (x >= -185; they reach 1.0 from the inner face at x <= -191). Base plate edge 0.5 inside the inner face (as along the rest of the side).
    fill = None if OPT.DOCK == 'shoes' else ((OUT - CAV) + ((OUT - Oct([(-BAND, 55.0), (-BAND, 260.0), (0.0, 265.0)])) & Box(-185.0, 185.0, -INF, INF, 56.0, 264.9))) & win
        # dock guide shoes (frozen window): skin and walls only. The shoes stay outside |y| 289 at the posts, the posts inside 287.5, so posts run through
    inner.append((OUT - Oct([(-BAND, 55.0), (-BAND, 260.0), (0.0, 265.0)])) & (Box(-185.0, 185.0, -INF, INF, 56.0, 264.9) + Box(-INF, INF, -INF, INF, 121.0, 264.9) + Box(-386.0, -292.0, 212.0, 306.0, 56.0, 121.5) + Box(-386.0, -292.0, -306.0, -212.0, 56.0, 121.5))); relief = []      # wheel bearing brackets stand against the skin up to z 118.4 outside |x| 191, but not at the rear 45 deg corner faces
    posts = []; cut += vents(side, lambda x: x0 + 3 < x < x1 - 3 and abs(abs(x) - (XS - 8)) > 7.5)      # no vent slot under a side-seam screw head (12-11: head seats 72 %)
    if seg == 'F':
        cut += [Box(140, 399.3, -1, WI, 241.5, 400), Box(399.3, 500, -1, WI, DIP, 400)]      # mouth; the gutters under z 241 stay (review B2)
        for i, (a, b, zt) in enumerate(STEPS):
            inner += [gutter(a, b, 158.0, zt - TR), Box(a + (1.5 if i else 0.0), b - (1.5 if i < 2 else 0.0), 161.5, 163.0, zt - TR + 2.0, zt + LIP_H)]      # F2: PETG dam on the gutter face, 1.3 outside the tray edge (labyrinth with the tray lip)
            if i: lo = STEPS[i - 1][2] - TR; hi = zt - TR; k = 3 * math.sqrt(2); inner.append(Prism([(158.0, lo - k), (WO, lo + 23.5 - k), (WO, hi + 20.5), (WI, hi + 20.5), (158.0, hi)], 'x', a - 1.5, a + 1.5))
        for x, y, zt in TABS if OPT.TRAY == 'separate' else []: inner.append(Box(x - 6, x + 6, y - 7, 164.0, zt - TR - 12, zt - TR)); cut.append(Cyl('z', (x, y), zt - TR - 10.5, zt + 1, PILOT))
        inner.append(Box(394.0, 400.0, 0, WO, 215.5, STEPS[2][2] - TR))                     # ledge under the tray's front edge
        cut.append(Cyl('z', FOOT6, 205.0, 222.0, 11.6))      # Codex V14 / CB03 12-13: the d10 M6 head (x to 395.25) could not drop past the ledge (from x 394): local d11.6 notch, the tray edge still rests on the ledge either side
        fx, fy = FOOT6; inner.append(Prism([(381.0, PT), (400.0, PT), (400.0, 112.0), (381.0, 93.0)], 'y', fy - 9, fy + 9)); cut += [Cyl('z', (fx, fy), PT - 1, 130, 6.4), Cyl('z', (fx, fy), PT + 6.5, 130, 11.0)]
        for y in STRIP_Y if OPT.STRIPS == 'separate' else []: inner.append(Box(393.0, 400.0, y - 6, y + 6, PT + 0.5, 63.0)); cut.append(Cyl('x', (y, STRIP_Z), 393.4, 406.5, PILOT))
        if side > 0: cut.append(slot_s1())
    if seg == 'M':
        cut.append(Box(-145.0, 500, -1, WI, 280, 400)); inner += [gutter(-147.75, 112.0, 162.6, 129.3), gutter(112.0, 200, 160.7, STEPS[0][2] - TR), Box(TRAY_X0, 200.0, 161.5, 163.0, STEPS[0][2] - TR + 2.0, STEPS[0][2] + LIP_H), Box(-148.75, -145.0, 6.0, WO, 128.0, DIN + 0.5)]      # retry 3: M gutter edge 160.7, 0.5 outside the tray edge (160.2), so base_M lifts out with the tray on (158 sat under it).     rear well wall (the part behind x -144.5 is built into the rear shell): its front face on the sweep rule plane x -145; starts at |y| 6 so the shell (322 wide) fits the 320 bed deck down
        cut += [Box(-160, -144.9, -1, 6.0, 100, 300), Box(-160, -144.9, -1, 96.0, 100, 187.5), Box(-160, -144.9, -1, 190.0, 288.6, 300)]   # battery brackets and the terminal rail roof fill the opening below 187; the dome front wall stands on top
        # floor round the column foot (review M1): side gutters drawn in to |y| 148, a shelf behind the column with an upstand on the battery bracket line. Wires below reach z 126 (W60 137.5), the collar comes down to z 156.1
        inner += ([gutter(-147.75, LIP_O[0], LIP, 129.3), gutter(LIP_O[0], LIP_O[1], LIP_O[2], 129.3), gutter(LIP_O[1], 112.0, LIP, 129.3)] if side > 0 else [gutter(-147.75, 112.0, LIP, 129.3)]) + [Box(-144.6, SHELF_X, G, 149.0, 139.5, 142.0), Box(-144.6, -142.1, G, 162.0, 139.5, 154.5), Box(-147.5, -142.1, 97.0, 162.0, 139.5, 154.5)]      # the last one ties the shelf into the wall, outside the battery brackets. 12-16 (inspection item 4): shelf and upstand run to the centre seam (y G, 0.5 gap between ML and MR); they stopped at |y| 8, a 16 x 36 see-through slit behind the column. Nothing in |y| < 8 at z 126..156 (wires reach 125.8, collar bottom 156.1)
        if side < 0: cut += [Box(-160, -144.9, 154.0, 190.0, 100, 190.0), Box(-160, -146.5, 177.0, 190.0, 185.0, 255.0), Box(63.0, 78.5, 182.0, 190.0, 100.0, 206.0), Box(-107.0, -64.0, 264.0, 290.0, 280.0, 289.3)]   # W60 wire, K4 corner, fan corner, PC clamp tab
        if side < 0: cut += [Box(-148.5, -143.8, 143.0, 166.0, 100.0, 148.5)]      # W60 (12-16, inspection item 4: was to x -138, a 4 x 23 see-through slot; W60 runs at x -149.2..-145.8 above z 130, sampled: 2.0 clear). F2 (12-12): the 'exhaust fan' gutter cut-out x 39..67 is gone and the 'fan corner' cut stops at |y| 182 (outside the well wall): both cleared a bogus triangle from the fan mesh to the origin, not the fan (x 91..171, z 203..283)
        if side < 0: inner.append(Box(-144.4, -142.1, 140.0, 176.0, 149.0, 154.5))      # ties the shelf to the gutter above the W60 notch (the rear well wall that held it is now the rear shell's)
        for q in (1, -1):                                                         # the front / rear shells carry the skin laps; screws from outside through this shell
            cut += [Cyl('y', (q * (XS - 8), sz), 319.3, 330, HOLE) for sz in SIDE_ZZ]; relief.append(Box(*sorted((q * (XS + 2), q * (XS - 15.5))), 300, 319.5, 50, 270))
        cut.append(Box(-XS - 12, -148.75, 0, 400, 262.0, 300) & Box(-INF, INF, 0, 192.0, -INF, INF))
    if seg in 'FR':
        q = 1 if seg == 'F' else -1; f = q * 399.5; z = FRONT_Z if seg == 'F' else REAR_Z; B = lambda a, b, *r: Box(*sorted((q * a, q * b)), *r); c = XS - 8
        over.append(Prism([(q * (XS + 8), 105.0), (q * (XS - 9), 105.0), (q * (XS - 9), 250.0), (q * (XS + 3), 262.0), (q * (XS + 8), 262.0)], 'y', 316.2, 319.2))      # skin lap under the middle shell
        over.append(B(XS + G, XS + 8, 318.0, 320.0, 105.0, 262.0)); over += [Prism([(318.0, sz - 8), (309.0, sz - 8), (309.0, sz + 7), (318.0, sz + 16)], 'x', *sorted((q * (c - 6), q * (c + 7)))) for sz in SIDE_ZZ]
        cut += [Cyl('y', (q * c, sz), 308, 319.3, PILOT) for sz in SIDE_ZZ]
        z0, z1 = (PT + 1.5, 214.0) if seg == 'F' else (196.0, 252.0); B = lambda a, b, *r: Box(*sorted((f - q * a, f - q * b)), *r)
        if side > 0:                                                              # centre seam: the left shell carries the lap
            over += [B(0.3, 3.3, -9.0, 14.0, z0, z1), B(0.3, 10.3, -9.0, 1.0, z - 7, z + 7), B(-0.5, 3.3, 1.0, 14.0, z0, z1)]; cut.append(Cyl('x', (-4.5, z), *sorted((f - q * 0.2, f - q * 10.5)), PILOT))
        else: cut.append(Cyl('x', (4.5, z), *sorted((f - q * 2, f + q * 8)), HOLE))
    if seg in 'FR' and side < 0: relief.append(Box(*sorted((q * 380.0, q * 399.5)), -1, 15.0, 50, 270))      # room for the left shell's centre lap
    if seg == 'F': relief.append(Box(383.0, 396.5, FOOT6[1] - 7.0, FOOT6[1] + 7.0, 50.0, 270))      # driver path to the M6 foot
    if seg == 'F': relief.append(Box(390.0, 399.5, -1, WI + 1, 215.5, 270))      # tray front edge
    if seg == 'R': relief.append(Box(-399.5, -380.0, -1, 166.0, 240.0, 270))     # dome lip
    if seg == 'R': relief.append(Box(-399.5, -380.0, -1, 105.0, 50.0, 197.0))     # rear panel
    if seg == 'F' and side > 0: relief.append(Box(314.0, 385.0, 205.0, 310.0, 50.0, 240.0))      # inlet carrier behind the 45 deg face
    if seg == 'M': inner.append(Box(-146.5, -143.5, 285.0, 308.5, 103.5, DIN + 0.5))      # web from the outer post towards the skin; stops before the rear shell's seam boss and skin lap (y 309..319.2: 12-11 fitting run found 1.5 mm)
    if seg == 'R':
        cut.append(Cyl('z', (-145.0, 278.0), 280.0, DECK + 1, 20.0))             # the middle shell's post (d 18.9) lifts out through here
        cut += [Box(-500, -172.15, -1, 187.0, 265.95, 400), Box(-215, -140.0, -1, 150.0, 265.95, 400), Box(-500, -351.0, -1, 192.5, 265.95, 400)] + ([Box(-500, -380, -1, OPEN_R, -10, LINTEL)] if OPT.DOCK == 'shoes' else [Box(*CB1_WIN)] if side < 0 else [])      # 12-16 no dock: rear opening closed, CB1 handle window only (REAR_NODOCK)
        inner += [(OUT - Oct([(-12.0, 200), (-12.0, 300)])) & Box(-500, -351.0, 192.5, 195.5, 240, 400), Box(-351.0, -148.0, 187.0, 190.0, DIN - 12, DIN + 0.5), Box(-160.0, -148.6, 158.0, 174.0, DIN - 10, DIN + 0.5)]
        cut.append(Box(-173.0, -170.5, 158.0, 174.0, 265.95, DECK + 1))             # no 0.35 sliver beside the post bore (under the dome)
        cut += [Box(-400.5, -399.0, -1, 162.0, 259.0, 266.5), Cyl('z', DOME_PAD, DIN - 9.5, DECK + 1, PILOT), Cyl('x', DOME_REAR, -410, -398, HOLE)]
    if side < 0 and seg in 'MR':
        for x, y in CAP_SCREWS:
            if (x > -XS) == (seg == 'M'): inner.append(Cyl('z', (x, -y), 281.0, DIN + 0.5, 9.0)); cut.append(Cyl('z', (x, -y), 280.0, DECK + 1, PILOT))
        cut.append(Prism([(x, -y) for x, y in PCUT], 'z', 275.0, 400.0))
    if side < 0 and seg == 'R': cut.append(Box(-386.0, -366.0, 40.0, 100.0, 220.0, 400))     # battery leads (right half only)
    for x, y in COLS[seg]:
        p, c = column(x, y, side); posts.append(p); cut.append(c)
        if y == 200.0: inner.append(Box(x - 1.5, x + 1.5, WI + 1, 192.0, 196.0 if side < 0 else 135.0, DIN + 0.5))
        if side < 0 and x == -165.0: cut.append(Box(-157.1, -154.0, 161.0, 173.0, 71.0, 78.5))      # XB3 wire beside the post (1.2 wall stays)
        for k, za, zb in WIRE_CUT:
            if k == (x, y * side): cut.append(Box(x - 12, x + 12, 183.0, 193.6, za, zb))
    if seg in 'FM' and OPT.SMOOTH == 'r7':                                       # r7 smoothing (user 12-17 item 1): R3 on the deck's inner edge along the well opening
        cut.append(Box(-144.5, 500.0, WI - 1.0, WI + 3.0, DECK - 3.0, DECK + 1.0) - Cyl('x', (WI + 3.0, DECK - 3.0), -146.0, 501.0, 6.0))
    if seg in 'FR':                                                               # F3: capillary-break groove under the middle shell's deck flap
        q = 1 if seg == 'F' else -1; fl = OPT.SMOOTH == 'r7'; zr = DECK - (FLAP_T + FLAP_GAP if fl else FLAP_GAP)      # r7: 2.0 rebate floor, the groove 1.0 into it (3.0 of deck left, 2.0 under the groove)
        cut.append(Box(*sorted((q * 154.0, q * 155.5)), WO if seg == 'F' else (193.0 if side > 0 else 288.0), FLAP_Y1, zr - 1.0 if fl else DECK - 1.0, DECK + 1.0))
        cut.append(Box(*sorted((q * (150.0 if fl else 152.5), q * (157.5 + FLAP_GAP))), WO if seg == 'F' else (193.0 if side > 0 else 288.0), FLAP_Y1 + FLAP_GAP, zr, DECK + 0.01) - Cyl('z', (165.0, 200.0), DECK - 2, DECK + 2, 13.6 + 6.0 - 2 * FLAP_GAP) - Cyl('z', (-145.0, 278.0), DECK - 2, DECK + 2, M8['bore'] + 6.0 - 2 * FLAP_GAP))      # 12-13: deck top 0.5 down under the middle shell's flap (was 0 gap face to face: static fit rule; FEA bonded there). Reaches 0.5 past the flap's outer edge / outer end / post holes, and the flap starts 0.5 later (deck_flap), so no edge touches either; a straight ray can't pass the 0.5 x 5 slot, and it ends in the groove / the 45 deg scarf seam (0.35 normal, as before)
    if seg == 'R' and side < 0 and OPT.HOOD == 'separate':                        # F5: 2 pilots and a boss for the CB1 flap (above the rear panel top flange z 193.6)
        for y, z in CB1_SCREWS: inner.append(Box(-394.6, -390.5, -y - 6.0, -y + 6.0, z - 5.5, z + 5.5)); cut.append(Cyl('x', (-y, z), -403.0, -391.0, PILOT))
    if relief: inner[0] = inner[0] - usum(relief)
    if raw: return (((OUT - CAV) + (usum(inner) & OUT)) - win + fill if fill is not None else ((OUT - CAV) + (usum(inner) & OUT)) - win) + (usum(posts) & OUT) - usum(cut)
    w = (((((OUT - CAV) + (usum(inner) & OUT)) - win + fill) if fill is not None else (((OUT - CAV) + (usum(inner) & OUT)) - win)) + (usum(posts) & OUT)) & clip
    if seg == 'R': w = w + (shell('M', side, raw=True) & Box(-148.75, MZ[0] - 0.5, G, MZ[1] - 0.5, 0, 400))      # rear well wall and deck strip behind the column, under the dome (12-13: ends 0.5 short of the middle shell, was 0.25: static fit rule)
    w = w + (usum(posts) & OUT & Box(-500, 500, -1, 400, PT, 284.0))       # the post at x -145 reaches 6 past the seam: whole below the neighbour's deck
    if seg == 'F' and OPT.STRIPS == 'separate': w = w + RAIL
    if seg == 'F' and OPT.TRAY == 'in_shells': w = w + ((tray(False) if side > 0 else tray(False).mir()) & Box(0, 500, G, 200, 0, 400))      # right shell is modelled mirrored
    if over: w = w + (usum(over) & OUT)
    if seg == 'M': w = w + deck_flap(side)
    if side < 0 and seg in 'MR':                                                  # F3: dam round the PC deck opening (under the cap's groove)
        w = w + ((Prism([(x, -y) for x, y in PC_DAM], 'z', DECK if seg == 'M' else DECK - 0.5, DECK + 3.0)      # 12-13: the middle shell's half starts at its deck top (its -0.5 foot touched the rear shell's recessed deck at x -152.75)
                  - Prism([(x, -y) for x, y in PCUT], 'z', DECK - 1, DECK + 4)) & (Box(-XS - 4.75, 0, 0, 400, 0, 400) if seg == 'M' else Box(-500, -XS - 5.25, 0, 400, 0, 400)))      # each on its own deck top (the middle shell deck reaches x -152.75 over the scarf)
    for x, y in COLS[seg]:                                                        # F3: 2 mm collars round the post bores open to the sky (not under a dome or the PC cap)
        if seg == 'R' or (x, side) == (-145.0, -1): continue
        b = 13.6 if x == 165.0 else M8['bore']; w = w + (Cyl('z', (x, y), DECK - 0.5, DECK + COLLAR, b + 4.0) - Cyl('z', (x, y), DECK - 1, DECK + COLLAR + 1, b))
    w = w - usum(cut)
    if seg == 'M': w = w + usum([Box(a, b, c, d, z0, z1 if z1 else DIN + 0.5) for a, b, c, d in WEB_B1 for z0, z1 in (WEB_B1_Z if side > 0 else WEB_B1_ZR)])      # b1 (12-13, FEA_NOTES_1212 / splash5 C03); -Y (base_MR, drawn here at +y, mirrored below): WEB_B1_ZR
    if seg == 'R': w = w + (Box(-172.0, -148.75, 133.0, 150.5, DIN, DECK) - Cyl('z', DOME_RND[:2], DIN - 1, DECK + 1, 2 * (DOME_RND[2] - 3.0)))      # 12-16 (inspection item 4): the deck cut under the dome (y < 150) is square but the dome's front corner is a R26.3 round: an 8 x 12 see-through triangle at x -155..-149, y 142..149. Deck back under it, 3 mm lap under the dome footprint
    if seg == 'R' and side < 0 and OPT.DOCK != 'shoes': w = w + (Box(*CB1_SKIRT) - Box(CB1_SKIRT[0] + T, CB1_WIN[1], CB1_WIN[2], CB1_WIN[3], -INF, CB1_SKIRT[5] + 1))      # REAR_NODOCK U-channel below the hood
    return w if side > 0 else w.mir()
def tray(holes=True):
    """well floor over the base electronics: one stepped sheet, printed on its side (no support); 4 screws for fuse access"""
    x1, x2 = STEPS[1][0] + 2.0, STEPS[2][0] + 2.0; z0, z1, z2 = (q[2] for q in STEPS); t, h = TR, TRAY_H; W = []
    for a, b, z in ((TRAY_X0, x1 + t, z0), (x1, x2 + t, z1), (x2, 398.5, z2)): W.append(Prism([(-h, z - t), (h, z - t), (h + t, z), (-h - t, z)], 'x', a, b))     # 45 deg side edges sit in the gutters and centre the tray
    W += [Box(x1, x1 + t, -h, h, z0 - t, z1), Box(x2, x2 + t, -h, h, z1 - t, z2), Box(TRAY_X0, TRAY_X0 + t, -h, h, z0 - t, z0 + UPSTAND)]      # rear upstand (F2)
    for (a, b, z) in ((TRAY_X0, x1 + t, z0), (x1, x2 + t, z1), (x2, 398.5, z2)): W += [Box(a, b, q * h - 1.2 if q > 0 else -h - 0.8, q * h + 0.8 if q > 0 else -h + 1.2, z - 0.5, z + LIP_H) for q in (1, -1)]      # F2: side lips (the tray is a pan)
    W.append(Box(396.5, 398.5, -h, h, z2 - 0.5, z2 + LIP_H)); w = usum(W)      # front lip
    ya, yb, zh = HUMP; k = zh - z0; hump = lambda g: Prism(([] if g else [(ya, z0 - t)]) + [(ya + g, z0 - g), (ya + k + g, zh - g), (yb - k - g, zh - g), (yb - g, z0 - g)] + ([] if g else [(yb, z0 - t)]), 'x', TRAY_X0 - 1 if g else TRAY_X0, x1 + t + (0.1 if g else 0.0))
    w = (w + hump(0.0)) - hump(t)
    for (a, _, _), z in zip(STEPS[1:], (z0, z1)): w = w - usum(Box(a - 2.0, a + 8.0, *sorted((q * h, q * 165.0)), z - t - 1, z + LIP_H + 1) for q in (1, -1))      # lower floor's bevel ends before the shell's step wall
    return w if not holes else w - usum(Cyl('z', (x, q * y), zt - 6, zt + 1, HOLE) for x, y, zt in TABS for q in (1, -1))
CB1_HOOD, CB1_SCREWS = (-405.7, -402.8, -94.0, -42.0, 112.0, 207.5), [(-82.0, 201.5), (-54.0, 201.5)]      # 12-13 gaps.py: flange 0.3 off the base_RR outer face (x -402.5), was 0.1. F5: over the CB1 handle window (y -84..-50, z 117..163 in the frozen rear panel)
# REAR_NODOCK (12-16, robot #1: no BMPP shell, no J1 standoffs, no dock; electrical 12-16; cover inspection item 3): the rear skin closes the whole rear opening.
# base_RR keeps one window for the CB1 handle, between the hood side walls (y -91.5..-44.5 world, z to 190 under the hood roof): the handle (tip x -400.98, window y -86.25..-49.75,
# z 116.9..162.4) is reached from below the hood as before. The shell goes on from above, so no skin may sit in front of the tip below it: under the hood a U-channel
# (front plate x -405.7..-402.7 = the hood flange plane, 1.72 clear of the tip, side walls on the hood wall lines) runs from the hem to z 111.5 (0.5 under the hood walls).
CB1_WIN = (-402.71, -399.0, 44.5, 91.5, -INF, 190.0)                 # modelled at +y (base_RR is mirrored)
CB1_SKIRT = (-405.7, -399.6, 42.0, 94.0, HEM, 111.5)
def cb1_hood(merged=False):
    """F5 (PETG, user 12-12: no TPU on the base): hood over the breaker window, 25 deep, closed on top, front and sides, open below:
    reach up from below to work the breaker. 3 thick flange, 2 x M4x12 into base_RR pilots above the rear opening"""
    x0, x1, y0, y1, z0, z1 = CB1_HOOD; xf = -428.0
    w = Box(x0, x1, y0, y1, 190.0, z1) + Prism([(x1, 190.0), (x1, 192.5), (xf, 186.0), (xf, 183.5)], 'y', y0, y1)
    w = w + usum([Prism([(x1, z0), (x1, 192.0), (xf, 185.5), (xf, z0)], 'y', a, b) for a, b in ((y0, y0 + 2.0), (y1 - 2.0, y1))]) + Box(xf, xf + 2.0, y0, y1, z0, 185.5)
    if merged:      # 12-16 night: no screws; flange and side walls grown 1.0 into the shell wall (outer face x -402.5) so it prints as one body
        xm = -401.5; return w + Box(x1 - 0.01, xm, y0, y1, 190.0, z1) + usum(Box(x1 - 0.01, xm, a, b, z0, 192.0) for a, b in ((y0, y0 + 2.0), (y1 - 2.0, y1)))
    return w - usum(Cyl('x', (y, z), x0 - 1, x1 + 1, HOLE) for y, z in CB1_SCREWS)
PC_DAM = [(-220.7, -212.8), (-62.8, -212.8), (-62.8, -268.7), (-139.2, -268.7), (-139.2, -266.7), (-220.7, -266.7)]       # F3: deck opening grown 1.2: a 3 high PETG dam round it
PC_GROOVE = [(-220.9, -212.6), (-62.6, -212.6), (-62.6, -268.9), (-139.4, -268.9), (-139.4, -266.9), (-220.9, -266.9)]    # the cap wall's groove over the dam (labyrinth, no gasket)
def dome(side):
    """battery dome half: today's shape (enclosure.battery_dome, roof down on the bed) with self-threading screws instead of nuts"""
    def fn():
        sys.path.insert(0, os.path.join(ENC, 'base_v2')); import enclosure as EN, enc_params as EP, cadquery as cq
        L = EP.DOME_LT50; L['pad']['m4'].update(xy=DOME_PAD, hole=HOLE); d = EN.battery_dome(); F = L['fin']; t = F['t']
        h = d.intersect(Box(-500, 0, *((0, 500) if side > 0 else (-500, 0)), 0, 600).cq()); y = (0.0, t) if side > 0 else (-t, 0.0)
        for k in ('roof', 'front'): h = h.union(Box(*F[k]['x'], *y, *F[k]['z']).cq())
        for k, x, z in F['screws']:
            if k != 'rear': h = h.cut(Cyl('y', (x, z), -20, 20, HOLE if side > 0 else PILOT).cq())
        yr, zr = DOME_REAR; b = Box(-399.2, -388.2, side * yr - 7, side * yr + 7, 250.0, 266.5) - Cyl('x', (side * yr, zr), -401, -388.0, PILOT)      # lip boss inside the base wall
        fill = Cyl('z', (-165.0, side * 166.0), 292.125, 297.1, 19.2)      # Codex V14 / CB05 12-13: base_v2's blind d19 x 4.9 pocket over the old wing M8 head is dead here (no head at the deck): filled, the pad bears full width
        h = h.union(b.cq()).union(fill.cq())
        return h      # 12-14 (covers + main): the 12-13 0.05 seam notch is reverted. It never reached the dome STEPs or Onshape, and the 0.25 centre-seam lap is accepted (gaps.py LAP_MIN). Was: h.cut(Box(-403, -400, 0..0.05 (side>0) / -0.05..0, 262, 266.25)). Old note: the lip's bottom centre edge sat 0.25 from the other half's base_R top edge (x -402.5..-400.5, z 265.95): 0.05 x 0.3 notch -> 0.30 (declared lap). Dead-end pocket: the halves still meet above z 266.25 and inboard of x -400, base wall below
    import pickle; M = {p['name'][:4]: p for p in pickle.load(open(os.path.join(ENC, 'base_v2/cache/enc.pkl'), 'rb')) if p['name'].startswith('DM-')}; m = M['DM-L' if side > 0 else 'DM-R']; return Ext(fn, (m['P'], m['T']))
GUARD_TAPS = (-186.0, -3.0, 17.0)      # dock-shoe plate taps at |y| 302 (base_v2 DOCK_SHOES plate_taps; the shoes are on no order for robot #1)
GUARD_X, GUARD_RIB = (-331.0, 30.0), (-322.0, -262.0, -120.0, -60.0)
GUARD_XT = -((Oct.DG - Oct.RI) * math.sqrt(2) - (Oct.B - Oct.RI))      # 12-16: x where the side face meets the rear corner round (-255.931)
def guard(q):
    """printed blank for the dock-shoe window (main 12-11: no shoes on robot #1): 3 thick face flush with the skin (y 319.5..322.5, hem 26 up to
    0.5 under the window top), a 6.5 floor on the plate over the 3 shoe taps (M8x16 as the posts: 9.5 of thread in the .375 plate), 4 ribs.
    Inside the old shoe envelope (|y| >= 293 vs shoe 289, z <= 102.25), so a real shoe can later take the same taps. Built for +Y, mirrored for -Y."""
    x0, x1 = GUARD_X
    w = Box(x0, x1, 319.5, 322.5, HEM, 102.25) + Box(x0, x1, 293.0, 319.5, PT, PT + M8['seat'])
    w = w + usum([Prism([(305.0, PT + M8['seat']), (319.5, PT + M8['seat']), (319.5, 98.0)], 'x', x - 1.5, x + 1.5) for x in GUARD_RIB])
    w = w - usum([Cyl('z', (x, 302.0), PT - 1, PT + 10, M8['hole']) for x in GUARD_TAPS])
    w = w - Prism([(-189.0, 288.0), (-189.0, 290.0), (-218.4, 319.4), (-226.3, 319.4), (-257.7, 288.0)], 'z', PT - 1, 112.0)      # wheel bearing bracket W1/W2 (V in plan: foot edge y = -x + 98, upright y = x + 542.7, both + 3; its M8 inside): the face keeps 1.0 to its top corner at y 318.5
    # 12-16 (user, via main: 'yes can u fix that'): the rear end x -331..GUARD_XT sits on the base's rounded rear corner. The old flat face stood up to 52 proud of it
    # (LESSONS G-PROUD1). Everything outside the inner skin face there is cut, and the 3 mm skin of the corner itself (between the inner and outer octagon) is the face.
    c = Box(x0 - 5.0, GUARD_XT, 150.0, 400.0, HEM - 5.0, 110.0); kin = Oct([(0.0, HEM - 6.0), (0.0, 111.0)])
    w = (w - (c - kin)) + ((Oct([(T, HEM - 6.0), (T, 111.0)]) - kin) & Box(x0, GUARD_XT, 150.0, 400.0, HEM, 102.25))
    return w if q > 0 else w.mir()
def parts():
    P = {}
    for s, q in (('L', 1), ('R', -1)):
        for g in 'FMR': P[f'base_{g}{s}'] = dict(s=shell(g, q), mat='PETG white', bed='deck down')
        if OPT.DOCK == 'shoes': P[f'guard_{s}'] = dict(s=guard(q), mat='PETG white', bed='face down, diagonal')      # 12-16: no guards when the windows are closed
        P[f'dome_{s}'] = dict(s=dome(q), mat='PETG white', bed='roof down'); P[f'strip_{s}'] = dict(s=strip() if q > 0 else strip().mir(), mat='TPU 95A dark grey', bed='upright')
    P['pc_cap'] = dict(s=pc_cap(), mat='PETG white', bed='roof down')
    if OPT.STRIPS == 'none': P = {k: v for k, v in P.items() if not k.startswith('strip')}
    if OPT.TRAY == 'separate':
        P['well_tray'] = dict(s=tray(), mat='PETG white', bed='on its side')
    if OPT.SPLASH != 'full': pass      # 12-17 (user: rain is not a worry, spills are): no CB1 hood; the breaker window faces back on a vertical wall, away from the tray / top spill paths
    elif OPT.HOOD == 'separate': P['cb1_hood'] = dict(s=cb1_hood(), mat='PETG white', bed='flange down')
    else: P['base_RR'] = dict(P['base_RR'], s=P['base_RR']['s'] + cb1_hood(merged=True))      # 12-16 night simplify (main item 1): hood printed onto the rear right shell
    return P
def screws():
    """[(name, joins, screw key, (x, y, z) of the head seat, unit vector pointing into the joint)]
    12-12 (bought parts first): M4x10 button (Bolt Depot #6623, bought) wherever the printed thread stays >= 1.5 d (measured); M4x12 only where it would not (dome roof / front joints, 5.9)"""
    R = []; add = lambda *a: R.append(a)
    for q in (1, -1):
        for g in 'FMR':
            for x, y in COLS[g]: add(f'post {x:g},{q*y:g}', f'base_{g} > plate tap', 'M8x16', (x, q * y, PT + M8['seat']), (0, 0, -1))
        for x in (GUARD_TAPS if OPT.DOCK == 'shoes' else ()): add(f'window guard {x:g},{q*302:g}', 'guard > plate tap (dock-shoe tap)', 'M8x16', (x, q * 302.0, PT + M8['seat']), (0, 0, -1))
        add(f'front foot {q:+d}', 'base_F > ledge tap', 'M6x16', (FOOT6[0], q * FOOT6[1], PT + 6.5), (0, 0, -1))
        for k, n in ((1, 'front'), (-1, 'rear')): [add(f'side seam {n} z {sz:g} {q:+d}', f'base_M > base_{n[0].upper()} lap', 'M4x10', (k * (XS - 8), q * 322.5, sz), (0, -q, 0)) for sz in SIDE_ZZ]
        add(f'dome pad {q:+d}', 'dome > base_R', 'M4x16', (DOME_PAD[0], q * DOME_PAD[1], 298.175), (0, 0, -1)); add(f'dome rear {q:+d}', 'base_R > dome lip', 'M4x10', (-402.5, q * DOME_REAR[0], DOME_REAR[1]), (1, 0, 0))
        for x, y, zt in TABS if OPT.TRAY == 'separate' else []: add(f'tray {x:g},{q*y:g}', 'tray > base_F', 'M4x10', (x, q * y, zt), (0, 0, -1))
        for y in STRIP_Y if OPT.STRIPS == 'separate' else []: add(f'strip {q*y:g}', 'strip > base_F', 'M4x12', (406.1, q * y, STRIP_Z), (-1, 0, 0))
    for x, y in CAP_SCREWS: add(f'PC cap {x:g},{y:g}', 'pc_cap > base_' + ('M' if x > -XS else 'R'), 'M4x10', (x, y, DECK + CAP_SEAL + 2.5), (0, 0, -1))
    for y, z in CB1_SCREWS if OPT.HOOD == 'separate' and OPT.SPLASH == 'full' else (): add(f'CB1 hood {y:g}', 'cb1_hood > base_RR', 'M4x10', (CB1_HOOD[0], y, z), (1, 0, 0))
    add('front centre seam', 'base_FR > base_FL lap', 'M4x10', (402.5, -4.5, FRONT_Z), (-1, 0, 0)); add('rear centre seam', 'base_RR > base_RL lap', 'M4x10', (-402.5, -4.5, REAR_Z), (1, 0, 0))
    # Codex V04 12-13: both join heads face inside dome_L (driver line meets the dome_L wall at y 142.5..147.75 / 183.5..188.75): driven on the BENCH, domes upside down
    add('dome roof joint (bench)', 'dome_L > dome_R', 'M4x12', (-285.0, 6.0, 502.5), (0, -1, 0)); add('dome front joint (bench)', 'dome_L > dome_R', 'M4x12', (-155.5, 6.0, 312.5), (0, -1, 0)); return R
