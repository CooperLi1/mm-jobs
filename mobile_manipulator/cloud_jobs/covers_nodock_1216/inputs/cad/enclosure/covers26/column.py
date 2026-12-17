"""Column + crown covers (10): 3 printed tiers, front panel + foot bracket (5052), 2 C4 brackets (existing design + 2 M4 taps each), crown with handle, 2 black shrouds.
The Wi-Fi bracket is merged into the +Y LED rail (a crown internal, not a cover): user decision 12-10. Robot frame, mm."""
import os, sys, math, pickle, numpy as np
from prims import *
import options as OPT
H = os.path.dirname(os.path.abspath(__file__)); ENC = os.path.dirname(H)
X0, X1, HY, RR, RF, T = -108.0, 114.0, 147.0, 36.0, 12.0, 3.0      # same outline as today (col.py)
WT, WR, WI, MID = 9.0, 7.0, 138.0, 4.6                                       # tier wall: 9 thick, two printed skins with sparse infill (a solid 3 mm wall moved 15 to 43 mm at 50 N); inner |y|; lap joint split, from the outside
THICK = (-70.0, 91.0, 133.0, 140.0)                                  # x range and inner |y| where nothing moving is beyond |y| 131: side wall 14 thick
LIP, ZB, ZT, GAP = 135.0, 282.0, 1249.5, 0.4                        # front return edge, tier stack bottom / top, gap between tiers
TONG = 15.0
ZS = 262.0                                                           # 12-16 (main: option b): tier-1 skirt bottom. Skirt z 262..281.6 under tier 1 (inspection column 6 / base 2, 7); tier 1 stays 333.1 tall (H2S 340)
SKIRT_PADS = {1: {-74.0: 131.5}, -1: {-40.0: 131.5}}      # skirt -> tier 1 seam screws (the tier PADS at x 82 sit in the foot-bracket ear pocket: not used here)
HP = (ZT - ZB - 2 * GAP + 2 * TONG + 2.5) / 3                        # 333.1 print height each incl. tongue (H2S 340 only)
Z = [(ZB, ZB + HP - TONG), (ZB + HP - TONG + GAP, ZB + 2 * (HP - TONG) + GAP), (ZB + 2 * (HP - TONG + GAP), ZT)]
HOLE, PILOT, M3P, TAP4, M8 = 4.2, 3.8, 2.8, 3.41, 9.0
REC = dict(d=10.6, dep=2.5)                                          # head recess: the carriage collar passes 3 outside the tiers
# +Y side: the chain cables and their ties ride with the carriage between the gusset and this wall, up to y 140 (ties 142.5 at x -38..-32): found 12-11, the electronics had been missing from the travel check
THIN, YT, TIEG, ZCAB = (-62.0, 62.0), 142.3, (-42.0, -28.0, 144.0), 1212.0      # x range and inner y of the thin +Y wall; groove for the tie heads; cables end below ZCAB at the hard stop
NEAR = (62.0, 91.0, 136.0)                                           # +Y x 62..91: cables to 134
PADS = {1: {-74.0: 131.5, 82.0: 135.2}, -1: {-40.0: 131.5, 82.0: 131.5}} if OPT.TIERSCREWS == 'two' else {1: {82.0: 135.2}, -1: {82.0: 131.5}}      # 12-16 night simplify: one screw per side per tier seam (x 82)      # seam screws: side -> x: inner |y| of the tongue pad. On +Y the rear one sits behind the cables, the front one is a flat M4x10 (its tip stays 2 clear)
LO = (131.5, 139.7); CSK = (1, 82.0)
SMA_DHOLE = (6.6, 6.2)   # review 12-14: flat 6.0 -> 6.2 (std bulkhead flats ~5.8-5.97 + print undersize); file round if the BOOBRIE part has no flats                                                # Wi-Fi bulkhead D-hole on the +Y rail bracket: d, flat-to-far-edge (std panel hole 0.256 / 0.235 in + 0.1 for print)
# +Y wall stiffening (12-12, FEA_NOTES_1212 'p1'; user gate 25 N touch to the gusset screw heads): inner face stepped in where the swept cables allow
# (2.3 to the swept envelope, light.carriage_ctx) and the +Y side 1.5 thicker OUTWARD at x -70..91 (carriage collar +Y inner face moved to |y| 150.5: 2.0 gap).
# Printed solid over zone A2 (+Y side, x -110..114.5, y >= 60, full height): slicer modifier (print_files.py).
STEPY = [(-70.0, -62.0, 133.5), (-62.0, -54.0, 137.5), (-54.0, -42.0, 140.3), (50.0, 62.0, 137.7)]
OUTY = (-70.0, 91.0, 1.5)
TONGY = (145.5, 145.9)                                               # Codex C02 (12-13): +Y thin-lap tongue outer y / mating recess in the next tier. Was 144.3 / 144.7: the tie groove (to y 144) left a 0.30 fin. Now 1.5 (LESSONS E2); the next tier's outer skin there 145.9..148.5 = 2.6 (OUTY band)
PT = 4.75                                                            # 5052 .187 (SCS stock .125/.187/.250; .160 and .190 are not sold, Astra 12-11, LESSONS D24)
XP = X1 - PT                                                         # front panel 5052 .187; its back face. No side flanges: the moving nut keepers reach x 108.4 at |y| 105.7..116.3
FT = 4.75
XF = XP - FT                                                         # foot bracket 5052 .187
PZ = (336.0, ZT)
EAR_X, EAR_Z, EAR_Y = 82.0, (300.0, 320.0), (142.0 - FT, 142.0)
TOP_SLOT = (5.5, 8.0)      # 12-15 REVIEW_a2a6 S5: 4.5 -> 5.5 wide (y float +-0.5 for tier_3 PETG shrink), square-ended as in Onshape 'a6 slot'; heads ISO 7380-2 (dc 9.4) or + DIN 125 M4 washer. Earlier, 12-15 review A6: front-panel top holes (+-128, 1226) = vertical slots 4.5 x 8 (panel is located by the 2 countersunk bottom screws 880 below; 0.1 float was too little)
CSK_SCS = (8.0, 4.04)      # 12-15 review A5: front-panel bottom countersinks = SendCutSend chart M4 (major 8.0, hole 4.04); ISO 10642 heads may sit up to 0.48 proud: deepen by hand with a 90 deg bit if so
PY, FL, FLZ = 103.5, 25.0, (364.0, 1188.0)                           # panel half width below z 1202.5 (moving nut keepers start at |y| 105.7), depth and z range of its two stiffening flanges (nothing moving beyond x 79.2 there)
C4_XZ, RAIL_X, PANEL_TOP = [(10.0, 1208.0), (45.0, 1208.0)], (-5.0, 50.0), [(128.0, 1226.0)]      # C4 taps between the cap screws (z 1196) and the coax lid (z 1220)
CY = 118.2                                                            # +Y bosses stop here: the Wi-Fi coax and its lid reach |y| 117.5 in the path of tier 3 (review 2). A tongue on the +Y LED rail fills the gap to C4
LINK_Y, LINK_Z = (30.0, 106.0), 1236.0
FOOT_P2 = [(85.0, 346.0)]
TABX, TABZ, ARMZ = 46.35, (119.0, 154.2), (150.0, 150.0 + FT)     # lift end angle face x 46.35 (M8x22 at |y| 80, z 130.95)


def both(n): return n + n.mir()


def tier(i):
    z0, z1 = Z[i]
    off = lambda d, a, b: rrect(X0 + d, X1 - d, HY - d, RR - d, max(RF - d, 0.0), a, b)
    w = wall(z0, z1); add, cut = [], []
    if i < 2: w = w + (off(MID + 0.2, z1 - 1, z1 + TONG) - bore(z1 - 2, z1 + TONG + 1) - Box(0, X1 + 1, -WI, WI, z1 - 2, z1 + TONG + 1))      # inner half of the wall reaches up into the next tier, all round
    if i < 2: w = w + Box(*THIN, YT, TONGY[0], z1 - 1, z1 + TONG) - Box(TIEG[0], TIEG[1], 140.0, TIEG[2], z1 - 2, z1 + TONG + 1)      # thin lap where the cables pass (tongue y 142.3..145.5, 1.5 left over the tie groove)
    if i >= 0: w = w - usum([Box(THIN[0] - 0.4, THIN[1] + 0.4, 140.0, TONGY[1] - 0.75 * k, z0 - 1, z0 + TONG + GAP + 0.75 * k) for k in range(4)])      # 12-16: tier 1 too (seat for the skirt tongue)
    if i >= 0: w = w - usum([off(MID - 0.2, z0 - 1, z0 + TONG + GAP)] + [off(MID - 0.2 - 0.15 * k, z0 - 1, z0 + 0.15 * (5 - k)) for k in range(1, 5)] + [off(MID - 0.2 + 0.75 * k, z0, z0 + TONG + GAP + 0.75 * k) for k in range(1, 14)])      # its seat; 45 deg above
    for q, x, yi in [(q, x, yi) for q in PADS for x, yi in PADS[q].items()]:
        sd = (lambda n: n) if q > 0 else (lambda n: n.mir()); flat = (q, x) == CSK; t_ = LO[1] - yi
        if i < 2:                                                    # tongue up into the next tier; 45 deg under side
            add.append(sd(Prism([(WI + 0.5, z1 - 8.5), (WI + 0.5, z1 + TONG), (yi, z1 + TONG), (yi, z1 - 8.5 + WI + 0.5 - yi)], 'x', x - 9, x + 9)))
            cut.append(sd(Cyl('y', (x, z1 + 7.5 + GAP), yi - 1, HY - MID, PILOT)))
        if i > 0:
            cut.append(sd(Cyl('y', (x, z0 + 7.5), HY - MID - 1, HY + OUTY[2] + 1, HOLE) + (usum(Cyl('y', (x, z0 + 7.5), HY - 0.8 - 0.4 * k, HY + OUTY[2] + 1, 9.2 - 0.8 * k) for k in range(7)) if flat else Cyl('y', (x, z0 + 7.5), HY - REC['dep'], HY + OUTY[2] + 1, REC['d']))))      # 12-12: cut through the +Y outward band
    if i == 0:                                                       # 12-16: screws down the seam into the skirt tongue pads, as the tier seams
        for q, x in [(q, x) for q in SKIRT_PADS for x in SKIRT_PADS[q]]:
            sd = (lambda n: n) if q > 0 else (lambda n: n.mir())
            cut.append(sd(Cyl('y', (x, z0 + 7.5), HY - MID - 1, HY + OUTY[2] + 1, HOLE) + Cyl('y', (x, z0 + 7.5), HY - REC['dep'], HY + OUTY[2] + 1, REC['d'])))
    if i == 0:                                                       # foot bracket ears: 2 screws a side, in a pocket where the wall is 3 thick
        w = w - both(Prism([(THICK[2] - 1, z0 - 1), (HY - T, z0 - 1), (HY - T, 333.0), (THICK[2] - 1, 345.0)], 'x', 64.0, 104.0))
        for z in EAR_Z:
            add.append(both(Prism([(144.5, z - 9), (142.5, z - 9), (142.5, z + 9), (144.5, z + 11.3)], 'x', EAR_X - 10, EAR_X + 10)))      # 12-13 gaps.py: pad face 142.2 -> 142.5, 0.5 off the frozen foot bracket ear (y 142.0): tier_1 lowers past it (sliding fit)
            cut.append(both(Cyl('y', (EAR_X, z), 140, HY + OUTY[2] + 1, HOLE) + Cyl('y', (EAR_X, z), HY - REC['dep'], HY + OUTY[2] + 1, REC['d'])))      # 12-12: through the +Y band
    if i == 2:
        w = w - Box(X0 + T, -90.0, -118.0, 118.0, 1226.0, ZT + 1)      # e-stop frame and rear shroud stand here: rear wall 3 thick
        a, b = XP - 10.0, XP                                         # 2 corner blocks for the panel's wide top; |y| >= 120.5 so the tier can slide on from behind past the C4 brackets
        add += [Prism([(120.5, 1202.0), (144.5, 1178.0), (144.5, ZT), (120.5, ZT)], 'x', a, b).mir(), Box(a, b, 120.5, 144.5, 1212.0, ZT)]      # +Y: flat underside above the cables
        cut += [both(Cyl('x', (y, z), a - 1, b + 1, PILOT)) for y, z in PANEL_TOP]
        for x, z in C4_XZ:                                           # side bosses to the C4 up-legs, head seat |y| 117.4 in a d10.6 bore from outside
            add.append((Cyl('y', (x, z), CY, 144.5, 15.0) - Box(x - 9, x + 9, 110, 150, z - 9, 1204.0)) + (Cyl('y', (x, z), 111.4, 144.5, 15.0) + Prism([(121.0, z - 7.0), (144.5, z - 30.5), (144.5, z)], 'x', x - 4, x + 4)).mir())      # +Y: flat underside at z 1204, the cables pass below
            cut.append(both(Cyl('y', (x, z), 110, 150, HOLE)) + Cyl('y', (x, z), CY + 3.1, 150, REC['d']) + Cyl('y', (x, z), 117.4, 150, REC['d']).mir())
        for y in LINK_Y: cut += [Cyl('x', (y - 0.9, LINK_Z), X0 - 1, X0 + T + 1, HOLE), Cyl('x', (y + 0.9, LINK_Z), X0 - 1, X0 + T + 1, HOLE), Box(X0 - 1, X0 + T + 1, y - 0.9, y + 0.9, LINK_Z - HOLE / 2, LINK_Z + HOLE / 2)]      # slots: the tier must not push on the camera shroud
    return w + usum(add) - usum(cut)


def tier1_seat_tool():
    """12-17 Onshape port only: what the 12-16 skirt change cuts from tier 1 (its seat for the skirt tongue, 45 deg above, and the 2 skirt screw holes + recesses).
    The live Onshape tier_1 predates the skirt; the port builds this as a tool body and subtracts it (tier_1 old - tool == tier_1 new, checked)."""
    z0, z1 = Z[0]; off = lambda d, a, b: rrect(X0 + d, X1 - d, HY - d, RR - d, max(RF - d, 0.0), a, b)
    t = usum([Box(THIN[0] - 0.4, THIN[1] + 0.4, 140.0, TONGY[1] - 0.75 * k, z0 - 1, z0 + TONG + GAP + 0.75 * k) for k in range(4)])
    t = t + usum([off(MID - 0.2, z0 - 1, z0 + TONG + GAP)] + [off(MID - 0.2 - 0.15 * k, z0 - 1, z0 + 0.15 * (5 - k)) for k in range(1, 5)] + [off(MID - 0.2 + 0.75 * k, z0, z0 + TONG + GAP + 0.75 * k) for k in range(1, 14)])
    for q, x in [(q, x) for q in SKIRT_PADS for x in SKIRT_PADS[q]]:
        sd = (lambda n: n) if q > 0 else (lambda n: n.mir())
        t = t + sd(Cyl('y', (x, z0 + 7.5), HY - MID - 1, HY + OUTY[2] + 1, HOLE) + Cyl('y', (x, z0 + 7.5), HY - REC['dep'], HY + OUTY[2] + 1, REC['d']))
    pads = usum(both(Prism([(144.5, z - 9), (142.5, z - 9), (142.5, z + 9), (144.5, z + 11.3)], 'x', EAR_X - 10, EAR_X + 10)) for z in EAR_Z)      # tier() adds the ear pads after the seat cut
    return (t - pads) & Box(X0 - 2, X1 + 2, -HY - 2, HY + 2, z0 - 0.5, z0 + 40.0)      # trimmed to tier 1's foot (the 45 deg steps stop inside the wall)


def skirt():
    """12-16 (main, option b): printed skirt under tier 1, z 262..281.6, the tier wall continued down. Its inner half rises 15 into a seat in tier 1
    (the tier seam), with 2 M4 down the tier pads (+Y x -74, -Y x -40). Screwed to tier 1 on the bench, it goes on and off with it (self-retained).
    Thinned to 3 in the foot-bracket ear pockets (x 64..104) like tier 1, no tongue there (the ear plate is at |y| 137.25..142)."""
    z0, z1 = ZS, ZB - GAP
    off = lambda d, a, b: rrect(X0 + d, X1 - d, HY - d, RR - d, max(RF - d, 0.0), a, b)
    w = wall(z0, z1) + (off(MID + 0.2, z1 - 1, z1 + TONG) - bore(z1 - 2, z1 + TONG + 1) - Box(0, X1 + 1, -WI, WI, z1 - 2, z1 + TONG + 1))
    w = w + Box(*THIN, YT, TONGY[0], z1 - 1, z1 + TONG) - Box(TIEG[0], TIEG[1], 140.0, TIEG[2], z1 - 2, z1 + TONG + 1)
    w = w - both(Prism([(THICK[2] - 1, z0 - 1), (HY - T, z0 - 1), (HY - T, 333.0), (THICK[2] - 1, 345.0)], 'x', 64.0, 104.0)) - both(Box(63.0, 105.0, 125.0, HY - T, z1 - 2, z1 + TONG + 1))
    add, cut = [], []
    for q, x, yi in [(q, x, yi) for q in SKIRT_PADS for x, yi in SKIRT_PADS[q].items()]:
        sd = (lambda n: n) if q > 0 else (lambda n: n.mir())
        add.append(sd(Prism([(WI + 0.5, z1 - 8.5), (WI + 0.5, z1 + TONG), (yi, z1 + TONG), (yi, z1 - 8.5 + WI + 0.5 - yi)], 'x', x - 9, x + 9)))
        cut.append(sd(Cyl('y', (x, z1 + 7.5 + GAP), yi - 1, HY - MID, PILOT)))
    return w + usum(add) - usum(cut)


ESTOP_C, ESTOP_N, ESTOP_E1 = (-99.415, 70.0, 1301.025), (-0.7071068, 0.0, 0.7071068), (-0.7071068, 0.0, -0.7071068)      # ring centre (mid of its 2 faces in the Onshape lift asm; the mesh mean was 0.2 off) / face normal / down-rear in-plane axis
ESTOP_PLATE = dict(e1=(-39.0, 23.0), e2=(-29.0, 29.0), t=1.0, bore=22.4, r=3.0)      # bore = the ring's d22.4
_EP = {}
def estop_plate_cq():
    """12-16 night, USER-approved via main ("u can replace the yellow ring ... i dont care abt yellow"): replaces the frozen lift's 1.0 yellow printed e-stop ring (OD 48)
    with a 1.0 face plate over the visible e-stop bracket face (60 x 65 between its bends, inset 1 from them), same d22.4 bore, under the same e-stop nut:
    the stack stays 4.75 + 1.0 (<= 6). Single colour, black until the body scheme is picked. Region check 12-16: only the bracket face behind and the e-stop body at the bore touch it (as the ring)."""
    import cadquery as cq
    E = ESTOP_PLATE; c = cq.Vector(*ESTOP_C); n = cq.Vector(*ESTOP_N); e2 = cq.Vector(0, 1, 0)
    pl = cq.Plane(origin=c - n * (E['t'] / 2), xDir=e2, normal=n)      # local x = +y, local y = n x e2 = ESTOP_E1
    a0, a1 = E['e1']; b0, b1 = E['e2']
    w = cq.Workplane(pl).center((b0 + b1) / 2, (a0 + a1) / 2).rect(b1 - b0, a1 - a0).extrude(E['t']).edges(cq.selectors.ParallelDirSelector(n)).fillet(E['r'])
    return w.cut(cq.Workplane(pl).circle(E['bore'] / 2).extrude(E['t']))
def estop_plate():
    if 'm' not in _EP:
        v, t = estop_plate_cq().val().tessellate(0.05); _EP['m'] = (np.array([[p.x, p.y, p.z] for p in v]), np.array(t))
    return Ext(estop_plate_cq, _EP['m'])


def bore(z0, z1):
    """inside of the tier wall: 9 at the sides and front, 7 at the rear (gussets and drag chain reach x -98.5)"""
    b = rrect(X0 + WR, X1 - WT, HY - WT, RR - WT, RF - WT, z0, z1) - Box(*THICK, z0 - 1, z1 + 1).mir() - Box(NEAR[0], NEAR[1], NEAR[2], 140.0, z0 - 1, z1 + 1) + both(Box(-99.8, -85.0, 112.0, 129.1, z0, z1))      # + groove for the gusset corners
    zt = min(z1, ZCAB)
    if z0 < zt: b = b + Box(*THIN, 137.0, YT, z0, zt) + Box(TIEG[0], TIEG[1], 140.0, TIEG[2], z0, zt)
    if z1 > ZCAB: b = b - Box(*THICK, max(z0 - 1, ZCAB), z1 + 1)      # full thickness again above the cables
    return b - usum([Box(a, c, y, 146.0, z0 - 1, z1 + 1) for a, c, y in STEPY])      # +Y stepped inner face (12-12)


def wall(z0, z1):
    """plain tier wall with the thin front lips"""
    if OPT.SMOOTH == 'r7':      # r7 smoothing (user 12-17 item 1): R3 on the front lip ends, the +Y band's ends fully rounded
        lip = both(Box(X1 - 3.0, X1 + 1.0, LIP - 1.0, LIP + 3.0, z0 - 1, z1 + 1) - Cyl('z', (X1 - 3.0, LIP + 3.0), z0 - 2, z1 + 2, 6.0))
        band = Prism([(OUTY[0], HY - 0.01), (OUTY[1], HY - 0.01), (OUTY[1], HY + OUTY[2]), (OUTY[0], HY + OUTY[2])], 'z', z0, z1, [0.0, 0.0, OUTY[2] - 0.01, OUTY[2] - 0.01])
        return rrect(X0, X1, HY, RR, RF, z0, z1) - bore(z0 - 1, z1 + 1) - Box(0, X1 + 1, -LIP, LIP, z0 - 1, z1 + 1) - Box(THICK[1], X1 - T, -WI, WI, z0 - 1, z1 + 1) - lip + band
    return rrect(X0, X1, HY, RR, RF, z0, z1) - bore(z0 - 1, z1 + 1) - Box(0, X1 + 1, -LIP, LIP, z0 - 1, z1 + 1) - Box(THICK[1], X1 - T, -WI, WI, z0 - 1, z1 + 1) + Box(OUTY[0], OUTY[1], HY - 0.01, HY + OUTY[2], z0, z1)      # +Y 1.5 outward (12-12)


def tube3():
    """the 3 tiers apart, plain laps, for FEA with the seams held only by their screws"""
    off = lambda d, a, b: rrect(X0 + d, X1 - d, HY - d, RR - d, max(RF - d, 0.0), a, b); R = []
    for i, (z0, z1) in enumerate(Z):
        w = wall(z0, z1)
        if i < 2: w = w + (off(MID + 0.2, z1 - 1, z1 + TONG) - bore(z1 - 2, z1 + TONG + 1) - Box(0, X1 + 1, -WI, WI, z1 - 2, z1 + TONG + 1))
        if i < 2: w = w + Box(*THIN, YT, 144.3, z1 - 1, z1 + TONG) - Box(TIEG[0], TIEG[1], 140.0, TIEG[2], z1 - 2, z1 + TONG + 1) + usum(n if q > 0 else n.mir() for q in PADS for x, yi in PADS[q].items() for n in [Box(x - 9, x + 9, yi, 142.2, z1 - 4, z1 + TONG)])
        if i > 0: w = w - off(MID - 0.2, z0 - 1, z0 + TONG + GAP) - Box(THIN[0] - 0.4, THIN[1] + 0.4, 140.0, 144.7, z0 - 1, z0 + TONG + GAP)
        if i == 0: w = w - both(Box(64.0, 104.0, THICK[2] - 1, HY - T, ZB - 1, 336.0)) + both(Box(EAR_X - 10, EAR_X + 10, 142.5, 145.0, 291.0, 331.0))
        if i == 2: w = w + both(usum([Cyl('y', (x, z), 111.4, 144.5, 15.0) for x, z in C4_XZ])) + both(Prism([(120.5, 1202.0), (144.5, 1178.0), (144.5, ZT), (120.5, ZT)], 'x', XP - 10, XP))
        R.append(w)
    return R


def tube():
    """the 3 tiers as one plain shell, with the C4 bosses and the ear pads: FEA only (load sharing with the foot bracket)"""
    w = wall(ZB, ZT) - both(Box(64.0, 104.0, THICK[2] - 1, HY - T, ZB - 1, 336.0))
    return w + both(usum([Cyl('y', (x, z), 111.4, 144.5, 15.0) for x, z in C4_XZ] + [Box(EAR_X - 10, EAR_X + 10, 142.5, 145.0, 291.0, 331.0)]))


def panel():
    """5052 .187, powder coated, 913.5 tall (SCS coating limit 914), 207 wide with two 25 mm flanges bent back (about 15x as stiff as the flat sheet); the top 47 is 269 wide, above the moving parts, and closes the slot ends"""
    w = Box(XP, X1, -PY, PY, *PZ) + both(Box(X1 - FL, X1, PY - PT, PY, *FLZ)) + Box(XP, X1, -134.6, 134.6, 1202.5, ZT) - Box(XP - 1, X1 + 1, -72.5, 72.5, ZT - 9.5, ZT + 1)
    slot = lambda y, z: Box(XP - 1, X1 + 1, y - TOP_SLOT[0] / 2, y + TOP_SLOT[0] / 2, z - TOP_SLOT[1] / 2, z + TOP_SLOT[1] / 2)      # 12-15 S5: square-ended, matches Onshape (was obround here)
    return w - usum([both(slot(y, z)) for y, z in PANEL_TOP] + [both(Cyl('x', (y, z), XP - 1, X1 + 1, 4.5)) for y, z in FOOT_P2])


def foot():
    """5052 .187, one piece: front plate, 2 arms back to the lift's front end-angle screws, 2 side ears for the bottom tier (sharp-corner model; bends in Onshape)"""
    p = Box(XF, XP, -103.5, 103.5, ARMZ[0], 356.0)
    s = Box(XF, XP, 88.0, EAR_Y[1], 133.5, 158.0) + Box(XF, XP, 83.0, 90.0, 139.0, 158.0) + Box(68.0, XP, *EAR_Y, 133.5, 158.0) + Box(68.0, 98.0, *EAR_Y, 133.5, 330.0)      # above the arm supply wires (z 131.6), under the gussets (z 162.1 at the low stop)
    s = s + Box(TABX, XP, 52.0, 80.0, *ARMZ) + Prism([(52.0, ARMZ[1]), (80.0, ARMZ[1]), (80.0, 143.0), (92.0, 143.0), (92.0, TABZ[0]), (80.4, TABZ[0]), (69.9, 133.0), (52.0, 133.0)], 'x', TABX, TABX + FT)      # 12-15 review A3: tab bottom squared at z 133 (was 141 at y 52 -> 13.75 flange < SCS .187 min 20.27; now >= 21.75), arm wires z 131.6 keep 1.4; arms inboard of |y| 80: 21 of plate is left beside each arm bend to carry the side link (review M3)
    c = [both(Cyl('x', (80.0, 130.95), TABX - 1, TABX + FT + 1, M8))]
    c += [both(Cyl('x', (y, z), XF - 1, XP + 1, TAP4)) for y, z in FOOT_P2] + [both(Cyl('y', (EAR_X, z), 136, 143, TAP4)) for z in EAR_Z]
    c += [both(Box(XF - 1, XP + 1, a, a + 3.0, 138.0, 161.8)) for a in (49.0, 80.0)]      # bend reliefs beside each arm, 11.6 deep as SCS asks for .187 (confirm in Onshape)
    c += [Box(XF - 1, XP + 1, -49.0, 49.0, 138.0, 169.1)]      # 12-15 REVIEW_a2a6 S4 (Onshape 's4 notch'): tongue between the arms up to z 169.1 = 14.55 flat from the merged arm-bend centreline (was z 150, 4.5 past it)
    return p + both(s) - usum(c)


def _bores(w, which):
    """cut the 3 camera screw bores again after the union: the plug and the frame had filled the 2 lower ones"""
    import cadquery as cq, cams
    for n, p, d in cams.screws():
        if which in n:
            v, o = cq.Vector(*map(float, d)), cq.Vector(*map(float, p)); w = w.cut(cq.Workplane(obj=cq.Solid.makeCylinder(1.5, 4.0, o, v))).cut(cq.Workplane(obj=cq.Solid.makeCylinder(2.25, 75.0, o, v * -1.0)))      # Codex V11 12-13: d2.4 -> d3.0 (the ELP drawing gives the holes on a 33.5..33.8 square, params_lift 830, vs the 34 modelled); then the d4.5 driver bore back out (12-13: the V11 edit had commented it out, splash6 tools row)
    return w


def estop_frame():
    """frame round the lift's e-stop: 2 cheeks with 45 deg tops, rear plate and a link down to tier 3. Its own black print again (review 2, confirmation): merged with the rear shroud, neither it nor the camera unit could be fitted. Replaces the 2 bezels"""
    pr = [(-116.5, 1250.3), (-58.5, 1250.3), (-58.5, 1341.5), (-64.0, 1341.5), (-116.5, 1289.0)]
    w = Prism(pr, 'y', 32.0, 39.4) + Prism(pr, 'y', 100.6, 113.0) + Box(-116.5, -112.5, 32.0, 113.0, 1250.3, 1279.0) + Box(-116.5, -98.4, 32.0, 113.0, 1250.3, 1254.0)
    w = w - Box(-117.0, -112.0, 39.3, 100.7, 1258.0, 1280.0)      # room to lower it past the lift's e-stop bracket (review 2)
    w = w + Box(-104.6, -98.4, 26.0, 113.0, 1231.0, 1251.4)
    w = w - Box(-64.1, -58.0, 31.0, 37.2, 1249.0, 1343.0) - Box(-64.1, -58.0, 107.8, 114.0, 1249.0, 1343.0)      # the crown's corner radii; 12-13 gaps.py: notches 1.0 bigger, the crown lowers past the frame: 0.19 -> 0.54 (sliding fit >= 0.5), crown untouched
    w = w - usum(Cyl('x', (y, LINK_Z), -106, -97, PILOT) for y in LINK_Y)
    return w - usum(Cyl('x', (y, z), -117.0, -105.0, PILOT) for y, z in BLANK_SCREWS)      # 12-17: blank kept for looks (user 'up to u', option c not possible: the frame's tongue hangs 20 into tier 3, so it is lowered in, and the cut-out is what clears the e-stop bracket)


EAR_PAD_Y = 142.5      # tier_1 ear pad face (12-13 gaps.py: 0.5 off the foot bracket ear at 142.0); fea_joint / fea_tube tie here
ESTOP_BLANK, BLANK_SCREWS = (-119.7, -116.8, 33.0, 112.0, 1255.0, 1281.0), [(35.7, 1268.0), (106.8, 1268.0)]
def estop_blank():      # 12-13 gaps.py: 0.2 further back, 0.3 off the frame's rear plate (x -116.5) instead of 0.1
    """F8 (splash audit 12-12): closes the e-stop frame's rear cut-out (y 39.3..100.7, z 1258..1279) once the frame is in; 2 x M4x10 from behind into the cheeks"""
    x0, x1, y0, y1, z0, z1 = ESTOP_BLANK; return Box(x0, x1, y0, y1, z0, z1) - usum(Cyl('x', (y, z), x0 - 1, x1 + 1, HOLE) for y, z in BLANK_SCREWS)


_M = None
def _mesh(n):
    global _M
    if _M is None: _M = {p['name']: p for p in pickle.load(open(os.path.join(ENC, 'column_v2/cache/fixed.pkl'), 'rb'))}
    return _join(*[(np.asarray(p['P'], float), np.asarray(p['T'])) for k, p in _M.items() if k.startswith(n)])


def _join(*m):
    P, Tt, o = [], [], 0
    for p, t in m: P.append(p); Tt.append(t + o); o += len(p)
    return np.vstack(P), np.vstack(Tt)


def _col():
    sys.path[:0] = [os.path.join(ENC, 'column_v2'), os.path.join(ENC, 'column_v2/crown_int')]
    import col
    if not getattr(col.rear_bay, 'r7', False): col.rear_bay = _rear_bay(col)
    return col
def _rear_bay(K):
    """r7 smoothing (user 12-17 '1-3 is fine', item 7): the rear camera bay with its top edges R10 like its vertical edges (was R20 top over R10
    vertical: the R10 ran out to a point on the R20). Equal radii end in a ball corner. Same box, view volume and shell as column_v2/col.rear_bay."""
    import cadquery as cq
    def rear_bay(inner=False):
        N = K.NOTCH; xo = K.CAM_R['lens'][0] - K.POD['gap'] - K.POD['t']; ya, yb = K.POD['y_rear']; r = N['bay_r']
        o = K.box((xo, K.CX0 + 20.0), (ya, yb), (N['pod_z0'], K.CZ1)).edges('|Z and <X').fillet(r)
        o = o.edges(cq.selectors.BoxSelector((xo - 1, ya - 1, K.CZ1 - 0.1), (K.CX0 + 19.0, yb + 1, K.CZ1 + 0.1))).fillet(r)
        if inner: return o.cut(o.faces('<Z or >X').shell(-(K.POD['t'] if inner is True else inner)))
        return o.faces('<Z or >X').shell(-K.POD['t'])
    rear_bay.r7 = True; return rear_bay


# F7 splash (SPLASH_DUST_AUDIT, coordinator 12-12): the crown's straight wall slots become louvers rising inward at CL_A. Throat CL_W normal to the slot,
# rib CL_R, through the 2.5 wall (CY_OUT .. CY_IN). A drop falling >= atan(1/cos a - tan a) = 28.5 deg below horizontal hits the rib (rule 30).
CL_A, CL_W, CL_R = 33.0, 2.5, 1.0
CY_OUT, CY_IN = 152.0, 149.5                      # crown side wall outer / inner |y| (prop.CHY, WALL_IN)
SPK_C, SPK_R = (0.0, 1312.25), 30.0               # LS1 FRS 7 centre (x, z) and the open radius: gasket id 61 / 2 less 0.5 (cav_r5n), so every exit faces the cone
VENT_F = ((-22.25, 22.25), (1292.25, 1332.25))     # +Y vent: today's slot field (8 x 2.5 x 40, prop.slot_field(+1)), same outline
OLD_FIELD = ((-23.0, 23.0), (1291.5, 1333.0))     # today's slot fields, filled before the louvers are cut
GRILLE_TODAY = 8 * ((40.0 - 2.5) * 2.5 + math.pi * 1.25 ** 2)      # 789 mm2 through the wall, each side
MIC_PORTS = [(33.0 * i, 33.0 * j) for i in (1, -1) for j in (1, -1)]
MIC_DISC = dict(d=9.8, t=1.0, step=(5.4, 0.5), hole=3.0, vent=0.20, vent_d=9.4, seat_d=10.2, seat=1.2, lead=0.6, ring=(2.0, 3.5, 1.5))      # lead: 45 deg lead-in chamfer at the seat mouth
# mic vent (electrical 12-12): Gore AVP4345.09.4 (Gore direct; vendor exception pending the user), vent OD 9.4, active d5.0, 0.20 thick (MIC_VENT.md); its adhesive ring is stuck to the disc's roof-side face, membrane up toward the port.
# It sits in a d10.2 x 1.2 seat under the roof (1.3 of the 2.5 roof left), under a PETG mic_disc d9.8 x 1.0 (0.2 radial play): vent 0.20 + disc 1.0 = 1.2, so the disc is flush with the roof underside
# and today's foam ring (OD6/ID3, 4.0 -> 1.8 (4 mm EVA, crown r4 s.10.8) between the board port face and the roof underside) now presses on the disc. ring = drip ring id/od radius and height on the roof
ROOF_IN, ROOF_TOP = 1357.5, 1360.0
LS1_HEADS, LS1_POCKET = [(-26.69, 1285.56), (26.69, 1338.94)], dict(d=10.0, depth=1.0)      # LS1 screw heads (crown agent 12-12, via the coordinator): r 37.75 from SPK_C, pocket inner edge r 32.75 (2.75 outside the louvers)


def crown_rows(sign):
    """[(x0, x1, zb)]: zb = slot bottom at the outer face; the slot rises inward. -Y: inside the LS1 gasket circle, +Y: inside today's vent outline"""
    a = math.radians(CL_A); hv, rise, pv = CL_W / math.cos(a), (CY_OUT - CY_IN) * math.tan(a), (CL_W + CL_R) / math.cos(a); out = []
    if sign < 0:
        (cx, cz), R = SPK_C, SPK_R; zb = cz - R - rise + 1.4
        while zb + rise + hv <= cz + R:
            if zb + rise >= cz - R:
                dz = max(abs(zb + rise - cz), abs(zb + rise + hv - cz)); h = math.sqrt(R * R - dz * dz) - 0.5
                if h > 2.5: out.append((cx - h, cx + h, zb))
            zb += pv
    else:
        (x0, x1), (z0, z1) = VENT_F; zb = z0
        while zb + rise + hv <= z1 + rise: out.append((x0, x1, zb)); zb += pv
    return out


def crown_louver(sign, x0, x1, zb, e=0.3):
    """one slot, as a prism along x; (y, z) parallelogram from e outside the skin to e past the inner face"""
    t = math.tan(math.radians(CL_A)); hv = CL_W / math.cos(math.radians(CL_A)); yo, yi = sign * (CY_OUT + e), sign * (CY_IN - e)
    zo, zi = zb - e * t, zb + (CY_OUT - CY_IN + e) * t
    return Prism([(yo, zo), (yo, zo + hv), (yi, zi + hv), (yi, zi)], 'x', x0, x1)


def crown_vent_table():
    """free area at the throat (normal to the slot) per crown field against the floors"""
    R = []
    for sign, name, fl in ((-1, '-Y speaker grille (LS1)', max(GRILLE_TODAY, 1500.0)), (1, '+Y vent', GRILLE_TODAY)):
        rows = crown_rows(sign); R.append(dict(field=name, rows=len(rows), area_mm2=round(sum(CL_W * (b - a) for a, b, _ in rows)), floor_mm2=round(fl), today_mm2=round(GRILLE_TODAY)))
    return R


def crown_splash(c):
    """F7 on the crown solid: fill the straight slots, cut the louvers, mic disc seats under the roof and drip rings round the 4 ports on top"""
    (x0, x1), (z0, z1) = OLD_FIELD
    for sg in (1, -1): c = c.union(Box(x0, x1, min(sg * CY_OUT, sg * (CY_IN - 0.01)), max(sg * CY_OUT, sg * (CY_IN - 0.01)), z0, z1).cq())
    for sg in (1, -1):
        for a, b, zb in crown_rows(sg): c = c.cut(crown_louver(sg, a, b, zb).cq())
    for x, z in LS1_HEADS: c = c.cut(Cyl('y', (x, z), -CY_IN - LS1_POCKET['depth'], -CY_IN + 0.3, LS1_POCKET['d']).cq())      # into the inner -Y face; 1.5 of the 2.5 wall stays
    d = MIC_DISC; r0, r1, h = d['ring']
    for x, y in MIC_PORTS:
        c = c.cut(Cyl('z', (x, y), ROOF_IN - 0.5, ROOF_IN + d['seat'], d['seat_d']).cq())
        import cadquery as cq; L = d['lead']; c = c.cut(cq.Workplane('XY').add(cq.Solid.makeCone(d['seat_d'] / 2 + L + 0.5, d['seat_d'] / 2, L + 0.5, cq.Vector(x, y, ROOF_IN - 0.5), cq.Vector(0, 0, 1))))      # lead-in 0.6 x 45 deg: a disc laid on its foam ring by eye (+-0.6) is picked up as the crown lowers (a location aid only, nothing holds it)
        c = c.union((Cyl('z', (x, y), ROOF_TOP - 0.5, ROOF_TOP + h, 2 * r1) - Cyl('z', (x, y), ROOF_TOP - 1.0, ROOF_TOP + h + 1, 2 * r0)).cq())
        c = c.cut(Cyl('z', (x, y), ROOF_IN - 1.0, ROOF_TOP + h + 1, 1.5).cq())      # the d1.5 port again, through the ring
    return c


def mic_disc(x=MIC_PORTS[0][0], y=MIC_PORTS[0][1]):
    """PETG spacer under the mic vent, in place in the seat at port (x, y): d5.4 x 0.5 step on the roof side (the vent's adhesive ring is stuck to this face, membrane up toward the port), d3.0 through to the foam ring"""
    d = MIC_DISC; z0 = ROOF_IN; z1 = z0 + d['t']
    return Cyl('z', (x, y), z0, z1, d['d']) - Cyl('z', (x, y), z1 - d['step'][1], z1 + 1.0, d['step'][0]) - Cyl('z', (x, y), z0 - 1.0, z1 + 1.0, d['hole'])


def _crown():
    """crown r3 (ci_r3.crown_new) + the handle on it, one print; F7 louvers and mic seats (crown_splash)"""
    K = _col(); import ci_r3
    K.RING_TIES = dict(K.RING_TIES, x=()); c, h = ci_r3.crown_new(), K.handle(); return crown_splash(_bay_blend(c).union(h))
def _bay_blend(c):
    """r7 smoothing item 7: blend the rear camera bay into the crown's rear face and top round (6 mm; 4 if 6 does not build clean)"""
    import cadquery as cq
    E = c.edges(cq.selectors.BoxSelector((-121.5, -36.0, 1301.0), (-117.0, 36.0, 1362.0))).vals()
    for r in (6.0, 4.0):
        try:
            d = c.newObject(E).fillet(r)
            if d.val().isValid(): _bay_blend.r = r; return d
        except Exception: pass
    raise RuntimeError('crown bay blend failed')


def rail_tongue():
    """spacer between C4 +Y and the 2 +Y bosses of tier 3, part of the +Y LED rail, which goes on after tier 3 from above"""
    return Box(2.0, 53.0, 111.1, 118.0, 1204.0, 1272.0) + Box(20.0, 43.5, 111.1, 114.6, 1271.0, 1282.0) - usum(Cyl('y', (x, z), 110, 119, 4.6) for x, z in C4_XZ)


def _rail(sg):
    """LED rails (crown internals, printed, not frozen or ordered), r3 without the keeper fingers: they reached into the deleted ring. +Y also carries the Wi-Fi socket bracket on one base"""
    K = _col(); import ci_r3; ci_r3.R2.WR = dict(K.WRAP_RING, x=()); r = ci_r3.R2.rail(sg)
    K.RF_BRK['dhole'] = SMA_DHOLE          # 12-14: bought BOOBRIE B07FKPJ4QQ SMA bulkhead (1/4-36 UNS [E], no drawing): d6.6 / 6.2 flat (6.0 until the s5 review 12-14), was d8.0 / 7.5 (Amphenol 132170 era)
    return r if sg < 0 else r.union(K.rf_bracket()).union(Box(20.0, 43.5, 111.1, 114.6, 1274.0, 1282.0).cq()).union(rail_tongue().cq())


def internals():
    """crown internals that change with the covers (built and exported with them, not counted as covers)"""
    return {'led_rail_+Y': dict(s=Ext(lambda: _rail(1), bb=(-120, 120, 80, 150, 1240, 1330)), mat='PETG white', bed='as today'), 'led_rail_-Y': dict(s=Ext(lambda: _rail(-1), bb=(-120, 120, -150, -80, 1240, 1280)), mat='PETG white', bed='as today')}


def parts():
    P = {f'tier_{i + 1}': dict(s=tier(i), mat='PETG white', bed='standing') for i in range(3)}
    if os.environ.get('COVERS_PORT_TOOL') == '1': P['tier1_seat_tool'] = dict(s=tier1_seat_tool(), mat='tool', bed='-')      # 12-17: Onshape port helper only
    P['skirt'] = dict(s=skirt(), mat='PETG white', bed='flat, tongue up')      # 12-16
    P['front_panel'] = dict(s=panel(), mat='5052 .187 powder coat dark charcoal satin', bed=None)
    P['foot_bracket'] = dict(s=foot(), mat='5052 .187 powder coat dark charcoal satin', bed=None)
    for n in ('+Y', '-Y'): P[f'C4_{n}'] = dict(s=Ext(None, _mesh('C4 crown bracket / handle leg ' + n)), mat='5052 .250 (existing; + 2 M4 taps)', bed=None)
    P['crown'] = dict(s=Ext(_crown, _join(_mesh('C2 crown'), _mesh('H1 carry'))), mat='PETG white', bed='crown bottom down, support under the roof as today')
    P['shroud_front'] = dict(s=Ext(lambda: _col().shroud('top').cut(Box(XP - 0.4, X1 + 0.5, -90.0, 90.0, 1230.0, ZT + 0.4).cq()), _mesh('C2f')), mat='PETG black', bed='as today')
    P['shroud_rear'] = dict(s=Ext(lambda: _bores(_col().shroud('rear').union(_col().rear_plug()), 'rear'), _mesh('C2r')), mat='PETG black', bed='as today')
    P['estop_frame'] = dict(s=estop_frame(), mat='PETG black', bed='cheek down, with support')
    P['estop_blank'] = dict(s=estop_blank(), mat='PETG black', bed='flat')      # 12-17: kept for looks (option b); it closes the visible hole under the e-stop
    P['estop_plate'] = dict(s=estop_plate(), mat='PETG black (body scheme later)', bed='flat')      # 12-16 night: replaces the lift's yellow e-stop ring (user-approved)
    P['mic_disc'] = dict(s=mic_disc(), qty=4, mat='PETG white', bed='flat, step up')      # 4 identical; modelled once at port (+33, +33)
    if OPT.SHROUDS == 'in_crown':
        f, r, c = P.pop('shroud_front')['s'], P.pop('shroud_rear')['s'], P['crown']['s']
        P['crown'] = dict(s=Ext(lambda: c.fn().union(f.fn()).union(r.fn()), _join(c.mesh, f.mesh, r.mesh)), extra=estop_frame(), mat='PETG white + black', bed='NOT PROVEN')
    return P


def screws():
    R = []
    def add(*a): R.append(a)
    for q in (1, -1):
        for i in (1, 2):
            for x in PADS[q]: f = (q, x) == CSK; add(f'tier seam {i} x {x:g} {q:+d}', f'tier_{i + 1} > tier_{i} tongue' + (' (countersunk)' if f else ''), 'M4x10 flat' if f else 'M4x10', (x, q * (HY - (0.8 if f else REC['dep'])), Z[i][0] + 7.5), (0, -q, 0))
        for x in SKIRT_PADS[q]: add(f'skirt seam x {x:g} {q:+d}', 'tier_1 > skirt tongue', 'M4x10', (x, q * (HY - REC['dep']), ZB + 7.5), (0, -q, 0))      # 12-16
        for z in EAR_Z: add(f'tier foot z {z:g} {q:+d}', 'tier_1 > foot_bracket tap', 'M4x10', (EAR_X, q * (HY - REC['dep']), z), (0, -q, 0))
        for x, z in C4_XZ: add(f'tier top x {x:g} {q:+d}', 'tier_3 > C4 tap' if q < 0 else 'tier_3 > rail tongue > C4 tap', 'M4x12' if q < 0 else 'M4x16', (x, q * 117.4 if q < 0 else CY + 3.1, z), (0, -q, 0))
        for y, z in PANEL_TOP: add(f'panel top {q * y:g}', 'front_panel > tier_3', 'M4x12 ISO 7380-2 flanged button head, or ISO 7380-1 + DIN 125 M4 washer (slot 5.5 x 8)', (X1, q * y, z), (-1, 0, 0))
        for y, z in FOOT_P2: add(f'panel bottom {q * y:g}', 'front_panel (SCS M4 countersink 8.0 / 4.04) > foot_bracket tap', 'M4x10 flat', (X1, q * y, z), (-1, 0, 0))
        add(f'foot {q:+d}', 'foot_bracket under the lift end-angle screw', 'M8x22 existing + 1 washer', (TABX + FT, q * 80.0, 130.95), (-1, 0, 0))
        for x in (-12.0, 12.0): add(f'crown {x:g},{q * 80:g}', 'crown + handle > C4 tap', 'M5x12 SHCS + washer', (x, q * 80.0, 1362.5), (0, 0, -1))
        add(f'crown front {q:+d}', 'crown roof > C4 tap', 'M5x12 SHCS + washer', (45.0, q * 80.0, 1360.0), (0, 0, -1))
        for x in (-8.0, 48.0): add(f'LED rail base {x:g} {q:+d}', 'led_rail > C4 tap', 'M3x12 existing', (x, q * 115.1, 1275.5), (0, -q, 0))
    for z in (1288.0, 1318.0): add(f'Wi-Fi bracket {z:g}', 'led_rail_+Y > C4 tap', 'M4x10 existing', (28.0, 114.6, z), (0, -1, 0))
    for y in LINK_Y: add(f'shroud link y {y:g}', 'tier_3 > estop_frame', 'M4x10', (X0, y, LINK_Z), (1, 0, 0))
    for y, z in BLANK_SCREWS: add(f'e-stop blank y {y:g}', 'estop_blank > estop_frame cheek', 'M4x10', (ESTOP_BLANK[0], y, z), (1, 0, 0))
    import cams
    for n, p, d in cams.screws(): add(n, 'shroud > camera board > standoff on the lift strip', 'M2x8 existing', p, d)
    return R
