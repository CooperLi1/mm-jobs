"""crown_int r2 (2026-12-06): r1 + the C2s ring screwed to STRUCTURE + every cover thread held before its cover goes on.
Why r2: in r1 the C2s ring lost its 4 x M3 into the crown, so it (and the wrap tops) were only clamped under the crown (not screwed), and the wrap->ring
DIN 985 nuts sat in slots "capped by the crown" that r1 no longer caps (user 03:0x via main: every thread a cover screw goes into must be held before the
shell goes on; never reach inside).
  C2s ring -> LED rails (structure, on C4): RING_TIES moved to x -5 / 50, |y| 134; 4 x M3x12 ISO 7380 DOWN from above through a rail FOOT (z 1252 ..
     1259.5, seated on the ring top) into a DIN 985 M3 in a TOP-OPEN hex pocket in the ring boss (dropped in on the bench, capped by the foot). Fitted
     with the crown off; heads stay inside the crown. To lift the wrap later: crown off, 4 ring screws + the wrap screws, rails' 3 screws each, lift rails +
     ring (LED strips stay on the rails, leads slack).
  wrap -> C2s ring: 2 -> 3 x M3x12 per half (+ x 65); every DIN 985 slot is now capped by a KEEPER FINGER on the rail (finger 0.5 above the nut).
Everything else = r1."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from ci_r1 import *          # noqa: F401,F403  (r1 parts / numbers)
import ci_r1 as R1
import cadquery as cq

K.RING_TIES = dict(K.RING_TIES, x=(-5.0, 50.0), y=134.0, y_in=129.0, hole=M3['clear'])
K.WRAP_RING = dict(K.WRAP_RING, x=(-40.0, 30.0, 65.0))   # r2_3: 3rd tie 85 -> 65 (at 85 the boss ran 200 mm3 into the C1d front post lip, x >= 79)
RT, WR = K.RING_TIES, K.WRAP_RING
N3 = dict(af=5.5, h=4.0, pocket_af=5.7)          # DIN 985 M3
FOOT = dict(w=12.0, y=(128.5, 137.51), z=(K.CZ0, 1259.5))
FING = dict(w=K.WRAP_RING['nut']['slot'][0] - 1.0, gap=0.5, z0_over_nut=0.5)

# C8k C8a top keepers (audit K2: the 1114 tall C8a had 2 screws, both at the bottom): one printed bracket per side on the C4 up-leg INNER face
# (2 x M3x12 from inboard into new C4 SCS M3 taps at (52, 1231) / (52, 1240); r2_4: (38, 1235) had no driver access on +Y), arm forward to 0.3 behind C8a (= the ring spigot gap, so the screw cannot pull the panel past it);
# C8a gets 2 x d3.2 at (y +-104.5, z 1241); M3x12 ISO 7380 from the FRONT into a DIN 985 M3 in a TOP-OPEN slot in the arm (nut dropped in before C8
# goes on; the C2s ring spigot sits 0.5 above the arm top = cap). Head z 1238.15 .. 1243.85: >= 25 above the carriage collar top at the top stop
# (1213), 2.15 under the C2s downstand. No mid-height fixing is possible: the collar front edge passes in front of C8a over z 156 .. 1213.
C8K = dict(plate_x=(30.0, 60.0), plate_t=6.0, arm_x1=K.X1 - K.PANEL['t'] - 0.3, arm_y=(98.75, 111.0), z=(1226.0, 1244.5),
           c4=((52.0, 1231.0), (52.0, 1240.0)), pnl=(104.5, 1241.0), slot_x=(103.0, 107.4), slot_w=5.7)
def c8k(sg):
    c = C8K; Y = lambda a, b_: tuple(sorted((sg * a, sg * b_)))
    s = box(c['plate_x'], Y(YI - c['plate_t'], YI), c['z'])
    s = s.union(box((c['plate_x'][1] - 0.01, c['arm_x1']), Y(*c['arm_y']), c['z']))
    s = s.union(box((c['plate_x'][0], c['plate_x'][1] + 0.01), Y(c['arm_y'][0], YI), c['z']))
    for x, z in c['c4']: s = s.cut(slot_y(x, z, sg * (YI - c['plate_t'] - 1), sg * (YI + 0.01)))          # +-1.5 vertical slots (adjust to the panel)
    y, z = c['pnl']; zn = z - N3['af'] / math.sqrt(3) - 0.1
    s = s.cut(cyl_x(sg * y, z, M3['clear'] / 2, c['slot_x'][0] - 4.0, c['arm_x1'] + 1))
    s = s.cut(box(c['slot_x'], (sg * y - c['slot_w'] / 2, sg * y + c['slot_w'] / 2), (zn, c['z'][1] + 1)))
    return s
def c2s_half(sg):
    """the C2s half with r1's flange/lip extension, the moved RING_TIES bosses (top-open DIN 985 pockets) and the 3rd wrap tab."""
    r = K.cap_ring_half(sg)
    ext = R1.c2s_ext().intersect(box((-300, 300), (0.15, 300) if sg > 0 else (-300, -0.15), (1100, 1400)))
    r = r.union(ext)
    for x in RT['x']:
        r = r.cut(cq.Workplane('XY').center(x, sg * RT['y']).polygon(6, N3['pocket_af'] / math.cos(math.pi / 6)).extrude(N3['h'] + 1.0).translate((0, 0, K.CZ0 - N3['h'])))
    return r
def wr_slot_y():
    return K.wrap_ring_slot_y()
def rail(sg):
    s = R1.rail(sg)
    for x in RT['x']:                                                                                # feet on the C2s ring bosses
        s = s.union(box((x - FOOT['w'] / 2, x + FOOT['w'] / 2), tuple(sorted((sg * FOOT['y'][0], sg * FOOT['y'][1]))), FOOT['z']))
        s = s.cut(cyl_z(x, sg * RT['y'], M3['clear'] / 2, FOOT['z'][0] - 1, FOOT['z'][1] + 1))
    y0, y1 = wr_slot_y(); g = FING['gap']
    zn = WR['z'] + N3['af'] / math.sqrt(3) * 1.0                                                  # nut top (corner up) = z + AF / sqrt3
    for x in WR['x']:                                                                                # nut keeper fingers into the wrap-ring slots
        s = s.union(box((x - FING['w'] / 2, x + FING['w'] / 2), tuple(sorted((sg * (y0 + g), sg * (y1 - g)))), (zn + FING['z0_over_nut'], LR['z'][0] + 0.5)))
    return s
def screws():
    S = R1.screws()
    S['lr'] = [((x, sg * (YO + LR['base_t']), z), (0, -sg, 0), 12.0) for sg in (1, -1) for x, z in LR['holes'] + LR['spare']]
    S['c8k_c4'] = [((x, sg * (YI - C8K['plate_t']), z), (0, sg, 0), 12.0) for sg in (1, -1) for x, z in C8K['c4']]
    S['c8k_pnl'] = [((K.X1, sg * C8K['pnl'][0], C8K['pnl'][1]), (-1, 0, 0), 12.0) for sg in (1, -1)]
    S['c2s'] = [((x, sg * RT['y'], FOOT['z'][1]), (0, 0, -1), 12.0) for sg in (1, -1) for x in RT['x']]
    return S
# ================================================================== r2_5 (2026-12-06, electrical review of r2_4 via main)
# A. BR-Y tie points (4.8 ties, slots 5.4 x 2.0): W51 / W60 Micro-Fit joints lie on the BR-Y flange top (one tie station each); the friction-only
#    USB-A joint (CSMUAX socket + R2ACR-30C plug) lies on the widened BR-Y rear pad, tied on BOTH sides of the mating face; the R2ACR-30C 200 mm spare
#    USB-C is folded into a hank on the pad behind it with its own tie station. No hardware.
# B. LED strips cut at 50 mm: 250 (+Y) / 300 (-Y); feeds at the REAR rail ends (main ruling), dark ends at the front; printed stop at each strip end.
# C. AE1 / AE2 covers: 4 x nylon M3x12 pan head into the same PETG pilots (no metal within 15 of an FPC; checked in ci_chk).
# D. Speaker front gasket: closed-cell EPDM sponge ring 4.0 free (no adhesive), square 66 R3 / ID 61, on the driver frame face, located in a 1.8 deep
#    printed lip pocket on the cup (side rails extended + a bottom lip bar; no top lip: the crown roof fillet is there), compressed 4.0 -> 2.5 by the crown wall; the crown gets a 1.5 x 45 deg
#    lead-in chamfer on the band-top inner step over the -Y wall so the gasket is not scraped when the crown is lowered.
_R1_cup, _R1_crown, _R1_strip = R1.cup_new, R1.crown_new, R1.strip
TIE = dict(l=5.4, w=2.0)
PAD_X = (-105.5, -79.0)
TIE_SLOTS = [(-81.0, -100.5, 'x'), (-81.0, -87.5, 'x'), (-58.0, -100.5, 'x'), (-58.0, -87.5, 'x'),          # W51 / W60 stations (slots long in x)
             (-102.5, -38.0, 'y'), (-82.5, -38.0, 'y'), (-102.5, -64.0, 'y'), (-82.5, -64.0, 'y'),          # USB joint, plug side / socket side (long in y)
             (-91.0, -82.5, 'x'), (-91.0, -71.5, 'x'),                                                       # USB-C spare hank
             (-35.0, -97.25, 'x'), (-35.0, -55.25, 'x')]                                                     # r2_5b: 3 x WAGO 221-413 LED Y-splice bundle
JOINTS = dict(w51_joint=((-92.0, -70.0), (-99.0, -89.0), (1342.0, 1352.0)), w60_joint=((-67.0, -49.0), (-98.0, -90.0), (1342.0, 1352.0)),
              usb_joint=((-100.5, -84.5), (-70.0, -32.0), (1342.5, 1351.0)), usb_hank=((-100.0, -82.0), (-81.0, -73.0), (1342.0, 1350.0)),
              wago_bundle=((-45.25, -24.75), (-95.75, -56.25), (1342.0, 1350.5)))   # 3 x WAGO 221-413 side by side (20 x 13 x 8 each + 0.5), one tie
def br_mY():
    s = R1.end_block(-1).union(R1.mic_plate(-1))
    s = s.union(box((-106.5, MP['x'][0] + 0.01), (-(YI - 0.5), -84.0), MP['z']))
    s = s.union(box((-106.5, EB['x'][0] + 0.01), (-(YI - 0.5), -(YI - EB['t'])), (1310.0, MP['z'][1])))
    s = s.union(box(PAD_X, (-84.01, -30.0), MP['z']))                                              # r2_5: rear pad widened inboard (x -95 -> -79) for the USB joint
    pl = box((SWB['x'][1], -105.5), (-80.0, -30.0), (1284.0, MP['z'][1]))
    pl = pl.cut(cyl_x(-55.0, 1310.0, 17.0, SWB['x'][1] - 1, -105.0)).cut(box((SWB['x'][1] - 1, -105.0), (-68.0, -42.0), (1310.0, 1350.0)))
    bs = K.xbox(SWB['x'], SWB['y'], (SWB['z'][0], SWB['z'][1]), SWB['r'])
    tg = box(SWB['tongue_x'], SWB['y'], (SWB['tongue_z0'], SWB['z'][0] + 0.01))
    s = s.union(pl).union(bs).union(tg)
    s = s.cut(cyl_x(C5.SW['y'], C5.SW['z'], C5.SW['hole'] / 2, SWB['x'][0] - 1, SWB['x'][1] + 1))
    for x, y in ((-90.0, -94.0), (-70.0, -94.0)): s = s.cut(cyl_z(x, y, M3['clear'] / 2, MP['z'][0] - 1, MP['z'][1] + 1))
    for x, y, a in TIE_SLOTS:
        hx, hy = (TIE['l'] / 2, TIE['w'] / 2) if a == 'x' else (TIE['w'] / 2, TIE['l'] / 2)
        s = s.cut(box((x - hx, x + hx), (y - hy, y + hy), (MP['z'][0] - 1, MP['z'][1] + 1)))
    return s
def usb_joint():
    x, y, z = JOINTS['usb_joint']; return box(x, y, z)
def usb_route():
    r = C5.USBA['cable_d'] / 2; zp = (A.USB['z'][0] + A.USB['z'][1]) / 2; xp = A.USB['x'][0]; zj = sum(JOINTS['usb_joint'][2]) / 2
    pts = [(xp, 0.0, zp), (-92.5, 0.0, zp), (-92.5, -26.0, zp), (-92.5, JOINTS['usb_joint'][1][1] + 1.6, zj)]   # tube end 0.05 short of the joint face
    sol = []; L = 0.0
    for p, q in zip(pts[:-1], pts[1:]):
        v = cq.Vector(*q) - cq.Vector(*p); l = v.Length; L += l
        sol.append(cq.Solid.makeCylinder(r, l, cq.Vector(*p), v)); sol.append(cq.Solid.makeSphere(r, cq.Vector(*q)))
    return cq.Compound.makeCompound(sol), L
# B. strip ends (centre line inset 11.4; feed = rear end)
STRIP = {1: 250.0, -1: 300.0}
def strip_end(sg):
    Rr = K.CRR - 11.4; Rf = K.CRF - 11.4; side = (K.CX1 - K.CRF) - (K.CX0 + K.CRR)
    yc_r, yc_f = K.CHY - K.CRR, K.CHY - K.CRF                                                    # 108 / 132
    if sg > 0:
        La = Rr * (math.pi - math.asin((LR['rear_py'] - yc_r) / Rr) - math.pi / 2); rem = STRIP[1] - La - side - Rf * math.pi / 2; return yc_f - rem
    rem = STRIP[-1] - (yc_r - LR['ycut']) - Rr * math.pi / 2 - side - Rf * math.pi / 2; return -yc_f + rem
def feed_xyz(sg):
    Rr = K.CRR - 11.4; zc = sum(LR['strip_z']) / 2
    if sg > 0: return (round(K.CX0 + K.CRR - math.sqrt(Rr ** 2 - (LR['rear_py'] - (K.CHY - K.CRR)) ** 2), 2), LR['rear_py'], zc)
    return (K.CX0 + 11.4, -LR['ycut'], zc)
def strip(sg):
    yE = strip_end(sg); cut = box((100.0, 130.0), (0.0, yE) if sg > 0 else (yE, 0.0), (1200, 1300))
    return _R1_strip(sg).cut(cut)
_rail_r2 = rail
def rail(sg):
    s = _rail_r2(sg); yE = strip_end(sg); x0, x1 = K.CX1 - LR['lip'][1] - 0.01, K.CX1 - LR['lip'][0]
    return s.union(box((x0, x1), (yE - 2.0, yE) if sg > 0 else (yE, yE + 2.0), (LR['lip_lo'][1] - 0.01, LR['lip_hi'][0] + 0.01)))   # strip stop
# D. speaker gasket + lip pocket + crown lead-in
SG = dict(free=4.0, out=66.0, r=3.0, id=61.0, y=(-149.5, -147.0), lip_y=-148.8)
def cup_new():
    s = _R1_cup(); c = A.CUP; z0, z1 = c['z']; sx = A.SPK['x']; zc = A.SPK['z']; r0, r1, rh = c['rail']; ly = SG['lip_y']
    for k in (-1, 1): s = s.union(box(tuple(sorted((sx + k * r0, sx + k * r1))), (ly, A.Y_GF + 0.51), (zc - rh, zc + rh)))   # rails extended to y -148.8
    # bottom lip only (r2_5b): a top lip runs into the crown's inner R17.5 roof fillet; x -5 .. 17 keeps the LED-rail screw driver paths (x -8 / 20) clear
    s = s.union(box((sx - 5.0, sx + 17.0), (ly, A.Y_FB + 0.01), (z0 - 2.5, z0 - 0.75))).union(box((sx - 5.0, sx + 17.0), (A.Y_FB, A.Y_FB + 6.0), (z0 - 2.5, z0 + 0.01)))
    return s
def spk_gasket():
    o = K.rbox((A.SPK['x'] - SG['out'] / 2, A.SPK['x'] + SG['out'] / 2), SG['y'], (A.SPK['z'] - SG['out'] / 2, A.SPK['z'] + SG['out'] / 2), SG['r'], '|Y')
    return o.cut(cyl_y(A.SPK['x'], A.SPK['z'], SG['id'] / 2, SG['y'][0] - 1, SG['y'][1] + 1))
def crown_new():
    s = _R1_crown(); yi = -(K.CHY - K.T_CROWN); yb = -(K.CHY - K.T_GLOW)
    w = cq.Workplane('YZ').polyline([(yb - 0.01, K.BAND1 - 0.01), (yi + 0.01, K.BAND1 - 0.01), (yi + 0.01, K.BAND1 + 1.5 + 0.01)]).close().extrude(120.0).translate((-60.0, 0, 0))
    return s.cut(w)
R1.br_mY, R1.usb_joint, R1.usb_route, R1.strip, R1.cup_new, R1.crown_new = br_mY, usb_joint, usb_route, strip, cup_new, crown_new

def parts():
    P, _ = R1.parts()
    P['spk_gasket'] = spk_gasket()
    for k, (x, y, z) in JOINTS.items():
        if k != 'usb_joint': P[k] = box(x, y, z)
    P['lr_pY'] = rail(+1); P['lr_mY'] = rail(-1)
    P['c2s_a'] = c2s_half(-1); P['c2s_b'] = c2s_half(+1)
    P['c8k_pY'] = c8k(+1); P['c8k_mY'] = c8k(-1)
    S = screws()
    P['screws_new'] = [screw(p, d, L) for g, lst in S.items() if g not in ('crown', 'c8k_pnl') for p, d, L in lst] + [screw(p, d, L, M5) for p, d, L in S['crown']]
    P['c8k_heads'] = [screw(p, d, L) for p, d, L in S['c8k_pnl']]
    return P, S
PRINTS = R1.PRINTS + ('c2s_a', 'c2s_b', 'c8k_pY', 'c8k_mY')

if __name__ == '__main__':
    import time; t = time.time()
    for k, f in (('lr_pY', lambda: rail(1)), ('lr_mY', lambda: rail(-1)), ('c2s_a', lambda: c2s_half(-1)), ('c2s_b', lambda: c2s_half(1)), ('c8k_pY', lambda: c8k(1)), ('c8k_mY', lambda: c8k(-1))):
        q = sh(f()); b = q.BoundingBox()
        print(k, 'valid', q.isValid(), 'solids', len(q.Solids()), 'vol cm3', round(q.Volume() / 1e3, 2), 'bbox x %.1f %.1f y %.1f %.1f z %.1f %.1f' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))
    print(round(time.time() - t, 1), 's')
