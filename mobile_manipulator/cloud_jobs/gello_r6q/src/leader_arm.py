"""GELLO-style leader arm, LEFT arm, CadQuery. rev 2 (2026-12-07): rev 1 + strength / assembly pass + parking rest.
rev 2 changes (user: "is this easily breakable ... easy to assemble ... add a rest"; numbers in strength_check.py, access in
  check_assembly.py, write-up in ../SCOPE_GELLO_LEADER.md section 17):
  - beams 18 -> 22 in plane; wrist upright 6 -> 14; grip rear wall 2.2 -> 6; base walls 3.5 -> 7 + ribs, foot 5 -> 8, 3 x M5
  - stops: flat-faced 12-wide lugs on a d64 flange (rev1 4 x 4.5 pegs); J1 / J6 hub tabs 6 -> 12 wide
  - hub: press-fit hex socket, NO pinch slot / screw (its head would have hit the brake ear and the lugs mid-range)
  - forearm split: half-lap 60 x 30 with 2 x M3x12 across (rev1 butt joint failed at ~17 N on the grip)
  - rest: a cradle on a post in front of the base; the handle's side post (rev6b C-bracket; rev3-6 the D-guard's front post) parks in it (pose PARK)
rev 3 (2026-12-07, user): the custom handle (Hall stick + Hall trigger + handle board) is replaced by a Wii Nunchuk clone
  (stick + Z trigger + C button, I2C 0x52) held UPRIGHT below the wrist in a printed D-guard, like the user's reference photo.
rev 5 (2026-12-11, user: "less ugly ... splines, larger curves, big fillets, natural flowing geometry"): styling pass, same kinematics,
  joint modules, screws and stop faces. Links are ribbons along arcs with long flares into the joints and rounded edges; housings
  and covers have R6 corners and a concave bell into the stop flange; the forearm elbow, wrist step, hand guard, turret and base are curves.
Run:  LEADER_S=0.6 <cadquery venv python> cad/gello/cq/leader_arm.py [pose]      (LEADER_S = scale vs the follower, default 1.0)
Out:  cad/gello/cq/out/  parts/*.step (printed parts), leader_L_<tag>_<pose>.step (assembly), parts_<pose>.json.

KINEMATICS = S x the follower (cad/arm_b/pb.py + assemble.frames, frozen, read only): J1 yaw on the base, J2 162.2 above it,
  upper arm L1 264 to J3, forearm DOGLEG (rise 130 then L2 245) to J4, D45 86 to the J5 (wrist yaw, z) axis, J6 roll on the tool
  line at the J4 height; the stick sits on the tool line at about the follower's grip point. Joint axes, signs and leader stops
  match the follower; only offsets ALONG a joint axis differ (packaging, kinematically free).
LINKS: one printed part per link (hub + beam + the next joint's housing); no tubes (user: printed, cheapest); the forearm is 2 prints.
HANDLE (rev3): Wii Nunchuk clone (~$6-8, I2C) in a printed D-guard fused to the J6 hub: top beam over the thumb, front post
  ahead of the fingers, bottom bar under a split clamp cup (back half 'handle_clamp', 2 x M3x20 + nuts) around the Nunchuk's
  bottom. Its cable runs back along the arm to the hub board. Envelope NK_* is [E] (sellers' sizes): check one clone first.

JOINT MODULE (one design, all six joints), module frame: axis = +z, z = 0 at the housing's cover-side face, hub side = -z.
  housing (part of the parent link): 38 x 38, z -19.2..0. Two 608ZZ in a slip pocket d22.25 (bearing 1 on a lip, printed outer
  spacer, bearing 2 flush). cover frame + lid: 4 x M3x50 from the lid into M3 nuts pressed into corner slots of the housing.
  shaft: M8x40 bolt, head in the hub's hex socket; metal-only clamp stack + DIN 985 nyloc. magnet cap on the bolt tip:
  d6x2.5 diametric magnet 3.4 below the TLE5012B (sensor board ../pcb/joint_sensor under the lid).
  hub: d26, bolt head pressed into its hex socket. stops: the child neck (or a hub tab on J1 / J6) lands flat on 2 lugs on the
  housing's d64 flange. brake ears J2-J4.
"""
import json, math, os, sys
import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out'); os.makedirs(os.path.join(OUT, 'parts'), exist_ok=True)
BOARD_STEP = os.path.join(HERE, '..', 'pcb', 'joint_chain_r2', 'joint_chain.step')   # rev6j: Qwiic daisy-chain board r2 (TMAG5273, side-entry SH plugs, all parts on the front)
S = float(os.environ.get('LEADER_S', '1.0'))   # 1.0 = same joint spacing as the real arm (user 2026-12-07)
TAG = 's%02d' % round(S * 10)

# ------------------------------------------------------------------ joint module constants (module frame, mm)
SQ = 38.0; HALF = SQ / 2
BW, BD, Bd = 7.0, 22.0, 8.0                    # 608: B, D, d
POCKET = 22.25; LIP_ID = 18.6; LIP_T = 2.0; SP_T = 3.2
HZ0 = -(LIP_T + 2 * BW + SP_T)                 # -19.2 housing hub-side face
B1 = (HZ0 + LIP_T, HZ0 + LIP_T + BW)           # bearing 1 z range (-17.2, -10.2)
B2 = (-BW, 0.0)                                # bearing 2
WT = 1.6
Z_HEAD = B1[0] - 2 * WT                        # -20.4 head underside
HEAD_K = 5.3; BOLT_L = 40.0
Z_TIP = Z_HEAD + BOLT_L                        # 19.6
Z_NUT = (WT, WT + 8.0)                         # 1.6 .. 9.6
CAP_Z0 = Z_NUT[1]; CAP_BORE_TOP = Z_TIP + 0.6; CAP_FLOOR = 1.0; MAG_T = 2.5; MAG_POCKET = 2.6; CAP_ROOF = 0.0   # 12-15 user: magnet pressed in from the open top (was sealed under 0.8 roof = print pause)
Z_MAG0 = CAP_BORE_TOP + CAP_FLOOR              # 21.2
Z_MAG1 = Z_MAG0 + MAG_T                        # 23.7
CAP_TOP = Z_MAG0 + MAG_POCKET + CAP_ROOF       # 23.8
GAP = 2.6                                      # rev6j: magnet top -> TMAG5273 package top (joint_chain_r2 DESIGN: 43.9-52 mT at the Hall element)
IC_TOP = Z_MAG1 + GAP                          # rev6j 26.3
IC_H = 1.1                                     # rev6j: TMAG5273 SOT-23-6 (was TLE5012B SOIC 1.75)
BOARD_FRONT = IC_TOP + IC_H                    # rev6j 27.4 (r0 28.85)
BOARD_BACK = BOARD_FRONT + 1.6                 # rev6j 29.0
LID_IN = 31.95                                 # kept (M3x50 stack unchanged); the lid bosses grow 1.45 to reach the board
LID_OUT = LID_IN + 2.0                         # 33.95
HF = Z_HEAD + 0.6                              # -19.8 hub face (0.6 from the housing face)
HUB_D = 26.0; HUB_Z = (HF - 12.0, HF)          # hub disc / beam plane -31.8 .. -19.8
SCREW_XY = 15.0
PLUG_Y = 3.6; PLUG_Z0 = 23.8                    # rev6j: frame plug slot half-width / floor (plug bottom ~24.5)
M3_L = 50.0
NUT_SLOT = 5.65                                # rev6m: M3 nut slots / pockets 5.5 -> 5.7 (Codex 12-18 #9 / #16)
M3_CLR, M5_CLR = 3.2, 5.3                     # base clearance holes (project rule, LESSONS F1/F6 note 2026-12-04)
Z_M3NUT = (LID_OUT - M3_L + 0.5, LID_OUT - M3_L + 0.5 + 2.4)   # nut sits 0.5 behind the screw tip

def box(x, y, z, c=(0, 0, 0)):
    return cq.Workplane().box(x, y, z).translate(c)

def cyl(d, z0, z1, x=0, y=0):
    return cq.Workplane().circle(d / 2).extrude(z1 - z0).translate((x, y, z0))

def hexp(af, z0, z1, x=0, y=0, rot=0):
    return cq.Workplane().polygon(6, af / math.cos(math.pi / 6)).extrude(z1 - z0).rotate((0, 0, 0), (0, 0, 1), rot).translate((x, y, z0))

# ------------------------------------------------------------------ rev5 styling helpers: smooth outlines -> rounded slabs
R_SQ = 6.0                    # corner radius of housings / covers (screw at +-15: 1.6 wall left, head d5.5 fully seated)
def sq_prism(z0, z1, r=R_SQ):
    return cq.Workplane().rect(SQ, SQ).extrude(z1 - z0).edges('|Z').fillet(r).translate((0, 0, z0))

def _smooth(t): return t * t * (3 - 2 * t)
def ribbon(p0, head, prims, knots, flare=None):
    """closed outline (edges in the local x-y plane) of a ribbon along a centreline of ('L', length) / ('A', R, +-deg) pieces from p0,
    heading 'head' deg. knots = [(s, half width)], smoothstep between. flare = (rho, R): the end runs out in two concave arcs of
    radius rho tangent to the sides and to a circle R about the joint; returns (edges, joint centre, end s)."""
    segs = []; x, y = p0; a = math.radians(head); s0 = 0.0
    for p in prims:
        if p[0] == 'L':
            segs.append((s0, s0 + p[1], 'L', (x, y), a, 0.0)); x += p[1] * math.cos(a); y += p[1] * math.sin(a); s0 += p[1]
        else:
            k = math.copysign(1 / p[1], p[2]); L = p[1] * abs(math.radians(p[2])); segs.append((s0, s0 + L, 'A', (x, y), a, k))
            a1 = a + k * L; x += (math.sin(a1) - math.sin(a)) / k; y -= (math.cos(a1) - math.cos(a)) / k; a = a1; s0 += L
    def cen(sg, s):
        d = s - sg[0]; (px, py), b, k = sg[3], sg[4], sg[5]
        if sg[2] == 'L': return px + d * math.cos(b), py + d * math.sin(b), b
        b1 = b + k * d; return px + (math.sin(b1) - math.sin(b)) / k, py - (math.cos(b1) - math.cos(b)) / k, b1
    def hw(s):
        if s <= knots[0][0]: return knots[0][1]
        for (sa, wa), (sb, wb) in zip(knots, knots[1:]):
            if s <= sb: return wa + (wb - wa) * _smooth((s - sa) / (sb - sa))
        return knots[-1][1]
    def pt(sg, s, side):
        cx, cy, b = cen(sg, s); w = side * hw(s); return cq.Vector(cx - w * math.sin(b), cy + w * math.cos(b), 0)
    raw = sorted([v for sg in segs for v in sg[:2]] + [k[0] for k in knots if 0 < k[0] < s0]); brk = [0.0]
    for v in raw:
        if v - brk[-1] > 1e-4: brk.append(v)
    brk[-1] = s0                                   # exact ends: the outline must close (a 1e-6 gap broke assembleEdges)
    sides = {1: [], -1: []}
    for sa, sb in zip(brk, brk[1:]):
        if sb - sa < 1e-4: continue
        sg = next(g for g in segs if g[0] - 1e-5 <= sa and sb <= g[1] + 1e-5); const = abs(hw(sa) - hw(sb)) < 1e-9
        for sd in (1, -1):
            A, B = pt(sg, sa, sd), pt(sg, sb, sd)
            if const and sg[2] == 'L': e = cq.Edge.makeLine(A, B)
            elif const: e = cq.Edge.makeThreePointArc(A, pt(sg, (sa + sb) / 2, sd), B)
            else:
                P = [pt(sg, sa + (sb - sa) * i / 8, sd) for i in range(9)]; h = 1e-4
                e = cq.Edge.makeSpline(P, tangents=[(pt(sg, sa + h, sd) - A).normalized(), (B - pt(sg, sb - h, sd)).normalized()])
            sides[sd].append(e)
    ex, ey, b = cen(segs[-1], s0); w = hw(s0); ends = {sd: pt(segs[-1], s0, sd) for sd in (1, -1)}; C = (ex, ey)
    if flare:
        rho, R = flare; dx = flare_len(w, rho, R); d = cq.Vector(math.cos(b), math.sin(b), 0); n = cq.Vector(-math.sin(b), math.cos(b), 0)
        Cj = cq.Vector(ex, ey, 0) + d * dx; C = (Cj.x, Cj.y)
        for sd in (1, -1):
            O = cq.Vector(ex, ey, 0) + n * (sd * (w + rho)); T = Cj + (O - Cj) * (R / (R + rho))
            m = ((ends[sd] - O).normalized() + (T - O).normalized()).normalized(); sides[sd].append(cq.Edge.makeThreePointArc(ends[sd], O + m * rho, T)); ends[sd] = T
    start = {sd: pt(segs[0], 0.0, sd) for sd in (1, -1)}
    return sides[1] + sides[-1] + [cq.Edge.makeLine(start[1], start[-1]), cq.Edge.makeLine(ends[1], ends[-1])], C, s0

def flare_len(w, rho, R): return math.sqrt((R + rho) ** 2 - (w + rho) ** 2)

ROUND = {}                    # achieved edge radius per slab (a fillet never shrinks silently)
def slab(name, edges, t, r):
    """outline edges (local x-y) -> solid t thick, centred on z = 0, both rims rounded r."""
    w = cq.Wire.assembleEdges(edges); assert w.IsClosed(), name
    b = cq.Workplane(obj=cq.Solid.extrudeLinear(w, [], cq.Vector(0, 0, t)).translate(cq.Vector(0, 0, -t / 2)))
    for k in (1.0, 0.85, 0.7, 0.5):
        try:
            o = b.faces('>Z or <Z').edges().fillet(r * k).val()
            if o.isValid() and 0.6 * b.val().Volume() < o.Volume() < b.val().Volume(): ROUND[name] = round(r * k, 2); return o
        except Exception: pass
    raise RuntimeError('rounding failed: ' + name)

def xz(shape, y):             # local (x, y, z) -> world (x, z up), slab centred at world y
    return shape.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 90).translate(cq.Vector(0, y, 0))

# ------------------------------------------------------------------ standard / vendor parts (catalogue dims)
def bearing_608(z0):
    r = cyl(BD, z0, z0 + BW).cut(cyl(Bd, z0 - 1, z0 + BW + 1))
    for zf in (z0, z0 + BW - 0.3):                  # shield recess
        r = r.cut(cyl(19.0, zf, zf + 0.3).cut(cyl(12.1, zf - 1, zf + 1)))
    return r

def bolt_m8(z_under, L, rot=0.0):                  # rev6m: rot = the hub socket's turn (a flat faces the set screw)
    return hexp(13.0, z_under - HEAD_K, z_under, rot=rot).union(cyl(8.0, z_under, z_under + L))

def washer8(z0): return cyl(16.0, z0, z0 + WT).cut(cyl(8.4, z0 - 1, z0 + WT + 1))
def nyloc8(z0): return hexp(13.0, z0, z0 + 8.0).cut(cyl(8.0, z0 - 1, z0 + 9))
def magnet(): return cyl(6.0, Z_MAG0, Z_MAG1)
def shcs_m3(x, y, z_under, L, down=True):          # head above z_under, shank toward -z
    return cyl(5.5, z_under, z_under + 3.0, x, y).union(cyl(3.0, z_under - L, z_under, x, y))
def nut_m3(x, y, z0):                                # flats parallel to its corner slot (slot runs at atan2(y, x))
    r = math.degrees(math.atan2(y, x))
    return hexp(5.5, z0, z0 + 2.4, x, y, rot=r).cut(cyl(3.0, z0 - 1, z0 + 3.4, x, y))
def shcs_m2(x, y, z_under, L):                       # head toward -z (board front), shank +z
    return cyl(3.8, z_under - 1.6, z_under, x, y).union(cyl(2.0, z_under, z_under + L, x, y))

# ------------------------------------------------------------------ printed shared parts (module frame)
FLANGE_D, FLANGE_T = 64.0, 2.5                       # stop flange on the housing's hub-side face (part of the parent link)
def bell():
    """rev5: flange rim + concave quarter curve up into the square housing (replaces the bare d64 x 3 disc)."""
    z1 = HZ0 + FLANGE_T; r0, r1, z2 = FLANGE_D / 2, HALF - 0.6, -2.5; q = math.sqrt(0.5)
    return (cq.Workplane('XZ').moveTo(0, HZ0).lineTo(r0, HZ0).lineTo(r0, z1)
            .spline([(r0 - (r0 - r1) * q, z2 - (z2 - z1) * q), (r1, z2)], tangents=[(-1, 0), (0, 1)], includeCurrent=True)
            .lineTo(0, z2).close().revolve(360, (0, 0, 0), (0, 1, 0)))

def module_relief():
    """everything the bearing housing must keep open, long enough to pass through a link flare: bore, pocket, 4 screws, 4 nut slots."""
    c = cyl(LIP_ID, HZ0 - 1, 1).union(cyl(POCKET, B1[0], 1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * SCREW_XY, sy * SCREW_XY; ang = math.degrees(math.atan2(sy, sx))
            c = c.union(cyl(M3_CLR, HZ0 - 1, 1, x, y))
            c = c.union(box(33.5, NUT_SLOT, 2.7).translate((13.25, 0, 0)).rotate((0, 0, 0), (0, 0, 1), ang).translate((x, y, (Z_M3NUT[0] + Z_M3NUT[1]) / 2)))
    return c

def housing_block():
    h = sq_prism(HZ0, 0).union(bell())
    h = h.cut(cyl(LIP_ID, HZ0 - 1, 1))
    h = h.cut(cyl(POCKET, B1[0], 1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * SCREW_XY, sy * SCREW_XY
            h = h.cut(cyl(M3_CLR, Z_M3NUT[0] - 1, 1, x, y))
            # nut slot, open toward the corner (drop the nut in from outside)
            ang = math.degrees(math.atan2(sy, sx))
            # -3.5 .. +12 from the screw along the corner diagonal. rev6m (Codex 12-18 #9): 5.5 -> 5.7 wide (an exact 5.5 AF slot prints
            # undersize and the nut won't go in); prints at ~5.55-5.6, so the nut stays snug
            slot = box(15.5, NUT_SLOT, 2.7).translate((4.25, 0, 0)).rotate((0, 0, 0), (0, 0, 1), ang).translate((x, y, (Z_M3NUT[0] + Z_M3NUT[1]) / 2))
            h = h.cut(slot)
    return h

def cover_frame(slot_sides=(-1, 1)):                 # rev6k: J6 frame has no +x slot (last board, OUT empty)
    f = sq_prism(0, LID_IN)
    inner = box(SQ - 3.6, SQ - 3.6, LID_IN, (0, 0, 2.0 + LID_IN / 2))
    f = f.cut(inner)
    f = f.cut(cyl(LIP_ID, -1, 3))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * SCREW_XY, sy * SCREW_XY
            f = f.union(box(7.5, 7.5, LID_IN, (sx * (HALF - 3.75), sy * (HALF - 3.75), LID_IN / 2)).intersect(sq_prism(0, LID_IN)))
            f = f.cut(cyl(M3_CLR, -1, LID_IN + 1, x, y))
    # rev6m (Codex 12-18 #10): the 31 x 23 board met the corner posts (inner faces at +-11.5) with zero clearance: 0.4 relief per side
    f = f.cut(box(31.0 + 0.8, 23.0 + 0.8, LID_IN - (BOARD_FRONT - 0.6) + 1.0, (0, 0, (BOARD_FRONT - 0.6 + LID_IN + 1.0) / 2)))
    for sx in slot_sides:                            # rev6j: open-top slot in each side wall for the Qwiic plug + cable (board edge x +-15.5)
        f = f.cut(box(6.0, 2 * PLUG_Y, LID_IN - PLUG_Z0 + 1.0, (sx * (HALF - 1.0), 0, (LID_IN + PLUG_Z0 + 1.0) / 2)))
    return f

def cover_lid(lug_sides=(-1, 1)):                                       # rev6k: J6 = last board, no OUT plug, no +x lug (it would hit link5)
    l = sq_prism(LID_IN, LID_OUT).faces('>Z').edges().fillet(1.2)
    for sx in lug_sides:                                                # rev6j: tongue down into each frame plug slot (holds the plug down); rev6m (Codex 12-18 #2): only
                                                                        # where the frame HAS a slot (the J6 +x tongue sat in the closed wall: 52 mm3)
        l = l.union(box(HALF - 0.05 - 17.0, 2 * PLUG_Y - 0.3, LID_IN - (BOARD_FRONT + 0.2), (sx * (17.0 + (HALF - 0.05 - 17.0) / 2), 0, (LID_IN + BOARD_FRONT + 0.2) / 2 + 0.005)))   # flush with the wall face
    for sx in lug_sides:                                                # rev6k review: retaining lug outside each slot, behind the plug's back face
        lug = box(1.75, 2 * PLUG_Y - 0.3, LID_OUT - 24.0, (sx * (HALF + 1.2 + 0.875), 0, (24.0 + LID_OUT) / 2))   # leg x 20.2..21.95: 0.3 behind the plug back 19.9 (review 2)
        lug = lug.union(box(2.85, 2 * PLUG_Y - 0.3, LID_OUT - 27.6, (sx * (HALF + 0.1 + 1.425), 0, (27.6 + LID_OUT) / 2)))   # root thickened to x 19.1 above the plug (review 3)
        lug = lug.union(box(3.45, 2 * PLUG_Y - 0.3, LID_OUT - LID_IN, (sx * (HALF - 0.5 + 3.45 / 2), 0, (LID_IN + LID_OUT) / 2)))   # bridge from the lid plate
        lug = lug.cut(box(2.2, 4.6, 27.0 - 23.0, (sx * (HALF + 1.95), 0, 25.0)))         # cable notch 4.6 wide below z 27 (cable 4.2 x 1.2 at z 25.3-26.5)
        try:
            lug = lug.edges('|X').fillet(0.8)                            # review 5: no sharp edges along the lug
        except Exception:
            pass
        l = l.union(lug)
    for sx in (-1, 1):
        for sy in (-1, 1):
            l = l.cut(cyl(M3_CLR, LID_IN - 1, LID_OUT + 1, sx * SCREW_XY, sy * SCREW_XY))
        l = l.union(cyl(5.0, BOARD_BACK + 0.05, LID_IN + 0.01, sx * 13.5, 8.5))       # +0.05: back copper/silk on the board STEP
        l = l.cut(cyl(1.7, BOARD_BACK - 0.1, LID_OUT + 1.0, sx * 13.5, 8.5))          # 12-15 Astra #4: M2 pilot (was commented out), through the lid
    return l

def magnet_cap():
    c = hexp(13.0, CAP_Z0, CAP_TOP, rot=30)
    c = c.cut(cyl(7.0, CAP_Z0 - 0.1, CAP_BORE_TOP))
    # 12-15: open-top press-fit pocket. d6.3 bore + 3 crush ribs to d5.85 (0.15 interference whatever the printer's hole
    # shrink), 0.4 lead-in chamfer. Magnet pressed in with a vise / thumb after printing, any rotation (zero set in software).
    c = c.cut(cyl(6.3, Z_MAG0, CAP_TOP + 0.1))
    for a in (90, 210, 330):
        c = c.union(box(0.6, 0.6, MAG_POCKET - 0.4, (0, 0, Z_MAG0 + (MAG_POCKET - 0.4) / 2)).translate((3.225, 0, 0))
                    .rotate((0, 0, 0), (0, 0, 1), a))
    c = c.cut(cq.Workplane('XY').workplane(offset=CAP_TOP - 0.4).circle(3.15).workplane(offset=0.4).circle(3.55).loft())
    return c

def outer_spacer():
    return cyl(22.0, B1[1], B2[0]).cut(cyl(LIP_ID, B1[1] - 1, B2[0] + 1))

def hub_disc(tab_ang=None):
    h = cyl(HUB_D, HUB_Z[0], HUB_Z[1]).faces('<Z').edges().fillet(2.5)
    if tab_ang is not None:                          # J1 / J6: radial stop tab (pitch joints use the child beam)
        h = h.union(box(7.0, TAB_W, 12.0, (15.5, 0, (HUB_Z[0] + HUB_Z[1]) / 2)).rotate((0, 0, 0), (0, 0, 1), tab_ang))   # rev2 6 -> 12 wide
    return h

# rev6m (user 12-18: "screw clamp prolly (3dp is quite flexible)"; Codex 12-18 #1: nothing held the hub on the head axially but the
# press fit): a radial M3x6 cup-point set screw in a d2.5 tapped pilot clamps one flat of the M8 head (z mid head band). A tangential
# pinch screw was rejected: its head counterbore makes an oblique notch in the rim, and the J2-J4 brake felt sweeps the whole free side
# (opposite the beam +-(range/2 + 13)); the slit also weakens the hub. The set screw angle (from the beam, a0) is chosen per joint so
# its d2.5 hole is outside the felt's sweep and its hex-key path from the rim is clear of the child link (scratch m/probe.py):
HUBSET_OFF = {'J1': 180.0, 'J2': -64.5, 'J3': 66.0, 'J4': -66.0, 'J5': 180.0, 'J6': 180.0}
HUBSET_Z = Z_HEAD - HEAD_K / 2                  # -23.05: middle of the head (head band -25.7 .. -20.4)
HUBSET_L = 6.0                                  # M3x6 set screw: flat (r 6.5) -> r 12.5, 0.5 under the rim
def hubset_ang(j): return info[j]['a0'] + HUBSET_OFF[j]

def hub_cutter(phi=0.0):
    """rev2: PRESS-FIT hex socket for the M8 head (13.0 AF line-to-line: zero backlash) + washer counterbore + d8.6 vent. rev6m: the
    socket turns so a flat faces phi (module deg), with a d2.5 radial pilot at phi for the M3x6 set screw (tapped M3, like the brake
    pilots). rev1's pinch slot + tangential M3 stood 3.5 proud of the hub rim (LESSONS K-PINCH1); the set screw is 0.5 under the rim."""
    rot = (phi - 30.0) % 60.0                                           # hexp flats face 30 + 60k at rot 0
    c = hexp(13.0, Z_HEAD - HEAD_K - 0.05, HF + 0.1, rot=rot).union(cyl(16.8, Z_HEAD - 0.2, HF + 0.1)).union(cyl(8.6, HUB_Z[0] - 1, HF + 0.1))
    pil = cq.Workplane('YZ').circle(1.25).extrude(HUB_D / 2 + 0.5 - 6.0).translate((6.0, 0, HUBSET_Z)).rotate((0, 0, 0), (0, 0, 1), phi)
    return c.union(pil)

def hub_setscrew(phi):
    """M3x6 cup-point set screw (ISO 4029) on the head flat facing phi: r 6.5 .. 12.5."""
    return cq.Workplane('YZ').circle(1.5).extrude(HUBSET_L).translate((6.5, 0, HUBSET_Z)).rotate((0, 0, 0), (0, 0, 1), phi)

def brake_ear(ang):
    """ear on the housing face reaching over the hub rim: radial d6 pocket (spring + felt pad) + M3 adjust from outside."""
    # 12-15 Astra #14: radial 14 -> 22; blind d6.2 pocket r 13.3..17 for a d6 x 3 felt pad, then a d2.5 pilot r 17..22 for an M3x8 set
    # screw that presses the pad (drag only, re-tighten as it wears; SCOPE 6). Was a d6 through hole with nothing to hold the pad.
    e = box(8.0, 10.0, HZ0 - HUB_Z[0] + 1.0, (18.0, 0, (HUB_Z[0] + HZ0) / 2 - 0.5))
    zc = (HUB_Z[0] + HUB_Z[1]) / 2
    e = e.cut(cq.Workplane('YZ').circle(3.1).extrude(17.0 - HUB_D / 2 - 0.3).translate((HUB_D / 2 + 0.3, 0, zc)))
    e = e.cut(cq.Workplane('YZ').circle(1.25).extrude(6.0).translate((16.9, 0, zc)))
    return e.rotate((0, 0, 0), (0, 0, 1), ang)

TAB_W = 12.0
LUG_W, LUG_R0, LUG_ENG = 12.0, 14.2, 3.2              # lug width, inner end, engagement into the 12 hub plane (SCOPE 17: ~8 MPa shear at 30 N on the grip)
def stop_lug(A, side, w_half):
    """rev2 stop: a flat-faced block whose face is PARALLEL to the child's neck at the limit angle A (module deg), on the far
    side (side = +-1) at w_half + 0.5 from the neck centre ray, so the neck lands flat over ~11 mm instead of on a 4 mm peg.
    Root on the flange (r 28), 3.2 deep into the hub plane (the neck is 12 thick there; nothing else of the child is in r 14-28)."""
    p0 = w_half + 0.5; z0 = HF - LUG_ENG
    b = box(30.0, LUG_W, HZ0 - z0 + 0.4, (LUG_R0 + 15.0, side * (p0 + LUG_W / 2), (z0 + HZ0 + 0.4) / 2))
    b = b.intersect(cyl(FLANGE_D - 0.6, z0 - 1, HZ0 + 1))          # 0.3 inside the flange rim: no coincident cylinder faces
    return b.rotate((0, 0, 0), (0, 0, 1), A)

# ------------------------------------------------------------------ placement helpers
def frame_rot(n):
    """cq.Location rotation mapping module +z to -n (n = hub direction, a unit axis vector) ; module +x to a fixed perpendicular."""
    zl = cq.Vector(-n[0], -n[1], -n[2])
    ref = cq.Vector(0, 0, 1) if abs(zl.z) < 0.9 else cq.Vector(1, 0, 0)
    xl = ref.cross(zl).normalized() if False else (ref - zl * ref.dot(zl)).normalized()
    yl = zl.cross(xl)
    return xl, yl, zl

def to_world(shape, O, n):
    xl, yl, zl = frame_rot(n)
    pl = cq.Plane(origin=cq.Vector(*O), xDir=xl, normal=zl)
    loc = cq.Location(pl)
    if isinstance(shape, cq.Workplane):
        return shape.val().moved(loc)
    return shape.moved(loc)

def ang_in_module(n, d):
    """angle of world direction d (perpendicular to the axis) in the module x-y plane."""
    xl, yl, zl = frame_rot(n)
    v = cq.Vector(*d)
    return math.degrees(math.atan2(v.dot(yl), v.dot(xl)))


# ------------------------------------------------------------------ layout (frame A of the LEFT arm: x fwd, y outboard, z up; q = 0)
# Joint centres = S x the follower's (cad/arm_b/pb.py + assemble.frames, frozen): J2 162.2 above J1, L1 264 along x, forearm RISE 130 up then
# L2 245 along x (dogleg), D45 86 to the J5 axis (z), J6 roll on the tool line (x through the J5 axis at the J4 height).
F_SH, F_L1, F_L2, F_RISE, F_D45 = 162.2, 264.0, 245.0, 130.0, 86.0
F_GRIP_PT = 71.35 + 127.9                       # J5 axis -> follower grip point along the tool line (pb.L56 + pb.CLAW_GRIP)
ZJ2 = F_SH * S; XJ3 = F_L1 * S; XJ4 = XJ3 + F_L2 * S; ZJ4 = ZJ2 + F_RISE * S; XJ5 = XJ4 + F_D45 * S
HC = (HUB_Z[0] + HUB_Z[1]) / 2                  # -25.8: hub-plane centre in module z (hub centre = O + 25.8 n)
HSC = HZ0 / 2                                   # -9.6: housing centre in module z
Y3 = HSC - HC                                   # 16.2: forearm plane (J3 hub centre y = O.y - HC)
J = {}   # O = module origin (cover face, on the axis), n = hub direction, lim = leader stops (follower soft limit - 2 deg)
Z_MOUNT = -14.0                                 # base mounting face (3 x M5 to the 2020 bar, bar along x assumed)
WALL_T, FOOT_T = 7.0, 8.0                       # rev2: base walls 3.5 -> 7, foot 5 -> 8
J['J1'] = dict(O=(0, 0, 40.0), n=(0, 0, 1), lim=(-88, 153), brake=False)                 # housing on the base, hub (turret) up
J['J2'] = dict(O=(0, HC, ZJ2), n=(0, 1, 0), lim=(-8, 183), brake=True)                   # hub plane centred on y 0: upper arm on the centreline
J['J3'] = dict(O=(XJ3, HSC, ZJ2), n=(0, 1, 0), lim=(-179.5, -8), brake=True)             # housing centred y 0, forearm outboard (like the follower)
J['J4'] = dict(O=(XJ4, Y3 - HSC, ZJ4), n=(0, -1, 0), lim=(-98, 88), brake=True)          # housing in the forearm plane, hub back on y 0
J['J5'] = dict(O=(XJ5, 0, ZJ4 + 19.0 + 1.5 - HUB_Z[0]), n=(0, 0, -1), lim=(-78, 78), brake=False)   # hub plane just above the J6 module
X6 = XJ5 + 26.0
J['J6'] = dict(O=(X6, 0, ZJ4), n=(1, 0, 0), lim=(-118, 118), brake=False)                # on the tool line
HUB_END6 = X6 - HUB_Z[0]                        # x of the J6 hub's outer face (handle starts here)
HAND_IN = 85.0                                  # rev6 (user 12-13: "closely together with the wrist"): grip moved 85 toward J6.
XS = XJ5 + F_GRIP_PT * S - HAND_IN              # thumbstick axis, on the tool line (was the follower's grip point; joint angles map 1:1 anyway)
def axis_pt(j): return J[j]['O']

# links: one printed part each (hub + beam + next housing), beam 18 in the plane of motion x 12 along the joint axis
# (user 2026-12-07: printed is fine, cheapest wins; no tubes). ~260 long at 1:1 -> prints diagonally on a 256 bed.
LAP = 60.0; LAP_H = 30.0                         # rev2 forearm half-lap: 60 long, 30 tall (each half 6 x 30)
UPRIGHT_T = 14.0                                 # rev2 wrist upright 6 -> 14 (it carries every handle load)
EDGE_R = 3.5                                     # rev5: edge rounding of the link ribbons
NECK = 22.0; SOCK_W = 12.0                      # rev2: 18 -> 22 in plane (+49 % bending strength), 12 = hub plane

def module_parts(j):
    """world-placed shapes of one joint module, split by owner: housing side (parent link), hub side (child), hardware."""
    O, n = J[j]['O'], J[j]['n']
    hw = {}
    hw['bearing1'] = bearing_608(B1[0]); hw['bearing2'] = bearing_608(B2[0])
    hw['bolt'] = bolt_m8(Z_HEAD, BOLT_L, (hubset_ang(j) - 30.0) % 60.0)
    for i, z in enumerate((Z_HEAD, Z_HEAD + WT, B1[1], B1[1] + WT, 0.0)):
        hw['washer%d' % i] = washer8(z)
    hw['nyloc'] = nyloc8(Z_NUT[0]); hw['magnet'] = magnet()
    hw['hubset'] = hub_setscrew(hubset_ang(j))                       # rev6m: turns with the hub (child)
    if J[j]['brake']:                                                # rev6m (Codex 12-18 #13 / #18): felt d6 x 3 + M3x8 set screw, radial in the ear
        lo, hi = J[j]['lim']; ea = info[j]['a0'] + info[j]['q_sign'] * ((lo + hi) / 2 + 180)
        r0 = HUB_D / 2 + 0.3
        hw['brake_felt'] = cq.Workplane('YZ').circle(3.0).extrude(3.0).translate((r0, 0, HC)).rotate((0, 0, 0), (0, 0, 1), ea)
        hw['brake_m3x8'] = cq.Workplane('YZ').circle(1.5).extrude(8.0).translate((r0 + 3.0, 0, HC)).rotate((0, 0, 0), (0, 0, 1), ea)
    for i, (sx, sy) in enumerate([(-1, -1), (1, -1), (1, 1), (-1, 1)]):
        hw['m3_%d' % i] = shcs_m3(sx * SCREW_XY, sy * SCREW_XY, LID_OUT, M3_L)
        hw['m3nut_%d' % i] = nut_m3(sx * SCREW_XY, sy * SCREW_XY, Z_M3NUT[0])
    for i, sx in enumerate((-1, 1)):
        hw['m2_%d' % i] = shcs_m2(sx * 13.5, 8.5, BOARD_FRONT, 6.0)   # rev6j: board 1.45 lower, so M2x6 again: tip 33.4, 0.55 under the lid face
    for i, sx in enumerate((-1, 1)):                 # rev6j: Qwiic plug (JST SHR-04V-S envelope) in each side-entry header + a 7 mm cable stub
        if j == 'J6' and sx > 0:                     # J6 = last board in the chain: its OUT (+x) stays empty (a plug there would hit link5, 4.6 mm3)
            continue
        hw['qwiic_plug_%d' % i] = box(4.4, 6.1, 2.8, (sx * (15.5 + 2.2), 0, BOARD_FRONT - 1.5))
        hw['qwiic_cable_%d' % i] = box(7.0, 4.2, 1.2, (sx * (19.9 + 3.5), 0, BOARD_FRONT - 1.5))
    pr = {'cover_frame': cover_frame((-1,) if j == 'J6' else (-1, 1)), 'cover_lid': cover_lid((-1,) if j == 'J6' else (-1, 1)), 'magnet_cap': magnet_cap(), 'outer_spacer': outer_spacer()}
    out = {k: to_world(v, O, n) for k, v in hw.items()}
    outp = {k: to_world(v, O, n) for k, v in pr.items()}
    return out, outp

BOARD = None
def board_world(j):
    global BOARD
    if BOARD is None:
        BOARD = cq.importers.importStep(BOARD_STEP).val()
    # KiCad STEP: front copper at +z (top 1.6), y = -KiCad y. Module: board front faces -z (the magnet), local y = KiCad y.
    b = BOARD.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180).translate(cq.Vector(0, 0, BOARD_BACK))
    return to_world(b, J[j]['O'], J[j]['n'])

# ------------------------------------------------------------------ links (built in world at q = 0)
def W(shape, j): return to_world(shape, J[j]['O'], J[j]['n'])

def housing_for(j, child_dir):
    """housing + stop lugs (+ brake ear) in world, for joint j whose child beam points along world child_dir at q = 0."""
    n = J[j]['n']; h = housing_block()
    a0 = ang_in_module(n, child_dir)
    # rotation sense: +q turns the child about +axis_q; module frame z = -n, so a positive q about the joint's own axis maps to
    # sign s in the module frame. Pitch joints turn about -y (tool up); J1 / J5 / J6 about +z / +z / +x (assumed).
    qaxis = {'J1': (0, 0, 1), 'J2': (0, -1, 0), 'J3': (0, -1, 0), 'J4': (0, -1, 0), 'J5': (0, 0, 1), 'J6': (1, 0, 0)}[j]
    zl = cq.Vector(-n[0], -n[1], -n[2]); s = 1.0 if zl.dot(cq.Vector(*qaxis)) > 0 else -1.0
    lo, hi = J[j]['lim']
    w_half = TAB_W / 2 if j in ('J1', 'J6') else NECK / 2   # stop tab on J1 / J6, else the child's neck
    lugs = [a0 + s * hi, a0 + s * lo]
    for a, side in ((lugs[0], s), (lugs[1], -s)):
        h = h.union(stop_lug(a, side, w_half))
    if J[j]['brake']:
        mid_unused = a0 + s * ((lo + hi) / 2 + 180)
        h = h.union(brake_ear(mid_unused))
    hw = W(h, j)
    hw = hw if hw.isValid() else hw.fix()            # rev2: the J6 flange + lug union came out invalid without fix()
    return hw, dict(lug_angles=[round(a, 1) for a in lugs], q_sign=s, a0=round(a0, 2))

def beam(p0, p1, w_plane, t_ax, axis):
    """rectangular beam from p0 to p1 (world), in-plane width w_plane, thickness t_ax along the joint axis direction 'axis'."""
    v = cq.Vector(*p1) - cq.Vector(*p0); L = v.Length
    xd = v.normalized(); zd = cq.Vector(*axis).normalized(); yd = zd.cross(xd)
    pl = cq.Plane(origin=cq.Vector(*p0), xDir=xd, normal=zd)
    return cq.Workplane(pl).center(L / 2, 0).rect(L, w_plane).extrude(t_ax / 2, both=True).val()

def hub_center(j):
    """world point at the middle of the hub plane on the joint axis."""
    O, n = J[j]['O'], J[j]['n']; zc = (HUB_Z[0] + HUB_Z[1]) / 2
    return tuple(O[i] - n[i] * zc for i in range(3))     # module z -> world -n * z ... (z negative -> along +n)

def housing_center(j):
    O, n = J[j]['O'], J[j]['n']; zc = HZ0 / 2
    return tuple(O[i] - n[i] * zc for i in range(3))

def stop_neck(j, d):
    """square-edged strip on the housing side of a child's neck (module r 6..37): the flat faces the stop lugs land on."""
    a = ang_in_module(J[j]['n'], d)
    return W(box(31.0, NECK, 4.6, (21.5, 0, HF - 2.3)).rotate((0, 0, 0), (0, 0, 1), a), j)

def one(name, s):
    """a finished print must be one valid solid (K-FUSE1)."""
    s = s.clean(); s = s if s.isValid() else s.fix(); v = [round(x.Volume(), 1) for x in s.Solids()]
    assert s.isValid() and len(v) == 1, (name, s.isValid(), v)
    return s.Solids()[0]

def fuse(*shapes):
    s = shapes[0]
    for t in shapes[1:]:
        s = s.fuse(t)
    s = s.clean()
    return s if s.isValid() else s.fix()

info = {}
def hubcut(shape, j):
    """cut the bolt-head socket + the rev6m set-screw pilot (HUBSET_OFF from the child beam / stop tab)."""
    return shape.cut(W(hub_cutter(hubset_ang(j)), j)).clean()



def ycyl(d, x, z, y0, y1):
    return cq.Workplane('XZ').center(x, z).circle(d / 2).extrude(y1 - y0).translate((0, y1, 0)).val()

def yhex(af, x, z, y0, y1):
    return cq.Workplane('XZ').center(x, z).polygon(6, af / math.cos(math.pi / 6)).extrude(y1 - y0).translate((0, y1, 0)).val()

def _rrect_x(x0, x1, w, h, r, rf):
    s = cq.Workplane('YZ').rect(w, h).extrude(x1 - x0).edges('|X').fillet(r).translate((x0, 0, 0))
    return s.faces('>X').edges().fillet(rf).val()


# ------------------------------------------------------------------ handle rev3 (user 2026-12-07): Wii Nunchuk clone in a printed D-guard
# User: Nunchuk clone (stick + Z trigger + C button is enough), grip turned upright like the reference photo (the controller hangs
# below the wrist; the old grip along the roll axis was hard to hold). H frame: origin on the J6 axis at the follower grip point XS,
# x fwd, z up at q6 = 0. The operator's hand hangs ~95 below the roll axis, so the forearm passes under the J6 / J5 modules.
# NUNCHUK ENVELOPE from a 3D SCAN (12-08): genuine RVL-004 scan (BitBuilt; top + bottom shells + C / Z buttons), sections by
# scratch nk_sections.py -> nunchuk_scan_sections.json. N frame: u along the TAIL axis from the cable-exit tip (u 0) to the head (u ~105),
# x_N = front (C / Z side), y_N = side. The body is a banana: the tail is a narrow wedge (u 9: 29 deep x 18 wide; u 24: 36 x 25), the
# head bends ~30 forward and the stick (d20 opening) points up-BACK at 45 deg to the tail axis. Clones: assume +-1-2 mm (no per-unit
# data); the cup clamps across the depth with a 4 mm take-up gap. (rev3 first used [E] ellipses 30 x 32 at the bottom: 10+ mm too wide.)
NK = json.load(open(os.path.join(HERE, 'nunchuk_scan_sections.json')))
RAKE = 15.0                  # tail axis raked 15 deg top-forward -> the stick axis leans ~30 deg back from vertical, toward the thumb
XB, ZB = -40.0, -139.0       # N origin (tail tip) in H: stick knob top at x ~ -5, z ~ -47 (~36 of thumb room under the top beam)
FT, FS = 12.0, 18.0          # D-guard bar thickness (y) and section (in plane); 12-08 lightening (user: 'whatever it recommends'), was 14 x 22
GR1, GR2, GE = 40.0, 40.0, 4.5
# rev6b (user 12-14 via main: "drop the loop on gello"): no guard in front of the fingers. A C-bracket in the y-z plane at x = XP:
# top arm from the hub stub out over the thumb to y = YS, side post down OUTSIDE the back of the hand (+y = outboard on the left arm),
# bottom arm back under the cup into the cup foot. Section CW (in plane) x CT (along x).
XP, YS, CW, CT, CR = -24.0, 58.0, 18.0, 18.0, 20.0   # rev6d: CW 16 -> 18 = stub / foot height, no steps (12-14 review)
C_SIDE = -1                  # rev6n (user 12-18: "itd be more intuitive for u to put ur hand on the open side"): the C (top arm, side post,
                             # bottom arm), the lap and the cable route move to the INBOARD side (-y on the left arm, i.e. the fingertip side);
                             # the back of the hand now faces the open side. Applied as a y-mirror of those parts (cup / clamp / Nunchuk stay).
def _MY(sh):
    return sh.mirror('XZ') if (C_SIDE < 0 and sh is not None) else sh
LAPT, LAP_Y0 = 16.0, (7.0, 19.0)
LAP_Y = tuple(C_SIDE * y for y in LAP_Y0)
LAPT_UNUSED = None   # rev6h: lap x -49..-33, y -9..26; nuts in SIDE-ENTRY slots at x -42..-39.4 from the lap's +z face (the y 6 back-face pocket of rev6g sat sealed under the neck: review 12-14 #1); M3x25   # rev6g: lap 7 -> 14 thick (torsion), screws in toward the neck, M3x30 heads counterbored 3 into the C (review 12-14 #2).   # rev6d: C body screwed to the hub stub's lap plate, 2 x M3x25 along x at z 0 (12-14 review: prints apart, both on their best face)   # YS 52 -> 58 (12-14 Astra: hand cleared the rest cradle's inner wall by 0.17 mm)  # rev5: top / bottom bend radius of the guard's centreline, edge rounding (12 thick -> nearly oval)
XF = 68.0                    # rev6: front post centre, inner face 59 = 24 ahead of C / Z (finger room 22). rev3-5: 76 (inner face 65: ~30 in front of the C / Z buttons, which reach H x ~35)
CUP_U, CUP_W = 22.0, 3.0     # cup height up the tail, wall
CUP_C, CUP_GAP = 0.75, 2.0   # radial clearance on the scanned section; half the take-up gap at the split (slack 1.5 < gap 4)
XC = 4.0                     # clamp split plane x_N (the tail's section centres are at x_N 3..7)
NUT_U = 11.0; LUG_Y = 18.0   # clamp screws (2 x M3x20 along x_N) at u 11, y +-18; nuts pressed into the front lugs
HX0 = HUB_END6 - XS          # J6 hub outer face in H x

def _N(shape):
    """N frame -> H frame (rake about y, then to the tail tip)."""
    return shape.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), RAKE).translate(cq.Vector(XB, 0, ZB))

def _hull2(P):
    P = sorted(set((round(x, 3), round(y, 3)) for x, y in P))
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for q in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], q) <= 0: lo.pop()
        lo.append(q)
    for q in reversed(P):
        while len(hi) >= 2 and cr(hi[-2], hi[-1], q) <= 0: hi.pop()
        hi.append(q)
    return lo[:-1] + hi[:-1]

def _offset_sec(pts, r, N=48):
    """convex section grown by r (Minkowski with a circle), resampled to N points by angle about the ORIGINAL centre (so the
    point k of every section sits at the same angle and the ruled loft does not twist)."""
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    H = _hull2([(x + r * math.cos(2 * math.pi * k / 24), y + r * math.sin(2 * math.pi * k / 24)) for x, y in pts for k in range(24)]) if r > 0 else _hull2(pts)
    out = []
    for k in range(N):
        t = 2 * math.pi * k / N; dx, dy = math.cos(t), math.sin(t); best = None
        for i in range(len(H)):
            px, py = H[i][0] - cx, H[i][1] - cy; qx, qy = H[(i + 1) % len(H)][0] - cx, H[(i + 1) % len(H)][1] - cy
            ex, ey = qx - px, qy - py; det = -dx * ey + ex * dy
            if abs(det) < 1e-12: continue
            s_ = (-px * ey + ex * py) / det; w = (dx * py - dy * px) / det
            if s_ > 0 and -1e-9 <= w <= 1 + 1e-9 and (best is None or s_ > best): best = s_
        out.append((cx + best * dx, cy + best * dy))
    return out

def _loft_secs(secs):
    """secs: [(u, [(x, y) * N])] -> ruled loft solid in the N frame (x_N, y_N, u)."""
    wires = [cq.Wire.makePolygon([cq.Vector(x, y, u) for x, y in pts], close=True) for u, pts in secs]
    sol = cq.Solid.makeLoft(wires, True)
    assert sol.Volume() > 0, 'loft failed (K-FUSE1)'
    return sol

def _secs_upto(u1, r):
    S = [(s['u'], _offset_sec(s['pts'], r)) for s in NK['sections'] if s['u'] <= u1]
    nxt = [s for s in NK['sections'] if s['u'] > u1]
    if nxt: S.append((u1, _offset_sec(nxt[0]['pts'], r)))       # the next (larger) section, moved down to u1: conservative
    return S

def nunchuk_envelope():
    body = _loft_secs([(s['u'], _offset_sec(s['pts'], 0.3)) for s in NK['sections']])
    st = NK['stick']; ax = cq.Vector(st['axis_x'], 0, st['axis_u'])
    base = cq.Vector(st['base_x'], st['base_y'], st['base_u']) - ax * 3.0
    knob = cq.Solid.makeCylinder(9.5, 12.0, base, ax)                       # d19 stick cap, ~9 above the shell
    c0 = NK['sections'][0]['pts']; cx0 = sum(p[0] for p in c0) / len(c0)
    tail = cq.Solid.makeCylinder(3.0, 12.5, cq.Vector(cx0, 0, -12.0), cq.Vector(0, 0, 1))   # cable strain relief d6
    s = body.fuse(knob).fuse(tail).clean()
    assert s.Volume() > 50000, 'nunchuk envelope fuse failed (K-FUSE1): %.0f' % s.Volume()
    return _N(s)

def hand_envelope():
    """rev6: the operator's hand as a keep-out (H frame), rigid with link 6: fist = Nunchuk grip u 24..72 grown 20 (fingers),
    thumb = d24 rod from the grip's back-top to above the stick, palm heel = d50 x 40 rod going back from the palm's back, above the clamp.
    The fist starts 8 above the cup lip (u 30; fingers can't wrap through the cup / clamp: gello_r6 run 1 had them at u 24 -> 1788 mm3
    in the clamp). The forearm is NOT modelled: it pivots at the wrist, so it is free to angle away (gello_r6 run 1 used a rigid 80 mm
    stub, which the J4 cover brushed only at J5 > 60 deg at 'reach', 30-60 mm behind the palm heel).
    Checked against every OTHER link and module (not the guard, which the fingers sit inside by design: see check_arm 'hand vs guard')."""
    fist = _loft_secs([(s['u'], _offset_sec(s['pts'], 20.0)) for s in NK['sections'] if CUP_U + 8.0 <= s['u'] <= 72.0])
    st = NK['stick']; ax = cq.Vector(st['axis_x'], 0, st['axis_u']); top = cq.Vector(st['base_x'], 0, st['base_u']) + ax * 14.0
    a = cq.Vector(-12.0, 0, 64.0); d = top - a
    thumb = cq.Solid.makeCylinder(12.0, d.Length, a, d.normalized()).fuse(cq.Solid.makeSphere(12.0).translate(top))
    hand = _N(fist.fuse(thumb).clean())
    p = cq.Vertex.makeVertex(-22.0, 0, 58.0); p = _N(p)      # palm heel on the grip's back, above the cup + clamp (u 33..83)
    wrist = cq.Solid.makeCylinder(25.0, 40.0, cq.Vector(p.X + 12.0, 0, p.Z), cq.Vector(-1, 0, 0))
    return hand.fuse(wrist).clean()

NUT_AF = 5.65     # USER 2026-12-18: every M3 pocket 5.65 true AF (cad/common/nut_pockets.py); rev6d: M3 nut pockets AF 5.5 + 0.2 (12-14 review: an exact 5.5 pocket splits thin lugs)
def handle_parts():
    """{name: shape} in the H frame. '_handle_frame' (D-guard + cup front half) is fused with the J6 hub by build_links."""
    P = {}
    ucut = CUP_U + 1.0
    cav = _loft_secs([(-0.6, _offset_sec(NK['sections'][0]['pts'], CUP_C))] + _secs_upto(ucut + 3.0, CUP_C)[0:])
    outS = _secs_upto(ucut, CUP_C + CUP_W)
    cup_out = _loft_secs([(-4.0, outS[0][1])] + outS)
    for s in (-1, 1):
        lug = box(18.0, 13.0, 14.0, (XC, s * LUG_Y, NUT_U)).edges('|X').fillet(3.5)
        try: lug = lug.edges('not |X').fillet(2.0); ROUND['clamp lug edges'] = 2.0          # rev6d: no hard lug edges
        except Exception: ROUND['clamp lug edges'] = 'FAILED'
        cup_out = cup_out.fuse(lug.val())   # clamp lugs (rev6d: 10 -> 13 wide, ~3 mm walls round the nut)
    c0 = NK['sections'][0]['pts']; cx0 = sum(p[0] for p in c0) / len(c0)
    cup = cup_out.cut(cav).cut(cyl(8.0, -5.0, 0.1, cx0, 0).val())                                   # cable exit through the floor
    for s in (-1, 1):
        cup = cup.cut(cq.Workplane('YZ').center(s * LUG_Y, NUT_U).circle(M3_CLR / 2).extrude(40).translate((XC - 20, 0, 0)).val())
    front = cup.intersect(box(80, 80, 60, (XC + 40 + CUP_GAP, 0, 10)).val())                         # x_N > XC + 2 (4 mm take-up gap)
    back = cup.intersect(box(80, 80, 60, (XC - 40 - CUP_GAP, 0, 10)).val())
    for s in (-1, 1):
        front = front.cut(cq.Workplane('YZ').center(s * LUG_Y, NUT_U).polygon(6, NUT_AF / math.cos(math.pi / 6)).extrude(2.6).translate((XC + 9.0 - 2.4, 0, 0)).val())
    # rev6b C-bracket (no loop): hub stub along x (12 x 18, as the old top beam), then the C in the y-z plane at x = XP
    zbar = ZB - 4.0 - FS / 2 - 1.0
    xb0 = XB + 8.0                                                            # cup foot starts ahead of the cable, which drops down behind it
    xl0 = XP - CT / 2 - LAPT                                                   # lap back face (x -49); the C's back face is XP - CT / 2 = -33
    # rev6g: the 12 x 18 stub is gone: a round d20 neck from the hub face (r 10.3, on its flat) into a 14 mm lap (review 12-14 #2)
    neck = (cq.Workplane('XZ').moveTo(0, 0).lineTo(0, 10.3).spline([(2.5, 9.4), (xl0 - HX0 - 2.5, 8.3), (xl0 - HX0, 9.0)], tangents=[(0.3, -1), (0.35, 1)], includeCurrent=True).lineTo(xl0 + 1.0 - HX0, 9.0)   # rev6h: waist d16.6, flares into the lap (built-in root blend, d18 = lap height)
            .lineTo(xl0 + 1.0 - HX0, 0).close().revolve(360, (0, 0, 0), (1, 0, 0)).translate((HX0, 0, 0)).val())
    lap = _MY(box(LAPT, 26.0 + CW / 2, FS, (xl0 + LAPT / 2, (26.0 - CW / 2) / 2, 0.0)).edges('|X').fillet(8.5).edges('#X').fillet(1.5).val())   # y -9..26 (rev6n: mirrored by C_SIDE)
    holes = [cq.Workplane('YZ').center(y, 0.0).circle(M3_CLR / 2).extrude(LAPT + CT + 2.0).translate((xl0 - 1.0, 0, 0)).val() for y in LAP_Y]
    XN0 = XP - CT / 2 - 9.0                                                    # nut slot x -42..-39.4 (2.6), clear of the neck root fillet (x < -46)
    pockets = [box(2.6, NUT_AF, 12.6, (XN0 + 1.3, y, 2.705)).val() for y in LAP_Y]   # 12-15 Astra #5: floor -3.005 -> -3.595 (nut corner at -3.175)                 # AF 5.7 slot from z +9 down to z -3: the nut drops in from the top
    pockets.append(cq.Workplane('YZ').circle(3.0).extrude(LAPT + 12.0).translate((HX0 - 1.0, 0, 0)).val())   # rev6h: d6 vent / knock-out bore on the J6 axis (review #6)
    hubpart = cq.Workplane().add(neck.fuse(lap))
    ROUND['neck root'] = 'flare in the neck profile'
    hubpart = hubpart.val()   # 12-15 Astra #14: the key stood 2 proud of the lap's bed face (both parts print on this face), so it is gone; strength_check row 'lap screws bearing'
    for h in holes + pockets: hubpart = hubpart.cut(h)
    e, _c, _s = ribbon((-CW / 2, 0.0), 0, [('L', YS - CR + CW / 2), ('A', CR, -90), ('L', -zbar - 2 * CR), ('A', CR, -90), ('L', YS - CR)], [(0, CW / 2)])
    cb = slab('c bracket', e, CT, GE)                                         # local (y, z, x)
    cb = cb.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 90).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 90).translate(cq.Vector(XP, 0, 0))
    # rev6g: full-round top-arm end (a fillet on the slab's end edges never took: review 12-14 #13): ribbon from y 0 + a rim-rounded d18 disc
    corner = box(CT + 2, CW / 2 + 1.0, CW + 2, (XP, -CW / 4 - 0.5, 0)).cut(cq.Workplane('YZ').circle(CW / 2).extrude(CT + 4).translate((XP - CT / 2 - 2, 0, 0))).val()
    cb = cb.cut(corner).clean()
    assert cb.isValid() and len(cb.Solids()) == 1 and cb.Volume() > 70000, 'C top-arm end round'
    try:
        r_ = cq.Workplane().add(cb).edges(cq.selectors.BoxSelector((XP - CT, -CW, -CW), (XP + CT, -0.5, CW))).fillet(1.5).val()
        if r_.isValid() and r_.Volume() > 0.98 * cb.Volume(): cb = r_; ROUND['C top-arm end'] = 1.5
        else: ROUND['C top-arm end'] = 'sharp (fillet invalid)'
    except Exception: ROUND['C top-arm end'] = 'sharp (fillet failed)'
    guard = _MY(cb)                                                           # rev6n C_SIDE
    # cup foot along x under the cup (widens 12 -> 24 in plan), from just behind the C's bottom arm to the cup front
    # pad: web from the bottom bar up the cup's FRONT half (x_N > XC + CUP_GAP), 24 wide (|y_N| <= 12: clear of the lug nut pockets
    # at |y| 14.8..21), from below the bar to the cup top. 12-08 cut-face renders: a pad only to u -4 / u 2 left the cup's curved front
    # underside floating over the bar and a ~7 mm neck at y 0 (LESSONS K-FUSEJOINT1). The Nunchuk cavity is cut out afterwards.
    fx1 = max(p[0] for u_, pts in outS for p in pts)
    pad = box(fx1 + 1.0 - (XC + CUP_GAP), 24.0, ucut + 20.0, ((fx1 + 1.0 + XC + CUP_GAP) / 2, 0, (ucut - 20.0) / 2)).edges('|Z and >X').fillet(11.5).edges('|Z and <X').fillet(5.0).val()   # rev5b: half-round front
    padH = _N(pad).intersect(box(300.0, 100.0, 100.0, (xb0 + 150.0, 0, zbar - FS / 2 + 50.0)).val())          # trimmed to the bar's underside / end
    # cup foot along x under the cup (24 wide), flush with the C's back face; rev6d: ends 4 past the pad's front with a full-round nose
    # (rev6c ran it on to x 30, a leftover of the old loop's front post: 12-14 review)
    xf_end = padH.BoundingBox().xmax + 4.0; x0f = XP - CT / 2
    e, _c, _s = ribbon((x0f, 0.0), 0, [('L', xf_end - 12.0 - x0f)], [(0, 12.0)])
    boat = slab('cup foot', e, FS, 3.0)
    nose = cyl(24.0, -FS / 2, FS / 2, xf_end - 12.0, 0).edges().fillet(3.0).val()      # rev6g: full-round nose as a rim-rounded disc
    boat = boat.fuse(nose).clean()
    assert boat.isValid() and len(boat.Solids()) == 1, 'foot nose'
    boat = boat.translate(cq.Vector(0, 0, zbar))
    # rev6g cable route (review 12-14 #6/#7): cup floor exit (behind the C) -> up the C's BACK face (x -33; the cradle and heel wrap the
    # post's other faces with 1.5 mm) -> keeper 2 on the post's back face at z -40 -> over the top bend -> keeper 1 on the top arm's top
    # face at y 34 -> service loop to J6 / J5. Keeper local frame: side face y = 0, beam at +y, x along the beam, z = beam height.
    def tm(sh, rows, t):
        if sh is None: return None
        from OCP.gp import gp_Trsf
        T = gp_Trsf(); T.SetValues(*[x for r, v in zip(rows, t) for x in list(r) + [v]])
        return sh.moved(cq.Location(T))
    k1 = [tm(sh, ((0, 0, 1), (-1, 0, 0), (0, -1, 0)), (XP, 34.0, CW / 2)) for sh in cable_keeper(CT, CW)]        # x -> -y, y -> -z, z -> +x: screw into the front face
    zpk = -40.0                                                               # rev6f: above the park cradle (fork top z -61.5)
    k2 = [tm(sh, ((0, 1, 0), (0, 0, 1), (1, 0, 0)), (XP - CT / 2, YS, zpk)) for sh in cable_keeper(CW, CT)]       # x -> +z, y -> +x, z -> +y: screw into the outer face
    k3 = [tm(sh, ((0, 1, 0), (1, 0, 0), (0, 0, -1)), (XP - CT / 2, 30.0, zbar)) for sh in cable_keeper(CW, CT)]   # rev6h keeper 3: bottom arm back face, screw into the bottom face (review #4)
    cbody = guard.fuse(boat).fuse(_N(front)).fuse(padH).cut(_N(cav)).cut(_N(cyl(8.0, -30.0, 0.1, cx0, 0).val())).cut(_MY(k1[2])).cut(_MY(k2[2])).cut(_MY(k3[2]))
    for h in holes: cbody = cbody.cut(h)
    for y in LAP_Y:                                                           # M3x30 heads counterbored 3 into the C's front face
        cbody = cbody.cut(cq.Workplane('YZ').center(y, 0.0).circle(3.3).extrude(4.0).translate((XP + CT / 2 - 3.0, 0, 0)).val())
    kc, ks = k1[0], k1[1]
    frame = hubpart
    assert frame.Volume() > 8000 and len(frame.Solids()) == 1, 'hub part (K-FUSE1): %.0f' % frame.Volume()
    assert cbody.Volume() > 50000 and len(cbody.Solids()) == 1, 'C body (K-FUSE1): %.0f' % cbody.Volume()
    if kc is not None:                                                        # rev6l ZIPTIE: no keeper clips / screws
        P['keeper_handle'] = kc; P['keeper_handle_m3x10'] = ks
        P['keeper_handle2'] = k2[0]; P['keeper_handle2_m3x10'] = k2[1]
        P['keeper_handle3'] = k3[0]; P['keeper_handle3_m3x10'] = k3[1]
    P['_handle_frame'] = frame.clean()
    P['handle_cbody'] = cbody.clean()
    for i, y in enumerate(LAP_Y):                                              # M3x25 from the C's front face (head in a 3 deep counterbore), nut in the lap's side slot
        P['handle_lap_m3x25_%d' % i] = (cq.Workplane('YZ').center(y, 0.0).circle(1.5).extrude(25.0).translate((XP + CT / 2 - 3.0 - 25.0, 0, 0))
                                        .union(cq.Workplane('YZ').center(y, 0.0).circle(2.75).extrude(3.0).translate((XP + CT / 2 - 3.0, 0, 0))).val())
        P['handle_lap_nut_%d' % i] = (cq.Workplane('YZ').center(y, 0.0).transformed(rotate=(0, 0, 30)).polygon(6, 5.5 / math.cos(math.pi / 6)).extrude(2.4).translate((XN0 + 0.1, 0, 0))
                                      .cut(cq.Workplane('YZ').center(y, 0.0).circle(1.5).extrude(4).translate((XN0 - 1, 0, 0))).val())
    P['handle_clamp'] = _N(back)
    assert P['handle_clamp'].Volume() > 2000, 'clamp half (K-FUSE1)'
    for i, s in enumerate((-1, 1)):
        P['handle_m3x20_%d' % i] = _N(cq.Workplane('YZ').center(s * LUG_Y, NUT_U).circle(1.5).extrude(20.0).translate((XC - 9.0, 0, 0))
                                      .union(cq.Workplane('YZ').center(s * LUG_Y, NUT_U).circle(2.75).extrude(3.0).translate((XC - 12.0, 0, 0))).val())
        P['handle_nut_%d' % i] = _N(cq.Workplane('YZ').center(s * LUG_Y, NUT_U).polygon(6, 5.5 / math.cos(math.pi / 6)).extrude(2.4)
                                    .translate((XC + 9.0 - 2.4, 0, 0)).cut(cq.Workplane('YZ').center(s * LUG_Y, NUT_U).circle(1.5).extrude(4).translate((XC + 5, 0, 0))).val())
    P['nunchuk_clone_envelope'] = nunchuk_envelope()
    P['handle_hand_env'] = hand_envelope()
    info['handle'] = dict(hand_in=HAND_IN, c_bracket=dict(XP=XP, YS=YS, CW=CW, CT=CT, CR=CR), zbar=round(zbar, 1), XF=XF, XB=XB, ZB=ZB, rake=RAKE, hub_face_x=round(HX0, 1), source='scan sections')
    return P

def H(shape):
    return shape.translate(cq.Vector(XS, 0, ZJ4))

# ------------------------------------------------------------------ rest r6p (12-19, user via main: "look at how the other arm did it, the rest was
# behind and the arm was close to horizontal (like the rest pose of the real arm"). PARK folds the arm like the V2 follower's rest pose (V2 PARK
# J2 186 / J3 -181.5 / J4 92 in its own convention: upper arm back, forearm folded over it): upper arm pointing straight back, level (J2 180),
# forearm folded over it 1.5 deg from its stop (J3 -178), tool line level (J4 = -(J2 + J3)), J5 = J6 = 0: the handle hangs upright in front
# of the shoulder, the open U inboard as before. Two prints per arm, each on the arm's own 2020 bar with 2 x M5x12 + hammer nuts:
#  - rest POST behind the base (like the sample photo): a short column under the upper arm's beam ~85 behind J2 (x -94 .. -74), flat top
#    touching the beam's bottom face at PARK. It carries the J2 load (the handle's reaction + the arm's own balance both push the elbow down).
#    The beam never goes below level (J2 stop 183 = 3 deg past PARK), so nothing else in any pose can reach it at J1 = 0.
#  - handle STAND in front of the base: a seat under the C-body's bottom arm on its inboard side (y < -16), OUT of the upper arm's plane
#    (y -10 .. 23): at zero / J2 -8 the beam sweeps down to z ~118 over the stand's x, below the handle's park height (147), so a seat in the
#    arm's plane would be hit. It carries the forearm (J3) and the wrist (J4). Park procedure: J2 to 180 with the forearm raised (J3 + 30,
#    the beam lands on the post), then fold J3 only: the handle drops along its arc (near vertical there) into the seat.
PARK = {'J2': 180, 'J3': -178, 'J4': -2}      # r6p: J3 1.5 from its stop (lower handle: the stand top stays under the beam at zero), J2 3 from its stop (the post takes it), tool line level
PARK_VIA = dict(PARK, J3=PARK['J3'] + 30)     # entry: J2 / J4 at PARK, forearm 30 deg up; then J3 only
PARK_SWEEP = 4.0                             # deg of J3 unfold swept into the seat (the handle rises ~29 out of it)
SEAT_C, SEAT_W, SEAT_D = 1.0, 4.0, 8.0       # clearance, wall, wall height above the C's bottom face (top ~147, 2 under the beam at zero)
SEAT_Y1 = -16.0                              # seat inboard of y -16 (beam side face y -10 + 6)
BASE_X1 = 110.0                              # rev6n: base foot front end
REST_PLATE_T = 8.0                           # foot plate on the bar (stand and post)
POST_X, POST_Y = (-94.0, -74.0), 12.0        # post column (world x at q = 0 / PARK, J1 = 0), half width in y
POST_PLATE_X, POST_M5_X = (-108.0, -62.0), (-101.0, -68.0)
CRADLE_C, CRADLE_TOP, CRADLE_LEAD = 1.25, 160.0, 2.5   # r6p2 (user 12-19 'posts shld wrap around the arm'): U cradle, 1.25 a side,
                                             # walls to z 160 (beam centreline 162.2), 2.5 x 45 deg lead-in on the inner top edges

_HP = {}
def _handle_low(q, ztop):
    """world: the handle's C-body + clamp + Nunchuk below ztop, at pose q."""
    if not _HP: _HP.update(handle_parts())
    hp = _HP; loc = pose_locs(q)[6]
    lim = box(800.0, 800.0, 400.0, (0, 0, ztop - 200.0)).val()
    out = None
    for k in ('handle_cbody', 'handle_clamp', 'nunchuk_clone_envelope'):
        c = H(hp[k]).moved(loc).intersect(lim)
        if c.Volume() > 1.0: out = c if out is None else out.fuse(c)
    return out.clean()

def rest_parts():
    """handle stand (world, at PARK). Returns (stand, M5 x list, info)."""
    if not _HP: _HP.update(handle_parts())
    hp = _HP; loc = pose_locs(PARK)[6]
    zb = H(hp['handle_cbody']).moved(loc).BoundingBox().zmin                  # C-body bottom face at PARK
    ztop = zb + SEAT_D + 2.0
    low = _handle_low(PARK, ztop)
    sel = low.intersect(box(800.0, 800.0, 30.0, (0, SEAT_Y1 - 400.0, zb + 10.0)).val()).BoundingBox()   # the part over the seat (y < SEAT_Y1)
    x0, x1 = sel.xmin - SEAT_C - SEAT_W, sel.xmax + SEAT_C + SEAT_W
    y0 = sel.ymin - SEAT_C - SEAT_W
    blk = box(x1 - x0, SEAT_Y1 - y0, SEAT_D + 14.0, ((x0 + x1) / 2, (y0 + SEAT_Y1) / 2, zb + SEAT_D - (SEAT_D + 14.0) / 2)).edges('|Z').fillet(3.0).val()
    col = box(x1 - x0 - 4.0, SEAT_Y1 - y0 - 2.0, zb - 10.0 - (Z_MOUNT + REST_PLATE_T) + 1.0,
              ((x0 + x1) / 2, (y0 + 2.0 + SEAT_Y1) / 2, (zb - 10.0 + Z_MOUNT + REST_PLATE_T - 1.0) / 2)).edges('|Z').fillet(3.0).val()
    xm = (x0 - 8.0, x1 + 8.0)
    assert xm[0] - 7.0 >= BASE_X1 + 2.0, ('stand plate on the base foot', xm)
    plate = box(xm[1] - xm[0] + 14.0, 15.0 - (y0 + 2.0), REST_PLATE_T, ((xm[0] + xm[1]) / 2, (15.0 + y0 + 2.0) / 2, Z_MOUNT + REST_PLATE_T / 2)).edges('|Z').fillet(6.0).val()
    stand = blk.fuse(col).fuse(plate)
    # swept cutter: the handle's low part (cut at PARK) carried along J3 = PARK .. PARK + PARK_SWEEP (unfold lifts it out), copies +-SEAT_C
    # in x / y (not z: it sits on the floor). The piece is cut once at PARK and moved by pose(q) * pose(PARK)^-1.
    # r6p (K-FUSEDCUTTER1): the 85 copies are cut one by one; fusing them first gave a near-empty cutter (353 of ~5800 mm3 removed)
    inv = loc.inverse
    tools = []
    for i in range(int(PARK_SWEEP / 0.25) + 1):
        q = dict(PARK); q['J3'] = PARK['J3'] + 0.25 * i
        w = low.moved(pose_locs(q)[6] * inv)
        for dx, dy in ((0, 0), (SEAT_C, 0), (-SEAT_C, 0), (0, SEAT_C), (0, -SEAT_C)):
            tools.append(w.translate(cq.Vector(dx, dy, 0)))
    for tl in tools:                                  # one copy at a time (a single 85-tool cut ran > 1 h)
        stand = stand.cut(tl)
    for x in xm:
        stand = stand.cut(cyl(M5_CLR, Z_MOUNT - 1, Z_MOUNT + REST_PLATE_T + 1, x, 0).val())
    stand = stand.clean()
    assert stand.isValid() and len(stand.Solids()) == 1, 'rest stand (K-FUSE1): %d solids' % len(stand.Solids())
    bs = stand.BoundingBox()
    inf = dict(park=PARK, park_via=PARK_VIA, sweep_deg=PARK_SWEEP, x=[round(bs.xmin, 1), round(bs.xmax, 1)], y=[round(bs.ymin, 1), round(bs.ymax, 1)],
               top_z=round(bs.zmax, 1), M5_x=[round(x, 1) for x in xm], seat_floor_z=round(zb, 2),
               seat_point=[round((sel.xmin + sel.xmax) / 2, 2), round((sel.ymin + SEAT_Y1) / 2, 2), round(zb, 2)])
    return stand, list(xm), inf

def post_parts(link2):
    """rest post (world, at PARK) = a U cradle round the upper arm's beam + foot plate on the bar. r6p2 (user 12-19: "the posts shld prolly
    wrap around the arm"): the column rises to CRADLE_TOP with a channel CRADLE_C wider than the beam each side; the channel floor is a plane
    along the beam underside (0.05 below it at the column's x ends; the underside falls ~1.4 mm over the 20 mm) and carries the arm; the
    walls only stop it sideways. The arm drops in by turning about J2 (an axis along y), so walls normal to y never meet that arc; the
    inner top edges get a CRADLE_LEAD x 45 deg lead-in. Symmetric in y (the beam is y -6 .. 6 at J1 = 0): one part for both arms.
    Returns (solid, info)."""
    beam = link2.moved(pose_locs(PARK)[2])
    def sec(x): return beam.intersect(box(0.5, 80.0, 80.0, (x, 0, 160.0)).val()).BoundingBox()
    def zlow(x): return sec(x).zmin - 0.05
    za, zb_ = zlow(POST_X[0] + 0.25), zlow(POST_X[1] - 0.25)
    assert min(za, zb_) > 120.0, (za, zb_)
    ys = [sec(x) for x in (POST_X[0] - 10, POST_X[0], sum(POST_X) / 2, POST_X[1], POST_X[1] + 10)]
    yh = max(max(-s.ymin, s.ymax) for s in ys)                                   # beam half width over the cradle (+-10 for the entry arc)
    yin = yh + CRADLE_C
    assert yin + CRADLE_LEAD < POST_Y - 2.0, ('cradle walls too thin', yin)
    assert CRADLE_TOP < min((s.zmin + s.zmax) / 2 for s in ys), 'cradle walls above the beam centreline'
    zp = Z_MOUNT + REST_PLATE_T
    col = box(POST_X[1] - POST_X[0], 2 * POST_Y, CRADLE_TOP - (zp - 1.0), (sum(POST_X) / 2, 0, (CRADLE_TOP + zp - 1.0) / 2)).edges('|Z').fillet(3.0).val()
    plate = box(POST_PLATE_X[1] - POST_PLATE_X[0], 30.0, REST_PLATE_T, (sum(POST_PLATE_X) / 2, 0, Z_MOUNT + REST_PLATE_T / 2)).edges('|Z').fillet(6.0).val()
    post = col.fuse(plate)                                    # no foot gussets (M5 heads 1.75 / 2.75 from the column)
    def zf(x): return za + (zb_ - za) * (x - POST_X[0]) / (POST_X[1] - POST_X[0])
    xa, xb = POST_X[0] - 1.0, POST_X[1] + 1.0
    ch = [(xa, zf(xa)), (xb, zf(xb)), (xb, CRADLE_TOP + 2.0), (xa, CRADLE_TOP + 2.0)]
    chan = cq.Workplane('XZ').polyline(ch).close().extrude(-2 * yin).translate((0, -yin, 0)).val()
    post = post.cut(chan)
    zl = CRADLE_TOP - CRADLE_LEAD
    for s in (1, -1):                                         # lead-in: triangle in yz, along x through the column
        tri = cq.Workplane('YZ').polyline([(s * yin, zl), (s * (yin + CRADLE_LEAD + 1.0), CRADLE_TOP + 1.0), (s * yin, CRADLE_TOP + 1.0)]).close() \
            .extrude(xb - xa).translate((xa, 0, 0)).val()
        post = post.cut(tri)
    for x in POST_M5_X:
        post = post.cut(cyl(M5_CLR, Z_MOUNT - 1, zp + 1, x, 0).val())
    post = post.clean()
    assert post.isValid() and len(post.Solids()) == 1, 'rest post (K-FUSE1): %d solids' % len(post.Solids())
    assert beam.intersect(post).Volume() < 0.01, 'post cuts into the beam'
    inf = dict(x=list(POST_PLATE_X), M5_x=list(POST_M5_X), contact=[round(sum(POST_X) / 2, 2), 0.0, round((za + zb_) / 2, 2)], top_z=[round(za, 3), round(zb_, 3)],
               col_x=list(POST_X), col_half_y=POST_Y, chan_xz=[[round(x, 4), round(z, 4)] for x, z in ch], chan_half_y=round(yin, 4),
               wall_top=CRADLE_TOP, lead=CRADLE_LEAD, beam_half_y=round(yh, 4))
    return post, inf

# ------------------------------------------------------------------ cable keepers (rev3): one printed C-clip + 1 screw each
# The 12-way 1.27 ribbon (15.2 wide) and the Nunchuk's round cable (~3.5) lie flat on a beam's SIDE face (22 tall); the clip hooks
# under the beam's bottom edge and is screwed down into the top face (M3x10 thread-forming into a d2.5 pilot, no nut). Slides on
# sideways over the cable after it is laid; no snaps, no ties, no tape. Local frame: side face at y = 0, beam at y > 0, x along it.
KP_L, KP_G, KP_T, KP_F = 14.0, 5.0, 3.0, 8.0       # length along the beam, cable gap, wall, flange reach onto the top face
ZIPTIE = True                                     # rev6l (user 12-18): "we dont need these brackets for the wires, js put holes where they r
ZT_L, ZT_W = 5.0, 2.5                             # through the middle of the beam and we can ziptie": no keeper clip / M3x10; a 5 (along the beam)
                                                  # x 2.5 slot through the full beam thickness at mid-height (ties up to 3.6 wide), same sites
def cable_keeper(h, t=None):
    """(clip, screw, pilot) for a beam h tall, local frame centred on the beam's mid-height (face y = 0, beam at +y, x along the beam).
    rev6l ZIPTIE: (None, None, slot) - the cutter is a zip-tie slot through the beam thickness t (default SOCK_W)."""
    if ZIPTIE:
        t = SOCK_W if t is None else t
        slot = cq.Workplane('XZ').slot2D(ZT_L, ZT_W).extrude(-(t + 2.0)).translate((0, -1.0, 0)).val()
        return None, None, slot
    y0 = -(KP_G + KP_T)
    web = box(KP_L, KP_T, h + 2 * KP_T, (0, y0 + KP_T / 2, 0)).val()
    top = box(KP_L, KP_F - y0, KP_T, (0, (y0 + KP_F) / 2, h / 2 + KP_T / 2)).val()
    lip = box(KP_L, 3.0 - y0, KP_T, (0, (y0 + 3.0) / 2, -h / 2 - KP_T / 2)).val()
    clip = web.fuse(top).fuse(lip).cut(cyl(M3_CLR, h / 2 - 1, h / 2 + KP_T + 1, 0, 5.0).val()).clean()
    screw = cyl(5.5, h / 2 + KP_T, h / 2 + KP_T + 3.0, 0, 5.0).val().fuse(cyl(2.5, h / 2 + KP_T - 10.0, h / 2 + KP_T, 0, 5.0).val())
    pilot = cyl(2.5, h / 2 - 9.0, h / 2 + 0.1, 0, 5.0).val()
    return clip, screw, pilot

def keeper_at(x, y_face, inward, zc, h, t=None):
    """keeper parts moved to a beam side face at y = y_face (beam on the inward = +1 / -1 side), x along the beam, mid-height zc."""
    out = []
    for sh in cable_keeper(h, t):
        if sh is None: out.append(None); continue
        if inward < 0:
            sh = sh.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 180)
        out.append(sh.translate(cq.Vector(x, y_face, zc)))
    return out

# ------------------------------------------------------------------ links (built in world at q = 0)
EXTRA = {}       # link index -> {name: shape} (handle internals): placed with that link
def build_links():
    L = {}
    for i in range(7):
        EXTRA[i] = {}
    # ---- link 0: base = J1 housing + side walls (corners left open for the M3 nut slots) + foot on a 2020 bar (2 x M5 hammer nuts)
    h1, info['J1'] = housing_for('J1', (1, 0, 0))
    O1z = J['J1']['O'][2]
    # mounting face Z_MOUNT sits below the J1 lid so the IDC plug + ribbon fit under it (the J1-axis offset is kinematically free)
    zw1 = O1z - HZ0                                      # wall top = J1 housing hub-side face
    stand, rest_m5x, rest_inf = rest_parts()           # rev6n: separate rest stand on the bar (EXTRA[0]), no cradle on the base
    EXTRA[0]['rest_stand'] = stand
    P_floor = (BASE_X1 - 16.0, 0.0, 0.0)              # rev6n: only sets the base outline's front end now
    xf1 = P_floor[0] + 16.0
    # rev5: plan outline = one closed spline, wide round J1, waist, small round end under the cradle
    yc = 0.0                                                              # rev6n: symmetric front end (no cradle)
    half = [(-40.0, 26.0), (-15.0, 30.0), (15.0, 30.0), (40.0, 26.5), (78.0, 17.5)]
    endp = [(BASE_X1 - 12.0, 14.0, 0.0)]                                  # rev6n: short round front end (no cradle column)
    outl = [(-58.0, 0.0)] + half + [(x, h + k * yc) for x, h, k in endp] + [(xf1 + 2.0, yc)] + [(x, -h) for x, h, k in reversed(endp)] + [(x, -y) for x, y in reversed(half)]
    plan = lambda z0, z1: cq.Workplane().spline(outl, periodic=True).close().extrude(z1 - z0).translate((0, 0, z0))
    foot = plan(Z_MOUNT, Z_MOUNT + FOOT_T).faces('>Z').edges().fillet(3.0)
    # side walls: concave from the housing down to the foot, trimmed to the same outline
    side = lambda: (cq.Workplane('XZ').moveTo(-15.0, zw1 - 0.5).lineTo(15.0, zw1 - 0.5).lineTo(15.0, 44.0).spline([(21.0, 14.0), (46.0, Z_MOUNT + 4.0)], tangents=[(0, -1), (1, -0.35)], includeCurrent=True)
            .lineTo(-46.0, Z_MOUNT + 4.0).spline([(-21.0, 14.0), (-15.0, 44.0)], tangents=[(1, 0.35), (0, 1)], includeCurrent=True).lineTo(-15.0, zw1 - 0.5).close())
    walls = [side().extrude(WALL_T / 2, both=True).translate((0, s * (HALF + WALL_T / 2), 0)).intersect(plan(Z_MOUNT, zw1)).val() for s in (-1, 1)]
    foot = foot.cut(box(46.0, 38.8, 30.0, (0, 0, Z_MOUNT)))          # J1 lid: IDC plug, nyloc socket, 4 x M3x50 from below. rev6m (Codex 12-18 #8): 44 x 38 -> 46 x 38.8
                                                                      # (the 38 frame and the 43.9 lid lugs pass through with 0.4 / 1.05 a side)
    M5X = [-42.0, 38.0, P_floor[0] - 26.0]; M5Y = [0.0, 0.0, 0.0]          # all three on the 2020 rail at y 0 (12-14 Astra: y 36 missed it)
    foot = foot.cut(cq.Workplane().pushPoints(list(zip(M5X, M5Y))).circle(M5_CLR / 2).extrude(FOOT_T + 2).translate((0, 0, Z_MOUNT - 1))).val()
    info['base'] = dict(M5_x=M5X, M5_y=M5Y, foot_x=(-58.0, round(xf1, 1)), rest_stand=rest_inf)
    frame_gap = box(46.0, SQ + 0.8, O1z - (Z_MOUNT - 1.0), (0, 0, (O1z + Z_MOUNT - 1.0) / 2))   # rev6m #8: walls 0.4 clear of the J1 frame below the housing face
    L['link0_base'] = one('link0', fuse(h1, *walls, foot).cut(W(module_relief(), 'J1')).cut(frame_gap.val()))
    # ---- link 1: turret = J1 hub (+ stop tab) + post up to the J2 housing (inboard of the upper arm plane)
    h2, info['J2'] = housing_for('J2', (1, 0, 0))
    hub1 = W(hub_disc(info['J1']['a0']), 'J1')
    z_top1 = O1z - HUB_Z[0]
    yp = J['J2']['O'][1] + 9.6; zj = z_top1 + 30.0; wt = 12.0
    e, c2, _s = ribbon((0.0, zj), 90, [('L', ZJ2 - zj - flare_len(wt, 60.0, 27.0))], [(0, wt)], flare=(60.0, 27.0))
    assert abs(c2[1] - ZJ2) < 1e-6
    col = xz(slab('turret', e, 19.2, 4.0), yp)
    sec = lambda z, dx, dy, y0, r: cq.Workplane().rect(dx, dy).extrude(1).edges('|Z').fillet(r).translate((0, y0, z)).faces('<Z').wires().val()
    root = cq.Solid.makeLoft([sec(z_top1 - 0.5, 34.0, 34.0, -3.0, 15.0), sec(z_top1 + 17.0, 26.0, 22.0, -14.4, 6.5), sec(zj + 9.0, 24.0, 19.2, yp, 4.0)], False)   # rev5b: ends 9 inside the column, past its rounded bottom rim (no groove)
    L['link1_turret'] = one('link1', hubcut(fuse(hub1, root, col, h2).cut(W(module_relief(), 'J2')), 'J1'))
    # ---- link 2: upper arm = J2 hub + beam + J3 housing (one print)
    h3, info['J3'] = housing_for('J3', (0, 0, 1))
    hub2 = W(hub_disc(), 'J2')
    fl2 = (250.0, 26.0)                                          # long flare into the J3 housing (starts ~90 before the axis)
    e, c3, _s = ribbon((0.0, ZJ2), 0, [('L', XJ3 - flare_len(NECK / 2, *fl2))], [(37.0, NECK / 2), (62.0, 13.0), (100.0, NECK / 2)], flare=fl2)   # swells to 26 past the stop strip (root stress, strength_check)
    assert abs(c3[0] - XJ3) < 1e-6
    beam2 = xz(slab('upper arm', e, SOCK_W, EDGE_R), 0.0)
    up = hubcut(fuse(hub2, beam2, stop_neck('J2', (1, 0, 0)), h3).cut(W(module_relief(), 'J3')), 'J2')
    for i, x in enumerate((112.0, 164.0)):                       # ribbon keepers on the -y face (the J2 / J3 sensor lids face -y)
        c, sc, pl = keeper_at(x, -SOCK_W / 2, +1, ZJ2, NECK); up = up.cut(pl)
        if c is not None: EXTRA[2]['keeper_up_%d' % i] = c; EXTRA[2]['keeper_up_m3x10_%d' % i] = sc
    L['link2_upper'] = one('link2', up)
    # ---- link 3: forearm dogleg, 2 prints (an L of 277 x 162 does not fit a 256 bed). rev2 HALF-LAP: the riser print carries the
    #      elbow corner + a 60 long half-thickness (inboard 6) stub of the beam; the beam print's first 60 mm is the outboard half.
    #      2 x M3x12 across the lap (y), 40 apart, heads outboard, nuts pressed into hex pockets on the inboard face.
    h4, info['J4'] = housing_for('J4', (1, 0, 0))
    hub3 = W(hub_disc(), 'J3')
    # rev5: one ribbon from J3 up, R70 round the elbow (the square corner is gone), straight 30-tall lap, long flare into J4; then split
    RE = 70.0; xc1 = XJ3 + RE; xl1 = xc1 + LAP; fl4 = (80.0, 26.0); sa = F_RISE * S - RE; sb = sa + RE * math.pi / 2
    e, c4, _s = ribbon((XJ3, ZJ2), 90, [('L', sa), ('A', RE, -90), ('L', XJ4 - flare_len(NECK / 2, *fl4) - xc1)],
                       [(sa, NECK / 2), (sb, LAP_H / 2), (sb + LAP, LAP_H / 2), (sb + LAP + 42.0, NECK / 2)], flare=fl4)
    assert abs(c4[0] - XJ4) < 1e-6 and abs(c4[1] - ZJ4) < 1e-6, c4
    fore = xz(slab('forearm', e, SOCK_W, EDGE_R), Y3)
    half_in = box(LAP + 0.01, 40.0, 80.0, ((xc1 + xl1) / 2, Y3 - 20.0, ZJ4)).val()
    rp_s = fore.intersect(box(400.0, 80.0, 600.0, (xc1 - 200.0, Y3, ZJ4)).val().fuse(half_in))
    bp_s = fore.cut(box(400.0, 80.0, 600.0, (xc1 - 200.0, Y3, ZJ4)).val()).cut(half_in)
    rp = hubcut(fuse(hub3, rp_s, stop_neck('J3', (0, 0, 1))), 'J3'); bp = fuse(bp_s, h4).cut(W(module_relief(), 'J4'))
    yi, yo = Y3 - SOCK_W / 2, Y3 + SOCK_W / 2
    for i, x in enumerate((xc1 + 10.0, xl1 - 10.0)):
        hole = ycyl(M3_CLR, x, ZJ4, yi - 1, yo + 1)
        rp = rp.cut(hole).cut(yhex(NUT_SLOT, x, ZJ4, yi - 0.1, yi + 2.4))        # rev6m: 5.7 pocket
        bp = bp.cut(hole)
        EXTRA[3]['L3_m3x14_%d' % i] = ycyl(5.5, x, ZJ4, yo, yo + 3.0).fuse(ycyl(3.0, x, ZJ4, yo - 14.0, yo))   # rev6m (Codex #16): x12 ended flush with the nut; x14 = 2 past
        EXTRA[3]['L3_nut_%d' % i] = yhex(5.5, x, ZJ4, yi, yi + 2.4).cut(ycyl(3.0, x, ZJ4, yi - 1, yi + 3))
    for i in (0, 1):                                            # ribbon + Nunchuk cable on the outboard (+y) face (J4 lid faces +y)
        if i == 0:                                              # on the riser's straight, turned 90 deg (screw on the +x edge)
            zk = ZJ2 + sa - 9.0
            c, sc, pl = [k.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90).translate(cq.Vector(XJ3, 0, zk)) if k is not None else None for k in keeper_at(0.0, Y3 + SOCK_W / 2, -1, 0.0, NECK)]
            rp = rp.cut(pl)
        else:
            c, sc, pl = keeper_at(XJ4 - flare_len(NECK / 2, *fl4) - 8.0, Y3 + SOCK_W / 2, -1, ZJ4, NECK); bp = bp.cut(pl)
        if c is not None: EXTRA[3]['keeper_fa_%d' % i] = c; EXTRA[3]['keeper_fa_m3x10_%d' % i] = sc
    L['link3_forearm_riser'] = one('riser', rp)
    L['link3_forearm_beam'] = one('beam', bp)
    # ---- link 4: wrist = J4 hub + neck + upright behind the J5 axis (r >= 27: clear of the J6 module sweep) + plate into the J5 housing
    h5, info['J5'] = housing_for('J5', (1, 0, 0))
    hub4 = W(hub_disc(), 'J4')
    # rev5: an S-curve up behind the J5 axis (the J6 module sweeps r 27 there), 22 tall at the neck -> 14 at the upright -> 18 into J5
    z5 = J['J5']['O'][2] + HZ0 / 2 - ZJ4; ra = XJ5 - XJ4 - 34.0 - 33.0; rb = z5 - ra - 2.0
    s1 = 33.0; s2 = s1 + ra * math.pi / 2; s3 = s2 + rb * math.pi / 2
    e, _c, _s = ribbon((XJ4, ZJ4), 0, [('L', s1), ('A', ra, 90), ('A', rb, -90)], [(s1, NECK / 2), (s2, UPRIGHT_T / 2), (s3, 8.0)])
    sweep4 = xz(slab('wrist', e, SOCK_W, EDGE_R), 0.0)
    L['link4_wrist'] = one('link4', hubcut(fuse(hub4, sweep4, stop_neck('J4', (1, 0, 0)), h5).cut(W(module_relief(), 'J5')), 'J4'))
    # ---- link 5: roll carrier = J5 hub + bridge (stop beam, 18 wide) down onto the J6 housing top
    h6, info['J6'] = housing_for('J6', (0, 0, -1))
    hub5 = W(hub_disc(), 'J5')
    zb1 = J['J5']['O'][2] + HUB_Z[1]; zb0 = ZJ4 + HALF
    Lb = X6 + 19.2 - XJ5                                # rev5: flat stop sides to r 33, then it spreads onto the J6 bell
    e, _c, _s = ribbon((XJ5, 0.0), 0, [('L', Lb)], [(33.0, NECK / 2), (Lb, 16.0)])
    bridge = cq.Solid.extrudeLinear(cq.Wire.assembleEdges(e), [], cq.Vector(0, 0, zb1 - zb0)).translate(cq.Vector(0, 0, zb0))
    L['link5_roll'] = one('link5', hubcut(fuse(hub5, bridge, h6).cut(W(module_relief(), 'J6')), 'J5'))
    # ---- link 6: handle = J6 hub (+ tab) + top shell; bottom shell, trigger, board, stick ... ride along
    HP = handle_parts()
    hub6 = W(hub_disc(info['J6']['a0']), 'J6')
    L['link6_handle'] = one('link6', hubcut(fuse(hub6, H(HP.pop('_handle_frame'))), 'J6'))
    info['round'] = dict(ROUND)
    for k, v in HP.items():
        EXTRA[6][k] = H(v)
    post, post_inf = post_parts(L['link2_upper'])      # r6p: rest post behind the base under the upper arm (EXTRA[0], fixed on the bar)
    EXTRA[0]['rest_post'] = post; info['base']['rest_post'] = post_inf
    return L

# ------------------------------------------------------------------ forward kinematics (rigid transforms of each link)
QAX = {'J1': (0, 0, 1), 'J2': (0, -1, 0), 'J3': (0, -1, 0), 'J4': (0, -1, 0), 'J5': (0, 0, 1), 'J6': (1, 0, 0)}
CHAIN = ['J1', 'J2', 'J3', 'J4', 'J5', 'J6']
LINK_OF = {0: 'link0_base', 1: 'link1_turret', 2: 'link2_upper', 3: 'link3_forearm', 4: 'link4_wrist', 5: 'link5_roll', 6: 'link6_handle'}

def pose_locs(q):
    """cq.Location per link index 0..6 for joint angles q (deg, dict)."""
    locs = {0: cq.Location()}
    T = cq.Location()
    for i, j in enumerate(CHAIN):
        O = cq.Vector(*J[j]['O']); ax = cq.Vector(*QAX[j])
        # rotation about the joint axis through O, expressed at q = 0 geometry, composed with the parent transform
        r = cq.Location(O) * cq.Location(cq.Vector(0, 0, 0), ax, q.get(j, 0.0)) * cq.Location(-O)
        T = T * r
        locs[i + 1] = T
    return locs

POSES = {
    'zero': {'J3': -10},            # J3 = 0 is past its stop (range -179.5..-8)
    'ready': {'J2': 60, 'J3': -100, 'J4': 40},
    'reach': {'J2': 20, 'J3': -30, 'J4': 10, 'J5': 40, 'J6': 60},
    'fold': {'J2': 150, 'J3': -170, 'J4': 60},
    'side': {'J1': 120, 'J2': 90, 'J3': -90, 'J4': -60, 'J5': -70, 'J6': -110},
    'park': PARK,
}

def main():
    pose = sys.argv[1] if len(sys.argv) > 1 else 'zero'
    links = build_links()
    # module hardware + shared prints, attached to the link that owns the housing (parent) / hub (child)
    parent_of = {'J1': 0, 'J2': 1, 'J3': 2, 'J4': 3, 'J5': 4, 'J6': 5}
    parts = {}         # name -> (shape at q=0, link index)
    for k, v in links.items():
        parts[k] = (v, int(k[4]))
    for li, d in EXTRA.items():
        for k, v in d.items():
            if 'hand_env' in k and os.environ.get('KEEPOUT') != '1': continue   # check-only keep-out (gello_r6 run 2 weighed it: 2.27 kg)
            parts[k] = (v, li)
    for j in CHAIN:
        hw, pr = module_parts(j)
        p = parent_of[j]
        for k, v in pr.items():
            parts['%s_%s' % (j, k)] = (v, p)
        parts['%s_board' % j] = (board_world(j), p)
        for k, v in hw.items():
            child = p + 1 if k in ('bolt', 'nyloc', 'washer0', 'washer1', 'washer2', 'washer3', 'washer4', 'magnet', 'hubset') else p
            parts['%s_%s' % (j, k)] = (v, child)
        parts['%s_magnet_cap' % j] = (pr['magnet_cap'], p + 1)      # the cap turns with the bolt
    # export each printed design once (module frame / link at q = 0)
    for k, v in links.items():
        cq.exporters.export(cq.Workplane().add(v), os.path.join(OUT, 'parts', k + '.step'))
    for k, f in [('cover_frame', cover_frame), ('cover_lid', cover_lid), ('magnet_cap', magnet_cap), ('outer_spacer', outer_spacer)]:
        cq.exporters.export(f(), os.path.join(OUT, 'parts', 'shared_' + k + '.step'))
    cq.exporters.export(cq.Workplane().add(EXTRA[6]['handle_clamp']), os.path.join(OUT, 'parts', 'handle_clamp.step'))
    cq.exporters.export(cq.Workplane().add(EXTRA[6]['handle_cbody']), os.path.join(OUT, 'parts', 'handle_cbody.step'))
    cq.exporters.export(cq.Workplane().add(EXTRA[0]['rest_stand']), os.path.join(OUT, 'parts', 'rest_stand.step'))   # rev6n: separate print, plate down
    cq.exporters.export(cq.Workplane().add(EXTRA[0]['rest_post']), os.path.join(OUT, 'parts', 'rest_post.step'))   # r6p: rest post, plate down
    if not ZIPTIE: cq.exporters.export(cq.Workplane().add(cable_keeper(NECK)[0]), os.path.join(OUT, 'parts', 'cable_keeper.step'))   # x4 per arm (links 2 / 3, 22 tall)
    if not ZIPTIE: cq.exporters.export(cq.Workplane().add(cable_keeper(FS)[0]), os.path.join(OUT, 'parts', 'cable_keeper_18.step'))   # x1 per arm (handle hub stub, 18 tall; 12-14 Astra)
    locs = pose_locs(POSES[pose])
    asm = cq.Assembly(name='leader_L_%s_%s' % (TAG, pose))
    COL = {0: (0.35, 0.35, 0.38), 1: (0.15, 0.35, 0.85), 2: (0.12, 0.12, 0.14), 3: (0.15, 0.35, 0.85), 4: (0.12, 0.12, 0.14),
           5: (0.15, 0.35, 0.85), 6: (0.12, 0.12, 0.14)}
    placed = {}
    for k, (shp, li) in parts.items():
        s = shp.moved(locs[li])
        placed[k] = (s, li)
        c = COL[li] if k.startswith('link') \
            else (0.92, 0.92, 0.9) if 'nunchuk' in k else (0.1, 0.1, 0.12) if any(t in k for t in ('shell', 'trigger', 'cap_', 'stick_cap', 'clamp')) else (0.3, 0.3, 0.32) if 'stick_FJH' in k else ((0.75, 0.75, 0.78) if any(t in k for t in ('bolt', 'washer', 'nyloc', 'm3', 'm2', 'bearing'))
                                                   else (0.1, 0.45, 0.2) if 'board' in k else (0.6, 0.6, 0.62) if 'magnet' == k[3:] else (0.85, 0.85, 0.88))
        asm.add(s, name=k, color=cq.Color(*c, 1.0))
    asm.save(os.path.join(OUT, 'leader_L_%s_%s.step' % (TAG, pose)))
    json.dump(dict(pose=pose, q=POSES[pose], joints={j: dict(O=J[j]['O'], n=J[j]['n'], lim=J[j]['lim'], **info.get(j, {})) for j in CHAIN},
                   module=dict(HZ0=HZ0, Z_HEAD=Z_HEAD, Z_TIP=Z_TIP, Z_MAG=(Z_MAG0, Z_MAG1), IC_TOP=IC_TOP, BOARD_BACK=BOARD_BACK,
                               LID_OUT=LID_OUT, HUB_Z=HUB_Z, M3_NUT=Z_M3NUT, gap_mag_ic=GAP),
                   parts={k: li for k, (s, li) in placed.items()}),
              open(os.path.join(OUT, 'parts_%s_%s.json' % (TAG, pose)), 'w'), indent=1, default=float)
    return placed


if __name__ == '__main__':
    main()
