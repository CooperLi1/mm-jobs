"""12-19 enclosed + protected CANTILEVER pan/tilt stereo head, 4 protection variants (user via main: "enclose this more so its not so ugly",
"simplify to cantilever geometry", "protected ... visor above and below", "try some different things out"). Concept only.
Core (all variants), pan frame = tilt-axis frame at pan 0 / tilt 0, origin TA = (XP, 0, ZT), x forward, y left, z up:
  fixed : base = foot on the bracket's 4 M3 camera taps + post + NECK (closed box over the pan servo, floor with a R19.5 hole), neck lid
          (pan servo hangs from the lid, horn down); cable loop lives in the empty back half of the neck
  pan   : CRADLE = hollow hood (arc underside about the tilt axis) + POD (tilt servo, horn facing the camera) + CHEEK (hollow cable shroud,
          other side); pod end cap carries the servo (4 case screws) and is held by 2 M3 into lock nuts in the pod end block
  tilt  : HEAD = drum (R26 about the tilt axis, flat front) on ONE horn only (hub on its side wall), stereo board on 4 bosses, bezel with
          lens windows and 4 standoff tubes, held by the 4 board screws (M3 x 30 into lock nuts in side slots behind the board)
Variants (protection):
  V1 fixed visors : brim (top) + saucer (bottom) on the base / post, not on the moving parts
  V2 fixed cage   : top ring + rear bottom arc + 2 uprights on the base / post (front-bottom left open for the view)
  V3 head shell   : bumper lips round the lens window on the drum (moves with tilt), larger hood arc
  V4 pan cage     : cradle closed under the drum (bottom bar) + forward brim on the hood + side fins (moves with pan)
Checks per variant: moving vs fixed / pan vs tilt gaps over pan -90..90 x tilt -10..60; vs carriage, both arms (named poses + shoulder swing),
crown over the lift; stereo frustum (both lenses) vs every gimbal part at the pan / tilt extremes; random arm reach (what the arm touches).
usage: python gimbal_variants.py -> ../out/gimbal_variants*.png, gimbal_enclosed_*.png, gimbal_variants.json, gimbal_variants_parts/*.stl"""
import os, sys, json, itertools, time, numpy as np, vtk
T00 = time.time()
for p in ('@@ROOT@@/review/colour_schemes_1216/scripts', '@@ROOT@@/review/bambu_concepts_1218/scripts', '@@ROOT@@/review/final_look_1218/scripts'):
    sys.path.insert(0, p)
import cadquery as cq
import render2 as R
import handles as Hd
import tote as T
import final_render as FR
from boxcheck import sample
from probe_tools import poly
from scipy.spatial import cKDTree
OUT = '@@ROOT@@/review/stereo_cam_1218/out/'; PD = OUT + 'gimbal_variants_parts/'; os.makedirs(PD, exist_ok=True)
STEP = '@@ROOT@@/vendor_models/st3215_dl/3d/ST3215.step'
LOW = R.POSES['bottom_park']['_dz']; TOP = 1188.5 - 591.3
HF, VF = 65.0, 43.0
FAV = os.environ.get('FAV', 'V4')
VARS = os.environ.get('VARS', 'V1,V2,V3,V4').split(',')
def log(*a): print(f'[{time.time() - T00:7.1f}]', *a, flush=True)
V3_ = lambda *a: cq.Vector(*[float(x) for x in a])
def box(x0, x1, y0, y1, z0, z1): return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, pnt=V3_(x0, y0, z0))
def cyl(r, h, p, d): return cq.Solid.makeCylinder(r, h, pnt=V3_(*p), dir=V3_(*d))
def U(*s):
    o = s[0]
    for x in s[1:]: o = o.fuse(x)
    return o.clean()
def rbox(x0, x1, y0, y1, z0, z1, r, axis='z'):
    """box with its 4 edges along 'axis' rounded (r)"""
    try:
        if axis == 'z': w = cq.Workplane('XY').center((x0 + x1) / 2, (y0 + y1) / 2).rect(x1 - x0, y1 - y0).extrude(z1 - z0).edges('|Z').fillet(r).translate((0, 0, z0))
        elif axis == 'y': w = cq.Workplane('XZ').center((x0 + x1) / 2, (z0 + z1) / 2).rect(x1 - x0, z1 - z0).extrude(-(y1 - y0)).edges('|Y').fillet(r).translate((0, y0, 0))
        else: w = cq.Workplane('YZ').center((y0 + y1) / 2, (z0 + z1) / 2).rect(y1 - y0, z1 - z0).extrude(x1 - x0).edges('|X').fillet(r).translate((x0, 0, 0))
        return w.val()
    except Exception as e:
        log('rbox fillet failed', e, x0, x1, y0, y1, z0, z1, r, axis); return box(x0, x1, y0, y1, z0, z1)
def soft(sh, r):
    """try to round every edge of a solid a little (visual); keep the sharp one if OCC refuses"""
    try:
        s2 = cq.Workplane().add(sh).edges().fillet(r).val()
        return s2 if s2.isValid() else sh
    except Exception: return sh
def tess(shape, tol=0.12):
    v, t = shape.tessellate(tol, 0.25); return np.array([[p.x, p.y, p.z] for p in v]), np.array(t, dtype=np.int64)
def xform(shape, M, t):
    from OCP.gp import gp_Trsf
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    M = np.asarray(M, float); tr = gp_Trsf(); tr.SetValues(*[float(v) for v in (M[0, 0], M[0, 1], M[0, 2], t[0], M[1, 0], M[1, 1], M[1, 2], t[1], M[2, 0], M[2, 1], M[2, 2], t[2])])
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, tr, True).Shape())
def hexpocket(c, axis, depth, s=5.6):
    """hex prism (across flats s) for a DIN 985 M3 nut, from point c along unit axis (x/y/z) for depth"""
    rr = s / 2 / np.cos(np.radians(30)); i = 'xyz'.index(axis); a, b = [j for j in range(3) if j != i]
    pts = []
    for k in range(6):
        q = list(c); q[a] += rr * np.cos(np.radians(30 + 60 * k)); q[b] += rr * np.sin(np.radians(30 + 60 * k)); pts.append(V3_(*q))
    dv = [0, 0, 0]; dv[i] = depth
    return cq.Solid.extrudeLinear(cq.Wire.makePolygon(pts + [pts[0]]), [], V3_(*dv))

# ---------------- robot + bracket frame (as gimbal.py) ----------------
base, miss = R.load_pose('Design'); base = base + Hd.d2_caps(); log('loaded', len(base))
st = T.model_cams(base)['stereo']; LENS0, D0 = st[0], st[1]; log('today lens (Design)', LENS0.round(1).tolist())
mask = np.concatenate([V[np.unique(F)] for n, g, V, F, oc in base if n.startswith('KIT_mask')]); cm = mask.mean(0)
brk = np.concatenate([V[np.unique(F)] for n, g, V, F, oc in base if n.startswith('KIT_bracket')])
d0 = np.array([np.cos(np.radians(40)), 0.0, -np.sin(np.radians(40))]); eu = np.array([np.sin(np.radians(40)), 0.0, np.cos(np.radians(40))])
_leg = brk[(np.abs(brk[:, 1]) < 36) & (np.abs((brk - cm) @ eu) < 18) & (np.abs((brk - cm) @ d0) < 25)]
hb = float((_leg @ d0).max()); CB = cm - ((cm @ d0) - hb) * d0; CB[1] = 0.0
if not (5.0 < float(cm @ d0 - hb) < 12.0): hb = float(cm @ d0 - 8.4); CB = cm - 8.4 * d0; CB[1] = 0.0
BRK_TOP = float(brk[:, 2].max()); log('CB', CB.round(2).tolist(), 'bracket top', round(BRK_TOP, 1))

# ---------------- vendor servo ----------------
SV = cq.importers.importStep(STEP).val()
SVV, SVF = (lambda vf: (np.array([[p.x, p.y, p.z] for p in vf[0]]), np.array(vf[1], dtype=np.int64)))(SV.tessellate(0.5, 0.5))
log('servo STEP bbox', SVV.min(0).round(2).tolist(), SVV.max(0).round(2).tolist())
holes = []
for f in SV.Faces():
    if f.geomType() == 'CYLINDER':
        try:
            r_ = f._geomAdaptor().Cylinder().Radius()
            if r_ < 1.8: c = f.Center(); holes.append((round(r_, 2), round(c.x, 2), round(c.y, 2), round(c.z, 2)))
        except Exception: pass
log('servo small holes (r, centre) in STEP frame', sorted(set(holes))[:40])
# disc faces along y (horn axis): planar faces with normal +-y, report their y
ys = sorted({round(f.Center().y, 2) for f in SV.Faces() if f.geomType() == 'PLANE' and abs(f.normalAt().y) > 0.99})
log('servo planar faces normal to the horn axis at y =', ys)

# ---------------- layout ----------------
PAN_DX = float(os.environ.get('PAN_DX', '85')); XP = CB[0] + PAN_DX
RD, WD = 26.0, 2.2           # head drum outer radius, wall
HW = 36.5                    # head half width (board 66 + walls)
BX0 = 2.0; LF = BX0 + 17.72  # board back x, lens front x (Waveshare AR0144 drawing: board back to lens front 17.72)
XF0, XF1 = 19.0, 21.0        # bezel back / front
YC = -15.85; YH = YC + HW + 2.9   # camera centre y, tilt horn face y (pan frame)
YL = YC - HW - 10.5; YR = YH + 39.3   # cradle ends (cheek outer, pod cap outer)
ZT = LENS0[2] + LF * np.sin(np.radians(40))   # at 40 deg down the lens front sits at today's height
log('XP', round(XP, 1), 'ZT', round(ZT, 1), 'YC', YC, 'YH', round(YH, 2), 'cradle y', round(YL, 2), round(YR, 2))
TA = np.array([XP, 0.0, ZT]); PA = np.array([XP, 0.0, 0.0])
def W(x, y, z): return (XP + x, y, ZT + z)       # tilt-frame local -> world (pan 0 / tilt 0)
def Bw(x0, x1, y0, y1, z0, z1): return box(XP + x0, XP + x1, y0, y1, ZT + z0, ZT + z1)
def RBw(x0, x1, y0, y1, z0, z1, r, axis='z'): return rbox(XP + x0, XP + x1, y0, y1, ZT + z0, ZT + z1, r, axis)
def CYy(r, y0, y1, x=0.0, z=0.0): return cyl(r, y1 - y0, W(x, y0, z), (0, 1, 0))
def CYx(r, x0, x1, y, z): return cyl(r, x1 - x0, W(x0, y, z), (1, 0, 0))
def CYz(r, z0, z1, x, y): return cyl(r, z1 - z0, W(x, y, z0), (0, 0, 1))
HORN = [(7, 0), (-7, 0), (0, 7), (0, -7)]
# ST3215 STEP (probed 12-19): output axis at x = -25.5, z = 0 (10.1 from the -35.6 end, long end +9.6); horn disc face y 9.6, case horn-side face y 7.5,
# case back face y -25.4, idler disc to y -28.2; M3 horn holes on r 7; M2 case holes: horn side u = 8.3 / 29.0, back side u = 8.3 / 32.75 (u = x + 25.5), +-10.25 wide
M_T = [[0, 0, -1], [0, -1, 0], [-1, 0, 0]]          # tilt servo: long end DOWN, horn axis -> -y (output faces the head)
tilt_servo = (SVV @ np.array(M_T, float).T + [XP, YH + 9.6, ZT - 25.5], SVF)
CASE0 = YH + 2.1; CASE1 = YH + 35.0                   # tilt servo case faces (y)

def build(var):
    """-> dict name -> (class, solid-or-mesh, group)"""
    P = {}
    v3 = var == 'V3'; v4 = var == 'V4'
    # head sweep radius about the tilt axis -> hood arc
    RS = float(np.hypot(XF1 + (6.0 if v3 else 0.0), 15.3)) if v3 else RD
    RA = max(RS, RD) + 2.5
    ZHT = RA + 4.5 + (0.0 if not v3 else 0.0)       # hood top (local z)
    ZH = ZHT + 5.0                                   # pan horn face (boss top)
    # ---- HEAD (tilt) ----
    drum = CYy(RD, YC - HW, YC + HW).cut(Bw(XF0, 60, -200, 200, -60, 60))
    drum = drum.cut(CYy(RD - WD, YC - HW + WD, YC + HW - WD).cut(Bw(-60, -RD + WD + 0.0, -200, 200, -60, 60)))   # hollow, open front
    for sy in (-30, 30):
        for sz in (-12, 12):
            xb = -float(np.sqrt((RD - WD) ** 2 - sz ** 2)) - 0.8
            drum = drum.fuse(CYx(3.5, xb, BX0, YC + sy, sz))
    hub = CYy(9.6, YC + HW - WD, YH)
    drum = drum.fuse(hub)
    for hx, hz in HORN: drum = drum.cut(CYy(1.7, YC + HW - 4, YH + 1, hx, hz))
    drum = drum.cut(CYy(3.5, YC + HW - 4, YH + 1))
    drum = drum.cut(CYy(3.2, YC - HW - 1, YC - HW + 4, -1.0, 0.0))       # cable exit on the free side, on the tilt axis
    for sy in (-30, 30):
        for sz in (-12, 12):
            drum = drum.cut(CYx(1.7, -30, BX0 + 1, YC + sy, sz))
            drum = drum.cut(hexpocket((XP - 4.4, YC + sy, ZT + sz), 'x', 4.2))
            ya, yb = sorted((YC + sy, YC + sy - 7.0 * np.sign(sy)))
            drum = drum.cut(Bw(-4.4, -0.2, ya, yb, sz - 2.8, sz + 2.8))   # side slot toward the centre
    bez = CYy(RD, YC - HW, YC + HW).cut(Bw(-60, XF0, -200, 200, -60, 60)).cut(Bw(XF1, 80, -200, 200, -60, 60))
    for sy in (-26, 26): bez = bez.cut(CYx(7.5, XF0 - 1, XF1 + 10, YC + sy, 0))
    for sy in (-30, 30):
        for sz in (-12, 12):
            bez = bez.fuse(CYx(3.2, BX0 + 1.6, XF0 + 0.5, YC + sy, sz))
            bez = bez.cut(CYx(1.7, 0, XF1 + 1, YC + sy, sz))
    if v3:     # bumper lips round the window: raised rim 6 mm proud, outside the frustum
        rim = Bw(XF1 - 0.5, XF1 + 6.0, YC - HW, YC + HW, -15.3, 15.3).cut(Bw(XF1 - 1, XF1 + 7, YC - HW + 3.5, YC + HW - 3.5, -11.8, 11.8))
        bez = bez.fuse(rim)
    P['head'] = ('print', drum, 'tilt'); P['bezel'] = ('bezel', bez, 'tilt')
    board = Bw(BX0, BX0 + 1.6, YC - 33, YC + 33, -15, 15)
    for sy in (-30, 30):
        for sz in (-12, 12): board = board.cut(CYx(1.6, BX0 - 1, BX0 + 3, YC + sy, sz))
    P['board'] = ('board', board, 'tilt')
    P['lenses'] = ('lens', U(*[Bw(BX0 + 1.6, BX0 + 9.6, YC + sy - 6.55, YC + sy + 6.55, -6.55, 6.55).fuse(CYx(7.0, BX0 + 9.6, LF - 0.6, YC + sy, 0)) for sy in (-26, 26)]), 'tilt')
    P['glass'] = ('glass', U(*[CYx(4.5, LF - 0.6, LF, YC + sy, 0) for sy in (-26, 26)]), 'tilt')
    P['plug'] = ('plug', Bw(-7.0, BX0, YC - 6, YC + 6, 6, 13), 'tilt')
    # ---- CRADLE (pan): hood + pod + cheek ----
    hood = RBw(-22, 22, YL, YR, 12.7, ZHT, 14.0)
    hood = hood.cut(CYy(RA, YC - HW - 2.5, YC + HW + 2.5))
    cav = Bw(-19.8, 19.8, YL + 2.5, YR - 2.5, 14.7, ZHT - 2.2).cut(CYy(RA + 2.2, -300, 300))
    hood = hood.cut(cav)
    hood = hood.fuse(CYz(11.0, ZHT - 1, ZH, 0, 0))
    for hx, hy in HORN: hood = hood.cut(CYz(1.7, ZHT - 6, ZH + 1, hx, hy)).cut(CYz(3.0, RA - 3, ZHT - 2.2, hx, hy))   # horn screws + driver access from below
    hood = hood.cut(CYz(3.5, ZHT - 6, ZH + 1, 0, 0))
    hood = hood.cut(CYz(3.5, ZHT - 4, ZHT + 1, 15.0, 0.0))     # cable up into the neck
    podfull = RBw(-15.5, 15.5, YH - 0.4, YR, -38.2, 13.0, 6.0)
    pod = podfull.cut(Bw(-60, 60, CASE1 + 0.3, 300, -60, 60))
    pod = pod.cut(Bw(-13.0, 13.0, CASE0 - 0.6, YR, -35.7, 10.7))             # servo pocket (0.6 clearance), open at the outer end
    pod = pod.cut(CYy(11.5, YH - 2, YH + 2))                                  # horn / hub window
    cheek = RBw(-12.0, 12.0, YL, YL + 8.0, -38.2, 13.0, 3.5).cut(Bw(-10, 10, YL + 2, YL + 6, -36.2, 14)).cut(CYy(4.5, YL + 5, YL + 9))
    cradle = U(hood, pod, cheek)
    for xx in (-10.25, 10.25):   # tilt servo held by 2 case screws through the pod's head-side wall (long-end corner holes, below the drum)
        cradle = cradle.cut(cyl(1.1, 6, W(xx, YH - 2, -29.0), (0, 1, 0))).cut(cyl(2.1, 1.0, W(xx, YH - 0.5, -29.0), (0, 1, 0)))
    if v4:     # pan cage: bottom bar under the drum + forward brim on the hood + forward fins on pod and cheek
        bar = CYy(RA + 3.0, YL + 2, YH + 1.0).cut(CYy(RA, -300, 300)).cut(Bw(-60, -16.0, -300, 300, -60, 60)).cut(Bw(6.0, 60, -300, 300, -60, 60)).cut(Bw(-60, 60, -300, 300, -20, 60))
        brim = RBw(14.0, 34.0, YL + 4, YR - 4, ZHT - 3.0, ZHT, 6.0).fuse(RBw(31.0, 34.0, YL + 4, YR - 4, ZHT - 9.0, ZHT, 1.4))
        brim = brim.cut(CYy(RA, -300, 300))
        fins = [RBw(10.0, 28.0, YH - 0.4, YH + 2.6, -20.0, 18.0, 1.4).cut(CYy(12.5, YH - 2, YH + 4)), RBw(8.0, 28.0, YL + 5.0, YL + 8.0, -20.0, 18.0, 1.4)]
        cradle = U(cradle, bar, brim, *fins)
    P['cradle'] = ('print', cradle, 'pan')
    cap = podfull.cut(Bw(-60, 60, -300, CASE1 + 0.3, -60, 60)).cut(Bw(-60, 60, -300, 300, 12.7, 60))
    for zz in (-8.3, -32.75):     # 4 x M2 into the servo's back-face holes
        for xx in (-10.25, 10.25):
            cap = cap.cut(cyl(1.1, 10, W(xx, CASE1 - 1, zz), (0, 1, 0))).cut(cyl(2.1, 1.2, W(xx, YR - 1.2, zz), (0, 1, 0)))
    cap = cap.cut(CYy(11.0, CASE1, CASE1 + 3.3))          # blind recess for the idler disc
    P['pod_cap'] = ('print', cap, 'pan')
    P['tilt_servo'] = ('servo', tilt_servo, 'pan')
    # ---- FIXED: pan servo, base (foot + post + neck), lid ----
    M_P = [[-1, 0, 0], [0, 0, -1], [0, -1, 0]]
    pan_servo = (SVV @ np.array(M_P, float).T + [XP - 25.5, 0.0, ZT + ZH + 9.6], SVF)   # horn disc face at ZH, long end back
    P['pan_servo'] = ('servo', pan_servo, 'fixed')
    ZF0 = ZHT + 2.0                       # neck floor bottom (local)
    ZNT = ZH + 35.3                       # neck wall top = lid bottom (servo back face at ZH + 35.0)
    neck = RBw(CB[0] - XP - 2.0, 22.0, -21, 21, ZF0, ZNT, 8.0)
    neck = neck.cut(RBw(CB[0] - XP + 0.5, 19.5, -18.5, 18.5, ZF0 + 2.5, ZNT + 1, 6.0))
    neck = neck.cut(CYz(19.5, ZF0 - 1, ZF0 + 3, 0, 0))
    LIDS = ((16.0, 14.0), (16.0, -14.0), (-45.0, 14.0), (-45.0, -14.0))
    for cx, cy_ in LIDS:   # lid screw bosses: M3 into a DIN 985 lock nut in a side slot (slid in from the neck interior before the lid)
        neck = neck.fuse(Bw(cx - 4, cx + 4, cy_ - 4.5 if cy_ < 0 else cy_ - 3.5, cy_ + 3.5 if cy_ < 0 else cy_ + 4.5, ZNT - 9, ZNT))
        neck = neck.cut(CYz(1.7, ZNT - 9.5, ZNT + 1, cx, cy_)).cut(hexpocket((XP + cx, cy_, ZT + ZNT - 7.5), 'z', 4.2))
        ya, yb = sorted((cy_, cy_ - 8.0 * np.sign(cy_))); neck = neck.cut(Bw(cx - 2.8, cx + 2.8, ya, yb, ZNT - 7.5, ZNT - 3.3))
    post_x1 = -(PAN_DX - 15.0)            # post front face (local x)
    post = Bw(CB[0] - XP - 2.0, post_x1, -14, 14, CB[2] - 8 - ZT, ZF0 + 3)
    foot_l = box(0, 5, -35, 35, -17, 17)
    for y in (-30, 30):
        for z in (-12, 12): foot_l = foot_l.cut(cyl(1.7, 10, (-1, y, z), (1, 0, 0))).cut(cyl(3.2, 3, (2.2, y, z), (1, 0, 0)))
    foot = xform(foot_l, np.stack([d0, [0, 1.0, 0], eu], 1).tolist(), CB)
    parts_b = [foot, post, neck]
    guards = {}
    if var == 'V1':      # fixed visors: brim on the neck floor + saucer on a drop strut
        RB = float(os.environ.get('V1_RB', '70'))
        brim = CYz(RB, ZF0, ZF0 + 3.0, 0, 0).fuse(CYz(RB, ZF0 - 5.0, ZF0, 0, 0).cut(CYz(RB - 3, ZF0 - 6, ZF0 + 1, 0, 0))).cut(CYz(19.5, ZF0 - 1, ZF0 + 4, 0, 0))
        sau_z = -38.7 - 3.0
        saucer = CYz(RB, sau_z - 3.0, sau_z, 0, 0).fuse(CYz(RB, sau_z, sau_z + 5.0, 0, 0).cut(CYz(RB - 3, sau_z - 1, sau_z + 6, 0, 0)))
        strut = Bw(post_x1 - 8, post_x1, -10, 10, sau_z - 3.0, CB[2] - ZT - 4).fuse(Bw(post_x1 - 8, post_x1 + 12, -10, 10, sau_z - 3.0, sau_z))
        parts_b.append(brim); guards['saucer'] = U(saucer, strut)
    if var == 'V2':      # fixed cage: top ring + rear bottom arc + 2 uprights
        RI, RO = 67.0, 73.0
        ring = CYz(RO, ZF0, ZF0 + 4.0, 0, 0).cut(CYz(RI, ZF0 - 1, ZF0 + 5, 0, 0))
        zb0, zb1 = -38.7 - 3.0 - 5.0, -38.7 - 3.0
        arc = CYz(RO, zb0, zb1, 0, 0).cut(CYz(RI, zb0 - 1, zb1 + 1, 0, 0))
        ang = float(os.environ.get('V2_ANG', '128'))
        wp = [V3_(XP, 0, ZT + zb0 - 2)] + [V3_(XP + 200 * np.cos(np.radians(a)), 200 * np.sin(np.radians(a)), ZT + zb0 - 2) for a in np.linspace(-ang, ang, 25)]
        frontcut = cq.Solid.extrudeLinear(cq.Wire.makePolygon(wp + [wp[0]]), [], V3_(0, 0, zb1 - zb0 + 4))
        arc = arc.cut(frontcut)
        ups = []
        for s in (1, -1):
            th = np.radians(s * ang); c = np.array([XP + (RI + RO) / 2 * np.cos(th), (RI + RO) / 2 * np.sin(th)])
            up = box(-3, 3, -4, 4, ZT + zb0, ZT + ZF0 + 4); up = xform(up, [[np.cos(th), -np.sin(th), 0], [np.sin(th), np.cos(th), 0], [0, 0, 1]], [c[0], c[1], 0]); ups.append(up)
        strut = Bw(post_x1 - 8, post_x1, -10, 10, zb0, CB[2] - ZT - 4)
        parts_b.append(ring); guards['cage_low'] = U(arc, strut, *ups)
    basep = U(*parts_b)
    half = box(-500, 0, -100, 100, -500, 500)
    cutter = xform(half, [[d0[0], 0, eu[0]], [0, 1, 0], [d0[2], 0, eu[2]]], CB).cut(box(0, 1000, -200, 200, BRK_TOP + 1.0, 3000))
    basep = basep.cut(cutter)
    for y in (-30, 30):
        for z in (-12, 12):
            p = CB + y * np.array([0, 1.0, 0]) + z * eu; basep = basep.cut(cyl(3.2, 60, tuple(p + 2.2 * d0), tuple(d0)))
    P['base'] = ('print', basep, 'fixed')
    lid = RBw(CB[0] - XP - 2.0, 22.0, -21, 21, ZNT, ZNT + 4.0, 8.0).cut(CYz(11.0, ZNT - 1, ZNT + 3.0, 0, 0))   # blind recess for the idler disc
    for cx, cy_ in LIDS: lid = lid.cut(CYz(1.7, ZNT - 1, ZNT + 5, cx, cy_))
    for xs in (-8.3, -32.75):     # 4 x M2 into the pan servo's back-face holes (STEP)
        for ys_ in (-10.25, 10.25):
            lid = lid.cut(CYz(1.1, ZNT - 1, ZNT + 5, xs, ys_)).cut(CYz(2.1, ZNT + 2.8, ZNT + 5, xs, ys_))
    P['lid'] = ('print', lid, 'fixed')
    for k, g in guards.items(): P[k] = ('print', g, 'fixed')
    return P, dict(RA=RA, ZHT=ZHT, ZH=ZH, RS=RS)

def mesh_parts(P):
    MESH, vols = {}, {}
    for k, (cl, sh, g) in P.items():
        if isinstance(sh, tuple): MESH[k] = sh; continue
        MESH[k] = tess(sh); vols[k] = round(sh.Volume() / 1000.0, 2)
    return MESH, vols

def Rz(a): return R.rodrigues((0, 0, 1), a)
def Ry(a): return R.rodrigues((0, 1, 0), a)
def pose_pts(g, P, pan, tilt):
    if g == 'fixed': return P
    if g == 'tilt': P = (P - TA) @ Ry(tilt).T + TA
    return (P - PA) @ Rz(pan).T + PA

# ---------------- old (U-yoke) concept for the before views ----------------
OXP = CB[0] + 61.0; OZT = LENS0[2] + 34.0 * np.sin(np.radians(40)); OZH = OZT + 40.6
OTA = np.array([OXP, 0, OZT]); OPA = np.array([OXP, 0, 0])
def stl(path):
    r = vtk.vtkSTLReader(); r.SetFileName(path); r.Update(); return FR.vf(r.GetOutput())
OLD = {}
for k in ('base', 'cup', 'yoke'):
    p = OUT + 'gimbal_parts/' + k + '.stl'
    if os.path.exists(p): OLD[k] = ('gb_print', stl(p), {'base': 'fixed', 'cup': 'pan', 'yoke': 'tilt'}[k])
OLD['tilt_servo'] = ('gb_servo', (SVV @ np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float).T + [OXP, 9.3, OZT], SVF), 'pan')
OLD['pan_servo'] = ('gb_servo', (SVV @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float).T + [OXP, 0.0, OZH + 9.6], SVF), 'fixed')
for k, sh, cl in (('board', box(OXP + 28, OXP + 29.6, -33, 33, OZT - 15, OZT + 15), 'gb_board'),
                  ('lenses', U(*[cyl(7.0, 8.0, (OXP + 29.6, y, OZT), (1, 0, 0)) for y in (-26, 26)]), 'gb_lens'),
                  ('glass', U(*[cyl(4.0, 0.6, (OXP + 37.6, y, OZT), (1, 0, 0)) for y in (-26, 26)]), 'gb_glass')):
    OLD[k] = (cl, tess(sh), 'tilt')
log('old parts', list(OLD), 'old XP', round(OXP, 1))
def old_items(pan, tilt, dz):
    out = []
    for k, (cl, (V, F), g) in OLD.items():
        P = V
        if g in ('pan', 'tilt'):
            if g == 'tilt': P = (P - OTA) @ Ry(tilt).T + OTA
            P = (P - OPA) @ Rz(pan).T + OPA
        out.append((f'GBO_{k}', cl, P + [0, 0, dz], F, None))
    return out

# ---------------- build variants ----------------
VD = {}
for var in VARS:
    t0 = time.time(); P, lay = build(var); MESH, vols = mesh_parts(P)
    valid = {k: bool(sh.isValid()) for k, (cl, sh, g) in P.items() if not isinstance(sh, tuple)}
    for k, (cl, sh, g) in P.items():
        if not isinstance(sh, tuple) and cl in ('print', 'bezel'): cq.exporters.export(cq.Workplane().add(sh), PD + f'{var}_{k}.stl', tolerance=0.1, angularTolerance=0.2)
    bb = {k: (MESH[k][0].min(0).round(1).tolist(), MESH[k][0].max(0).round(1).tolist()) for k in MESH}
    VD[var] = dict(P=P, MESH=MESH, vols=vols, lay=lay, valid=valid, bbox=bb)
    log(var, 'built in', round(time.time() - t0, 1), 's', 'layout', {k: round(v, 2) for k, v in lay.items()}, 'vols', vols, 'valid', valid)
    for k in ('base', 'cradle', 'head', 'bezel'): log('   bbox', k, bb[k])

def items_of(var, pan, tilt, dz, skip=()):
    out = []
    for k, (cl, sh, g) in VD[var]['P'].items():
        if k in skip: continue
        V, F = VD[var]['MESH'][k]; out.append((f'GB_{k}', 'gb_' + cl + ('_pan' if (cl == 'print' and g == 'pan') else ''), pose_pts(g, V, pan, tilt) + [0, 0, dz], F, None))
    return out
def cam_rays(var, pan, tilt, nh=21, nv=13):
    """origins (glass front + 0.3) and unit directions of the frustum rays of both lenses"""
    o, d = [], []
    R_ = Rz(pan) @ Ry(tilt); fw = R_ @ [1.0, 0, 0]; lf = R_ @ [0, 1.0, 0]; up = R_ @ [0, 0, 1.0]
    for sy in (-26, 26):
        c = pose_pts('tilt', np.array([[XP + LF + 0.3, YC + sy, ZT]]), pan, tilt)[0]
        for a in np.linspace(-HF / 2, HF / 2, nh):
            for e in np.linspace(-VF / 2, VF / 2, nv):
                v = fw + np.tan(np.radians(a)) * lf + np.tan(np.radians(e)) * up; o.append(c); d.append(v / np.linalg.norm(v))
    return np.array(o), np.array(d)

INFO = dict(layout=dict(XP=round(XP, 1), ZT=round(ZT, 1), PAN_DX=PAN_DX, YC=YC, YH=round(YH, 2), cradle_y=[round(YL, 2), round(YR, 2)],
                        lens_pan0_tilt40=pose_pts('tilt', np.array([[XP + LF, YC, ZT]]), 0, 40)[0].round(1).tolist(), lens_today=LENS0.round(1).tolist()), variants={})
GROUPS = lambda var: {k: g for k, (cl, sh, g) in VD[var]['P'].items()}
SKIP_FOV = ('board', 'lenses', 'glass', 'plug')
# -------- checks per variant --------
ride = [(n, V, F) for n, g, V, F, oc in base if (id(V) in R.RIDE or n.startswith('KIT_')) and not n.startswith(('KIT_hood', 'KIT_mask')) and not R.TAGS.get(id(V))]
RP = np.concatenate([sample(V, F, 3.0) for n, V, F in ride]); RN = np.concatenate([[n] * len(sample(V, F, 3.0)) for n, V, F in ride])
m = (RP[:, 0] > CB[0] - 150) & (RP[:, 2] > CB[2] - 250); RP, RN = RP[m], RN[m]; rt = cKDTree(RP)
nb = np.array([not n.startswith('KIT_bracket') for n in RN]); rt2 = cKDTree(RP[nb])
from boxcheck import sdf
armS = []
for n, g, V, F in [(n, g, V, F) for n, g, V, F, oc in base]:
    tg = R.TAGS.get(id(V))
    if tg and tg[1] >= 1:
        Pp = sample(V, F, 5.0); R.TAGS[id(Pp)] = tg; armS.append((n, g, Pp, np.zeros((0, 3), int), None))
QS = {'R': {1: -10, 2: -70, 3: 100, 4: -45}, 'L': dict(R.POSES['bottom_park']['L']), '_dz': TOP}
poses = []
for pz, Q0 in list(R.POSES.items()) + [('shelf_reach', QS)]:
    for q1 in (np.arange(-50, 50.1, 10) if pz != 'shelf_reach' else [0]):
        Qx = {s: dict(Q0.get(s, {})) for s in ('L', 'R')}; Qx['_dz'] = Q0.get('_dz', 0.0)
        for s in ('L', 'R'): Qx[s][1] = Q0.get(s, {}).get(1, 0) + q1
        poses.append((f'{pz} J1{q1:+.0f}', Qx))
ARMP = [(lab, Qx, cKDTree(np.concatenate([o[2] for o in R.articulate(armS, Qx)]) - [0, 0, Qx.get('_dz', 0.0)])) for lab, Qx in poses]
fixed_col = [(n, sample(V, F, 6.0)) for n, g, V, F, oc in base if not R.TAGS.get(id(V)) and id(V) not in R.RIDE and not n.startswith('KIT_')]
PF = np.concatenate([p for n, p in fixed_col]); NF = np.concatenate([[n] * len(p) for n, p in fixed_col]); mz = PF[:, 2] > 900; PF, NF = PF[mz], NF[mz]; ft = cKDTree(PF)
GRID = [(p, t) for p in (-90, -60, -30, 0, 30, 60, 90) for t in (-10, 10, 25, 40, 60)]
# random arm configurations (relative to the carriage; the gimbal rides the carriage, so the lift height does not matter)
rng = np.random.default_rng(1); NRA = int(os.environ.get('NRA', '1500'))
JR = {1: (-100, 100), 2: (-130, 190), 3: (-185, 185), 4: (-130, 130), 5: (-90, 90), 6: (-180, 180)}
RAND = []; _tk = set(R.TAGS)
for side in ('L', 'R'):
    sub = [it for it in armS if R.TAGS[id(it[2])][0] == side]
    for i in range(NRA):
        q = {j: float(rng.uniform(*JR[j])) for j in JR}
        Pa = np.concatenate([o[2] for o in R.articulate(sub, {side: q, ('L' if side == 'R' else 'R'): {}})])
        Pa = Pa[(Pa[:, 0] > XP - 140) & (Pa[:, 0] < XP + 140) & (np.abs(Pa[:, 1]) < 140) & (np.abs(Pa[:, 2] - ZT) < 140)].astype(np.float32)
        if len(Pa): RAND.append((side, q, Pa))
[R.TAGS.pop(k) for k in list(R.TAGS) if k not in _tk]
log('random arm configs near the head', len(RAND), 'of', 2 * NRA)
SKIP = bool(os.environ.get('SKIP_CHECKS'))
for var in ([] if SKIP else VARS):
    t0 = time.time(); MESH = VD[var]['MESH']; Gp = GROUPS(var); P = VD[var]['P']
    SPf = {k: sample(*MESH[k], float(os.environ.get('SAMP', '1.5'))) for k in MESH}
    c = {}
    # self: every pair across groups (fixed / pan / tilt), designed joints filtered
    def horn_free_tilt(Pt): r = np.hypot(Pt[:, 0] - TA[0], Pt[:, 2] - TA[2]); return Pt[(r > 10.0) | (Pt[:, 1] > YH + 2.05)]   # horn disc only
    def horn_free_pan(Pt): r = np.hypot(Pt[:, 0] - XP, Pt[:, 1]); zl = Pt[:, 2] - ZT; return Pt[(r > 10.0) | (zl > VD[var]['lay']['ZH'] + 2.05)]
    pairs = [(a, b) for a, b in itertools.combinations(MESH, 2) if Gp[a] != Gp[b]]
    OUTER = [k for k in MESH if k not in ('tilt_servo', 'pan_servo', 'board', 'plug')]   # servos/board sit inside the shells: robot checks use the outer parts
    HF_T = horn_free_tilt(SPf['tilt_servo']); HF_P = horn_free_pan(SPf['pan_servo'])
    pm = {}
    for p_, t_ in itertools.product(range(-90, 91, int(os.environ.get('PSTEP', '15'))), list(range(-10, 61, int(os.environ.get('TSTEP', '10')))) + [60]):
        for a, b in pairs:
            if {a, b} == {'tilt_servo', 'cradle'} or {a, b} == {'tilt_servo', 'pod_cap'}: continue   # servo in its pocket (fit, reported below)
            def src(k, o):
                if k == 'tilt_servo' and o == 'head': return HF_T
                if k == 'pan_servo' and o == 'cradle': return HF_P
                return SPf[k]
            A = pose_pts(Gp[a], src(a, b), p_, t_); B = pose_pts(Gp[b], src(b, a), p_, t_)
            d = float(cKDTree(A).query(B, distance_upper_bound=60)[0].min())
            if d < pm.get((a, b), (1e9,))[0]: pm[(a, b)] = (round(d, 1), p_, t_)
    log(var, 'self pairs done'); c['self_pairs_mm'] = {f'{a}/{b}': v for (a, b), v in sorted(pm.items(), key=lambda kv: kv[1][0])}
    # fit of the tilt servo in its pocket (static, same group)
    c['tilt_servo_in_pod_fit_mm'] = round(float(cKDTree(SPf['tilt_servo']).query(SPf['cradle'])[0].min()), 2)
    c['tilt_servo_vs_cap_mm'] = round(float(cKDTree(horn_free_tilt(SPf['tilt_servo'])).query(SPf['pod_cap'])[0].min()), 2)
    c['board_parts_vs_head_mm'] = {k: round(float(cKDTree(SPf['head']).query(SPf[k])[0].min()), 2) for k in ('plug', 'lenses')}
    c['lenses_vs_bezel_mm'] = round(float(cKDTree(SPf['bezel']).query(SPf['lenses'])[0].min()), 2)
    c['pan_servo_vs_base_lid_mm'] = round(float(cKDTree(np.concatenate([SPf['base']])).query(SPf['pan_servo'])[0].min()), 2)
    # vs the carriage riding with it
    fx = np.concatenate([SPf[k] for k in MESH if Gp[k] == 'fixed']); d, i = rt2.query(fx)
    c['fixed_vs_carriage_except_bracket_mm'] = [round(float(d.min()), 1), RN[nb][i[np.argmin(d)]][:40]]
    log(var, 'carriage (fixed) done'); BP = RP[~nb]; dB = cKDTree(SPf['base']).query(BP)[0]; near = BP[dB < 6.0]
    bsdf = sdf(poly(*MESH['base'])); sd = np.array([bsdf.EvaluateFunction(*p) for p in near]); c['bracket_points_inside_base'] = int((sd < -0.2).sum()); log(var, 'bracket sdf done', len(near))
    best = (1e9, None)
    for p_, t_ in GRID:
        G = np.concatenate([pose_pts(Gp[k], SPf[k], p_, t_) for k in OUTER if Gp[k] != 'fixed']); d, i = rt.query(G, distance_upper_bound=80)
        if d.min() < best[0]: best = (float(d.min()), (p_, t_, RN[i[np.argmin(d)]][:40]))
    c['moving_vs_carriage_mm'] = [round(best[0], 1), best[1]]; log(var, 'moving vs carriage done')
    GP = {pt: np.concatenate([pose_pts(Gp[k], SPf[k][::2], *pt) for k in OUTER]) for pt in GRID}
    wa = (1e9, None); w0 = (1e9, None)
    for lab, Qx, tr in ARMP:
        for pt, G in GP.items():
            dd = float(tr.query(G, distance_upper_bound=min(wa[0], 400.0))[0].min())
            if dd < wa[0]: wa = (dd, f'{lab}, pan {pt[0]} tilt {pt[1]}')
            if 'J1+0' in lab and dd < w0[0]: w0 = (dd, f'{lab}, pan {pt[0]} tilt {pt[1]}')
    c['arms_named_poses_mm'] = [round(w0[0], 1), w0[1]]; c['arms_with_shoulder_swing_mm'] = [round(wa[0], 1), wa[1]]; log(var, 'arms done')
    wf = (1e9, None)
    for dz in np.arange(LOW, TOP + 1, 25.0):
        for pt, G in GP.items():
            d, i = ft.query(G + [0, 0, dz], distance_upper_bound=min(wf[0], 400.0)); j = int(np.argmin(d))
            if not np.isfinite(d[j]): continue
            if d[j] < wf[0]: wf = (float(d[j]), f'{NF[i[j]][:36]} at lift {dz - LOW:.0f} above low stop, pan {pt[0]} tilt {pt[1]}')
    c['column_crown_over_lift_mm'] = [round(wf[0], 1), wf[1]]; log(var, 'robot checks done')
    # stereo frustum vs every gimbal part
    fov = {}
    for p_ in (-90, -45, 0, 45, 90):
        for t_ in (-10, 10, 25, 40, 50, 60):
            ap = vtk.vtkAppendPolyData()
            for k in MESH:
                if k in SKIP_FOV: continue
                V, F = MESH[k]; ap.AddInputData(poly(pose_pts(Gp[k], V, p_, t_), F))
            ap.Update(); obb = vtk.vtkOBBTree(); obb.SetDataSet(ap.GetOutput()); obb.BuildLocator()
            O, D = cam_rays(var, p_, t_); hit = 0; pts = vtk.vtkPoints()
            for o_, d_ in zip(O, D):
                if obb.IntersectWithLine(o_.tolist(), (o_ + 2000 * d_).tolist(), pts, None) != 0: hit += 1
            fov[f'{p_},{t_}'] = round(100.0 * hit / len(O), 1)
    c['fov_blocked_pct'] = fov; c['fov_worst'] = max(fov.items(), key=lambda kv: kv[1])
    c['fov_clear_all'] = all(v == 0 for v in fov.values()); log(var, 'fov done', c['fov_worst'])
    # random arm reach: which part classes an arm touches (< 4 mm) with the head at pan 0 / tilt 40 and pan +-60 / tilt 20
    cls = {'face': ('bezel', 'lenses', 'glass'), 'head': ('head', 'plug', 'board'), 'guard': tuple(k for k in MESH if k not in ('bezel', 'lenses', 'glass', 'head', 'plug', 'board'))}
    reach = {}
    for pt in ((0, 40), (60, 20), (-60, 20)):
        trees = {cn: cKDTree(np.concatenate([pose_pts(Gp[k], SPf[k][::2], *pt) for k in ks])) for cn, ks in cls.items()}
        allp = np.concatenate([pose_pts(Gp[k], SPf[k][::3], *pt) for k in MESH]); lo, hi = allp.min(0) - 10, allp.max(0) + 10
        st_ = {s: dict(contact=0, face_or_head=0, head_only=0, guard_first=0) for s in ('L', 'R')}
        for side, q, Pa in RAND:
            mm_ = ((Pa >= lo) & (Pa <= hi)).all(1)
            if not mm_.any(): continue
            Q = Pa[mm_]; dd = {cn: float(tr.query(Q, distance_upper_bound=40)[0].min()) for cn, tr in trees.items()}
            if min(dd.values()) > 4.0: continue
            s = st_[side]; s['contact'] += 1
            fh = min(dd['face'], dd['head'])
            if fh <= 4.0:
                s['face_or_head'] += 1
                if dd['guard'] > 4.0: s['head_only'] += 1
            if dd['guard'] <= 4.0 and dd['guard'] < fh: s['guard_first'] += 1
        reach[f'{pt[0]},{pt[1]}'] = st_
    c['arm_reach'] = reach
    VD[var]['checks'] = c; log(var, 'checks done in', round(time.time() - t0, 1), 's', json.dumps(c, default=str)[:1500])

# -------- mass --------
RHO, FILL = 1.25, 0.8     # PLA Matte (or PETG 1.27); thin shells print close to solid
old_vol = 53.24 + 11.45 + 14.85
for var in VARS:
    vols = VD[var]['vols']; pr = sum(v for k, v in vols.items() if VD[var]['P'][k][0] in ('print', 'bezel'))
    guard = sum(vols.get(k, 0) for k in ('saucer', 'cage_low'))
    g_ = lambda k: vols.get(k, 0) * RHO * FILL
    # centre of mass of the tilting group about the horn face, and of the pan group about the pan axis (servos 55 g, board 20 g [I])
    def com(keys, extra):
        mtot, mom = 0.0, np.zeros(3)
        for k in keys:
            V, F = VD[var]['MESH'][k]; ctr = sample(V, F, 2.0).mean(0); mk = g_(k)
            mtot += mk; mom += mk * ctr
        for mk, ctr in extra: mtot += mk; mom += mk * np.asarray(ctr)
        return mtot, mom / mtot
    mt, ct = com(('head', 'bezel'), [(20.0, (XP + 8, YC, ZT)), (6.0, (XP + 10, YC, ZT))])
    mp, cpn = com(('cradle', 'pod_cap', 'head', 'bezel'), [(55.0, (XP, YH + 18.5, ZT - 12.5)), (20.0, (XP + 8, YC, ZT)), (6.0, (XP + 10, YC, ZT))])
    VD[var]['mass'] = dict(printed_cm3=round(pr, 1), printed_g=round(pr * RHO * FILL, 1), guard_only_g=round(guard * RHO * FILL, 1),
                           per_part_g={k: round(g_(k), 1) for k in vols if VD[var]['P'][k][0] in ('print', 'bezel')},
                           old_printed_g_same_basis=round(old_vol * RHO * FILL, 1),
                           net_added_at_mast_top_g=round(pr * RHO * FILL + 2 * 55 + 14 - 12.8, 0),
                           tilt_group_g=round(mt, 1), tilt_com_from_horn_face_mm=round(float(YH - ct[1]), 1),
                           tilt_com_off_axis_mm=round(float(np.hypot(ct[0] - TA[0], ct[2] - TA[2])), 1),
                           pan_group_g=round(mp, 1), pan_com_off_pan_axis_mm=round(float(np.hypot(cpn[0] - XP, cpn[1])), 1))
    log(var, 'mass', VD[var]['mass'])

# ---------------- renders ----------------
PAINT = {'gb_print': ('#1b1b1d', 0.16, 0.86, 0.06), 'gb_print_pan': ('#29292c', 0.18, 0.86, 0.10), 'gb_bezel': ('#0c0c0d', 0.15, 0.7, 0.35), 'gb_servo': ('#2b2b2e', 0.18, 0.75, 0.25), 'gb_board': ('#20352a', 0.2, 0.8, 0.1),
         'gb_lens': ('#0d0d0e', 0.15, 0.6, 0.5), 'gb_glass': ('#2a3d5c', 0.2, 0.5, 0.9), 'gb_plug': ('#3a3a3c', 0.2, 0.8, 0.2)}
def repaint(acts):
    for a, g, n, oc in acts:
        if g in PAINT:
            c_, am, di, sp = PAINT[g]; p = a.GetProperty(); p.SetColor(*R.H(c_)); p.SetAmbient(am); p.SetDiffuse(di); p.SetSpecular(sp); p.SetSpecularPower(30)
def no_kit(items): return [it for it in items if not it[0].startswith(('KIT_hood', 'KIT_mask'))]
QT = dict(R.POSES['counter']); QT['_dz'] = 439 + LOW
IT = FR.split_plinth(no_kit(R.articulate(base, QT)))
def close(gitems, tgt, dvec, path, title, sub, dist=430, ang=28):
    ren, win, acts, ALL = FR.scene(IT + gitems, []); repaint(acts)
    cam = ren.GetActiveCamera(); cam.ParallelProjectionOff(); dv = np.array(dvec, float); dv /= np.linalg.norm(dv)
    cam.SetFocalPoint(*tgt); cam.SetPosition(*(np.array(tgt) + dist * dv)); cam.SetViewUp(0, 0, 1); cam.SetViewAngle(ang); ren.ResetCameraClippingRange()
    R.snap(win, path); R.caption(path, title, sub); del ren, win, acts
dzT = QT['_dz']
paths = {}
VIEW_A = ((0, 40), (1.0, -0.95, 0.55)); VIEW_B = ((40, 15), (0.55, -1.0, 0.35))
TG_OLD = [OXP - 15, 0, OZT + 15 + dzT]; TG_NEW = [XP - 15, 0, ZT + 15 + dzT]
for tag, ((pan, tilt), dv) in (('a', VIEW_A), ('b', VIEW_B)):
    p = OUT + f'gimbal_enclosed_before_{tag}.png'; close(old_items(pan, tilt, dzT), TG_OLD, dv, p, f'Before: U-yoke, pan {pan} / tilt {tilt} down', 'two exposed ST3215 servos, printed base, cup, yoke'); paths['old' + tag] = p
    if FAV in VD:
        p = OUT + f'gimbal_enclosed_after_{tag}.png'; close(items_of(FAV, pan, tilt, dzT), TG_NEW, dv, p, f'After ({FAV}): cantilever head, pan {pan} / tilt {tilt} down', 'servos hidden; head on one horn; black PLA Matte Charcoal'); paths['new' + tag] = p
if FAV in VD:
    R.sheet([paths['olda'], paths['newa'], paths['oldb'], paths['newb']], 2, OUT + 'gimbal_enclosed_sheet.png', 'Pan / tilt stereo head: U-yoke (left) vs enclosed cantilever head (right)',
            'top row pan 0 / tilt 40 down; bottom row pan 40 / tilt 15 down; same mast, bracket and taps')
NAMES = {'V1': 'V1 fixed visors (brim + saucer)', 'V2': 'V2 fixed cage (top ring + rear arc)', 'V3': 'V3 head shell + bumper lips', 'V4': 'V4 pan-stage cage (bar + brim + fins)'}
vp = []
for var in VARS:
    p = OUT + f'gimbal_variant_{var}.png'; c = VD[var].get('checks', {}); ms = VD[var]['mass']; vc = {True: 'yes', False: 'no'}.get(c.get('fov_clear_all'), dict(kv.split(':') for kv in os.environ.get('FOVCLEAR', '').split(',') if ':' in kv).get(var, '?'))
    close(items_of(var, 25, 30, dzT), TG_NEW, (1.0, -0.85, 0.5), p, NAMES[var], f"pan 25 / tilt 30 down | printed {ms['printed_g']:.0f} g | view clear {vc}", dist=470); vp.append(p)
R.sheet(vp, 2, OUT + 'gimbal_variants_sheet.png', 'Protected cantilever stereo head: 4 variants, same view (pan 25 / tilt 30 down)', 'all printed PLA Matte Charcoal (moving cradle shaded lighter here only for reading); servos, horns and board are inside')
# whole robot, favourite
if FAV in VD:
    park = FR.split_plinth(no_kit(R.articulate(base, R.POSES['bottom_park'])))
    ren, win, acts, ALL = FR.scene(park + items_of(FAV, 0, 40, LOW), [FR.stl_item('dock_L', 'dock'), FR.stl_item('dock_R', 'dock'), FR.stl_item('T2', 'tote')]); repaint(acts)
    R.cam_parallel(ren, ALL, (1.0, -0.82, 0.45)); p = OUT + 'gimbal_enclosed_robot.png'; R.snap(win, p)
    R.caption(p, f'Robot #1 with the stereo head, {NAMES[FAV].split(" (")[0]}', '3/4 front, lift at the low stop, camera at pan 0 / 40 deg down'); del ren, win, acts
for var in VARS:
    INFO['variants'][var] = dict(layout={k: round(v, 2) for k, v in VD[var]['lay'].items()}, volumes_cm3=VD[var]['vols'], valid=VD[var]['valid'], checks=VD[var].get('checks'), mass=VD[var]['mass'])
json.dump(INFO, open(OUT + ('gimbal_variants_renderonly.json' if SKIP else 'gimbal_variants.json'), 'w'), indent=1, default=str); log('done')
