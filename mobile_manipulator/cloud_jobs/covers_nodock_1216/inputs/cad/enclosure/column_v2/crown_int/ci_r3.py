"""crown_int r3 (2026-12-07): clean-up of the crown electronics mounting (user: "a lot of the top mounting for electronics has to be cleaned up ...
too weak, or a little bit messy ... geometry can be simplified"), plus three user items relayed by main the same day:
  (1) S2 = the real APIELE AP19BF-11EZ (19 mm, flat, latching, ring LED, 1NO1NC) + AP19B 5-lead socket, built from the maker spec
      (crown_av/vendor_docs/switch_apiele/APIELE_19mm_Spec_B.pdf p1-p2, md5 28c206fe): flange d21.8 x 1.6, ring lens d16.3, M19x1 bush, panel 10 max,
      33.0 to the tab tips, 6.5 tabs 2.8 x 0.5, 25 hex nut, socket 22 long (41.5 to the socket back), 5 x 0.5 mm2 leads.
  (2) S2 mount: one clean tombstone tongue on the -Y side bracket, no 2.5 tongue, no U-plate / spanner slot; nut tightened on the bench.
  (3) e-stop see-through: the crown e-stop notch was a prism cut through a hollow shell, so its side faces were open into the crown. r3 closes them
      with return walls and tightens the gap to the C3 bezel from 2.0 to 1.0.
Parts (r2_5 -> r3):
  MA+Y + AB (+ its 2 C4 screws) -> SB+Y  side bracket +Y: end block + mic plate + arm round the C4 +Y leg front edge + one stiff antenna corner
                                         (shelf + 2 paddles at 90 deg). AE1 / AE2 covers -> ONE L cover 2.0 thick, 3 nylon screws (was 2 x 0.8, 4 screws)
  BR-Y                            -> SB-Y  side bracket -Y: end block (2 screws, was 4) + one flat deck (mic lugs, joints, tie slots) + C4-line rib +
                                         rear wall + S2 tongue (8.2 panel at the switch)
  C2g spider: feet 1.5 -> 3.0 thick, d9 -> d10 (screw-clamped). LED rails: baffle 1.5 -> 2.0, spare slot deleted, +Y rail rear end y 116 -> 119
  (clears the new e-stop return wall). Cup, C2s, C8k: unchanged (r2_5).
r3a (2026-12-07, CR-2, option A approved by electrical via main): W60 joint + its tie station +3.5 in y (old -y slot was blind over the rib);
WAGO 221-413 bundle and its 2 tie slots deleted -> SPL-LED soldered Y-splice under the deck (spl_led); real LED feed leads strip pad -> splice
(led_leads); W44 joint ends swapped (column CSMUAX jack at y -32, crown R2ACR plug at y -70; usb_route). Backup: ci_r3.pre_r3a_20261207.py.
Imports ci_r2 / ci_r1 / col / cav_r5n READ-ONLY. Writes nothing outside crown_int/."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from ci_r2 import *          # noqa: F401,F403  (r2_5 parts / numbers)
import ci_r1 as R1
import ci_r2 as R2
import cadquery as cq

# ------------------------------------------------------------------ r3 parameter changes to shared r1 / r2 dicts (in memory only)
R1.LR['baffle_z'] = (1269.5, 1271.5)          # 1.5 -> 2.0 thick (below it the strip top is 1269.5: light path unchanged)
R1.LR['spare'] = ()                           # spare base slot deleted (the C4 tap at (20, 1275.5) becomes optional)
R1.LR['rear_py'] = 119.0                      # +Y rail rear end 116 -> 119: 2.5 clear of the e-stop return wall (y <= 116.5)
# (rail base plate kept at z 1254..1278.5: lowering it moves the C4 taps into the rail's own driver path; raising the baffle hits the cup)
R1.SPIDER['foot_t'] = 3.0; R1.SPIDER['foot_d'] = 10.0   # screw-clamped feet 1.5 -> 3.0 thick (head top 1353.65 < roof 1357.5)

YI, YO = R1.YI, R1.YO                          # C4 up-leg inner / outer |y| 104.75 / 111.10
DECK_Z = (1336.0, 1342.0)                      # same level as the r2_5 mic plates (tray lugs sit on it at 1342)
EB = dict(x=(-15.0, 32.0), z=(1300.0, 1342.0), t=6.0, holes=((-8.0, 1328.0), (22.0, 1328.0)))   # 2 screws per side into the EXISTING C4 taps
PANEL_X = (-117.5, -109.3)                     # S2 panel stack at the switch: filler face 0.5 in from the crown face .. wall inner face (8.2 <= 10 max)
WALL_X0 = -114.8                               # SB-Y rear wall outer face: 0.7 off the crown inner face (0.59 under the R17.5 roof fillet at z 1342)
TONGUE = dict(y=(-69.0, -41.0), z0=1252.5, top=1324.0)    # 28 wide; notch 29 (0.5 gaps), rounded top concentric with S2 (y -55, z 1310)
S2C = (-55.0, 1310.0)
NYLON = dict(d=3.0, head_d=5.6, head_h=2.4, clear=3.2, pilot=2.8)   # ISO 7045 M3 x 8 pan head, nylon PA66 (antenna cover)

def Yr(sg, a, b): return tuple(sorted((sg * a, sg * b)))
def tri_x(x0, x1, pts):
    """triangular prism along x from a (y, z) triangle."""
    return cq.Workplane('YZ', origin=(x0, 0, 0)).polyline(pts).close().extrude(x1 - x0)

# ------------------------------------------------------------------ side brackets
def _sb_core(sg):
    """end block (C4 inner face) + mic plate with the 2 lug bosses + 2 end gussets (outside the screw driver paths)."""
    s = box(EB['x'], Yr(sg, YI - EB['t'], YI), EB['z'])
    s = s.union(box((-47.0, 33.0), Yr(sg, 42.0, YI - 0.5), DECK_Z))
    yb = sg * (YI - EB['t'])
    for x0, x1 in ((-15.0, -12.0), (27.0, 32.0)):
        s = s.union(tri_x(x0, x1, [(yb, 1336.01), (yb - sg * 8.0, 1336.01), (yb, 1328.0)]))
    for x, y in R1.lug_pts(sg): s = s.union(cyl_z(x, y, 5.0, 1333.0, DECK_Z[1]))
    return s
def _sb_holes(s, sg):
    for x, y in R1.lug_pts(sg): s = s.cut(cyl_z(x, y, M3['pilot'] / 2, 1333.5, DECK_Z[1] + 1))
    for x, z in EB['holes']: s = s.cut(R1.slot_y(x, z, sg * (YI - EB['t'] - 1), sg * (YI + 1)))
    return s

# antenna corner on SB+Y (outside the +Y leg, joined to the deck by an arm round the leg's front edge x 60)
ANT = dict(arm=((33.0, 67.0), (90.0, YI - 0.5)), bridge=((60.5, 67.0), (YI - 0.5, YO + 0.5)), shelf=((56.0, 110.0), (YO + 0.5, 144.0)),
           wall=dict(x=(56.0, 110.0), y=(140.0, 144.0)), front=dict(x=(106.0, 110.0), y=(97.0, 144.0)), z=(1316.0, DECK_Z[1]), corner=(105.0, 139.0, 5.0),
           cover_t=2.0, fpc_t=0.2)
AE1 = dict(x=(64.2, 99.7), z=(1319.7, 1329.3)); AE2 = dict(y=(103.5, 139.0), z=(1320.2, 1329.8))    # same FPCs (35.5 x 9.6), r3 positions
AE_SCR = [('y', 61.7, 1324.5), ('y', 102.2, 1324.5), ('x', 101.0, 1325.0)]                          # 3 nylon screws (wall leg x2, front leg x1)
def _round_corner(z0, z1, cx, cy, r, grow=0.0):
    """material to remove so the +x/+y corner at (cx + r, cy + r) becomes an arc of radius r + grow about (cx, cy)."""
    return box((cx, cx + r + grow + 5), (cy, cy + r + grow + 5), (z0 - 1, z1 + 1)).cut(cyl_z(cx, cy, r + grow, z0 - 2, z1 + 2))
def sb_pY():
    s = _sb_core(+1); a = ANT; z0, z1 = a['z']
    s = s.union(box(a['arm'][0], a['arm'][1], DECK_Z)).union(box(a['bridge'][0], a['bridge'][1], DECK_Z)).union(box(a['shelf'][0], a['shelf'][1], DECK_Z))
    s = s.union(box(a['wall']['x'], a['wall']['y'], (z0, z1))).union(box(a['front']['x'], a['front']['y'], (z0, z1)))
    cx, cy, r = a['corner']; s = s.cut(_round_corner(z0, z1, cx, cy, r))
    yw0 = a['wall']['y'][0]; xf0 = a['front']['x'][0]
    for ax, u, zc in AE_SCR:                                                                          # bosses behind the paddles + pilots
        if ax == 'y': s = s.union(cyl_y(u, zc, 4.0, yw0 - 3.0, yw0 + 0.01))
        else: s = s.union(cyl_x(u, zc, 4.0, xf0 - 3.0, xf0 + 0.01))
    s = _sb_holes(s, +1)
    yw1 = a['wall']['y'][1]; xf1 = a['front']['x'][1]
    for ax, u, zc in AE_SCR:
        if ax == 'y': s = s.cut(cyl_y(u, zc, NYLON['pilot'] / 2, yw0 - 2.5, yw1 + 1))
        else: s = s.cut(cyl_x(u, zc, NYLON['pilot'] / 2, xf0 - 2.5, xf1 + 1))
    return s
def ae_parts():
    a = ANT; yw = a['wall']['y'][1]; xf = a['front']['x'][1]; t = a['fpc_t']; c = a['cover_t']; cx, cy, r = a['corner']
    f1 = box(AE1['x'], (yw, yw + t), AE1['z']); f2 = box((xf, xf + t), AE2['y'], AE2['z'])
    zc0, zc1 = min(AE1['z'][0], AE2['z'][0]) - 3.0, max(AE1['z'][1], AE2['z'][1]) + 3.0
    leg1 = box((AE1['x'][0] - 5.2, cx), (yw + t, yw + t + c), (zc0, zc1)); leg2 = box((xf + t, xf + t + c), (AE2['y'][0] - 5.0, cy), (zc0, zc1))
    arc = cyl_z(cx, cy, r + t + c, zc0, zc1).cut(cyl_z(cx, cy, r + t, zc0 - 1, zc1 + 1)).intersect(box((cx, cx + 20), (cy, cy + 20), (zc0 - 1, zc1 + 1)))
    cov = leg1.union(leg2).union(arc)
    sc = []
    for ax, u, zc in AE_SCR:
        if ax == 'y': cov = cov.cut(cyl_y(u, zc, NYLON['clear'] / 2, yw - 1, yw + 5)); sc.append(((u, yw + t + c, zc), (0, -1, 0)))
        else: cov = cov.cut(cyl_x(u, zc, NYLON['clear'] / 2, xf - 1, xf + 5)); sc.append(((xf + t + c, u, zc), (-1, 0, 0)))
    return dict(ae1_fpc=f1, ae2_fpc=f2, ae_cover=cov), sc

# -Y side bracket with the S2 tongue
JOINTS3 = dict(w51_joint=((-61.0, -51.0), (-98.0, -76.0), (1342.0, 1352.0)),        # W51 now lies along y, right where the S2 lead comes up
               w60_joint=((-92.0, -70.0), (-95.5, -85.5), (1342.0, 1352.0)),        # W60 takes the old W51 spot; r3a: +3.5 in y (CR-2, main 12-07)
               usb_joint=R2.JOINTS['usb_joint'], usb_hank=R2.JOINTS['usb_hank'])
# r3a (CR-2, electrical approved option A, main 2026-12-07): the 3 x WAGO 221-413 LED Y-splice bundle is DELETED (it was also modelled at the
# 221-412 width, 13 instead of 18.8: LESSONS V-WAGOSIZE1); replaced by SPL-LED, a soldered Y-splice under the deck (spl_led below).
TIE3 = [(-81.0, -97.0, 'x'), (-81.0, -84.0, 'x'),                                      # W60 station, r3a +3.5 in y: the old -100.5 slot was blind over the
                                                                                       # rib (LESSONS D-BLINDSLOT1); one tie holds the W60 joint (top) + SPL-LED (under)
        (-63.4, -87.0, 'y'), (-48.6, -87.0, 'y'),                                      # W51 station (joint along y)
        (-102.5, -38.0, 'y'), (-82.5, -38.0, 'y'), (-102.5, -64.0, 'y'), (-82.5, -64.0, 'y'),   # USB joint, both sides of the mating face
        (-91.0, -82.5, 'x'), (-91.0, -71.5, 'x')]                                      # USB-C spare hank (r3a: the 2 WAGO slots are deleted)
LEAD_WIN = ((-63.5, -48.5), (-63.0, -47.5))                                           # S2 lead up through the deck
LED_WIN = ((-108.0, -98.0), (-96.0, -84.0))                                            # LED feed leads up through the deck (rear -Y corner)
def sb_mY():
    s = _sb_core(-1)
    s = s.union(box((WALL_X0, -47.0 + 0.01), (-(YI - 0.5), -30.0), DECK_Z))                         # deck, rear part (joints, USB, tie slots)
    s = s.union(box((WALL_X0, EB['x'][0] + 0.01), (-(YI - 0.5), -(YI - 0.5 - 6.0)), (1310.0, DECK_Z[1])))   # rib along the C4 line (L section with the deck)
    s = s.union(box((WALL_X0, PANEL_X[1]), (-(YI - 0.5), -40.0), (1288.0, DECK_Z[1])))              # rear wall (closes the corner: box-stiff)
    s = s.union(box((WALL_X0, PANEL_X[1]), TONGUE['y'], (TONGUE['z0'], 1288.01)))                   # tongue below the wall, same 5.5 section
    fl = K.xbox((PANEL_X[0], WALL_X0 + 0.01), TONGUE['y'], (1230.0, TONGUE['top']), 14.0).intersect(box((-200, 0), (-200, 0), (TONGUE['z0'], 1400)))
    s = s.union(fl)                                                                                  # filler in the crown notch, face 0.5 in
    s = s.union(tri_x(WALL_X0, -60.0, [(-(YI - 6.5), 1336.01), (-(YI - 6.5) + 6.0, 1336.01), (-(YI - 6.5), 1330.0)]))   # small fillet strip at rib / deck
    s = _sb_holes(s, -1)
    s = s.cut(cyl_x(S2C[0], S2C[1], 19.2 / 2, PANEL_X[0] - 1, PANEL_X[1] + 1))                      # S2 hole d19.2 (M19 x 1)
    for (x, y) in (LEAD_WIN, LED_WIN): s = s.cut(K.rbox(x, y, (DECK_Z[0] - 1, DECK_Z[1] + 1), 2.0, '|Z'))
    for x, y, a in TIE3:
        hx, hy = (R2.TIE['l'] / 2, R2.TIE['w'] / 2) if a == 'x' else (R2.TIE['w'] / 2, R2.TIE['l'] / 2)
        s = s.cut(box((x - hx, x + hx), (y - hy, y + hy), (1328.0, DECK_Z[1] + 1)))         # r3a: through the deck AND the 6 x 6 rib fillet strip
                                                                                            # (the W60 -y slot at y -97 sits over it: D-BLINDSLOT1)
    return s

# ------------------------------------------------------------------ S2: APIELE AP19BF-11EZ/S/12V + AP19B socket, from the maker spec (p2 drawing)
SWR = dict(flange_d=21.8, flange_t=1.6, lens_d=16.3, bush_d=19.0, bush_l=18.0, base_d=20.5, tips=33.0, tab_l=6.5, tab=(2.8, 0.5),
           nut_af=25.0, nut_t=4.0, sock_d=22.0, sock_l=22.0, sock_back=41.5, latch=(10.0, 3.0, 2.5), lead_od=6.0, lead_R=(12.0, 10.0))
#   lengths from the PANEL face (conservative: the spec's 33.0 / 41.5 may start at the flange front, which is 1.6 shorter);
#   bush_l 18 and base_d 20.5 [E] read off the scaled drawing; nut thickness 4.0 [E] (not dimensioned); lead = 5 x 0.5 mm2 (OD ~2.0) as a d6 bundle,
#   bend R 12 / 10 >= 5 x OD; the yellow NC lead is cut back and heat-shrunk inside the bundle (electrical).
def s2_parts():
    w = SWR; y, z = S2C; xp = PANEL_X[0]; ax = lambda r, a, b: cyl_x(y, z, r, a, b)
    head = ax(w['flange_d'] / 2, xp - w['flange_t'], xp).cut(ax(w['lens_d'] / 2, xp - w['flange_t'] - 1, xp - w['flange_t'] + 0.4)).union(ax(w['lens_d'] / 2 - 0.6, xp - w['flange_t'] + 0.2, xp))
    bush = ax(w['bush_d'] / 2, xp, xp + w['bush_l'])
    t0 = xp + w['tips'] - w['tab_l']; base = ax(w['base_d'] / 2, xp + w['bush_l'] - 0.01, t0)
    tabs = None                                                                      # bottom view: NC / NO / C in a line (4.4 / 4.6), LED tabs 12.7 apart
    for dy, dz, a in ((0.0, 4.4, 0), (0.0, 0.0, 0), (0.0, -4.6, 0), (-6.35, 0.0, 1), (6.35, 0.0, 1)):
        hy, hz = (w['tab'][0] / 2, w['tab'][1] / 2) if a == 0 else (w['tab'][1] / 2, w['tab'][0] / 2)
        t = box((t0 - 0.01, xp + w['tips']), (y + dy - hy, y + dy + hy), (z + dz - hz, z + dz + hz)); tabs = t if tabs is None else tabs.union(t)
    xs1 = xp + w['sock_back']; xs0 = xs1 - w['sock_l']
    sock = ax(w['sock_d'] / 2, xs0, xs1).union(box((xs0 + 2.0, xs0 + 2.0 + w['latch'][0]), (y - w['latch'][1] / 2, y + w['latch'][1] / 2), (z + w['sock_d'] / 2 - 0.5, z + w['sock_d'] / 2 + w['latch'][2])))
    r_ = w['nut_af'] / math.sqrt(3)
    nut = cq.Workplane('YZ', origin=(PANEL_X[1], 0, 0)).center(y, z).polygon(6, 2 * r_).extrude(w['nut_t']).cut(ax(w['bush_d'] / 2, PANEL_X[1] - 1, PANEL_X[1] + w['nut_t'] + 1))
    return dict(sw_head=head, sw_body=bush.union(base).union(tabs).union(sock), sw_nut=nut, sw_lead=s2_lead()[0])
def s2_lead():
    """5-lead bundle d6: out of the socket back +x, bend R12 up, up through the deck window, bend R10 toward -y, into the W51 joint end (y -76)."""
    w = SWR; y, z = S2C; r = w['lead_od'] / 2; R1_, R2_ = w['lead_R']; x0 = PANEL_X[0] + w['sock_back']
    xa = x0 + 8.0; xv = xa + R1_; zt = 1337.0; zj = sum(JOINTS3['w51_joint'][2]) / 2; yj = JOINTS3['w51_joint'][1][1]
    assert abs((zt + R2_) - zj) < 1e-6, 'bend 2 must end at the joint centre height'
    sol = [cq.Solid.makeCylinder(r, xa - x0, cq.Vector(x0, y, z), cq.Vector(1, 0, 0))]
    sol.append(_arc_tube((xa, y, z + R1_), R1_, r, 'xz'))
    sol.append(cq.Solid.makeCylinder(r, zt - (z + R1_), cq.Vector(xv, y, z + R1_), cq.Vector(0, 0, 1)))
    sol.append(_arc_tube((xv, y - R2_, zt), R2_, r, 'yz'))
    sol.append(cq.Solid.makeCylinder(r, (y - R2_) - yj - 0.05, cq.Vector(xv, y - R2_, zj), cq.Vector(0, -1, 0)))
    L = (xa - x0) + math.pi / 2 * R1_ + (zt - z - R1_) + math.pi / 2 * R2_ + ((y - R2_) - yj)
    s = sol[0]
    for q in sol[1:]: s = s.fuse(q)
    return cq.Workplane('XY').add(s.clean()), L
def _arc_tube(c, R, r, plane):
    """quarter torus (analytic, no sweep fallback: LESSONS P-SWEEPKW1). 'xz': centre c, axis y, from below c heading +x to +x of c heading +z;
    'yz': centre c, axis x, from +y of c heading +z to above c heading -y."""
    cx, cy, cz = c
    if plane == 'xz':
        t = cq.Solid.makeTorus(R, r, cq.Vector(cx, cy, cz), cq.Vector(0, 1, 0))
        keep = box((cx, cx + R + r + 1), (cy - r - 1, cy + r + 1), (cz - R - r - 1, cz))
    else:
        t = cq.Solid.makeTorus(R, r, cq.Vector(cx, cy, cz), cq.Vector(1, 0, 0))
        keep = box((cx - r - 1, cx + r + 1), (cy, cy + R + r + 1), (cz, cz + R + r + 1))
    q = t.intersect(keep.val())
    assert len(q.Solids()) == 1 and q.isValid(), 'quarter torus not one valid solid'
    return q.Solids()[0]
def s2_keepout():
    """socket pull-out (15 mm behind the socket back, d24) + lead bundle: kept >= 1.0 from everything but its own joint."""
    x1 = PANEL_X[0] + SWR['sock_back']; return cyl_x(S2C[0], S2C[1], 12.0, x1, x1 + 8.0)
def s2_spanner():
    """bench check: open-end spanner 25 AF, 3.6 thick, on the nut, handle out along +y (SB-Y on the bench, switch fitted, socket off)."""
    return box((PANEL_X[1] + 0.2, PANEL_X[1] + 3.8), (S2C[0] - 14.0, 40.0), (S2C[1] - 13.0, S2C[1] + 13.0)).cut(cyl_x(S2C[0], S2C[1], 12.6, PANEL_X[1], PANEL_X[1] + 5))

# ------------------------------------------------------------------ crown r3: tombstone S2 notch + tight e-stop notch with return walls
EH3 = dict(x=(-137.0, -57.0), y=(31.0, 114.0), z0=1238.0)      # was x (-137, -56), y (30, 115): 1.0 to the C3 bezel faces (was 2.0)
EW = dict(t=2.5, t_y0=5.0, z0=1255.5)                         # return walls inside the shell (y0 face 5 thick, merged with the rear bay wall)
def _lift_solids():
    import os as _o
    L = cq.Shape.importBrep(_o.path.join(A.REF, 'lift53d_top.brep')); return L.Solids()
def estop_walls():
    x0, x1 = EH3['x']; y0, y1 = EH3['y']; t = EW['t']
    outer = K.rbox((x0 - 20 - t, x1 + t), (y0 - EW['t_y0'], y1 + t), (EW['z0'], K.CZ1 + 5), 10.0 + t, '|Z')
    inner = K.rbox((x0 - 20, x1), (y0, y1), (EW['z0'] - 1, K.CZ1 + 6), 10.0, '|Z')
    cav = K.prism(K.RRc(T), K.CZ0 - 1, K.CZ1 - T).faces('>Z').edges().fillet(K.CROWN_FILLET - T)
    w = outer.cut(inner).intersect(cav).cut(K.rear_bay(inner=True))
    rel = []                                                         # lift solids under / in the wall footprint: no wall below their top + 0.5
    for q in _lift_solids():                                          # (the crown is lowered from above, so nothing may sit under a wall in plan)
        b = q.BoundingBox()
        if b.zmax < EW['z0'] - 0.5 or b.xmax < x0 - 20 - t - 0.5 or b.xmin > x1 + t + 0.5 or b.ymax < y0 - EW['t_y0'] - 0.5 or b.ymin > y1 + t + 0.5: continue
        if b.xmax <= x1 - 0.5 and b.ymin >= y0 + 0.5 and b.ymax <= y1 - 0.5: continue      # wholly inside the notch: walls are >= 0.5 off by plan
        rel.append(((round(b.xmin - 0.5, 2), round(b.xmax + 0.5, 2)), (round(b.ymin - 0.5, 2), round(b.ymax + 0.5, 2)), round(b.zmax + 0.5, 2)))
        w = w.cut(box((b.xmin - 0.5, b.xmax + 0.5), (b.ymin - 0.5, b.ymax + 0.5), (1000.0, b.zmax + 0.5)))
    return w, rel
def crown_new():
    saved = dict(K.ESTOP_HOLE), dict(R1.SWB)
    try:
        K.ESTOP_HOLE.clear(); K.ESTOP_HOLE.update(EH3)
        R1.SWB.update(dict(y=TONGUE['y'], z=(1290.0, TONGUE['top']), r=14.0))        # R1 crown cut = filler + 0.5 (y -69.5 .. -40.5, top 1324.5)
        s = R2.crown_new()                                                            # r2_5 crown (incl. the -Y band lead-in chamfer) with the r3 notches
    finally:
        K.ESTOP_HOLE.clear(); K.ESTOP_HOLE.update(saved[0]); R1.SWB.clear(); R1.SWB.update(saved[1])
    w, rel = estop_walls(); s = s.union(w)
    s = s.cut(K.rbox((EH3['x'][0] - 20, EH3['x'][1]), EH3['y'], (EH3['z0'], K.CZ1 + 5), 10.0, '|Z'))   # re-cut (walls must not close the notch)
    crown_new.relief = rel
    return s
crown_new.relief = []

def c2s_half(sg):
    """r3 (port 12-07): Onshape 'c2 n sk' is shared by the crown notch AND the C2s notch, so the C2s halves take the r3 notch EH3 too
    (only inside K.cap_ring_half; R1.c2s_ext is left alone: its Onshape bands are split at the y 115 / -26 lines)."""
    saved = dict(K.ESTOP_HOLE)
    try:
        K.ESTOP_HOLE.clear(); K.ESTOP_HOLE.update(EH3)
        return R2.c2s_half(sg)
    finally:
        K.ESTOP_HOLE.clear(); K.ESTOP_HOLE.update(saved)

# ------------------------------------------------------------------ screws (r3)
def screws():
    S = {}
    S['cup'] = [((x, -YI, z), (0, -1, 0), 16.0) for x, z in R1.CUPB['pts']]
    S['sb_m'] = [((x, -(YI - EB['t']), z), (0, -1, 0), 12.0) for x, z in EB['holes']]
    S['sb_p'] = [((x, (YI - EB['t']), z), (0, 1, 0), 12.0) for x, z in EB['holes']]
    S['lug'] = [((x, y, R1.LUG_Z1 + R1.SPIDER['foot_t']), (0, 0, -1), 16.0) for x, y in A.lug_pts()]
    S['lr'] = [((x, sg * (YO + LR['base_t']), z), (0, -sg, 0), 12.0) for sg in (1, -1) for x, z in LR['holes'] + LR['spare']]
    _, sc = ae_parts(); S['ae_nylon'] = [(p, d, 8.0) for p, d in sc]
    S['crown'] = [((x, y, K.CZ1), (0, 0, -1), 10.0) for x, y in R1.CROWN_NEW_SCREWS]
    S['c8k_c4'] = [((x, sg * (YI - C8K['plate_t']), z), (0, sg, 0), 12.0) for sg in (1, -1) for x, z in C8K['c4']]
    S['c8k_pnl'] = [((K.X1, sg * C8K['pnl'][0], C8K['pnl'][1]), (-1, 0, 0), 12.0) for sg in (1, -1)]
    S['c2s'] = [((x, sg * RT['y'], FOOT['z'][1]), (0, 0, -1), 12.0) for sg in (1, -1) for x in RT['x']]
    return S

def parts():
    N = C5.new_parts()
    keep = ('tray', 'board', 'driver', 'usb_plug', 'amp_base', 'amp_cap', 'amp_board', 'amp_env', 'aux_plug', 'iso_env', 'screws_amp')
    P = {k: N[k] for k in keep}
    P['cup'] = R2.cup_new(); P['spk_gasket'] = R2.spk_gasket()
    P['sb_pY'] = sb_pY(); P['sb_mY'] = sb_mY(); P['spider'] = R1.spider(); P['gaskets'] = R1.gaskets()
    P['lr_pY'] = R2.rail(+1); P['lr_mY'] = R2.rail(-1); P['strip_pY'] = R2.strip(+1); P['strip_mY'] = R2.strip(-1)
    aep, _ = ae_parts(); P.update(aep)
    P.update(s2_parts())
    for k, (x, y, z) in JOINTS3.items(): P[k] = box(x, y, z)
    P['spl_led'] = spl_led(); P.update(led_leads()[0])                                # r3a
    P['c2s_a'] = c2s_half(-1); P['c2s_b'] = c2s_half(+1); P['c8k_pY'] = c8k(+1); P['c8k_mY'] = c8k(-1)
    S = screws()
    P['screws_new'] = [R1.screw(p, d, L) for g, lst in S.items() if g not in ('crown', 'c8k_pnl', 'ae_nylon') for p, d, L in lst] + [R1.screw(p, d, L, R1.M5) for p, d, L in S['crown']]
    P['screws_nylon'] = [R1.screw(p, d, L, NYLON) for p, d, L in S['ae_nylon']]
    P['c8k_heads'] = [R1.screw(p, d, L) for p, d, L in S['c8k_pnl']]
    return P, S
# ------------------------------------------------------------------ r3a (CR-2, 2026-12-07): W44 joint ends swapped, SPL-LED, real LED feed leads
# Paths from the CR-2 route search (crown_int/out/cr2_20261207, voxel Dijkstra on the r3 meshes + exact OCC check); see CR2_CROWN_ANSWERS_2026-12-07.md.
def _tube(pts, r):
    """polyline cable: cylinders + a sphere at each vertex (same form as ci_r2.usb_route). Returns (compound, length)."""
    sol = []; L = 0.0                                                          # no sphere at the start (plug / pad face)
    for p, q in zip(pts[:-1], pts[1:]):
        v = cq.Vector(*q) - cq.Vector(*p); l = v.Length; L += l
        sol.append(cq.Solid.makeCylinder(r, l, cq.Vector(*p), v)); sol.append(cq.Solid.makeSphere(r, cq.Vector(*q)))
    return cq.Compound.makeCompound(sol), L
def _arc(c, R, a0, a1, axis_pl, n=6):
    """points on an arc in the plane 'xz' (y fixed = c[1]): angle measured from +x towards +z."""
    out = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        out.append((round(c[0] + R * math.cos(a), 3), c[1], round(c[2] + R * math.sin(a), 3)))
    return out
# SPL-LED: soldered Y-splice of the three LED nets (+12 V, GND, data): per net, W29 conductor + the +Y feed + the -Y feed, twisted, soldered,
# 3.2 adhesive heat-shrink ~15 long each, joints staggered >= 15 apart, one d6 x 60 sleeve over all. 22 AWG both sides. Fitting note:
# "SPL-LED, soldered, cut to service". Lies along x UNDER the SB-Y deck (top touches the deck underside), tied by ONE tie through the W60
# station slots (x -81, y -97 / -84): the same tie holds the W60 joint on the deck top. -Y feed enters the -x end, +Y feed + W29 the +x end;
# >= 10 straight lead before each end.
SPL = dict(x=(-90.0, -30.0), y=-91.0, z=1332.9, d=6.0, stagger=15.0, joint_hs=(3.2, 15.0))
LEAD_R = 1.75                                                   # 3 x 22 AWG (OD 1.6) round bundle d3.45 [E: lead OD]
def spl_led():
    x0, x1 = SPL['x']; return cq.Workplane('XY').add(cq.Solid.makeCylinder(SPL['d'] / 2, x1 - x0, cq.Vector(x0, SPL['y'], SPL['z']), cq.Vector(1, 0, 0)))
YP_LANE = -89.3                                                 # +Y feed lane at the +x end (W29 takes y -92.7 beside it)
LED_PY_FLAT = dict(x=(-106.4, -101.6), y=(116.95, 118.55), z=(1264.5, 1273.5))   # pad leg: 3 wires laid flat (1.6 thick) in the 2.5 slot between
                                                                                 # the rail end (y 119) and the e-stop return wall (y 116.5): 0.45 each side
LED_PY_PTS = ([(-103.0, 120.5, 1276.0), (-101.8, 121.2, 1278.0), (-101.8, 125.2, 1281.0), (-62.8, 125.2, 1281.0), (-62.8, 125.2, 1295.2),
               (-55.8, 125.2, 1304.2), (-53.8, 119.2, 1310.2), (-50.8, 110.2, 1312.2), (-50.8, 26.2, 1312.2), (-52.8, 24.2, 1312.2),
               (-52.8, -21.8, 1312.2), (-57.8, -28.8, 1312.2), (-61.8, -33.8, 1317.2), (-64.8, -37.8, 1321.2), (-66.8, -44.8, 1321.2),
               (-66.8, -81.8, 1321.2), (-62.0, YP_LANE, 1322.0), (-14.0, YP_LANE, 1322.0)]
              + [(x, YP_LANE, z) for x, _, z in _arc((-14.0, 0.0, 1327.5), 5.5, -90.0, 90.0, 'xz')[1:]]
              + [(SPL['x'][1] + LEAD_R + 0.05, YP_LANE, SPL['z'])])          # end 0.05 short of the sleeve face
LED_MY_PTS = ([(-106.6, -84.5, 1266.0), (-105.5, -88.5, 1285.0), (-105.5, -91.0, 1300.0), (-105.5, -91.0, 1327.5)]
              + [(x, -91.0, z) for x, _, z in _arc((-100.0, 0.0, 1327.5), 5.5, 180.0, 90.0, 'xz')[1:]]
              + [(SPL['x'][0] - LEAD_R - 0.05, -91.0, SPL['z'])])
def led_leads():
    """crown-owned LED feed leads, strip pad -> SPL-LED end. Returns dict of parts + lengths (pad leg included for +Y)."""
    pY, LpY = _tube(LED_PY_PTS, LEAD_R); mY, LmY = _tube(LED_MY_PTS, LEAD_R)
    f = LED_PY_FLAT; flat = box(f['x'], f['y'], f['z'])
    pad_leg = (f['z'][1] - 1263.5) + 1.5                                          # down the slot from the pad + the step out of the rail end
    return dict(led_pY_lead=pY, led_mY_lead=mY, led_pY_flat=flat), {'+Y': round(LpY + pad_leg, 1), '-Y': round(LmY + 2.0, 1)}
# W44 (CR-2 swap): column CSMUAX A-F jack at the joint's y -32 end; crown R2ACR-30C A-M plug at the y -70 end, its cable straight into the hank.
# The board leg (AU1 right-angle C plug back -> hank) returns along x -79.5 (clear of the column CSMUAX lane at x -92.5 and of the aux plug).
def usb_route():
    r = C5.USBA['cable_d'] / 2; zp = (A.USB['z'][0] + A.USB['z'][1]) / 2; xp = A.USB['x'][0]; zj = sum(JOINTS3['usb_joint'][2]) / 2
    hy0, hy1 = JOINTS3['usb_hank'][1]; jy0 = JOINTS3['usb_joint'][1][0]
    a = [(xp - 0.05, 0.0, zp), (-86.0, -2.0, zp), (-86.0, -8.0, zp), (-83.0, -12.0, zp), (-83.0, -21.5, zp), (-79.5, -31.0, 1352.5),
         (-79.5, -70.0, 1347.5), (-79.5, hy0 + 4.0, 1346.0), (JOINTS3['usb_hank'][0][1] + r + 0.05, hy0 + 4.0, 1346.0)]   # board leg into the hank (+x side)
    # the 3 mm hank -> joint y -70 face (A plug) leg is inside the hank / joint envelopes (not drawn as a tube)
    return _tube(a, r)
PRINTS = ('cup', 'sb_pY', 'sb_mY', 'spider', 'lr_pY', 'lr_mY', 'ae_cover', 'c2s_a', 'c2s_b', 'c8k_pY', 'c8k_mY')
# print orientation (direction that points DOWN onto the bed, robot frame) for the support check
PRINT_DOWN = dict(cup=(-1, 0, 0), sb_pY=(0, 0, 1), sb_mY=(0, 0, 1), spider=(0, 0, 1), lr_pY=(0, 0, 1), lr_mY=(0, 0, 1), ae_cover=(0, 0, -1),
                  c2s_a=(0, 0, -1), c2s_b=(0, 0, -1), c8k_pY=(0, 1, 0), c8k_mY=(0, -1, 0))

if __name__ == '__main__':
    import time; t = time.time()
    for k, f in (('sb_pY', sb_pY), ('sb_mY', sb_mY), ('ae_cover', lambda: ae_parts()[0]['ae_cover'])):
        q = sh(f()); b = q.BoundingBox()
        print(k, 'valid', q.isValid(), 'solids', len(q.Solids()), 'vol cm3', round(q.Volume() / 1e3, 2), 'bbox x %.1f %.1f y %.1f %.1f z %.1f %.1f' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))
    for k, v in s2_parts().items():
        q = sh(v); b = q.BoundingBox(); print(k, 'valid', q.isValid(), 'solids', len(q.Solids()), 'bbox x %.1f %.1f y %.1f %.1f z %.1f %.1f' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))
    print('lead length', round(s2_lead()[1], 1))
    print(round(time.time() - t, 1), 's')
