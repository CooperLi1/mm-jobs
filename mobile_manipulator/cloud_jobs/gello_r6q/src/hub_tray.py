"""GELLO pair: printed tray for hub board r2c.2 + the two Nunchuk breakouts (Adafruit #4836), on the base's 2020 cross bar
between the arms (rev6n add-on, SCOPE 21.10). PLA Matte Charcoal (black, user 12-18) on the P1P, floor down, no supports.

World frame = pair.py's: cross bar along y at x -170..-150 (r6p; was -125..-105), its top at z = Z_MOUNT = -14. The arms are at y +-238.

Hub board (KiCad, component side up, upper-left origin, +y_k down; STEP: y_s = -y_k):
- 60 x 45 x 1.6. Four 3.2 holes at (4,4) (56,4) (4,41) (56,41).
- Laid with its long edge along the bar (world y). The left short edge (x_k 0, J3 arm + J5 Nunchuk) faces the left arm (+y).
- The top edge (antenna) faces forward (+x), and the USB-C bottom edge faces the back (-x, cable off the back of the desk).
- world y = 30 - x_k, world x = XB + 22.5 - y_k, board bottom at z = Z_BB.

Fixing (screws only):
- 4 x M3x8 down through the board into M3 hex nuts.
- Each nut sits in a 5.7 slot in its boss. The slot opens toward the board centre, under the board, so the nut goes in from the
  board side before the board, and the screw then keeps it.
- Bosses are 8.6 mm across (0.2 clear of the wall) up to 1 mm below the board. The top 1 mm is a 6 mm collar, which is the only thing touching the board
  underside. The hub has no bottom parts, and the nearest top part is 6 mm from a hole centre.
- Tray to bar: 2 x M5x12 SHCS + hammer nuts, on the bar centre line under the board. Fit them before the board goes on: head top
  is 5 above the floor, the board underside 8.

Keep-outs (astra_review_hub_r2b.md section Printed tray), checked by keepout_check() below:
- USB-C (bottom edge, x_k 35): plug overmould + 15 mm withdrawal.
- Qwiic J3-J6 (short edges, y_k 12 / 28): 7.2 wide + 15 mm withdrawal.
- Antenna (x_k 10-38, y_k -11..0): no plastic at any height.
- 0.5 mm all round the board.
- The low wall stays 4 mm below the board underside, so every plug body passes over it. The floor and wall stop at the board
  edge across the antenna span.

Nunchuk breakouts (#4836, Adafruit Eagle board):
- 25.4 x 17.8 x 1.6, 2.5 plated holes at (+-10.16, 2.667) and (+-10.16, -10.033).
- The Nunchuk plug goes on the top (y_e +5.2) edge. STEMMA QT ports are at x_e +-10.16 on the short sides.
- Each sits on a tray ear outboard of its arm's Qwiic withdrawal zone, plug edge facing its arm.
- Held by 2 x M2x6 self-tapping screws (diagonal holes) into 4 mm bosses with 1.6 pilots (#m2Tap).
- Its Qwiic cable to the hub's J5 / J6 is the 100 mm one.
- CABLE (12-18 finding): the clone Nunchuk cable is ~0.9-1.2 m. The cable path handle -> J1 base is ~1.2 m, and to the tray
  ~1.45 m, so each Nunchuk needs a ~1.8 m Wii Nunchuk extension cable (bought part) to reach the tray.
"""
import os, math
import cadquery as cq

Z_TOP_BAR = -14.0                 # = leader_arm.Z_MOUNT (bar top)
XB = -160.0                       # board centre world x = the cross bar's centre line (r6p: was -115)
FLOOR = 3.0
BOSS_H = 8.0                      # floor top -> board underside
COLLAR_H, COLLAR_D, BOSS_D = 1.0, 6.0, 8.6      # 8.6: clear of the wall (9.0 was tangent to its inner faces; Onshape union ERROR)
WALL_T, WALL_H, CLR = 2.0, 4.0, 0.5
NUT_AF, NUT_SLOT_Z0, NUT_SLOT_H = 5.65, 3.0, 2.7   # USER 2026-12-18: M3 pocket 5.65 true AF      # nut 2.4 thick; slot 3.0 .. 5.7 above the floor top
Z_FT = Z_TOP_BAR + FLOOR          # floor top -11
Z_BB = Z_FT + BOSS_H              # board underside -3
HOLES_K = [(4, 4), (56, 4), (4, 41), (56, 41)]
M5_Y = (12.0, -12.0)
# Nunchuk breakout
NK_W, NK_H, NK_T = 25.4, 17.8, 1.6
NK_Y0E, NK_Y1E = -12.573, 5.207   # Eagle outline y range
NK_HOLES = [(-10.16, 2.667), (10.16, -10.033)]          # the 2 used (diagonal)
NK_BOSS_H, NK_BOSS_D, NK_PILOT = 4.0, 5.0, 1.6   # #m2Tap
NK_EDGE_Y = 66.0                  # world |y| of the plug edge
EAR_X = 32.0                      # ear width along x

def k2w(xk, yk, z=0.0):
    return (XB + 22.5 - yk, 30.0 - xk, z)

def wbox(x0, x1, y0, y1, z0, z1):
    return cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)).val()

def cyl(d, z0, z1, x, y):
    return cq.Workplane().circle(d / 2).extrude(z1 - z0).translate((x, y, z0)).val()

# board outline in world
BX0, BX1 = XB - 22.5, XB + 22.5   # x: USB edge (back) .. antenna edge (front)
BY0, BY1 = -30.0, 30.0
ANT_Y = sorted((30.0 - 10.0, 30.0 - 38.0))   # antenna keep-out span in world y: -8 .. 20

def nk_frame(side):
    """breakout local (x_e, y_e) -> world. side +1 = left (+y). Plug edge (+y_e) faces outward."""
    s = side
    yc = s * (NK_EDGE_Y - NK_Y1E)            # world y of the breakout's y_e = 0
    return lambda xe, ye, z=0.0: (XB + s * xe, yc + s * ye, z)

def tray():
    # floor: board area + clearance + wall, plus 2 ears for the breakouts
    fx0, fx1 = BX0 - CLR - WALL_T, BX1 + CLR + WALL_T
    fy = BY1 + CLR + WALL_T
    t = wbox(fx0, fx1, -fy, fy, Z_TOP_BAR, Z_FT)
    for s in (1, -1):
        e0, e1 = sorted((s * (fy - 1.0), s * (NK_EDGE_Y - 0.5)))
        t = t.fuse(wbox(XB - EAR_X / 2, XB + EAR_X / 2, e0, e1, Z_TOP_BAR, Z_FT))
        n0, n1 = sorted((s * (NK_EDGE_Y - 8.0), s * (NK_EDGE_Y + 1.0)))    # notch under the tongue: the Nunchuk plug body hangs below it
        t = t.cut(wbox(XB - 8.0, XB + 8.0, n0, n1, Z_TOP_BAR - 1, Z_FT + 1))
    # low wall around the board, open across the antenna span
    outer = wbox(fx0, fx1, -fy, fy, Z_FT - 0.01, Z_FT + WALL_H)
    inner = wbox(BX0 - CLR, BX1 + CLR, BY0 - CLR, BY1 + CLR, Z_FT - 1, Z_FT + WALL_H + 1)
    t = t.fuse(outer.cut(inner))
    ant = wbox(BX1, fx1 + 1, ANT_Y[0] - 0.5, ANT_Y[1] + 0.5, Z_TOP_BAR - 1, Z_BB + 20)      # no plastic past the board edge
    t = t.cut(ant)
    # bosses, nut slots, screw holes
    for xk, yk in HOLES_K:
        x, y, _ = k2w(xk, yk)
        t = t.fuse(cyl(BOSS_D, Z_FT - 0.01, Z_BB - COLLAR_H, x, y)).fuse(cyl(COLLAR_D, Z_BB - COLLAR_H - 0.01, Z_BB, x, y))
        t = t.cut(cyl(3.2, Z_TOP_BAR - 1, Z_BB + 1, x, y))          # Hole sizes VS #m3
        ang = math.atan2(-y, XB - x)                       # toward the board centre
        L = BOSS_D / 2 + 1.0
        slot = (cq.Workplane().polygon(6, NUT_AF / math.cos(math.pi / 6)).extrude(NUT_SLOT_H)
                .union(cq.Workplane().center(L / 2, 0).rect(L, NUT_AF).extrude(NUT_SLOT_H))
                .rotate((0, 0, 0), (0, 0, 1), math.degrees(ang)).translate((x, y, Z_FT + NUT_SLOT_Z0)).val())
        t = t.cut(slot)
    for y in M5_Y:
        t = t.cut(cyl(5.3, Z_TOP_BAR - 1, Z_FT + 1, XB, y))        # #m5
    # breakout bosses (M2 self-tapping pilots)
    for s in (1, -1):
        f = nk_frame(s)
        for xe, ye in NK_HOLES:
            x, y, _ = f(xe, ye)
            t = t.fuse(cyl(NK_BOSS_D, Z_FT - 0.01, Z_FT + NK_BOSS_H, x, y)).cut(cyl(NK_PILOT, Z_FT - 2.0, Z_FT + NK_BOSS_H + 1, x, y))
    return cq.Workplane().add(t).clean().val()

def hub_board():
    """hub_r2.step placed in the world (STEP: board bottom z 0, x_s = x_k, y_s = -y_k)."""
    here = os.path.dirname(os.path.abspath(__file__))
    s = cq.importers.importStep(os.path.join(here, '..', 'pcb', 'hub_r2', 'hub_r2.step')).val()
    # rotate -90 about z: (x_s, y_s) -> (y_s, -x_s); then translate so x_w = XB + 22.5 + y_s, y_w = 30 - x_s
    s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), -90)
    return s.translate(cq.Vector(XB + 22.5, 30.0, Z_BB))

def nk_board(side):
    f = nk_frame(side)
    x0, y0, _ = f(-NK_W / 2, NK_Y0E); x1, y1, _ = f(NK_W / 2, NK_Y1E)
    z0 = Z_FT + NK_BOSS_H
    b = wbox(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z0, z0 + NK_T)
    pc = wbox(min(x0, x1) + 1, max(x0, x1) - 1, min(y0, y1) + 1, max(y0, y1) - 6, z0 + NK_T, z0 + 5.0) if side > 0 else \
         wbox(min(x0, x1) + 1, max(x0, x1) - 1, min(y0, y1) + 6, max(y0, y1) - 1, z0 + NK_T, z0 + 5.0)   # parts / STEMMA QT envelope, tongue left bare
    return b.fuse(pc)

def hardware():
    hw = {}
    for i, (xk, yk) in enumerate(HOLES_K):
        x, y, _ = k2w(xk, yk)
        hw['m3x8_%d' % i] = cyl(5.5, Z_BB + 1.6, Z_BB + 1.6 + 3.0, x, y).fuse(cyl(2.9, Z_BB + 1.6 - 8.0, Z_BB + 1.6, x, y))
        ang = math.atan2(-y, XB - x)
        hw['m3nut_%d' % i] = (cq.Workplane().polygon(6, 5.5 / math.cos(math.pi / 6)).extrude(2.4).faces('>Z').workplane()
                              .hole(3.0).rotate((0, 0, 0), (0, 0, 1), math.degrees(ang)).translate((x, y, Z_FT + NUT_SLOT_Z0 + 0.15)).val())
    for i, y in enumerate(M5_Y):
        hw['m5x12_%d' % i] = cyl(8.5, Z_FT, Z_FT + 5.0, XB, y).fuse(cyl(4.9, Z_FT - 12.0, Z_FT, XB, y))
    for s in (1, -1):
        f = nk_frame(s)
        for j, (xe, ye) in enumerate(NK_HOLES):
            x, y, _ = f(xe, ye); zt = Z_FT + NK_BOSS_H + NK_T
            hw['m2x6_%s%d' % ('L' if s > 0 else 'R', j)] = cyl(3.8, zt, zt + 1.6, x, y).fuse(cyl(1.7, zt - 6.0, zt, x, y))
    return hw

def keepouts():
    """boxes where no tray plastic or tray hardware may be (and no arm part, checked in pair.py)."""
    k = {}
    zc0, zc1 = Z_BB - 1.0, Z_BB + 1.6 + 7.0          # plug / fingers band at the connector edges
    k['usb'] = wbox(BX0 - 18.0, BX0 + 0.5, 30.0 - 35.0 - 6.5, 30.0 - 35.0 + 6.5, Z_BB - 1.5, Z_BB + 1.6 + 6.5)     # overmould 13 wide, 15 + 3 out
    for nm, yk in (('J3J4', 12.0), ('J5J6', 28.0)):
        xw = XB + 22.5 - yk
        for s, side in ((1, 'L'), (-1, 'R')):
            y0, y1 = sorted((s * (BY1 - 1.0), s * (BY1 + 15.0)))
            k['qwiic_%s_%s' % (nm, side)] = wbox(xw - 3.6, xw + 3.6, y0, y1, zc0, zc1)
    k['antenna'] = wbox(BX1, BX1 + 11.0, ANT_Y[0], ANT_Y[1], Z_TOP_BAR - 5.0, Z_BB + 30.0)
    return k

def parts():
    p = {'hub_tray': tray(), 'hub_board': hub_board(), 'nk_breakout_L': nk_board(1), 'nk_breakout_R': nk_board(-1)}
    for k, v in hardware().items(): p['hubhw_' + k] = v
    return p

def _cv(a, b):
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
    from OCP.GProp import GProp_GProps
    from OCP.BRepGProp import BRepGProp
    c = BRepAlgoAPI_Common(a.wrapped, b.wrapped); c.Build(); g = GProp_GProps(); BRepGProp.VolumeProperties_s(c.Shape(), g); return g.Mass()

def keepout_check(p):
    """tray + its hardware vs the keep-outs; boards vs tray; underside contact only at the 4 collars. Returns a list of problems."""
    bad = []
    solid_keys = [k for k in p if k != 'hub_board' and not k.startswith('nk_breakout')]
    for kn, kb in keepouts().items():
        for k in solid_keys:
            v = _cv(p[k], kb)
            if v > 0.05: bad.append(('keepout', kn, k, round(v, 2)))
    for a in ('hub_board', 'nk_breakout_L', 'nk_breakout_R'):
        v = _cv(p[a], p['hub_tray'])
        if v > 0.05: bad.append(('board_vs_tray', a, round(v, 2)))
        for k in p:
            if k.startswith('hubhw_') and not k.startswith(('hubhw_m3x8', 'hubhw_m2x6')):
                v = _cv(p[a], p[k])
                if v > 0.05: bad.append(('board_vs_hw', a, k, round(v, 2)))
    for k in p:
        if k.startswith('hubhw_m5'):
            v = _cv(p[k], p['hub_tray'])
            if v > 0.05: bad.append(('m5_vs_tray', k, round(v, 2)))
    slab = wbox(BX0 - 1, BX1 + 1, BY0 - 1, BY1 + 1, Z_BB - 0.2, Z_BB)
    v = _cv(p['hub_tray'], slab); ring = 4 * math.pi * ((COLLAR_D / 2) ** 2 - 1.6 ** 2) * 0.2
    if abs(v - ring) > 0.05: bad.append(('underside_contact', round(v, 2), round(ring, 2)))
    bb = p['hub_tray'].BoundingBox()
    if bb.zmin < Z_TOP_BAR - 0.01: bad.append(('tray_below_bar_top', bb.zmin))
    return bad

if __name__ == '__main__':
    import json
    p = parts()
    t = p['hub_tray']
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
    os.makedirs(os.path.join(out, 'parts'), exist_ok=True)
    cq.exporters.export(cq.Workplane().add(t), os.path.join(out, 'parts', 'hub_tray.step'))
    bb = t.BoundingBox(); hb = p['hub_board'].BoundingBox()
    rep = dict(valid=t.isValid(), solids=len(t.Solids()), volume=round(t.Volume(), 1),
               bbox=[round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)],
               hub_board_bbox=[round(v, 2) for v in (hb.xmin, hb.xmax, hb.ymin, hb.ymax, hb.zmin, hb.zmax)],
               keepout_problems=keepout_check(p))
    print(json.dumps(rep, indent=1))
    json.dump(rep, open(os.path.join(out, 'hub_tray.json'), 'w'), indent=1)
