"""J1 cable loop guide (2026-12-10). Two PETG prints per arm, screws only. Left arm, frame A; right arm = mirror (y -> -y). Shape solved in diag/rod_j1u.py.
2026-12-14 (K-PARKW1, 711 doorway): everything below is turned ROT = 102 deg CCW about J1 (env LT_ROT; 0 = the old tray): fold wall theta 142..292, static tie 272, drum tie 287 + q1, window at the tie. Angles below are the ROT 0 values.
LT  tray, link 0: floor z 22..24.5 over the open carriage cover rim (top z 20.5), fold wall r 142 over theta 40..186, narrow wall r 90 elsewhere, 4 x M3x8 into the B0 hat walls.
LD  drum, link 1: r 73, hangs under the yoke base, 4 x M3x16 from above through B1. 3 leads (AA2, AB1, AC1; d 6.2) + USB AU1 (d 6.2 since 2026-12-11) lie stacked on edge: z 24.5..49.8; hood bottom z 54.
Leads rise through the floor window (x -89..-58, y -86..-59), pass outside the narrow wall, tie at theta 170 / r 138, fold back onto the drum, tie on the drum at theta 185 + q1.
Run after arm_v2b.py (local queue / cloud; never the 2nd Mac): python loops_v2b.py -> out_loops/ (STEP L + R, overlaps, sweep, render)."""
import os, sys, json, math, itertools, time
HERE = os.path.dirname(os.path.abspath(__file__)); os.environ['LIB'] = '1'; OUTL = os.environ.get('OUTL', os.path.join(HERE, 'out_loops')); os.makedirs(OUTL, exist_ok=True)
g = {'__file__': os.path.join(HERE, 'arm_v2b.py'), '__name__': 'arm_lib'}
try: exec(compile(open(g['__file__']).read(), g['__file__'], 'exec'), g)
except SystemExit: pass
cq, P, cyl, box, V, posed_one, dist = (g[k] for k in ('cq', 'P', 'cyl', 'box', 'V', 'posed_one', 'dist'))
ZF0, ZF1, ZW = 22.0, 24.5, 51.0; W, WN, TW_ = 142.0, 90.0, 2.5; RD = 73.0; zb0 = g['zb0']
pol = lambda r, t: (r * math.cos(math.radians(t)), r * math.sin(math.radians(t)))
def sector(r0, r1, a0, a1, z0, z1):
    n = max(6, int((a1 - a0) / 3)); o = [pol(r1, a0 + (a1 - a0) * k / n) for k in range(n + 1)]; i = [pol(r0, a1 - (a1 - a0) * k / n) for k in range(n + 1)]
    return cq.Workplane('XY', origin=(0, 0, z0)).polyline(o + i).close().extrude(z1 - z0).val()
def ringz(ro, ri, z0, z1): return cyl(2 * ro, (0, 0, z0), (0, 0, z1)).cut(cyl(2 * ri, (0, 0, z0 - 1), (0, 0, z1 + 1)))
# ---- LT tray
# 2026-12-14 K-PARKW1 (park width 765 > 671): the whole loop (fold wall, static tie, window, drum tie) is turned ROT deg CCW about J1 (frame A, left arm;
# right arm = mirror). A pure rotation about the J1 axis leaves the rod_j1u loop shape unchanged (diag/rod_j1v.py re-solves it at TS = 170 + ROT).
# ROT 102: fold wall theta 142..292 (rear -> inboard), static tie 267..273, drum tie 281/287 + q1 (link 1). Envelope (frame A, L): y <= +97 (|y_Main| <= 335),
# x <= +100 (base plate front x 399), inboard y >= -144.5 (y_Main >= 93.5; R mirror: gap 187 at y 0). ROT 0 = the 2026-12-10..13 tray (kept for comparison).
# NOT clear of the carriage deck lid (x_A -182..89, y_A < -81 / -98): covers must notch the lid under the tray; no ROT clears it (2-D scan 2026-12-14).
ROT = float(os.environ.get('LT_ROT', '102'))
TS = 170.0 + ROT                                                                          # static tie (fold wall), theta in frame A
WIN = (TS + 8.5, TS + 27.5, 130.5, W + 0.1)   # 2026-12-14 review N4: outer edge 0.1 into the fold wall inner face (r 142; +0.1 covers the 3-deg chord sagitta 0.05; was 141.3, a 0.7 floor sliver < 2 perimeters);   # 2026-12-14 behind-bar risers (cable_fast: line 19 deg, Main L x 344..362): was (TS+5, TS+25, 96, 133), that floor is filled back; 0.7 short of the fold wall inner face r 142.                                                    # ROT != 0: lead window, polar (theta0, theta1, r0, r1): beyond the tie, outside the fold travel (fold <= TS - 18).
# 2026-12-14 cable pass: widened from (TS+6..TS+24, r 97..128) so the 4 risers (cable_fast.py rise, footprint incl. the sloped part through the floor: r 99.3..129.4, theta TS+7.6..TS+22.7) clear every edge by >= 3
def wedge(r0, r1, a0, a1, z0, z1, rA=None):                                               # floor wedge under the radial wall: r0..rA at a0, r0..r1 at a1
    return cq.Workplane('XY', origin=(0, 0, z0)).polyline([pol(r0, a0), pol(rA, a0), pol(r1, a1), pol(r0, a1)]).close().extrude(z1 - z0).val()
if ROT == 0:
    LT = cyl(2 * (WN + TW_ - 0.6), (0, 0, ZF0), (0, 0, ZF1)).fuse(sector(80, W + TW_ - 0.6, 19, 204, ZF0, ZF1)).fuse(sector(80, 127.0, 198, 250, ZF0, ZF1))      # floor edges 0.6 inside the walls: no near-coincident faces (r7: invalid solid)
else:                                                                                     # no floor corner outside the radial wall (it set y +97.6 at theta 19 + ROT); old lead-path floor 198..250 dropped (window now at the tie)
    LT = cyl(2 * (WN + TW_ - 0.6), (0, 0, ZF0), (0, 0, ZF1)).fuse(sector(80, W + TW_ - 0.6, 40 + ROT, 204 + ROT, ZF0, ZF1)).fuse(wedge(80, W + TW_ - 0.6, 19 + ROT, 40.5 + ROT, ZF0, ZF1, WN + TW_))
LT = LT.fuse(sector(W, W + TW_, 40 + ROT, 190 + ROT, ZF0, ZW)).fuse(sector(WN, WN + TW_, 200 + ROT, 380 + ROT, ZF0, ZW))
a, b = pol(WN + TW_ / 2, 20 + ROT), pol(W + TW_ / 2, 40 + ROT); d_ = math.hypot(b[0] - a[0], b[1] - a[1]); u = ((b[0] - a[0]) / d_, (b[1] - a[1]) / d_); n_ = (-u[1] * TW_ / 2, u[0] * TW_ / 2)      # wall from r 90 to r 142
LT = LT.fuse(cq.Workplane('XY', origin=(0, 0, ZF1 - 0.5)).polyline([(a[0] + n_[0], a[1] + n_[1]), (b[0] + n_[0], b[1] + n_[1]), (b[0] - n_[0], b[1] - n_[1]), (a[0] - n_[0], a[1] - n_[1])]).close().extrude(ZW - ZF1 + 0.5).val())
# 2026-12-16 column inspection items 2-3 (via main): floor + rim all round, clipped to the tray envelope chords (front x <= 99.5, outboard y <= 96.5);
# closes the rear open band and the front-inner V-notch. Onshape master = armv2p/apdef.py LTFLOOR / LTRIM (same shape, vol 185522.5 L).
if os.environ.get('LT_RIM', '1') == '1':
    LTX, LTY = 99.5, 96.5
    # 2026-12-16 (user via main): every outline corner rounded, flat-flat R 30, flat-circle R 25; rim = 2.5 inward offset of that outline
    _f = cq.Face.makeFromWires(cq.Wire.makeCircle(W + TW_, V(0, 0, 0), V(0, 0, 1))).intersect(cq.Face.makeFromWires(cq.Wire.makePolygon([V(-160, -160, 0), V(LTX, -160, 0), V(LTX, LTY, 0), V(-160, LTY, 0)], close=True))).Faces()[0]
    for _x, _y, _r in ((LTX, LTY, 30.0), (-107.6, LTY, 25.0), (LTX, -104.8, 25.0)):
        _f = _f.fillet2D(_r, [min(_f.Vertices(), key=lambda v_: (v_.X - _x) ** 2 + (v_.Y - _y) ** 2)])
    _fi = cq.Face.makeFromWires(_f.outerWire().offset2D(-TW_, 'arc')[0])
    LT = LT.fuse(cq.Solid.extrudeLinear(_f.translate(V(0, 0, ZF0)), V(0, 0, ZF1 - ZF0)))
    LT = LT.fuse(cq.Solid.extrudeLinear(_f.translate(V(0, 0, ZF1 - 0.5)), V(0, 0, ZW - ZF1 + 0.5)).cut(cq.Solid.extrudeLinear(_fi.translate(V(0, 0, ZF1 - 1)), V(0, 0, ZW - ZF1 + 2))))
LT = LT.cut(box(-51, 51, -48.5, 48.5, ZF0 - 1, ZF1 + 1))                                  # hat walls (x +-50, y +-48) + 0.5
for sx, sy in itertools.product((-1, 1), (-1, 1)):
    LT = LT.cut(cyl(16, (sx * 20, sy * 63.5, ZF0 - 1), (sx * 20, sy * 63.5, ZF1 + 1)))      # M8 foot screw heads + 6 mm key
    LT = LT.fuse(box(*sorted((sx * 24, sx * 40)), *sorted((sy * 48.1, sy * 52.1)), ZF0, 42.0))
    LT = LT.fuse(cq.Workplane('YZ', origin=(sx * 24 - (0 if sx > 0 else 3), 0, 0)).polyline([(sy * 52.0, ZF1 - 0.5), (sy * 61.0, ZF1 - 0.5), (sy * 52.0, 33.0)]).close().extrude(3).val())     # gusset beside the screw head
    LT = LT.cut(cyl(3.4, (sx * 32, sy * 48, 36.0), (sx * 32, sy * 53, 36.0)))
if ROT == 0:
    LT = LT.cut(box(-97.0, -58.0, -86.0, -50.0, ZF0 - 1, ZF1 + 1).cut(cyl(2 * 94.5, (0, 0, 0), (0, 0, 60))))      # 2026-12-11: opened to x -97, y -50 so the lowest lead clears the floor edge in its R 19 bend; lead window (carriage x 210..241, |y| 152..179): AB1, AC1, AA2, USB; same for L and R (electrical window_check_aa2_usb, 2026-12-10)
else:
    LT = LT.cut(sector(WIN[2], WIN[3], WIN[0], WIN[1], ZF0 - 1, ZF1 + 1))                # 2026-12-14: window moved with the tie (Main x ~312..356, |y| ~111..151 at ROT 102): the carriage-cover lead opening moves too (covers)
for t in (TS - 5.0, TS + 1.0):                                                            # static tie: 2 slot pairs through the fold wall (165 / 171 at ROT 0)
    for z in (26.0, 49.0): x, y = pol(W + TW_ / 2, t); LT = LT.cut(box(-2, 2, -1.75, 1.75, -1, 1).rotate(V(0, 0, 0), V(0, 0, 1), t).translate(V(x, y, z)))
# 2026-12-13 covers Codex C09 (via main): the carriage deck lid (carriage x 201..263, |y| <= 157) lifted only 1.5 before the LT floor (J1 at carriage (299, +-238)).
# Nothing of LT may sit over the lid: arm frame x -98..-36, y < -81 (left arm; the right arm is the y mirror). Cut x -101..-33, y < -80 (1 mm margin, carriage |y| >= 158).
# The lead window (outside r 94.5) and every lead rise point (r 100.5..106) stay as they were; the narrow wall loses ~6 mm at theta ~242..248.
# 2026-12-14: ROT != 0 puts the fold sector over the lid on purpose (covers notch the lid); this cut would remove the fold wall there, so it is ROT 0 only.
if ROT == 0: LT = LT.cut(box(-101.0, -33.0, -200.0, -80.0, ZF0 - 1, ZW + 5))
# 2026-12-14 covers (cover-simplify, via main): M4x10 from above into the deck-guard bosses (d9, top z 21.9). Asked (-67,-108), (-3,-128), (66,-113);
# the first moved 2.8 mm to (-65,-106): at (-67,-108) the J1 loop (q1 120) passes 0.2 mm from the d8 x 3 head; moved 3.0 mm. Floor >= 5 mm from the window.
LTH = ((-23.5, -110.5), (-3.0, -128.0), (58.0, -108.0))   # 2026-12-14 review S5: hole 1 (-65,-106) sat at theta 238.5 inside the J1 fold sweep (theta ~150..254, 3.4 to USB): moved to theta 258, r 113, past the sweep (>= 18 to every lead, all q1);   # hole 3 moved from (66,-113) for the behind-bar window (0.7 floor left there) if ROT != 0 else ()
for x, y in LTH: LT = LT.cut(cyl(4.5, (x, y, ZF0 - 1), (x, y, ZF1 + 1)))
# 2026-12-16 LT lid (lt_lid.py, main / arm covers rev 10): 3 d8 bosses floor -> z 51 (rim top) with M3 self-thread pilots (d2.8 x 12), outside r 121 and clear of the loop
if os.environ.get('LT_LIDBOSS', '1') == '1' and ROT == 102:
    for r_, t_ in ((132.0, 145.0), (125.0, 262.0), (125.0, 290.0)):
        x, y = pol(r_, t_); LT = LT.fuse(cyl(8.0, (x, y, ZF1 - 0.5), (x, y, ZW))).cut(cyl(2.8, (x, y, ZW - 12.0), (x, y, ZW + 1)))
LT = LT.clean()
# ---- LD drum
LD = ringz(RD, RD - 2.5, 26.2, zb0).fuse(ringz(RD, 46.0, zb0 - 4.0, zb0))
for x, y in g['LDH']: LD = LD.fuse(cyl(10, (x, y, zb0 - 12.0), (x, y, zb0)))
LD = LD.intersect(cyl(2 * RD, (0, 0, 0), (0, 0, 100)))
for x, y in g['LDH']: LD = LD.cut(cyl(2.8, (x, y, zb0 - 11.0), (x, y, zb0 + 1)))             # M3 self-thread pilots (PETG)
for t in (179.0 + ROT, 185.0 + ROT):                                                      # moving tie (2026-12-14: turned with the tray; link-1 frame)
    for z in (28.0, 50.5): x, y = pol(RD - 1.25, t); LD = LD.cut(box(-2, 2, -1.75, 1.75, -1, 1).rotate(V(0, 0, 0), V(0, 0, 1), t).translate(V(x, y, z)))
# 2026-12-14 cable pass (ROT != 0): the 4 J1 leads leave the drum tie and wrap ~270 deg round the drum as a 2 x 2 group (r 77 / 83.4, z 56 / 62.4; cable_fast.py 'drum up').
# One 2.5 tie per station wraps the group in the r-z plane: out through the upper slot (z 63.6..66.6, opens into the hollow under the flange), over the group top (65.5),
# down its outside, under its bottom (52.9) and back in through the lower slot (z 51.3..53.3). Stations theta 10 / 70 / 130 / 190 (link 1), clear of the hang-screw bosses (r 56..61 at 4 / 176 / 219 / 321 deg).
LDT = (10.0, 70.0, 130.0, 190.0) if ROT != 0 else ()
for t in LDT:
    for z0_, z1_ in ((51.3, 53.3), (63.6, 66.6)):
        x, y = pol(71.75, t); LD = LD.cut(box(-2.25, 2.25, -1.75, 1.75, z0_, z1_).rotate(V(0, 0, 0), V(0, 0, 1), t).translate(V(x, y, 0)))
LD = LD.clean(); NEW = {'LT': (LT, 0), 'LD': (LD, 1)}; R = {}
def bb(s): b = s.BoundingBox(); return [round(v, 1) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)]
for k, (s, l) in NEW.items():
    R[k] = dict(solids=len(s.Solids()), valid=s.isValid(), bbox=bb(s), grams=round(s.Volume() * 1.27e-3, 1)); print(k, R[k], flush=True)
    for sd, b in (('L', s), ('R', s.mirror('XZ', V(0, 0, 0)))): cq.exporters.export(cq.Workplane().add(b), os.path.join(OUTL, f'{k}_{sd}.step'))
def near(a, b, pad=8):
    A, B = a.BoundingBox(), b.BoundingBox(); return max(A.xmin - B.xmax, B.xmin - A.xmax, A.ymin - B.ymax, B.ymin - A.ymax, A.zmin - B.zmax, B.zmin - A.zmax) <= pad
R['static'] = [(k, n, round(s.intersect(v[0]).Volume(), 2)) for k, (s, l) in NEW.items() for n, v in P.items() if v[2] not in ('keepout', 'spring') and near(s, v[0], 0) and s.intersect(v[0]).Volume() > 0.5]
print('static overlaps', R['static'], 'LT-LD gap', round(dist(LT, LD), 2), flush=True)
CV = {}
for f, l in (('CV_SH', 1), ('CV_UAR', 2), ('CV_FAR', 3)):
    q = os.path.join(HERE, 'out_cov', f + '.step')
    if os.path.exists(q): CV[f] = (cq.importers.importStep(q).val(), l, 'cover')
ALL = {**P, **CV}; hits = []; t0 = time.time()
def chk(q, ks):
    for n in ks:
        s, l, kind = ALL[n]
        if l == 0 or kind in ('keepout', 'spring'): continue
        m = posed_one(s, l, q)
        if near(m, LT, 3):
            d = dist(m, LT)
            if d < 3.0: hits.append((n, dict(q), round(d, 2)))
for q1 in range(-90, 156, 35): chk({1: q1}, [n for n in ALL if ALL[n][1] == 1])
for q1, q2, q3, q4 in itertools.product(range(-90, 156, 35), (-10, 0, 20, 90, 160, 186), (5, -45, -90, -135, -181.5), (-100, 0, 92)): chk({1: q1, 2: q2, 3: q3, 4: q4}, [n for n in ALL if ALL[n][1] >= 2])
R['sweep_under3'] = hits; print('sweep: pairs under 3 mm to the tray', len(hits), hits[:12], round(time.time() - t0), 's', flush=True)
R['drum'] = [(n, round(dist(v[0], LD), 2)) for n, v in ALL.items() if v[1] != 1 and v[2] not in ('keepout', 'spring') and near(v[0], LD, 3) and dist(v[0], LD) < 1.0]; print('drum under 1 mm', R['drum'])
json.dump(R, open(os.path.join(OUTL, 'loops.json'), 'w'), indent=1, default=str)
if os.environ.get('NORENDER'): sys.exit(0)                                   # 2026-12-16 late: cloud check runs without the local renderer

# ---- renders
import numpy as np
sys.path.insert(0, '/Users/yl526/Documents/ChatGPT/cad/products/cadquery-workshop')
from cqw import render as R_
sys.path.insert(0, os.path.join(HERE, '..', 'enclosure', 'arm_v1', 'arm_snap')); import render_fix  # noqa
def shot(vt, d, up, path, focus=None, scale=None):
    vtk_, ren, w = vt; cam = ren.GetActiveCamera(); cam.ParallelProjectionOn()
    cam.SetFocalPoint(0, 0, 0); cam.SetPosition(*R_._norm(d)); cam.SetViewUp(*up); ren.ResetCamera(); cam.Zoom(1.08)
    if focus is not None:
        f = np.asarray(focus, float); cam.SetFocalPoint(*f); cam.SetPosition(*(f + 2000 * R_._norm(d))); cam.SetParallelScale(scale)
    ren.ResetCameraClippingRange()
    light = vtk_.vtkLight(); light.SetLightTypeToCameraLight(); light.SetPosition(0.3, 0.6, 1); ren.RemoveAllLights(); ren.AddLight(light)
    w.Render(); f_ = vtk_.vtkWindowToImageFilter(); f_.SetInput(w); f_.ReadFrontBufferOff(); f_.Update()
    wr = vtk_.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(f_.GetOutputPort()); wr.Write(); print(f'wrote {path}')

COL = dict(bracket=(0.78, 0.81, 0.85), motor=(0.18, 0.18, 0.2), rotor=(0.35, 0.35, 0.38), bought=(0.8, 0.62, 0.35), print=(0.3, 0.3, 0.32), cover=(0.20, 0.42, 0.62), LT=(0.9, 0.45, 0.15), LD=(0.15, 0.6, 0.4), cable=(0.85, 0.1, 0.1))
def cable(q1):                                                                            # drawn only: ideal fold for the picture (3 stacked leads + USB)
    ri, ro = RD + 3.7, W - 3.7; k = ri / (ri + ro); u = TS - 18 - (155 - q1) * k; m, h = (ri + ro) / 2, (ro - ri) / 2
    p = [pol(ro, t) for t in np.linspace(TS, u, 20)] + [pol(m + h * math.cos(a), u - math.degrees(h * math.sin(a) / (m + h * math.cos(a)))) for a in np.linspace(0, math.pi, 14)[1:-1]] + [pol(ri, t) for t in np.linspace(u, TS + 15 + q1, 30)]
    return [cyl(6.2, (*a, z), (*b, z)) for z in (27.8, 34.1, 40.4, 46.7) for a, b in zip(p[:-1], p[1:])]
def item(s, c, f=0.3): Pp, T, _ = R_._tris(s, f); return (Pp, T, np.tile(c, (len(T), 1)), [])
UP = (0, 0, 1)
for q1 in (-90, 0, 155):
    it = [item(LT, COL['LT']), item(posed_one(LD, 1, {1: q1}), COL['LD'])] + [item(c, COL['cable'], 0.5) for c in cable(q1)]
    full = it + [item(posed_one(v[0], v[1], {1: q1}), COL.get(v[2], (0.6, 0.6, 0.6))) for n, v in ALL.items() if v[1] <= 2 and v[2] not in ('keepout', 'spring')]
    bare = it + [item(P['B0'][0], COL['bracket']), item(P['J1'][0], COL['motor'])]
    shot(R_._vtk_scene(bare, (1400, 1000)), (0.001, 0.001, 1), (0, 1, 0), os.path.join(OUTL, f'loop_top_q{q1}.png'))
    vt = R_._vtk_scene(full, (1400, 1000)); shot(vt, (-1, 0.8, 0.6), UP, os.path.join(OUTL, f'loop_iso_q{q1}.png'))
    if q1 == 0: shot(vt, (-0.3, -1, 0.25), UP, os.path.join(OUTL, 'loop_side_q0.png'))
print('LOOPS_DONE')
