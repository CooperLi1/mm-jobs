"""V2 arm concept B (2026-12-07): V1's in-line, self-folding layout with one or two bent, tapped parts per link.
NOT a V1 change. Left arm, frame A of cad/arm_b (x fwd, y = w outboard, z up, bar top z 0, J1 axis at origin), home pose q = 0.
Kinematics and the joint w-positions are V1's (pb.py): J2 z 162.2, L1 264, L2 245 / RISE 130, D45 86, L56 71.35,
J2 output face w -38, J3 shoulder w 19.15 / output w 40.90. Motors: stand-in cylinders from pb.DM (vendor dims). Bends drawn sharp.

Parts per arm (all 5052-H32, SendCutSend laser + brake + taps):
  B0  shoulder hat .125 (= V1 JB without PEMs; feet straight to the bar T-nuts)
  B1  yoke U .250: inboard cheek = J2 rear face (V1), outboard cheek = J2 support bearing (bought flanged unit + shoulder screw)
  B2u upper-arm U .160 (bottom web + 2 walls); J3 shoulder straight on the outboard wall INNER face (no ring stack / J3B / BK3)
  B2c upper-arm cap .125 (top web + 2 skirts INSIDE the walls, screws through the walls into skirt taps)
  B3c forearm bottom lid .125 (2 bends), M4 from outside into skirt taps (FEA R5: open bottom failed G2o)
  B3u forearm .160: ONE bent U = 2 L-shaped (V1 dogleg) walls + straight top web (2 bends); J3 at the lower-rear corner, body level at J4 height
      so the folded forearm stacks on the upper arm (V1 layering). Open bottom, no lid (FEA decides).
  B4  wrist clevis .190: U around the forearm end (J4 output + J4 support bearing BRG4) + J5 tab; 3 bends
  B5  roll bracket .125: L under the J5 output, J6 4310P rear face, J6 axis on the arm plane
Outputs (out/): v2b_<part>.step, v2b_geom.json (interfaces for the FEA), v2b_report.json (masses, sweep), v2b_*.png
"""
import os, sys, json, math, itertools, time
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, os.environ.get('OUTD', 'out')); os.makedirs(OUT, exist_ok=True)
RHO = 2.68e-6
T125, T190, T250 = 3.18, 4.75, 6.35            # r6 (2026-12-10): SCS 5052 stock only: .125 / .187 / .250 (.160 and .190 are not sold, LESSONS D24)
TL = float(os.environ.get('TL', 4.75))       # upper-arm halves B2u / B2c (r6: .187; was .160)
T3 = float(os.environ.get('T3', 4.75))        # forearm OUTBOARD half B3u (J3 output, J4 shoulder, top web)
T3I = float(os.environ.get('T3I', 4.75))      # forearm INBOARD half B3c (supports, bottom web): .187 from 2026-12-13 (user via main, Astra stress review: B3 governed at TT 1.12 vs 193, < 1 vs 159; was .125 = 3.18)
TC = float(os.environ.get('TC', TL))        # cap B2c / lid B3c: .190 so the M3 seam taps in the skirts get 1.6 D (F7); .125 gave 1.06 D
T4 = float(os.environ.get('T4', 6.35))       # wrist clevis B4: 5052 .250 (2026-12-11, main OK: .187 with real bend reliefs = PKA4 0.93; no relief shape in .187 reaches 1.0)
Z2, L1, L2, RISE, D45, L56 = 162.2, 264.0, 245.0, 130.0, 86.0, 71.35
X3, Z3 = L1, Z2
X4, Z4 = L1 + L2, Z2 + RISE
X5 = X4 + D45
X6F = X5 + L56
W_J2OUT, W_J3SH, W_J3OUT = -38.0, 19.15, 40.90
HB = 39.32 + TL                             # upper-arm half height (J3 6248P r 38, 1.32 clear inside the web)
HF = float(os.environ.get('HF', 44.0))       # forearm half height (J4 6248P r 38 inside); 44 adopted 12-08 (was 48): -115 g, B3 G2o- 1.45 vs 1.35
G = {}                                      # interface geometry for the FEA

# r6 J-HALVES (2026-12-10, self: the deep one-piece U's cannot be bent, flange > base). Each link box = 2 nested J parts (wall + web + 28 lip, 2 bends):
# bend the lip first, the tall wall last (it swings free). Lip outer face lies on the other half's wall inner face; M3 through that wall into lip taps.
#   B2c = inboard wall (J2 output) + TOP web + lip inside the outboard wall;   B2u = outboard wall (J3, spring hub) + BOTTOM web + lip tabs inside the inboard wall
#   B3u = outboard wall (J3 output, J4) + TOP web + lip inside the inboard wall; B3c = inboard wall (supports) + BOTTOM web + lip inside the outboard wall
#   B1 = inboard cheek + base + low lip; B1o = flat outboard cheek plate on the lip (6 x M5)
RD = {3.18: 7.0, 4.75: 11.7, 6.35: 13.3}                 # SCS bend relief depth (.270 / .457 / .520 in) from the mould line
def relief(t): return RD[min(RD, key=lambda k: abs(k - t))]
def V(*a): return cq.Vector(*a)
def cyl(d, p0, p1):
    v = V(*p1) - V(*p0); return cq.Solid.makeCylinder(d / 2, v.Length, V(*p0), v.normalized())
def box(x0, x1, y0, y1, z0, z1): return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))
def add(p, a, s): return tuple(p[i] + a[i] * s for i in range(3))
def holes_y(s, pts, d, y0, y1):
    for x, z in pts: s = s.cut(cyl(d, (x, y0, z), (x, y1, z)))
    return s
def notches(s, plane, c, pts, r0, d, a0, a1):
    """2026-12-13 Codex A06 / LESSONS D15: open each bolt hole (dia d, at pts on a circle about c) into the motor bore of radius r0 with a straight slot
    of width d (laser: no 0.75 web between the d62 bore and the M4 on PCD 68). plane 'XZ' (extrude along y) or 'XY' (along z), a0..a1 = extrusion span."""
    for p_ in pts:
        ux, uz = p_[0] - c[0], p_[1] - c[1]; L = math.hypot(ux, uz); ux, uz = ux / L, uz / L; vx, vz = -uz, ux; ri = r0 - 1.0
        q = [(c[0] + ux * ri + vx * d / 2, c[1] + uz * ri + vz * d / 2), (c[0] + ux * L + vx * d / 2, c[1] + uz * L + vz * d / 2),
             (c[0] + ux * L - vx * d / 2, c[1] + uz * L - vz * d / 2), (c[0] + ux * ri - vx * d / 2, c[1] + uz * ri - vz * d / 2)]
        s = s.cut(prof(plane, q, a0, a1))
    return s
def prof(plane, pts, a0, a1):
    """closed profile pts (local 2D) extruded from a0 to a1 along the plane normal: 'XZ' -> (x, z) along +y, 'YZ' -> (y, z) along +x, 'XY' -> (x, y) along +z"""
    q = [pts[0]]                                       # drop near-duplicate consecutive points (an arc starting on the previous point: zero-length edge)
    for u_ in pts[1:]:
        if math.hypot(u_[0] - q[-1][0], u_[1] - q[-1][1]) > 1e-4: q.append(u_)
    if math.hypot(q[-1][0] - q[0][0], q[-1][1] - q[0][1]) <= 1e-4: q.pop()
    if plane == 'XZ': return cq.Workplane('XZ', origin=(0, a0, 0)).polyline(q).close().extrude(-(a1 - a0)).val()
    if plane == 'YZ': return cq.Workplane('YZ', origin=(a0, 0, 0)).polyline(q).close().extrude(a1 - a0).val()
    return cq.Workplane('XY', origin=(0, 0, a0)).polyline(q).close().extrude(a1 - a0).val()
def arcp(cx, cz, r, d0, d1, n=16): return [(cx + r * math.cos(math.radians(d0 + (d1 - d0) * k / n)), cz + r * math.sin(math.radians(d0 + (d1 - d0) * k / n))) for k in range(n + 1)]
def tomb(u0, u1, v0, vc, r, uc=None):
    """tombstone: rectangle u0..u1 from v0 up to vc, closed by a half circle r about (uc, vc) (u1 - u0 = 2 r)"""
    uc = (u0 + u1) / 2 if uc is None else uc
    return [(u0, v0), (u1, v0)] + arcp(uc, vc, r, 0, 180)
def rnd(s, sel, r): return cq.Workplane().add(s).edges(sel).fillet(r).val()     # round free (laser-cut) corners only: edges normal to the sheet
def pcd(cx, cz, r, n, a0=0.0): return [(cx + r * math.cos(math.radians(a0 + 360 * k / n)), cz + r * math.sin(math.radians(a0 + 360 * k / n))) for k in range(n)]

# ---------------------------------------------------------------- motors (stator, rotor), o = OUTPUT face, a = axis out of the output
def m6248(o, a):  return cyl(61, add(o, a, -21.75), add(o, a, -1.75)).fuse(cyl(76, add(o, a, -62.5), add(o, a, -21.75))), cyl(61, add(o, a, -1.75), o)
def m10010(o, a): return cyl(120, add(o, a, -38.2), add(o, a, -0.5)).fuse(cyl(94, add(o, a, -53.2), add(o, a, -38.2))), cyl(56, add(o, a, -0.5), o)
def m4340(o, a):  return cyl(57, add(o, a, -56.5), add(o, a, -1.5)), cyl(27, add(o, a, -1.5), o)
def m4310(o, a):  return cyl(57, add(o, a, -49.05), add(o, a, -1.5)), cyl(35, add(o, a, -1.5), o)

def stadium_xz(p0, p1, r, y0, y1, n=36):
    """wall plate: stadium (two r discs joined) in x-z, from y0 to y1"""
    (x0, z0), (x1, z1) = p0, p1; ang = math.atan2(z1 - z0, x1 - x0); pts = []
    for k in range(n + 1):
        th = ang - math.pi / 2 + math.pi * k / n; pts.append((x1 + r * math.cos(th), z1 + r * math.sin(th)))
    for k in range(n + 1):
        th = ang + math.pi / 2 + math.pi * k / n; pts.append((x0 + r * math.cos(th), z0 + r * math.sin(th)))
    return cq.Workplane('XZ', origin=(0, y0, 0)).polyline(pts).close().extrude(-(y1 - y0)).val()

def slab_along(p0, u, n, s0, s1, off0, off1, y0, y1):
    """plate between distances s0..s1 along unit u from p0 and normal offsets off0..off1 (along n), spanning y0..y1"""
    c = [(p0[0] + u[0] * s + n[0] * o, p0[1] + u[1] * s + n[1] * o) for s, o in ((s0, off0), (s1, off0), (s1, off1), (s0, off1))]
    return cq.Workplane('XZ', origin=(0, y0, 0)).polyline(c).close().extrude(-(y1 - y0)).val()

P = {}   # name -> (solid, link, kind)

# ---------------------------------------------------------------- J1 + B0 (V1 JB geometry, .125)
JB_P = 50.0; zsh1 = JB_P - T125; o1 = (0, 0, zsh1 + 21.75)       # output face 68.57 (V1)
s, r = m6248(o1, (0, 0, 1)); P['J1'] = (s, 0, 'motor'); P['J1rot'] = (r, 1, 'rotor')
top = box(-50, 50, -48, 48, zsh1, JB_P).cut(cyl(62, (0, 0, zsh1 - 1), (0, 0, JB_P + 1)))
wl = [rnd(box(-50, 50, a, b, 0, JB_P), '|Y and <Z', 8.0) for a, b in ((44.82, 48), (-48, -44.82))]          # free bottom corners of the walls R8
ft = [rnd(box(-40, 40, 44.82, 80, 0, T125), '|Z and >Y', 12.0), rnd(box(-40, 40, -80, -44.82, 0, T125), '|Z and <Y', 12.0)]   # feet ends R12
B0 = top.fuse(wl[0]).fuse(wl[1]).fuse(ft[0]).fuse(ft[1])
J1SH = pcd(0, 0, 34, 8, 22.5)                                     # J1 6248P shoulder 8 x M4 PCD 68 from above (was not drawn)
for x, y in J1SH: B0 = B0.cut(cyl(4.5, (x, y, zsh1 - 1), (x, y, JB_P + 1)))
B0 = notches(B0, 'XY', (0, 0), J1SH, 31.0, 4.5, zsh1 - 1, JB_P + 1)      # Codex A06: open notches into the d62 bore (LESSONS D15)
for x, y in ((20, 63.5), (-20, 63.5), (20, -63.5), (-20, -63.5)): B0 = B0.cut(cyl(9, (x, y, -1), (x, y, 5)))
for sx in (-1, 1):                                                # foot bend reliefs in the walls (feet +-40, walls +-50)
    for a, b in ((44.0, 49.0), (-49.0, -44.0)): B0 = B0.cut(box(*sorted((sx * 40.0, sx * 43.0)), a, b, -1, 7.0))
TIEd = 3.4                                              # cable-tie holes (2.5 wide tie), CABLES_V2B.md s000; loops solved in diag/rod*.py
LTH = [(sx * 32.0, 36.0) for sx in (-1, 1)]                       # J1 loop tray LT (loops_v2b.py): 4 x M3 taps in the hat walls (.125 = 1.06 D, light printed part)
B0 = holes_y(B0, LTH, 2.5, -49, -44); B0 = holes_y(B0, LTH, 2.5, 44, 49)
P['B0'] = (B0.clean(), 0, 'bracket')

# ---------------------------------------------------------------- B1 yoke U (.250), base ON the J1 output (no YSP)
zb0 = o1[2]; zb1 = zb0 + T250
ci1 = W_J2OUT - 38.2; ci0 = ci1 - T250                 # inboard cheek -82.55 .. -76.2 (J2 rear face on its +w face)
lp0 = W_J3SH + TL + 3.0; lp1 = lp0 + T250              # base lip, 3 mm from the upper-arm wall
co0 = lp1; co1 = co0 + T250                            # outboard cheek plate B1o on the lip's outer face
ZLP = 121.0                                            # lip top
LX1 = float(os.environ.get('LX1', 50.0))               # half length of the lip bend
base = box(-66, 66, ci0, lp1, zb0, zb1).fuse(box(-LX1, LX1, lp0, lp1, zb0, ZLP)).clean()
NX1 = float(os.environ.get('NX1', 14.0)); NR1 = float(os.environ.get('NR1', 8.0)); _y0 = lp1 - relief(T250) - float(os.environ.get('ND1', 0.0))      # 2026-12-11 r9: notch +-14 with r 8 corners (was +-20 sharp, then +-17 r 3): corner peak at G2o 247 -> 171 MPa, screw-only seam
def _notch(x0, x1, za, zb, NR1=NR1):                            # slot from y _y0 to the lip face, r NR1 in its two inner corners
    return box(x0 + NR1, x1 - NR1, _y0, lp1 + 1, za, zb).fuse(box(x0, x1, _y0 + NR1, lp1 + 1, za, zb)).fuse(cyl(2 * NR1, (x0 + NR1, _y0 + NR1, za), (x0 + NR1, _y0 + NR1, zb))).fuse(cyl(2 * NR1, (x1 - NR1, _y0 + NR1, za), (x1 - NR1, _y0 + NR1, zb)))
B1R3 = os.environ.get('B1R3', '1') == '1'              # 2026-12-17 USER 'Redesign it' (B1 relief r3): full SCS depth. The r8 notch corners filled the bend zone (LESSONS D-RELIEFZONE1)
if B1R3:
    NX1 = float(os.environ.get('NX1', 19.5)); YR3, WR3 = 14.3, 6.4       # tab inner ends x +-19.5 (were 14); 4 round-ended reliefs WR3 wide to y YR3 = 13.33 from the developed bend CL 27.63 (SCS .250: 13.21); J1 ligament 6.6
    def _rslot(xs, sd, za, zb):                                     # relief beside a tab end at x = xs, on the side sd (+1: x > xs)
        xa, xb = (xs, xs + WR3) if sd > 0 else (xs - WR3, xs)
        return box(xa, xb, YR3 + WR3 / 2, lp1 + 1, za, zb).fuse(cyl(WR3, ((xa + xb) / 2, YR3 + WR3 / 2, za), ((xa + xb) / 2, YR3 + WR3 / 2, zb)))
    B1RS = [(NX1, -1), (-NX1, 1), (LX1, 1), (-LX1, -1)]
    base = base.cut(box(-NX1, NX1, _y0, lp1 + 1, zb0 - 1, ZLP + 1))             # between the tabs (no lip): square, the reliefs take the corners
    for x0_, x1_ in ((LX1, 75.0), (-75.0, -LX1)): base = base.cut(box(x0_, x1_, _y0, lp1 + 1, zb0 - 1, zb1 + 1))   # base corners cut back past the bend
    for xs_, sd_ in B1RS: base = base.cut(_rslot(xs_, sd_, zb0 - 1, zb1 + 1))
else:
    base = base.cut(_notch(-NX1, NX1, zb0 - 1, ZLP + 1))      # 2 lip tabs (x 17..50): the bend stays clear of the J1 output holes (y 10.8)
    for x0_, x1_ in ((LX1, 75.0), (-75.0, -LX1)): base = base.cut(_notch(x0_, x1_, zb0 - 1, zb1 + 1, min(NR1, 8.0)))      # lip is 100 wide: base corners cut back past the bend
base = base.cut(cyl(9, (0, 0, zb0 - 1), (0, 0, zb1 + 1)))
chi = prof('XZ', tomb(-66, 66, zb0, Z2, 66), ci0, ci1).cut(cyl(95, (0, ci0 - 1, Z2), (0, ci1 + 1, Z2)))         # inboard cheek: tombstone R66 about J2
RCHO = float(os.environ.get('RCHO', 50.0))
B1o = prof('XZ', tomb(-RCHO, RCHO, zb0 + 16.0, Z2, RCHO), co0, co1)
if os.environ.get('OLD_ADP'): B1o = B1o.cut(cyl(40.3, (0, co0 - 1, Z2), (0, co1 + 1, Z2)))         # outboard cheek: tombstone R50 about J2, bore d40.3 for the stationary spring core (2026-12-13 Codex A18: d41 left 0.55 radial play before the cheek takes the 6808 load; now 0.2)
B1 = base.fuse(chi).clean()
YKPH = [(sx * x, z) for sx in (-1, 1) for x, z in ((43.0, 97.0), (43.0, 113.0), (29.5 if B1R3 else 27.0, 105.0))]   # r3 12-17: inner tap 27 -> 29.5 = 2 D from the tab edge x 19.5        # 6 x M5x12: plate clearance d5.5, lip taps (.250 = 1.13 D engaged, tips 0.7 short of the inner face)
B1 = holes_y(B1, YKPH, 4.2, lp0 - 1, lp1 + 0.5); B1o = holes_y(B1o, YKPH, 5.5, co0 - 0.5, co1 + 1)
B1 = holes_y(B1, pcd(0, Z2, 53, 10, 90), 4.5, ci0 - 1, ci1 + 1)                       # J2 rear 10 x M4 PCD 106
ADPH = pcd(0, Z2, 32, 6, 0)
if os.environ.get('OLD_ADP'): B1o = holes_y(B1o, ADPH, 3.3, co0 - 1, co1 + 1)
B1o = holes_y(B1o, [(-8.92, 178.98), (8.92, 178.98)], 6.6, co0 - 1, co1 + 1)   # 2026-12-15 Astra r2 #7: spring-2 A' post (ISO 7379 d8, M6 tip pokes 4.65 past SA2); both sides so the one flat file serves L and R (flip). Web to the CORE d6.4 3.39 >= 0.5 t
# 2026-12-14 user (#9): ADP merged into B1o. No bore: the CORE butts on B1o's inner face and 6 x M6x40 (+ washer) go from outside through B1o (d6.4)
# and the CORE (d6.1 snug) into 6 SPP taps. Radial (G2o 3094 N) and spring torque ride on steel screws in aluminium, not on PETG (diag/adp_merge_check.py).                                       # J2 spring core adapter ADP: 6 x M4 taps on r32 (.250 Al = 1.59 D)
for x, y in pcd(0, 0, 12.5, 6, 0): B1 = B1.cut(cyl(4.5, (x, y, zb0 - 1), (x, y, zb1 + 1)))  # J1 output 6 x M4 PCD 25
LDH = [(sx * x_, y_) for sx in (-1, 1) for x_, y_ in ((54.72, -43.97), (56.0, 4.0))]     # J1 loop drum LD under the yoke base: 4 x M3x16 from above into the print. 2026-12-13 Codex wave-2 A17: the (56, -45) pair sat at r 71.8, so the d2.8 pilot broke out of the r 73 drum face by 0.2; now r 70.2 (1.4 wall)
for x, y in LDH: B1 = B1.cut(cyl(3.4, (x, y, zb0 - 1), (x, y, zb1 + 1)))
B1 = holes_y(B1, [(-54.9, 123.0)], TIEd, ci0 - 1, ci1 + 1)   # 2026-12-13 Codex A06: z 129.2 -> 123 (web to the KP2 M3 pre-tap 2.6 -> 8.45, LESSONS D15 >= 1 t beside a tap)                            # J2 loop static tie: through this hole and round the cheek edge
B1 = holes_y(B1, [(18.54, 105.14), (-18.54, 105.14)], 2.5, ci0 - 1, ci1 + 1)      # 2 x M3 taps: cover CV_SH
# 2026-12-14 B1 doubler DBL (main: option (a); s17d TT3 G2o- 0.87 -> 1.39 / 1.40 / 1.40 c/m/f): 5052 .187 D-plate R40 on the base top, cut at y 19.5,
# corners R3; J1 6 x M4 through it (now M4x16 10.9) + 5 x M4x10 10.9 on r30 at 0/180/210/270/330 (12-14 review: 30/150 sat in the .250 lip-bend die zone) into NEW M4 taps in the base (diag/b1_dbl.py = the FEA geometry).
DBL_T, DBL_R, DBL_Y = 4.75, 40.0, 19.5
DBLO = [(30.0 * math.cos(math.radians(a_)), 30.0 * math.sin(math.radians(a_))) for a_ in (0, 180, 210, 270, 330)]
for x, y in DBLO: B1 = B1.cut(cyl(3.3, (x, y, zb0 - 1), (x, y, zb1 + 1)))                 # M4 pre-tap (.250 Al), through
DBL = cq.Workplane('XY', origin=(0, 0, zb1)).circle(DBL_R).extrude(DBL_T).val().cut(box(-DBL_R - 1, DBL_R + 1, DBL_Y, DBL_R + 2, zb1 - 1, zb1 + DBL_T + 1))
DBL = cq.Workplane().add(DBL).edges('|Z').fillet(3.0).val().cut(cyl(9, (0, 0, zb1 - 1), (0, 0, zb1 + DBL_T + 1)))
for x, y in pcd(0, 0, 12.5, 6, 0) + DBLO: DBL = DBL.cut(cyl(4.5, (x, y, zb1 - 1), (x, y, zb1 + DBL_T + 1)))
# r3 12-17: the ORDERED DBL is unchanged (it lies over the inner reliefs y 14.3..19.5; harmless for the brake). diag/b1_dbl.py notches the FEA copy so the bonded doubler cannot hide the relief-end stress.
P['DBL'] = (DBL, 1, 'bracket')
P['B1'] = (B1, 1, 'bracket'); P['B1o'] = (B1o.clean(), 1, 'bracket')
o2 = (0, W_J2OUT, Z2); s, r = m10010(o2, (0, 1, 0)); P['J2'] = (s, 1, 'motor'); P['J2rot'] = (r, 2, 'rotor')
SS = {}      # shoulder screws: shank from the tapped wall face to the bearing face, link of the tapped part (J2: no KFL08 since rev 5, the 6808 spring hub carries it)
J2RS = [p_ for p_ in pcd(0, Z2, 53, 10, 90) if min(abs(math.degrees(math.atan2(p_[1] - Z2, p_[0])) % 360 - a_) for a_ in (198.0, 342.0)) > 1.0]   # 2026-12-13 Codex A02: 342 deg also left empty (the spare-port dummy plug KP_J2S/CP_J2S mirrors the 198 case: 15.8 mm3 into the head). 8 x M4: slip 199 N.m at 2.5 N.m = 1.66 x the 120 N.m peak   # r10: 9 of 10 screws; the 198 deg head (w -82.55..-84.75) sat 0.75 into the J2 -x XT30U plug grip (keepers_check r13). Hole stays.
G['B1'] = dict(zb0=zb0, zb1=zb1, ci0=ci0, ci1=ci1, co0=co0, co1=co1, j2_rear=J2RS, brg=ADPH)

# ---------------------------------------------------------------- B2 upper arm: U (web bottom + walls) + cap (web top + inside skirts)
wi0, wi1 = W_J2OUT, W_J2OUT + TL                        # inboard wall from -38 (J2 output on its outer face)
wo0, wo1 = W_J3SH, W_J3SH + TL                          # outboard wall from 19.15 (J3 shoulder on its inner face)
XWE = float(os.environ.get('XWE', X3 - 20.5))   # 2026-12-15 Astra #3 (t3): 248 -> 243.5, J3 6248P housing (d76) cleared off the bottom-bend inside radius R6.35 (0.92 nominal, 0.50 at +0.5 bend error);            # r9b 2026-12-11: bottom web ends 16 before J3 (26 until r8: 280-296 MPa in the wall at G2o, screw-only seam). Not further: past X3 - 15 the d62 J3 bore comes within 12.5 of the bend centre line
J3SH = [p for p in pcd(X3, Z3, 34, 8, 22.5) if not (p[1] < Z3 - 25 and p[0] < X3)]      # J3 shoulder: 7 of 8 x M4 (the eighth sits in the relief at the web end)
# was: bottom web ends 26 before J3: the lowest J3 shoulder holes stay out of the bend die zone
SK = 28.0; ZSC = Z2 + HB - 19.0; ZSB = Z2 - HB + 19.0    # lips 28 deep; seam holes 19.0 from the web outer face (hole edge 13.2 flat from the bend CL; scs_check B3 t >= 4.7 asks die/2 + 0.5 = 13.0: 2026-12-13 Codex wave-2 A07, was 18.5 / 12.7)
CAPX = (85.0, 150.0, 205.0)                             # top seam: M3 through the OUTBOARD wall into the B2c lip
CAPB = (75.0, 150.0, 205.0)                             # bottom seam: M3 through the INBOARD wall into the B2u lip tabs (J2 can r 60 clear)
LIPT = (42.0, X3 - 45.0)                                # top lip (outboard side): starts after the spring hub plate BRP (r 36), ends before the J3 can
LIPB = ((30.0, 103.0), (139.0, X3 - 45.0))              # bottom lip tabs (inboard side): after the J2-output M5 heads; gap at post B (x 121)
PBX, PBZ = 123.25, Z2 - 24.5; PBZO = Z2 - 24.0; PBTH = (106.0, Z2 - 24.0);   # 2026-12-15 Astra r1 #1/#2: post B (121, -24) -> (123.25, -24.5): spring-1 Lmin +3.7 over eye play, B2c slot web 2.4 >= 0.5 t; PBZO keeps the frozen PBT/PBS outline
BRPH = pcd(0, Z2, 31.5, 4, 45)
LS2 = (72.0, 205.0, Z2, 36.0)                          # wall lightening slot (between the J2 and J3 motors, neutral axis)
def _ls2(s_): return s_.cut(box(LS2[0] + LS2[3] / 2, LS2[1] - LS2[3] / 2, wi0 - 1, wo1 + 1, Z2 - LS2[3] / 2, Z2 + LS2[3] / 2)).cut(cyl(LS2[3], (LS2[0] + LS2[3] / 2, wi0 - 1, Z2), (LS2[0] + LS2[3] / 2, wo1 + 1, Z2))).cut(cyl(LS2[3], (LS2[1] - LS2[3] / 2, wi0 - 1, Z2), (LS2[1] - LS2[3] / 2, wo1 + 1, Z2)))
rd2 = relief(TL); zt2, zb2 = Z2 + HB, Z2 - HB
# B2c: inboard wall + top web (wi0 .. wo0) + lip
B2c = stadium_xz((0, Z2), (X3, Z3), HB, wi0, wi1).fuse(box(0, X3, wi0, wo0, zt2 - TL, zt2)).fuse(box(LIPT[0], LIPT[1], wo0 - TL, wo0, zt2 - SK, zt2)).clean()
RWR = 7.0      # 2026-12-11 r9c: every wall relief of the links is 7 wide with a round end (were 4 wide, square: 200-257 MPa at the tips at G2o)
RWR3 = float(os.environ.get('RWR3', 10.0))   # 2026-12-14 s17c B2: G2o- TT3 1.06 / 1.05 / 1.01 (c/m/f, falling) at the J3-end relief tip (266, -37.7, 191): J3-end relief 7 -> 10 wide (round end r 5)
for x0_, w_ in ((-RWR, RWR), (X3, RWR3)): B2c = B2c.cut(box(x0_, x0_ + w_, wi0 - 1, wi1 + 1, zt2 - rd2, zt2 + 1)).cut(cyl(w_, (x0_ + w_ / 2, wi0 - 1, zt2 - rd2), (x0_ + w_ / 2, wi1 + 1, zt2 - rd2)))                   # wall reliefs at the web ends
for x0_ in (LIPT[0] - 4.0, LIPT[1]): B2c = B2c.cut(box(x0_, x0_ + 4.0, wo0 - rd2, wo0 + 0.5, zt2 - TL - 1, zt2 + 1))   # web reliefs at the lip ends
B2c = _ls2(B2c)
J2B = [p_ for k_, p_ in enumerate(pcd(0, Z2, 18, 12, 0)) if k_ % 4]; J2P = pcd(0, Z2, 19.5, 3, 0)   # 2026-12-13 Codex A01: DM-J10010L install drawing p1 = 30 deg grid,
B2c = holes_y(B2c, J2B, 5.5, wi0 - 1, wi1 + 1)                        # 9 x M5 on PCD 36 at the 30 deg positions that are not pins (was 9 at 40 deg: would not fit the motor)
B2c = holes_y(B2c, J2P, 5.4, wi0 - 1, wi1 + 1)  # Astra r2 #4: 5.4 (5.25 left 0.036 radial worst case)  # 2026-12-15 Astra r1 #5: 5.25 so SCS +-0.127 + taper still clears an m6 d5 pin (frozen STEP had 5.05)
                        # 3 x d5 factory pins (3 proud) on r 19.5 at 0/120/240: laser clearance holes (V1 upper.py J2_PINS)
B2c = holes_y(B2c, [(PBX, PBZ)], 8.2, wi0 - 1, wi1 + 1)                                # post B shoulder (d8) far support
B2c = holes_y(B2c, [(X3, Z3)], 5.0, wi0 - 1, wi1 + 1)                                  # M6 tap: d8 shoulder screw SS3 (KFL08 BRG3)
B2c = holes_y(B2c, [(x, ZSC) for x in CAPX], 2.5, wo0 - TL - 1, wo0 + 1)               # M3 pre-taps in the lip
B2c = holes_y(B2c, [(x, ZSB) for x in CAPB], 3.4, wi0 - 1, wi1 + 0.02)
# B2u: outboard wall + bottom web (wi1 .. wo1) + lip tabs
B2u = stadium_xz((0, Z2), (X3, Z3), HB, wo0, wo1).fuse(box(0, XWE, wi1, wo1, zb2, zb2 + TL))
for a_, b_ in LIPB: B2u = B2u.fuse(box(a_, b_, wi1, wi1 + TL, zb2, zb2 + SK))
B2u = B2u.clean()
B2u = B2u.cut(box(-4.0, 0.0, wo0 - 1, wo1 + 1, zb2 - 1, zb2 + rd2))
RW2 = float(os.environ.get('RW2', 6.0))                # 2026-12-11 r9: wall relief at the J3 end of the bottom web: round-ended slot RW2 wide (was 4 wide, square: hot spot of the screw-only seam run)
B2u = B2u.cut(box(XWE, XWE + RW2, wo0 - 1, wo1 + 1, zb2 - 1, Z3 - 22.0))   # t3: top Z3-26 -> Z3-22 so the slot still opens into the d62 bore over its full width at XWE 243.5 (no sliver)      # the relief opens into the J3 bore on purpose: no slot tip, no thin bridge under the bore
for a_, b_ in LIPB:
    for x0_ in (a_ - 4.0, b_): B2u = B2u.cut(box(x0_, x0_ + 4.0, wi1 - 0.5, wi1 + rd2, zb2 - 1, zb2 + TL + 1))
B2u = _ls2(B2u)
B2u = holes_y(B2u, [(X3, Z3)], 62, wo0 - 1, wo1 + 1)                                  # J3 front section d61 through the wall
B2u = holes_y(B2u, J3SH, 4.5, wo0 - 1, wo1 + 1)                    # J3 shoulder 8 x M4 PCD 68
B2u = notches(B2u, 'XZ', (X3, Z3), J3SH, 31.0, 4.5, wo0 - 1, wo1 + 1)    # Codex A06: open notches into the d62 bore (LESSONS D15)
B2u = holes_y(B2u, [(0, Z2)], 49.0, wo0 - 1, wo1 + 1)                                  # J2 spring hub: d49 = outboard lip of the 6808 outer ring (housing abutment <= 50)
B2u = holes_y(B2u, BRPH + [PBTH], 4.5, wo0 - 1, wo1 + 1)                               # 5 x M4 ISO 7380 button heads (plain d4.5; 2026-12-14 no countersink in the frozen SCS set) into the steel BRP / PBT taps
B2u = holes_y(B2u, [(x, ZSC) for x in CAPX], 3.4, wo0 - 0.02, wo1 + 1)
B2u = holes_y(B2u, [(x, ZSB) for x in CAPB], 2.5, wi1 - 1, wi1 + TL + 1)
B2u = holes_y(B2u, [(X3 - 44 - 6.9, Z3), (X3 - 44 + 6.9, Z3)], TIEd, wo0 - 1, wo1 + 1)   # J3 loop tie, link 2
B2c = holes_y(B2c, [(150.0, 186.5)], TIEd, wi0 - 1, wi1 + 1)                           # J2 loop exit tie: hole + window edge (2026-12-14 SCS: z 187.5 -> 186.5, 12.6 -> 13.6 from the bend CL)
B2u = B2u.cut(cyl(3.4, (22.0, 4.5, Z2 - HB - 1), (22.0, 4.5, Z2 - HB + TL + 1))); B2c = B2c.cut(cyl(3.4, (22.0, 4.5, Z2 + HB - TC - 1), (22.0, 4.5, Z2 + HB + 1)))      # cover CV_UAR
P['B2u'] = (B2u, 2, 'bracket')
P['B2c'] = (B2c, 2, 'bracket')

# ---------------------------------------------------------------- J2 balancer (rev 5, user 2026-12-08 "yeah we shld do spring"): ONE Century 81046CS inside the box
# V1 package-B geometry (cad/arm_b/spring_b.py, out/spring_choice.json): post A a 25 / alpha 108 (stationary), post B (121, -24) in F2, Le 119 (d8 posts).
# Two 80911CS (V1 T1) do not fit: the box is 53 wide inside and the 6808 stack takes 8.6 of it; one 1 in OD coil needs 25.4 + 2 x 2 clear.
# Box side (link 2, bench): BRP steel .250 on the outboard wall inner face = 6808 seat (bore 52.1) + 4 x M4 taps; RET .063 holds the outer ring inboard
#   (4 x M3 into BRP taps); PBT steel .250 tab = post B tap (M6, 1.06 D steel) + 1 x M4 csk; post B ISO 7379 d8 x 55 from inboard, head floating 4.2 off the wall.
# Fixed side (link 1): CORE printed d39.9 through the cheek bore and the 6808 inner ring, clamped by 3 x M6x40 from the ADP (Al .250 on the cheek outer face,
#   6 x M4 ISO 7380 into cheek taps) into the SPP (steel .250, M6 taps 1.06 D steel); post A ISO 7379 d8 x 20 in the SPP. Same scheme as V1 J2 concept 2 rev j.
T063 = 1.59; T250S = 6.35
BW0 = wo0 - 7.0                                                  # 6808 (40 x 52 x 7): outer face on the wall lip at wo0
brp0 = wo0 - T250S
BRP = cyl(72, (0, brp0, Z2), (0, wo0, Z2))
for _x, _z in BRPH: BRP = BRP.fuse(cyl(16.4, (_x, brp0, _z), (_x, wo0, _z)))   # 2026-12-15 Astra r2 #3: ears so the M4 taps keep 6.5 >= 1 t to the edge (was 2.8 on the d72 disc)
BRP = BRP.clean().cut(cyl(52.4, (0, brp0 - 1, Z2), (0, wo0 + 1, Z2)))  # 2026-12-15 Astra r1 #5: slip fit (52.1 could be 0.03-0.15 interference with SCS tol + taper)

BRP = holes_y(BRP, BRPH, 3.3, brp0 - 1, wo0 + 1)                  # M4 pre-tap (steel, 1.59 D)
RETH = [(31.0 * math.cos(math.radians(a_)), Z2 + 31.0 * math.sin(math.radians(a_))) for a_ in (90.0, 202.5, 337.5)]   # 2026-12-15 Astra r3 #1: 3 screws spread round the ring (bearing centre inside their triangle), 22.5 deg from the M4 ears, clear of the bottom chord   # 2026-12-15: PCD 62 (was 60) so the M3 tap wall to the 52.25 bore is 3.6 >= 0.5 t (D15)
BRP = holes_y(BRP, RETH, 2.5, brp0 - 1, wo0 + 1).cut(box(-50, 50, brp0 - 1, wo0 + 1, Z2 - 60, 130.2))   # 2026-12-15 r2: the d72 disc dipped 0.77 into the B2u bottom-bend radius (top z 129.23): flat chord at z 130.2                  # M3 pre-tap for the RET screws
P['BRP'] = (BRP, 2, 'bracket')
RET = cyl(72, (0, BW0 - T063, Z2), (0, BW0, Z2)).cut(cyl(49.0, (0, BW0 - T063 - 1, Z2), (0, BW0 + 1, Z2)))
RET = holes_y(RET, RETH, 3.4, BW0 - T063 - 1, BW0 + 1).cut(box(-50, 50, BW0 - T063 - 1, BW0 + 1, Z2 - 60, 130.2))   # r2: flat chord at z 130.2 like BRP          # (the M4x10 csk tips stop 0.4 inside the BRP)
P['RET'] = (RET, 2, 'bracket')
P['BRGo'] = (cyl(52, (0, BW0, Z2), (0, wo0, Z2)).cut(cyl(48, (0, BW0 - 1, Z2), (0, wo0 + 1, Z2))), 2, 'bought')   # 6808 outer ring (turns with the box)
P['BRGi'] = (cyl(44, (0, BW0, Z2), (0, wo0, Z2)).cut(cyl(40, (0, BW0 - 1, Z2), (0, wo0 + 1, Z2))), 1, 'bought')   # 6808 inner ring (fixed, on the CORE)
PBT = rnd(box(92.0, PBTH[0] - 6 + 38.4, brp0, wo0, PBZO - 8, PBZO - 8 + 25.7), '|Y', 4.0)   # 2026-12-15 T3E/T3H (Astra r5-r6): xmin 100 -> 92 (order part r5_fallback/lift_PBT_A36_250_qty1_fb.step): moves the prying edge off the bend-ligament hot spot   # 2026-12-13 Codex A03: 38.4 x 25.7 (SCS steel tapping minimum 25.4 x 38.1, scs_check TAP_MIN_PART; was 30 x 17). Grows +x and up only: bottom stays 7.3 above the web inner face
PBT = holes_y(PBT, [(PBX, PBZ)], 5.0, brp0 - 1, wo0 + 1); PBT = holes_y(PBT, [PBTH], 4.5, brp0 - 1, wo0 + 1)   # 2026-12-13: M4 now clearance (taps into PBS)
# 2026-12-13 Codex A09: post B goes in from inboard AFTER B2c closes, so its 3 loose M6 washers (OD 12) could not be placed (B2c hole 8.2).
# PBS = steel .187 spacer, PBT outline, on PBT's inner face: replaces the washers (4.75 vs 4.8) and is held by the PBT M4 (M4x16 csk, now tapped in PBS) before the box closes.
PB_SP = 6.35   # 2026-12-15 Astra r3 #2: PBS .187 -> .250 so the post-B M6 tip stops 1.70 inside PBT (stack 12.70 vs thread 11; was 11.10, 0.10 clearance); no loose shim (could not pass the d8.2 B2c hole), no B2u hole (11.6 < 13 from the bend)
PBS = rnd(box(PBTH[0] - 8.5, PBTH[0] - 6 + 38.4, brp0 - PB_SP, brp0, 129.5, PBZO - 8 + 25.7), '|Y', 4.0)   # 2026-12-15 Astra r4 #1: x from 97.5, z from 129.5 so the M4 tap keeps 6.8 / 7.0 >= 1 t (D15); 6.35 clear of B2u
PBS = holes_y(PBS, [(PBX, PBZ)], 6.4, brp0 - PB_SP - 1, brp0 + 1); PBS = holes_y(PBS, [PBTH], 3.3, brp0 - PB_SP - 1, brp0 + 1)   # 2026-12-15 Astra r6: d6.4 as in the r1 order part (post-B seat annulus d8 / d6.4; bearing seat, M6 clears 0.2)
P['PBS'] = (PBS, 2, 'bracket')
P['PBT'] = (PBT, 2, 'bracket')
SPP0, SPP1 = 1.5, 1.5 + T250S                                    # SPP clear of the RET screw heads (to BW0 - T063 - 1.65 = 8.91) by 1.06
PA_R, PA_AL = 22.75, 110.0   # 2026-12-15 Astra r1 #1: was r25 / 108 (spring 1 compressed below its closed length at q2 106-133)
_PA0 = (25 * math.cos(math.radians(108)), Z2 + 25 * math.sin(math.radians(108)))   # frozen post A (lobe kept)
PAX, PAZ = PA_R * math.cos(math.radians(PA_AL)), Z2 + PA_R * math.sin(math.radians(PA_AL))
SPP = cyl(44, (0, SPP0, Z2), (0, SPP1, Z2)).fuse(cyl(18, (_PA0[0], SPP0, _PA0[1]), (_PA0[0], SPP1, _PA0[1]))).fuse(cyl(18.6, (PAX, SPP0, PAZ), (PAX, SPP1, PAZ)))   # frozen lobe (old A) + d18.6 lobe at the new A (edge 6.72 >= t)
_ang = math.atan2(PAZ - Z2, PAX); _n = (math.cos(_ang + math.pi / 2), math.sin(_ang + math.pi / 2))
_web = [(0 + 18 * _n[0], Z2 + 18 * _n[1]), (PAX + 8 * _n[0], PAZ + 8 * _n[1]), (PAX - 8 * _n[0], PAZ - 8 * _n[1]), (0 - 18 * _n[0], Z2 - 18 * _n[1])]
SPP = SPP.fuse(prof('XZ', _web, SPP0, SPP1)).clean()
COREH = pcd(0, Z2, 12.5, 3, 30) if os.environ.get('OLD_ADP') else pcd(0, Z2, 12.5, 6, 30)
SPP = holes_y(SPP, COREH + [(PAX, PAZ)], 5.0, SPP0 - 1, SPP1 + 1); SPP = holes_y(SPP, [(0, Z2)], 10.2, SPP0 - 1, SPP1 + 1)
P['SPP'] = (SPP, 1, 'bracket')
CORE = cyl(39.9, (0, SPP1, Z2), (0, co1 if os.environ.get('OLD_ADP') else co0, Z2)).fuse(cyl(10.0, (0, SPP1 - 5.0, Z2), (0, SPP1, Z2)))
CORE = holes_y(CORE, COREH, 6.6 if os.environ.get('OLD_ADP') else 6.1, SPP1 - 1, co1 + 1)
P['CORE'] = (CORE, 1, 'print')
ADP0, ADP1 = co1, co1 + T250
ADP = holes_y(holes_y(cyl(80, (0, ADP0, Z2), (0, ADP1, Z2)), ADPH, 4.5, ADP0 - 1, ADP1 + 1), COREH, 6.4, ADP0 - 1, ADP1 + 1)
if os.environ.get('OLD_ADP'): P['ADP'] = (ADP, 1, 'bracket')
else:
    B1o = holes_y(B1o, COREH, 6.4, co0 - 1, co1 + 1); P['B1o'] = (B1o.clean(), 1, 'bracket'); G['B1']['brg'] = COREH
SPW = -13.5; SPD = 25.4                                          # spring plane (coil -26.2 .. -0.8: SPP inboard face 1.5, J2 M5 heads to -28.94)
PA_L, PB_L, PA_SP = 16.0, 50.0, 4.8                           # r6: post A = d8 x 16 on 3 x M6 washers (4.8): a bare d8 x 20 put its 11 mm thread tip at y 12.5, into RET (10.56) / the 6808. Post B = d8 x 50 on the same washers: the d8 x 55 thread ran 4.65 into the outboard wall
P['SPR'] = (cyl(SPD, (PAX, SPW, PAZ), (PBX, SPW, PBZ)), 2, 'spring')   # drawn at home only; the q2 range is checked analytically (spring_check)
G['SPRING'] = dict(pn='Century 81046CS', od=SPD, plane=SPW, A=(PAX, PAZ), B=(PBX, PBZ), a=PA_R, alpha=PA_AL, Le=119.0,
                   SPP=(SPP0, SPP1), RET=(BW0 - T063, BW0), BRP=(brp0, wo0), m5_head_w=wi1 + 5.0, skirt_in=(wi1, wi1 + TC), HB=HB, TL=TL)
STEEL = {'BRP', 'PBT', 'PBS', 'SPP'}
def spring_check(q0=-15, q1=190):
    # box frame: the fixed post A turns by -q2 about J2; the coil (d SPD) must stay inside the box webs; w band is clear of every other part by layout
    k, Fi, Fmax, dmax = 8.756, 120.1, 507.1, 53.34                # 81046CS (spring_b CAT, N/mm, N)
    zt, zb = HB - TC, -(HB - TL); out = dict(rows=[], min_top=1e9, min_bot=1e9, Fmax=0.0)
    for q in range(q0, q1 + 1, 5):
        d = math.radians(PA_AL - q); ax, az = PA_R * math.cos(d), PA_R * math.sin(d); bx, bz = PBX, PBZ - Z2
        L = math.hypot(bx - ax, bz - az); x = L - 119.0; out['Lmin'] = min(out.get('Lmin', 1e9), L); F = Fi + k * x if x > 0 else 0.0; arm = (bx * az - bz * ax) / L
        out['min_top'] = min(out['min_top'], zt - (max(az, bz) + SPD / 2)); out['min_bot'] = min(out['min_bot'], (min(az, bz) - SPD / 2) - zb)
        out['Fmax'] = max(out['Fmax'], F); out['rows'].append((q, round(L, 1), round(F, 0), round(F * arm / 1000, 2)))
    out['Lmin_margin'] = round(out['Lmin'] - (119.0 - 2 * (17.9 - 8.0)), 2); assert out['Lmin_margin'] >= 3.0, ('K-SPRLMIN1: spring 1 below closed length + 3', out['Lmin'])   # eye play 2 x (ID 17.9 - post 8)
    out['F_over_Fmax'] = round(out['Fmax'] / Fmax, 2); out['ext_max_over_dmax'] = round(max(r[1] for r in out['rows']) - 119.0, 1) / dmax
    return out
G['SPRING']['check'] = spring_check()
print('J2 spring check', {k_: v_ for k_, v_ in G['SPRING']['check'].items() if k_ != 'rows'}, flush=True)
o3 = (X3, W_J3OUT, Z3); s, r = m6248(o3, (0, 1, 0)); P['J3'] = (s, 2, 'motor'); P['J3rot'] = (r, 3, 'rotor')
G['TL'] = TL
G['B2'] = dict(wi=[wi0, wi1], wo=[wo0, wo1], HB=HB, j2_out=J2B, j3_sh=J3SH)
G['B2']['brp'] = BRPH + [PBTH]; G['B2']['pb'] = (PBX, PBZ)

# ---------------------------------------------------------------- B3 forearm (V1 dogleg layering): ONE bent U = 2 L-shaped walls + top web, 2 bends
# J3 sits at the forearm's lower-rear corner (V1); the body runs level at J4 height (RISE above J3), so folded it stacks on the upper arm.
L3 = math.hypot(L2, RISE); u = (L2 / L3, RISE / L3); nrm = (-u[1], u[0])
fo0, fo1 = W_J3OUT, W_J3OUT + T3                         # outboard wall on the J3 output (from 40.90)
fi1 = wi0 - 3.0; fi0 = fi1 - T3I                         # inboard wall to -41.0 (3 mm outside the upper-arm wall at the elbow ear)
R3 = HF                                                 # ear radius about J3
XB0 = X3 - R3                                           # body rear end (above J3)
def hull(pts):
    pts = sorted(set(pts)); lo, hi = [], []
    cr = lambda o, a_, b_: (a_[0] - o[0]) * (b_[1] - o[1]) - (a_[1] - o[1]) * (b_[0] - o[0])
    for q in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], q) <= 0: lo.pop()
        lo.append(q)
    for q in reversed(pts):
        while len(hi) >= 2 and cr(hi[-2], hi[-1], q) <= 0: hi.pop()
        hi.append(q)
    return lo[:-1] + hi[:-1]
def circ(cx, cz, r, n=48): return [(round(cx + r * math.cos(2 * math.pi * k / n), 4), round(cz + r * math.sin(2 * math.pi * k / n), 4)) for k in range(n)]
KE = float(os.environ.get('KE', 70.0))                  # ear: the J3 disc steps up to the body bottom KE ahead of J3 (V1 elbow look)
RC = 20.0; RFIL = float(os.environ.get('RFIL', 30.0))   # rear-top corner radius; concave ear-to-body fillet radius
def arc(cx, cz, r, a0, a1, n=10): return [(round(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), 4), round(cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)), 4)) for k in range(n + 1)]
TOPR = arc(XB0 + RC, Z4 + HF - RC, RC, 90, 180)        # rounded rear-top corner (replaces the sharp corner)
EAR = hull(circ(X3, Z3, R3) + TOPR + [(XB0, Z4 - HF), (X3 + KE, Z4 - HF), (X3 + KE, Z4 + HF)])
BODY = hull(circ(X4, Z4, HF) + TOPR + [(XB0, Z4 - HF)])
def _fillet_pts():                                       # concave fillet where the ear's lower edge meets the body bottom
    i = EAR.index((X3 + KE, Z4 - HF)); n_ = len(EAR)
    nb = [EAR[(i - 1) % n_], EAR[(i + 1) % n_]]; q = min(nb, key=lambda t: t[1])      # the ear neighbour going down toward J3
    C = (X3 + KE, Z4 - HF); d1 = (1.0, 0.0); L = math.hypot(q[0] - C[0], q[1] - C[1]); d2 = ((q[0] - C[0]) / L, (q[1] - C[1]) / L)
    th = math.acos(d1[0] * d2[0] + d1[1] * d2[1]); tl = RFIL / math.tan(th / 2)
    t1 = (C[0] + d1[0] * tl, C[1] + d1[1] * tl); t2 = (C[0] + d2[0] * tl, C[1] + d2[1] * tl)
    bis = (d1[0] + d2[0], d1[1] + d2[1]); bl = math.hypot(*bis); cc = (C[0] + bis[0] / bl * RFIL / math.sin(th / 2), C[1] + bis[1] / bl * RFIL / math.sin(th / 2))
    a1 = math.degrees(math.atan2(t1[1] - cc[1], t1[0] - cc[0])); a2 = math.degrees(math.atan2(t2[1] - cc[1], t2[0] - cc[0]))
    if a2 - a1 > 180: a2 -= 360
    if a1 - a2 > 180: a1 -= 360
    # 12-08 HF44 fix: the polygon's straight edges C-t1 / C-t2 lay ON the body bottom / ear edge; with the 4-decimal rounding the fuse left two
    # near-coincident faces there and gmsh rejected the boundary ("overlapping facets", HF 44 only). The corner point now sits 3 mm INSIDE the
    # material (against the bisector), so only the arc is new boundary; the arc is unrounded. Visible outline unchanged.
    Cin = (C[0] - bis[0] / bl * 3.0, C[1] - bis[1] / bl * 3.0)
    return [Cin] + arc_raw(cc[0], cc[1], RFIL, a1, a2, 12)
def arc_raw(cx, cz, r, a0, a1, n=10): return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
FIL = _fillet_pts()
def _pl(pts, y0, y1): return cq.Workplane('XZ', origin=(0, y0, 0)).polyline(pts).close().extrude(-(y1 - y0)).val()
def slot_y(x0, x1, zc, h, y0, y1): return box(x0 + h / 2, x1 - h / 2, y0, y1, zc - h / 2, zc + h / 2).fuse(cyl(h, (x0 + h / 2, y0, zc), (x0 + h / 2, y1, zc))).fuse(cyl(h, (x1 - h / 2, y0, zc), (x1 - h / 2, y1, zc)))
LS3 = (X3 + KE + 30.0, X4 - 58.0, Z4, 40.0)             # forearm wall lightening slot (body mid-span, on the neutral axis)
def lwall(y0, y1): return _pl(EAR, y0, y1).fuse(_pl(BODY, y0, y1)).fuse(_pl(FIL, y0, y1)).cut(slot_y(LS3[0], LS3[1], LS3[2], LS3[3], y0 - 1, y1 + 1)).clean()
FWE = float(os.environ.get("FWE", X4 - 40.0 if HF < 48 else X4))        # 2026-12-12 r14: X4 - 40 (was - 32): keeper KP_J5 hit the web end at q4 87..92 (sweep_all r14); at - 40 KP_J5 3.59, CP_J5 13.75 at q4 92 (fwe_probe.sh). Top web end (X4 - 26 kept the top J4 shoulder holes out of the die zone when HF < 48; 2026-12-09 J5 rear-window fix: X4 - 32, the J5 socket-A plug passes under the web end at q4 +86..92, CABLES_V2B s3a)
SC0 = float(os.environ.get('SC0', X3 + KE + RFIL)); SC1 = float(os.environ.get('SC1', X4 - 4.0)); SKF = 28.0; ZLC = Z4 - HF + float(os.environ.get("ZLCH", 22.0)); ZLT = Z4 + HF - 19.0   # wave-2 A07: as ZSC. 2026-12-14 SCS DFM: B3c lip M3 taps flagged in the short-tab die zone at 19 (13.2 from the bend CL) -> 20.5 -> 22.0 (16.2 from the bend CL; SCS die half-width measured 14.1 on .187; tap edge 4.7 below the lip top)
SKE = X4 - 42.0                                         # lips stop short of the J4 motor (d76, r 38 + 4)
LIT = (300.0, SKE)                                      # top lip (inboard side): clear of the CV_FAR tabs at the rear
LIDX = (SC0 + 10.0, SKE - 9.0); LIDT = (316.0, 352.0, SKE - 9.0)   # bottom seam: through the outboard wall into the B3c lip; top seam: through the inboard wall into the B3u lip
rd3, rd3i = relief(T3), relief(T3I); zt3, zb3 = Z4 + HF, Z4 - HF
# B3u: outboard wall + top web (fi1 .. fo1) + lip
B3u = lwall(fo0, fo1).fuse(box(XB0 + RC, FWE, fi1, fo1, zt3 - T3, zt3)).fuse(box(LIT[0], LIT[1], fi1, fi1 + T3, zt3 - SKF, zt3)).clean()
for x0_ in (XB0 + RC - RWR, FWE): B3u = B3u.cut(box(x0_, x0_ + RWR, fo0 - 1, fo1 + 1, zt3 - rd3, zt3 + 1)).cut(cyl(RWR, (x0_ + RWR / 2, fo0 - 1, zt3 - rd3), (x0_ + RWR / 2, fo1 + 1, zt3 - rd3)))
for x0_ in (LIT[0] - 4.0, LIT[1]): B3u = B3u.cut(box(x0_, x0_ + 4.0, fi1 - 0.5, fi1 + rd3, zt3 - T3 - 1, zt3 + 1))
B3u = holes_y(B3u, pcd(X3, Z3, 12.5, 6, 0), 4.5, fo0 - 1, fo1 + 1)                     # J3 output 6 x M4 PCD 25
B3u = holes_y(B3u, [(X4, Z4)], 62, fo0 - 1, fo1 + 1)                                   # J4 front section
B3u = holes_y(B3u, pcd(X4, Z4, 34, 8, 22.5), 4.5, fo0 - 1, fo1 + 1)                    # J4 shoulder 8 x M4
B3u = notches(B3u, 'XZ', (X4, Z4), pcd(X4, Z4, 34, 8, 22.5), 31.0, 4.5, fo0 - 1, fo1 + 1)   # Codex A06: open notches into the d62 bore (LESSONS D15)
B3u = holes_y(B3u, [(x, ZLC) for x in LIDX], 3.4, fo0 - 0.02, fo1 + 1)
B3u = holes_y(B3u, [(x, ZLT) for x in LIDT], 2.5, fi1 - 1, fi1 + T3 + 1)
# B3c: inboard wall + bottom web (fi0 .. fo0) + lip
B3c = lwall(fi0, fi1).fuse(box(SC0, SC1, fi0, fo0, zb3, zb3 + T3I)).fuse(box(SC0, SKE, fo0 - T3I, fo0, zb3, zb3 + SKF)).clean()
RW3 = float(os.environ.get('RW3', 7.0))      # 2026-12-11 r9: round-ended slots RW3 wide (were 4 wide, square: 257 MPa at G2o beside the J4 support with the support at its real place)
for x0_ in (SC0 - RW3, SC1): B3c = B3c.cut(box(x0_, x0_ + RW3, fi0 - 1, fi1 + 1, zb3 - 1, zb3 + rd3i)).cut(cyl(RW3, (x0_ + RW3 / 2, fi0 - 1, zb3 + rd3i), (x0_ + RW3 / 2, fi1 + 1, zb3 + rd3i)))
B3c = B3c.cut(box(SKE, SKE + 4.0, fo0 - rd3i, fo0 + 0.5, zb3 - 1, zb3 + T3I + 1))
LDS = (445.0, -21.0, 14.0)   # 2026-12-13 wave-2 A07: -21.5 -> -21.0, inboard edge 13.2 (checker asks 13.0). Codex A04: centre -24 -> -21.5 so the inboard edge (y -28.5) is 12.7 from the .187 bend CL (SCS half die 12.5; -31 gave 10.2)                              # 2026-12-11 r9: slot in the free end of the lid (from x, centre y, width) for the J6 lead: with J4 near -90 the lead crosses the lid plane here (diag/j5_r9.py)
LDSB = float(os.environ.get('LDSB', 5.0))   # 2026-12-14 SCS min flange (B2 59 %): the slot no longer runs out of the web end; a LDSB bridge closes it so it is an inner cut-out (cable path at x 452 unchanged; plugs thread through the 14-wide slot)
if not os.environ.get('NO_LDS'): B3c = B3c.cut(box(LDS[0] + LDS[2] / 2, SC1 - LDSB - LDS[2] / 2, LDS[1] - LDS[2] / 2, LDS[1] + LDS[2] / 2, zb3 - 1, zb3 + T3I + 1)).cut(cyl(LDS[2], (LDS[0] + LDS[2] / 2, LDS[1], zb3 - 1), (LDS[0] + LDS[2] / 2, LDS[1], zb3 + T3I + 1))).cut(cyl(LDS[2], (SC1 - LDSB - LDS[2] / 2, LDS[1], zb3 - 1), (SC1 - LDSB - LDS[2] / 2, LDS[1], zb3 + T3I + 1)))
if not os.environ.get('NO_J4BN'): B3c = B3c.cut(box(486.0, SC1 + 10.0, -28.6, -19.4, zb3 - 1, zb3 + T3I + 1))   # 2026-12-14 J4b notch: the J4b loop swings through the slot end at q4 -85..-50 (LDSB bridge gave -2.9); 9.2-wide square notch x 486 -> past the web end; SCS DFM on the notched copy: no min-flange error (main 12-14), FEA = the pre-bridge open-slot part
B3c = holes_y(B3c, [(X3, Z3)], 17, fi0 - 1, fi1 + 1)                                    # J3 inboard support: shoulder screw clearance
B3c = holes_y(B3c, pcd(X3, Z3, 18.5, 2, 90), 3.3, fi0 - 1, fi1 + 1)                       # KFL08: 2 x M4 taps at 37 mm for the flanged bearing unit on the outer face
B3c = holes_y(B3c, [(X4, Z4)], 5.0, fi0 - 1, fi1 + 1)                                   # M6 tap: d8 shoulder screw SS4 (KFL08 BRG4 on the B4 clevis)
B3c = holes_y(B3c, [(x, ZLT) for x in LIDT], 3.4, fi0 - 1, fi1 + 0.02)
B3c = holes_y(B3c, [(x, ZLC) for x in LIDX], 2.5, fo0 - T3I - 1, fo0 + 1)
# 2026-12-15 (s19 assy_check S11 / S15 BLOCKED by BRG3 = checker artefact): the d50 x 12 solid disc swallowed the M4 heads that seat on the ~5 flange (review S1).
# KFL08 envelope now = 2-bolt flange 27 x 48 (long axis along z, through the 37 c-c bolts) x 5 on the wall face + d26 housing x 12; listing 48 x 27 x 11 (BOM row 26, flange thickness UNVERIFIED).
P['BRG3'] = (box(X3 - 13.5, X3 + 13.5, fi0 - 5, fi0, Z3 - 24, Z3 + 24).fuse(cyl(26, (X3, fi0 - 12, Z3), (X3, fi0, Z3))).cut(cyl(8.6, (X3, fi0 - 13, Z3), (X3, fi0 + 1, Z3))), 3, 'bought')
SSL = {3: 25.0, 4: 25.0}      # 2026-12-13: SS3 20 -> 25 (B3c .187: 3 gap + 4.75 wall + 12 KFL08 = 19.75, a 20 shank left the head 0.25 off the bearing)                                    # stock ISO 7379 d8 shanks (r6 fix 2): the head floats 1.8 / 2.1 off the KFL08; the bearing slides on the shank
SS[3] = ((X3, wi0, Z3), (X3, wi0 - SSL[3], Z3), 2)   # 2-bolt self-aligning flanged unit (bore 8) + d8 x M6 shoulder screw into B2u (KFL08 envelope)
B3u = holes_y(B3u, [(313.9, 221.0), (296.3, 273.7), (303.7, 266.3)], TIEd, fo0 - 1, fo1 + 1)                          # J3 loop tie, link 3: hole + ear edge
for x, y in [(X4 - 115, -21.5), (X4 - 115, -8.5), (X4 - 115, 7.0), (325.0, -16.5), (325.0, 0.5), (365.0, -16.5), (365.0, 0.5)]: B3u = B3u.cut(cyl(TIEd, (x, y, zt3 - T3 - 1), (x, y, zt3 + 1)))   # J5 + J6 lead ties, then the Y (2 ties)
# 2026-12-11 r9: the cover screw holes are part of the ordered sheet (were only in covers_v2b.py): CV_FAR in B3c / B3u, CV_UAR in B2c / B2u, CV_SH taps in B1
pass      # 2026-12-11 r10: CV_FAR dropped (user), its 2 holes in B3c / B3u removed
P['B3u'] = (B3u, 3, 'bracket')
P['B3c'] = (B3c, 3, 'bracket')
o4 = (X4, fo0 + 21.75, Z4); s, r = m6248(o4, (0, 1, 0)); P['J4'] = (s, 3, 'motor'); P['J4rot'] = (r, 4, 'rotor')
# CAP4 (2026-12-09, main + V2 electronics, CABLES_V2B s3 option a): J4 port B (+x) stays EMPTY; the branch-B 120 R is in AB2's J4-end plug.
# Printed PETG shroud over the live 48 V pins. Vendor DM-J6248P-2EC (out_cables/probe_sockets.json): rear cover r 28 at arm y 0.15..11.15,
# d76 stator shoulder at y 8.15, port B mouth r 25.7 at +x (arm y 1.1..6.3), rear-cover screws M2.5 (hole r 1.25) at r 26.0 on 45 + 90k.
# Held by the 2 rear-cover screws either side of the port (+-45 deg): the vendor M2.5 (STEP: 11.5 overall, head flush in a d4 x 1.5 c'bore)
# is replaced by ISO 7380 M2.5 x 12 A2 on top of the 2.0 flange (about 8.5 thread left, 3.4 D); no new taps / nuts / adhesive.
# Flange (2.0) on the rear face + hood plate r 29..31 (1.0 off the cover rim), z +-10, ending 0.15 short of the stator shoulder.
# Envelope r <= 32.6 about J4: 13.4 inside the B4 web sweep (r 46).
yR4 = o4[1] - 62.5
C4T, C4R0, C4R1, C4Z = 2.0, 29.0, 31.0, 10.0
C4S = [(X4 + 26.0 * math.cos(math.radians(a_)), Z4 + 26.0 * math.sin(math.radians(a_))) for a_ in (45.0, -45.0)]
_c4 = hull(circ(*C4S[0], 4.5, 24) + circ(*C4S[1], 4.5, 24) + [(X4 + 20.0, Z4 - C4Z), (X4 + C4R1, Z4 - C4Z), (X4 + C4R1, Z4 + C4Z), (X4 + 20.0, Z4 + C4Z)])
CAP4 = prof('XZ', _c4, yR4 - C4T, yR4).fuse(box(X4 + C4R0, X4 + C4R1, yR4 - C4T, yR4 + 7.85, Z4 - C4Z, Z4 + C4Z)).clean()
CAP4 = holes_y(CAP4, C4S, 2.9, yR4 - C4T - 1, yR4 + 1)
P['CAP4'] = (CAP4, 3, 'print')
# the J4 stand-in is d76 down to the rear face; the vendor rear cover is r 28.5 for the last 8.0 (stator shoulder at y 8.15): carve that step on J4 only
P['J4'] = (P['J4'][0].cut(cyl(80, (X4, yR4 - 1, Z4), (X4, yR4 + 8.0, Z4)).cut(cyl(57, (X4, yR4 - 2, Z4), (X4, yR4 + 9, Z4)))), 3, 'motor')
G['CAP4'] = dict(material='PETG', screws='2 x J4 rear-cover screw positions, ISO 7380 M2.5 x 12 A2 replaces the vendor screw', pts=C4S, y_rear=yR4, t=C4T, hood_r=(C4R0, C4R1), hood_z=C4Z)
G['B3'] = dict(t=T3, ti=T3I, fo=[fo0, fo1], fi=[fi0, fi1], HF=HF, u=u, n=nrm, L3=L3, sc0=SC0, layout='dogleg', xb0=XB0, j3_out=pcd(X3, Z3, 12.5, 6, 0), brg3=pcd(X3, Z3, 18.5, 2, 90), j4_sh=pcd(X4, Z4, 34, 8, 22.5))

# ---------------------------------------------------------------- B4 wrist clevis (T4): U around the forearm end + 1 bend into the J5 tab (3 bends)
# Outboard leg on the J4 output; inboard leg carries the J4 support bearing (BRG4, shoulder screw into the forearm inboard wall);
# web (y-z plane) in front of the forearm end at r XW > HF; J5 tab bends forward off the web top. J5 axis z at (X5, w 0), rear face up.
wb0 = o4[1]; wb1 = wb0 + T4                             # outboard leg on the J4 output face 62.65
il0 = (fi1 - 3.18) - T125 - 3.0 - 4.75; il1 = il0 + T4      # 2026-12-13: B4 held where it was when B3c went .125 -> .187 (gap to the B3c wall 4.58 -> 3.01)            # inboard leg: inner face kept (gripper passes it at q4 92 / q5 -90); the .250 grows toward the forearm, gap 4.58 (r6 has no skirt there any more)
XW = HF + 2.0; RL = float(os.environ.get('RL', 45.0))                                    # web at x_rel 50 (forearm end r 48: 2 mm in any q4); leg disc r 45 about J4
TSH5 = float(os.environ.get('TSH5', 0.762))   # 2026-12-15 Astra #3 (t3): SH5 shim (304 SS .030) under the J5 rear face: rim r 28.5 off the tab-bend R6.35 (0.67 nominal, 0.56 at +0.5 bend error); link 5+ moved -TSH5 at the end (B5 frozen)
zf0 = Z4 + float(os.environ.get('ZF', 25.5)); zf1 = zf0 + T4; o5z = zf0 - 56.5   # tab underside = J5 rear face; J5 output face Z4 - 31 (was -16: J6 rear holes sat in B5's bend die zone)
XF1 = X5 + 30.0; TW = 29.0                              # tab half-width / tip radius 29 about J5 (J5 rear PCD 38 + heads 21.9). r5b: was 32, which reached into the B5 tombstone (inner face r 31.5) at every q5
LR4 = float(os.environ.get('LR4', 30.0))                  # 2026-12-11: legs taper from r 30 about J4 to the full web height (-70 g with the .250; the web, stop and ties unchanged)
def leg(y0, y1): return prof('XZ', hull(circ(X4, Z4, LR4, 48) + [(X4 + XW - 14.0, Z4 - RL), (X4 + XW + T4, Z4 - RL), (X4 + XW + T4, zf1), (X4 + XW - 14.0, zf1)]), y0, y1)
web4 = box(X4 + XW, X4 + XW + T4, il0, wb1, Z4 - RL, zf1)
_tx, _rd4 = X4 + XW + T4, relief(T4); _kx, _ky = X5 - 18.0, 29.5      # r8 2026-12-11: edges pulled in to y +-33 right after the bend; the straight taper crossed the top of the J6 can (y 36.2, z > tab) at q5 +-90
tab = prof('XY', [(X4 + XW, il0), (X4 + XW, wb1), (_tx + 2.0, wb1), (_tx + _rd4 - 4.0, wb1 - _rd4 + 1.0), (_kx, _ky), (X5, TW)] + arcp(X5, 0, TW, 90, -90) + [(_kx, -_ky), (_tx + _rd4 - 4.0, il0 + _rd4 - 1.0), (_tx + 2.0, il0)], zf0, zf1)   # end rounded about the J5 axis   # full web width at the bend (round 3: 64-wide root failed PKA4 0.81), tapering to J5
B4 = leg(wb0, wb1).fuse(leg(il0, il1)).fuse(web4).fuse(tab).clean()
_rd = relief(T4); _xo = X4 + XW + T4                      # r6: SCS corner reliefs where the 2 leg bends meet the tab bend (the flat needs them; the hot spot sat on this corner)
B4V = os.environ.get('B4V', '0'); SLH = float(os.environ.get('SLH', 8.0)); LGX = float(os.environ.get('LGX', 19.0))   # r6b (main, 2026-12-11): the relief is a round-ended slot in the LEGS; the tab keeps its full width through the bend
if B4V == '0':
    RB4 = float(os.environ.get('RB4', 6.0)); _e = 0.293 * RB4      # 2026-12-11 r9: the inner corner of the relief gets r 6, the cut grows by 1.8 so the arc still passes outside both bend zones (square: 216 MPa at PKA4)
    for ya, yb, yi, sg in ((il0 - 1, il0 + _rd + _e, il0 + _rd + _e - RB4, 1), (wb1 - _rd - _e, wb1 + 1, wb1 - _rd - _e + RB4, -1)):
        _z = zf1 - _rd - _e; _x0, _x1 = _xo - _rd, X4 + XW + _rd
        B4 = B4.cut(box(_x0, _x1, min(yi, ya if sg > 0 else yb), max(yi, ya if sg > 0 else yb), _z, zf1 + 1)).cut(box(_x0, _x1, ya, yb, _z + RB4, zf1 + 1)).cut(cyl(2 * RB4, (_x0, yi, _z + RB4), (_x1, yi, _z + RB4)))
else:
    _z0 = zf1 - _rd                                      # tab bend runs z0 .. zf1
    for ya, yb, yl0, yl1, sg in ((il0 - 1, il0 + _rd, il0 - 1, il1, 1), (wb1 - _rd, wb1 + 1, wb0, wb1 + 1, -1)):
        ye = (yb - SLH / 2) if sg > 0 else (ya + SLH / 2)
        B4 = B4.cut(box(X4 + XW - 1, _xo + 1, *sorted((ya if sg > 0 else yb, ye)), _z0 - SLH, _z0)).cut(cyl(SLH, (X4 + XW - 1, ye, _z0 - SLH / 2), (_xo + 1, ye, _z0 - SLH / 2)))
        B4 = B4.cut(box(X4 + XW - LGX, X4 + XW, yl0, yl1, _z0 - SLH, zf1 + 1))      # leg top lowered beside the web: clears the tab in the flat
B4 = holes_y(B4, pcd(X4, Z4, 12.5, 6, 0), 4.5, wb0 - 1, wb1 + 1)                      # J4 output 6 x M4 PCD 25
B4 = holes_y(B4, [(X4, Z4)], 17, il0 - 1, il1 + 1)                                    # J4 support: shoulder screw clearance
B4 = holes_y(B4, pcd(X4, Z4, 18.5, 2, 90), 3.3, il0 - 1, il1 + 1)                       # KFL08: 2 x M4 taps at 37 mm for the flanged bearing unit on the outer face
# 2026-12-09 J5 rear-window fix (main-approved, CABLES_V2B s3a): the J5 can is clocked +15 deg (rear M3 holes at 60 + 90k), so its socket A
# points to phi 195 (back, inboard) and socket B to phi 15 (capped, CAP5). The 4340P sockets sit midway between the rear holes (probe_sockets.json).
# The straight socket-A plug runs back through a slot in the tab (+-9 about phi 195, from r 25 about J5) that continues through the tab-web
# bend and down the web to Z4 + 13.95 (web opening y ~ -20..0, 16.4 tall); inside corners R3.
J5CLK = float(os.environ.get('J5CLK', 15.0)); J5PHI = 180.0 + J5CLK
J5R = [(X5 + 19 * math.cos(math.radians(45 + J5CLK + 90 * k)), 19 * math.sin(math.radians(45 + J5CLK + 90 * k))) for k in range(4)]
J5R = [p_ for k_, p_ in enumerate(J5R) if k_ != 1]   # 2026-12-13 Codex A04: the 150 deg hole sat 16.2 from the tab bend CL (SCS .250 half die 20; no J5 clock 0..15 passes, best 19.25). Omitted: 3 x M3 on r 19 hold 11.7 N.m by friction at 1 N.m (1.30 at the J5 host cap 9; FW_LIMIT 18 is structural only; t4 2026-12-15), 75 N.m in bearing
for k_, (x, y) in enumerate(J5R): B4 = B4.cut(cyl(3.4, (x, y, zf0 - 1), (x, y, zf1 + 1)))   # J5 rear 4 x M3 PCD 38; the one at 150 deg is 16 from the tab bend CL (SCS .250 asks 20): d3.8 so a slightly pulled hole still takes the M3
if not os.environ.get('NO_J5WIN'):
    W5Z0 = Z4 + 13.95; W5R0, W5R1, W5H = 25.0, 54.0, 9.0
    _w = cq.Workplane('XY').box(W5R1 - W5R0, 2 * W5H, zf1 + 2 - W5Z0, centered=False).translate((W5R0, -W5H, W5Z0))
    _w = _w.edges('|X and <Z').fillet(3.0).edges('|Z and <X').fillet(3.0).val()                # R3 at the web-window bottom corners and the slot end
    B4 = B4.cut(_w.rotate(V(0, 0, 0), V(0, 0, 1), J5PHI).translate(V(X5, 0, 0)))
C5T = 2.5; C5R0, C5W0, C5W1, C5A = 18.5, 29.2, 30.4, 19.2                      # CAP5: flange t / inner r; wall r band (B5 plate r 31.5: 1.1); half angle
C5S = (X5 + 23.0 * math.cos(math.radians(J5CLK)), 23.0 * math.sin(math.radians(J5CLK)))   # its single M3 tap in the tab (r 23 on the port-B radius)
B4 = B4.cut(cyl(2.5, (C5S[0], C5S[1], zf0 - 1), (C5S[0], C5S[1], zf1 + 1)))   # M3 pre-tap (.190 = 1.6 D); M3 x 6 through the 2.5 flange leaves the tip 1.3 above the J5 rear face
for y in (-27.0, -18.2): B4 = B4.cut(cyl(TIEd, (X4 + XW - 1, y, 257.0), (X4 + XW + T4 + 1, y, 257.0)))       # J6 lead tie on the web rear face
P['B4'] = (B4, 4, 'bracket')
# 2026-12-15 (s19 assy_check S11 / S15 BLOCKED by BRG4 = checker artefact): the d50 x 12 solid disc swallowed the M4 heads that seat on the ~5 flange (review S1).
# KFL08 envelope now = 2-bolt flange 27 x 48 (long axis along z, through the 37 c-c bolts) x 5 on the wall face + d26 housing x 12; listing 48 x 27 x 11 (BOM row 26, flange thickness UNVERIFIED).
P['BRG4'] = (box(X4 - 13.5, X4 + 13.5, il0 - 5, il0, Z4 - 24, Z4 + 24).fuse(cyl(26, (X4, il0 - 12, Z4), (X4, il0, Z4))).cut(cyl(8.6, (X4, il0 - 13, Z4), (X4, il0 + 1, Z4))), 4, 'bought')
SS[4] = ((X4, fi0, Z4), (X4, fi0 - SSL[4], Z4), 3)   # flanged unit + d8 x M6 shoulder screw into B3u (KFL08 envelope)
# 2026-12-14 user (via main): the shoulder screws looked too long (bare shank between head and bearing). Printed PETG spacer sleeves under the heads
# fill that float but stay clear of the KFL08 inner ring at the tallest unit height (12 +1): SS3 float 5.25 nom -> 4.0 sleeve (gap 1.25 nom / 0.25 min);
# SS4 float 3.65 nom -> 2.5 sleeve (gap 1.15 / 0.15). The inner ring is held on the shank by its own set screws, so the head never needs to clamp it.
SSP = {3: 4.0, 4: 2.0}   # 2026-12-14 review: SSP4 2.5 -> 2.0 (1.6 nominal gap to the unverified 12 mm KFL08 envelope)
for _j, _ax, _lk in ((3, (X3, Z3), wi0), (4, (X4, Z4), fi0)):
    _yh = _lk - SSL[_j]; P[f'SSP{_j}'] = (cyl(13.0, (_ax[0], _yh, _ax[1]), (_ax[0], _yh + SSP[_j], _ax[1])).cut(cyl(8.4, (_ax[0], _yh - 1, _ax[1]), (_ax[0], _yh + SSP[_j] + 1, _ax[1]))), _j - 1 if _j == 3 else 3, 'print')
o5 = (X5, 0.0, o5z); s, r = m4340(o5, (0, 0, -1)); P['J5'] = (s, 4, 'motor'); P['J5rot'] = (r, 5, 'rotor')
# CAP5 (2026-12-09): printed PETG lid over the EMPTY J5 socket B (phi 15, mouth r 26.6, 1.3..6.5 below the rear face) and its live 48 V pins.
# Flange on the tab top (sector r 18.5..30.4, phi 15 +- 19.2) + a wall hanging just outside the tab tip (r 29.2..30.4) down to Z4 + 18.
# Only ~3 mm exist between the can (r 28.5) and the B5 plate (r 31.5): the wall keeps 1.1 to the plate and sits 1.75 above the J6 rear screw heads
# (z <= Z4 + 16.25). One NEW M3 tap in the tab: J5's own rear screws are the motor-mount clamp (no plastic under them) and its rear-cover
# screws are covered by the tab, so no existing screw is usable.
def _sector(r0, r1, a0, a1, n=24): return [(X5 + r1 * math.cos(math.radians(a0 + (a1 - a0) * k / n)), r1 * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)] + \
                                       [(X5 + r0 * math.cos(math.radians(a1 - (a1 - a0) * k / n)), r0 * math.sin(math.radians(a1 - (a1 - a0) * k / n))) for k in range(n + 1)]
CAP5 = prof('XY', _sector(C5R0, C5W1, J5CLK - C5A, J5CLK + C5A), zf1, zf1 + C5T).fuse(prof('XY', _sector(C5W0, C5W1, J5CLK - C5A, J5CLK + C5A), Z4 + 18.0 - TSH5, zf1 + C5T)).clean()   # t3: wall follows the J5 socket B down by the shim
CAP5 = CAP5.cut(cyl(3.4, (C5S[0], C5S[1], zf1 - 1), (C5S[0], C5S[1], zf1 + C5T + 1)))
P['CAP5'] = (CAP5, 4, 'print')
G['B4'] = dict(wb=[wb0, wb1], il=[il0, il1], zf=[zf0, zf1], xw=XW, j4_out=pcd(X4, Z4, 12.5, 6, 0), j5_rear=J5R, j5_clock=J5CLK, j5_sockets=[J5PHI, J5CLK], cap5_tap=C5S, brg4=pcd(X4, Z4, 18.5, 2, 90), xf1=XF1, tw=TW, t=T4)

# ---------------------------------------------------------------- B5 roll bracket + J6 + G0 gripper hat + V1 gripper body (rev 3, 2026-12-07)
T5 = float(os.environ.get('T5', T190))           # .125 failed CR 0.83 (plate in weak-axis bending); .190 CR 2.0
xr6 = X5 + 28.5 + 3.0 + T5                            # J6 rear face just clear of the J5 can
X6F = xr6 + 49.05                                      # J6 output face
B5 = cyl(60, (X5, 0, o5z - T5), (X5, 0, o5z)).fuse(box(X5, xr6, -30, 30, o5z - T5, o5z)).fuse(prof('YZ', tomb(-30, 30, o5z - T5, Z4, 30), xr6 - T5, xr6)).clean()   # flange: tombstone R30 about the J6 axis
J5O = [(X5 + 13.5 * math.cos(math.radians(60 * k)), 13.5 * math.sin(math.radians(60 * k))) for k in range(6)]   # J5 4340P output 6 x M3 PCD 27
for x, y in J5O: B5 = B5.cut(cyl(3.4, (x, y, o5z - T5 - 1), (x, y, o5z + 1)))
B5 = B5.cut(cyl(10, (X5, 0, o5z - T5 - 1), (X5, 0, o5z + 1)))
J6R = [(19 * math.cos(math.radians(45 + 90 * k)), Z4 + 19 * math.sin(math.radians(45 + 90 * k))) for k in range(4)]   # J6 4310P rear 4 x M3 PCD 38 (4 deep)
for y, z in J6R: B5 = B5.cut(cyl(3.4, (xr6 - T5 - 1, y, z), (xr6 + 1, y, z)))
B5 = B5.cut(cyl(14, (xr6 - T5 - 1, 0, Z4), (xr6 + 1, 0, Z4)))
P['B5'] = (B5, 5, 'bracket')
o6 = (X6F, 0.0, Z4); s, r = m4310(o6, (1, 0, 0)); P['J6'] = (s, 5, 'motor'); P['J6rot'] = (r, 6, 'rotor')
# G0 gripper hat (replaces V1 coupling plates A + B and their 8 screws): web on the J6 output, 2 legs beside the gripper 4310 (arm +-y = gripper x),
# outward flanges under the gripper base plate. The gripper's 4 outer rail screws (G x +-40, y +-28) become M3x12 through rail + base plate
# (holes opened to d3.4) into M3 taps in the flanges. The gripper 4310 rear is not bolted (the motor hangs on the base plate, as in V1).
# rev 5 (user OK 2026-12-08): the hat is replaced by 2 IDENTICAL Z-brackets (gripper_v2/GRIPPER_V2_CONCEPT.md section 4; the hat failed the SCS die zone
# and the U rule). G frame (gripper 4310 rear face centre, +z tool) -> arm (XR + z, x, Z4 + y). 5052 .187, bends drawn sharp (ri 6.35 in the flat).
# Each bracket: half web on the J6 output (3 of the 6 M3 PCD 27), leg beside the gripper 4310 (G x 30.5..35.25, cable window y +-14, z 12..26),
# outward flange under the gripper base plate (z 40.25..45) with 2 M3 taps at G (+-52, +-8). The gripper module bolts on from +z with 4 x M3x10.
TH = 4.75; ZBY = 32.0
XR = X6F + 7.75                                        # gripper 4310 rear face: J6 output face at G z -7.75
XBP = XR + 45.0                                        # gripper base plate underside = Z-bracket flange top
def zb_g(sx):
    """one Z-bracket in G coordinates, sx = +1 / -1 (the -1 bracket is the same part turned 180 deg about the tool axis)"""
    xs = lambda a, b: tuple(sorted((sx * a, sx * b)))
    w0, w1 = xs(0.15, 35.25); l0, l1 = xs(30.5, 35.25); f0, f1 = xs(30.5, 58.0)
    b_ = box(w0, w1, -ZBY, ZBY, -7.75, -3.0).fuse(box(l0, l1, -ZBY, ZBY, -7.75, 45.0)).fuse(box(f0, f1, -ZBY, ZBY, 40.25, 45.0)).clean()
    b_ = b_.cut(rnd(box(l0 - 1, l1 + 1, -14, 14, 12, 26), '|X', 5.0))                         # cable window in the leg
    for k in range(6):
        x_, y_ = 13.5 * math.cos(math.radians(60 * k)), 13.5 * math.sin(math.radians(60 * k))
        if sx * x_ > 0.5: b_ = b_.cut(cyl(3.4, (x_, y_, -9), (x_, y_, -2)))               # 3 x M3 clearance into the J6 output
    b_ = b_.cut(cyl(10, (0, 0, -9), (0, 0, -2)))
    for y_ in (-8.0, 8.0): b_ = b_.cut(cyl(2.5, (sx * 52.0, y_, 39), (sx * 52.0, y_, 46)))   # M3 pre-tap (4.75 = 1.58 D)
    for y_ in (-24.0, 24.0): b_ = b_.cut(cyl(2.5, (sx * 29.5, y_, 19.0), (sx * 36.5, y_, 19.0)))   # 2026-12-12 r14: 2 M3 pre-taps through the leg for the gripper cover CV_GR (gripper_v2/covers/COVERS_GR.md: die zone 15.3 to each bend vs 13, 8.7 to the window, 6.7 to the side edge)
    return b_
from OCP.gp import gp_Trsf, gp_Ax3, gp_Pnt, gp_Dir
tr = gp_Trsf(); tr.SetTransformation(gp_Ax3(gp_Pnt(XR, 0, Z4), gp_Dir(1, 0, 0), gp_Dir(0, 1, 0)), gp_Ax3())
ZBA, ZBB = [cq.Shape.cast(zb_g(sx).moved(cq.Location(tr)).wrapped) for sx in (1, -1)]
P['G0'] = (ZBA, 6, 'bracket'); P['G0b'] = (ZBB, 6, 'bracket')      # G0 = Z-bracket (2 per arm, one part number)
J6O = [(13.5 * math.cos(math.radians(60 * k)), Z4 + 13.5 * math.sin(math.radians(60 * k))) for k in range(6)]   # J6 output 6 x M3 PCD 27 (arm y, z)
HTAP = [(sx * 52.0, Z4 + y_) for sx in (-1, 1) for y_ in (-8.0, 8.0)]
YL, ZH = 30.5, ZBY
# V1 gripper (frozen rev 1n4 STEP) less its coupling plates / J6: gripper frame G (x, y, z) -> arm (XR + z, x, Z4 + y)
# r5b (2026-12-08): the gripper is the V2 module (gripper_v2/out/gv2_closed.step, G frame, jaws closed), less what the arm models itself:
# the J6 stand-in and the 6 web screws (G z < 0.5), the 2 Z-brackets (= G0 / G0b here) and the 4 gripper-to-bracket screws (= h_G0grip). GRIP_V1=1: old V1 body.
if os.environ.get('GRIP_V1'):
    GB = os.path.join(OUT, 'grip_v1_body.brep')
    if not os.path.exists(GB):
        raw = cq.importers.importStep(os.path.join(HERE, '..', 'gripper_light', 'out', 'gripper_open.step')).val()
        keep = [s_ for s_ in raw.Solids() if s_.BoundingBox().zmin > -0.5 and not (s_.Volume() < 200 and s_.BoundingBox().zmin < 44.0 and s_.BoundingBox().zmax < 56)]
        cq.Compound.makeCompound(keep).exportBrep(GB)
else:
    GB = os.path.join(OUT, 'grip_v2_body.brep')
    GV2_STEP = next(p_ for p_ in (os.path.join(HERE, 'gripper_v2', 'out', 'gv2_closed.step'), os.path.join(HERE, '..', 'v2_arm', 'gripper_v2', 'out', 'gv2_closed.step')) if os.path.exists(p_))
    import hashlib; _gh = hashlib.md5(open(GV2_STEP, 'rb').read()).hexdigest(); print('gripper STEP', GV2_STEP, 'md5', _gh, flush=True)   # 2026-12-13 Codex A15: cache keyed by the STEP hash
    if os.path.exists(GB) and (not os.path.exists(GB + '.md5') or open(GB + '.md5').read().strip() != _gh): os.remove(GB); print('gripper cache stale: rebuilt', flush=True)
    if not os.path.exists(GB):
        raw = cq.importers.importStep(GV2_STEP).val(); keep = []; nd = dict(back=0, zb=0, jscr=0)
        for s_ in raw.Solids():
            b_ = s_.BoundingBox(); cx, cy = (b_.xmin + b_.xmax) / 2, (b_.ymin + b_.ymax) / 2
            if b_.zmax <= 0.5: nd['back'] += 1; continue
            if abs(b_.zmin + 7.75) < 0.3 and 50 < b_.xlen < 60: nd['zb'] += 1; continue
            if abs(abs(cx) - 52.0) < 0.5 and abs(abs(cy) - 8.0) < 0.5 and b_.xlen < 6.5: nd['jscr'] += 1; continue
            keep.append(s_)
        print('gripper V2 body: kept', len(keep), 'dropped', nd, flush=True)
        assert nd == dict(back=7, zb=2, jscr=4), nd                 # j6 + 6 web screws; 2 brackets; 4 joint screws
        cq.Compound.makeCompound(keep).exportBrep(GB); open(GB + '.md5', 'w').write(_gh)
gb = cq.Shape.importBrep(GB)
P['GRIP'] = (cq.Shape.cast(gb.moved(cq.Location(tr)).wrapped), 6, 'proxy')
# sweep/overlap envelope (conservative, fast): J7 motor -> d57 cylinder G z 0..46; any other solid with > 150 faces -> its bbox
_env = [cyl(57, (0, 0, 0), (0, 0, 46.0))]
for s_ in gb.Solids():
    b_ = s_.BoundingBox()
    if b_.zmax <= 46.01 and max(abs(b_.xmin), abs(b_.xmax), abs(b_.ymin), abs(b_.ymax)) <= 28.6: continue   # inside the motor cylinder
    _env.append(box(b_.xmin, b_.xmax, b_.ymin, b_.ymax, b_.zmin, b_.zmax) if len(s_.Faces()) > 150 else s_)
GRIP_REAL = P['GRIP'][0]
P['GRIP'] = (cq.Shape.cast(cq.Compound.makeCompound(_env).moved(cq.Location(tr)).wrapped), 6, 'proxy')
G['B5'] = dict(xr6=xr6, X6F=X6F, t=T5, o5z=o5z, j5_out=J5O, j6_rear=J6R, reach_delta=round(X6F - (X5 + L56), 2))
G['G0'] = dict(t=TH, X6F=X6F, XR=XR, XBP=XBP, yl=YL, zh=ZH, j6_out=J6O, taps=HTAP, grip_delta_vs_V1=round(XR - (X5 + L56 + 6.35), 2))

# ---------------------------------------------------------------- fasteners (2026-12-07 late): every screw head (+ shoulder-screw shanks) as a body on its link,
# so the sweeps see them; FAST also feeds assy_check.py (tool access per assembly step). Head = (d, h, hex af): ISO 7380 M3 / M4 / M5, ISO 7379 d8 (M6), ISO 4762 M8.
# ---------------------------------------------------------------- plug caps + keepers (2026-12-11 r10, user: "make sure the wires are kept into the plugs")
# Standard (cad/arm_b/harness_review/ARM_HARNESS_WALKTHROUGH.md 4.1, V1 "cap + bar", adapted to V2's straight plugs):
#   CAP  printed PETG sleeve slid over the lead before soldering, seated on the XT30(2+2)-F housing: 15 tang x 7 axial, roof 10.0 beyond the socket mouth;
#        the wires leave through a 9.4 x 3.2 roof slot; one 2.5 tie through a slot grips the wires to the cap (the cap, not the solder, takes lead pull).
#   KEEPER printed PETG on the SAME rigid body as the socket: a wall 0.5 beyond the cap roof (gap 0.2..0.5 built, never > 1.0) with a slot for the wires,
#        open toward the side it is fitted from, plus a tongue with 2 tie slots 15..25 mm along the lead (rule S1: the lead's first anchor is on the socket's body).
#   No adhesive, no snap; the wall bears the full 34.3 N plug withdrawal force; service = 1 or 2 screws, no tie cut at the plug.
# Socket data: probe_sockets.json / route_v2b_r3.py: 6248P mouth r 25.7, axial 3.8 behind the rear face, rear-cover M2.5 at r 26.0 on +-45 / +-135 from the ports;
# 4340P mouth r 26.6, 3.9 behind the rear face; 4310P mouth r 27.0, 8.85 behind the rear face.
import numpy as np
from OCP.gp import gp_Trsf as _gT, gp_Ax3 as _gA, gp_Pnt as _gP, gp_Dir as _gD
def _place(s, c, n, e):                 # local x = e (radial, along the plug), y = n x e, z = n (out of the motor rear face)
    t_ = _gT(); t_.SetTransformation(_gA(_gP(*map(float, c)), _gD(*map(float, n)), _gD(*map(float, e))), _gA()); return cq.Shape.cast(s.moved(cq.Location(t_)).wrapped)
def _lpt(c, n, e, x, y, z):             # local -> arm point
    c, n, e = (np.array(v, float) for v in (c, n, e)); return tuple(c + x * e + y * np.cross(n, e) + z * n)
CAPW, CAPT, CAPH, KPG_ = 15.0, 7.0, 10.0, 0.5
def cap_local(rm, zc):                   # plug + cap envelope: from the mouth to the roof, 15 x 7 about the plug centre (zc = axial centre, negative = inside)
    return box(rm, rm + CAPH, -CAPW / 2, CAPW / 2, zc - CAPT / 2, zc + CAPT / 2)
def tongue_local(x0, x1, zt0, zt1, w=7.0):      # tie tongue with 2 slots (3.2 along the lead x 1.6) for a 2.5 tie around the lead
    s_ = box(x0, x1, -w, w, zt0, zt1); xs = x1 - 6.0
    for y_ in (-4.9, 4.9): s_ = s_.cut(box(xs - 1.6, xs + 1.6, y_ - 0.8, y_ + 0.8, zt0 - 1, zt1 + 1))
    return s_
KPARTS, KCAPS, KSCR = {}, {}, []
# (a) KP62: J1 ports 1 / 2, J3 ports A / B, J4 port A. Flange on the rear face under 2 rear-cover screws (vendor M2.5 replaced by ISO 7380 M2.5 x 12, as CAP4)
RM62, ZC62 = 25.7, -3.8
def kp62_local():
    f = prof('XY', hull(circ(26.0 * math.cos(math.radians(45)), 26.0 * math.sin(math.radians(45)), 4.5, 24) + circ(26.0 * math.cos(math.radians(45)), -26.0 * math.sin(math.radians(45)), 4.5, 24)
                        + [(RM62 + CAPH + KPG_ + 4.0, -10.0), (RM62 + CAPH + KPG_ + 4.0, 10.0)]), 0.0, 2.0)
    xw = RM62 + CAPH + KPG_
    w = box(xw, xw + 4.0, -10.0, 10.0, -7.0, 2.0).cut(box(xw - 1, xw + 5, -5.0, 5.0, -9.0, ZC62 + 1.6 + 0.4))      # wall; wire slot open toward the motor (fitted along -z)
    s_ = f.fuse(w).fuse(tongue_local(xw + 4.0, xw + 21.0, ZC62 + 3.1 + 0.4, 2.0)).clean()                   # tongue above the lead (lead top at z -0.7)
    for y_ in (-1, 1): s_ = s_.cut(cyl(2.9, (26.0 * math.cos(math.radians(45)), y_ * 26.0 * math.sin(math.radians(45)), -1), (26.0 * math.cos(math.radians(45)), y_ * 26.0 * math.sin(math.radians(45)), 3)))
    return s_.clean()
_K62 = kp62_local(); _C62 = cap_local(RM62, ZC62)
for nm, o_, a_, e_ in (('J1p1', o1, (0, 0, 1), (-1, 0, 0)), ('J1p2', o1, (0, 0, 1), (1, 0, 0)), ('J3A', o3, (0, 1, 0), (-1, 0, 0)), ('J3B', o3, (0, 1, 0), (1, 0, 0)), ('J4A', o4, (0, 1, 0), (-1, 0, 0))):
    c_ = tuple(np.array(o_, float) - 62.5 * np.array(a_, float)); n_ = tuple(-np.array(a_, float))
    lk = {'J1': 0, 'J3': 2, 'J4': 3}[nm[:2]]
    KPARTS['KP_' + nm] = (_place(_K62, c_, n_, e_), lk); KCAPS['CP_' + nm] = (_place(_C62, c_, n_, e_), lk)
    KSCR.append(('KP_' + nm, lk, 'M25', [(_lpt(c_, n_, e_, 26.0 * math.cos(math.radians(45)), s * 26.0 * math.sin(math.radians(45)), 2.0), n_) for s in (-1, 1)],
                 f'keeper KP62 over the {nm} plug: 2 x ISO 7380 M2.5 x 12 A2 in place of 2 vendor rear-cover screws'))
# (b) KP5: J5 socket A (phi J5PHI): strip on the B4 tab top, block down through the tab slot / web window behind the cap roof; 1 x M3 x 8 into a new tab tap
J5PHI = 195.0      # J5 socket A direction about J5 (route_v2b_r3.py mouth("J5", 195))
_u5 = (math.cos(math.radians(J5PHI)), math.sin(math.radians(J5PHI)), 0.0); _c5 = (X5, 0.0, zf0)       # local z = +z (tab underside = J5 rear face)
RM5, ZC5 = 26.6, -3.9 - TSH5; xw5 = RM5 + CAPH + KPG_
_k5 = box(6.0, 25.0, -9.0, 9.0, T4, T4 + 3.0).fuse(box(25.0, xw5 + 4.0, -13.0, 13.0, T4, T4 + 3.0))          # strip on the tab top (clear of the J5 rear heads at +-13.4)
_k5 = _k5.fuse(box(xw5, xw5 + 4.0, -8.6, 8.6, ZC5 - 3.5 - 0.3, T4 + 3.0).cut(box(xw5 - 1, xw5 + 5, -5.0, 5.0, ZC5 - 5.0, ZC5 + 1.6 + 0.4)))   # block in the slot (+-9)
KP5REV = os.environ.get('KP5REV', 'A')       # 2026-12-16 late, user-approved ("Yes, redesign it", via main; option A): KP_J5 rev A = no tongue / T4u / C4b riser, a fin beside the lead, rear corner cut (kp_j5_A.py, wrist lid inboard bay). 'old' = released
if KP5REV == 'A':
    # r3 (kp_j5_A.py, Astra r2 #3 / #10): fin s xw5+3.5..57, y -8.4..-3.4 (face -4.5 over the loose PS3 wires to s 44.5, 45 deg step to -3.4 by 45.6), root gusset, tie notches s 51..54.2
    _z0f, _z1f = ZC5 - 3.1, ZC5 + 3.1; _s0f = xw5 + 3.5
    _pz = lambda pts, z0, h: cq.Workplane('XY').polyline(pts).close().extrude(h).translate((0, 0, z0)).val()
    _fn = box(_s0f, 57.0, -9.0, -3.4, _z0f, _z1f).cut(_pz([(_s0f - 0.1, -2.9), (47.5, -2.9), (47.5, -4.8), (_s0f - 0.1, -4.8)], _z0f - 1, 8.2)) \
        .cut(_pz([(47.49, -3.39), (48.6, -3.39), (47.49, -4.8)], _z0f - 1, 8.2)).fuse(_pz([(_s0f - 0.5, -8.99), (_s0f + 4.0, -8.99), (_s0f - 0.5, -11.6)], _z0f, 6.2))   # r4 (Astra r3 #8)
    for z0_, z1_ in ((ZC5 + 3.1 - 0.8, ZC5 + 3.1 + 1), (ZC5 - 3.1 - 1, ZC5 - 3.1 + 0.8)): _fn = _fn.cut(box(51.0, 54.2, -10.0, -2.4, z0_, z1_))
    _k5 = _k5.cut(cyl(3.4, (11.0, -5.5, T4 - 1), (11.0, -5.5, T4 + 4))).cut(cyl(3.4, (11.0, 5.5, T4 - 1), (11.0, 5.5, T4 + 4))).fuse(_fn).cut(box(38.5, 60.0, -20.0, -9.0, -1.5, 20.0)).clean()
else:
    _k5 = _k5.fuse(tongue_local(xw5 + 4.0, xw5 + 21.0, ZC5 + 3.1 + 0.4, ZC5 + 3.1 + 3.0)).cut(cyl(3.4, (11.0, -5.5, T4 - 1), (11.0, -5.5, T4 + 4))).cut(cyl(3.4, (11.0, 5.5, T4 - 1), (11.0, 5.5, T4 + 4))).clean()   # 2 screws: V1 one-screw keepers turned ~25 deg and let go (main 12-11)
KPARTS['KP_J5'] = (_place(_k5, _c5, (0, 0, 1), _u5), 4); KCAPS['CP_J5'] = (_place(cap_local(RM5, ZC5), _c5, (0, 0, 1), _u5), 4)
KP5T = [_lpt(_c5, (0, 0, 1), _u5, 11.0, yl_, 0.0) for yl_ in (-5.5, 5.5)]      # 2026-12-12 r14: side by side at r 11 (was r 11 + r 21 on the axis: the r 21 tap was 12.8 from the tab bend CL in the flat, .250 asks 20; now >= 22)
for t_ in KP5T: B4 = B4.cut(cyl(2.5, (t_[0], t_[1], zf0 - 1), (t_[0], t_[1], zf1 + 1)))                    # M3 pre-tap (.250 = 2.1 D); M3 x 8 tip 1.35 short of the J5 rear face
P['B4'] = (B4, 4, 'bracket')
KSCR.append(('KP_J5', 4, 'M3', [((t_[0], t_[1], zf1 + 3.0), (0, 0, 1)) for t_ in KP5T], 'keeper KP5 over the J5 socket-A plug: 2 x ISO 7380 M3 x 8 into 2 new B4 tab taps'))
# (c) J6 (4310P) top / bottom. Top: KP6T on a tongue added to the B5 flange (y +-14 up to Z4 + 50), 2 x M3 x 12 from behind the tongue into printed pilots.
#     Bottom: KP6B under the B5 plate, 2 x M3 x 8 from below into new B5 plate taps. Both fitted with J6 plugged, before the gripper goes on.
RM6, XC6 = 27.0, xr6 + 8.85; zr6 = Z4 + RM6 + CAPH + KPG_            # keeper face heights +-37.5 about the J6 axis
B5T = box(xr6 - T5, xr6, -14.0, 14.0, Z4 + 20.0, Z4 + 50.0)
B5 = B5.fuse(B5T).clean()
if not os.environ.get('NO_B5ROUND'):   # 2026-12-14 user: 'small corners sticking off the bend plate' -> R2 on the tongue's top corners, R3 at its shoulders on the R30 arc
    _te = lambda zc, tol=0.05: [e for e in B5.Edges() if e.geomType() == 'LINE' and abs(e.tangentAt(0).x) > 0.99 and abs(abs(e.Center().y) - 14.0) < 0.01 and abs(e.Center().z - zc) < tol]
    _e1, _e2 = _te(Z4 + 50.0), _te(Z4 + 26.4, 0.5); assert len(_e1) == 2 and len(_e2) == 2, ('B5 tongue edges', len(_e1), len(_e2))
    B5 = B5.fillet(2.0, _e1); B5 = B5.fillet(3.0, _te(Z4 + 26.4, 0.5))
K6S = [(y_, Z4 + 44.0) for y_ in (-10.0, 10.0)]
for y_, z_ in K6S: B5 = B5.cut(cyl(3.4, (xr6 - T5 - 1, y_, z_), (xr6 + 1, y_, z_)))
K6B = [(X5 + 8.0, y_) for y_ in (-21.0, 21.0)]
for x_, y_ in K6B: B5 = B5.cut(cyl(2.5, (x_, y_, o5z - T5 - 1), (x_, y_, o5z + 1)))
P['B5'] = (B5, 5, 'bracket')
_k6t = box(xr6, xr6 + 15.0, -14.0, 14.0, zr6, Z4 + 50.0).cut(box(xr6 - 1, XC6 + 1.6 + 0.4, -5.0, 5.0, zr6 - 1, Z4 + 51.0))            # channel on the tongue side
for y_, z_ in K6S: _k6t = _k6t.cut(cyl(2.8, (xr6 - 1, y_, z_), (xr6 + 12.5, y_, z_)))
# 2026-12-12 r14 (Astra wiring review #3): the 2.5 roof over the plug is gone: it sat across the straight AC2 boot (rigid to r 73.6). The lead now leaves straight up
# the open channel; a tie tongue on the B5 side (like KP6B's) carries the tie, slots 15 above the cap roof. Retention is unchanged: the cap shoulders (|y| 5..7.5) bear on the keeper underside.
_t6t = box(xr6, XC6 - 3.9, -7.0, 7.0, zr6 - 0.5, Z4 + RM6 + CAPH + 21.0)
for y_ in (-4.9, 4.9): _t6t = _t6t.cut(box(xr6 - 1, XC6, y_ - 0.8, y_ + 0.8, Z4 + RM6 + CAPH + 13.4, Z4 + RM6 + CAPH + 16.6))
_k6t = _k6t.fuse(_t6t).clean()
zb6 = Z4 - RM6 - CAPH - KPG_
_k6b = box(X5 + 2.0, xr6, -26.0, 26.0, o5z - T5 - 3.5, o5z - T5).fuse(box(xr6, xr6 + 15.0, -12.0, 12.0, o5z - T5 - 3.5, zb6))
_k6b = _k6b.cut(box(XC6 - 1.6 - 0.4, xr6 + 16.0, -5.0, 5.0, o5z - T5 - 5, zb6 + 1))                  # wire slot open to the front (slid in along -x)
for x_, y_ in K6B: _k6b = _k6b.cut(cyl(3.4, (x_, y_, o5z - T5 - 5), (x_, y_, o5z - T5 + 1)))
_t6 = box(xr6, XC6 - 3.9, -7.0, 7.0, zb6 - 21.0, zb6 + 0.5)                        # tie tongue behind the bottom lead (J5 side), slots 15 below the cap roof
for y_ in (-4.9, 4.9): _t6 = _t6.cut(box(xr6 - 1, XC6, y_ - 0.8, y_ + 0.8, zb6 - 16.6, zb6 - 13.4))
_k6b = _k6b.fuse(_t6)
for x_, y_ in J5O: _k6b = _k6b.cut(cyl(7.0, (x_, y_, o5z - T5 - 2.4), (x_, y_, o5z - T5 + 1)))      # pockets for the 6 B5-to-J5 M3 heads (r13: 124.8 mm3 overlap)
KPARTS['KP_J6T'] = (_k6t, 5); KPARTS['KP_J6B'] = (_k6b.clean(), 5)
KCAPS['CP_J6T'] = (box(XC6 - 3.5, XC6 + 3.5, -7.5, 7.5, Z4 + RM6, Z4 + RM6 + CAPH), 5); KCAPS['CP_J6B'] = (box(XC6 - 3.5, XC6 + 3.5, -7.5, 7.5, Z4 - RM6 - CAPH, Z4 - RM6), 5)
KSCR.append(('KP_J6T', 5, 'M3', [((xr6 - T5, y_, z_), (-1, 0, 0)) for y_, z_ in K6S], 'keeper KP6T over the J6 top plug: 2 x ISO 7380 M3 x 12 from behind the B5 tongue into the print'))
KSCR.append(('KP_J6B', 5, 'M3', [((x_, y_, o5z - T5 - 3.5), (0, 0, -1)) for x_, y_ in K6B], 'keeper KP6B under the J6 bottom plug: 2 x ISO 7380 M3 x 8 from below into new B5 plate taps'))
# (d) KP2: J2 (J10010L) XT30 power plug on the -x side flat (Amass XT30U-M: grip 16 beyond the flat, j2_wire_evidence.py); GH1.25 CAN plugs latch.
XF2, WC2, ZX2 = 43.72, -87.06, Z2 - 8.6
_xw2 = -(XF2 + 16.0 + KPG_)
_k2 = box(-65.0, -54.5, ci0 - 3.0, ci0, ZX2 - 22.0, ZX2 - 8.1)                                          # base plate on the cheek outer face
_k2 = _k2.fuse(box(_xw2 - 3.5, _xw2, -90.0, ci0, ZX2 - 8.1, ZX2 + 7.4).cut(box(_xw2 - 4, _xw2 + 1, -91.0, WC2 + 3.05 + 0.0, ZX2 - 5.0, ZX2 + 5.0)))   # wall, slot open outward
K2T = [(-57.5, ZX2 - 11.5), (-57.5, ZX2 - 19.5)]          # 2 screws; centres 7.6 from the cheek edge x -66 (>= t + r)
for t_ in K2T: _k2 = _k2.cut(cyl(3.4, (t_[0], ci0 - 4, t_[1]), (t_[0], ci0 + 1, t_[1])))
_k2 = _k2.clean()
B1 = holes_y(B1, K2T, 2.5, ci0 - 1, ci1 + 1); P['B1'] = (B1, 1, 'bracket')
KPARTS['KP_J2'] = (_k2, 1); KCAPS['CP_J2'] = (box(-(XF2 + 16.0), -XF2, WC2 - 3.05, WC2 + 3.05, ZX2 - 7.6, ZX2 + 7.6), 1)
# 2026-12-12 r14 (Astra wiring review #2; electrical README: "dust cap on J2's spare power port"): the +x flat XT30 (port 1) is live and unused.
# KP_J2S: closed printed cover 0.3 off the +x flat over the XT30 opening, on a plate on the cheek outer face, 2 x ISO 7380 M3 x 8 into 2 new B1 cheek taps (mirror of KP2's).
_k2s = _k2.mirror('YZ')          # 2026-12-12 r14 s11 fix: the flat cover hit a J2 rear screw head (45 mm3) and the socket housing (248 mm3); now an UNWIRED XT30 plug in the spare port held by KP_J2 mirrored (same proven clearances)
K2ST = [(-t_[0], t_[1]) for t_ in K2T]
_k2s = _k2s.cut(box(-_xw2 - 1.0, -_xw2 + 4.0, -92.0, WC2 + 3.05, ZX2 - 6.0, ZX2 + 6.0))   # slot z +-6 (was +-5): the dummy's 2-layer heat-shrink cap over the live solder cups (electrical 12-12, ~11 tall) passes; plug body +-7.6 still held
B1 = holes_y(B1, K2ST, 2.5, ci0 - 1, ci1 + 1); P['B1'] = (B1, 1, 'bracket')
KPARTS['KP_J2S'] = (_k2s.clean(), 1); KCAPS['CP_J2S'] = (KCAPS['CP_J2'][0].mirror('YZ').fuse(box(XF2 + 16.0, XF2 + 26.0, WC2 - 2.75, WC2 + 2.75, ZX2 - 5.5, ZX2 + 5.5)), 1)      # dummy XT30U-M + 10 of heat-shrink tail (electrical): 5.5 x 11 over the 2 cups; 0.3 to the slot edge at WC2 + 3.05      # the unwired dummy XT30 plug body
KSCR.append(('KP_J2S', 1, 'M3', [((t_[0], ci0 - 3.0, t_[1]), (0, -1, 0)) for t_ in K2ST], 'keeper KP2S (KP_J2 mirrored) over an unwired XT30 dummy plug in the spare J2 port (+x flat, live): 2 x ISO 7380 M3 x 8 into 2 new B1 cheek taps'))
KSCR.append(('KP_J2', 1, 'M3', [((t_[0], ci0 - 3.0, t_[1]), (0, -1, 0)) for t_ in K2T], 'keeper KP2 over the J2 XT30 plug: 2 x ISO 7380 M3 x 8 into 2 new B1 cheek taps'))
# (e) KPG: gripper 4310 sockets (+y = AC2 top lead, -y = 120 ohm plug), one part used twice (turned 180 about the tool axis). Built in frame G.
#     Flange 1.2 thick in the 3.0 gap between the gripper rear face (G z 0) and the Z-bracket web (z -3.0), under 2 of the 4 vendor rear-cover screws
#     (M2.5 at r 25.5 on +-45 / +-135) replaced by ISO 7380 M2.5 x 6 (heads at z -2.5: 0.5 to the web); clear of the 6 J6 M3 heads (r 13.5, top z -1.35).
#     Wall at r 37.1 (mouth r 26.6 + cap 10 + 0.5) outside the web (|y| > 32), slot open toward +z; tie tongue out to r 57.6 through the CV_GR lead opening.
#     Fitted on the bench with the gripper off the arm: plug, cap, keeper, then the gripper goes onto the Z-brackets (leads already in).
RG5, ZCG = 26.6, 3.85; ywG = RG5 + CAPH + KPG_
KGS = [(sx * 25.5 * math.cos(math.radians(45)), 25.5 * math.sin(math.radians(45))) for sx in (1, -1)]
def kpg_g():
    f = prof('XY', hull(circ(*KGS[0], 3.0, 24) + circ(*KGS[1], 3.0, 24) + [(10.0, ywG + 3.5), (-10.0, ywG + 3.5)]), -1.2, 0.0)
    w = box(-10.0, 10.0, ywG, ywG + 3.5, -2.5, 8.5).cut(box(-5.0, 5.0, ywG - 1, ywG + 4.5, ZCG - 2.0, 9.5))
    t = box(-7.0, 7.0, ywG + 3.5, ywG + 21.0, -1.5, 0.3)
    for x_ in (-4.9, 4.9): t = t.cut(box(x_ - 0.8, x_ + 0.8, ywG + 15.0 - 1.6, ywG + 15.0 + 1.6, -2.5, 1.3))
    s_ = f.fuse(w).fuse(t)
    for x_, y_ in KGS: s_ = s_.cut(cyl(2.9, (x_, y_, -3), (x_, y_, 1)))
    return s_.clean()
def _rz180(s_): return s_.rotate(V(0, 0, 0), V(0, 0, 1), 180)
def _g2a(s_): return cq.Shape.cast(s_.moved(cq.Location(tr)).wrapped)
def gpt(x, y, z): return (XR + z, x, Z4 + y)
_kg = kpg_g(); _cg = box(-CAPW / 2, CAPW / 2, RG5, RG5 + CAPH, ZCG - CAPT / 2, ZCG + CAPT / 2)
for nm, rot_ in (('GT', False), ('GB', True)):
    k_ = _rz180(_kg) if rot_ else _kg; c_ = _rz180(_cg) if rot_ else _cg
    if rot_ and not os.environ.get('OLD_GB'):
        # 2026-12-14 USER "remove bottom clip" (electrical OK): the 120 ohm moves into AC2's gripper-end boot; the bottom socket gets CPG, a flat insulating
        # PETG cover (no metal; P pins are live) on the same flange / 2 vendor-screw positions, 2 thick, 0.3 off the socket mouth, mark DO NOT PLUG with a paint pen (no emboss in the solid). No tongue, no plug.
        _RO = 28.5 + 0.3                                        # 4310 housing flats at r 28.5 (kp_grip.py solids 0 / 1); the socket mouth (r 26.6) is recessed behind them
        _f = prof('XY', hull(circ(*KGS[0], 3.0, 24) + circ(*KGS[1], 3.0, 24) + [(CAPW / 2 + 1.5, _RO + 2.0), (-CAPW / 2 - 1.5, _RO + 2.0)]), -1.2, 0.0)
        _c = box(-CAPW / 2 - 1.5, CAPW / 2 + 1.5, _RO, _RO + 2.0, -1.2, ZCG + CAPT / 2 + 1.5)
        k_ = _f.fuse(_c)
        for x_, y_ in KGS: k_ = k_.cut(cyl(2.9, (x_, y_, -3), (x_, y_, 1)))
        k_ = _rz180(k_.clean()); c_ = None
    KPARTS['KP_' + nm] = (_g2a(k_), 6); s_ = -1 if rot_ else 1
    if c_ is not None: KCAPS['CP_' + nm] = (_g2a(c_), 6)
    KSCR.append(('KP_' + nm, 6, 'M25', [(gpt(s_ * x_, s_ * y_, -1.2), (-1, 0, 0)) for x_, y_ in KGS],
                 f'(bench, gripper off) {"flat insulating cover CPG over the empty gripper bottom socket (live pins, DO NOT PLUG)" if rot_ and not os.environ.get("OLD_GB") else "keeper KPG over the gripper " + ("bottom 120 ohm" if rot_ else "top AC2") + " plug"}: 2 x ISO 7380 M2.5 x 6 A2 in place of 2 vendor rear-cover screws'))
# (e) 2026-12-13 A11 option 1 (USER via main: firmware q4 <= 85 (V2-Q4MAX), wrist USB AU1 unbroken over the B4 web top; variant B closed by a saddle). All printed, screws only, no sheet change.
#   SD3  saddle under the B3u top web at x 394: 2 x ISO 7380 M3 x 10 from above through the existing tie holes (394, -21.5) / (394, 7.0) into printed pilots.
#        The J5 lead (y -1) and the USB (y -21.4) are tied up to its underside (each tie: 2 slots + a groove in its top face under the web); the J6 lead is tied
#        to a tongue that sets its exit (395, -15, 314) at -48 deg (fixed run Y -> saddle R 19.0; J4b loop clamped end >= 25.4 at every q4: A11 note).
#   T4u  tie plate on KP_J5 over the B4 web top, -y side: the USB at (548, -30, 330) heading +x (start of the static run over the web top).
#   C4b  riser on KP_J5 (strip lengthened over the J5 axis) with a tie tunnel under the USB at (603, 10, 341), tangent (.62, .47, .62): the J5 USB loop's clamped end.
#        Replaces the separate C4b clip and its new tab tap (fewer screws; nothing new in the sheet). The opt-2 clip C4 is not used.
def _fblk(c, t, w, s0, s1, v0, v1, w0, w1):      # box in a cable frame: s along the tangent t, w from the cable axis toward the support (unit, perpendicular), v = t x w
    t_ = np.array(t, float); t_ /= np.linalg.norm(t_); w_ = np.array(w, float); w_ = w_ - (w_ @ t_) * t_; w_ /= np.linalg.norm(w_)
    return _place(box(s0, s1, -v1, -v0, w0, w1), c, tuple(w_), tuple(t_))
zu3 = zt3 - T3                                   # B3u top web underside
SD3X0, SD3X1, SD3Y0, SD3Y1, SD3Z0 = 389.0, 404.0, -28.5, 12.5, 325.5
SD3H = [(X4 - 115, -21.5), (X4 - 115, 7.0)]      # the existing B3u tie holes d3.4 (x 394)
_sd = box(SD3X0, SD3X1, SD3Y0, SD3Y1, SD3Z0, zu3)
for x_, y_ in SD3H: _sd = _sd.cut(cyl(2.8, (x_, y_, SD3Z0 - 1), (x_, y_, zu3 + 1)))                 # M3 pilots (printed, as KP6T)
for yc_ in (-1.0, -21.4):                                                                          # J5 lead, USB: 2 slots + a top groove per tie, at x 398.5
    for y_ in (yc_ - 4.9, yc_ + 4.9): _sd = _sd.cut(box(396.9, 400.1, y_ - 0.8, y_ + 0.8, SD3Z0 - 1, zu3 + 1))
    _sd = _sd.cut(box(396.7, 400.3, yc_ - 5.7, yc_ + 5.7, zu3 - 1.6, zu3 + 1))
_jc, _ja = (392.66, -15.0, 316.6), (0.669, 0.0, -0.743)                                              # J6 lead 3.5 before its exit, along the -48 deg exit
_tg = _fblk(_jc, _ja, (0, 1, 0), -6.0, 3.5, -6.5, 6.5, 5.0, 8.0)                                     # tongue y -10..-7 beside the lead (lead face y -11.9)
_tg = _tg.fuse(box(388.0, 398.0, -10.0, -7.0, 318.0, SD3Z0 + 0.5))
for v_ in (-4.9, 4.9): _tg = _tg.cut(_fblk(_jc, _ja, (0, 1, 0), -2.6, 0.6, v_ - 0.8, v_ + 0.8, 3.0, 10.0))   # 2 slots through the tongue, straddling the lead
_sd = _sd.fuse(_tg).clean()
KPARTS['KP_SD3'] = (_sd, 3)
KSCR.append(('KP_SD3', 3, 'M3', [((x_, y_, zt3), (0, 0, 1)) for x_, y_ in SD3H], 'saddle SD3 under the B3u top web (J5 / J6 leads, USB): 2 x ISO 7380 M3 x 10 from above through the old tie holes into the print'))
_tu = box(544.0, 561.0, -38.0, -20.0, zf1, zf1 + 2.35)                                               # T4u: over the clevis gap, root on the web top / KP_J5 strip
for y_ in (-34.9, -25.1): _tu = _tu.cut(box(546.4, 549.6, y_ - 0.8, y_ + 0.8, zf1 - 1, zf1 + 4))
_cb = _place(box(-12.0, 6.0, -9.0, 9.0, T4, T4 + 3.0), _c5, (0, 0, 1), _u5)                        # KP_J5 strip lengthened over the J5 axis (heads at r 19 stay > 0.5 clear)
_C4c, _C4t = (603.0, 10.0, 341.0), (0.62, 0.47, 0.62)
_rs = _fblk(_C4c, _C4t, (0, 0, -1), -8.0, 0.0, -6.5, 6.5, 3.4, 30.0).intersect(box(560, 640, -40, 40, zf1 + 2.5, 360))   # riser under the USB, down onto the strip (bottom 0.85 over the J5 rear heads)
_rs = _rs.cut(_fblk(_C4c, _C4t, (0, 0, -1), -5.6, -2.4, -9.0, 9.0, 5.0, 6.6))                       # tie tunnel 3.2 x 1.6 just under the lead
_rs = _rs.cut(prof('XY', _sector(C5R0 - 0.5, C5W1 + 0.5, J5CLK - C5A - 3.0, J5CLK + C5A + 3.0), zf1 - 1.0, zf1 + C5T + 0.5))   # 0.5 off the CAP5 flange
if KP5REV != 'A': KPARTS['KP_J5'] = (KPARTS['KP_J5'][0].fuse(_tu).fuse(_cb).fuse(_rs).clean(), 4)   # rev A: no T4u / C4b (USB re-tied at the web rear, wrist stage A/B)
# 2026-12-14 Astra (parametric port review): the ORDERED B4 (SCS bend R 6.35; CQ builds it sharp) runs 6.94 mm3 into KP_J5 at the tab-bend inside,
# overlap bbox (557.36..561.39, -18.94..-17.79, 310.0..322.37). Relief block = that bbox + 0.5 all round -> 0 overlap, 0.35 local clearance to the order STEP
# (both hands; diag check vs out/scs_order/lift_B4*_5052_250). Removes ~60 mm3 at a block corner; the plug retention faces are elsewhere.
if not os.environ.get('NO_K5RELIEF'): KPARTS['KP_J5'] = (KPARTS['KP_J5'][0].cut(box(556.86, 561.89, -19.44, -17.29, 309.5 - TSH5, 322.87)).clean(), 4)   # 2026-12-16 arm: bottom tracks TSH5 (O-RELIEFBOUND1: the shim-lowered block ran 0.195 mm3 into B4 at z 309.24..309.5)
G['a11_opt1'] = dict(sd3=[SD3X0, SD3X1, SD3Y0, SD3Y1, SD3Z0, zu3], sd3_holes=SD3H, j6_exit=[395.0, -15.0, 314.0, -48.0], t4u=[548.0, -30.0, 330.0], c4b=[*_C4c, *_C4t], q4max=85.0)
for k_, (s_, l_) in KPARTS.items(): P[k_] = (s_, l_, 'print')
for k_, (s_, l_) in KCAPS.items(): P[k_] = (s_, l_, 'capenv')   # 2026-12-13 Codex wave-2 A15: cap ENVELOPES (plug + cap), kept in the sweeps/assy check but never exported as print parts; the real sleeve cap is one separate part (OPEN)
G['keepers'] = dict(parts=sorted(KPARTS), caps=sorted(KCAPS), kp5_tap=KP5T, kp6_tongue_holes=K6S, kp6b_taps=K6B, kp2_tap=K2T, face_gap=KPG_, cap=(CAPW, CAPT, CAPH))

HD = {'M3': (5.7, 1.65, 2.0), 'M4': (7.6, 2.2, 2.5), 'M5': (9.5, 2.75, 3.0), 'SS8': (13.0, 6.0, 4.0), 'M8': (13.0, 8.0, 6.0), 'M6': (10.0, 6.0, 5.0), 'M4c': (8.96, 0.06, 2.5), 'M4s': (7.0, 4.0, 3.0), 'M5s': (8.5, 5.0, 4.0), 'M25': (4.7, 1.3, 1.5)}   # M25 = ISO 7380 M2.5 (CAP4 on the J4 rear-cover screws); M4s = ISO 4762 (d7.0): on PCD 68 beside the 6248P d61 front (r 30.5) a d7.6 ISO 7380 head overlaps it (r5b)
# 2026-12-14 cover skins (covers session TAPS.md, frozen 22:00): 13 M3 pre-taps (d2.6) per arm, through the wall from its outer face along -axis.
# (part, outer-face point, axis out of the wall). Screened by covers for bend CL (>= 20 / 13), cable (>= 3), FEA peaks (>= 10), edges >= 1 t, LD / DBL.
CVTAP = [('B1', (-56.00, -54.20, 74.92), (0, 0, 1)), ('B1', (58.00, -54.20, 74.92), (0, 0, 1)), ('B1o', (41.00, 39.60, 139.57), (0, 1, 0)),
         ('B2u', (166.90, 23.90, 137.10), (0, 1, 0)), ('B2u', (58.93, 23.90, 173.13), (0, 1, 0)),
         ('B2c', (64.93, -38.00, 185.13), (0, -1, 0)), ('B2c', (211.93, -38.00, 170.13), (0, -1, 0)),
         ('B3u', (479.00, 45.65, 257.20), (0, 1, 0)), ('B3u', (227.00, 45.65, 317.20), (0, 1, 0)), ('B3u', (296.00, 45.65, 149.20), (0, 1, 0)),
         ('B3c', (308.00, -45.75, 182.20), (0, -1, 0)), ('B3c', (236.00, -45.75, 329.20), (0, -1, 0)), ('B3c', (338.00, -45.75, 287.20), (0, -1, 0))]
CVT = {'B1': 6.35, 'B1o': 6.35, 'B2u': 4.75, 'B2c': 4.75, 'B3u': 4.75, 'B3c': 4.75}
if not os.environ.get('NO_CVTAP'):
    for k_, p_, a_ in CVTAP:
        q0 = tuple(p_[i] + a_[i] * 0.5 for i in range(3)); q1 = tuple(p_[i] - a_[i] * (CVT[k_] + 0.5) for i in range(3))
        P[k_] = (P[k_][0].cut(cyl(2.6, q0, q1)),) + tuple(P[k_][1:])   # 2.6 = the SCS M3 pre-tap size (as Onshape #m3Tap)
FAST = []   # dict(name, step, link, size, pts=[(seat xyz, axis out of the head)])
def fset(name, step, link, size, pts): FAST.append(dict(name=name, step=step, link=link, size=size, pts=[(tuple(map(float, p)), tuple(map(float, a))) for p, a in pts]))
fset('B0feet', 'S0 B0 feet -> bar T-nuts, 4 x M8 SHCS', 0, 'M8', [((x, y, T125), (0, 0, 1)) for x, y in ((20, 63.5), (-20, 63.5), (20, -63.5), (-20, -63.5))])
fset('J1sh', 'S1 J1 into B0 from below, 8 x M4x8 ISO 4762 from above, NO washer (head d7 tangent to the d61 neck: LESSONS K78), 1.6 N.m nominal on the notched seat (16 mm2 under the head; +20 % scatter 1.92 N.m -> 150 MPa < 159)', 0, 'M4s', [((x, y, JB_P), (0, 0, 1)) for x, y in J1SH])
fset('B1j1', 'S2 B1 + DBL onto the J1 output, 6 x M4x16 ISO 7380 10.9 from above: tighten with the torque screwdriver to 2.8 N.m', 1, 'M4', [((x, y, zb1 + DBL_T), (0, 0, 1)) for x, y in pcd(0, 0, 12.5, 6, 0)])
fset('DBLo', 'S2 DBL outer ring, 5 x M4x10 ISO 7380 10.9 into the B1 base taps: tighten with the torque screwdriver to 2.0 N.m', 1, 'M4', [((x, y, zb1 + DBL_T), (0, 0, 1)) for x, y in DBLO])
for n_, l_, ks_ in (('CVsk1', 1, ('B1', 'B1o')), ('CVsk2', 2, ('B2u', 'B2c')), ('CVsk3', 3, ('B3u', 'B3c'))):
    fset(n_, 'S23 (last) cover skins: M3x10 ISO 7380 A2 through the skin bosses into the link taps, hand-tight (about 0.5 N.m)', l_, 'M3', [(tuple(p_[i] + a_[i] * (10.0 - CVT[k_] - 1.5) for i in range(3)), a_) for k_, p_, a_ in CVTAP if k_ in ks_])
fset('J2rear', 'S3 J2 into the B1 inboard cheek, 8 x M4x10 ISO 7380 from inboard (198 and 342 deg left empty: J2 power plug and the spare-port dummy plug), no washer (3.65 in the 5-deep thread)', 1, 'M4', [((x, ci0, z), (0, -1, 0)) for x, z in J2RS])
fset('BRPw', 'S4a (bench) BRP onto the B2u outboard wall, 4 x M4x10 ISO 7380 button head from outside (2026-12-14: the frozen SCS B2u has plain d4.5 holes, no countersink)', 2, 'M4', [((x, wo1, z), (0, 1, 0)) for x, z in BRPH])
fset('PBTw', 'S4a (bench) PBT + PBS onto the B2u outboard wall, 1 x M4x16 ISO 7380 button head from outside into the PBS tap', 2, 'M4', [((x, wo1, z), (0, 1, 0)) for x, z in [PBTH]])
fset('RETs', 'S4b (bench) 6808 into BRP, RET on, 3 x M3x6 ISO 7380 + one ISO 7089 M3 washer each between RET and BRP, 1.0 N.m, from inside the box', 2, 'M3', [((x, BW0 - T063, z), (0, -1, 0)) for x, z in RETH])
fset('PB', 'S7c post B ISO 7379 d8x50 from inboard through B2c, the spring loop and PBS into the PBT tap (no washers since 2026-12-13)', 2, 'SS8', [((PBX, brp0 - PB_SP - PB_L, PBZ), (0, -1, 0))])
fset('J2out', 'S4d B2c (inboard half) onto the J2 output, 9 x M5x10 ISO 4762 12.9 + DIN 433 M5 washer (OD 9; centres 9.32 apart: Codex wave-2 A02), box open', 2, 'M5s', [((x, wi1, z), (0, 1, 0)) for x, z in J2B])
fset('PA', 'S5a (bench, SPP in hand) post A ISO 7379 d8x16 + 3 x M6 washer into the SPP', 1, 'SS8', [((PAX, SPP0 - PA_SP - PA_L, PAZ), (0, -1, 0))])
if os.environ.get('OLD_ADP'): fset('ADPs', 'S5b (bench) B1o + CORE + ADP on the spring module, 6 x M4x12 ISO 7380 into the B1o taps', 1, 'M4', [((x, ADP1, z), (0, 1, 0)) for x, z in ADPH])
if os.environ.get('OLD_ADP'): fset('CORE6', 'S5c (bench) 3 x M6x45 ISO 4762 through ADP + CORE into the SPP', 1, 'M6', [((x, ADP1, z), (0, 1, 0)) for x, z in COREH])
else: fset('CORE6', 'S5b (bench) 6 x M6x40 ISO 4762 12.9 + ISO 7089 washer + Loctite 243 from outside through B1o + CORE into the SPP taps, 1.0 N.m (PETG CORE clamp; Loctite because PETG creep drops the preload, review 12-14b)', 1, 'M6', [((x, co1 + 1.6, z), (0, 1, 0)) for x, z in COREH])
fset('J3sh', 'S6 (bench) J3 into B2u, 7 x M4x10 ISO 4762 from outboard, NO washer (LESSONS K78), 1.6 N.m nominal on the notched seat', 2, 'M4s', [((x, wo1, z), (0, 1, 0)) for x, z in J3SH])
fset('CAP', 'S7 elbow + spring module B2u onto B2c, 6 x M3x10 through the walls into lip taps', 2, 'M3', [((x, wi0, ZSB), (0, -1, 0)) for x in CAPB] + [((x, wo1, ZSC), (0, 1, 0)) for x in CAPX])
fset('J4sh', 'S9 (bench) J4 into B3u, 8 x M4x10 ISO 4762 from outboard, NO washer (LESSONS K78), 1.6 N.m nominal on the notched seat', 3, 'M4s', [((x, fo1, z), (0, 1, 0)) for x, z in pcd(X4, Z4, 34, 8, 22.5)])
fset('YKP', 'S7b cheek plate B1o onto the B1 lip, 6 x M5x12 ISO 7380 10.9, 2.5 N.m (wave-2 A11)', 1, 'M5', [((x, co1, z), (0, 1, 0)) for x, z in YKPH])
fset('CAP4s', 'S8b (bench, J4 in hand before S9) CAP4 over J4 port B, 2 x ISO 7380 M2.5 x 12 in place of 2 J4 rear-cover screws', 3, 'M25', [((x, yR4 - C4T, z), (0, -1, 0)) for x, z in C4S])
fset('B3j3', 'S10 forearm B3u onto the J3 output, 6 x M4x10 ISO 7380 10.9 from outboard', 3, 'M4', [((x, fo1, z), (0, 1, 0)) for x, z in pcd(X3, Z3, 12.5, 6, 0)])
fset('BRG3b', 'S11 KFL08 unit on the forearm inboard wall, 2 x ISO 7379 d5 x 4 / M4 shoulder screw + 2 x DIN 433 M5 washer, 2.2 N.m (Astra r1 #4: positive location; head modelled as the M4 button head raised 2 washers + 1.3 taller head)', 3, 'M4', [((x, fi0 - 5 - 3.3, z), (0, -1, 0)) for x, z in pcd(X3, Z3, 18.5, 2, 90)])
fset('SS3', 'S12 J3 shoulder screw through the KFL08 into the B2c M6 tap', 2, 'SS8', [((X3, wi0 - SSL[3], Z3), (0, -1, 0))])
fset('LID', 'S10b inboard half B3c onto B3u, 5 x M3x10 through the walls into lip taps', 3, 'M3', [((x, fi0, ZLT), (0, -1, 0)) for x in LIDT] + [((x, fo1, ZLC), (0, 1, 0)) for x in LIDX])
fset('B4j4', 'S14 clevis B4 onto the J4 output, 6 x M4x12 ISO 7380 10.9 from outboard', 4, 'M4', [((x, wb1, z), (0, 1, 0)) for x, z in pcd(X4, Z4, 12.5, 6, 0)])
fset('BRG4b', 'S15 KFL08 unit on the B4 inboard leg, 2 x ISO 7379 d5 x 4 / M4 shoulder screw + 2 x DIN 433 M5 washer, 2.2 N.m (Astra r1 #4; head envelope as BRG3b)', 4, 'M4', [((x, il0 - 5 - 3.3, z), (0, -1, 0)) for x, z in pcd(X4, Z4, 18.5, 2, 90)])
fset('SS4', 'S16 J4 shoulder screw through the KFL08 into the B3c M6 tap', 3, 'SS8', [((X4, fi0 - SSL[4], Z4), (0, -1, 0))])
fset('J5r', 'S17 J5 under the B4 tab, 3 x M3x10 ISO 7380 from above through B4 + SH5 (2.89 engaged of the 4.0-deep rear thread; M3x12 would bottom) (150 deg hole omitted: bend die zone)', 4, 'M3', [((x, y, zf1), (0, 0, 1)) for x, y in J5R])
fset('CAP5s', 'S17b CAP5 over J5 socket B, 1 x ISO 7380 M3 x 6 into the new tab tap', 4, 'M3', [((C5S[0], C5S[1], zf1 + C5T), (0, 0, 1))])
fset('J6r', 'S18 (bench) J6 onto the B5 flange, 4 x M3 from the J5 side', 5, 'M3', [((xr6 - T5, y, z), (-1, 0, 0)) for y, z in J6R])
fset('B5j5', 'S19 B5 + J6 onto the J5 output, 6 x M3 from below', 5, 'M3', [((x, y, o5z - T5), (0, 0, -1)) for x, y in J5O])
fset('G0j6', 'S20 2 Z-brackets onto the J6 output, 6 x M3x8 ISO 7380 from the front (gripper not on yet)', 6, 'M3', [((XR - 3.0, y, z), (1, 0, 0)) for y, z in J6O])
fset('G0grip', 'S21 gripper module onto the Z-bracket flanges, jaws closed, 4 x M3x10 ISO 7380 from the jaw side', 6, 'M3', [((XBP + 3.18, y, z), (1, 0, 0)) for y, z in HTAP])
# 2026-12-14 user-eye sweep: B2c blocks the key on the J3 keepers at S22 and B3c blocks J4A, and the gripper keepers need the gripper off -> fitted at the bench step
_KST = {'KP_J3A': 'S6b (bench, J3 in hand, plug in first) ', 'KP_J3B': 'S6b (bench, J3 in hand, plug in first) ', 'KP_J4A': 'S9b (bench, before LID) ', 'KP_GT': 'S20b (bench, gripper off) ', 'KP_GB': 'S20b (bench, gripper off) ', 'KP_J6T': 'S22a (before KP_J5: it blocks the key on one KP6T screw) ', 'KP_J5': 'S22b (after KP6T) '}
for nm_, lk_, sz_, pts_, st_ in KSCR: fset('h_' + nm_[3:] + 'k', _KST.get(nm_, 'S22 ') + st_, lk_, sz_, pts_)
for f in FAST:
    d, h, af = HD[f['size']]; hb = None
    for p_, a_ in f['pts']:
        c_ = cyl(d, add(p_, a_, 0.02), add(p_, a_, h)); hb = c_ if hb is None else hb.fuse(c_)
    P['h_' + f['name']] = (hb, f['link'], 'screw')
for j, (p0, p1, li) in SS.items():
    wall_in = {3: wi1, 4: fi1}[j]                                 # + the M6 x 11 thread end standing proud inside the box
    P['h_SS%d' % j] = (cq.Shape.cast(P['h_SS%d' % j][0].fuse(cyl(8.0, p0, p1)).fuse(cyl(6.0, (p0[0], wall_in, p0[2]), (p0[0], p0[1] + 11.0, p0[2]))).wrapped), li, 'screw')   # + d8 shank (in the KFL08 bore / the d17 wall hole)
P['h_PA'] = (cq.Shape.cast(P['h_PA'][0].fuse(cyl(8.0, (PAX, SPP0 - PA_SP - PA_L, PAZ), (PAX, SPP0 - PA_SP, PAZ))).fuse(cyl(12.0, (PAX, SPP0 - PA_SP, PAZ), (PAX, SPP0, PAZ))).wrapped), 1, 'screw')   # post A shank + 3 washers (thread tip 7.7 < SPP1 7.85)
P['h_PB'] = (cq.Shape.cast(P['h_PB'][0].fuse(cyl(8.0, (PBX, brp0 - PB_SP - PB_L, PBZ), (PBX, brp0 - PB_SP, PBZ))).wrapped), 2, 'screw')   # post B shank + 3 washers (thread tip 0.15 under the PBT face)

if TSH5:   # t3: J5 stator + every link-5/6 body (B5, J6, G0, gripper, keepers, heads) down by the shim; B5 / G0 geometry unchanged (frozen)
    _dz = cq.Location(V(0, 0, -TSH5))
    for k_, (s_, li_, kd_) in list(P.items()):
        if li_ >= 5 or k_ == 'J5': P[k_] = (cq.Shape.cast(s_.moved(_dz).wrapped), li_, kd_)
    for f_ in FAST:
        if f_['link'] >= 5: f_['pts'] = [((p_[0], p_[1], p_[2] - TSH5), a_) for p_, a_ in f_['pts']]
    SH5 = cyl(50, (X5, 0, zf0 - TSH5), (X5, 0, zf0)).cut(cyl(30, (X5, 0, zf0 - TSH5 - 1), (X5, 0, zf0 + 1)))
    for k_ in range(4):
        a_ = math.radians(45 + J5CLK + 90 * k_); SH5 = SH5.cut(cyl(3.4, (X5 + 19 * math.cos(a_), 19 * math.sin(a_), zf0 - TSH5 - 1), (X5 + 19 * math.cos(a_), 19 * math.sin(a_), zf0 + 1)))
    P['SH5'] = (SH5, 4, 'bracket'); STEEL.add('SH5'); G['SH5'] = dict(t=TSH5, mat='304 SS .030', od=50, id=30, holes='4 x d3.4 on r19 at 45 + J5CLK + 90k', link5_dz=-TSH5)
for k, (s_, li, kind) in P.items():
    if kind == 'bracket': cq.exporters.export(cq.Workplane().add(s_), os.path.join(OUT, f'v2b_{k}.step'))
    if k in ('B1', 'B2u', 'B2c', 'B3u', 'B3c', 'B4'): cq.exporters.export(cq.Workplane().add(s_.mirror('XZ', V(0, 0, 0))), os.path.join(OUT, f'v2b_{k}_R.step'))   # right arm = mirror (y -> -y); B0, B1o, B5, G0 and the spring flats are one PN
print('solids', {k: (len(v[0].Solids()), v[0].isValid()) for k, v in P.items() if v[2] in ('bracket', 'print')}, flush=True)
G['FAST'] = FAST; G['HD'] = HD
json.dump(G, open(os.path.join(OUT, 'v2b_geom.json'), 'w'), indent=1)
if os.environ.get('STEP_ONLY'): sys.exit(0)                     # geometry + interfaces only (no sweep / renders)

AXES = {1: ((0, 0, 0), (0, 0, 1)), 2: ((0, 0, Z2), (0, -1, 0)), 3: ((X3, 0, Z3), (0, -1, 0)),
        4: ((X4, 0, Z4), (0, -1, 0)), 5: ((X5, 0, 0), (0, 0, 1)), 6: ((0, 0, Z4 - TSH5), (1, 0, 0))}   # t3: J6 axis TSH5 below the arm plane (B5 frozen)
def posed(q):
    S = {k: v[0] for k, v in P.items()}
    for j in sorted(q, reverse=True):
        if not q[j]: continue
        p, a = AXES[j]
        for k, (s_, li, kind) in P.items():
            if li >= j: S[k] = S[k].rotate(V(*p), V(*p) + V(*a), q[j])
    return S
def posed_one(s_, li, q):
    for j in sorted(q, reverse=True):
        if q[j] and li >= j: p, a = AXES[j]; s_ = s_.rotate(V(*p), V(*p) + V(*a), q[j])
    return s_
def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped); d.Perform(); return d.Value() if d.IsDone() else -1.0
if os.environ.get('LIB'): sys.exit(0)                          # assy_check.py: geometry + posed() only

t0 = time.time()
rep = {'parts': {}}
for k, (s_, li, kind) in P.items():
    if kind == 'bracket':
        rep['parts'][k] = dict(link=li, mass_g=round(s_.Volume() * (7.85e-6 if k in STEEL else RHO) * 1000, 1))
rep['bracket_mass_kg'] = round(sum(v['mass_g'] for v in rep['parts'].values()) / 1000, 3)
rep['bracket_mass_beyond_J2_kg'] = round(sum(v['mass_g'] for v in rep['parts'].values() if v['link'] >= 2) / 1000, 3)
home = posed({}); ov = []
for a, b in itertools.combinations(P, 2):
    if 'rotor' in (P[a][2], P[b][2]) or 'spring' in (P[a][2], P[b][2]): continue
    _A, _B = home[a].BoundingBox(), home[b].BoundingBox()           # 2026-12-13 s16c: bbox pre-filter (same result, far fewer booleans)
    if max(_A.xmin - _B.xmax, _B.xmin - _A.xmax, _A.ymin - _B.ymax, _B.ymin - _A.ymax, _A.zmin - _B.zmax, _B.zmin - _A.zmax) > 0: continue
    v = home[a].intersect(home[b]).Volume()
    if v > 1.0: ov.append((a, b, round(v, 1)))
rep['home_overlaps_mm3'] = ov
# outer width at park (V1 limit 671 for the pair; report this arm's |y| extent from the J1 axis)
GROUPS = {}
for k, (s_, li, kind) in P.items():
    if kind not in ('rotor', 'spring'): GROUPS.setdefault(li, []).append(k)
def sweep(grid):
    worst, hits = {}, []
    for q in itertools.product(*grid.values()):
        qd = dict(zip(grid.keys(), q)); S = posed(qd)
        for la, lb in itertools.combinations(sorted(GROUPS), 2):
            if lb - la < 2: continue
            for a in GROUPS[la]:
                for b in GROUPS[lb]:
                    A, B = S[a].BoundingBox(), S[b].BoundingBox()
                    gap = max(A.xmin - B.xmax, B.xmin - A.xmax, A.ymin - B.ymax, B.ymin - A.ymax, A.zmin - B.zmax, B.zmin - A.zmax)
                    if gap > 25: continue
                    d = dist(S[a], S[b]); key = f'{a}-{b}'
                    if key not in worst or d < worst[key][0]: worst[key] = (round(d, 2), list(q))
                    if d < 0.5: hits.append([a, b] + list(q))
    return worst, hits
# V1 ranges; q2 only matters for links 0/1 vs the rest
if os.environ.get('SWEEP_EXACT'):   # 2026-12-13 s16c: the exact BRep sweep (~90 of the 97 min in s16b) is opt-in; sweep_all_v2b.py (point clouds, all spans <= 3) + diag/far_span2.py cover it
    w1, h1 = sweep({3: [5, -30, -60, -90, -120, -150, -181.5], 4: [-100, -60, -30, 0, 30, 60, 92], 5: [-90, -45, 0, 45, 90], 2: [0]})
else: w1, h1 = {}, []
rep['sweep_q3q4q5'] = dict(min_clearance=dict(sorted(w1.items(), key=lambda kv: kv[1][0])[:20]), n_contacts=len(h1), contacts=h1)
w2, h2 = sweep({2: [-10, 30, 90, 150, 186], 3: [5, -90, -181.5], 4: [-100, 0, 92], 5: [0]}) if os.environ.get('SWEEP_EXACT') else ({}, [])
rep['sweep_q2'] = dict(min_clearance=dict(sorted(w2.items(), key=lambda kv: kv[1][0])[:20]), n_contacts=len(h2), contacts=h2)
park = posed({2: 186, 3: -181.5, 4: 85}); pk = {}   # 2026-12-13 park at the V2-Q4MAX firmware limit 85 (was 92); the sweeps above keep 92 as the overtravel margin
for la, lb in itertools.combinations(sorted(GROUPS), 2):
    if lb - la < 2: continue
    for a in GROUPS[la]:
        for b in GROUPS[lb]:
            _A, _B = park[a].BoundingBox(), park[b].BoundingBox()        # 2026-12-13 s16c: true distance >= bbox gap; only the 8 smallest are reported
            if max(_A.xmin - _B.xmax, _B.xmin - _A.xmax, _A.ymin - _B.ymax, _B.ymin - _A.ymax, _A.zmin - _B.zmax, _B.zmin - _A.zmax) > 40: continue
            pk[f'{a}-{b}'] = round(dist(park[a], park[b]), 2)
rep['park_min'] = dict(sorted(pk.items(), key=lambda kv: kv[1])[:8])
yb = [park[k].BoundingBox() for k in park if P[k][2] != 'rotor']
rep['park_y_extent'] = [round(min(b.ymin for b in yb), 1), round(max(b.ymax for b in yb), 1)]
rep['runtime_s'] = round(time.time() - t0, 1)
rep['grip_envelope'] = 'J7 motor d57 cyl + bbox of solids >150 faces (sweep/overlaps only)'
json.dump(rep, open(os.path.join(OUT, 'v2b_report.json'), 'w'), indent=1)
print(json.dumps({k: rep[k] for k in ('parts', 'bracket_mass_kg', 'bracket_mass_beyond_J2_kg', 'home_overlaps_mm3', 'park_min', 'park_y_extent')}, indent=1))
print('contacts q3q4q5', len(h1), 'q2', len(h2), 'runtime', rep['runtime_s'], flush=True)

if os.environ.get('NO_RENDER'): sys.exit(0)
CQW = '/Users/yl526/Documents/ChatGPT/cad/products/cadquery-workshop'; sys.path.insert(0, CQW)
from cqw import render as R
sys.path.insert(0, os.path.join(HERE, '..', 'enclosure', 'arm_v1', 'arm_snap')); import render_fix  # noqa
import numpy as np
COL = dict(screw=(0.25, 0.25, 0.27), bracket=(0.78, 0.81, 0.85), motor=(0.18, 0.18, 0.2), rotor=(0.35, 0.35, 0.38), proxy=(0.45, 0.55, 0.68), bought=(0.8, 0.62, 0.35), spring=(0.55, 0.62, 0.2), print=(0.3, 0.3, 0.32), capenv=(0.55, 0.35, 0.25))   # 2026-12-13: KCAPS envelopes (A15)
CAPC = (0.62, 0.68, 0.76)
def items(S, q=None):
    it = []
    S = dict(S); S['GRIP'] = posed_one(GRIP_REAL, 6, q or {})   # renders show the real gripper, not the sweep envelope
    for k, (s_, li, kind) in P.items():
        c = CAPC if k in ('B2c', 'B3c') else COL[kind]
        Pp, T, _ = R._tris(S[k], 0.4); it.append((Pp, T, np.tile(c, (len(T), 1)), []))
    return it
VIEWS = [('iso', (1, -1.3, 0.8), (0, 0, 1)), ('iso_out', (0.9, 1.3, 0.7), (0, 0, 1)), ('side', (0, -1, 0), (0, 0, 1)), ('top', (0, 0, 1), (1, 0, 0))]
for stem, q, vs in [('home', {}, VIEWS), ('park', {2: 186, 3: -181.5, 4: 85}, VIEWS[:3]), ('reach_down', {2: -10, 3: -60, 4: -30}, VIEWS[:1]),
                    ('elbow90', {2: 60, 3: -90, 4: 0, 5: 45}, VIEWS[:2])]:
    vt = R._vtk_scene(items(posed(q), q), (1400, 1000))
    for vn, d, up in vs:
        p = os.path.join(OUT, f'v2b_{stem}_{vn}.png'); R._vtk_shot(*vt, d, up, p); print('wrote', p, flush=True)
