"""12-18 concept (user: "camera where it is is fine, how about 2 DOF gimble? can u design this and show me what it looks like (not certain it will be used)").
Pan + tilt gimbal for the AR0144 stereo camera, hung in front of today's 40 deg camera bracket (screws into its 4 M3 camera taps; mast + bracket unchanged).
Two Waveshare/Feetech ST3215 12 V bus servos (vendor STEP, vendor_models/st3215_dl/3d/ST3215.step), printed PETG base / pan cup / tilt yoke, screws only.
  fixed : base (foot on the bracket face + bridge + top plate) + pan servo hanging under it, output horn DOWN, pan axis vertical
  pan   : cup over the top of the tilt servo, screwed to the pan horn; tilt servo vertical, axis along y
  tilt  : U-yoke on both tilt-servo horn discs (output + idler disc, so no extra pivot), front plate + spacer bosses, camera board, USB-C plug
Checks: gimbal vs both arms (every named pose + shoulder +-50 + shelf reach) over pan -90..90 x tilt -10..60; vs fixed column / crown over the full lift travel;
vs the carriage parts riding with it (mast, bracket, covers); moving vs fixed gimbal parts. Renders: 2 close-ups, robot 3/4 front, 3 stereo views at the shelf.
usage: python gimbal.py -> ../out/gimbal_*.png, ../out/gimbal.json, ../out/gimbal_parts/*.stl"""
import os, sys, re, json, itertools, time, numpy as np, vtk
T00 = time.time()
for p in ('@@ROOT@@/review/colour_schemes_1216/scripts', '@@ROOT@@/review/bambu_concepts_1218/scripts',
          '@@ROOT@@/review/final_look_1218/scripts'):
    sys.path.insert(0, p)
import cadquery as cq
import render2 as R
import handles as Hd
import tote as T
import final_render as FR
from boxcheck import sample
from scipy.spatial import cKDTree
from vtk.util.numpy_support import vtk_to_numpy as v2n
OUT = '@@ROOT@@/review/stereo_cam_1218/out/'; PD = OUT + 'gimbal_parts/'; os.makedirs(PD, exist_ok=True)
STEP = '@@ROOT@@/vendor_models/st3215_dl/3d/ST3215.step'
LOW = R.POSES['bottom_park']['_dz']; TOP = 1188.5 - 591.3
HF, VF = 65.0, 43.0; W_, H_ = 960, 600
def log(*a): print(*a, flush=True)
V3 = lambda *a: cq.Vector(*[float(x) for x in a])
def box(x0, x1, y0, y1, z0, z1): return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, pnt=V3(x0, y0, z0))
def cyl(r, h, p, d): return cq.Solid.makeCylinder(r, h, pnt=V3(*p), dir=V3(*d))
def U(*s):
    o = s[0]
    for x in s[1:]: o = o.fuse(x)
    return o.clean()
def tess(shape, tol=0.15):
    v, t = shape.tessellate(tol, 0.3); return np.array([[p.x, p.y, p.z] for p in v]), np.array(t, dtype=np.int64)
def xform(shape, M, t):
    """world = M @ p + t for a proper rotation M"""
    from OCP.gp import gp_Trsf
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    M = np.asarray(M, float); tr = gp_Trsf(); tr.SetValues(*[float(v) for v in (M[0, 0], M[0, 1], M[0, 2], t[0], M[1, 0], M[1, 1], M[1, 2], t[1], M[2, 0], M[2, 1], M[2, 2], t[2])])
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, tr, True).Shape())

# ---------------- robot + bracket frame ----------------
GEOM_ONLY = bool(os.environ.get('GEOM_ONLY'))
if GEOM_ONLY:     # fast geometry test without the robot model (fake bracket frame close to the real one)
    base = []; LENS0 = np.array([299.3, 0.5, 1045.2]); D0 = np.array([0.766, 0, -0.643]); cm = np.array([290.5, 0, 1054.0]); brk = np.array([[259.0, -36, 986], [297, 36, 1077]])
else:
    base, miss = R.load_pose('Design'); base = base + Hd.d2_caps(); log('loaded', len(base))
if not GEOM_ONLY:
    st = T.model_cams(base)['stereo']; LENS0, D0 = st[0], st[1]; TILT0 = float(np.degrees(np.arcsin(-D0[2]))); log('today lens (Design)', LENS0.round(1).tolist(), 'tilt', round(TILT0, 1))
    mask = np.concatenate([V[np.unique(F)] for n, g, V, F, oc in base if n.startswith('KIT_mask')]); cm = mask.mean(0)
    brk = np.concatenate([V[np.unique(F)] for n, g, V, F, oc in base if n.startswith('KIT_bracket')])
d0 = np.array([np.cos(np.radians(40)), 0.0, -np.sin(np.radians(40))])      # bracket leg is 40 deg (released part)
eu = np.array([np.sin(np.radians(40)), 0.0, np.cos(np.radians(40))])
_leg = brk[(np.abs(brk[:, 1]) < 36) & (np.abs((brk - cm) @ eu) < 18) & (np.abs((brk - cm) @ d0) < 25)]     # the 40 deg leg behind the camera only
hb = float((_leg @ d0).max()) if not GEOM_ONLY else float(cm @ d0 - 8.4); CB = cm - ((cm @ d0) - hb) * d0; CB[1] = 0.0
log('leg points', 0 if GEOM_ONLY else len(_leg)); log('bracket face offset', round(hb, 2), 'mask centre to face', round(float(cm @ d0 - hb), 2), 'tap centre CB', CB.round(2).tolist(), 'bracket bbox', brk.min(0).round(1).tolist(), brk.max(0).round(1).tolist())
if not (5.0 < float(cm @ d0 - hb) < 12.0):
    log('WARNING bracket face not found cleanly (mask to face', round(float(cm @ d0 - hb), 2), '); using the camera stack 8.4'); hb = float(cm @ d0 - 8.4); CB = cm - 8.4 * d0; CB[1] = 0.0
BRK_TOP = float(brk[:, 2].max())
eu = np.array([np.sin(np.radians(40)), 0.0, np.cos(np.radians(40))])            # up along the bracket face

# ---------------- gimbal layout (Design frame) ----------------
XP = CB[0] + float(os.environ.get('PAN_DX', '61'))    # pan axis x (vertical line through (XP, 0))
LC = 34.0                                              # lens (entrance) from the tilt axis along the view
ZT = LENS0[2] + LC * np.sin(np.radians(40))            # tilt-axis height: at 40 deg down the lens sits at today's height
ZH = ZT + 40.6                                         # pan horn face (pan servo output, facing down)
log('pan axis x', round(XP, 1), 'tilt axis z', round(ZT, 1))
# vendor servo: STEP frame x = length (short end +9.6, long end -35.6), y = horn axis (faces +9.6 / -28.2), z = width (+-12.36); output axis at x = 0, z = 0
SV = cq.importers.importStep(STEP).val(); SYC = -9.3
M_TILT = [[0, 0, 1], [0, 1, 0], [-1, 0, 0]]            # STEP -> world: length vertical (long end up), horn axis along y, width along x
M_PAN = [[1, 0, 0], [0, 0, 1], [0, -1, 0]]             # STEP -> world: length along x (long end back), horn axis vertical (output face down), width along y
SVV, SVF = None, None   # vendor servo mesh, tessellated once (OCC transform + fine tessellation of the 1117-face STEP is too slow)
SVV, SVF = (lambda vf: (np.array([[p.x, p.y, p.z] for p in vf[0]]), np.array(vf[1], dtype=np.int64)))(SV.tessellate(0.5, 0.5))
tilt_servo = (SVV @ np.array(M_TILT, float).T + [XP, -SYC, ZT], SVF)        # world = (XP + z_s, y_s + 9.3, ZT - x_s)
pan_servo = (SVV @ np.array(M_PAN, float).T + [XP, 0.0, ZH + 9.6], SVF)     # world = (XP + x_s, z_s, ZH + 9.6 - y_s)
def hole_y(r, x, z, y0, y1): return cyl(r, y1 - y0, (x, y0, z), (0, 1, 0))
def hole_z(r, x, y, z0, z1): return cyl(r, z1 - z0, (x, y, z0), (0, 0, 1))
def hole_x(r, y, z, x0, x1): return cyl(r, x1 - x0, (x0, y, z), (1, 0, 0))
HORN = [(7, 0), (-7, 0), (0, 7), (0, -7)]              # 4 horn screw holes on the 19.2 disc (drawing: 14 apart)

# tilt group, built in world at pan 0 / tilt 0 (camera looking along +x), tilt axis through (XP, *, ZT)
YI, YO = 19.4, 23.4                                     # yoke arm inner / outer |y| (outside the 37.8 servo, horn faces at y +16.8 / -18.2)
arms = []
for s in (1, -1):
    y0 = YI if s > 0 else -YO
    a = U(cyl(11.5, YO - YI, (XP, y0, ZT), (0, 1, 0)), box(XP, XP + 24, y0, y0 + (YO - YI), ZT - 10, ZT + 10))
    face = 16.8 if s > 0 else -18.2                                         # horn disc face (vendor STEP, near the axis)
    pad = cyl(9.5, YI - 16.8, (XP, 16.8, ZT), (0, 1, 0)) if s > 0 else cyl(9.5, YI - 18.2, (XP, -YI, ZT), (0, 1, 0))     # spacer pad from the arm to the horn disc face
    a = a.fuse(pad)
    for hx, hz in HORN: a = a.cut(hole_y(1.3, XP + hx, ZT + hz, -40, 40))
    a = a.cut(hole_y(3.5, XP, ZT, -40, 40))                                 # horn centre screw access
    arms.append(a)
log('t', round(time.time() - T00, 1), 'plate = box(')
plate = box(XP + 21, XP + 24, -34, 34, ZT - 17, ZT + 17)
for y in (-30, 30):
    for z in (-12, 12): plate = plate.fuse(cyl(3.6, 4.0, (XP + 24, y, ZT + z), (1, 0, 0)))          # 4 mm spacer bosses (as today's hood)
nutb = [box(XP + 16.5, XP + 21, sy * 24, sy * 36, ZT - 17, ZT + 17) if sy > 0 else box(XP + 16.5, XP + 21, -36, -24, ZT - 17, ZT + 17) for sy in (1, -1)]
log('t', round(time.time() - T00, 1), 'yoke = U(pla')
yoke = U(plate, *arms, *nutb)
yoke = yoke.cut(box(XP + 15, XP + 30, -9, 9, ZT - 8, ZT + 14))                                      # USB-C plug window
for y in (-30, 30):
    for z in (-12, 12):
        yoke = yoke.cut(hole_x(1.7, y, ZT + z, XP + 10, XP + 40))
        nut = cq.Solid.extrudeLinear(cq.Wire.makePolygon([V3(XP + 16.5, y + 3.18 * np.cos(np.radians(a_)), ZT + z + 3.18 * np.sin(np.radians(a_))) for a_ in range(30, 391, 60)]), [], V3(4.2, 0, 0))
        yoke = yoke.cut(nut)                                                                         # M3 lock-nut pocket (DIN 985, 4 deep) from the back
log('t', round(time.time() - T00, 1), 'board = box(')
board = box(XP + 28, XP + 29.6, -33, 33, ZT - 15, ZT + 15)
for y in (-30, 30):
    for z in (-12, 12): board = board.cut(hole_x(1.7, y, ZT + z, XP + 27, XP + 31))
lenses = U(*[cyl(7.0, 8.0, (XP + 29.6, y, ZT), (1, 0, 0)) for y in (-26, 26)])
glass = U(*[cyl(4.0, 0.6, (XP + 37.6, y, ZT), (1, 0, 0)) for y in (-26, 26)])
plug = U(box(XP + 19, XP + 28, -6, 6, ZT - 3.5, ZT + 3.5), box(XP + 19, XP + 25, -6, 6, ZT + 3.5, ZT + 13))      # right-angle USB-C, head turned up (<= 13 x 8)
# pan group: cup over the top 13.6 mm of the tilt servo, top plate screwed to the pan horn
log('t', round(time.time() - T00, 1), 'cup = box(')
cup = box(XP - 15.4, XP + 15.4, -22.2, 22.2, ZT + 22, ZT + 40.6).cut(box(XP - 12.6, XP + 12.6, -19.2, 19.2, ZT + 21, ZT + 35.8))
for x in (-10.25, 10.25): cup = cup.cut(hole_y(1.2, XP + x, ZT + 32.75, -30, 30))               # 4 x servo case screws through the side walls (case holes 32.75 from the axis)
for hx, hy in HORN: cup = cup.cut(hole_z(1.3, XP + hx, hy, ZT + 30, ZT + 45))
cup = cup.cut(hole_z(3.5, XP, 0, ZT + 30, ZT + 45))
cup = cup.cut(box(XP - 16, XP - 8, 14, 23, ZT + 22, ZT + 30))                                    # notch for the camera lead tie on the +y side
# fixed: base = foot on the bracket face + bridge + top plate over the pan servo
log('t', round(time.time() - T00, 1), 'TOPZ0 = ')
TOPZ0 = ZH + 37.8 + 0.2
topp = box(XP - 41, XP + 12, -16, 16, TOPZ0, TOPZ0 + 5).cut(hole_z(11.0, XP, 0, TOPZ0 - 1, TOPZ0 + 6))
for x in (-8.3, -32.75):
    for y in (-10.25, 10.25): topp = topp.cut(hole_z(1.2, XP + x, y, TOPZ0 - 1, TOPZ0 + 6))
wall = box(XP - 41, XP - 36, -12, 12, CB[2] - 8, TOPZ0 + 5)
bridge = box(CB[0] + 2, XP - 36, -10, 10, CB[2] - 8, TOPZ0 + 5).cut(box(CB[0] + 6, XP - 44, -6, 6, CB[2] + 22, TOPZ0 - 4))   # hollow web (4 mm walls)
foot_l = box(0, 5, -35, 35, -17, 17)                                    # bracket-face frame: x = out of the face (d0), z = up the face (eu)
for y in (-30, 30):
    for z in (-12, 12): foot_l = foot_l.cut(cyl(1.7, 10, (-1, y, z), (1, 0, 0))).cut(cyl(3.2, 3, (2.2, y, z), (1, 0, 0)))   # M3 x 10 into the bracket taps, c-bore
Mf = np.stack([d0, [0, 1.0, 0], eu], 1)                                  # local -> world
foot = xform(foot_l, Mf.tolist(), CB)
log('t', round(time.time() - T00, 1), 'basep = U(fo')
basep = U(foot, bridge, wall, topp)
half = box(-500, 0, -100, 100, -500, 500)                                # behind the face plane, below the bracket top: cut (the bracket is there)
cutter = xform(half, [[d0[0], 0, eu[0]], [0, 1, 0], [d0[2], 0, eu[2]]], CB)
cutter = cutter.cut(box(0, 1000, -200, 200, BRK_TOP + 1.0, 3000))
log('t', round(time.time() - T00, 1), 'basep = base')
basep = basep.cut(cutter)
for y in (-30, 30):
    for z in (-12, 12):
        p = CB + y * np.array([0, 1.0, 0]) + z * eu
        basep = basep.cut(cyl(3.2, 60, tuple(p + 2.2 * d0), tuple(d0)))  # driver access along each foot screw axis
# cable stub along the +y arm (rides the tilt yoke) and lead clips
log('t', round(time.time() - T00, 1), 'PARTS = dict')
PARTS = dict(base=('print', basep), pan_servo=('servo', pan_servo), cup=('print', cup), tilt_servo=('servo', tilt_servo), yoke=('print', yoke),
             board=('board', board), lenses=('lens', lenses), glass=('glass', glass), plug=('plug', plug))
GROUP = dict(base='fixed', pan_servo='fixed', cup='pan', tilt_servo='pan', yoke='tilt', board='tilt', lenses='tilt', glass='tilt', plug='tilt')
MESH = {}; info = dict(layout=dict(pan_axis_x=round(XP, 1), tilt_axis_z=round(ZT, 1), lens_offset_from_tilt_axis=LC, CB=CB.round(2).tolist(), bracket_face_offset=round(hb, 2)))
vols = {}
for k, (cl, sh) in PARTS.items():
    if isinstance(sh, tuple): MESH[k] = sh; vols[k] = 42.6; V = sh[0]; log('part', k, 'vendor mesh'); continue
    V, F = tess(sh); MESH[k] = (V, F); vols[k] = round(sh.Volume() / 1000.0, 2)
    cq.exporters.export(cq.Workplane().add(sh), PD + f'{k}.stl', tolerance=0.1, angularTolerance=0.2) if k in ('base', 'cup', 'yoke') else None
    log('part', k, 'vol cm3', vols[k], 'bbox', V.min(0).round(1).tolist(), V.max(0).round(1).tolist())
info['volumes_cm3'] = vols
if GEOM_ONLY:
    print('valid', {k: PARTS[k][1].isValid() for k in PARTS if not isinstance(PARTS[k][1], tuple)}); sys.exit(0)
for k in ('base', 'cup', 'yoke'):
    info.setdefault('valid', {})[k] = bool(PARTS[k][1].isValid())

# ---------------- pose transforms ----------------
TA = np.array([XP, 0.0, ZT]); PA = np.array([XP, 0.0, 0.0])
def Rz(a): return R.rodrigues((0, 0, 1), a)
def Ry(a): return R.rodrigues((0, 1, 0), a)
def pose_pts(k, P, pan, tilt):
    g = GROUP[k]
    if g == 'fixed': return P
    if g == 'tilt': P = (P - TA) @ Ry(tilt).T + TA
    return (P - PA) @ Rz(pan).T + PA
def cam_of(pan, tilt):
    d = Rz(pan) @ Ry(tilt) @ np.array([1.0, 0, 0]); lens = Rz(pan) @ (TA + LC * (Ry(tilt) @ np.array([1.0, 0, 0])) - PA) + PA; return lens, d
log('lens at pan 0 / tilt 40', cam_of(0, 40)[0].round(1).tolist(), 'today', LENS0.round(1).tolist())
info['lens_pan0_tilt40'] = cam_of(0, 40)[0].round(1).tolist(); info['lens_today'] = LENS0.round(1).tolist()
def gimbal_items(pan, tilt, dz, cable=True):
    out = []
    for k, (cl, sh) in PARTS.items():
        V, F = MESH[k]; out.append((f'GB_{k}', 'gb_' + cl, pose_pts(k, V, pan, tilt) + [0, 0, dz], F, None))
    if cable:
        V, F = cable_mesh(pan, tilt); out.append(('GB_cable', 'gb_cable', V + [0, 0, dz], F, None))
    return out
def tube(pts, r=2.35, n=12):
    """polyline -> closed-ish tube mesh"""
    pts = np.asarray(pts, float); Vs = []; Fs = []
    for i in range(len(pts)):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; t /= np.linalg.norm(t)
        a = np.cross(t, [0, 0, 1.0]) if abs(t[2]) < 0.9 else np.cross(t, [1.0, 0, 0]); a /= np.linalg.norm(a); b = np.cross(t, a)
        for j in range(n):
            th = 2 * np.pi * j / n; Vs.append(pts[i] + r * (np.cos(th) * a + np.sin(th) * b))
    for i in range(len(pts) - 1):
        for j in range(n):
            a0, a1, b0, b1 = i * n + j, i * n + (j + 1) % n, (i + 1) * n + j, (i + 1) * n + (j + 1) % n; Fs += [[a0, b0, a1], [a1, b0, b1]]
    return np.array(Vs), np.array(Fs)
def bez(p0, p1, p2, p3, n=14):
    t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3
def cable_mesh(pan, tilt):
    """camera USB-C lead: plug head (tilt) -> along the +y yoke arm to the tilt axis (tilt) -> up the cup side to its tie notch (pan)
    -> free service loop (sags, ~110 mm free) -> tie on the base wall (fixed) -> down the bridge to the mast web tie holes (fixed)"""
    tl = lambda p: pose_pts('yoke', np.array([p], float), pan, tilt)[0]
    pn = lambda p: pose_pts('cup', np.array([p], float), pan, tilt)[0]
    a = [tl((XP + 22, 0, ZT + 13)), tl((XP + 22, 0, ZT + 17)), tl((XP + 14, 27, ZT + 8)), tl((XP + 2, 27, ZT + 2))]
    b = [pn((XP - 4, 27, ZT + 10)), pn((XP - 12, 26, ZT + 26))]
    w = np.array([XP - 43.5, 18.0, ZT + 52.0]); m = np.array([XP - 43.5, 18.0, CB[2] + 10]); mt = np.array([CB[0] - 20, 18.0, CB[2] - 30])
    c0 = b[-1]; loop = bez(c0, c0 + np.array([0, 30.0, -8]) , w + np.array([20.0, 40.0, -45]), w)
    pts = np.vstack([a, b[:-1], loop, [m]])      # below the bridge it follows today's route (bracket slot, mast web tie holes)
    return tube(pts)
GRID = [(p, t) for p in (-90, -60, -30, 0, 30, 60, 90) for t in (-10, 10, 25, 40, 60)]

# ---------------- checks ----------------
SP = {k: sample(*MESH[k], 3.0) for k in PARTS}
def gpts(pan, tilt, groups=('fixed', 'pan', 'tilt')):
    return np.concatenate([pose_pts(k, SP[k], pan, tilt) for k in PARTS if GROUP[k] in groups])
chk = {}
# moving vs fixed gimbal parts, tilt group vs pan group
tf = cKDTree(np.concatenate([SP[k] for k in PARTS if GROUP[k] == 'fixed'])); mm = (1e9, None); tp = (1e9, None)
for p_, t_ in itertools.product(range(-90, 91, 15), range(-10, 61, 5)):
    mv = gpts(p_, t_, ('pan', 'tilt')); d = float(tf.query(mv)[0].min())
    if d < mm[0]: mm = (d, (p_, t_))
    tp_t = cKDTree(gpts(p_, t_, ('pan',))); d2 = float(tp_t.query(gpts(p_, t_, ('tilt',)))[0].min())
    if d2 < tp[0]: tp = (d2, (p_, t_))
chk['moving_vs_fixed_gimbal_mm'] = [round(mm[0], 1), mm[1]]; chk['tilt_yoke_vs_tilt_servo_and_cup_mm'] = [round(tp[0], 1), tp[1]]; log('self', chk)
# vs carriage parts riding with it (mast, bracket, covers, deck) in the Design frame; hood + mask are replaced
ride = [(n, V, F) for n, g, V, F, oc in base if (id(V) in R.RIDE or n.startswith('KIT_')) and not n.startswith(('KIT_hood', 'KIT_mask')) and not R.TAGS.get(id(V))]
RP = np.concatenate([sample(V, F, 3.0) for n, V, F in ride]); RN = np.concatenate([[n] * len(sample(V, F, 3.0)) for n, V, F in ride])
m = (RP[:, 0] > CB[0] - 120) & (RP[:, 2] > CB[2] - 200); RP, RN = RP[m], RN[m]; rt = cKDTree(RP)
nb = np.array([not n.startswith('KIT_bracket') for n in RN]); rt2 = cKDTree(RP[nb])
fx = gpts(0, 0, ('fixed',)); d, i = rt2.query(fx); chk['base_and_pan_servo_vs_carriage_except_bracket_mm'] = [round(float(d.min()), 2), RN[nb][i[np.argmin(d)]][:40]]
from boxcheck import sdf
from probe_tools import poly
bsdf = sdf(poly(*MESH['base'])); BP = RP[~nb]; near = BP[np.linalg.norm(BP - CB, axis=1) < 80]
sd = np.array([bsdf.EvaluateFunction(*p) for p in near]); chk['bracket_points_inside_base'] = int((sd < -0.2).sum()); chk['bracket_min_signed_dist_to_base_mm'] = round(float(sd.min()), 2)
best = (1e9, None)
for p_, t_ in GRID:
    d, i = rt.query(gpts(p_, t_, ('pan', 'tilt')))
    if d.min() < best[0]: best = (float(d.min()), (p_, t_, RN[i[np.argmin(d)]][:40]))
chk['moving_vs_carriage_mm'] = [round(best[0], 1), best[1]]; log('carriage', chk)
# vs arms: named poses + shoulder +-50 + the shelf reach, over the pan x tilt grid
armS = []
for n, g, V, F in [(n, g, V, F) for n, g, V, F, oc in base]:
    tg = R.TAGS.get(id(V))
    if tg and tg[1] >= 1:
        P = sample(V, F, 5.0); R.TAGS[id(P)] = tg; armS.append((n, g, P, np.zeros((0, 3), int), None))
QS = {'R': {1: -10, 2: -70, 3: 100, 4: -45}, 'L': dict(R.POSES['bottom_park']['L']), '_dz': TOP}
poses = []
for pz, Q0 in list(R.POSES.items()) + [('shelf_reach', QS)]:
    for q1 in (np.arange(-50, 50.1, 10) if pz != 'shelf_reach' else [0]):
        Qx = {s: dict(Q0.get(s, {})) for s in ('L', 'R')}; Qx['_dz'] = Q0.get('_dz', 0.0)
        for s in ('L', 'R'): Qx[s][1] = Q0.get(s, {}).get(1, 0) + q1
        poses.append((f'{pz} J1{q1:+.0f}', Qx))
GP = {pt: gpts(*pt) for pt in GRID}
wa = (1e9, None); w0 = (1e9, None)
for lab, Qx in poses:
    out = R.articulate(armS, Qx); P = np.concatenate([o[2] for o in out]) - [0, 0, Qx.get('_dz', 0.0)]; tr = cKDTree(P)
    for pt, G in GP.items():
        dd = float(tr.query(G)[0].min())
        if dd < wa[0]: wa = (dd, f'{lab}, pan {pt[0]} tilt {pt[1]}')
        if 'J1+0' in lab and dd < w0[0]: w0 = (dd, f'{lab}, pan {pt[0]} tilt {pt[1]}')
chk['arms_named_poses_mm'] = [round(w0[0], 1), w0[1]]; chk['arms_with_shoulder_swing_mm'] = [round(wa[0], 1), wa[1]]; log('arms', chk)
# vs the fixed column / crown over the lift travel
fixed = [(n, sample(V, F, 6.0)) for n, g, V, F, oc in base if not R.TAGS.get(id(V)) and id(V) not in R.RIDE and not n.startswith('KIT_')]
PF = np.concatenate([p for n, p in fixed]); NF = np.concatenate([[n] * len(p) for n, p in fixed]); mz = PF[:, 2] > 900; PF, NF = PF[mz], NF[mz]; ft = cKDTree(PF)
wf = (1e9, None)
for dz in np.arange(LOW, TOP + 1, 25.0):
    for pt, G in GP.items():
        d, i = ft.query(G + [0, 0, dz]); j = int(np.argmin(d))
        if d[j] < wf[0]: wf = (float(d[j]), f'{NF[i[j]][:36]} at lift {dz - LOW:.0f} above low stop, pan {pt[0]} tilt {pt[1]}')
chk['column_crown_over_lift_mm'] = [round(wf[0], 1), wf[1]]; log('fixed', chk)
info['checks'] = chk

# ---------------- mass ----------------
PETG = 1.27; FILL = 0.75     # printed: 4 walls + 40 % infill on parts this small ~ 75 % of solid (estimate)
pr = sum(vols[k] for k in ('base', 'cup', 'yoke')) * PETG * FILL
hood = [(n, V, F) for n, g, V, F, oc in base if n.startswith(('KIT_hood', 'KIT_mask'))]
def mvol(V, F):
    t = V[F]; return float(np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6.0 / 1000.0)
hv = {n[:20]: round(abs(mvol(V, F)), 2) for n, V, F in hood}
removed = sum(hv.values()) * PETG * FILL
info['mass_g'] = dict(printed_parts_est=round(pr, 1), servos_2x='2 x 55-60 typical (Waveshare page lists 89 g, likely boxed)', screws_est=8,
                      removed_hood_mask_est=round(removed, 1), hood_mask_cm3=hv,
                      net_added_at_mast_top_low=round(pr + 2 * 55 + 8 - removed, 0), net_added_at_mast_top_high=round(pr + 2 * 89 + 8 - removed, 0))
log('mass', info['mass_g'])

# ---------------- renders ----------------
PAINT = {'gb_print': ('#18181a', 0.16, 0.86, 0.06), 'gb_servo': ('#2b2b2e', 0.18, 0.75, 0.25), 'gb_board': ('#20352a', 0.2, 0.8, 0.1), 'gb_lens': ('#0d0d0e', 0.15, 0.6, 0.5),
         'gb_glass': ('#2a3d5c', 0.2, 0.5, 0.9), 'gb_plug': ('#3a3a3c', 0.2, 0.8, 0.2), 'gb_cable': ('#1e1e20', 0.2, 0.8, 0.1)}
def repaint(acts):
    for a, g, n, oc in acts:
        if g in PAINT:
            c, am, di, sp = PAINT[g]; p = a.GetProperty(); p.SetColor(*R.H(c)); p.SetAmbient(am); p.SetDiffuse(di); p.SetSpecular(sp); p.SetSpecularPower(30)
def no_kit(items): return [it for it in items if not it[0].startswith(('KIT_hood', 'KIT_mask'))]
paths = {}
# close-ups at the table lift height (439 above the low stop), arms in the counter pose
QT = dict(R.POSES['counter']); QT['_dz'] = 439 + LOW
IT = R.articulate(base, QT)
for tag, (pan, tilt), dvec in (('a', (0, 40), (1.0, -0.95, 0.55)), ('b', (40, 15), (0.55, -1.0, 0.35))):
    sc = FR.split_plinth(no_kit(IT)) + gimbal_items(pan, tilt, QT['_dz'])
    ren, win, acts, ALL = FR.scene(sc, []); repaint(acts)
    cam = ren.GetActiveCamera(); cam.ParallelProjectionOff(); tgt = np.array([XP - 15, 0, ZT + 15 + QT['_dz']]); dv = np.array(dvec); dv /= np.linalg.norm(dv)
    cam.SetFocalPoint(*tgt); cam.SetPosition(*(tgt + 620 * dv)); cam.SetViewUp(0, 0, 1); cam.SetViewAngle(28); cam.SetWindowCenter(0, 0); ren.ResetCameraClippingRange()
    p = OUT + f'gimbal_close_{tag}.png'; R.snap(win, p)
    R.caption(p, f'Pan / tilt gimbal on today\'s mast: pan {pan} deg, tilt {tilt} deg down', 'black = printed PETG base, cup, yoke; dark grey = 2 x ST3215 servos; silver mast + 40 deg bracket unchanged')
    paths[tag] = p; del ren, win, acts
# whole robot 3/4 front at the low stop (park), with docks + medium box, gimbal at pan 0 / tilt 40
park = FR.split_plinth(no_kit(R.articulate(base, R.POSES['bottom_park'])))
ren, win, acts, ALL = FR.scene(park + gimbal_items(0, 40, LOW), [FR.stl_item('dock_L', 'dock'), FR.stl_item('dock_R', 'dock'), FR.stl_item('T2', 'tote')]); repaint(acts)
R.cam_parallel(ren, ALL, (1.0, -0.82, 0.45)); p = OUT + 'gimbal_robot_front.png'; R.snap(win, p)
R.caption(p, 'Robot #1 with the pan / tilt stereo gimbal (concept)', '3/4 front, lift at the low stop, camera at pan 0 / 40 deg down'); paths['robot'] = p; del ren, win, acts
# stereo views at the shelf (boards 0.9 / 1.2 / 1.5 m, lift at the top, right gripper on the 1.2 m board)
SX0, SD, SW, ST = 640.0, 320.0, 450.0, 18.0
def shelf_things():
    th = []
    for zt in (900.0, 1200.0, 1500.0, 120.0):
        V, F = FR.boxmesh((SX0, -SW, zt - ST), (SX0 + SD, SW, zt)); th.append(('table', 'table', V, F, None))
    for s in (-1, 1):
        V, F = FR.boxmesh((SX0, (SW if s > 0 else -SW - ST), 0), (SX0 + SD, (SW + ST if s > 0 else -SW), 1800)); th.append(('table', 'table', V, F, None))
    V, F = FR.boxmesh((SX0 + SD, -SW - ST, 0), (SX0 + SD + 12, SW + ST, 1800)); th.append(('table', 'table', V, F, None))
    V, F = FR.boxmesh((SX0, -SW - ST, 1800), (SX0 + SD + 12, SW + ST, 1818)); th.append(('table', 'table', V, F, None))
    for c, r, h, col in (((SX0 + 120, 120, 1200), 35, 110, '#C0392B'), ((SX0 + 200, -260, 1200), 30, 70, '#27AE60'), ((SX0 + 150, 200, 1500), 35, 120, '#2E6FB6'),
                         ((SX0 + 160, -100, 900), 40, 90, '#8E44AD')):
        V, F = FR.cylmesh(np.array(c), r, h); th.append(('thing:' + col, 'thing', V, F, None))
    V, F = FR.boxmesh((SX0 + 60, -60, 1200), (SX0 + 170, 10, 1245)); th.append(('thing:#E1B12C', 'thing', V, F, None))
    return th
IS = R.articulate(base, QS)
ARMGRP = set(T.ARMG) | {'accent', 'camera'}
CLASS = {'table': (1, 0, 0), 'thing': (0, 1, 0), 'arm': (0, 0, 1), 'grip': (1, 1, 0), 'other': (0, 1, 1)}
def item_class(it):
    n, g, V, F, oc = it
    if g in ('table', 'thing'): return g
    if g not in ARMGRP or n.startswith(('KIT_', 'C2f ', 'C2r ', 'GB_')): return 'other'
    tg = R.TAGS.get(id(V)); return 'grip' if tg and tg[1] == 6 else 'arm'
def shares(ren, win, acts, classes):
    keep = []
    for (a, g, n, oc), k in zip(acts, classes):
        p = a.GetProperty(); keep.append((p.GetColor(), p.GetLighting())); p.LightingOff(); p.SetColor(*CLASS[k])
    others = []; ac = ren.GetActors(); ac.InitTraversal(); mine = {a.GetAddressAsString('vtkActor') for a, g, n, oc in acts}
    for _ in range(ac.GetNumberOfItems()):
        a = ac.GetNextActor()
        if a is not None and a.GetAddressAsString('vtkActor') not in mine and a.GetVisibility(): others.append(a); a.SetVisibility(0)
    bg = ren.GetBackground(); ren.SetBackground(0, 0, 0); win.SetMultiSamples(0); win.Render()
    f = vtk.vtkWindowToImageFilter(); f.SetInput(win); f.ReadFrontBufferOff(); f.Update(); im = v2n(f.GetOutput().GetPointData().GetScalars())[:, :3].astype(int)
    res = {k: round(100 * float((np.abs(im - np.array(c) * 255).sum(1) < 60).sum()) / len(im), 1) for k, c in CLASS.items()}
    for (a, g, n, oc), (c, l) in zip(acts, keep): p = a.GetProperty(); p.SetColor(*c); p.SetLighting(l)
    for a in others: a.SetVisibility(1)
    ren.SetBackground(*bg); win.SetMultiSamples(8); return res
def grip_in(items, pos, d):
    up = np.array([0, 0, 1.0]); rt = np.cross(d, up); rt /= np.linalg.norm(rt); u = np.cross(rt, d); res = {}
    for side in ('L', 'R'):
        vv = [V[np.unique(F)] for n, g, V, F, oc in items if g in ARMGRP and not n.startswith(('KIT_', 'GB_')) and R.TAGS.get(id(V)) == (side, 6)]
        if not vv: continue
        v = np.concatenate(vv) - pos; z = v @ d; ah = np.degrees(np.arctan2(v @ rt, z)); av = np.degrees(np.arctan2(v @ u, z))
        res[side] = round(100 * float(((np.abs(ah) < HF / 2) & (np.abs(av) < VF / 2) & (z > 0)).mean()))
    return res
sv = []
for pan, tilt, lab in ((0, 20, 'straight ahead, 20 deg down'), (-30, 35, 'panned 30 deg right to the gripper, 35 deg down'), (35, 5, 'panned 35 deg left, 5 deg down (scan the shelf)')):
    lens, d = cam_of(pan, tilt); lens = lens + [0, 0, TOP]
    items = FR.split_plinth(no_kit(IS)) + [FR.stl_item('dock_L', 'dock', TOP - LOW), FR.stl_item('dock_R', 'dock', TOP - LOW), FR.stl_item('T2', 'tote', TOP - LOW)] + shelf_things()
    items = items + [it for it in gimbal_items(pan, tilt, TOP) if it[1] not in ('gb_board', 'gb_lens', 'gb_glass', 'gb_plug')]
    ren, win, acts, ALL = FR.scene(items, []); repaint(acts); win.SetSize(W_, H_); T.cam_model(ren, (lens, d, (HF, VF)))
    p = OUT + f'gimbal_shelf_p{pan:+d}_t{tilt}.png'; R.snap(win, p); sh = shares(ren, win, acts, [item_class(it) for it in items]); g = grip_in(IS, lens, d)
    R.caption(p, f'Stereo view: pan {pan:+d}, tilt {tilt} down ({lab})', f"boards {sh['table']}%  objects {sh['thing']}%  arms {sh['arm']}%  grippers {sh['grip']}%  other {sh['other']}%  |  right gripper in frame {g.get('R')}%")
    info.setdefault('shelf_views', {})[f'{pan},{tilt}'] = dict(pct=sh, grip=g, lens=lens.round(0).tolist()); sv.append(p); del ren, win, acts
R.sheet(sv, 3, OUT + 'gimbal_shelf_sheet.png', 'Stereo view from the pan / tilt gimbal at a shelf', 'lift at the top; boards 0.9 / 1.2 / 1.5 m; right gripper on the 1.2 m board')
R.sheet([paths['a'], paths['b']], 2, OUT + 'gimbal_close_sheet.png', 'Pan / tilt stereo gimbal on today\'s mast + bracket (concept)', 'two ST3215 bus servos, printed PETG base / cup / yoke, screws only; base screws into the bracket\'s 4 camera taps')
json.dump(info, open(OUT + 'gimbal.json', 'w'), indent=1, default=str); log(json.dumps(info, default=str))

