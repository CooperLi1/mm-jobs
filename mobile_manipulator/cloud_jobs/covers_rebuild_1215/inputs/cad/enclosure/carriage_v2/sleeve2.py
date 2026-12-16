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
def prism_xz(pts, y0, y1):
    """polygon in (x, z), extruded along y from y0 to y1."""
    return cq.Workplane('XZ', origin=(0, y1, 0)).polyline(pts).close().extrude(y1 - y0)
def try_fillet(w, sel, r):
    try:
        out = w.edges(sel).fillet(r)
        return out if out.val().isValid() else w
    except Exception:
        return w

BEND_LOG = []
def bend_fillet(w, inner, outer, R, t, tag):
    """real sheet bend on a sharp-box union: outer corner edge R + t, inner corner edge R (SCS inside radius). inner / outer = BoxSelector corners.
    Tries outer-then-inner, then inner-then-outer; logs every attempt in BEND_LOG (a 'FAILED' entry on the final pass = sharp in the source)."""
    def one(w_, lo, hi, r):
        n = len(w_.edges(cq.selectors.BoxSelector(lo, hi)).vals())
        if n == 0: raise ValueError('0 edges')
        out = w_.edges(cq.selectors.BoxSelector(lo, hi)).fillet(r)
        if not out.val().isValid(): raise ValueError('invalid')
        return out, n
    for order in (((outer, R + t), (inner, R)), ((inner, R), (outer, R + t))):
        w_ = w; log = []
        try:
            for (lo, hi), r in order:
                w_, n = one(w_, lo, hi, r); log.append((tag, r, 'ok', n))
            BEND_LOG.extend(log); return w_
        except Exception as e:
            continue
    BEND_LOG.append((tag, R, 'FAILED both orders (sharp in source)', 0)); return w
def xsel_y(p, e=0.05): return ((p[0] - e, -500, p[1] - e), (p[0] + e, 500, p[1] + e))   # edge along y at (x, z)
def vsel(x, y, z0, z1, e=0.05): return ((x - e, y - e, z0 - e), (x + e, y + e, z1 + e))   # vertical edge at (x, y)
def xsel(y, z, x0, x1, e=0.05): return ((x0 - e, y - e, z - e), (x1 + e, y + e, z + e))   # edge along x at (y, z)

# ---------------------------------------------------------------- plan solids
def front_plan(z0, z1, d=0.0, xw=None):
    """chin (x 112..205, |y| <= 150) + wings (x 200..390, |y| <= 322), inset d, with rounded plan corners.
    xw = wing rear face (default G.X_WING 200); 2026-12-06: the OUTER band / hull wing outline uses G.WING_REAR_X 195.5 (seat plate end covered)."""
    hc = G.CU['hy']; xw = G.X_WING if xw is None else xw
    w = box(G.COLLAR_X1, xw + 5, -(hc - d), hc - d, z0, z1).union(box(xw + d, G.X_FRONT - d, -(G.HY_END - d), G.HY_END - d, z0, z1))
    for s in (1, -1):
        w = try_fillet(w, near(G.X_FRONT - d, s * (G.HY_END - d)), G.R_FRONT - d)
        w = try_fillet(w, near(xw + d, s * (G.HY_END - d)), G.R_END - d)
        w = try_fillet(w, near(xw + d, s * (hc - d)), G.R_CONC + d)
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
    upper = try_fillet(upper, cq.selectors.BoxSelector((-300, -300, G.Z_BELT - 0.1), (G.COLLAR_X1 - 1, 300, G.Z_BELT + 0.1)), 4.9)   # 2026-12-01: R4.9 = the 5 mm belt step blended tangent into the skirt (was R4: a ledge)
    upper = upper.cut(rrect(G.CI['x0'], G.COLLAR_X1 + 50, G.CUI_HY, G.CI['r'] + 5, G.Z_BELT + 1.5, G.ZT - 3))
    upper = upper.cut(rrect(G.CI['x0'], G.COLLAR_X1 + 50, G.CI['hy'], G.CI['r'], G.Z_BELT - 1, G.Z_BELT + 2))   # 2026-11-29: 1.5 mm belt LEDGE |y| 150..159 joins the band to the skirt (were 2 loose solids); spine bottom dz -60 sits 0.5 above it
    upper = upper.cut(rrect(G.CI['x0'], G.COL['x1'] + 3.0, G.CI['hy'], G.CI['r'], G.ZT - 4, G.ZT + 1))      # top: column hole (3 mm off the wrap)
    skirt = rrect(G.CO['x0'], G.COLLAR_X1, G.CO['hy'], G.CO['r'], zb, G.Z_BELT + 1).cut(rrect(G.CI['x0'], G.COLLAR_X1 + 50, G.CI['hy'], G.CI['r'], zb - 1, G.Z_BELT + 2))
    skirt = try_fillet(skirt, cq.selectors.BoxSelector((-300, -300, zb - 0.1), (G.KEEL_X0 - 1, 300, zb + 0.1)), 1.8)
    for xr in G.SKIRT_RELIEF['x']:                                           # 2026-12-02 F30: inside relief grooves over the column C1b wrap-tie heads (z 313 row)
        for s_ in (1, -1):
            a0, a1 = sorted((s_ * (G.CI['hy'] - 1.0), s_ * (G.CI['hy'] + G.SKIRT_RELIEF['d'])))
            skirt = skirt.cut(box(xr - G.SKIRT_RELIEF['hw'], xr + G.SKIRT_RELIEF['hw'], a0, a1, zb - 1, G.Z_BELT + 1))
    w = upper.union(skirt)
    w = w.cut(box(G.KEEL_X0, G.COLLAR_X1 + 1, -200, 200, zb - 1, G.ZSEAM))     # in front of x 117 the hull takes over below the seam
    w = try_fillet(w, cq.selectors.BoxSelector((G.COL['x1'] + 2.5, -150, G.ZT - 0.1), (G.COL['x1'] + 3.5, 150, G.ZT + 0.1)), 1.4)   # chin-strip edge
    return w

def collar_side(dive=True):
    """+y side half (x -60..139): side wall + chin-top strip; held by 1 screw into the SB tab (front) + 2 horizontal into the spine."""
    w = collar_body(dive).intersect(box(G.X_REAR_SPLIT, 300, 0, 300, -400, 100))
    for x, y in G.SCREWS['collar']: w = w.cut(cyl(x, y, 2.75, G.ZT - 5, G.ZT + 1))
    for x, z in G.SCREWS['collar_spine']: w = w.cut(cq.Workplane('XZ', origin=(0, 170, 0)).center(x, z).circle(G.M4['clear'] / 2).extrude(20))   # 2026-12-01: M4
    for x in G.SCREWS['collar_hooks']:                                  # 2026-12-01: printed hook ledge under the band top, resting on the spine top edge
        w = w.union(box(x - 8.0, x + 8.0, 150.0, G.CUI_HY + 0.5, 12.67 + 0.2, G.ZT - 2.9))   # ledge over the spine (|y| 150..154.75) only: nothing in the 3 mm wrap gap
    return w

def collar_rear(dive=True):
    """rear piece (x < -60, both rear corners): slides off rearward (wrap service); 2 horizontal screws through its side tabs into the spine ends."""
    w = collar_body(dive).intersect(box(-300, G.X_REAR_SPLIT, -300, 300, -400, 100))
    for s_ in (1, -1):
        for x, z in G.SCREWS['rear_piece']: w = w.cut(cq.Workplane('XZ', origin=(0, s_ * 152 + 20, 0)).center(x, z).circle(G.M4['clear'] / 2).extrude(40))   # 2026-12-01: M4
    return w

def band_half():
    """front band (white foam TPU), y >= 0 half: perimeter wall 3 mm, rolled top bead (10 wide, R8 outer), ledge under the T edges.
    End walls (|y| 319..322) carry no bead/ledge (the J1 bracket comes to 318)."""
    outer = front_plan(G.ZSEAM, G.ZT, xw=G.WING_REAR_X)   # 2026-12-06: rear outer face 195.5 (inner cuts stay at X_WING 200: 7.5 rear wall)
    outer = try_fillet(outer, cq.selectors.BoxSelector((G.COLLAR_X1 + 5, -400, G.ZT - 0.1), (500, 400, G.ZT + 0.1)), G.RB)
    w = outer.cut(front_plan(G.ZSEAM - 1, 14.5, d=3.0)).cut(front_plan(17.5, G.ZT + 1, d=G.BEAD)).cut(front_plan(14.4, 17.6, d=16.0))
    # 2026-12-01 smoothing audit (gap_map): the end-wall 'no bead / ledge' cut is DELETED. Its box (x 204..386, |y| < 319, z > 10) also cut the rear /
    #   front beads back (3 mm see-in slots x 204..207 / 383..386 along the deck edge) and holed the corner walls; it cleared the heavy-arm J1 bracket,
    #   while the light-arm base is inside |y| 290 above z 7. The end walls now carry the bead + ledge like the rest; the ledge is scalloped by the cap
    #   openings (R_TC about J1) so the opening edge is one clean cylinder.
    for s_ in (1, -1): w = w.cut(cyl(G.J1X, s_ * G.J1Y, R_TC, 10.0, G.ZT + 1))
    w = w.cut(box(G.COLLAR_X1 - 2, G.COLLAR_X1 + 3, -147, 147, -100, 100))                                       # open towards the collar
    g = G.GROOVE   # 2026-12-01: was + 0.3 clearance; the TPU band grips the TI / cap edges (zero gap)
    grv = box(G.X_WING + G.BEAD - g, G.X_FRONT - G.BEAD + g, -(G.HY_END - 5.7), G.HY_END - 5.7, G.ZT - 3.3, G.ZT + 0.01).edges('|Z').fillet(CAP_R)   # 2026-12-02: R8 corners (porter: square rebate vs the R8 bead = a V at x 383 / 207, |y| 316.3)
    w = w.cut(grv)   # groove: T + caps
    w = w.cut(box(G.COLLAR_X1, G.X_WING + G.BEAD + 1, -(G.CU['hy'] - G.BEAD + g), G.CU['hy'] - G.BEAD + g, G.ZT - 3.3, G.ZT + 0.01))   # 2026-12-01: chin rebate 3 mm under the bead (|y| 152) like the wings (was 143: a 6 mm trench |y| 143..149 beside the deck)
    # 2026-12-01 smoothing audit: the end-wall notch (x 226..372, z 7..21.5, was a 10 mm see-in slot under the cap tab) is DELETED: it cleared the
    #   heavy-arm 7.1d J1 bracket; the LIGHT arm (arm_b) base reaches |y| 318 only at z 0..7 (JB feet) and nothing past |y| 290 above z 7 (to z 68.6).
    w0 = w
    w = try_fillet(w, cq.selectors.BoxSelector((G.COLLAR_X1 + 2, -400, G.ZSEAM - 0.1), (500, 400, G.ZSEAM + 0.1)), 1.4)   # bottom edges soft (the fillet runs round the whole tangent chain)
    strip = box(G.WING_REAR_X - 0.01, 500, -400, 400, G.ZSEAM - 1, G.ZSEAM + 1.5)   # 2026-12-01: over the wings the bottom 1.5 mm is put back SHARP: the band wall runs straight into the wing's R4.9 roll
    w = w.cut(strip).union(w0.intersect(strip))                              #   (R1.4 + the roll was a V shadow line all round, gap_map STEP); the chin keeps R1.4 (free edge over the keel) 2026-12-01: NOT over the wings: the band wall now runs straight into the wing's R4.9 roll (was R1.4 + the roll = a V shadow line all round)
    w = w.union(box(G.X_FRONT - G.BEAD - 4.0, G.X_FRONT - 3.5, 6.0, 14.0, G.ZT - 3.0, G.ZT))   # MA-15: detent bump (TPU flexes over the TI edge, drops into its notch). 2026-12-01 audit: fills the TI notch exactly, flush (was 0.3 all round + 0.3 low: 2 dark pockets in the deck edge)
    if G.ARM_MODULE['on']:                                                   # 2026-12-02 arm bolt-on module: ledge out under MD + its tongue (module lifts out)
        _ck = G.ARM_MODULE.get('ledge_corner_keep')                        # 2026-12-06: keep the R25 corner roll skin (the MD cut corner broke through it)
        for x0, x1, y0, y1, z0, z1 in G.ARM_MODULE['ledge_cuts']:
            c_ = box(x0, x1, y0, y1, z0, z1)
            if _ck: c_ = c_.cut(cyl(_ck['ax'][0], _ck['ax'][1], 60.0, z0 - 1, z1 + 1).cut(cyl(_ck['ax'][0], _ck['ax'][1], _ck['r'], z0 - 2, z1 + 2)).intersect(box(_ck['ax'][0] - 60, _ck['ax'][0], _ck['ax'][1], _ck['ax'][1] + 60, z0 - 1, z1 + 1)))
            w = w.cut(c_)
    w = w.cut(FB_half())   # 2026-12-02 (DFA S10 review): the band ledge overlapped the FB deck tab by 542 mm3 (since the 12-01 FB gauge change); the ledge now WRAPS the
                           #   tab with zero gap (TPU) on 3 sides -> the band is located + retained in x / y by the screwed FB, held down by the TI / caps over its ledge
    V = G.BAND_VENTS                                                       # 2026-12-04 packaging O7: high exhaust field in the band FRONT wall (x 387..390)
    if V['on']:
        for i in range(V['n']):
            y = V['y0'] + V['pitch'] * i
            for z0, z1 in V['rows']: w = w.cut(box(G.X_FRONT - 4.0, G.X_FRONT + 1.0, y - V['w'] / 2, y + V['w'] / 2, z0, z1))
    if G.SEAT_RELIEF['on']: w = w.cut(seat_relief())                      # 2026-12-04: the lift seat tab / plate end passes through the wing rear wall
    E = G.WRIST_EXIT                                                       # 2026-12-04 wrist cable exit: U notch in the wing rear wall, open to the bottom edge (closed by the wing tongue)
    if E['on']:
        x0, x1 = E['wall_x']; w = w.cut(box(x0 - 1.0, x1 + 1.0, E['y'] - E['rn'], E['y'] + E['rn'], G.ZSEAM - 1.0, E['zc'])).cut(cq.Workplane('YZ', origin=(x0 - 1.0, 0, 0)).center(E['y'], E['zc']).circle(E['rn']).extrude(x1 - x0 + 2.0))
    B = G.SCREWS.get('band')                                               # 2026-12-06 USER (screws everywhere) + main (no proud heads): rear wall U notch d8.4 + U counterbore d10.5 to the boss end
    if B:
        for yb in B['ys']:
            for d_, x0, x1 in ((B['notch'], B['face'] - 1.0, B['face'] + 8.5), (B['cb_d'], B['face'] - 1.0, B['x'][0])):
                n = box(x0, x1, yb - d_ / 2, yb + d_ / 2, G.ZSEAM - 1.0, B['z']).union(cq.Workplane('YZ', origin=(x0, 0, 0)).center(yb, B['z']).circle(d_ / 2).extrude(x1 - x0))
                w = w.cut(n)
    return w.intersect(box(0, 500, 0, 400, -400, 100))

CAP_R = 8.0   # 2026-12-02: cap outer corners / band rebate corners (porter found a V where the square cap met the R8 bead)
R_TC = 70.0   # review 2026-11-29 MA-10, LIGHT arm (cad/arm_b FROZEN): through the caps pass only the fixed JB hat legs (x +-40, |y-J1| 48 -> r 62.5) and the J6248P
              # stator (r 38); the turret yoke rotates above z 68. R70 = 7.5 to the JB corners, and the front cap is ONE piece again (J1X + 70 = 369 < 383). Was R87 (arm 7.1d skirt).
def mast_opening(z0=0.0, z1=40.0, tongue=None):
    """2026-12-04 (user: MB cannot be assembled): the TI deck opening round the stereo mast, as a tool solid = the channel's OUTER outline + g
    (G.MAST_DECK['gap'] 2.0) all round: x xw0 - g .. x1 + g, |y| <= hy + g, rear corners R (R + t + g) concentric with the web / flange bends, front
    corners R g. PLUS the USB-lead notch behind the web (|y| <= 7.5, 10.5 deep from the web rear face, far corners R3): the lead runs up the web REAR
    face and enters the channel through the web slot at dz 60..78, above the deck.
    The channel mouth stays OPEN (default): TI then lifts off over the mast with the lead, its service loop and its anchors left in place inside the
    channel. tongue=True (G.MAST_DECK['tongue'], NOT adopted) leaves an acrylic tongue inside the channel (x >= xw1 + g, |y| <= hy - t - g: a U slot
    7.175 wide); it closes the mouth, but TI can then only come off after the lead is pulled back out of the web slot (exact sweep: 0.0 at dz 69)."""
    m = G.MAST; D = G.MAST_DECK; g = D['gap']; t = m['t']; R = G.SHEET[0.125]['R']; xw1 = m['web_x1']; xw0 = xw1 - t; x1 = m['x'][1]; hy = m['hy']
    tongue = D.get('tongue', False) if tongue is None else tongue
    o = box(xw0 - g, x1 + g, -(hy + g), hy + g, z0, z1)
    for s_ in (1, -1):
        o = o.edges(cq.selectors.BoxSelector(*vsel(xw0 - g, s_ * (hy + g), z0, z1))).fillet(R + t + g)
        o = o.edges(cq.selectors.BoxSelector(*vsel(x1 + g, s_ * (hy + g), z0, z1))).fillet(g)
    if tongue:
        hyt = hy - t - g
        tg = box(xw1 + g, x1 + g + 5.0, -hyt, hyt, z0 - 1, z1 + 1)
        for s_ in (1, -1): tg = tg.edges(cq.selectors.BoxSelector(*vsel(xw1 + g, s_ * hyt, z0 - 1, z1 + 1))).fillet(R - g)
        o = o.cut(tg)
        for s_ in (1, -1): o = o.edges(cq.selectors.BoxSelector(*vsel(x1 + g, s_ * hyt, z0, z1))).fillet(g - 0.01)   # slot end: both acrylic inside corners R2
    n = D['notch']
    nb = box(xw0 - n['depth'], xw0 - g + 0.5, -n['hy'], n['hy'], z0, z1)
    for s_ in (1, -1): nb = nb.edges(cq.selectors.BoxSelector(*vsel(xw0 - n['depth'], s_ * n['hy'], z0, z1))).fillet(n['r'])
    return o.union(nb)

def T_inner(stereo=True):
    """bar-deck top between the arms (white 3 mm acrylic, edges hidden), ONE piece; drops in from above between the turrets, over the mast (stereo
    module = camera bracket off). stereo=False: a robot built WITHOUT the stereo mast orders TI with no mast opening (no plug part)."""
    g = G.GROOVE
    yc = G.CU['hy'] - G.BEAD + g                                           # 2026-12-01: chin part to |y| 152, into the band rebate (was 143)
    w = box(G.COLLAR_X1, G.X_WING + G.BEAD, -yc, yc, G.ZT - 3, G.ZT).union(box(G.X_WING + G.BEAD - g, G.X_FRONT - G.BEAD + g, -140, 140, G.ZT - 3, G.ZT))
    for s_ in (1, -1): w = w.cut(cyl(G.J1X, s_ * G.J1Y, R_TC, 0, 40))
    if stereo: w = w.cut(mast_opening(0, 40))   # 2026-12-04: mast outline + 2.0 + USB notch (was the 41 x 70 rectangle filled by the MB boot / PL plug: both deleted)
    for s_ in (1, -1): w = w.cut(box(G.X_FRONT - G.BEAD - 4.0, G.X_FRONT, *sorted((s_ * 6.0, s_ * 14.0)), 0, 40))   # review MA-15: detent notches for the band bumps                              # mast hole (module off: blank plug)
    for x, y in G.SCREWS['T']:
        for s_ in (1, -1): w = w.cut(cyl(x, s_ * y, G.M4['clear'] / 2, 0, 40))   # 2026-12-01: M4 (d4.5)
    if G.ARM_MODULE['on']:                                                   # 2026-12-02 arm bolt-on module: MD tongue notch + G0 grommet hole, both sides
        A = G.ARM_MODULE; n = A['ti_notch']
        for s_ in (1, -1):
            nb = box(n['x'][0], n['x'][1], *sorted((s_ * n['y'][0], s_ * n['y'][1])), 0, 40)
            nb = try_fillet(nb, cq.selectors.BoxSelector((n['x'][1] - 0.1, s_ * n['y'][0] - 0.1, -1), (n['x'][1] + 0.1, s_ * n['y'][0] + 0.1, 41)), n['r'])   # inner corner R4.3 (MD tongue R4 + 0.3)
            w = w.cut(nb)
            w = w.cut(cyl(A['g0']['xy'][0], s_ * A['g0']['xy'][1], A['g0']['d'] / 2, 0, 40))
    return w

def g0_bushings(head_t=None):
    """2026-12-04 G0: the 2 bought Heyco SB 875-10 snap bushings in the TI d22.225 holes at (251, +-50), head on the TI top, body + locking fingers
    below (g2.ARM_MODULE['g0']['bushing']). Envelope bodies (bought part; head thickness / finger shape are not published): head r 12.1 x head_t on the
    deck, body r 11.1 through the panel, r 11.9 [E] finger ring from the TI underside down to (h - head_t - 3.0) below it, bore 15.9. One solid each."""
    A = G.ARM_MODULE['g0']; q = A['bushing']; ht = q['head_t'] if head_t is None else head_t; out = None
    below = A.get('side') == 'below'
    for s_ in (1, -1):
        x, y = A['xy'][0], s_ * A['xy'][1]
        if below:                                                         # 2026-12-04 r4: head UNDER TI (positive stop for the up-pull), fingers above the deck
            zh = G.ZT - 3.0 - ht; zt = zh + q['h']
            b = cyl(x, y, q['head_d'] / 2, zh, G.ZT - 3.0).union(cyl(x, y, q['body_d'] / 2, G.ZT - 3.0, G.ZT)).union(cyl(x, y, q['finger_r'], G.ZT, zt))
            b = b.cut(cyl(x, y, q['id'] / 2, zh - 1, zt + 1))
        else:
            zb = G.ZT + ht - q['h']
            b = cyl(x, y, q['head_d'] / 2, G.ZT, G.ZT + ht).union(cyl(x, y, q['body_d'] / 2, G.ZT - 3.0, G.ZT)).union(cyl(x, y, q['finger_r'], zb, G.ZT - 3.0))
            b = b.cut(cyl(x, y, q['id'] / 2, zb - 1, G.ZT + ht + 1))
        out = b if out is None else out.union(b)
    return out

def h0_collar():
    """2026-12-04: printed split strain-relief collar on the H0 + U0 bundle directly under each G0 bushing (g2.ARM_MODULE['collar']). Returns
    dict(a = the -x halves (pilots), b = the +x halves (clearance holes, screw heads), screws = 4 x ISO 4762 M2x8 (shank drawn at the pilot diameter))."""
    A = G.ARM_MODULE; c = A['collar']; z0, z1 = c['z']; e = c['ear']; g = c['gap'] / 2; out = dict(a=None, b=None, screws=None); zm = (z0 + z1) / 2
    cX = lambda Y, Z, r, X0, X1: cq.Workplane('YZ', origin=(X0, 0, 0)).center(Y, Z).circle(r).extrude(X1 - X0)
    blank = cyl(0, 0, c['r'], z0, z1).union(box(e['x'][0], e['x'][1], -e['y'], e['y'], z0, z1).edges('|Z and <X').fillet(e['r']))   # R2 on the two -x corners only: the +x face is the flat screw-head seat
    blank = blank.cut(cyl(0, 0, c['bore'] / 2, z0 - 1, z1 + 1))
    rb = c['rib']
    for zr in rb['z']:                                                    # 2 grip ridges in the bore, inner d = bundle - 0.8
        ring = cyl(0, 0, c['bore'] / 2 + 0.2, z0 + zr - rb['w'] / 2, z0 + zr + rb['w'] / 2).cut(cyl(0, 0, c['rib_d'] / 2, z0, z1))
        ring = ring.edges(cq.selectors.RadiusNthSelector(0)).fillet(rb['edge_r'])                                    # rib edges R0.5: cannot cut the insulation
        blank = blank.union(ring)
    pk = c.get('pocket')
    if pk:                                                                # U0 pocket on the -x side (loose, NOT gripped): narrow mouth + wider chamber
        tool = box(-pk['ch_x'] * -1 - 0.01, 0, -pk['hy'], pk['hy'], z0 - 1, z1 + 1).union(cyl(0, 0, pk['r'], z0 - 1, z1 + 1).intersect(box(-30, pk['ch_x'], -pk['ch_hy'], pk['ch_hy'], z0 - 1, z1 + 1)))
        blank = blank.cut(tool)
        for sy in (1, -1):                                                # two R1.0 noses at the mouth = the V-seat for the sleeve on the -x half (same interference as the ribs)
            blank = blank.union(cyl(pk['nose_xy'][0], sy * pk['nose_xy'][1], pk['nose_r'], z0, z1))
    ha = blank.intersect(box(-30, -g, -30, 30, z0, z1)); hb = blank.intersect(box(g, 30, -30, 30, z0, z1)); sc = c['screw']; scr = None
    for sy in (1, -1):
        ha = ha.cut(cX(sy * c['sy'], zm, c['pilot'] / 2, -30, 0))                                                    # d1.9 pilot, through the -x ear
        hb = hb.cut(cX(sy * c['sy'], zm, c['clear'] / 2, 0, 30))                                                     # d2.2 clearance in the +x ear
        hb = hb.cut(box(e['x'][1], 30, *sorted((sy * c['head_flat'], sy * 30)), z0 - 1, z1 + 1))                      # flat seat for the screw head (the disc is cut back to the ear face)
        b_ = cX(sy * c['sy'], zm, sc['dk'] / 2, e['x'][1], e['x'][1] + sc['k']).union(cX(sy * c['sy'], zm, c['pilot'] / 2 - 0.01, e['x'][1] - sc['l'], e['x'][1]))
        scr = b_ if scr is None else scr.union(b_)
    for s_ in (1, -1):
        t = (A['g0']['xy'][0] + c.get('off_x', 0.0), s_ * A['g0']['xy'][1], 0)
        for k, w in (('a', ha), ('b', hb), ('screws', scr)):
            out[k] = w.translate(t) if out[k] is None else out[k].union(w.translate(t))
    return out

def h0_gauge():
    """2026-12-04 r7: printed split setting gauges (harness TOOL, not a robot part) for the 20 mm grip sleeve on H0: a C-section that clips over the H0 jacket, one end
    against the AT06-12SA rear face, the grip sleeve is shrunk with its UPPER end against the other end. Length = made length - route length from the route start
    (lead axis at dz -21 in the XT30 boot) to the sleeve top (dz 28). R carries one ring groove so the two cannot be swapped. Returns dict(L=, R=), axis along +z from 0."""
    c = G.ARM_MODULE['collar']; g = c['gauge']; out = {}
    for k in ('L', 'R'):
        ln = g['fixed'] if g.get('fixed') else round(g['made'][k] - g['lead_from_route_start_to_dz28'][k], 1)   # r8: fixed = H0 path AT06 rear face -> sleeve top dz 28 (electrical h0_r19 above-deck route), same L / R (LESSONS D52)
        w = cyl(0, 0, g['od'] / 2, 0, ln).cut(cyl(0, 0, g['id'] / 2, -1, ln + 1)).cut(box(0, 20, -g['slot'] / 2, g['slot'] / 2, -1, ln + 1))
        if k == 'R' and not g.get('fixed'): w = w.cut(cyl(0, 0, g['od'] / 2 + 1, ln / 2 - 0.75, ln / 2 + 0.75).cut(cyl(0, 0, g['od'] / 2 - 0.6, ln / 2 - 1, ln / 2 + 1)))
        out[k] = w; g.setdefault('length', {})[k] = ln
    return out

def _rod(p, q, r):
    """round rod from p to q (3D points) with ball ends: cable proxy segment."""
    p = cq.Vector(*p); q = cq.Vector(*q); d = q - p
    c = cq.Workplane(cq.Plane(origin=p.toTuple(), normal=d.toTuple())).circle(r).extrude(d.Length)
    return c.union(cq.Workplane('XY').sphere(r).translate(p.toTuple())).union(cq.Workplane('XY').sphere(r).translate(q.toTuple()))

def _place(shape, rows):
    """rigid placement of a cq.Shape by a 3 x 4 rotation + translation matrix (rows), via gp_Trsf (cq.Matrix.transformShape rejects it as a GTrsf)."""
    from OCP.gp import gp_Trsf
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    t = gp_Trsf(); t.SetValues(*[float(v) for r_ in rows for v in r_])
    return cq.Workplane('XY').add(cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, t, True).Shape()))

def _sbend(p0, lat, off, R):
    """two tangent arcs (radius R) from p0 going +z to a point moved by off along the unit vector lat (x, y), going +z again.
    Returns [(start, mid, end), (start, mid, end)] for Edge.makeThreePointArc and the end point."""
    th = math.acos(1.0 - off / (2.0 * R))
    P = lambda a_, z_: (p0[0] + lat[0] * a_, p0[1] + lat[1] * a_, p0[2] + z_)
    a1 = lambda f: P(R * (1 - math.cos(f)), R * math.sin(f))
    a2 = lambda f: P(off - R * (1 - math.cos(f)), 2 * R * math.sin(th) - R * math.sin(f))
    return [(a1(0), a1(th / 2), a1(th)), (a2(th), a2(th / 2), a2(0))], a2(0)

def _lead(items, r):
    """swept round lead along straight lines (p, q) and arcs (p, mid, q); ONE solid (a union of rods lost pieces: 2026-12-04)."""
    E = []
    for it in items:
        v = [cq.Vector(*p_) for p_ in it]
        E.append(cq.Edge.makeLine(v[0], v[1]) if len(v) == 2 else cq.Edge.makeThreePointArc(v[0], v[1], v[2]))
    w = cq.Wire.assembleEdges(E); p0 = items[0][0]; t0 = [b_ - a_ for a_, b_ in zip(items[0][0], items[0][1])]
    return cq.Workplane(cq.Plane(origin=tuple(p0), normal=tuple(t0))).circle(r).sweep(cq.Workplane('XY').add(w), transition='round')

def ps11_carrier():
    """2026-12-04 r4: one-piece printed carrier + vented guard for the bought Pololu D36V28F5 (PS11) inside the mast channel (g2.PS11).
    Returns dict(psbase, ps11 (vendor STEP body), psscrews (2 x ISO 4762 M2x6, shank at the pilot diameter))."""
    D = G.PS11; x0 = G.MAST['web_x1']; L = lambda w: w.translate((x0, 0, D['z']))
    cX = lambda Y, Z, r, X0, X1: cq.Workplane('YZ', origin=(X0, 0, 0)).center(Y, Z).circle(r).extrude(X1 - X0)
    bw, bl, bt = D['board']; y0 = D['y0']; pt = D['plate']; xb = pt + D['air'] + D['below']; xtop = xb + bt + D['above']; xr1 = xtop + D['rail_over']
    hz = D['hz']; wl = D['wall']; ya = y0 - D['side_play'] - wl; yb = y0 + bw + D['side_play'] + wl
    base = box(0, pt, D['plate_y'][0], D['plate_y'][1], -hz, hz).edges('|X').fillet(1.5)
    base = base.union(box(0, xr1, ya, ya + wl, -hz, hz)).union(box(0, xr1, yb - wl, yb, -hz, hz))                       # two side rails; NO roof, both ends open (r5)
    po = D['post']; scr = None; sc = D['screw']
    for hx, hy_ in D['holes']:
        Y = y0 + hx; Z = hy_ - bl / 2
        base = base.union(cX(Y, Z, po['d'] / 2, pt - 0.01, xb - po['tip_l'])).union(cX(Y, Z, po['tip_d'] / 2, xb - po['tip_l'] - 0.01, xb))
        base = base.cut(cX(Y, Z, po['pilot'] / 2, xb - po['pilot_depth'], xb + 1))                                      # M2 self-thread pilot, blind
        b_ = cX(Y, Z, sc['dk'] / 2, xb + bt, xb + bt + sc['k']).union(cX(Y, Z, po['pilot'] / 2 - 0.01, xb + bt - sc['l'], xb + bt))
        scr = b_ if scr is None else scr.union(b_)
    for s_ in (1, -1): base = base.cut(cX(s_ * D['hole_y'], 0.0, D['hole_d'] / 2, -1, pt + 1))                          # tie holes on the web's d4.5 pair
    gw, gd = D['groove']; base = base.cut(box(pt - gd, pt + 0.01, -D['hole_y'], D['hole_y'], -gw / 2, gw / 2))          # strap groove (tunnel under the -y wall)
    try:                                                                  # vendor STEP (x 17.78, y 20.32 pads at y 1.27, z -1.1..7.67) -> local (X = z, Y = x, Z = y): pads at the BOTTOM end
        body = cq.importers.importStep(os.path.join(G.HERE, D['step']))
        body = _place(body.val(), [[0, 0, 1, xb], [1, 0, 0, y0], [0, 1, 0, -bl / 2]])
    except Exception as e_:
        print('ps11_carrier: vendor STEP not loaded, box envelope used:', e_)
        body = box(xb - D['below'], xtop, y0, y0 + bw, -bl / 2, bl / 2)
    return dict(psbase=L(base), ps11=L(body), psscrews=L(scr))

def reg_clamshell():
    """2026-12-04: 2-part printed clamshell for the bought Pololu S9V11F5 regulator, inline in the stereo USB-C lead, inside the mast channel on the web
    front face at the spare hole pair (y +-16, dz 360). Numbers + reasons: g2.REG. Returns dict(regbase, reglid, reg (module envelope), regscrews
    (2 x ISO 4762 M2x8; shank drawn at the pilot diameter so the thread engagement is not reported as an overlap))."""
    D = G.REG; x0 = G.MAST['web_x1']; z0 = D['z']; hy, hz, dp, lt = D['hy'], D['hz'], D['depth'], D['lid']
    L = lambda w: w.translate((x0, 0, z0))                               # local (X depth off the web, Y, Z) -> carriage
    bX = lambda X0, X1, Y0, Y1, Z0, Z1: box(X0, X1, Y0, Y1, Z0, Z1)
    cX = lambda Y, Z, r, X0, X1: cq.Workplane('YZ', origin=(X0, 0, 0)).center(Y, Z).circle(r).extrude(X1 - X0)      # cylinder along X
    cZ = lambda X, Y, r, Z0, Z1: cq.Workplane('XY', origin=(0, 0, Z0)).center(X, Y).circle(r).extrude(Z1 - Z0)      # cylinder along Z
    wg = D['wing']; tg = D['tongue']; cb = D['cable']; bs = D['boss']; cy, cz = D['cav']
    body = bX(0, dp, -hy, hy, -hz, hz).edges('|X').fillet(1.5)
    wings = bX(0, dp, -wg['y'][1], wg['y'][1], -wg['hz'], wg['hz']).edges('|X').fillet(1.5)
    base = body.union(wings)
    for s_ in (1, -1):                                                   # s_ = +1: top end (cable at Y +cb.y, boss at Y -bs.y); -1: bottom end, mirrored through the centre
        yc = s_ * cb['y']
        t_ = bX(0, tg['t'], yc - tg['hy'], yc + tg['hy'], *sorted((s_ * (hz - 0.5), s_ * (hz + tg['l'])))).edges('|X').fillet(1.0)   # tie tongue (0.5 into the body)
        base = base.union(t_)
        zg = s_ * (hz + tg['l'] / 2 + 0.5)
        base = base.cut(bX(-1, tg['groove'][1], yc - tg['hy'] - 1, yc + tg['hy'] + 1, zg - tg['groove'][0] / 2, zg + tg['groove'][0] / 2))   # strap groove on the tongue BACK
    base = base.cut(bX(D['floor'] + D['seat'], dp + 1, -cy, cy, -cz, cz))                                           # wire bay over the whole cavity
    sv = D['side_vents']                                                                                            # side vent slots 1.5 x 8: low on the -y wall, high on the +y wall
    for s_ in (1, -1): base = base.cut(bX(sv['X'][0], sv['X'][1], *sorted((s_ * (cy - 1), s_ * (hy + 1))), *sorted((s_ * sv['z'][0], s_ * sv['z'][1]))))
    base = base.cut(bX(D['floor'], dp + 1, -cy, -cy + D['pocket'][0], -D['pocket'][1] / 2, D['pocket'][1] / 2))    # module recess 8.6 x 12.4
    for s_ in (1, -1):
        yc = s_ * cb['y']; r = cb['d'] / 2
        sl = cZ(cb['X'], yc, r, *sorted((s_ * (cz - 1), s_ * (hz + 1)))).union(bX(cb['X'], dp + 1, yc - r, yc + r, *sorted((s_ * (cz - 1), s_ * (hz + 1)))))
        base = base.cut(sl)                                                                                         # cable U-slot through the end block
        base = base.cut(cX(-s_ * bs['y'], s_ * bs['z'], bs['pilot'] / 2, bs['pilot_floor'], dp + 1))               # M2 self-thread pilot d1.9, blind
        base = base.cut(cX(s_ * wg['hole_y'], 0.0, wg['d'] / 2, -1, dp + 1))                                       # wing hole d3.8 on the web's d4.5 hole
    lid = bX(dp, dp + lt, -hy, hy, -hz, hz).edges('|X').fillet(1.5)
    lid = lid.union(bX(D['floor'] + D['mod_max_t'] + D['t_play'], dp + 0.01, -cy + 1.6, -cy + D['pocket'][0] - 1.6, -3.0, 3.0))    # hold-down pad: t_play over the module at maximum material
    for s_ in (1, -1):
        lid = lid.cut(cZ(cb['X'], s_ * cb['y'], cb['d'] / 2, *sorted((s_ * (cz - 1), s_ * (hz + 1)))))             # cable half-groove
        lid = lid.cut(cX(-s_ * bs['y'], s_ * bs['z'], bs['clear'] / 2, dp - 1, dp + lt + 1))                       # d2.4 screw hole
    vt = D['vents']
    for zv in vt['z']: lid = lid.cut(bX(dp - 1, dp + lt + 1, -vt['hy'], vt['hy'], zv - vt['w'] / 2, zv + vt['w'] / 2))   # 2 low + 2 high vent slots
    tgw, tgd = D['tie_groove']; lid = lid.cut(bX(dp + lt - tgd, dp + lt + 1, -hy - 1, hy + 1, -tgw / 2, tgw / 2))       # mount-tie groove across the lid top
    mx, mz, mt = D['mod']; ym = -cy + D['pocket'][0] / 2
    try:                                                                 # the vendor STEP as the body: STEP (x 7.62, y 11.43 pins at y 1.27, z -1.35..2.82) -> local (X = z, Y = -x, Z = -y): pins at the TOP end
        reg = cq.importers.importStep(os.path.join(G.HERE, D['mod_step']))
        reg = _place(reg.val(), [[0, 0, 1, D['floor'] + D['mod_under']], [-1, 0, 0, ym + mx / 2], [0, -1, 0, mz / 2]])
    except Exception as e_:
        print('reg_clamshell: vendor STEP not loaded, box envelope used:', e_)
        reg = bX(D['floor'], D['floor'] + mt, ym - mx / 2, ym + mx / 2, -mz / 2, mz / 2)
    sc = D['screw']; scr = None
    for s_ in (1, -1):
        b = cX(-s_ * bs['y'], s_ * bs['z'], sc['dk'] / 2, dp + lt, dp + lt + sc['k']).union(cX(-s_ * bs['y'], s_ * bs['z'], bs['pilot'] / 2 - 0.01, dp + lt - sc['l'], dp + lt))
        scr = b if scr is None else scr.union(b)
    return dict(regbase=L(base), reglid=L(lid), reg=L(reg), regscrews=L(scr))

def TC_quads():
    """wing caps + turret seal ring (white printed, +y side), split at x = J1: rear half slides FORWARD, front half slides REARWARD, under the turret."""
    g = G.GROOVE
    reg = box(G.X_WING + G.BEAD - g, G.X_FRONT - G.BEAD + g, 140.0, G.HY_END - 5.7, G.ZT - 3, G.ZT)
    reg = reg.edges(cq.selectors.BoxSelector((0, G.HY_END - 5.8, 0), (500, G.HY_END - 5.6, 40))).edges('|Z').fillet(CAP_R)   # 2026-12-02: outer corners R8 = the band rebate corners (zero gap, no V)
    reg = reg.cut(box(0, G.X_WING + G.BEAD, 0, G.CU['hy'] - G.BEAD + g + 0.1, 0, 40))   # clear the deck's chin corner (0.1)
    # 2026-12-01: the cap runs to the band rebate wall all along the end wall (|y| 316.3, zero gap; the end walls now have the bead); end-wall tab deleted
    reg = reg.cut(cyl(G.J1X, G.J1Y, R_TC, 0, 40))
    reg = try_fillet(reg, cq.selectors.BoxSelector((G.J1X - R_TC - 1, G.J1Y - R_TC - 1, G.ZT - 0.1), (G.J1X + R_TC + 1, G.J1Y + R_TC + 1, G.ZT + 0.1)), 1.5)
    js = G.G1.JS
    rear = reg.intersect(box(0, G.J1X, 0, 400, 0, 40))                         # (7.1d JS stop-block notch removed: the light arm has no J1 hard stop)
    rear = rear.cut(box(211.0, 225.0, 172.0, 232.0, 0, 40).edges('|Z').fillet(6))                    # arm-wire gland (TPU cross-slit flap)
    rear = rear.union(box(222.0, 290.0, 130.0, 141.0, G.ZT - 5.0, G.ZT - 3.0).union(box(222.0, 290.0, 140.2, 141.5, G.ZT - 5.0, G.ZT - 0.5)))   # tongue under TI
    # (no cap screws: the light-arm JB has no M4 cap holes; every cap is held by its tongue under the screwed TI + the band groove on its other 3 sides)
    front = reg.intersect(box(G.J1X, 500, 0, 400, 0, 40))
    tongue = box(305.0, 355.0, 130.0, 141.0, G.ZT - 5.0, G.ZT - 3.0).union(box(305.0, 355.0, 140.2, 141.5, G.ZT - 5.0, G.ZT - 0.5))          # review MA-9: the INNER front-cap piece (split by the R87 opening) is held
    front = front.union(tongue)                                               # by a 2 mm tongue under TI (TI is screwed); no screw of its own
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
    cy = G.DECK_CORNER[0]; cz = G.ZW - 25.0                   # cove tangent to the wing underside at |y| 179 (no sliver at the keel / wing seam)
    if inner:
        pts = [(G.CU['hy'] - 8, G.ZSEAM + 6.0)] + [(hy, z) for z in (-60.0, -66.0, -72.0, -78.0, -86.0)]
    else:
        pts = [(G.CU['hy'], G.ZSEAM), (G.CU['hy'], G.ZW), (cy, G.ZW)] + [(cy + 25.0 * math.cos(math.radians(a)), cz + 25.0 * math.sin(math.radians(a))) for a in (120, 150, 180)]
    rb = 22.0 - t                                         # 45 deg chamfer; flat keel floor under the flanges / gussets (|y| <= 132)
    zc = min(kd + rb, cz - 4.0 - t)
    pts.append((hy, zc))
    if v == 'B':      # chamfer 45 deg with soft ends (R ~10)
        dz_ = zc - kd
        pts += [(hy - 0.08 * dz_, zc - 0.25 * dz_), (hy - 0.35 * dz_, zc - 0.62 * dz_), (hy - 0.72 * dz_, zc - 0.93 * dz_), (hy - dz_, kd)]
    else:
        for a in (22.5, 45, 67.5, 90):
            pts.append((hy - rb + rb * math.cos(math.radians(a)), zc - (zc - kd) * math.sin(math.radians(a))))
    pts.append((hy - rb - 1, kd))
    pts.append((0.0, kd))
    return pts

def keel(v):
    xs = [G.KEEL_X0, 183.0, G.X_SLANT1, 390.0]   # 2026-12-06: slant end 235 -> X_SLANT1 (floor KEEL_FLOOR)                 # stations at the slant break lines only: exact planes, no faceting (rear wall x 117, +27 2026-11-28)
    def loft(inner):
        ws = []
        for x in xs:
            h = keel_section(x if not inner else min(max(x, G.KEEL_X0 + 3.0), 387.0), v, inner)
            full = h + [(-y, z) for (y, z) in reversed(h[:-1])]
            # unify point count: sections differ only in values (same topology per variant)
            ws.append(cq.Wire.makePolygon([cq.Vector((x if not inner else min(max(x, G.KEEL_X0 + 3.0), 387.0)), y, z) for y, z in full], close=True))
        return cq.Solid.makeLoft(ws, ruled=True)
    outer = cq.Workplane().add(loft(False))
    inner = cq.Workplane().add(loft(True))
    outer = try_fillet(outer, cq.selectors.BoxSelector((182.0, -200, -260), (184.0, 200, -100)), 20.0)      # soft break at the slant start
    outer = try_fillet(outer, cq.selectors.BoxSelector((G.X_SLANT1 - 1.0, -200, -170), (G.X_SLANT1 + 1.0, 200, -100)), 15.0)      # and at its end
    outer = try_fillet(outer, cq.selectors.BoxSelector((389.0, -200, -170), (391.0, 200, -100)), 5.0)       # front face bottom / chamfer edges
    w = outer.cut(inner)
    for s in (1, -1):
        a0, a1 = sorted((s * 113.5, s * 131.0))
        w = w.cut(box(G.KEEL_X0 - 5.0, G.KEEL_X0 + 6.0, a0, a1, G.L.WEB_BOT - 1.5, G.ZSEAM + 1))      # flange slots in the rear wall, closed under the flange (floor stays)
    gy = G.G1.GUS['y'][1]                                                                    # gusset outer face 127.35
    for x, z in G.SCREWS['keel']:                                                            # 2026-11-29 hole audit: the screw reached nothing (gap to the gusset):
        for s_ in (1, -1):                                                                   # a printed boss from the keel wall to 0.5 off the gusset, d11 counterbore
            yb = sorted((s_ * (gy + 0.5), s_ * (G.KEEL_HY - 1.0)))                           # from outside leaving a 4 mm floor: M5x10 -> 6 mm thread in the gusset
            w = w.union(cq.Workplane('XZ', origin=(0, yb[1], 0)).center(x, z).circle(8.0).extrude(yb[1] - yb[0]))
            yc = sorted((s_ * (gy + 0.5 + 4.0), s_ * 195.0))                                # through the cove to the outside
            w = w.cut(cq.Workplane('XZ', origin=(0, yc[1], 0)).center(x, z).circle(6.2).extrude(yc[1] - yc[0]))   # 2026-12-02 E3: d11 -> d12.4 (ISO 7380-2 M5 flange dc max 11.8)
        w = w.cut(cq.Workplane('XZ', origin=(0, 200, 0)).center(x, z).circle(G.M5_CLEAR_R).extrude(400))
    for x, y in G.SCREWS['wing']:                                                            # clear the wing-screw heads (flange d10.5, 2.75) under the wing
        for s_ in (1, -1): w = w.cut(cyl(x, s_ * y, 6.5, G.ZW - 4.0, G.ZW + 0.1))
    for bx in (279.0, 319.0):                                   # closed blister pockets over the bar M8 heads (no open holes from below)
        for by in [r_ for r_ in G.L.SEAT_ROWS_Y if r_ - 11.5 < G.CU['hy'] + 20]:   # 2026-12-04: rows from the lift (5.3d moved them: 151.2 / 178.7 -> 158.7 / 183.7 / 208.7 / 233.7; the old pockets missed the heads)
            for s_ in (1, -1):
                w = w.union(cyl(bx, s_ * by, 11.5, -68.9, G.ZSEAM).intersect(box(0, 500, -(G.CU['hy'] + 20), G.CU['hy'] + 20, -100, 0)).cut(cyl(bx, s_ * by, 9.0, -66.9, -40.0)))
                w = w.cut(cyl(bx, s_ * by, 9.0, -66.9, -40.0))   # 2026-12-04 (verify_pen): the pocket was only cut in the blister, not in the keel rim / cove under it (head r 6.5 to dz -63.88 stood in the rim |y| 151..159)
    K = G.KEEL_SLOT                                             # 2026-12-04: slots for the gusset bottom edges (they pass through the floor)
    if K['on']:
        for s_ in (1, -1):
            a0, a1 = sorted((s_ * (K['y'][0] - K['gap']), s_ * (K['y'][1] + K['gap'])))
            w = w.cut(box(K['x'][0], K['x'][1], a0, a1, -260.0, K['z_top']).edges('|Z').fillet(K['r']))
    # 2026-12-06 USER ("this ledge that sticks out ... a little bit unclean"): the keel cove shelf (|y| 159..179, dz -61..-55.88) stood proud of the band
    #   chin face behind the wing (x 117..~198). Everything of the keel OUTSIDE the band / collar plan outline is cut: the band face runs straight down
    #   into the keel and the cove rolls in to the vented side panel.
    BL_ = G.BAND_LIP                                           # 2026-12-06 E-BAND2: lip holding the band front wall's bottom edge (keel part, |y| <= keel)
    if BL_['on']: w = w.union(box(BL_['x'][0], BL_['x'][1], -G.CU['hy'], G.CU['hy'], *BL_['dz']))
    out_tool = box(100.0, 240.0, -400, 400, -300.0, 10.0).cut(front_plan(-301.0, 11.0, xw=G.WING_REAR_X)).cut(box(99.0, G.COLLAR_X1 + 0.5, -G.CU['hy'], G.CU['hy'], -301.0, 11.0))
    w = w.cut(out_tool)
    # 2026-12-06 main review (no stepped corner): the plan cut keeps the band's R30 corner running down into the keel (flush with band + wing). The break
    #   where the plan-cut face (band chin face continued, |y| 159) meets the concave cove (z ~ -71 at |y| 159, rising to -61 along the R30 corner) is
    #   rolled R6, so the band face flows into the recessed side panel with no edge. The keel -> SB screw c-bore is cut after it.
    v0 = w.val().Volume()
    for s_ in (1, -1):   # only the break edges (line along |y| 159 + the 2 ellipses round the corner); R > 2.5 fails where the roll meets the shelf top under the wing
        es_ = [e for e in w.edges(cq.selectors.BoxSelector((118.0, s_ * 158.5, -72.5), (197.0, s_ * 191.0, -60.6))).vals() if e.geomType() == 'ELLIPSE' or (e.geomType() == 'LINE' and e.BoundingBox().xlen > 10)]
        try:
            o_ = w.newObject(es_).fillet(G.KEEL_ROLL_R); w = o_ if o_.val().isValid() else w
        except Exception: pass
    print('KEEL ROLL fillet', 'APPLIED' if abs(w.val().Volume() - v0) > 1.0 else 'NOT APPLIED', round(w.val().Volume() - v0, 1))
    for x, z in G.SCREWS.get('keel_sb', []):                    # 2026-12-06 USER (more cover screws): keel side -> SB leg, M4x8 ISO 7380-2, boss 0.5 off the leg, 3.0 floor
        ys0 = G.G1.GUS['y'][1] + G.SHEET[0.187]['t'] + 0.5          # 132.6
        for s_ in (1, -1):
            yb = sorted((s_ * ys0, s_ * 157.0))                      # 2026-12-06 main (no big hole): solid boss up to the skin; head in a shallow c-bore
            w = w.union(cq.Workplane('XZ', origin=(0, yb[1], 0)).center(x, z).circle(7.0).extrude(yb[1] - yb[0]))
            yc = sorted((s_ * 153.5, s_ * 195.0))
            w = w.cut(cq.Workplane('XZ', origin=(0, yc[1], 0)).center(x, z).circle(5.25).extrude(yc[1] - yc[0]))   # c-bore d10.5 floor |y| 153.5 (head top 155.7, 3.3 under the 159 face); M4x25 ISO 7380-2: tip 128.5 (0.65 off the gusset), 3.6 engaged in the 4.75 SB leg tap
        w = w.cut(cq.Workplane('XZ', origin=(0, 200, 0)).center(x, z).circle(G.M4['clear'] / 2).extrude(400))
    V = G.KEEL_VENTS                                            # 2026-12-02 packaging B: low floor intake + high side exhaust (Pi 5 cooling)
    for x in V['floor']['x']:
        for s_ in (1, -1):
            a0, a1 = sorted((s_ * V['floor']['y'][0], s_ * V['floor']['y'][1]))
            w = w.cut(box(x - V['floor']['w'] / 2, x + V['floor']['w'] / 2, a0, a1, G.ZC_BOT - 2.0, G.ZC_BOT + 5.0))
    for x in V['side']['x']:
        for s_ in (1, -1):
            a0, a1 = sorted((s_ * (G.KEEL_HY - 6.0), s_ * (G.KEEL_HY + 2.0)))
            w = w.cut(box(x - V['side']['w'] / 2, x + V['side']['w'] / 2, a0, a1, V['side']['z'][0], V['side']['z'][1]))
    return w

def hull(v):
    """underside (white PETG): keel (variant) + wing slab; split into keel (|y| <= 140) and two wings."""
    wing = front_plan(G.ZW, G.ZSEAM, xw=G.WING_REAR_X).cut(box(0, G.WING_REAR_X - G.R_CONC - 1, -400, 400, -400, 100))   # 2026-12-01 smoothing audit: the wing now also fills under the band's concave chin corner (x 169..200), so the band sits on a flush wing there too (was a 5..35 mm bare overhang step)
    wing = wing.cut(box(0, 500, -(G.CU['hy'] + 0.01), G.CU['hy'] + 0.01, -400, 100))                                         # the keel (with its cove) owns |y| < 176
    wing = try_fillet(wing, cq.selectors.BoxSelector((G.WING_REAR_X, -400, G.ZW - 0.1), (500, 400, G.ZW + 0.1)), 4.9)
    for bx in (279.0, 319.0):                                   # closed blister pockets over the bar M8 heads
        for by in G.L.SEAT_ROWS_Y:                              # 2026-12-04: all 4 lift rows (was 151.2 / 178.7: rows 208.7 / 233.7 had no pocket, the heads stood in the wing slab)
            for s in (1, -1):
                wing = wing.union(cyl(bx, s * by, 11.5, -68.9, G.ZW + 0.5)).cut(cyl(bx, s * by, 9.0, -66.9, G.ZSEAM + 1))
    for x, y in G.SCREWS['wing']:
        for s in (1, -1): wing = wing.cut(cyl(x, s * y, G.M5_CLEAR_R, G.ZW - 1, G.ZSEAM + 1))
    for xr in (214.0, 248.0, 350.0, 376.0):                     # 3 x 13 stiffening ribs under the bar ends, outboard of the seat plates
        for s in (1, -1):
            a0, a1 = sorted((s * 199.0, s * (G.HY_END - 4)))
            wing = wing.union(box(xr - 1.5, xr + 1.5, a0, a1, G.ZSEAM - 0.5, -43.0))
    if G.SEAT_RELIEF['on']: wing = wing.cut(seat_relief())               # ribs at x 214 / 248 stood inside the seat plate / tab (|y| 199..251.2)
    if G.WRIST_EXIT['on']:
        for s in (1, -1): wing = wing.union(wrist_exit_adds(s)[0]).cut(wrist_exit_adds(s)[1])
    BL_ = G.BAND_LIP                                           # 2026-12-06 E-BAND2: lip on the wing top inside the band front wall
    if BL_['on']:
        for s in (1, -1): wing = wing.union(box(BL_['x'][0], BL_['x'][1], *sorted((s * (G.CU['hy'] + 0.01), s * BL_['hy'])), G.ZSEAM - 0.01, BL_['dz'][1]))
    B = G.SCREWS.get('band')                                    # 2026-12-06: 2 bosses per wing on the rear wall (boss end x 198 = band counterbore shoulder, to the x 214 rib)
    if B:
        for s in (1, -1):
            for yb in B['ys']:
                y = s * yb; r = B['boss_d'] / 2; xa, xb = B['x']
                bo = cq.Workplane('YZ', origin=(xa, 0, 0)).center(y, B['z']).circle(r).extrude(xb - xa).union(box(xa, xb, y - r, y + r, G.ZSEAM - 0.5, B['z']))
                bo = bo.cut(cq.Workplane('YZ', origin=(xa - 1.0, 0, 0)).center(y, B['z']).circle(B['pilot'] / 2).extrude(14.0))   # d3.8 self-threading pilot 13 deep from the boss end
                wing = wing.union(bo)
    k = keel(v)
    wl = wing.intersect(box(0, 500, 0, 400, -400, 100)).cut(k)
    return k, wl, mirror(wl)

def seat_relief():
    """lift seat tab + seat plate envelope (both sides) + gap, from the plate underside (= seam) up: cut from the band and the wing ribs. g2.SEAT_RELIEF."""
    x0, x1, y0, y1, z0, z1 = G.SEAT_RELIEF['box']; g = G.SEAT_RELIEF['gap']
    return box(x0 - g, x1 + g, y0 - g, y1 + g, z0, z1 + g).union(box(x0 - g, x1 + g, -y1 - g, -y0 + g, z0, z1 + g))

def wrist_exit_adds(s=1):
    """2026-12-04 wrist cable exit, wing side (y sign s): (tongue + tie saddle to ADD, tie slots + tunnel to CUT). g2.WRIST_EXIT."""
    E = G.WRIST_EXIT; y = s * E['y']; t = E['tongue']; d = E['saddle']; hw = E['rn'] - t['play']
    tg = box(E['wall_x'][0], t['x1'], y - hw, y + hw, G.ZSEAM - 0.5, E['z_seat']).edges('|Y and >Z').fillet(t['r'])
    if not d.get('on', True): return tg, box(0, 0.01, 0, 0.01, 0, 0.01).translate((0, 0, 900))   # 2026-12-06 main ruling 3: tie saddle OFF the wing (tie on EC1 / A6 structure, M17)
    sd = box(d['x'][0], d['x'][1], y - d['hy'], y + d['hy'], G.ZSEAM - 0.5, E['z_seat']).edges('|Y and >Z').fillet(d['r'])
    a, b = d['slot']; x0, x1 = d['tie_x'] - a / 2, d['tie_x'] + a / 2; cut = box(x0, x1, y - d['off'] - b / 2, y + d['off'] + b / 2, *d['tunnel_z'])
    for q in (1, -1): cut = cut.union(box(x0, x1, y + q * d['off'] - b / 2, y + q * d['off'] + b / 2, d['tunnel_z'][0], E['z_seat'] + 1.0))
    return tg.union(sd), cut

def SB_half():
    """sleeve bracket + collar spine (5052 .187 = 4.75, SCS laser + 3 bends R 6.35, fitted once; 2026-12-01 gauge audit G1: was .190 sharp boxes):
    leg on the gusset outer face, top tab bent INWARD (TI screw), jog in front of the column face (x 119..124), spine along the collar side
    (|y| 150..154.75, x -78..124, dz -60..+12.67). The chain-pass notch (dz > -20 at |y| < 140) ends 1.5 past the leg -> jog bend zone."""
    T = G.SHEET[0.187]; t, R = T['t'], T['R']
    y0 = G.G1.GUS['y'][1]; ys = 150.0                                     # gusset outer face / spine inner face
    j0, j1 = G.SB_JOG; j0 = j1 - t                                        # jog plate x j1 - t .. j1
    k = G.CHAIN_KO; yn = 140.0                                            # notch boundary: past the leg -> jog bend (tangent y0 + t + R = 138.45)
    leg = box(j1, k['x1'], y0, y0 + t, -70.0, k['dz'][0]).union(box(k['x1'], 170.0, y0, y0 + t, -70.0, 12.67))
    leg = try_fillet(leg, cq.selectors.BoxSelector((k['x1'] - 0.5, y0 - 1, k['dz'][0] - 0.5), (k['x1'] + 0.5, y0 + 6, k['dz'][0] + 0.5)), 3.0)   # laser inner corner R3
    tab = box(k['x1'], 170.0, 95.0, y0 + t, 12.67, 12.67 + t)            # INWARD tab over the leg only (bend line x 150..170), to y 95
    jog = box(j0, j1, y0, yn, -70.0, k['dz'][0]).union(box(j0, j1, yn, ys + t, -70.0, 12.67))
    zp = -27.0                                                            # M8 head pass (101.75, -35) r8 opened DOWN to the spine edge and on into the jog
    spine = box(G.X_REAR_SPLIT - 18.0, j1, ys, ys + t, -60.0, 12.67).cut(box(101.75 - 8.0, j0 + 0.01, ys - 1, ys + t + 1, -61.0, zp))   #   bend: the jog-spine bend now spans dz -27..12.67 (relief), no cut-out 3 mm off a bend
    jog = jog.cut(box(j0 - 1, j1 + 1, ys - R - 0.5, ys + t + 1, -71.0, zp))      # below the notch the jog ends before the (absent) jog-spine bend zone: relief
    w = leg.union(tab).union(jog).union(spine)
    w = bend_fillet(w, vsel(j1, y0 + t, -70.0, k['dz'][0]), vsel(j0, y0, -70.0, k['dz'][0]), R, t, 'SB leg-jog')
    w = bend_fillet(w, vsel(j0, ys, zp, 12.67), vsel(j1, ys + t, zp, 12.67), R, t, 'SB jog-spine')
    w = bend_fillet(w, xsel(y0, 12.67, k['x1'], 170.0), xsel(y0 + t, 12.67 + t, k['x1'], 170.0), R, t, 'SB leg-tab')
    for bx, bz in [(101.75, -35.0), (156.75, -35.0)]:                   # M8 gusset-bolt heads pass through
        w = w.cut(cq.Workplane('XZ', origin=(0, 140, 0)).center(bx, bz).circle(8.0).extrude(20))
    for x, z in G.SCREWS['SB_once']:
        w = w.cut(cq.Workplane('XZ', origin=(0, 140, 0)).center(x, z).circle(G.M5_CLEAR_R).extrude(20))
    for x, z in G.SCREWS['collar_spine'] + G.SCREWS['rear_piece']:
        w = w.cut(cq.Workplane('XZ', origin=(0, 160, 0)).center(x, z).circle(G.M4['tap'] / 2).extrude(20))   # 2026-12-01: SCS M4 taps (M5 = 0.95 D in .187)
    for x, y in G.SCREWS['collar'] + G.SCREWS['T'][:1]: w = w.cut(cyl(x, y, G.M4['tap'] / 2, 0, 30))
    for x, z in G.SCREWS.get('keel_sb', []) + [(160.0, -5.0)]:   # 2026-12-06: keel -> SB leg tap + 1 spare SCS M4 tap in the leg (USER: spare holes on inner brackets)
        w = w.cut(cq.Workplane('XZ', origin=(0, 140, 0)).center(x, z).circle(G.M4['tap'] / 2).extrude(20))
    return w

def FB_half():
    """front deck bracket (5052 .187, SCS laser + 2 bends R 6.35, fitted once; 2026-12-01 G1): foot OUTWARD on the seat tab top (dz -40,
    x 345..382, |y| 136..166; relief: the part of the foot past the riser (x < 360) starts at y 148.5, outside the bend zone) with 2 M5 into the
    lift's SCS taps in the seat tab; riser |y| 136..140.75 up to +12.67; tab bent INWARD under the deck front edge (|y| 110..140.75)."""
    T = G.SHEET[0.187]; t, R = T['t'], T['R']; zf = -40.0 + t
    foot = box(360.0, 382.0, 136.0, 172.0, -40.0, zf).union(box(345.0, 360.01, 148.5, 172.0, -40.0, zf)).union(box(364.5, 382.0, 171.99, 183.0, -40.0, zf))   # 2026-12-01: ear to y 183 for the (372, 177) hole, x >= 364.5 clear of the wing screw tip (360, 178)
    riser = box(360.0, 382.0, 136.0, 136.0 + t, zf, 12.67)
    tab = box(360.0, 382.0, 110.0, 136.0 + t, 12.67, 12.67 + t)
    w = foot.union(riser).union(tab)
    w = bend_fillet(w, xsel(136.0 + t, zf, 360.0, 382.0), xsel(136.0, -40.0, 360.0, 382.0), R, t, 'FB foot-riser')
    w = bend_fillet(w, xsel(136.0, 12.67, 360.0, 382.0), xsel(136.0 + t, 12.67 + t, 360.0, 382.0), R, t, 'FB riser-tab')
    for x, y in G.SCREWS['FB_once']: w = w.cut(cyl(x, y, G.M5_CLEAR_R, -45, -30))
    for x, y in G.SCREWS['T'][1:]: w = w.cut(cyl(x, y, G.M4['tap'] / 2, 0, 30))   # 2026-12-06: TI front M4 -> SCS tap in the FB tab
    w = w.cut(cq.Workplane('XZ', origin=(0, 150, 0)).center(371.0, -10.0).circle(G.M4['tap'] / 2).extrude(20))   # 2026-12-06 USER (spare holes on inner brackets): spare SCS M4 tap in the riser
    return w   # 2026-12-01: no TI screw into the FB tab any more (TPU band holds the TI front)

def _cam_frame():
    """camera frame: bend line B (x, z) of the bracket, u = up-forward along the plate (50 deg above horizontal), n = plate normal = camera axis
    (forward, 40 deg down). Board centre on the plate centreline at u = 22, offset n = t + standoff."""
    c = G.CAM; th = math.radians(c['tilt'])
    n = cq.Vector(math.cos(th), 0, -math.sin(th)); u = cq.Vector(math.sin(th), 0, math.cos(th))
    B = cq.Vector(c['bend'][0], 0, c['bend'][1])
    return B, u, n

def camera_kit():
    """2026-11-30 overhead stereo mount (see g2.py MAST / GUSSET_A / CAM): mast (web on the bar rear face + C flanges + top tab), 2 gussets,
    camera bracket (L, one bend, one free corner), Waveshare AR0144 stereo board model, printed hood, USB cable."""
    m = G.MAST; c = G.CAM; t = m['t']; xw1 = m['web_x1']; xw0 = xw1 - t; ztop = m['z'][1]
    # KIT_mast (2026-12-01, user option A): ONE 5052 .125 bent channel. Web on the bar rear face; 2 flanges bent FORWARD (vertical bend axes) over
    #   the bar top; 2 feet folded OUTWARD off the flange bottom edges (bend axes along x) onto the bar top. Sharp corners here (Onshape sheet metal adds
    #   the bend radii); reliefs where the flange bends meet the wider lower web and the foot bends.
    hy, hl, fz0, fz1, rl = m['hy'], m['hy_low'], m['flange_z'][0], m['flange_z'][1], m['relief']
    R = G.SHEET[0.125]['R']; ht = hy - t - R - 1.0                               # web above the flange tops: narrowed out of the bend zones (relief)
    # 1) the clean U prism (web + 2 flanges, dz fz0..fz1) gets its 2 real vertical bends FIRST (fillets on a plain prism)
    U_ = box(xw0, xw1, -hy, hy, fz0, fz1)
    for s_ in (1, -1): U_ = U_.union(box(xw1 - 0.01, xw1 + m['depth'], *sorted((s_ * (hy - t), s_ * hy)), fz0, fz1))
    for s_ in (1, -1): U_ = bend_fillet(U_, vsel(xw1, s_ * (hy - t), fz0, fz1), vsel(xw0, s_ * hy, fz0, fz1), R, t, f'mast flange {s_:+d}')
    # 2) narrow upper web (out of the bend zones) + wide lower web on the bar rear face, relief slots at the flange-bend ends
    ma = U_.union(box(xw0, xw1, -ht, ht, fz1 - 0.01, ztop)).union(box(xw0, xw1, -hl, hl, m['z'][0], fz0 + 0.01))
    f = m['foot']
    for s_ in (1, -1):
        ma = ma.cut(box(xw0 - 1, xw1 + 1, *sorted((s_ * (hy - t - R - 0.01), s_ * (hy + rl))), fz0 - rl, fz0 + 0.01))   # relief slot: flange bend vs lower web
        ma = ma.cut(box(xw1 + R + 0.5, f['x'][0], *sorted((s_ * (hy - t - 1), s_ * (hy + 1))), fz0 - 1, fz0 + t + R + 0.5))   # flange bottom relief over x < foot start
    # 3) feet folded outward off the flange bottoms (bend along x), no flare inside the bend zone
    for s_ in (1, -1):
        y2, y3 = sorted((s_ * (hy - 0.01), s_ * f['y'][1]))
        h_ = box(f['x'][0], f['x'][1], y2, y3, fz0, fz0 + t).cut(box(xw1 + m['depth'], f['x'][1] + 1, *sorted((s_ * (hy - 1), s_ * (hy + R + 1.5))), fz0 - 1, fz0 + t + 1))
        ma = ma.union(h_)
        ma = bend_fillet(ma, xsel(s_ * hy, fz0 + t, f['x'][0], xw1 + m['depth']), xsel(s_ * (hy - t), fz0, f['x'][0], xw1 + m['depth']), R, t, f'mast foot {s_:+d}')
        ma = ma.cut(cyl(f['m8'][0], s_ * f['m8'][1], G.M8_CLEAR_R, -5, 10))
        # LP taps: unused since 12-16, kept to match the ordered file (lead plate dropped from V2, main 12-15 night)
        for x4, y4 in ((294.0, 44.0), (294.0, 56.0)):                     # 12-15 night: the lead-plate M4 taps (ledge/lead_plate.py M4_FOOT, REVIEW_a2a6 X1) were missing from the source
            ma = ma.cut(cyl(x4, s_ * y4, G.M4['tap'] / 2, -5, 10))                         # d9.0 -> lift top-slot T-nut
    # 12-15 night reviewer K1 (Onshape 'k1 web' / 'k1 foot', version 91e7e689): now carried by g2.MAST (hy_low 38.5, foot x0 271); the extra cuts here were removed.
    hole = lambda y_, z_, r_: cq.Workplane('YZ', origin=(xw0 - 1, 0, 0)).center(y_, z_).circle(r_).extrude(t + 2)
    for dz, yy in m['m8']:
        for s_ in (1, -1): ma = ma.cut(hole(s_ * yy, dz, G.M8_CLEAR_R))                           # d9.0 -> lift rear-slot T-nuts
    for y_, z_ in m['br_m5']:
        for s_ in (1, -1): ma = ma.cut(hole(s_ * y_, z_, G.M4['clear'] / 2))              # d4.5: camera bracket M4 from behind
    sp = m.get('spare')                                                                    # 2026-12-02 USER: spare holes for 3D-printed add-ons
    if sp:
        for z_ in sp['dz']:
            for y_ in sp['y']: ma = ma.cut(hole(y_, z_, sp['d'] / 2))
    cs = m.get('cable_slot')                                                               # 2026-12-02: USB lead entry slot through the web
    if cs:
        sl = box(xw0 - 1, xw1 + 1, -cs['hy'], cs['hy'], cs['dz'][0], cs['dz'][1]).edges('|X').fillet(cs['hy'] - 0.01)
        ma = ma.cut(sl)
    gus = None; ang = None                                                                 # 2026-12-01: merged into the channel
    # KIT_bracket: VERTICAL leg on the web front face (x xw1 .. xw1 + ct, dz leg_z0 .. bend), 40 deg bend to the plate along u
    B, u, n = _cam_frame(); pl, pw = c['plate']; ct = c['t']
    # one closed side profile (x, z) extruded along y: leg back face on the web front (x xw1), plate front face through B along u, sharp bend
    #   (Onshape adds the real R); nothing behind x xw1 (2026-11-30: the old plate ran 6 below B, back to x 254)
    import numpy as _np
    Bv = _np.array([B.x, B.z]); uv = _np.array([u.x, u.z]); nv = _np.array([n.x, n.z])
    Cf = Bv + uv * (xw1 + ct - B.x) / u.x; Pb = Bv - ct * nv; Cb = Pb + uv * (xw1 - Pb[0]) / u.x; E1 = Bv + pl * uv; E2 = E1 - ct * nv
    prof = [(xw1, c['leg_z0']), (xw1 + ct, c['leg_z0']), tuple(Cf), tuple(E1), tuple(E2), tuple(Cb)]
    hleg = cq.Workplane('XZ').polyline([tuple(map(float, q)) for q in prof]).close().extrude(-pw / 2).union(
           cq.Workplane('XZ').polyline([tuple(map(float, q)) for q in prof]).close().extrude(pw / 2))
    hleg = bend_fillet(hleg, xsel_y(Cf), xsel_y(Cb), G.SHEET[0.187]['R'], ct, 'camera bracket 40 deg')   # inner = front (Cf), outer = back (Cb)
    for s_ in (1, -1): hleg = hleg.cut(box(xw1 - 1, xw1 + ct + 1, *sorted((s_ * m['leg_hy'], s_ * 60.0)), c['leg_z0'] - 1, m['flange_z'][1] + 3.0))   # leg narrowed beside the mast flanges (dz <= 428)
    for y_, z_ in m['br_m5']:
        for s_ in (1, -1): hleg = hleg.cut(cq.Workplane('YZ', origin=(xw1 - 1, 0, 0)).center(s_ * y_, z_).circle(G.M4['tap'] / 2).extrude(ct + 2))   # 2026-12-01: SCS M4 tap (M5 = 0.95 D in .187), 2 x M4x8 from behind the web
    # explicit construction with workplanes on the camera frame (robust): plane origin B, xDir = y, normal = n
    bc = c['bc']                                                                           # board centre along u (35: features >= 1/2 die from the bend)
    pln = cq.Plane(origin=(B.x, 0, B.z), xDir=(0, 1, 0), normal=(n.x, n.y, n.z))
    W = lambda: cq.Workplane(pln)
    plate_w = hleg                                                                          # (plate is part of the profile above)
    for sy in (-1, 1):
        for su in (-1, 1): plate_w = plate_w.cut(W().workplane(offset=-ct - 1).center(sy * c['holes'][0] / 2, bc + su * c['holes'][1] / 2).circle(1.30).extrude(ct + 2))
    # 12-15 review A4 + electrical (Waveshare AR0144 drawing: USB-C on the board back, centred on the 66 side, mouth at the u 20 edge; RA head 12 x 7 runs u ~12..21):
    #   the old window (y 2..16, u 13..23) sat in the 40 deg bend's die zone AND cut the plug head at y 2. Now a RELIEF SLOT through the bend, y -7..7, from u 21
    #   down through the bend into the leg to dz 429 (12 below the bend, 17 above the leg M4 taps at dz 412; ligament to the taps (y +-15, d3.41) 6.3).
    #   Bend splits into 2 x 29 long segments either side (was 72 full width).
    # 12-15 REVIEW_a2a6 S1 (Onshape 'a4 slot', version 480de093): slot 16 wide (y -8..8) and plate end u 25 (22 past the inner tangent; plug mouth u ~20 + RA overmold <= 14 wide):
    #   leg ligament to the M4 taps 5.3, bend 2 x 28, slot ends 16.9 / 24.9 flat from the bend centreline.
    plate_w = plate_w.cut(W().workplane(offset=-ct - 1).center(0.0, 5.0).rect(16.0, 40.0).extrude(ct + 2))          # u -15 .. 25 on the plate plane (was 14 wide, to u 21)
    plate_w = plate_w.cut(box(xw1 - 1, xw1 + ct + 1, -8.0, 8.0, 429.0, c['bend'][1] + 10.0))   # leg part of the slot (dz 429 .. past the bend)
    bracket = plate_w
    so = c['standoff']; bt = c['board'][2]
    board = W().workplane(offset=so).center(0, bc).rect(c['board'][0], c['board'][1]).extrude(bt)
    try: board = board.edges('|Z').fillet(2.0)
    except Exception: pass
    for sy in (-1, 1):
        for su in (-1, 1): board = board.cut(W().workplane(offset=so - 1).center(sy * c['holes'][0] / 2, bc + su * c['holes'][1] / 2).circle(1.6).extrude(bt + 2))
    for sy in (-1, 1):                                                                      # 2 lens holders 13.1 sq + d14 barrels to the 17.72 front depth
        yl = sy * c['base'] / 2
        board = board.union(W().workplane(offset=so + bt).center(yl, bc).rect(13.1, 13.1).extrude(c['depth'] - bt - 5.0))
        board = board.union(W().workplane(offset=so + c['depth'] - 5.0).center(yl, bc).circle(7.0).extrude(5.0))
    # 2026-12-16 (main / mechanical reviewer): no loose spacers any more: 4 spacer bosses d6.0 printed on the hood flange (below, in the hood)
    usb = W().workplane(offset=-10.0).center(0.0, bc - 19.5).rect(13.0, 9.0).extrude(19.0)   # 12-15 REVIEW_bs1_s2: CONSERVATIVE right-angle USB-C head envelope y +-6.5 (13 = max head that passes the 16 metal slot at 1.5 a side), u 11..20, w -10..9 (a real head sticks out past the board back to w ~8.9); buy spec: C end, up/down angle, head <= 13 wide, <= 8 thick
    # 2026-12-04: the lead proxy follows the DOCUMENTED route (was a straight rod inside the channel from dz -30: it ran through the solid crossbar top
    #   under the deck, and the real route crossed MB / TI behind the web): up the web REAR face from dz -27, through the TI notch, through the web slot
    #   (dz 60..78), then up inside the channel on the centreline.
    ud = G.MAST_DECK['usb']; ur = ud['d'] / 2; xr = xw0 - ud['off'] - ur; zs = sum(m['cable_slot']['dz']) / 2; xc_ = xw1 + 7.0
    rg = reg_clamshell() if G.REG['on'] else {}
    if rg:   # 2026-12-04 r4: every bend at R 18 (placeholder static radius): S-bend through the web slot, y jog 0 -> -5 below the PS11 carrier, straight into the clamshell
        D = G.REG; zc_ = D['z']; hz_ = D['hz']; tl = D['tongue']['l']; xk = xw1 + D['cable']['X']; yk = D['cable']['y']; zin = D['cav'][1] + 1.5; Rb = ud['R']
        pa = (xr, 0.0, -27.0); pb_ = (xr, 0.0, ud['slot_start']); arcs1, pc = _sbend(pb_, (1, 0), xk - xr, Rb); pd = (xk, 0.0, ud['jog_start']); arcs2, pe = _sbend(pd, (0, -1), yk, Rb)
        cab = _lead([(pa, pb_)] + arcs1 + [(pc, pd)] + arcs2 + [(pe, (xk, -yk, zc_ - zin))], ur)
        cab = cab.union(_rod((xk, yk, zc_ + zin), (xk, yk, zc_ + hz_ + tl), ur)).union(_rod((xk, yk, zc_ + hz_ + tl), (xc_, yk, zc_ + hz_ + tl + 3.0), ur))
        cab = cab.union(cyl(xc_, yk, ur, zc_ + hz_ + tl + 3.0, ztop - 10.0))   # the camera tail stays at y +5 (the plug is at y -6.5..6.5 since 12-15), x as before beside the bracket leg
    else:
        Rb = ud['R']; pa = (xr, 0.0, -27.0); pb_ = (xr, 0.0, ud['slot_start']); arcs1, pc = _sbend(pb_, (1, 0), xc_ - xr, Rb)   # EC2: no clamshell: S-bend through the web slot at R 18, then straight up the channel
        cab = _lead([(pa, pb_)] + arcs1 + [(pc, (xc_, 0.0, ztop - 10.0))], ur)
    # hood: printed shell round the board, front open; walls 2 mm, 4 mm off the board edges, front edge 3 mm behind the lens fronts
    hw, hh, hd = c['board'][0] / 2 + 6.0, c['board'][1] / 2 + 6.0, so + c['depth'] - 3.0
    hood = W().workplane(offset=0.05).center(0, bc).rect(2 * hw, 2 * hh).extrude(hd).cut(W().workplane(offset=-0.01).center(0, bc).rect(2 * hw - 4.0, 2 * hh - 4.0).extrude(hd + 1))
    hood = hood.union(W().workplane(offset=0.05).center(0, bc).rect(2 * hw, 2 * hh).extrude(1.95).cut(W().workplane(offset=-1).center(0, bc).rect(c['board'][0] - 6.0, c['board'][1] - 4.0).extrude(4)))   # back flange (its 4 spacer bosses clamped under the board)
    for sy in (-1, 1):      # 2026-12-16: 4 spacer bosses d6.0 from the flange back (w 0.05) to the board back (w so = 6.0); they close the window-corner notches (Onshape 'hb boss')
        for su in (-1, 1): hood = hood.union(W().workplane(offset=0.05).center(sy * c['holes'][0] / 2, bc + su * c['holes'][1] / 2).circle(3.0).extrude(so - 0.05))
    for sy in (-1, 1):      # bores d3.4 through flange + boss (M3x12 clearance; Onshape 'hb bore')
        for su in (-1, 1): hood = hood.cut(W().workplane(offset=-1).center(sy * c['holes'][0] / 2, bc + su * c['holes'][1] / 2).circle(1.7).extrude(so + 2.0))
    hood = hood.cut(W().workplane(offset=-1).center(0.0, bc - 17.0).rect(16.0, 10.0).extrude(4))      # 12-15 S2: y 0, 16 wide (= bracket slot)
    hood = hood.cut(W().workplane(offset=-1).center(0.0, bc - 17.0).rect(20.0, 12.0).extrude(11.5))   # cable notch in the hood's bottom wall (12-15 S2-1: y +-10, up to w 10.5; Onshape tail 's2b hood')
    try: hood = hood.faces(cq.selectors.DirectionMinMaxSelector(n, True)).edges().fillet(0.9)          # 2026-11-30: tidy rounded mouth lip (no pane)
    except Exception: pass
    # 2026-11-30 (coordinator: no view of the inside through the camera opening): MASK = black PETG lens-tunnel face plate on the board FRONT,
    #   clamped under the 4 board screws (M3x10 instead of M3x8), 2 x 14 sq holes round the 13.1 lens holders, 0.4 off the hood walls all round,
    #   0.8 relief under it except 7 mm pads at the holes. Through the hood mouth only the mask, the lens holders / lenses and the black hood show.
    mt, mr = 1.5, 0.8; mx, my = hw - 2.0 - 0.4, hh - 2.0 - 0.4
    mask = W().workplane(offset=so + bt).center(0, bc).rect(2 * mx, 2 * my).extrude(mt)
    rel = W().workplane(offset=so + bt).center(0, bc).rect(2 * mx - 2, 2 * my - 2).extrude(mr)
    for sy in (-1, 1):
        for su in (-1, 1): rel = rel.cut(W().workplane(offset=so + bt).center(sy * c['holes'][0] / 2, bc + su * c['holes'][1] / 2).rect(7.0, 7.0).extrude(mr))
    mask = mask.cut(rel)
    mask = mask.cut(W().workplane(offset=7.0).center(0.0, 16.75).rect(20.0, 9.5).extrude(2.6))      # 12-15 S2-2: bottom-edge notch y +-10 back to u 21.5 (1.5 past the head envelope) for the USB-C head (Onshape tail 's2b mask')
    for sy in (-1, 1):
        mask = mask.cut(W().workplane(offset=so + bt - 1).center(sy * c['base'] / 2, bc).rect(14.0, 14.0).extrude(mt + 2))
        for su in (-1, 1): mask = mask.cut(W().workplane(offset=so + bt - 1).center(sy * c['holes'][0] / 2, bc + su * c['holes'][1] / 2).circle(1.7).extrude(mt + 2))
    # 2026-12-01 smoothing audit: the 14 mm square deck-top boot (sharp top edges, 0.3 / 0.9 gap) is replaced by the FLUSH TPU mast boot MB
    #   (mast_boot(), a sleeve part): the deck stays one continuous surface round the mast.
    kit = dict(mast=ma, bracket=bracket, camera=board, hood=hood, mask=mask, usb=usb.union(cab))   # 2026-12-01: no gussets / angles
    if G.PS11['on']: kit.update(ps11_carrier())                                             # 2026-12-04 r4: psbase, ps11, psscrews
    kit.update(rg)                                                                          # 2026-12-04: regbase, reglid, reg, regscrews
    return kit

# 2026-12-04 USER REVIEW ("MB mast boot: this part has no way of being assembled"): blank_plug() (PL: press fit + 4 snap ribs) and mast_boot() (MB: zero-gap
#   TPU plate, grip fit, no fasteners) are DELETED. MB could only go on by sliding 410 mm down the mast from its top end with zero clearance (its
#   mast-shaped cut is a closed U: it cannot go on sideways), nothing held or supported it at deck height, its d8 cable hole sat over the solid bar top
#   while the real lead crossed the deck behind the web through solid MB / TI, and it trapped the cable anchors. Replaced by the TI opening itself
#   (mast_opening(): channel outline + 2.0 + USB notch, channel mouth open). Old code: out/sleeve2_pre_mastslot.py.txt.

def cam_frustum():
    c = G.CAM; B, u, n = _cam_frame(); so = c['standoff']; bc = c['bc']
    t = math.radians(c['tilt']); ax = n; up = u; yv = cq.Vector(0, 1, 0)
    o = B + n * (so + c['depth']) + u * bc
    th, tv = math.tan(math.radians(c['fov'][0] / 2)), math.tan(math.radians(c['fov'][1] / 2))
    def ring(d, e):
        return cq.Wire.makePolygon([o + ax * d + yv * (sh * (th * d + c['base'] / 2 + e)) + up * (sv * (tv * d + 4 + e)) for sh, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))], close=True)
    return cq.Workplane().add(cq.Solid.makeLoft([ring(0.0, 0.0), ring(c['reach'], 0.0)]))

def grooves():
    """one even 1.5 mm wide x 1 mm deep shadow line along every joint between two printed sleeve parts (tight butt behind it)."""
    g = []; H, h = 0.75, 1.0
    for s_ in (1, -1):
        def yb(a, b): return tuple(sorted((s_ * a, s_ * b)))
        X = G.X_REAR_SPLIT                                                   # collar side | rear piece
        g += [box(X - H, X + H, *yb(G.CU['hy'] - h, 175), G.Z_BELT - 5, 30), box(X - H, X + H, *yb(G.CO['hy'] - h, 175), -260, G.Z_BELT + 5),
              box(X - H, X + H, *yb(G.CUI_HY, 175), G.ZT - h, 30)]
        X = G.COLLAR_X1                                                      # collar | band
        g += [box(X - H, X + H, *yb(G.CU['hy'] - h, 175), G.ZSEAM, 30), box(X - H, X + H, *yb(G.CI['hy'] - 2, 175), G.ZT - h, 30)]
        g += [box(G.KEEL_X0 - H, G.KEEL_X0 + H, *yb(G.CO['hy'] - h, 175), -260, G.ZSEAM)]   # collar skirt | keel
        g += [box(G.X_WING, 395, *yb(179.0 - H, 179.0 + H), G.ZW - h, G.ZW + h)]   # keel cove | wing underside
        g += [box(G.J1X - H, G.J1X + H, *yb(140.0, 330.0), G.ZT - h, 30), box(G.J1X - H, G.J1X + H, *yb(G.HY_END - h, 330.0), 5, 30)]   # cap rear | front
        g += [box(207.0, 383.0, *yb(140.0, 141.5), G.ZT - h, 30)]             # cap | deck (groove on the printed side)
        for X in (226.0, 372.0): g += [box(X - H, X + H, *yb(G.HY_END - 6, 330.0), 5, 30)]   # cap tab | band notch
    g += [box(G.COL['x1'], G.COLLAR_X1, -H, H, G.ZT - h, 30), box(G.COLLAR_X1 - 1.5, G.COLLAR_X1, -146, 146, G.ZT - h, 30)]   # collar halves (y 0), strip | deck
    g += [box(380.0, 395.0, -H, H, G.ZT - h, 30), box(G.X_FRONT - h, 395.0, -H, H, G.ZSEAM, 30)]                           # band L | R (front)
    g += [box(G.X_FRONT - h, 395.0, -H, H, -150, G.ZSEAM), prism_xz([(G.KEEL_X0 - 5, -260), (395, -260), (395, -133.5), (235, -133.5), (183, -222.55), (G.KEEL_X0 - 5, -222.55)], -H, H)]   # keel L | R
    ring = front_plan(G.ZSEAM - H, G.ZSEAM + H).cut(front_plan(G.ZSEAM - 5, G.ZSEAM + 5, d=h))                            # band | hull, round the front volume
    g.append(ring)
    return g

RHO = dict(TPU=0.70, PETG=0.75, acrylic=1.19, Al=2.68, rubber=1.2)
def parts(v='B', dive=True, stereo=True):
    ch = collar_side(); cr = collar_rear(); bh = band_half(); ti = T_inner(stereo); tr, tf = TC_quads(); sb = SB_half()
    kc, wl, wr = hull(v)
    P = [('CL collar side L', 'tpu', 'PETG', ch, (0, 90, 0)), ('CR collar side R', 'tpu', 'PETG', mirror(ch), (0, -90, 0)),
         ('CB collar rear piece', 'tpu', 'PETG', cr, (-160, 0, 0)),
         ('BL band L', 'tpu', 'TPU', bh, (0, 160, 0)), ('BR band R', 'tpu', 'TPU', mirror(bh), (0, -160, 0)),
         ('TI top inner (WHITE acrylic, SendCutSend White 2447)', 'sheet', 'acrylic', ti, (0, 0, 160))] + [   # 2026-12-04: MB / PL deleted

         ('KL hull keel L ' + v, 'pod', 'PETG', kc.intersect(box(0, 500, 0, 400, -400, 100)), (0, 30, -220)),
         ('KR hull keel R ' + v, 'pod', 'PETG', kc.intersect(box(0, 500, -400, 0, -400, 100)), (0, -30, -220)), ('WL hull wing L', 'pod', 'PETG', wl, (0, 120, -160)), ('WR hull wing R', 'pod', 'PETG', wr, (0, -120, -160))]
    for side, tag in (() if G.ARM_MODULE['on'] else ((1, 'L'), (-1, 'R'))):   # 2026-12-02: caps -> arm module deck MD (arm_b module_mount.md)
        a_, b_ = (tr, tf) if side > 0 else (mirror(tr), mirror(tf))
        P += [(f'TC{tag}r cap rear', 'tpu', 'PETG', a_, (-110, 0, 40)), (f'TC{tag}f cap front', 'tpu', 'PETG', b_, (110, 0, 40))]
    P = [p for p in P if p]
    cut = []   # 2026-12-01 smoothing pass (user): NO shadow-line grooves any more; tight butt / lapped joints, continuous surfaces (grooves() kept for reference)
    sbs = sb.union(mirror(sb)); bands = bh.union(mirror(bh))
    out = []
    for nm, key, mat, w, ex in P:
        if mat in ('PETG', 'TPU'):
            for c in cut: w = w.cut(c)
        if nm[:2] in ('CB', 'KL', 'KR'): w = w.cut(sbs)        # 2026-11-29 overlap check: pocket round the SB spine end (CB) / jog (keel rear wall)
        if nm[:2] in ('WL', 'WR'): w = w.cut(bands)            # wing ribs trimmed to the band (74.7 mm3 overlap)
        out.append((nm, key, mat, w, ex))
    P = out
    # 2026-12-05 R3 (covers design owner): TP pads DELETED (they were held by VHB = adhesive rule; a screw needs new lift holes). TI spans SB -> band
    #   without them: 200 N lean lands TI on the crossbar top after <= 17.5 mm, acrylic 22 MPa there vs 110 short-term (DESIGN_NOTES 2026-12-05 R3).
    gp = None
    for x in (-40.0, 20.0, 60.0):   # review MA-4: 0.5 UHMW glide tape. 2026-12-02 (F30): x 80 -> 60, off the column C1b wrap-tie heads at x 86 (flange to 80.1)
        for s_ in (1, -1):
            g_ = box(x - 12.0, x + 12.0, *sorted((s_ * G.CI['hy'], s_ * (G.CI['hy'] - 0.5))), G.ZC_BOT + 5.0, G.ZC_BOT + 30.0)
            gp = g_ if gp is None else gp.union(g_)
    gp = gp.union(box(G.CI['x0'], G.CI['x0'] + 0.5, -12.0, 12.0, G.ZC_BOT + 5.0, G.ZC_BOT + 30.0))               # + one on the CB rear wall
    # 2026-12-06 (freeze packet section 4 side finding, main ruling option A): the bought GP "UHMW tape" was adhesive-backed (no-adhesive rule).
    #   GP DELETED; the same 7 pads (24 x 25 x 0.5) are now PRINTED glide bumps, part of CL (3, +Y), CR (3, -Y) and CB (1, rear wall). No hardware.
    def _sh(o): return o.val() if hasattr(o, 'val') else o
    own = {'CL': lambda b: b.ymin > 100, 'CR': lambda b: b.ymax < -100, 'CB': lambda b: b.xmax < -100}
    pads = _sh(gp).Solids(); P2 = []
    for (nm, key, mat, w, ex) in P:
        tag = nm.split()[0]
        if tag in own:
            mine = [q for q in pads if own[tag](q.BoundingBox())]
            w = _sh(w)
            for q in mine: w = w.fuse(q)
            w = cq.Workplane("XY").add(w.clean())   # 2026-12-06: back to a Workplane (pair_overlap3 / verify_pen2 / export call w.val())
        P2.append((nm, key, mat, w, ex))
    P = P2
    if G.ARM_MODULE['on']:   # 2026-12-04: G0 snap bushings (bought) + the printed H0 strain-relief collars under them
        hc = h0_collar()
        P += [('G0 lead bushings x2 (bought, Heyco SB 875-10 nylon snap bushing, 7/8 hole, ID 15.9)', 'rubber', 'rubber', g0_bushings(), (0, 0, 200)),
              ('HCa H0 collar halves -x x2 (black PETG, M2 pilots)', 'rubber', 'PETG', hc['a'], (0, 0, -40)), ('HCb H0 collar halves +x x2 (black PETG)', 'rubber', 'PETG', hc['b'], (0, 0, -40)),
              ('HCs H0 collar screws 4 x ISO 4762 M2x8', 'alu', 'Al', hc['screws'], (0, 0, -40))]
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
