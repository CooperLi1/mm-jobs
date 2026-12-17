"""Carriage covers (6 part types, 7 prints): rear collar, front shells L / R, deck lid, TPU mast boot, TPU lead curtain x2 (splash fixes 12-12; one part since S07 12-13). No SB / FB brackets. Carriage frame: x, y as the robot, z = dz from the crossbar top.
Assembly: collar slides on from behind 33.5 low, then up, with the carriage raised (bar z 830 or more) and only tier 1 fitted (collar_fit.py); shells slide in from the sides (+-y) 11.5 low, then up; lid drops on over the mast.
That is why the shells have NO keel rear wall (it would hit the gussets; the column panel stands 3 behind it) and why the bar screw pockets are channels."""
import os, math, numpy as np
from prims import *
WT, T = 4.0, 3.0
CX, CY, CR = -111.0, 150.0, 39.0                                    # collar inner outline (3 outside the column)
ZT, ZB, BELT, SEAM = 20.5, -223.55, -62.0, -55.88                   # top, bottom, belt step, seam under the seat plates
KF, XS1, XS2 = -156.0, 183.0, 222.4                                 # keel floor, slope start / end (g2: 3 under the gussets, 1.7 over the well tray at the bottom stop)
KH, HC, HE = 154.0, 159.0, 322.0                                    # keel, chin and end half widths
XW, XF, XC = 195.5, 390.0, 139.0                                    # wing rear, front face, chin start
ZW, ZWI = -61.0, -56.5                                              # wing underside / top
PIL, H4, H5 = 3.8, 4.2, 5.3
J1 = (299.0, 238.0)
SB_T = [(140.0, -35.0), (140.0, -60.0)]                             # existing M5 gusset taps (were the SB brackets')
KEEL_T = [(140.0, -100.0), (300.0, -90.0)]                          # existing M5 gusset taps; the first also clamps the collar's lower tab (collar < shell < one M5x20)
TAB = (-112.0, -88.0)                                               # lower collar tab z; SIDE: collar side wall runs on to x 131.2 above z -112, the shell wall starts at 131.5 there
WING_T = [(250.0, 165.0), (360.0, 178.0)]                           # existing M5 seat tab taps, from below
SEAM_X = (245.0, 350.0)                                             # centre seam screws from below
LID_T = [(165.0, 144.0), (374.5, 85.0)]       # 12-14 LT notch: front pair 100 -> 85 (the shell boss clears the deck guard roof by 3.6)
GUS = 127.35                                                        # gusset outer face
SEAT140 = 15.0      # Codex V06 / CC10 12-13: M5x20 seat for the 6 screws at x 140, from the gusset face. Was 14.0: the tip went 6.5 into the 6.35 gusset and met the carriage-plate flange behind it (y 120.98, no hole): it bottoms before it clamps. 15.0 -> 5.5 thread, 0.85 short of the flange


def both(n): return n + n.mir()


class Keel(N):
    """half keel (y 0..H): flat sides, floor at kd(x) with a 45 deg corner c; ruled along x"""
    def __init__(s, x0, x1, H, c, off, top, dx=0.0): s.dx = dx; s.x, s.H, s.c, s.o, s.t = (x0, x1), H, c, off, top; s.bb = (x0, x1, 0.0, H, ZB + off, top)
    def kd(s, x): return np.interp(x, [XS1 - s.dx, XS2 - s.dx], [ZB, KF]) + s.o
    def inside(s, Q):
        x, y, z = Q.T; return (x >= s.x[0]) & (x <= s.x[1]) & (y >= 0) & (y <= s.H) & (z <= s.t) & (z >= s.kd(x) + np.maximum(0, y - s.H + s.c))
    def cq(s):
        import cadquery as cq
        X = [s.x[0]] + [v for v in (XS1 - s.dx, XS2 - s.dx) if s.x[0] < v < s.x[1]] + [s.x[1]]; r = None
        for a, b in zip(X, X[1:]):
            W = [cq.Wire.makePolygon([cq.Vector(x, y, z) for y, z in ((0, s.t), (s.H, s.t), (s.H, s.kd(x) + s.c), (s.H - s.c, s.kd(x)), (0, s.kd(x)))], close=True) for x in (a, b)]
            q = cq.Workplane(obj=cq.Solid.makeLoft(W, True)); r = q if r is None else r.union(q)
        return r


def plan(d, z0, z1, x0=XC):
    """half outline (y >= 0) of the front band, inset d"""
    return Prism([(x0, 0), (x0, HC - d), (XW + d, HC - d), (XW + d, HE - d), (XF - d, HE - d), (XF - d, 0)], 'z', z0, z1, [0, 0, 30.0 + d, 25.0 - d, 18.0 - d, 0])


def collar():
    up = Prism([(XC, -HC), (XC, HC), (-120.0, HC), (-120.0, -HC)], 'z', BELT, ZT, [0, 0, 48.0, 48.0])
    sk = Prism([(117.0, -KH), (117.0, KH), (-115.0, KH), (-115.0, -KH)], 'z', ZB, BELT + 1, [0, 0, 43.0, 43.0])
    inner = Prism([(300.0, -CY), (300.0, CY), (CX, CY), (CX, -CY)], 'z', ZB - 1, ZT + 1, [0, 0, CR, CR])
    inner = inner + Box(CX + CR, 300.0, CY - 0.01, CY + 0.5, ZB - 1, ZT + 1)      # 12-12: +Y inner face at |y| 150.5 (column +Y wall 1.5 outward: 2.0 running gap); skirt wall 154 - 150.5 = 3.5
    w = (up + sk) - inner - Box(117.0, 200.0, -400, 400, ZB - 1, SEAM)
    b = Box(131.6, 148.4, GUS + 0.5, 150.5, -69.0, -26.0) + Box(131.6, 148.4, 149.0, 155.4, SEAM + 0.6, -26.0)
    b = b + Box(112.0, 131.2, CY, KH, TAB[0], -57.0) + Box(117.2, 131.2, GUS + 0.5, KH, *TAB) + Box(130.0, 148.4, GUS + 0.5, GUS + 6.5, *TAB)
    b = b + Prism([(112.0, TAB[0] + 1), (131.2, TAB[0] + 1), (131.2, TAB[0]), (117.0, TAB[0] - 14.2), (112.0, TAB[0] - 14.2)], 'y', CY, KH)          # 45 deg gusset: no sharp corner where the skirt edge starts
    c = [Cyl('y', (x, z), 120, 170, H5) + Cyl('y', (x, z), GUS + SEAT140, 170, 12.4) for x, z in SB_T] + [Cyl('y', KEEL_T[0], 120, 140, H5)]
    pads = usum([Box(x - 12, x + 12, 149.5, 151.0, ZB + 5, ZB + 30) for x in (-40.0, 20.0, 60.0)])
    pads = pads.mir() + usum([Box(x - 12, x + 12, 150.5, 151.0, ZB + 5, ZB + 30) for x in (-40.0, 20.0, 60.0)])      # 12-12: +Y pads trimmed 1 mm (flush with the new 150.5 face)
    w = w + Box(CX + CR, 117.0, KH - 0.01, KH + 0.5, ZB, BELT + 1)      # 12-13 (splash5 collar FAIL 9.52 mm / 26.9 MPa): +Y skirt 0.5 outward over its straight run -> wall 4.0 again with the p1 inner face 150.5 kept. Local FEA 7.55 mm / 17.9 MPa; nearest real part outside 21.6 (drag-chain trunk)
    return (w + both(b) + pads + Box(CX - 1, CX + 0.5, -12, 12, ZB + 5, ZB + 30)) - both(usum(c))


def shell():
    """left shell (y >= 0.15)"""
    g = 0.15
    band = plan(0, ZW, ZT) - plan(T, ZWI, ZT + 1, XC - 5)
    rim = plan(0, 14.5, ZT) - plan(10.0, 14, ZT + 1, XC - 5)
    led = (plan(1.0, 14.5, 17.5) - plan(16.0, 14, 18, XC - 5)) & (Box(XC, 209.0, 0, HC, 14, 18) + Box(360.0, XF, 0, 129.5, 14, 18))
    keel = Keel(117.0, XF, KH, 22.0, 0.0, ZWI) - Keel(112.0, XF - T, KH - T, 22.0 - 1.24, T, 0.0, 1.72)     # dx: keeps the slope 3 thick square to the face
    w = (band - Box(100, XF - T, -1, KH - T, ZW - 1, ZWI + 1)) + rim + led + (keel - plan(T, ZWI, 0, 100.0))
    w = w + Prism([(KH - 1, ZW + 1), (KH + 6, ZW + 1), (KH + 6, ZW), (KH - 1, ZW - 7)], 'x', 200.0, XF - 2)                  # corner strip under the wing
    add, cut = [], []
    for x in (279.0, 319.0):                                                                                                # channels over the crossbar seat screws
        add.append(Prism([(x - 13.4, ZW + 0.1), (x - 10.4, -69.4), (x + 10.4, -69.4), (x + 13.4, ZW + 0.1)], 'y', KH - 2, 247.0)); cut.append(Box(x - 7.5, x + 7.5, KH - 8, 244.0, -66.9, ZWI + 1))
    for (x, z), y0, seat in zip(KEEL_T, (GUS + 6.8, GUS + 0.5), (GUS + SEAT140, GUS + 6.5)): add.append(Cyl('y', (x, z), y0, KH - 1, 16.5)); cut.append(Cyl('y', (x, z), 120, 170, H5) + Cyl('y', (x, z), seat, 170, 12.4))
    cut.append(Box(110.0, 131.5, 120.0, KH + 6, TAB[0] - 0.3, 0.0)); cut.append(Prism([(110.0, TAB[0] + 1), (131.6, TAB[0] + 1), (131.6, TAB[0] - 0.3), (116.9, TAB[0] - 15.0), (110.0, TAB[0] - 15.0)], 'y', 120.0, KH + 6))                                                         # the collar's side wall fills this
    for x, y in WING_T: cut += [Cyl('z', (x, y), ZW - 1, ZWI + 1, H5), Cyl('z', (x, y), -72, ZW, 13.0)]
    add += [Box(157.5, 172.5, 137.5, HC - 2, 5.0, 17.5), Box(367.5, XF - 2, LID_T[1][1] - 7.0, LID_T[1][1] + 7.0, 5.0, 17.5)]; cut += [Cyl('z', p, 6.5, 18, PIL) for p in LID_T]
    cut += [Box(x - 1.5, x + 1.5, 12.0, 92.0, ZB - 1, ZB + T + 1) for x in (128.0 + 6 * i for i in range(9))]                 # low intake, as today
    # F13 (splash audit 12-12): the C6 side exhaust slots are closed and the C5 front exhaust is a louver field (front face 5 thick there), see louvers()
    add.append(Box(XF - FX_T, XF - T + 0.1, FX_Y[0], FX_Y[1], FX_Z[0], FX_Z[1])); cut += [louver_cut(a, b, zm) for a, b, zm in louvers()]
    w = w + usum(add)
    cut.append(Box(J1[0] - 44.0, J1[0] + 44.0, 312.0, 319.9, 10.0, 16.5))      # V2 arm B0 foot tips (z 3.18, y to 318) pass under the top ledge while the shell slides in 11.5 low: 2 mm under it (12-12 fitting run: 0.18 scrape)
    return (w - usum(cut)) & Box(100, 400, g, 400, -300, 100)


FX_T, FX_Y, FX_Z = 5.0, (9.0, 114.0), (-60.0, 5.0)                     # F13 front exhaust: wall thickness, |y| range (clear of the centre seam lap), z of the thickened block.
# 12-12 retry 3: was 8.5; its inner face (x 381.5) swept through the lift gusset and seat plate (front faces x 384) while the shell slides in from the side. Now x 385: 1 clear
FX_W, FX_R, FX_H, FX_ZM = 5.3, 1.2, 3.5, (-54.0, -1.0)          # louver throat width, rib, half run (cut from XF + 1 to XF - 6, rising 1:1), throat z range at the mid-plane XF - 2.5
FX_MID = XF + 1.0 - FX_H
def louvers():
    """[(y0, y1, zm)] of the left shell: 45 deg up-inward louvers through the 5 deep front wall (a ray falling atan(FX_W*sqrt2/5 - 1) = 26.6 deg or more below horizontal hits a rib; rule 30), posts every 55"""
    hv = FX_W * math.sqrt(2); H = FX_ZM[1] - FX_ZM[0]; n = int((H - hv) // ((FX_W + FX_R) * math.sqrt(2))) + 1; p = (H - hv) / (n - 1)
    a, b = FX_Y; m = int(math.ceil((b - a + 3.0) / 58.0)); L = (b - a - (m - 1) * 3.0) / m
    return [(a + j * (L + 3.0), a + j * (L + 3.0) + L, FX_ZM[0] + i * p) for i in range(n) for j in range(m)]
def louver_cut(a, b, zm):
    hv = FX_W * math.sqrt(2); return Prism([(XF + 1, zm - FX_H), (XF + 1, zm - FX_H + hv), (XF + 1 - 2 * FX_H, zm + FX_H + hv), (XF + 1 - 2 * FX_H, zm + FX_H)], 'y', a, b)
def exhaust_table():
    """carriage exhaust free area (throat, normal to the air), both shells, and its centroid height above the floor intake (keel floor z ZB)"""
    L = louvers(); A = 2 * sum(FX_W * (b - a) for a, b, zm in L); zc = sum((b - a) * (zm + FX_W * math.sqrt(2) / 2) for a, b, zm in L) / sum(b - a for a, b, zm in L)
    return dict(exhaust_cm2=round(A / 100.0, 1), floor_cm2=31.2, aim_cm2=36.0, centroid_above_intake_mm=round(zc - ZB, 1), centroid_floor_mm=105.0, rows=len({zm for _, _, zm in L}))


def lugs():
    """centre seam: the left shell carries 2 lugs and the front lap, the right shell 2 seats; M4 from below, heads recessed (1.7 clearance over the well tray)"""
    L = [Box(x - 8, x + 8, 0.15, 14.0, KF + 1, -140.5) + Box(x - 8, x + 8, -9.5, 14.0, -147.8, -140.5) for x in SEAM_X]
    R = [Box(x - 8, x + 8, -10.5, -0.15, KF, -148.0) for x in SEAM_X]
    cl = [Cyl('z', (x, -5.0), -149, -140.0, PIL) for x in SEAM_X]
    cr = [Cyl('z', (x, -5.0), KF - 1, -147, H4) + Cyl('z', (x, -5.0), KF - 1, KF + 2.7, 10.6) for x in SEAM_X]
    return usum(L) + Box(384.5, 386.8, -8.0, 1.0, KF + T, 2.0) + Box(385.5, 388.0, 0.15, 8.0, KF + T, 12.0), usum(cl), usum(R), usum(cr)


# 12-14 (main, lid-notch plan): the V2 arm's J1 loop tray LT turned 102 deg inboard (711 door) sits over the lid, floor z 22.0 (1.5 over the lid top).
# The lid must lift 440 past it, so it is notched to the tray outline + LTN; a FIXED deck guard per side (roof + the F10 skirt + the curtain) closes
# the deck under the notch. LT outline over the lid (LT_L.step, cloud v2_arm_j1loop_inboard): r <= 144.50 about J1, theta <= 306.00 deg (from +x, CCW).
LT_J1, LT_R, LT_TH = (299.0, 238.0), 144.5, 306.0
LTN, LTLIP = 9.0, 1.2              # lid notch edge = tray + 9; lid drip lip 1.2 thick down to z LIP_Z
LTUP, LTG = 13.8, 15.0             # guard dam (upstand) band tray + 13.8 .. 15 = the guard roof's outer edge (lid laps 6 past its notch edge)
GUARD_T, GB_D, GB_TOP = [(275.5, 127.5), (296.0, 110.0), (357.0, 130.0)], 9.0, 21.9      # 12-14 (main, option b): guard hangs from the LT floor (z 22.0..24.5): 3 M4x10 down through d4.5 holes in each LT floor into these bosses (pilot 3.8, 0.1 under the floor). Spots: LT floor solid r 5, LT clear above r 6, off the lead window
LIP_Z, ROOF, DAM_Z = 15.9, (14.2, 15.4), 17.1      # dam top 0.5 under the lid plate (17.6), lid lip 0.5 over the roof
def lt_poly(o, q=1, th0=180.0, step=2.0):
    """plan outline of the LT tray grown by o (+Y arm; q = -1 mirrors): sector about J1 up to the theta = LT_TH edge, that edge offset o parallel"""
    jx, jy = LT_J1; R = LT_R + o; a = math.radians(LT_TH); u = (math.cos(a), math.sin(a)); n = (-u[1], u[0])
    t = math.sqrt(R * R - o * o); p0 = (jx + o * n[0], jy + o * n[1]); p1 = (p0[0] + t * u[0], p0[1] + t * u[1])
    a1 = math.degrees(math.atan2(p1[1] - jy, p1[0] - jx)) % 360; pts = [p0, p1]; th = a1 - step
    while th > th0: pts.append((jx + R * math.cos(math.radians(th)), jy + R * math.sin(math.radians(th)))); th -= step
    pts.append((jx - R, jy)); return [(round(x, 4), round(q * y, 4)) for x, y in pts]
def lt(o, q, z0, z1): return Prism(lt_poly(o, q), 'z', z0, z1)
def lid_plan(q, z0, z1):
    """the lid top plate's plan on side q (the guard and the lid lip stay inside it)"""
    y = (lambda a, b: (a, b) if q > 0 else (-b, -a))
    return Box(117.4, 205.2, *y(0.0, 148.7), z0, z1) + Box(200.0, 379.7, *y(0.0, 139.8), z0, z1)
def deck_guard(q):
    """fixed PETG deck guard under one LT tray: roof (14.2..15.4) over the notch, a dam under the lid's lap, the F10 skirt with the lead curtain notch"""
    w = (lt(LTG, 1, *ROOF) & lid_plan(1, *ROOF)) + ((lt(LTG, 1, ROOF[1] - 0.1, DAM_Z) - lt(LTUP, 1, ROOF[0], DAM_Z + 1)) & lid_plan(1, ROOF[0], DAM_Z + 1))
    for a, b, z0 in SKIRT: w = w + Box(a, b, SK_Y[0], SK_Y[1], z0, ROOF[0] + 0.1)
    # 12-14 J1 leads (arm cable_fast.py LT_ROT 102 'rise'): 4 risers stand vertical from z -5 on one line (RISERS) and bend into the LT window above z 8.8.
    # They pass down through the roof in a slot closed by the TPU grommet (part 'curtain'); the skirt jogs out round AA2 (y 145) so all 4 drop on the keel side.
    # s5/s6 (arm 12-14 'rise2'): the risers stand vertical just behind the crossbar's rear face (x 344..363, y 110..117), inboard of the skirt: no skirt jog any more
    w = w - Cyl('y', (AA2_PASS[0], AA2_PASS[2]), SK_Y[0] - 1, SK_Y[1] + 1, AA2_PASS_D)      # s6: AA2's pass through the skirt
    w = w - Cyl('y', (AA2_PASS[0], AA2_PASS[2]), SK_Y[0] - 1, SK_Y[0] + 0.5, AA2_PASS_D + 1.0) - Cyl('y', (AA2_PASS[0], AA2_PASS[2]), SK_Y[1] - 0.5, SK_Y[1] + 1, AA2_PASS_D + 1.0)
    w = w - Box(AA2_PASS[0] - AA2_THROAT / 2, AA2_PASS[0] + AA2_THROAT / 2, SK_Y[0] - 1, SK_Y[1] + 1, -60.0, AA2_PASS[2])      # review 12-14 (Astra B1 / adversarial S1): throat down to the skirt bottom so the guard lifts off / drops onto a plugged AA2 (plugs 15 x 7 never pass d12)      # edges broken 0.5 both faces
    w = w + usum(Cyl('z', p, GRM_BZ, ROOF[0] + 0.1, GB_D) for p in grm_screws()) - usum(Cyl('z', p, ROOF[1] - 9.0, ROOF[1] + 1, PIL) for p in grm_screws())
    w = w - grm_slot(0.0, ROOF[0] - 1, ROOF[1] + 1)
    w = w + usum(Cyl('z', p, ROOF[0], GB_TOP, GB_D) for p in GUARD_T) - usum(Cyl('z', p, GB_TOP - 9.0, GB_TOP + 1, PIL) for p in GUARD_T)      # hang bosses, #m4Self pilot
    w = w - Box(100.0, 205.0, 143.1, 200.0, -100.0, 100.0) - Box(100.0, 173.0, 137.0, 200.0, -100.0, 100.0) - Box(373.5, 400.0, 90.0, 140.5, ROOF[0] - 0.5, 100.0)      # 0.5 off the shell's rear wall, rear lid-screw boss and front top ledge (gaps.py rule)
    return w if q > 0 else w.mir()


def lid():
    """3 mm printed deck lid, drops on over the mast; openings as the acrylic TI (mast + USB notch, arm feet; no lead holes: V2 arm leads rise at |y| 141..182, outside the lid)"""
    w = Box(117.4, XC + 0.2, -149.6, 149.6, 17.6, ZT) + Box(XC, 205.2, -148.7, 148.7, 17.6, ZT) + Box(200.0, 379.7, -139.8, 139.8, 17.6, ZT)
    # F12: lap ring 3 high over the rim (sides x 117.4..205.2 out to |y| 157, front out to x 388); F10: side skirts down to the gusset tops (1.5 over), only to z 1 over the crossbar
    w = w + both(Box(117.4, LAP_LO[0], 148.0, LAP_Y, ZT, ZT + LAP_H) + Box(LAP_LO[0] - 0.5, 205.2, 148.0, LAP_Y, ZT, ZT + LAP_LO[1]) + Box(117.4, 205.2, 148.0, 148.6, ZT - 0.5, ZT)) + Box(379.7, LAP_X, -139.8, 139.8, ZT, ZT + LAP_H) + Box(379.2, 379.7, -139.8, 139.8, ZT - 0.5, ZT + LAP_H)      # the 0.5 steps sink each lap into the lid plate (one solid; a face contact built as 2, cloud run 1)
    w = w + mast_rim(0.0) - mast_rim(-2.0)                       # F11: 5 high rim round the mast hole
    c = [mast_hole(), Cyl('z', (165.0, 144.0), ZT - 0.1, 30, 11.0), Cyl('z', (165.0, -144.0), ZT - 0.1, 30, 11.0)]      # the lap clears the lid screw heads
    c += [Cyl('z', (x, q * y), 10, 30, H4) for x, y in LID_T for q in (1, -1)]
    w = w - usum(c) - usum(lt(LTN, q, -60.0, 40.0) + Box(381.0, 389.0, *((130.0, 140.5) if q > 0 else (-140.5, -130.0)), ZT - 0.01, 30.0) for q in (1, -1))      # 12-14 LT notch (+ the front-rim stub it isolates at |y| 131..140) (the F10 skirts, posts and curtain grooves were all inside it: they move to deck_guard)
    sh = lambda q: Box(100.0, 205.0, *((142.6, 200.0) if q > 0 else (-200.0, -142.6)), LIP_Z - 1, 17.61) + Box(100.0, 177.8, *((136.5, 200.0) if q > 0 else (-200.0, -136.5)), LIP_Z - 1, 17.61) + Box(373.5, 400.0, *((90.0, 140.5) if q > 0 else (-140.5, -90.0)), LIP_Z - 1, 17.61)      # cloud 12-14: the lip ran 1.4 into the shell rear wall / rear boss / front ledge: 0.5 off them
    return w + usum(((lt(LTN + LTLIP, q, LIP_Z, 17.7) - lt(LTN, q, LIP_Z - 1, 18.7)) & lid_plan(q, LIP_Z, 17.7)) - sh(q) for q in (1, -1))      # drip lip under the notch edge, 0.5 over the guard roof


LAP_Y, LAP_X, LAP_H = 157.0, 388.0, 3.0
LAP_LO = (196.0, 1.0)                                                # Codex C09 / main 12-13: the r14 arm's J1 loop tray floor (z 22..24.5 above the bar) reaches x 201.4 over the side laps: from x 196 the lap is 1.0 high (top z 21.5, 0.5 under the tray)
SK_Y = (137.0, 139.8)
SKIRT = [(205.2, 258.0, -38.5), (258.0, 340.0, 1.0), (340.0, 379.2, -38.5)]      # Codex V09 / CC05 12-13: the front segment ran to 373.5 only (open splash path to the lid front land at 379.7); now 379.2, the shell's front ledge relieved at |y| > 129.5 for it       # gusset tops z -40 (x 199..384, |y| 128..155); crossbar 4080 top z 0 (x 259..339)
# 12-14 J1 lead risers (V2 arm cable_fast.py, LT_ROT 102, J1 frame + (299, 238)): USB, AC1, AB1, AA2, d 6.2, vertical from z -5 up to z 8.8, then bends of R 19 / 25.3 / 31.6 / 37.9
# that move each lead back along -RIS_U as it rises (arm 12-14: 0.3..0.8 at z 14.2, up to 2.1 (USB) at z 17.4). The grommet holes are slotted 3 along -RIS_U for that.
RISERS = [(344.36, 110.65), (350.18, 112.65), (356.42, 114.8), (362.65, 116.96)]      # s6 (arm j1leads_rot102_rise2.json 0d313917): vertical part, J1 z -14..8.5 (USB / AC1 / AB1 S-jog from z -30; AA2 comes in through the skirt, see AA2_PASS); R = y-mirror
RISER_Z = (-14.0, 8.5)
LEAD_OD = (6.0, 6.2, 6.9, 6.2)      # s6 real ODs USB / AC1 / AB1 / AA2
AA2_PASS, AA2_PASS_D = (362.66, 138.36, -12.5), 12.0
AA2_THROAT = 9.0      # review 12-14: open throat under the d12 seat (lead 6.2 + 2.8)      # s6: AA2 runs in from the J1 +x socket and through the guard's skirt (axis y) here: hole d12 (arm min)
RPTS = [(342.96, 110.17), (349.12, 112.29), (355.55, 114.5), (361.97, 116.71)]       # s6: where each lead crosses the roof (arm roof_grommets_z15.8), at 75..85 deg: d7.5 holes
_OLD_RISERS = [(330.8424, 128.4574), (333.8001, 134.0199), (336.7577, 139.5825), (339.7154, 145.1451)]      # exact from cable_fast (C + (13 + z - 8.8) u): on one line, so the -Y grommet = the +Y part turned -124 deg about z at (262.5404, 0)
RIS_A = math.degrees(math.atan2(RPTS[-1][1] - RPTS[0][1], RPTS[-1][0] - RPTS[0][0]))
RIS_U = (math.cos(math.radians(RIS_A)), math.sin(math.radians(RIS_A)))
GRM_ROT = (-2.0 * RIS_A, (RPTS[0][0] - RPTS[0][1] / math.tan(math.radians(RIS_A)), 0.0))      # the -Y grommet = the +Y part turned GRM_ROT[0] deg about z at GRM_ROT[1] (its lead line onto the mirrored one)
GRM_HD = 7.5
RCROSS = [((343.14, 110.23), (342.28, 109.94)), ((349.25, 112.34), (348.64, 112.12)), ((355.68, 114.54), (355.21, 114.38)), ((362.05, 116.74), (361.64, 116.6))]      # s6: each lead centre at the roof top z 15.4 and the grommet top z 17.4 (from the arm polylines)
JOG, JOG_Z = (320.0, 352.0, 153.0), 1.0          # skirt jog x 320..352 out to y 153 (inner face 150.2), bottom z 1 like the crossbar-seat skirt next to it
GRM_EAR = 8.6      # review 12-14: screw ears d8.6 (not a hole-variable size)
GRM_T, GRM_W, GRM_BZ = 2.0, 5.0, 7.0             # grommet plate 2 thick on the roof; slot half-width 5 (lead r 3.1 + 1.9); screw boss bottom z 7
def _along(p, s_, n_=0.0): return (p[0] + s_ * RIS_U[0] - n_ * RIS_U[1], p[1] + s_ * RIS_U[1] + n_ * RIS_U[0])
def _rlen(): return math.hypot(RPTS[-1][0] - RPTS[0][0], RPTS[-1][1] - RPTS[0][1])
def grm_slot(o, z0, z1):
    """slot (o = 0) or grommet plate (o = border) along the riser line, +Y side"""
    L = _rlen(); a, b = -7.0 - o, L + 5.0 + min(o, 2.0); h = GRM_W + o      # s5: the plate's outer end only 2 past the slot: clears the shell ledge on both sides, -Y part = +Y turned (symmetric about the lead line)
    return Prism([_along(RPTS[0], a, -h), _along(RPTS[0], b, -h), _along(RPTS[0], b, h), _along(RPTS[0], a, h)], 'z', z0, z1)
def grm_screws(): return [_along(RPTS[0], _rlen() / 2, q * (GRM_W + 4.5)) for q in (1, -1)]
def mast_hole():
    """F11: mast channel (web x 255.8..259, flanges to x 291, |y| <= 32) + 1 all round, and the USB lead notch behind the web"""
    return Prism([(254.8, -33.0), (292.0, -33.0), (292.0, 33.0), (254.8, 33.0)], 'z', 10, 40, [7.3, 1.0, 1.0, 7.3]) + Box(244.2, 255.5, -9.8, 9.8, 10, 40)
def mast_rim(g):
    """outline of the hole grown by 2 - g (g = -2: the hole itself), rim z ZT .. ZT + 5"""
    o = 2.0 + g; return Box(254.8 - o, 292.0 + o, -33.0 - o, 33.0 + o, ZT - 0.5, ZT + 5.0) + Box(244.2 - o, 255.5, -9.8 - o, 9.8 + o, ZT - 0.5, ZT + 5.0)
def mast_boot():
    """F11: TPU 95A boot over the rim; its top has the mast channel + 0.3 and a 5 mm hole with a slit for the USB lead. Slides down the mast (camera module off), fitted with the lid"""
    o = 3.6; w = Box(254.8 - o, 292.0 + o, -33.0 - o, 33.0 + o, ZT + 0.5, ZT + 6.5) + Box(244.2 - o, 255.5, -9.8 - o, 9.8 + o, ZT + 0.5, ZT + 6.5)
    w = w - (mast_rim(0.1) & Box(-1e3, 1e3, -1e3, 1e3, ZT, ZT + 5.0)) - Box(255.5, 259.3, -32.3, 32.3, 0, 40) - Box(259.0, 293.0, 28.5, 32.3, 0, 40) - Box(259.0, 293.0, -32.3, -28.5, 0, 40)
    R = 4.5                                                          # M03 / Codex CC06 12-13: the square inner corners at (259.3, +-28.5) sat 0.88 into the mast's inner bend fillet (r about 3.2): rounded R4.5, 0.5 measured to an r3.15 fillet
    w = w - usum(Box(259.3, 259.3 + R, q * 28.5 - (R if q > 0 else 0), q * 28.5 + (0 if q > 0 else R), 0, 40) - Cyl('z', (259.3 + R, q * (28.5 - R)), -1, 41, 2 * R) for q in (1, -1))
    return w - Cyl('z', (249.5, 0.0), 0, 40, 5.0) - Box(240.0, 249.5, -0.3, 0.3, 0, 40)
CURTAIN_DY = 0.0      # 12-14: no y shift any more (the -Y grommet is the mirror); kept for fitting.py
def lead_curtain(q):
    """12-14: TPU 95A lead grommet on the deck-guard roof (was the F10 side curtain): plate over the roof slot, a d6.6 hole per riser slotted 3 along -RIS_U,
    one 0.6 slit along the lead line from the outer (AA2) end so the leads slot in from the side; 2 M4x10 into the guard roof bosses. Fitted after the leads are in"""
    w = grm_slot(6.0, ROOF[1], ROOF[1] + GRM_T)
    w = w + usum(Cyl('z', p, ROOF[1], ROOF[1] + GRM_T, GRM_EAR) for p in grm_screws())      # review 12-14 (both): the d4.5 screw holes broke out of the plate edge (-0.75): ears r 4.3, 2.05 of TPU round each hole, full head seat
    def hole(c, d):
        (x0, y0), (x1, y1) = c; L = math.hypot(x1 - x0, y1 - y0); u = ((x1 - x0) / L, (y1 - y0) / L) if L > 1e-6 else (1.0, 0.0); h = d / 2
        q = [(x0 - u[1] * h, y0 + u[0] * h), (x1 - u[1] * h, y1 + u[0] * h), (x1 + u[1] * h, y1 - u[0] * h), (x0 + u[1] * h, y0 - u[0] * h)]
        return Cyl('z', c[0], ROOF[1] - 1, ROOF[1] + GRM_T + 1, d) + Cyl('z', c[1], ROOF[1] - 1, ROOF[1] + GRM_T + 1, d) + (Prism(q, 'z', ROOF[1] - 1, ROOF[1] + GRM_T + 1) if L > 0.05 else Cyl('z', c[0], ROOF[1] - 1, ROOF[1] + GRM_T + 1, d))
    w = w - usum(hole(c, od + (1.0 if i == 0 else 0.6)) for i, (c, od) in enumerate(zip(RCROSS, LEAD_OD)))      # review 12-14 Astra S2: USB d7.0 (6.6 mapped onto #m6Med 6.4 online and squeezed 0.23); 7.0 has no hole variable      # s6: OD + 0.6 (snug TPU), slotted along each lead's lean through the plate
    L = _rlen(); w = w - Prism([_along(RPTS[0], 0.0, -0.3), _along(RPTS[0], L + 20.0, -0.3), _along(RPTS[0], L + 20.0, 0.3), _along(RPTS[0], 0.0, 0.3)], 'z', ROOF[1] - 1, ROOF[1] + GRM_T + 1)
    w = w - usum(Cyl('z', p, ROOF[1] - 1, ROOF[1] + GRM_T + 1, H4 + 0.3) for p in grm_screws())
    bx, by = GUARD_T[2]; s3 = (bx - RPTS[0][0]) * RIS_U[0] + (by - RPTS[0][1]) * RIS_U[1]; n3 = -(bx - RPTS[0][0]) * RIS_U[1] + (by - RPTS[0][1]) * RIS_U[0]
    w = w - usum(Cyl('z', _along(RPTS[0], s3, k * n3), ROOF[1] - 1, ROOF[1] + GRM_T + 1, GB_D + 1.0) for k in (1, -1))      # s5: notch round hang boss 3 (+0.5), both sides so the turned -Y part clears its boss too
    return w if q > 0 else w.mir()



def parts():
    a, ca, b, cb = lugs(); S = shell()
    return {'collar': dict(s=collar(), mat='PETG white', bed='top down'),
            'shell_L': dict(s=(S + a) - ca, mat='PETG white', bed='front face down, support under the rear wing wall'),
            'shell_R': dict(s=(S.mir() + b) - cb, mat='PETG white', bed='front face down, support under the rear wing wall'),
            'lid': dict(s=lid(), mat='PETG white', bed='top down, support under the skirts'),
            'mast_boot': dict(s=mast_boot(), mat='TPU 95A dark grey', bed='top down'),
            'deck_guard_L': dict(s=deck_guard(1), mat='PETG white', bed='roof down'), 'deck_guard_R': dict(s=deck_guard(-1), mat='PETG white', bed='roof down'),
            'curtain': dict(s=lead_curtain(1), qty=2, mat='TPU 95A dark grey', bed='flat')}      # 12-14: now the roof lead grommet (name kept for the port / checks); the -Y one is the same part turned over (symmetric about the lead line)      # S07 (12-13): one part, 2 off; modelled at +Y, the -Y one is the same part moved y -CURTAIN_DY (no mirror: the section is constant along y)


def screws():
    R = []
    def add(*a): R.append(a)
    for q in (1, -1):
        for x, z in SB_T: add(f'collar {x:g},{z:g} {q:+d}', 'collar > gusset tap', 'M5x20', (x, q * (GUS + SEAT140), z), (0, -q, 0))
        for x, z in KEEL_T: add(f'keel {x:g},{z:g} {q:+d}', *(('shell > collar > gusset tap', 'M5x20', (x, q * (GUS + SEAT140), z)) if x < 200 else ('shell > gusset tap', 'M5x12', (x, q * (GUS + 6.5), z))), (0, -q, 0))
        for x, y in WING_T: add(f'wing {x:g},{q * y:g}', 'shell > seat plate > seat tab tap', 'M5x20', (x, q * y, ZW), (0, 0, 1))
        for x, y in LID_T: add(f'lid {x:g},{q * y:g}', 'lid > shell', 'M4x10', (x, q * y, ZT), (0, 0, -1))
        for x, y in GUARD_T: add(f'deck guard {x:g},{q * y:g}', 'LT floor (arm) > deck guard boss', 'M4x10', (x, q * y, 24.5), (0, 0, -1))      # 12-14: head on the LT floor top (z 24.5 [arm data]), fitted after the arm's LT
        for x, y in grm_screws(): add(f'lead grommet {x:.1f},{q * y:.1f}', 'lead grommet > deck guard roof boss', 'M4x10', (x, q * y, ROOF[1] + GRM_T), (0, 0, -1))      # 12-14
    for x in SEAM_X: add(f'centre seam {x:g}', 'shell_R > shell_L lug', 'M4x12', (x, -5.0, KF + 2.7), (0, 0, 1))
    return R
