"""Purchased parts of the lift module, placed in the robot frame.
Vendor STEPs (rail profile, HGH20CA, BK12, BF12, chain link) are loaded as data; screw, nut, housing, motor, coupler,
extrusions, switch and ToF board are modelled from the published dimensions in params_lift.py."""
import functools
import math

import cadquery as cq

import params_lift as P
from lib import V, box, cyl, poly_prism, extrusion, cut_holes, comp, fuse

from cqw import vendor


@functools.lru_cache(None)
def _step(path):
    return vendor.load_step(path)


# ------------------------------------------------------------------ uprights + crossbar
@functools.lru_cache(None)
def upright(side):
    s = extrusion(int(P.UPR_DX // P.P40), int(P.UPR_DY // P.P40), P.COL_L, 'Z')
    return s.translate(V(P.COLUMN_X, side * P.UPRIGHT_Y, P.COL_Z0))


def bar_hole_xy():
    return [(x, sy * yr) for x in P.BAR_SCREW_X for sy in (-1, 1) for yr in P.SEAT_ROWS_Y]


@functools.lru_cache(None)
def crossbar0():
    """4080 slot-8 extrusion laid flat (80 along X, 40 tall), top face at dz = 0. Cut to length only: the arm stools use
    T-nuts in the two top slots, the carriage seat uses T-nuts in the two bottom slots."""
    s = extrusion(2, 1, P.CROSSBAR_L, 'Y')            # local X = 80 mm side -> world X, local Y (40) -> world -Z
    return s.translate(V(P.CROSSBAR_X, -P.CROSSBAR_L / 2, -P.BAR_H / 2))


# ------------------------------------------------------------------ rail + blocks (vendor frame: X across, Y along, Z up from the rail base)
def _to_front_face(s):
    """vendor (X, Y, Z) -> world (Y, Z, X): 120 deg about (1,1,1)."""
    return s.rotate(V(0, 0, 0), V(1, 1, 1), 120)


def rail_hole_z(used_only=False):
    n = int((P.RAIL_L - 2 * P.RAIL_END) // P.RAIL_PITCH) + 1
    zs = [P.RAIL_Z0 + P.RAIL_END + i * P.RAIL_PITCH for i in range(n)]
    if used_only:
        zs = [z for i, z in enumerate(zs) if i % P.RAIL_SCREW_EVERY == 0 or i == n - 1]
    return zs


@functools.lru_cache(None)
def _rail0():
    src = _step(P.RAIL_STEP)
    slab = src.intersect(box(-20, 20, 45, 46, -5, 30))          # hole-free slice of the real profile (holes at 20 + 60 n)
    face = [f for f in slab.Faces() if abs(f.Center().y - 45) < 1e-6 and f.geomType() == 'PLANE'][0]
    r = cq.Solid.extrudeLinear(face, V(0, P.RAIL_L, 0)).translate(V(0, -45, 0))
    n = int((P.RAIL_L - 2 * P.RAIL_END) // P.RAIL_PITCH) + 1
    tools = [cyl((0, P.RAIL_END + i * P.RAIL_PITCH, -1), 'Z', P.RAIL_HOLE_D, 30).fuse(cyl((0, P.RAIL_END + i * P.RAIL_PITCH, P.RAIL_H - P.RAIL_CBORE_H), 'Z', P.RAIL_CBORE_D, 20)) for i in range(n)]
    return _to_front_face(r.cut(*tools))


def rail(side):
    return _rail0().translate(V(P.XF, side * P.UPRIGHT_Y, P.RAIL_Z0))


@functools.lru_cache(None)
def _block0():
    return _to_front_face(_step(P.BLOCK_STEP).translate(V(0, -P.BLOCK_CY, 0)))


def block(side, dz):
    """HGH15CA on the rail of upright `side`, centre at carriage dz; grease nipple points down."""
    return _block0().translate(V(P.XF, side * P.UPRIGHT_Y, dz))


# ------------------------------------------------------------------ screw supports (vendor: X across, Y up from base, Z axial)
@functools.lru_cache(None)
def bk12():
    s = _step(P.BK_STEP).rotate(V(0, 0, 0), V(0, 1, 0), 180)      # locknut (vendor +Z) down; base toward -Y on the support plate
    return s.translate(V(P.SCREW_X, P.SCREW_Y - P.BK_CH, P.Z_BK))


@functools.lru_cache(None)
def bf12():
    """Face-mounted under the top cap plate (same orientation as BK12)."""
    c = _step(P.BF_STEP).translate(V(P.SCREW_X, P.SCREW_Y - P.BK_CH, P.Z_BF))
    keep = [x.fix() for x in c.Solids() if x.Volume() > 100.0]                 # rev 5.2c (gaps audit): drop the bearing balls (one exported as a malformed solid); internal, not visible
    return cq.Compound.makeCompound(keep)


def bf_face_holes():
    return [(P.SCREW_X + sx * 23.0, P.SCREW_Y - P.BK_CH + h) for sx in (-1, 1) for h in (7.0, 25.0)]


# ------------------------------------------------------------------ ball screw, nut, housing, coupler, motor
@functools.lru_cache(None)
def screw():
    c = (P.SCREW_X, P.SCREW_Y)
    parts = [cyl((*c, P.Z_STUB0), 'Z', P.STUB_D, P.STUB_L),
             cyl((*c, P.Z_STUB0 + P.STUB_L), 'Z', P.FIX_JOURNAL_D, P.FIX_JOURNAL_L),
             cyl((*c, P.Z_THREAD0), 'Z', P.SCREW_D, P.THREAD_L),
             cyl((*c, P.Z_THREAD1), 'Z', P.FLOAT_D, P.FLOAT_L)]
    return fuse(*parts)


NUT_HOLE_ANGLES = (45, 90, 135, 225, 270, 315)     # Sorotec 16H housing: 6 x M5 on PCD 38, 90 deg between the pairs next to each flat


@functools.lru_cache(None)
def nut0():
    """Nut at carriage dz = 0 (housing centre at HSG_DZ). Flange under the housing when NUT_FLANGE_DOWN."""
    c = (P.SCREW_X, P.SCREW_Y)
    sgn = -1 if P.NUT_FLANGE_DOWN else 1
    zf = P.HSG_DZ + sgn * P.HSG_L / 2                               # housing face the flange seats on
    fl = cyl((*c, zf), (0, 0, sgn), P.NUT_FLANGE_D, P.NUT_FLANGE_T)
    fl = fl.intersect(box(c[0] - P.NUT_FLATS / 2, c[0] + P.NUT_FLATS / 2, c[1] - 30, c[1] + 30, zf - 20, zf + 20))   # flats parallel to the plate
    body = cyl((*c, zf + sgn * P.NUT_FLANGE_T), (0, 0, -sgn), P.NUT_BODY_D, P.NUT_L)
    n = fuse(fl, body).cut(cyl((*c, zf - 100), 'Z', P.SCREW_D + 0.02, 200))
    holes = []
    for i in range(P.NUT_HOLES):
        a = math.radians(NUT_HOLE_ANGLES[i])
        holes.append(((c[0] + P.NUT_BC / 2 * math.cos(a), c[1] + P.NUT_BC / 2 * math.sin(a), zf), 'Z', P.NUT_HOLE_D))
    return cut_holes(n, holes)


def nut_hole_xy():
    return [(P.SCREW_X + P.NUT_BC / 2 * math.cos(math.radians(a)), P.SCREW_Y + P.NUT_BC / 2 * math.sin(math.radians(a))) for a in NUT_HOLE_ANGLES]


def nut_extent():
    sgn = -1 if P.NUT_FLANGE_DOWN else 1
    zf = P.HSG_DZ + sgn * P.HSG_L / 2
    a, b = zf + sgn * P.NUT_FLANGE_T, zf + sgn * P.NUT_FLANGE_T - sgn * P.NUT_L
    return min(a, b), max(a, b)


@functools.lru_cache(None)
def housing0():
    """16H nut housing at carriage dz = 0: base on the carriage plate back face, chamfers on the far corners."""
    x1 = P.PLATE_BACK_X; x0 = x1 - P.HSG_H
    y0, y1 = P.SCREW_Y - P.HSG_W / 2, P.SCREW_Y + P.HSG_W / 2
    ch = P.HSG_CHAMFER
    prof = [(x1, y0), (x1, y1), (x0 + ch, y1), (x0, y1 - ch), (x0, y0 + ch), (x0 + ch, y0)]
    h = poly_prism(prof, 'XY', P.HSG_DZ - P.HSG_L / 2, P.HSG_L)
    h = h.cut(cyl((P.SCREW_X, P.SCREW_Y, P.HSG_DZ - 50), 'Z', P.NUT_BODY_D + 0.02, 100))
    taps = [cyl((x1 - P.HSG_TAP_DEPTH, P.SCREW_Y + sy * P.HSG_BASE_B / 2, P.HSG_DZ + sz * P.HSG_BASE_L2 / 2), 'X', 4.2, P.HSG_TAP_DEPTH + 1)
            for sy in (-1, 1) for sz in (-1, 1)]
    sgn = -1 if P.NUT_FLANGE_DOWN else 1                                # rev 5.2q (hole_reg): the ball-nut flange's M5 taps in the housing end face
    zf = P.HSG_DZ + sgn * P.HSG_L / 2                                   # (were not modelled: the nut screws cut solid metal); 4.2 x HSG_TAP_DEPTH, blind
    taps += [cyl((x, y, zf - sgn * P.HSG_TAP_DEPTH), (0, 0, sgn), 4.2, P.HSG_TAP_DEPTH + 1) for x, y in [nut_hole_xy()[i] for i in P.NUT_SCREW_IDX]]
    return h.cut(*taps)


def housing_holes():
    return [(P.SCREW_Y + sy * P.HSG_BASE_B / 2, P.HSG_DZ + sz * P.HSG_BASE_L2 / 2) for sy in (-1, 1) for sz in (-1, 1)]


@functools.lru_cache(None)
def coupler():
    """rev 5.2q (Onshape interference classification): bored 10 (screw stub) x 14 (servo shaft), as the real 10 x 14 jaw coupler (was 10 / 10), and
    its top end CPL_TOP_CLEAR below the stub / journal shoulder (it overlapped the shoulder by 0.5 mm when centred on the shaft gap)."""
    z1 = P.Z_STUB0 + P.STUB_L - P.CPL_TOP_CLEAR; z0 = z1 - P.CPL_L; zs = P.Z_STUB0 - P.SHAFT_GAP / 2     # zs: bore step (10 above, 14 below)
    c = cyl((P.SCREW_X, P.SCREW_Y, z0), 'Z', P.CPL_D, P.CPL_L)
    c = c.cut(cyl((P.SCREW_X, P.SCREW_Y, zs), 'Z', P.STUB_D + 0.02, z1 - zs + 1))
    return c.cut(cyl((P.SCREW_X, P.SCREW_Y, z0 - 1), 'Z', P.MOT_SHAFT_D + 0.02, zs - z0 + 1))


def motor_holes():
    h = P.MOT_HOLE_SQ / 2
    return [(P.SCREW_X + sx * h, P.SCREW_Y + sy * h) for sx in (-1, 1) for sy in (-1, 1)]


@functools.lru_cache(None)
def motor():
    """rev 5.2: DSY-RS400L2B2-M17S servo envelope (60 square x 125 incl. brake), shaft up, mounting face at Z_MOTOR_FACE; now ends above the base plate."""
    cx, cy, zf = P.SCREW_X, P.SCREW_Y, P.Z_MOTOR_FACE
    h = P.MOT_SQ / 2
    body = box(cx - h, cx + h, cy - h, cy + h, zf - P.MOT_BODY_L, zf)
    reliefs = [cyl((x, y, zf - P.MOT_BODY_L - 1), 'Z', 11.0, P.MOT_BODY_L + 1 - P.MOT_FLANGE_T) for x, y in motor_holes()]   # UNVERIFIED screw reliefs
    body = body.cut(*reliefs)
    body = cut_holes(body, [((x, y, zf), 'Z', P.MOT_HOLE_D) for x, y in motor_holes()])
    parts_ = []
    if P.MOT_MID_L + P.MOT_REAR_L > 0:
        parts_.append(cyl((cx, cy, zf - P.MOT_BODY_L - P.MOT_MID_L - P.MOT_REAR_L), 'Z', P.MOT_REAR_D, P.MOT_MID_L + P.MOT_REAR_L))
    pilot = cyl((cx, cy, zf), 'Z', P.MOT_PILOT_D, P.MOT_PILOT_H)
    shaft = cyl((cx, cy, zf), 'Z', P.MOT_SHAFT_D, P.MOT_SHAFT_L)
    w, pr, ln = P.MOT_CONN
    conn = box(cx - h - pr, cx - h, cy - w / 2, cy + w / 2, zf - P.MOT_BODY_L + 5, zf - P.MOT_BODY_L + 5 + ln)      # rev 5.2: connector / cable exits on the body side toward -X, within the body length (UNVERIFIED)
    return fuse(body, *parts_, pilot, shaft, conn)


# ------------------------------------------------------------------ drag chain (WCP-0157 links along a hanging loop)
@functools.lru_cache(None)
def _link():
    """R3: igus 15.025.075.0 link from the catalogue drawing (no public STEP): outer Ba x outer height x pitch, 25 x 17 cable bore.
    Frame as the old WCP link: width along X, bend-plane thickness along Y, pitch along Z, centred."""
    if P.CHAIN_STEP:
        src = _step(P.CHAIN_STEP)
        for so in src.Solids():
            bb = so.BoundingBox()
            if abs(bb.zmin - 7.25) < 0.1 and bb.ymax < 20:
                return so.translate(V(0, -(bb.ymin + bb.ymax) / 2, -(bb.zmin + bb.zmax) / 2))
        raise RuntimeError('chain link not found in the STEP')
    w, h, p = P.CHAIN_W / 2, P.CHAIN_H / 2, P.CHAIN_PITCH / 2 - 0.3
    return box(-w, w, -h, h, -p, p).cut(box(-P.CHAIN_BI / 2, P.CHAIN_BI / 2, -P.CHAIN_HI / 2, P.CHAIN_HI / 2, -p - 1, p + 1))


def chain_geometry(zc):
    """Loop geometry for crossbar TOP height zc: fixed end F (top of fixed run), moving end M, loop centre height B."""
    F, M = P.CHAIN_FIX_Z, zc + P.CHAIN_MOV_DZ
    B = (F + M + math.pi * P.CHAIN_R - P.CHAIN_LEN) / 2
    return dict(F=F, M=M, B=B, fixed_run=F - B, moving_run=M - B, bottom=B - P.CHAIN_R - P.CHAIN_H / 2)


def _chain_pose(zc, s):
    g = chain_geometry(zc); a, R = g['fixed_run'], P.CHAIN_R; cs = P.CHAIN_SIDE
    if s < a:
        return (P.CHAIN_FIX_Y, g['F'] - s, 180.0)
    if s < a + math.pi * R:
        phi = (s - a) / R
        return (P.CHAIN_FIX_Y - cs * (R - R * math.cos(phi)), g['B'] - R * math.sin(phi), 180.0 - cs * math.degrees(phi))
    return (P.CHAIN_MOV_Y, g['B'] + (s - a - math.pi * R), 0.0)


def chain_terminal(which, zc):
    """R3: end connector of the T2525 chain (ATO drawing fig. 1): box CHAIN_W x CHAIN_H x CHAIN_TERM_L with the 25 x 25 bore, its floor = the run's OUTER
    face, 2 x d6.3 through the floor (A = 14 across the width, B = 11.5 from the terminal's top end). which = 'fixed' (on the fixed run, floor toward +Y)
    or 'moving' (on the moving run, floor toward -Y)."""
    g = chain_geometry(zc); w, h = P.CHAIN_W / 2, P.CHAIN_H / 2
    if which == 'fixed':
        yc, z0, fl = P.CHAIN_FIX_Y, g['F'], P.CHAIN_SIDE
    else:
        yc, z0, fl = P.CHAIN_MOV_Y, g['M'], -P.CHAIN_SIDE
    z1 = z0 + P.CHAIN_TERM_L
    s = box(P.CHAIN_X - w, P.CHAIN_X + w, yc - h, yc + h, z0, z1)
    s = s.cut(box(P.CHAIN_X - P.CHAIN_BI / 2, P.CHAIN_X + P.CHAIN_BI / 2, yc - P.CHAIN_HI / 2, yc + P.CHAIN_HI / 2, z0 - 1, z1 + 1))
    ya, yb = sorted((yc - fl * (P.CHAIN_HI / 2), yc - fl * (h + 1)))
    s = s.cut(box(P.CHAIN_X - P.CHAIN_BI / 2, P.CHAIN_X + P.CHAIN_BI / 2, ya, yb, z0 + 3.0, z1 + 1))     # open on the inner side (openable bridge: screw access)
    for x in terminal_holes_x():
        s = s.cut(cyl((x, yc + fl * (h + 1), z1 - P.CHAIN_END_B), (0, -fl, 0), P.CHAIN_END_D, P.CHAIN_H + 2))
    return s


def terminal_holes_x():
    return [P.CHAIN_X - P.CHAIN_END_HOLES / 2, P.CHAIN_X + P.CHAIN_END_HOLES / 2]


def chain(zc):
    """rev 5.2q (Onshape interference classification): each link is placed as a CHORD between its two pins on the neutral loop (pins at s = i p and
    (i + 1) p), not centred on the arc at its mid-length with the tangent angle (that made neighbouring links interpenetrate ~2300 mm3 in the bend)."""
    lk = _link(); out = []
    for i in range(P.CHAIN_LINKS):
        y0, z0, _ = _chain_pose(zc, i * P.CHAIN_PITCH); y1, z1, _ = _chain_pose(zc, (i + 1) * P.CHAIN_PITCH)
        ang = math.degrees(math.atan2(-(y1 - y0), z1 - z0))            # link +Z (pitch axis) along the chord: R_x(ang) (0,0,1) = (0, -sin, cos)
        out.append(lk.rotate(V(0, 0, 0), V(1, 0, 0), ang).translate(V(P.CHAIN_X, (y0 + y1) / 2, (z0 + z1) / 2)))
    out += [chain_terminal('fixed', zc), chain_terminal('moving', zc)]
    return comp(out)


def chain_envelope(zc):
    """Solid envelope (outer CHAIN_W x CHAIN_H section swept along the loop) + the two end terminals, for the interference sweep."""
    g = chain_geometry(zc); R, h, w = P.CHAIN_R, P.CHAIN_H / 2, P.CHAIN_W / 2
    x0, x1 = P.CHAIN_X - w, P.CHAIN_X + w
    parts = [chain_terminal('fixed', zc), chain_terminal('moving', zc)]
    if g['fixed_run'] > 0.5:
        parts.append(box(x0, x1, P.CHAIN_FIX_Y - h, P.CHAIN_FIX_Y + h, g['B'], g['F']))
    if g['moving_run'] > 0.5:
        parts.append(box(x0, x1, P.CHAIN_MOV_Y - h, P.CHAIN_MOV_Y + h, g['B'], g['M']))
    yc = P.CHAIN_FIX_Y - P.CHAIN_SIDE * R
    ring = cyl((x0, yc, g['B']), 'X', 2 * (R + h), 2 * w).cut(cyl((x0 - 1, yc, g['B']), 'X', 2 * (R - h), 2 * w + 2))
    ring = ring.intersect(box(x0 - 1, x1 + 1, yc - R - h - 1, yc + R + h + 1, g['B'] - R - h - 1, g['B']))
    parts.append(ring)
    return fuse(*parts)


# ------------------------------------------------------------------ limit switch V-156-1C25 (rev 5: body ACROSS the travel along Y, thickness along X, lever toward the striker)
def switch(name):
    """Body + terminals only (the lever is a separate body: switch_lever). name = 'lo' | 'hi' (see limit.SWITCHES)."""
    import limit as L
    W = lambda b, d: L.to_world(name, b, d)
    x0, x1 = P.SW_X_MID - P.SW_T / 2, P.SW_X_MID + P.SW_T / 2
    e = P.SW_HOLE_EDGE
    (ya, za), (yb, zb) = W(-e, -e), W(P.SW_L - e, P.SW_H - e)
    body = box(x0, x1, min(ya, yb), max(ya, yb), min(za, zb), max(za, zb))
    h1 = W(0, 0); h2 = W(P.SW_HOLE_PITCH, P.SW_HOLE_RISE)
    body = cut_holes(body, [((P.SW_X_MID, h1[0], h1[1]), 'X', P.SW_HOLE_D), ((P.SW_X_MID, h2[0], h2[1]), 'X', 3.4)])
    terms = []
    for d in (2.0, 9.0):                                                  # two terminals out of the hinge end ...
        (y0, z0), (y1, z1) = W(P.SW_L - e, d - 1.6), W(P.SW_L - e + P.SW_TERMINAL, d + 1.6)
        terms.append(box(P.SW_X_MID - 0.25, P.SW_X_MID + 0.25, min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)))
    (y0, z0), (y1, z1) = W(13.0, -e - P.SW_TOP_OVER), W(17.0, -e)         # ... and one out of the face opposite the lever
    terms.append(box(P.SW_X_MID - 0.25, P.SW_X_MID + 0.25, min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)))
    return comp([body] + terms)


def switch_lever(name, th):
    """Hinge lever (t 0.5 stainless blade + roller carrier) and d4.8 x 4.8 roller at lever angle th (rad above the body axis). Lies in the Y-Z plane."""
    import limit as L
    c = L.roller_centre(name, th)
    piv = L.to_world(name, L.PIV_B, L.PIV_D)
    roller = cyl((P.SW_X_MID, c[0], c[1]), 'X', P.SW_ROLLER_D, P.SW_ROLLER_W, both=True)
    uy, uz = (c[0] - piv[0]) / L.RHO, (c[1] - piv[1]) / L.RHO            # along the lever (fulcrum -> roller)
    sd = L.SWITCHES[name]['sd']
    ny, nz = (-uz, uy) if (uy * 0 + (-uz) * 0 + uy * (-sd)) > 0 else (uz, -uy)   # normal pointing toward the body (against the operating direction)
    if nz * sd > 0: ny, nz = -ny, -nz
    off = 3.7; t = P.SW_LEVER_T
    p0 = (piv[0], piv[1]); p1 = (c[0] + ny * off + uy * 2.5, c[1] + nz * off + uz * 2.5)
    pts = [p0, p1, (p1[0] + ny * t, p1[1] + nz * t), (p0[0] + ny * t, p0[1] + nz * t)]
    blade = poly_prism(pts, 'YZ', P.SW_X_MID - P.SW_LEVER_W / 2, P.SW_LEVER_W)
    cheeks = []
    for sx in (-1, 1):
        x = P.SW_X_MID + sx * (P.SW_ROLLER_W / 2 + 0.1) - (0.5 if sx < 0 else 0.0)
        cheeks.append(poly_prism([(c[0] + ny * off - uy * 2.5, c[1] + nz * off - uz * 2.5), (c[0] + ny * off + uy * 2.5, c[1] + nz * off + uz * 2.5),
                                  (c[0] + uy * 1.5, c[1] + uz * 1.5), (c[0] - uy * 1.5, c[1] - uz * 1.5)], 'YZ', x, 0.5))
    return comp([blade, roller] + cheeks)


# ------------------------------------------------------------------ ToF board TOF400C (VL53L1X), looking UP from the printed boom (rev 5)
@functools.lru_cache(None)
def tof():
    import fab as F
    Lb, W, T = P.TOF_PCB
    x, y = P.TOF_XY
    z0 = F.tof_board_z0()
    pcb = box(x - W / 2, x + W / 2, y - Lb / 2, y + Lb / 2, z0, z0 + T)
    hp = [(x, y + s * P.TOF_HOLE_PITCH / 2) for s in (-1, 1)]
    pcb = cut_holes(pcb, [((hx, hy, z0), 'Z', P.TOF_HOLE_D) for hx, hy in hp])
    chip = box(x - 1.3, x + 1.3, y - 2.5, y + 2.5, z0 + T, z0 + T + 1.6)
    hdr = box(x + W / 2 - 2.6, x + W / 2, y - 7.6, y + 7.6, z0 - 8.5, z0)          # 6-pin 2.54 header, pins down (UNVERIFIED position)
    return comp([pcb, chip, hdr])


def tof_origin():
    return (P.TOF_XY[0], P.TOF_XY[1], P.TOF_Z)
