# fea_cf_base_1211.py: VERBATIM copy of base.py as of 2026-12-11 10:31 (mirror commit e918202b), only for the 12-12 base FEA counterfactual (fea_basevar.py cf1211). Not a design source; do not edit.
"""Base covers (12): 6 shells, 2 dome halves, 1 well tray, 2 TPU strips, 1 PC cap (the bought PC stands 6 above the deck: option B, 12-07). White PETG, printed deck-down. Holes used: plate M8 taps and M6 ledge taps (existing)."""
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
         (-1, (-118.0, 98.0), (112.0, 178.0)), (-1, (91.0, 141.0), (203.0, 262.0)), (-1, (159.0, 171.0), (203.0, 262.0))]      # enc_params.VENT_FIELDS (final)
def vents(side, seg):
    out = []
    for s, (x0, x1), (z0, z1) in VENTS:
        if s != side: continue
        n = int((x1 - x0 - 4) // 8) + 1; a = (x0 + x1) / 2 - (n - 1) * 4; z1 = min(z1, 258.0)
        out += [slot('y', (a + 8 * i, (z0 + z1) / 2), z1 - z0, 4.0, 300, 340) for i in range(n) if seg(a + 8 * i)]
    return out
WIRE_CUT = [((0.0, 200.0), 116.0, 128.0), ((0.0, 200.0), 69.0, 82.5), ((0.0, -200.0), 104.0, 128.0), ((165.0, -200.0), 179.0, 194.0)]     # posts opened towards the well where routed wires pass (RF2; wheel w1; PS1, KT1 A2; KT1 -> J12)
C3 = json.load(open(os.path.join(ENC, 'base_v2/out/ledge/spacer_c3.json')))['sites']
def column(x, y, side):
    """hollow screw post: M8 x 16 at the bottom, 13.6 bore up to the deck for a 6 mm hex on a long extension; clipped by electrical's wire / panel reliefs"""
    ys = y * side; d = C3['%g,%g' % (x, ys)]; foot = 17.0 if abs(y) == 278.0 else M8['od']
    p = Cyl('z', (x, y), PT, 57.0, foot) + Cyl('z', (x, y), 57.0, DIN + 0.5, M8['od'])
    cut = Cyl('z', (x, y), PT - 1, DECK + 1, M8['hole']) + Cyl('z', (x, y), PT + M8['seat'], DECK + 1, 13.6 if x == 165.0 else M8['bore'])      # front posts: the side panel reliefs leave 1.0 of wall, no room for the wider bore
    for b in d['reliefs'] + d['hard_reliefs']:
        ya, yb = sorted((b[2] * side, b[3] * side)); cut = cut + Box(b[0], b[1], ya, yb, b[4], b[5])
    for c in d['cyl_reliefs']: cut = cut + Cyl('z', (c[0], c[1] * side), c[3], c[4], 2 * c[2])
    return p, cut
def gutter(x0, x1, yb, zb):
    """well wall 178.5..181.5 from the deck down, then 45 deg inward to |y| yb at height zb (underside); no overhang when printed deck-down"""
    k = 3.0 * math.sqrt(2); z1 = zb + (WI - yb); return Prism([(WI, DIN + 0.5), (WO, DIN + 0.5), (WO, z1 - k + 3.0), (yb, zb - k), (yb, zb), (WI, z1)], 'x', x0, x1)
STEPS = [(148.0, 182.0, 131.0), (182.0, 222.0, 150.0), (222.0, 399.6, 221.0)]   # well floor tops = today's D1 (25 under the collar, whose bottom is z 156.1 at the low stop; wheels under the last one)
HUMP = (-80.0, -56.0, 135.0)                                                      # local 4 mm raise over wire W37 (top z 131.0), y range and top
TR = 2.5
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
    r = math.sqrt(2); a, b = 412 * r, 432 * r; return Prism([(318.4, a - 318.4), (381.0, a - 381.0), (381.0, b - 381.0), (318.4, b - 318.4)], 'z', 91.9, 232.1)
SIDE_ZZ = (226.0, 125.0)                                                          # two screws per side seam
BAND = 5.0                                                                        # skins grow 5 inward below the roll: 8 thick, printed as two skins with sparse infill (a lone 3 mm skin moved 30 to 300 mm at 50 N)
FRONT_Z, REAR_Z = 120.0, 212.0                                     # seam screws
DOME_PAD, DOME_REAR = (-152.2, 166.0), (130.0, 258.0)                             # dome screws (x, y) down into the shell; (y, z) from behind into the dome
def clip_x(seg):
    """x range of a shell; the deck edge is a 45 deg scarf so no line of sight passes the seam and nothing overhangs when printed deck-down"""
    e = lambda q, g: [(q * (XS + g), 0.0), (q * (XS + g), DIN - 2.5), (q * (XS + g + 2.5), DIN), (q * (XS + g - 2.5), DECK), (q * (XS + g - 2.5), 400.0)]
    if seg == 'M': return Prism(e(1, -G) + e(-1, -G)[::-1], 'y', G, 400)
    q = 1 if seg == 'F' else -1; return Prism(e(q, G) + [(q * 500, 400.0), (q * 500, 0.0)], 'y', G, 400)
PCUT = [(-219.5, -214.0), (-64.0, -214.0), (-64.0, -267.5), (-138.0, -267.5), (-138.0, -265.5), (-219.5, -265.5)]     # deck opening over the PC = optb.py CUT
CAPF, CAP_SCREWS = (-232.0, -51.0, -287.0, -199.5), [(-226.0, -205.0), (-57.5, -205.0), (-226.0, -272.0), (-57.5, -274.0)]
def pc_cap():
    """raised lid over the PC (cavity underside z 302 = optb.py Z_CAV: PC top 298.25, clamp 300.78); joins base_MR and base_RR; gives PC access. Its flange also hides the M8 bore at (-145, -278)"""
    a, b, c, d = CAPF; off = [(-222.0, -211.5), (-61.5, -211.5), (-61.5, -270.0), (-222.0, -270.0)]
    w = Prism([(a, c), (b, c), (b, d), (a, d)], 'z', DECK, DECK + 2.5, 5.0) + Prism(off, 'z', DECK, 305.0, 4.0)
    return w - usum([Prism(PCUT, 'z', DECK - 1, 302.0)] + [Cyl('z', (x, y), 280, 310, HOLE) for x, y in CAP_SCREWS])
def shell(seg, side):
    """one base shell, modelled on the +y side (side = -1: right-hand vents / reliefs) and mirrored at the end"""
    x0, x1 = {'F': (XS + G, 500.0), 'M': (-XS + G, XS - G), 'R': (-500.0, -XS - G)}[seg]; clip = clip_x(seg); inner, over, cut = [], [], []
    # 'inner' is clipped to the part's own x range and the outer surface; 'over' reaches over a seam
    win = Box(-332.0, 31.0, 150, 500, 0.0, 102.75)       # open down to the hem: the shoes stand 8.5 outside the skin, a closed strip below them could not pass on the way down (review B1)
        # dock guide shoes (frozen window): skin and walls only. The shoes stay outside |y| 289 at the posts, the posts inside 287.5, so posts run through
    inner.append((OUT - Oct([(-BAND, 55.0), (-BAND, 260.0), (0.0, 265.0)])) & (Box(-185.0, 185.0, -INF, INF, 56.0, 264.9) + Box(-INF, INF, -INF, INF, 121.0, 264.9) + Box(-386.0, -292.0, 212.0, 306.0, 56.0, 121.5) + Box(-386.0, -292.0, -306.0, -212.0, 56.0, 121.5))); relief = []      # wheel bearing brackets stand against the skin up to z 118.4 outside |x| 191, but not at the rear 45 deg corner faces
    posts = []; cut += vents(side, lambda x: x0 + 3 < x < x1 - 3)
    if seg == 'F':
        cut += [Box(140, 399.3, -1, WI, 241.5, 400), Box(399.3, 500, -1, WI, DIP, 400)]      # mouth; the gutters under z 241 stay (review B2)
        for i, (a, b, zt) in enumerate(STEPS):
            inner.append(gutter(a, b, 158.0, zt - TR))
            if i: lo = STEPS[i - 1][2] - TR; hi = zt - TR; k = 3 * math.sqrt(2); inner.append(Prism([(158.0, lo - k), (WO, lo + 23.5 - k), (WO, hi + 20.5), (WI, hi + 20.5), (158.0, hi)], 'x', a - 1.5, a + 1.5))
        for x, y, zt in TABS if OPT.TRAY == 'separate' else []: inner.append(Box(x - 6, x + 6, y - 7, 164.0, zt - TR - 12, zt - TR)); cut.append(Cyl('z', (x, y), zt - TR - 10.5, zt + 1, PILOT))
        inner.append(Box(394.0, 400.0, 0, WO, 215.5, STEPS[2][2] - TR))                     # ledge under the tray's front edge
        fx, fy = FOOT6; inner.append(Prism([(381.0, PT), (400.0, PT), (400.0, 112.0), (381.0, 93.0)], 'y', fy - 9, fy + 9)); cut += [Cyl('z', (fx, fy), PT - 1, 130, 6.4), Cyl('z', (fx, fy), PT + 6.5, 130, 11.0)]
        for y in STRIP_Y if OPT.STRIPS == 'separate' else []: inner.append(Box(393.0, 400.0, y - 6, y + 6, PT + 0.5, 63.0)); cut.append(Cyl('x', (y, STRIP_Z), 393.4, 406.5, PILOT))
        if side > 0: cut.append(slot_s1())
    if seg == 'M':
        cut.append(Box(-145.0, 500, -1, WI, 280, 400)); inner += [gutter(-147.75, 200, 162.6, 129.3), Box(-147.75, -145.0, 6.0, WO, 128.0, DIN + 0.5)]      # rear well wall: its front face on the sweep rule plane x -145; starts at |y| 6 so the shell (322 wide) fits the 320 bed deck down
        cut += [Box(-160, -144.9, -1, 6.0, 100, 300), Box(-160, -144.9, -1, 96.0, 100, 187.5), Box(-160, -144.9, -1, 190.0, 288.6, 300)]   # battery brackets and the terminal rail roof fill the opening below 187; the dome front wall stands on top
        # floor round the column foot (review M1): side gutters drawn in to |y| 148, a shelf behind the column with an upstand on the battery bracket line. Wires below reach z 126 (W60 137.5), the collar comes down to z 156.1
        inner += [gutter(-147.75, 112.0, 148.0, 129.3), Box(-144.6, -110.0, 6.0, 149.0, 139.5, 142.0), Box(-144.6, -142.1, 6.0, 162.0, 139.5, 154.5), Box(-147.5, -142.1, 97.0, 162.0, 139.5, 154.5)]      # the last one ties the shelf into the wall, outside the battery brackets
        if side < 0: cut += [Box(-160, -144.9, 154.0, 190.0, 100, 190.0), Box(-160, -146.5, 177.0, 190.0, 185.0, 255.0), Box(63.0, 78.5, 158.0, 190.0, 100.0, 206.0), Box(-107.0, -64.0, 264.0, 290.0, 280.0, 289.3)]   # W60 wire, K4 corner, fan corner, PC clamp tab
        if side < 0: cut += [Box(39.0, 67.0, 100.0, 162.5, 100.0, 176.0), Box(-148.5, -138.0, 143.0, 166.0, 100.0, 148.5)]      # exhaust fan, W60
        for q in (1, -1):                                                         # the middle shell carries the laps: skin, deck and well wall; 1 screw per seam
            B = lambda a, b, *r: Box(*sorted((q * a, q * b)), *r); c = XS + 8
            over.append(Prism([(q * (XS - 8), 105.0), (q * (XS + 9), 105.0), (q * (XS + 9), 250.0), (q * (XS - 3), 262.0), (q * (XS - 8), 262.0)], 'y', 316.2, 319.2))
            over.append(B(XS - 8, XS - G, 318.0, 320.0, 105.0, 262.0)); over += [Prism([(318.0, sz - 8), (309.0, sz - 8), (309.0, sz + 7), (318.0, sz + 16)], 'x', *sorted((q * (c - 7), q * (c + 6)))) for sz in SIDE_ZZ]
            cut += [Cyl('y', (q * c, sz), 308, 319.3, PILOT) for sz in SIDE_ZZ]
        cut.append(Box(-XS - 12, -XS + G, 0, 400, 262.0, 300) & Box(-INF, INF, 0, 192.0, -INF, INF))
    if seg in 'FR':
        q = 1 if seg == 'F' else -1; f = q * 399.5; cut += [Cyl('y', (q * (XS + 8), sz), 319.3, 330, HOLE) for sz in SIDE_ZZ]; relief.append(Box(*sorted((q * (XS - 2), q * (XS + 15.5))), 300, 319.5, 50, 270)); z = FRONT_Z if seg == 'F' else REAR_Z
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
    if seg == 'M': inner.append(Box(-146.5, -143.5, 285.0, 320.0, 103.5, DIN + 0.5))      # web from the outer post to the skin
    if seg == 'R':
        cut.append(Cyl('z', (-145.0, 278.0), 280.0, DECK + 1, 15.0))             # screw path of the middle shell's post at the seam
        cut += [Box(-500, -172.15, -1, 187.0, 265.95, 400), Box(-215, -140.0, -1, 150.0, 265.95, 400), Box(-500, -351.0, -1, 192.5, 265.95, 400), Box(-500, -380, -1, OPEN_R, -10, LINTEL)]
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
    if relief: inner[0] = inner[0] - usum(relief)
    w = (((OUT - CAV) + (usum(inner) & OUT)) - win + (usum(posts) & OUT)) & clip
    w = w + (usum(posts) & OUT & Box(-500, 500, -1, 400, PT, 284.0))       # the post at x -145 reaches 6 past the seam: whole below the neighbour's deck
    if seg == 'F' and OPT.STRIPS == 'separate': w = w + RAIL
    if seg == 'F' and OPT.TRAY == 'in_shells': w = w + ((tray(False) if side > 0 else tray(False).mir()) & Box(0, 500, G, 200, 0, 400))      # right shell is modelled mirrored
    if over: w = w + (usum(over) & OUT)
    w = w - usum(cut); return w if side > 0 else w.mir()
def tray(holes=True):
    """well floor over the base electronics: one stepped sheet, printed on its side (no support); 4 screws for fuse access"""
    x1, x2 = STEPS[1][0] + 2.0, STEPS[2][0] + 2.0; z0, z1, z2 = (q[2] for q in STEPS); t, h = TR, 157.7; W = []
    for a, b, z in ((TRAY_X0, x1 + t, z0), (x1, x2 + t, z1), (x2, 398.5, z2)): W.append(Prism([(-h, z - t), (h, z - t), (h + t, z), (-h - t, z)], 'x', a, b))     # 45 deg side edges sit in the gutters and centre the tray
    W += [Box(x1, x1 + t, -h, h, z0 - t, z1), Box(x2, x2 + t, -h, h, z1 - t, z2)]; w = usum(W)
    ya, yb, zh = HUMP; k = zh - z0; hump = lambda g: Prism(([] if g else [(ya, z0 - t)]) + [(ya + g, z0 - g), (ya + k + g, zh - g), (yb - k - g, zh - g), (yb - g, z0 - g)] + ([] if g else [(yb, z0 - t)]), 'x', TRAY_X0 - 1 if g else TRAY_X0, x1 + t + (0.1 if g else 0.0))
    w = (w + hump(0.0)) - hump(t)
    for (a, _, _), z in zip(STEPS[1:], (z0, z1)): w = w - usum(Box(a - 2.0, a + 8.0, *sorted((q * h, q * 165.0)), z - t - 1, z + 1) for q in (1, -1))      # lower floor's bevel ends before the shell's step wall
    return w if not holes else w - usum(Cyl('z', (x, q * y), zt - 6, zt + 1, HOLE) for x, y, zt in TABS for q in (1, -1))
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
        return h.union(b.cq())
    import pickle; M = {p['name'][:4]: p for p in pickle.load(open(os.path.join(ENC, 'base_v2/cache/enc.pkl'), 'rb')) if p['name'].startswith('DM-')}; m = M['DM-L' if side > 0 else 'DM-R']; return Ext(fn, (m['P'], m['T']))
def parts():
    P = {}
    for s, q in (('L', 1), ('R', -1)):
        for g in 'FMR': P[f'base_{g}{s}'] = dict(s=shell(g, q), mat='PETG white', bed='deck down')
        P[f'dome_{s}'] = dict(s=dome(q), mat='PETG white', bed='roof down'); P[f'strip_{s}'] = dict(s=strip() if q > 0 else strip().mir(), mat='TPU 95A dark grey', bed='upright')
    P['pc_cap'] = dict(s=pc_cap(), mat='PETG white', bed='roof down')
    if OPT.STRIPS == 'none': P = {k: v for k, v in P.items() if not k.startswith('strip')}
    if OPT.TRAY == 'separate': P['well_tray'] = dict(s=tray(), mat='PETG white', bed='on its side')
    return P
def screws():
    """[(name, joins, screw key, (x, y, z) of the head seat, unit vector pointing into the joint)]"""
    R = []; add = lambda *a: R.append(a)
    for q in (1, -1):
        for g in 'FMR':
            for x, y in COLS[g]: add(f'post {x:g},{q*y:g}', f'base_{g} > plate tap', 'M8x16', (x, q * y, PT + M8['seat']), (0, 0, -1))
        add(f'front foot {q:+d}', 'base_F > ledge tap', 'M6x16', (FOOT6[0], q * FOOT6[1], PT + 6.5), (0, 0, -1))
        for k, n in ((1, 'front'), (-1, 'rear')): [add(f'side seam {n} z {sz:g} {q:+d}', 'shell > base_M lap', 'M4x12', (k * (XS + 8), q * 322.5, sz), (0, -q, 0)) for sz in SIDE_ZZ]
        add(f'dome pad {q:+d}', 'dome > base_R', 'M4x12', (DOME_PAD[0], q * DOME_PAD[1], 298.175), (0, 0, -1)); add(f'dome rear {q:+d}', 'base_R > dome lip', 'M4x12', (-402.5, q * DOME_REAR[0], DOME_REAR[1]), (1, 0, 0))
        for x, y, zt in TABS if OPT.TRAY == 'separate' else []: add(f'tray {x:g},{q*y:g}', 'tray > base_F', 'M4x12', (x, q * y, zt), (0, 0, -1))
        for y in STRIP_Y if OPT.STRIPS == 'separate' else []: add(f'strip {q*y:g}', 'strip > base_F', 'M4x12', (406.1, q * y, STRIP_Z), (-1, 0, 0))
    for x, y in CAP_SCREWS: add(f'PC cap {x:g},{y:g}', 'pc_cap > base_' + ('M' if x > -XS else 'R'), 'M4x12', (x, y, DECK + 2.5), (0, 0, -1))
    add('front centre seam', 'base_FR > base_FL lap', 'M4x12', (402.5, -4.5, FRONT_Z), (-1, 0, 0)); add('rear centre seam', 'base_RR > base_RL lap', 'M4x12', (-402.5, -4.5, REAR_Z), (1, 0, 0))
    add('dome roof joint', 'dome_L > dome_R', 'M4x12', (-285.0, 6.0, 502.5), (0, -1, 0)); add('dome front joint', 'dome_L > dome_R', 'M4x12', (-155.5, 6.0, 312.5), (0, -1, 0)); return R
