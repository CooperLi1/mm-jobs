"""Carriage sleeve v2 (CadQuery). Carriage coordinates (z = dz from the crossbar top). Outer form after layout_g2 variant C "Moving sleeve":
a slim TALL collar hugging the grey column on all four sides, the volume up front: a rounded bar sleeve out to the turrets with seal rings,
a printed hull underneath in 3 variants (A curved, B slanted, C flush keel). Acrylic sheets stay as the hidden structure (T tops).
    <cqw venv>/bin/python sleeve2.py [A|B|C]   -> out/sleeve2_<v>.step, out/parts2_<v>.json"""
import os, sys, json, math
import cadquery as cq
import g2 as G

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
def cyl(x, y, r, z0, z1):
    return cq.Workplane('XY').workplane(offset=z0).center(x, y).circle(r).extrude(z1 - z0)
def near(x, y, d=3.0):
    return cq.selectors.BoxSelector((x - d, y - d, -1e4), (x + d, y + d, 1e4))
def mirror(w): return w.mirror('XZ')
def try_fillet(w, sel, r):
    try:
        out = w.edges(sel).fillet(r)
        return out if out.val().isValid() else w
    except Exception:
        return w

# ---------------------------------------------------------------- plan solids
def front_plan(z0, z1, d=0.0):
    """chin (x 112..205, |y| <= 150) + wings (x 200..390, |y| <= 322), inset d, with rounded plan corners."""
    hc = G.CU['hy']
    w = box(G.COLLAR_X1 + 0.5, G.X_WING + 5, -(hc - d), hc - d, z0, z1).union(box(G.X_WING + d, G.X_FRONT - d, -(G.HY_END - d), G.HY_END - d, z0, z1))
    for s in (1, -1):
        w = try_fillet(w, near(G.X_FRONT - d, s * (G.HY_END - d)), G.R_FRONT - d)
        w = try_fillet(w, near(G.X_WING + d, s * (G.HY_END - d)), G.R_END - d)
        w = try_fillet(w, near(G.X_WING + d, s * (hc - d)), G.R_CONC + d)
    return w
def rrect(x0, x1, hy, r, z0, z1):
    w = box(x0, x1, -hy, hy, z0, z1)
    for s_ in (1, -1): w = try_fillet(w, near(x0, s_ * hy), r)
    return w

def collar_body(dive=True):
    """the whole collar ring (before the split): upper band (dz -62..+20.5, outer x -120 / |y| 159 / R48, R8 top roll; inner at the sides 155 = outside
    the aluminium spine, at the rear 3 mm off the wrap) over a slim skirt (dz -216..-62, 4 mm wall, 3 mm off the wrap: x -115 / |y| 154 / R43)."""
    zb = G.ZC_BOT if dive else G.Z_BELT
    upper = rrect(G.CU['x0'], G.COLLAR_X1, G.CU['hy'], G.CU['r'], G.Z_BELT, G.ZT)
    upper = try_fillet(upper, cq.selectors.BoxSelector((-300, -300, G.ZT - 0.1), (G.COLLAR_X1 - 1, 300, G.ZT + 0.1)), 8.0)
    upper = try_fillet(upper, cq.selectors.BoxSelector((-300, -300, G.Z_BELT - 0.1), (G.COLLAR_X1 - 1, 300, G.Z_BELT + 0.1)), 4.0)
    upper = upper.cut(rrect(G.CI['x0'], G.COLLAR_X1 + 50, G.CUI_HY, G.CI['r'] + 5, G.Z_BELT - 1, G.ZT - 3))
    upper = upper.cut(rrect(G.CI['x0'], G.COL['x1'] + 3.0, G.CI['hy'], G.CI['r'], G.ZT - 4, G.ZT + 1))      # top: column hole (3 mm off the wrap)
    skirt = rrect(G.CO['x0'], G.COLLAR_X1, G.CO['hy'], G.CO['r'], zb, G.Z_BELT + 1).cut(rrect(G.CI['x0'], G.COLLAR_X1 + 50, G.CI['hy'], G.CI['r'], zb - 1, G.Z_BELT + 2))
    skirt = try_fillet(skirt, cq.selectors.BoxSelector((-300, -300, zb - 0.1), (89, 300, zb + 0.1)), 1.8)
    w = upper.union(skirt)
    w = w.cut(box(90.0, G.COLLAR_X1 + 1, -200, 200, zb - 1, G.ZSEAM))          # in front of x 90 the hull takes over below the seam
    w = try_fillet(w, cq.selectors.BoxSelector((G.COL['x1'] + 2.5, -150, G.ZT - 0.1), (G.COL['x1'] + 3.5, 150, G.ZT + 0.1)), 1.4)   # chin-strip edge
    return w

def collar_side(dive=True):
    """+y side half (x -60..112): side wall + chin-top strip; held by 1 screw into the SB tab (front) + 2 horizontal into the spine."""
    w = collar_body(dive).intersect(box(G.X_REAR_SPLIT, 300, 0, 300, -400, 100))
    for x, y in G.SCREWS['collar']: w = w.cut(cyl(x, y, 2.9, G.ZT - 5, G.ZT + 1))
    for x, z in G.SCREWS['collar_spine']: w = w.cut(cq.Workplane('XZ', origin=(0, 170, 0)).center(x, z).circle(2.9).extrude(20))
    return w

def collar_rear(dive=True):
    """rear piece (x < -60, both rear corners): slides off rearward (wrap service); 2 horizontal screws through its side tabs into the spine ends."""
    w = collar_body(dive).intersect(box(-300, G.X_REAR_SPLIT, -300, 300, -400, 100))
    for s_ in (1, -1):
        for x, z in G.SCREWS['rear_piece']: w = w.cut(cq.Workplane('XZ', origin=(0, s_ * 152 + 20, 0)).center(x, z).circle(2.9).extrude(40))
    return w

def band_half():
    """front band (white foam TPU), y >= 0 half: perimeter wall 3 mm, rolled top bead (10 wide, R8 outer), ledge under the T edges.
    End walls (|y| 319..322) carry no bead/ledge (the J1 bracket comes to 318)."""
    outer = front_plan(G.ZSEAM, G.ZT)
    outer = try_fillet(outer, cq.selectors.BoxSelector((G.COLLAR_X1 + 5, -400, G.ZT - 0.1), (500, 400, G.ZT + 0.1)), G.RB)
    w = outer.cut(front_plan(G.ZSEAM - 1, 14.5, d=3.0)).cut(front_plan(17.5, G.ZT + 1, d=G.BEAD)).cut(front_plan(14.4, 17.6, d=16.0))
    w = w.cut(box(G.X_WING + G.BEAD - 6, G.X_FRONT - G.BEAD + 6, -(G.HY_END - 3), G.HY_END - 3, 10.0, G.ZT + 1))   # end walls: no bead / ledge
    w = w.cut(box(G.COLLAR_X1 - 2, G.COLLAR_X1 + 3, -147, 147, -100, 100))                                       # open towards the collar
    g = G.GROOVE + 0.3
    w = w.cut(box(G.X_WING + G.BEAD - g, G.X_FRONT - G.BEAD + g, -(G.HY_END - 5.7), G.HY_END - 5.7, G.ZT - 3.3, G.ZT + 0.01))   # groove: T + caps
    w = w.cut(box(G.COLLAR_X1, G.X_WING + G.BEAD + 1, -(140 + g), 140 + g, G.ZT - 3.3, G.ZT + 0.01))
    w = w.cut(box(226.0, 372.0, G.HY_END - 4.0, G.HY_END + 1.0, 7.0, G.ZT + 1.0))      # end-wall notch round the J1-bracket edge (3 mm clear); cap tab closes its top
    w = try_fillet(w, cq.selectors.BoxSelector((G.COLLAR_X1 + 2, -400, G.ZSEAM - 0.1), (500, 400, G.ZSEAM + 0.1)), 1.4)   # bottom edges soft
    w = try_fillet(w, cq.selectors.BoxSelector((225.0, G.HY_END - 4.5, 6.5), (373.0, G.HY_END + 0.5, 7.5)), 1.4)          # notch sill
    return w.intersect(box(0, 500, 0, 400, -400, 100))

R_TC = 87.0   # cap opening radius about J1: arm 7.1d skirt SKT d168 + 2 x 3 (gaps audit F01)
def T_inner():
    """bar-deck top between the arms (white 3 mm acrylic, edges hidden), ONE piece; drops in from above between the turrets (stereo module off)."""
    g = G.GROOVE
    w = box(G.COLLAR_X1, G.X_WING + G.BEAD, -140 - g, 140 + g, G.ZT - 3, G.ZT).union(box(G.X_WING + G.BEAD - g, G.X_FRONT - G.BEAD + g, -140, 140, G.ZT - 3, G.ZT))
    for s_ in (1, -1): w = w.cut(cyl(G.J1X, s_ * G.J1Y, R_TC, 0, 40))
    w = w.cut(box(G.MAST['x'][0] - 3, G.MAST['x'][1] + 3, -20, 20, 0, 40))                              # mast hole (module off: blank plug)
    for x, y in G.SCREWS['T']:
        for s_ in (1, -1): w = w.cut(cyl(x, s_ * y, 2.9, 0, 40))
    return w

def TC_quads():
    """wing caps + turret seal ring (white printed, +y side), split at x = J1: rear half slides FORWARD, front half slides REARWARD, under the turret."""
    g = G.GROOVE
    reg = box(G.X_WING + G.BEAD - g, G.X_FRONT - G.BEAD + g, 140.0, G.HY_END - 6, G.ZT - 3, G.ZT).cut(box(0, G.X_WING + G.BEAD, 0, 143.3, 0, 40))   # clear the deck's chin corner
    reg = reg.union(box(226.3, 371.7, G.HY_END - 6, G.HY_END - 1.0, G.ZT - 3, G.ZT))          # tab closing the band end-wall notch
    reg = try_fillet(reg, cq.selectors.BoxSelector((225.0, G.HY_END - 1.5, G.ZT - 0.1), (373.0, G.HY_END - 0.5, G.ZT + 0.1)), 1.4)
    reg = reg.cut(cyl(G.J1X, G.J1Y, R_TC, 0, 40))
    reg = try_fillet(reg, cq.selectors.BoxSelector((G.J1X - R_TC - 1, G.J1Y - R_TC - 1, G.ZT - 0.1), (G.J1X + R_TC + 1, G.J1Y + R_TC + 1, G.ZT + 0.1)), 1.5)
    js = G.G1.JS
    rear = reg.intersect(box(0, G.J1X, 0, 400, 0, 40)).cut(box(js['x'][0] - 3, G.J1X + 1, js['y'][0] - 3, js['y'][1] + 3, 0, 40))
    rear = rear.cut(box(211.0, 225.0, 172.0, 232.0, 0, 40).edges('|Z').fillet(6))                    # arm-wire gland (TPU cross-slit flap)
    rear = rear.cut(cyl(G.SCREWS['TC'][0][0], G.SCREWS['TC'][0][1], 2.3, 0, 40))
    front = reg.intersect(box(G.J1X, 500, 0, 400, 0, 40))
    front = front.cut(cyl(G.SCREWS['TC'][1][0], G.SCREWS['TC'][1][1], 2.3, 0, 40))
    return rear, front

def MF():
    """mast fairing (white PETG): closes the deck slot in front of the mast and boots the mast foot; slides rearward, 1 screw into the mast (tapped)."""
    m = G.MAST
    w = box(m['x'][0] - 3, G.X_FRONT - G.BEAD, -20, 20, G.ZT - 3, G.ZT).union(box(m['x'][0] - 3, m['x'][1] + 6, -m['hy'] - 4, m['hy'] + 4, G.ZT - 3, G.ZT + 14))
    w = w.cut(box(m['x'][0] - 0.5, m['x'][1] + 0.5, -m['hy'] - 0.5, m['hy'] + 0.5, 0, 60)).cut(box(m['x'][0] - 10, m['x'][0], -m['hy'] - 0.5, m['hy'] + 0.5, 0, 60))
    w = try_fillet(w, cq.selectors.BoxSelector((m['x'][1] + 5, -30, G.ZT + 13.9), (m['x'][1] + 7, 30, G.ZT + 14.1)), 4.0)
    return w

def keel_hy(x, v):
    return G.KEEL_HY

def keel_section(x, v, inner=False):
    """half section (y >= 0) from the wing seam outward-down to the centre line; the same point count for every x (ruled loft).
    Concave cove centred on the deck well edge at the bottom stop (radius 175 - hy >= 25), keel side, rounded bottom."""
    t = 3.0 if inner else 0.0
    hy = keel_hy(x, v) - t
    kd = G.keel_depth(x, v) + t
    cy, cz = G.DECK_CORNER; r = cy - hy                       # >= 25 + t
    pts = [(G.CU['hy'], G.ZSEAM + (6.0 if inner else 0.0))]
    for a in (90, 120, 150, 180):
        pts.append((cy + r * math.cos(math.radians(a)), min(cz + r * math.sin(math.radians(a)), G.ZW - (2.0 if inner else 0.0))))
    rb = 22.0 - t                                         # 45 deg chamfer; flat keel floor under the flanges / gussets (|y| <= 132)
    zc = min(kd + rb, cz - 4.0)
    pts.append((hy, zc))
    if v.startswith('B'):      # chamfer 45 deg with soft ends (R ~10)
        dz_ = zc - kd
        pts += [(hy - 0.08 * dz_, zc - 0.25 * dz_), (hy - 0.35 * dz_, zc - 0.62 * dz_), (hy - 0.72 * dz_, zc - 0.93 * dz_), (hy - dz_, kd)]
    else:
        for a in (22.5, 45, 67.5, 90):
            pts.append((hy - rb + rb * math.cos(math.radians(a)), zc - (zc - kd) * math.sin(math.radians(a))))
    pts.append((hy - rb - 1, kd))
    pts.append((0.0, kd))
    return pts

def keel(v):
    xs = [90.0, 183.0, 235.0, 390.0]                      # stations at the slant break lines only: exact planes, no faceting
    def loft(inner):
        ws = []
        for x in xs:
            h = keel_section(x if not inner else min(max(x, 93.0), 387.0), v, inner)
            full = h + [(-y, z) for (y, z) in reversed(h[:-1])]
            # unify point count: sections differ only in values (same topology per variant)
            ws.append(cq.Wire.makePolygon([cq.Vector((x if not inner else min(max(x, 93.0), 387.0)), y, z) for y, z in full], close=True))
        return cq.Solid.makeLoft(ws, ruled=True)
    outer = cq.Workplane().add(loft(False))
    inner = cq.Workplane().add(loft(True))
    outer = try_fillet(outer, cq.selectors.BoxSelector((182.0, -200, -260), (184.0, 200, -100)), 20.0)      # soft break at the slant start
    outer = try_fillet(outer, cq.selectors.BoxSelector((234.0, -200, -150), (236.0, 200, -100)), 15.0)      # and at its end
    outer = try_fillet(outer, cq.selectors.BoxSelector((389.0, -200, -150), (391.0, 200, -100)), 5.0)       # front face bottom / chamfer edges
    w = outer.cut(inner)
    for s in (1, -1):
        a0, a1 = sorted((s * 113.5, s * 131.0))
        w = w.cut(box(85.0, 96.0, a0, a1, G.L.WEB_BOT - 1.5, G.ZSEAM + 1))                            # flange slots in the rear wall, closed under the flange (floor stays)
    for x, z in G.SCREWS['keel']:
        w = w.cut(cq.Workplane('XZ', origin=(0, 200, 0)).center(x, z).circle(2.9).extrude(400))
    for bx in (279.0, 319.0):                                   # closed blister pockets over the bar M8 heads (no open holes from below)
        for by in (151.2, 178.7):
            for s_ in (1, -1):
                w = w.union(cyl(bx, s_ * by, 11.5, -68.9, G.ZSEAM).intersect(box(0, 500, -(G.CU['hy'] + 20), G.CU['hy'] + 20, -100, 0)).cut(cyl(bx, s_ * by, 9.0, -66.9, -40.0)))
    return w

def hull(v):
    """underside (white PETG): keel (variant) + wing slab; split into keel (|y| <= 140) and two wings."""
    wing = front_plan(G.ZW, G.ZSEAM).cut(box(0, G.X_WING - 1, -400, 400, -400, 100))
    wing = wing.cut(box(0, 500, -(G.CU['hy'] + 0.01), G.CU['hy'] + 0.01, -400, 100))                                         # the keel (with its cove) owns |y| < 176
    wing = try_fillet(wing, cq.selectors.BoxSelector((G.X_WING, -400, G.ZW - 0.1), (500, 400, G.ZW + 0.1)), 4.9)
    for bx in (279.0, 319.0):                                   # closed blister pockets over the bar M8 heads
        for by in (151.2, 178.7):
            for s in (1, -1):
                wing = wing.union(cyl(bx, s * by, 11.5, -68.9, G.ZW + 0.5)).cut(cyl(bx, s * by, 9.0, -66.9, G.ZSEAM + 1))
    for x, y in G.SCREWS['wing']:
        for s in (1, -1): wing = wing.cut(cyl(x, s * y, 2.9, G.ZW - 1, G.ZSEAM + 1))
    for xr in (214.0, 248.0, 350.0, 376.0):                     # 3 x 13 stiffening ribs under the bar ends, outboard of the seat plates
        for s in (1, -1):
            a0, a1 = sorted((s * 199.0, s * (G.HY_END - 4)))
            wing = wing.union(box(xr - 1.5, xr + 1.5, a0, a1, G.ZSEAM - 0.5, -43.0))
    k = keel(v)
    wl = wing.intersect(box(0, 500, 0, 400, -400, 100)).cut(k)
    return k, wl, mirror(wl)

def SB_half():
    """sleeve bracket + collar spine (5052 .190, laser + 3 bends, fitted once): leg on the gusset outer face, top tab (T / collar screws), jog in front of
    the wrap lips (x 92..97, clear of the upper-roller keep-out x 60..84), spine along the collar side (|y| 150..154.83, x -60..97, dz -60..+12.67)."""
    y0 = G.G1.GUS['y'][1]
    leg = box(97.0, 170.0, y0, y0 + 4.83, -70.0, 12.67)
    tab = box(97.0, 220.0, y0, y0 + 18.0, 12.67, 17.5)
    jog = box(92.17, 97.0, y0, 154.83, -60.0, 12.67)
    spine = box(G.X_REAR_SPLIT - 18.0, 97.0, 150.0, 154.83, -60.0, 12.67)
    w = leg.union(tab).union(jog).union(spine)
    for bx, bz in [(101.75, -35.0), (156.75, -35.0)]:                   # M8 gusset-bolt heads pass through
        w = w.cut(cq.Workplane('XZ', origin=(0, 140, 0)).center(bx, bz).circle(8.0).extrude(20))
    for x, z in G.SCREWS['SB_once']:
        w = w.cut(cq.Workplane('XZ', origin=(0, 140, 0)).center(x, z).circle(2.9).extrude(20))
    for x, z in G.SCREWS['collar_spine'] + G.SCREWS['rear_piece']:
        w = w.cut(cq.Workplane('XZ', origin=(0, 160, 0)).center(x, z).circle(2.1).extrude(20))
    for x, y in G.SCREWS['collar'] + G.SCREWS['T']: w = w.cut(cyl(x, y, 2.1, 0, 30))   # M5 tap drill
    return w

def FB_half():
    """front deck bracket (5052 .190, SCS laser + 2 bends, fitted once): foot on the seat tab top (dz -40, x 345..382, |y| 136..158) with 2 M5 into
    SCS-tapped holes in the seat tab, riser at |y| 136..140.83 up to +12.67, tab under the deck front edge (|y| 136..154, dz +12.67..+17.5)."""
    foot = box(345.0, 382.0, 136.0, 158.0, -40.0, -35.17)
    riser = box(360.0, 382.0, 136.0, 140.83, -35.17, 12.67)
    tab = box(360.0, 382.0, 136.0, 154.0, 12.67, 17.5)
    w = foot.union(riser).union(tab)
    for x, y in G.SCREWS['FB_once']: w = w.cut(cyl(x, y, 2.9, -45, -30))
    return w.cut(cyl(372.0, 145.0, 2.1, 0, 30))

def camera_kit():
    """bridge (5052 .190 U + relay shelf), mast (5052 .190 channel), stereo board (Waveshare AR0144 66 x 30) on a 40 deg head plate."""
    b = G.BRIDGE; m = G.MAST
    br = box(b['x'][0], b['x'][1], -121.0, 121.0, *b['web_z'])
    for s in (1, -1):
        y0, y1 = sorted((s * b['y_in'], s * 121.0)); br = br.union(box(b['x'][0], b['x'][1], y0, y1, *b['fl_z']))
    ma = box(m['x'][0], m['x'][0] + m['t'], -m['hy'], m['hy'], m['z'][0], m['z'][1])
    for s in (1, -1):
        y0, y1 = sorted((s * (m['hy'] - m['t']), s * m['hy'])); ma = ma.union(box(m['x'][0], m['x'][1], y0, y1, m['z'][0], m['z'][1]))
    c = G.CAM; cx, cy, cz = c['c']; t = c['tilt']
    head = box(cx - c['depth'] - 4.83, cx - c['depth'], -36.0, 36.0, cz - 22, cz + 22).rotate((cx, 0, cz), (cx, 1, cz), t)
    cam = box(cx - c['depth'], cx, -c['board'][0] / 2, c['board'][0] / 2, cz - c['board'][1] / 2, cz + c['board'][1] / 2)
    for yl in (-c['base'] / 2, c['base'] / 2):
        cam = cam.union(cq.Workplane('YZ', origin=(cx, 0, 0)).center(yl, cz).circle(5.0).extrude(3.0))
    cam = cam.rotate((cx, 0, cz), (cx, 1, cz), t)
    link = box(m['x'][0], cx - 10, -m['hy'], m['hy'], m['z'][1] - 4.83, m['z'][1])          # mast top flange to the head plate
    boot = box(m['x'][0] - 3, m['x'][1] + 6, -m['hy'] - 4, m['hy'] + 4, G.ZT, G.ZT + 14).cut(box(m['x'][0] - 0.3, m['x'][1] + 0.3, -m['hy'] - 0.3, m['hy'] + 0.3, 0, 60))
    boot = try_fillet(boot, cq.selectors.BoxSelector((-1e3, -1e3, G.ZT + 13.9), (1e3, 1e3, G.ZT + 14.1)), 3.0)
    return dict(bridge=br, mast=ma.union(link).union(head).union(boot), camera=cam)

def blank_plug():
    """white printed blank plug, FLUSH with the deck when the optional stereo module is off: a 3 mm cap filling the mast hole (0.3 gap) on a
    hollow stem down to the bridge web; 2 M5 thumb screws (recessed heads) into the SCS-tapped bridge web."""
    m = G.MAST; x0, x1, hy = m['x'][0] - 2.7, m['x'][1] + 2.7, 19.7
    cap = box(x0, x1, -hy, hy, G.ZT - 3, G.ZT)
    stem = box(x0 + 3, x1 - 3, -hy + 3, hy - 3, G.BRIDGE['web_z'][1], G.ZT - 3).cut(box(x0 + 5, x1 - 5, -hy + 5, hy - 5, G.BRIDGE['web_z'][1] - 1, G.ZT - 5))
    w = cap.union(stem)
    for yy in (-12.0, 12.0): w = w.cut(cyl(243.0, yy, 2.9, -30, 30)).cut(cyl(243.0, yy, 5.5, G.ZT - 1.5, G.ZT + 1))
    return try_fillet(w, cq.selectors.BoxSelector((x0 - 1, -hy - 1, G.ZT - 0.1), (x1 + 1, hy + 1, G.ZT + 0.1)), 0.8)

def cam_frustum():
    c = G.CAM; cx, cy, cz = c['c']; t = math.radians(c['tilt'])
    ax = cq.Vector(math.cos(t), 0, -math.sin(t)); up = cq.Vector(math.sin(t), 0, math.cos(t)); yv = cq.Vector(0, 1, 0)
    o = cq.Vector(cx + 3.0 * math.cos(t), 0, cz - 3.0 * math.sin(t))
    th, tv = math.tan(math.radians(c['fov'][0] / 2)), math.tan(math.radians(c['fov'][1] / 2))
    def ring(d, e):
        return cq.Wire.makePolygon([o + ax * d + yv * (sh * (th * d + c['base'] / 2 + e)) + up * (sv * (tv * d + 4 + e)) for sh, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))], close=True)
    return cq.Workplane().add(cq.Solid.makeLoft([ring(0.0, 0.0), ring(c['reach'], 0.0)]))

RHO = dict(TPU=0.70, PETG=0.75, acrylic=1.19, Al=2.68)
def parts(v='B', dive=True, stereo=True):
    ch = collar_side(); cr = collar_rear(); bh = band_half(); ti = T_inner(); tr, tf = TC_quads(); sb = SB_half()
    kc, wl, wr = hull(v)
    P = [('CL collar side L', 'tpu', 'PETG', ch, (0, 90, 0)), ('CR collar side R', 'tpu', 'PETG', mirror(ch), (0, -90, 0)),
         ('CB collar rear piece', 'tpu', 'PETG', cr, (-160, 0, 0)),
         ('BL band L', 'tpu', 'TPU', bh, (0, 160, 0)), ('BR band R', 'tpu', 'TPU', mirror(bh), (0, -160, 0)),
         ('TI top inner (WHITE acrylic, SendCutSend White 2447)', 'sheet', 'acrylic', ti, (0, 0, 160))] + ([] if stereo else [('PL blank plug', 'tpu', 'PETG', blank_plug(), (0, 0, 120))]) + [
         ('KL hull keel L ' + v, 'pod', 'PETG', kc.intersect(box(0, 500, 0, 400, -400, 100)), (0, 30, -220)),
         ('KR hull keel R ' + v, 'pod', 'PETG', kc.intersect(box(0, 500, -400, 0, -400, 100)), (0, -30, -220)), ('WL hull wing L', 'pod', 'PETG', wl, (0, 120, -160)), ('WR hull wing R', 'pod', 'PETG', wr, (0, -120, -160))]
    for side, tag in ((1, 'L'), (-1, 'R')):
        a_, b_ = (tr, tf) if side > 0 else (mirror(tr), mirror(tf))
        P += [(f'TC{tag}r cap rear', 'tpu', 'PETG', a_, (-110, 0, 40)), (f'TC{tag}f cap front', 'tpu', 'PETG', b_, (110, 0, 40))]
    P = [p for p in P if p]
    P += [('SBL sleeve bracket', 'alu', 'Al', sb, (0, 50, 0)), ('SBR sleeve bracket', 'alu', 'Al', mirror(sb), (0, -50, 0)),
          ('FBL front deck bracket', 'alu', 'Al', FB_half(), (0, 50, 0)), ('FBR front deck bracket', 'alu', 'Al', mirror(FB_half()), (0, -50, 0))]
    return P

if __name__ == '__main__':
    v = sys.argv[1] if len(sys.argv) > 1 else 'B'
    asm = cq.Assembly(); info = []
    for name, key, mat, w, ex in parts(v):
        sh = w.val(); bb = sh.BoundingBox(); vol = sh.Volume()
        info.append(dict(name=name, mat=mat, valid=sh.isValid(), mass_kg=round(vol / 1e6 * RHO[mat], 3), bbox=[round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)]))
        asm.add(w, name=name.split()[0]); print(info[-1], flush=True)
    kit = camera_kit()
    for k, w in kit.items(): asm.add(w, name='KIT_' + k)
    asm.save(os.path.join(G.HERE, 'out', f'sleeve2_{v}.step'))
    json.dump(info, open(os.path.join(G.HERE, 'out', f'parts2_{v}.json'), 'w'), indent=1)
