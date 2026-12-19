"""Fabricated parts of the lift module, rev 2 (two uprights). 5052 sheet, laser cut + bent, plus one printed switch mount.
Each part = flat plates + quarter-ring bends (SendCutSend inside radius) + holes. Each function returns (solid, DFM metadata):
  bends: [(name, thickness, flange length)], holes: [(label, d, hole EDGE -> bend centreline)], taps: [(label, M, thickness)]"""
import functools
import os
import math

import cadquery as cq

import params_lift as P
from lib import V, box, cyl, poly_prism, bend, fuse, cut_holes, comp, bend_allowance, round_internal, cable
import bought as B


def _edge_to_cl(dist_centre_to_flat_end, d, t, steel=False):
    return dist_centre_to_flat_end - d / 2 + bend_allowance(t, steel) / 2


# ------------------------------------------------------------------ BK12 support plate (flat, .375")
@functools.lru_cache(None)
def support_plate():
    x0, x1, xe, tg, ear = P.SUP_X0, P.SUP_X1, P.SUP_EAR_X1, P.SUP_TONGUE, P.SUP_EAR
    out = [(x0, -ear), (xe, -ear), (xe, -tg), (x1, -tg), (x1, tg), (xe, tg), (xe, P.SUP_EAR_TOP), (x0, P.SUP_EAR_TOP)]
    y0 = P.SUP_SIDE * P.Y_SUPF                       # rev 5.2: 1.0 off the upright face (shim rings)
    s = poly_prism([(x, z + P.Z_SUP_BK) for x, z in out], 'XZ', y0, -P.SUP_SIDE * P.T_SUP)
    if P.BK_STOP:                                     # F23 positive stop: a leg down to the base plate (the upright end stands on the same plate)
        ya, yb = sorted((y0, y0 - P.SUP_SIDE * P.T_SUP))
        s = s.fuse(box(P.SUP_LEG_X[0], P.SUP_LEG_X[1], ya, yb, P.PLATE_TOP_Z, P.Z_SUP_BK - P.SUP_EAR + 1.0)).clean()
    holes = [((xs, y0, P.Z_SUP_BK + dz), 'Y', P.CLR[8]) for xs in P.SIDE_SLOT_X for dz in P.SUP_TNUT_ZS]
    holes += [((P.SCREW_X + sx * 23.0, y0, P.Z_SUP_BK + sz * P.SUP_TAP_DZ), 'Y', P.PRETAP[6]) for sx in (-1, 1) for sz in (-1, 1)]     # rev 5.2: SCS-tapped M6 (the one M6 exception)
    return cut_holes(s, holes), dict(bends=[], holes=[], taps=[('BK12 base M6', 6, P.T_SUP)] * 4, t=P.T_SUP)


@functools.lru_cache(None)
def support_shim():
    """rev 5.2g: laser-cut 5052 .250 shim (rev 5.2p; was .100), full contact between the -Y upright's inner face and the BK12 support plate (face region only)."""
    sh = P.SUP_SHIM; y0 = P.SUP_SIDE * P.Y_IN; x0, x1 = sh['x']
    out = [(x0, -P.SUP_EAR), (x1, -P.SUP_EAR), (x1, P.SUP_EAR_TOP), (x0, P.SUP_EAR_TOP)]
    s = poly_prism([(x, z + P.Z_SUP_BK) for x, z in out], 'XZ', y0, -P.SUP_SIDE * sh['t'])
    holes = [((xs, y0, P.Z_SUP_BK + dz), 'Y', P.CLR[8]) for xs in P.SIDE_SLOT_X for dz in P.SUP_TNUT_ZS]
    return cut_holes(s, holes), dict(bends=[], holes=[], taps=[], t=sh['t'])


# ------------------------------------------------------------------ motor bracket = bottom tie
def motor_flange_outline():
    """Motor flange in plan. rev 5: + a tab toward +Y carrying the printed ToF boom (2 x M4 SCS-tapped)."""
    ri = P.SHEET[P.MB_T]['ri']
    xa = P.XB + ri
    y0, y1 = P.MB_FLANGE_Y
    b = P.TOF_BOOM; ty1 = b['tab_y'][1]; tx0, tx1 = P.XB + 22.0, P.MB_FLANGE_X1
    tab = [(tx1, ty1), (tx0, ty1), (tx0, y1), (xa, y1)] if P.TOF else [(tx1, y1), (xa, y1)]     # rev 5.1c: no ToF boom tab
    if P.BK_STOP and P.SUP_SIDE < 0:                  # F23: notch for the BK12 support plate's leg that runs down past the flange to the base plate
        xn = P.SUP_LEG_X[1] + 2.5; yn = P.SUP_SIDE * (P.Y_SUPF - P.T_SUP) + 2.5   # rev 5.3c (D42): 2.5 clear of the leg (was 1.5 / 1.0: 0.5 measured at the rounded corner)
        return [(xa, yn), (xn, yn), (xn, y0), (P.MB_FLANGE_X1, y0)] + tab
    return [(xa, y0), (P.MB_FLANGE_X1, y0)] + tab


@functools.lru_cache(None)
def motor_bracket():
    t, ri = P.MB_T, P.SHEET[P.MB_T]['ri']
    zf = P.Z_MOTOR_FACE
    wy0, wy1 = sorted(P.MB_WEB_Y)
    web = box(P.XB - t, P.XB, wy0, wy1, zf + t + ri, P.MB_WEB_TOP)
    fl = poly_prism(motor_flange_outline(), 'XY', zf, t)
    y0, y1 = P.MB_FLANGE_Y
    yb0 = min(y for x, y in motor_flange_outline() if abs(x - (P.XB + ri)) < 1e-6)     # bend starts where the flange does (notched for the backing strip)
    bd = bend((P.XB + ri, yb0, zf + t + ri), (0, 1, 0), (-1, 0, 0), (0, 0, -1), ri, t, y1 - yb0)
    s = fuse(web, bd, fl)
    if yb0 > wy0 + 1.0:                                   # bend relief where the bend stops short of the web's end (notch for the BK12 plate's leg)
        s = s.cut(box(P.XB - t - 1, P.XB - t + t + 0.0, yb0 - max(P.RELIEF_W, t), yb0, zf + t + ri - 0.01, zf + t + ri + 8.0))   # 5.3b: 8 deep so the corner pass fits r 3 (3 deep gave r 1.5 < 0.5 t)   # rev 5.3b (SCS quoted CNC only: the old relief cut 0.01 into the bend ring = an 18 mm2 BSPLINE face): relief = web only, t wide, ends exactly at the bend end
    meta = dict(bends=[('motor flange', t, P.MB_FLANGE_X1 - P.XB + t)], holes=[], taps=[], t=t)
    holes = [((P.SCREW_X, P.SCREW_Y, zf), 'Z', P.MOT_PILOT_D + 0.5)]
    for x, y in B.motor_holes():
        holes.append(((x, y, zf), 'Z', P.PRETAP[P.MOT_SCREW]))                 # rev 5.1c: SCS-tapped M4 (was d4.5 + nyloc)
        meta['holes'].append((f'motor M{P.MOT_SCREW} tapped ({x:.0f},{y:.1f})', P.PRETAP[P.MOT_SCREW], _edge_to_cl(x - (P.XB + ri), P.PRETAP[P.MOT_SCREW], t)))
        meta['taps'].append((f'motor M{P.MOT_SCREW}', P.MOT_SCREW, t))
    for x, y in (tof_boom_screws() if P.TOF else []):    # rev 5: ToF boom (removed rev 5.1c)
        holes.append(((x, y, zf), 'Z', P.CLR[4]))
        meta['holes'].append((f'ToF boom M4 ({x:.0f},{y:.1f})', P.CLR[4], _edge_to_cl(x - (P.XB + ri), P.CLR[4], t)))
    for z in P.MB_TNUT_Z:
        holes.append(((P.XB, P.SUP_SIDE * P.UPRIGHT_Y, z), 'X', P.CLR[8], 'Y', 4.0))      # rev 5.2q: M8 (T-nut rule); d9.0 x 13.0 slot in Y kept = motor-to-screw alignment (T-slot gives Z only)
        meta['holes'].append((f'T-nut slot z{z:.0f}', P.CLR[8], 99.0))
    return cut_holes(s, holes), meta


# ------------------------------------------------------------------ foot: large side bracket (one per upright, mirrored pair)
def foot_bolts(side):
    y = side * (P.UPRIGHT_Y + P.UPR_DY / 2 + P.T_FB + P.FB_BOLT_DY)
    return [(x, y) for x in P.FB_BOLT_X]


def foot_dowels():
    """One d8 pin per bracket (x = -120): round hole on the -Y bracket, slot along Y on the +Y bracket -> x, y and yaw over a 419 mm baseline."""
    return [(x, sy * (P.UPRIGHT_Y + P.UPR_DY / 2 + P.T_FB + P.FB_BOLT_DY)) for sy in (-1, 1) for x in P.FB_DOWEL_X]


def foot_tnut_pts(side):
    """(x, dz) of the M6 T-nut screws of one side bracket; the cross-bolt column keeps one."""
    xc = P.FB_XBOLT_X[side]
    return [(xs, dz) for xs in P.SIDE_SLOT_X for dz in (P.FB_XCOL_TNUT_Z if (xs == xc and P.FB_XCOL_TNUT_Z is not None) else P.FB_TNUT_Z)]


def foot_bracket(side):
    """Vertical leg on the upright's OUTER side face (5 M6 T-nuts + 2 M8 cross-bolts), horizontal leg outward on the base plate
    (3 x M8 from above, under a steel clamp bar). The leg is a gusset: full height over the upright, tapering at both ends."""
    t, ri = P.T_FB, (P.SHEET_ST if P.FB_RHO == P.RHO_ST else P.SHEET)[P.T_FB]['ri']     # rev 4b: SCS mild-steel radius (3.81) for the steel bracket
    st = P.FB_RHO == P.RHO_ST
    z0 = P.PLATE_TOP_Z
    yf = side * (P.UPRIGHT_Y + P.UPR_DY / 2)                     # upright outer face
    kx, kz = P.FB_KNEE
    pts = [(P.FB_X0, z0 + t + ri), (P.FB_X1, z0 + t + ri), (P.FB_X1, z0 + P.FB_H_TIP), (P.XF + kx, z0 + kz), (P.XF + 1.0, z0 + P.FB_H), (P.XB - 1.0, z0 + P.FB_H), (P.XB - kx, z0 + kz), (P.FB_X0, z0 + P.FB_H_FRONT)]     # symmetric fore-aft (one part)
    pts = [q for i, q in enumerate(pts) if i == 0 or abs(q[0] - pts[i - 1][0]) + abs(q[1] - pts[i - 1][1]) > 1e-6]
    leg = poly_prism(pts,
                     'XZ', min(yf, yf + side * t), t)
    ya, yb = sorted((yf + side * (t + ri), yf + side * (t + P.FB_LEG_W)))
    fl = box(P.FB_X0, P.FB_X1, ya, yb, z0, z0 + t)
    bd = bend((P.FB_X0, yf + side * (t + ri), z0 + t + ri), (1, 0, 0), (0, -side, 0), (0, 0, -1), ri, t, P.FB_X1 - P.FB_X0)
    s = fuse(leg, bd, fl)
    meta = dict(bends=[('horizontal leg', t, P.FB_LEG_W + t)], holes=[], taps=[], t=t, steel=st)
    holes = []
    for x, y in foot_bolts(side):
        holes.append(((x, y, z0), 'Z', P.CLR[8]))
        meta['holes'].append((f'plate M8 x{x:.0f}', P.CLR[8], _edge_to_cl(P.FB_BOLT_DY - ri, P.CLR[8], t, st)))
    for x, y in foot_dowels():
        if y * side > 0:
            holes.append(((x, y, z0), 'Z', P.FB_DOWEL_HOLE) if side == P.SUP_SIDE else ((x, y, z0), 'Z', P.FB_DOWEL_HOLE, 'Y', 3.0))
    for xs, dz in foot_tnut_pts(side):
        holes.append(((xs, yf, z0 + dz), 'Y', P.CLR[8], 'Z', P.FB_SLOT))
        meta['holes'].append((f'T-nut slot x{xs:.0f} z+{dz:.0f}', P.CLR[8], _edge_to_cl(dz - P.FB_SLOT / 2 - (t + ri), P.CLR[8], t, st)))
    for dz in P.FB_XBOLT_Z:                                        # cut d6 pilot, match-drill d8.2 through the upright after the bench setting
        holes.append(((P.FB_XBOLT_X[side], yf, z0 + dz), 'Y', 8.2))
        meta['holes'].append((f'cross-bolt z+{dz:.0f}', 8.2, _edge_to_cl(dz - (t + ri), 8.2, t)))
    return cut_holes(s, holes), meta


def foot_inner(side):
    """rev 5.2m: nested A36 .250 inner angle in the side bracket's outside corner (same part both sides, mirrored placement)."""
    c = P.FB_INNER; t = c.get('t', P.T_FB); ri = P.SHEET_ST[t]['ri']          # rev 5.3b: own gauge (.187)
    z0 = P.PLATE_TOP_Z + P.T_FB; yv = side * (P.UPRIGHT_Y + P.UPR_DY / 2 + P.T_FB)          # on the bracket's vertical-leg outer face / horizontal-leg top (bracket gauge)
    leg = box(P.FB_X0, P.FB_X1, *sorted((yv, yv + side * t)), z0 + t + ri, z0 + c['h'])
    ya, yb = sorted((yv + side * (t + ri), yv + side * (P.FB_LEG_W - 1.0)))
    fl = box(P.FB_X0, P.FB_X1, ya, yb, z0, z0 + t)
    bd = bend((P.FB_X0, yv + side * (t + ri), z0 + t + ri), (1, 0, 0), (0, -side, 0), (0, 0, -1), ri, t, P.FB_X1 - P.FB_X0)
    s = fuse(leg, bd, fl)
    holes = [((x, y, z0), 'Z', P.CLR[8]) for x, y in foot_bolts(side)]
    holes += [((xs, yv, P.PLATE_TOP_Z + dz), 'Y', P.CLR[8], 'Z', P.FB_SLOT) for xs, dz in foot_tnut_pts(side) if dz in c['rows']]
    meta = dict(bends=[('horizontal leg', t, P.FB_LEG_W - 1.0)], holes=[], taps=[], t=t, steel=True)
    return cut_holes(s, holes), meta


def clamp_bar(side):
    """Flat mild-steel bar on the horizontal leg under the three M8s: clamps the leg right up to the bend. Same part both sides (flipped)."""
    t, ri = P.T_FB, P.SHEET[P.T_FB]['ri']
    yf = side * (P.UPRIGHT_Y + P.UPR_DY / 2)
    ya, yb = sorted((yf + side * (t + ri + P.BAR_IN), yf + side * (t + ri + P.BAR_IN + P.CLAMP_W)))
    z0 = P.PLATE_TOP_Z + t
    s = box(P.FB_X0, P.FB_X1, ya, yb, z0, z0 + P.T_BAR)
    holes = [((x, y, z0), 'Z', P.CLR[8]) for x, y in foot_bolts(side)]
    holes += [((x, y, z0), 'Z', P.CLR[8], 'Y', 3.0) for x, y in foot_dowels() if y * side > 0]
    return cut_holes(s, holes)


def backing_strip(side):
    """Steel strip under the two cross-bolt lock nuts on the upright's inner face."""
    yi = side * (P.UPRIGHT_Y - P.UPR_DY / 2)
    ya, yb = sorted((yi, yi - side * P.T_BACK))
    x = P.FB_XBOLT_X[side]; z0 = P.PLATE_TOP_Z
    ztop = (P.Z_SUP_BK - P.SUP_EAR) if (P.BK_STOP and side == P.SUP_SIDE) else z0 + P.FB_XBOLT_Z[1] + 14.0   # F23: -Y strip runs up under the BK12 plate = positive stop
    s = box(x - 11.0, x + 11.0, ya, yb, z0 + P.FB_XBOLT_Z[0] - 14.0, ztop)
    return cut_holes(s, [((x, ya, z0 + dz), 'Y', P.CLR[8]) for dz in P.FB_XBOLT_Z])


def end_angle_bolt(side, front):
    sx = 1 if front else -1
    xface = P.XF if front else P.XB
    return (xface + sx * (P.EA_T + P.EA_BOLT), side * P.UPRIGHT_Y)


def end_angle(side, front):
    """Mild-steel angle on the upright's FRONT or BACK face (3 M6 T-nuts in that face's slot), foot away from the upright on the plate, 1 x M8 from above.
    Identical part in all four places."""
    t, ri = P.EA_T, P.EA_RI
    H, rows = (P.EA_H, P.EA_TNUT_Z) if front else (P.EA_H_REAR, P.EA_TNUT_Z_REAR)
    sx = 1 if front else -1
    xface = P.XF if front else P.XB
    z0 = P.PLATE_TOP_Z; yc = side * P.UPRIGHT_Y
    y0, y1 = sorted((yc + side * P.EA_W / 2, yc - side * (P.EA_W / 2 + getattr(P, 'EA_W_IN', {}).get('front' if front else 'rear', 0.0))))   # rev 5.2m: rear grown inboard
    W = y1 - y0
    xa, xb_ = sorted((xface, xface + sx * t))
    leg = box(xa, xb_, y0, y1, z0 + t + ri, z0 + H)
    xa, xb_ = sorted((xface + sx * (t + ri), xface + sx * P.EA_FOOT))
    foot = box(xa, xb_, y0, y1, z0, z0 + t)
    bd = bend((xface + sx * (t + ri), y0, z0 + t + ri), (0, 1, 0), (-sx, 0, 0), (0, 0, -1), ri, t, W)
    s = fuse(leg, bd, foot)
    bx, by = end_angle_bolt(side, front)
    holes = [((bx, by, z0), 'Z', P.CLR[8])] + [((xface, yc, z0 + dz), 'X', P.CLR[8], 'Z', P.EA_SLOT) for dz in rows]
    holes += [((xface, yc, z0 + P.EA_HOOK_DZ), 'X', P.PRETAP[5])]      # rev 5.1d (enclosure): lower-blind hook point, SCS-tapped M5 (steel .250: 1.27 D); same part x 4
    meta = dict(bends=[('foot', t, P.EA_FOOT), ('leg', t, H)], holes=[('plate M8', P.CLR[8], _edge_to_cl(P.EA_BOLT - ri, P.CLR[8], t, True))] +
                [(f'T-nut slot z+{dz:.0f}', P.CLR[8], _edge_to_cl(dz - P.EA_SLOT / 2 - (t + ri), P.CLR[8], t, True)) for dz in rows], taps=[('hook M5', 5, t)], t=t, steel=True)
    return cut_holes(s, holes), meta


def rear_bar(side):
    """Small steel clamp bar on the rear angle's foot under its M8."""
    bx, by = end_angle_bolt(side, False)
    z0 = P.PLATE_TOP_Z + P.EA_T
    x1 = P.XB - (P.EA_T + P.EA_RI + P.BAR_IN)
    s = box(P.XB - P.EA_FOOT, x1, by - P.EA_W / 2, by + P.EA_W / 2, z0, z0 + P.T_BAR)
    return cut_holes(s, [((bx, by, z0), 'Z', P.CLR[8])])


def link_plate(side):
    """Flat steel link on top of the front angle's foot and the base's stiffener-angle foot (both 4.75 steel on the plate): under the front angle's M8
    and the stiffener angle's first screw. Clamp bar for the front angle + the tie-in to the base angle."""
    bx, by = end_angle_bolt(side, True)
    lx, ly = P.LINK_BASE[0], side * P.LINK_BASE[1]
    z0 = P.PLATE_TOP_Z + P.EA_T
    x0 = P.XF + P.EA_T + P.EA_RI + P.BAR_IN
    hw = 11.0
    import math
    dx, dy = lx - bx, ly - by; n = math.hypot(dx, dy); ux, uy = dx / n, dy / n; px, py = -uy, ux
    pts = [(x0, by - side * P.EA_W / 2), (x0, by + side * P.EA_W / 2), (bx + 8.0, by + side * P.EA_W / 2),
           (lx + ux * 14 + px * hw * side, ly + uy * 14 + py * hw * side), (lx + ux * 14 - px * hw * side, ly + uy * 14 - py * hw * side), (bx + 8.0, by - side * P.EA_W / 2)]
    s = poly_prism(pts if side > 0 else pts[::-1], 'XY', z0, P.T_BAR)
    return cut_holes(s, [((bx, by, z0), 'Z', P.CLR[8]), ((lx, ly, z0), 'Z', P.CLR[8])])


# ------------------------------------------------------------------ top cap plate (flat): ties the uprights, carries BF12
def cap_flange_screws():
    """(x, side, z) of the 4 M6 that clamp the cap's side flanges to the uprights' outer-face slots."""
    return [(x, sy, P.CAP_Z0 - P.CAP_SCREW_DZ) for sy in (-1, 1) for x in P.SIDE_SLOT_X]


def topcam_screws():
    """(x, y) of the M4 through holes in the cap for BOTH camera brackets (overhead + rear)."""
    return [xy for w in P.CAMS for xy in cam_bolts(w)]


@functools.lru_cache(None)
def cap_plate():
    """rev 5 (user: no end-tapped extrusion): top plate + two flanges bent DOWN over the uprights' outer faces, 2 x M6 each into T-nuts in the side slots.
    The plate carries BF12 underneath (4 x M4 through + nyloc), the e-stop on a rear tongue (y 0) and the camera mount between the uprights (y 0)."""
    t, ri = P.T_CAP, P.SHEET[P.T_CAP]['ri']; z0 = P.CAP_Z0
    yo = P.UPRIGHT_Y + P.UPR_DY / 2; yt = yo - ri                       # flange inner face / top flat end
    bx = [x for x, y in B.bf_face_holes()]; by = [y for x, y in B.bf_face_holes()]
    e = P.ESTOP_TOP
    top = box(P.XB, P.XF, -yt, yt, z0, z0 + t)
    nose = box(P.XF - 1.0, max(bx) + 7.5, min(by) - 9.0, max(by) + 9.0, z0, z0 + t)
    solids = [top, nose]
    ts_ = getattr(P, 'TOP_STOP', None)
    if ts_:                                                              # rev 5.2x: nose extension that carries the top stop block (flat, no bend)
        solids.append(box(ts_['nose'][0], ts_['nose'][1], max(by) + 9.0 - 1.0, ts_['nose'][2], z0, z0 + t))
    if e:                                                                # rev 5.1b: top e-stop + tongue removed (ESTOP_TOP None)
        solids.append(box(P.XB - e['tongue'][0], P.XB + 1.0, -e['tongue'][1], e['tongue'][1], z0, z0 + t))
    for sy in (-1, 1):
        ya, yb = sorted((sy * yo, sy * (yo + t)))
        solids.append(box(P.XB, P.XF, ya, yb, z0 - P.CAP_FLANGE, z0 - ri))
        solids.append(bend((P.XB, sy * yt, z0 - ri), (1, 0, 0), (0, sy, 0), (0, 0, 1), ri, t, P.XF - P.XB))
    s = fuse(*solids)
    holes = [((x, sy * yo, z), 'Y', P.CLR[8]) for x, sy, z in cap_flange_screws()]      # rev 5.2g (user): round d9.0, no slot (the T-nut slides in z: a z slot did nothing)
    holes += [((P.XB + e['dx'], 0.0, z0), 'Z', e['hole_d'])] if e else []
    holes += [((x, y, z0), 'Z', P.PRETAP[4]) for x, y in B.bf_face_holes()]      # rev 5.3a: SCS-tapped M4 (was PEM CLS-M4-2, hole 5.4)      # rev 5.1d (DFA): PEM CLS-M4-2 press-in nuts (BF12 screws from below)
    holes += [((x, y, z0), 'Z', P.PRETAP[4]) for x, y in topcam_screws()]        # rev 5.3a: SCS-tapped M4 (was PEM)        # rev 5.1d (DFA): PEM CLS-M4-2 (camera screws from above)
    if ts_:
        holes += [((x, y, z0), 'Z', P.CLR[3]) for x, y in ts_['screws']]                # rev 5.2x: top stop M3x35 from above
    dt_ = getattr(P, 'DW_TOP', None)
    if dt_ and getattr(P, 'DRAW_WIRE', None):
        holes += [((x, y, z0), 'Z', P.PRETAP[4]) for x, y in dt_['foot']['pem']]  # rev 5.3a: SCS-tapped M4 (was PEM)  # rev 5.2x: draw-wire bracket foot PEM CLS-M4-2
        holes += [((P.DRAW_WIRE['xc'], P.DRAW_WIRE['yc'], z0), 'Z', dt_['hole'])]       # rev 5.2x: draw-wire guide pass-through d11 (no screw)
    meta = dict(bends=[('side flange (x2)', t, P.CAP_FLANGE + t)], holes=[('flange M8 d8.5', P.CLR[8], _edge_to_cl(P.CAP_SCREW_DZ - ri, P.CLR[8], t))], taps=[], t=t)
    n_tap = len(B.bf_face_holes()) + len(topcam_screws()) + (len(dt_['foot']['pem']) if dt_ and getattr(P, 'DRAW_WIRE', None) else 0)
    meta['taps'] += [('cap M4 (BF12 / camera strip / draw-wire foot)', 4, t)] * n_tap        # rev 5.3a: vendor taps instead of the PEM nuts
    return cut_holes(s, holes), meta


# ------------------------------------------------------------------ carriage plate (carriage coordinates: dz from the crossbar TOP)
def carriage_outline():
    c = P; st = 5.0                                   # web side edge steps 5 mm inboard above the flange bend (bend ends at a free edge: no tear)
    ns = getattr(c, 'NOTCH_STEP', None)
    step = [(c.NOTCH_Y0, c.NOTCH_Z + ns['dz']), (ns['y'], c.NOTCH_Z + ns['dz']), (ns['y'], c.NOTCH_Z)] if ns else [(c.NOTCH_Y0, c.NOTCH_Z)]   # rev 5.3c: step over the BK12 support plate
    hb = getattr(c, 'NOTCH_BK_HEAD', None)                     # rev 5.3d: relief over the BK12 counterbore head (D42)
    if hb:
        step += [(hb['y'][0], c.NOTCH_Z), (hb['y'][0], c.NOTCH_Z + hb['dz']), (hb['y'][1], c.NOTCH_Z + hb['dz']), (hb['y'][1], c.NOTCH_Z)]
    return [(-c.YW, c.WEB_BOT), (c.NOTCH_Y0, c.WEB_BOT)] + step + [(c.NOTCH_Y1, c.NOTCH_Z), (c.NOTCH_Y1, c.WEB_BOT),
            (c.YW, c.WEB_BOT), (c.YW, c.HORN_TOP), (c.YW - st, c.HORN_TOP), (c.YW - st, c.WEB_TOP)] + _bf_notch() + [(-c.YW + st, c.WEB_TOP), (-c.YW + st, c.HORN_TOP), (-c.YW, c.HORN_TOP)]


def _bf_notch():
    """Relief in the top edge over the BF12 screw heads (heads hang 5 mm below BF12)."""
    ys = sorted({y for x, y in B.bf_face_holes()}); d, m = P.BF_NOTCH
    return [(ys[-1] + m, P.WEB_TOP), (ys[-1] + m, P.WEB_TOP - d), (ys[0] - m, P.WEB_TOP - d), (ys[0] - m, P.WEB_TOP)]


def chain_tab_holes():
    """(x, dz) of the M5 taps (SCS) in the +Y gusset tail for the mobile terminal of the T2525 chain: 2 floor holes, A = 14 across the width, B = 11.5 below its top end."""
    z = P.CHAIN_MOV_DZ + P.CHAIN_TERM_L - P.CHAIN_END_B
    return [(x, z) for x in B.terminal_holes_x()]


def seat_x():
    """(x0, x1) of the seat tab / seat plate: ext_r behind the bar's rear face to ext_f ahead of its front face."""
    return P.BAR_X0 - P.SEAT['ext_r'], P.BAR_X0 + P.BAR_W + P.SEAT['ext_f']


def seat_m8_xy():
    """Seat tab -> seat plate M8 (from above, plate SCS-tapped): one near each plate end, per side."""
    x0, x1 = seat_x(); y = P.SEAT_TAN_Y + P.SEAT['m8_y']
    return [(x, sy * y) for sy in (-1, 1) for x in (x0 + P.SEAT['m8_in'], x1 - P.SEAT['m8_in'])]


def pan_screws():
    """(x, side, dz): target pan flange -> gusset, 2 x M4 + nyloc per side."""
    c = P.TOF_PAN
    return [(x, sy, P.GUSSET['seat_bot'] + c['screw_dz']) for sy in (-1, 1) for x in c['screw_x']]


def gusset_pts():
    """rev 5: key points of the gusset plate in (x, dz): rear edge xa (on the carriage flange), root bottom A (flange front end), seat bottom B, under-bar front F."""
    ri = P.SHEET[P.T_CARR]['ri']; G = P.GUSSET
    xa = P.PLATE_FRONT_X + ri
    A = (G['root_x1'], P.WEB_BOT); Bp = (P.BAR_X0 - G['seat_x0'], G['seat_bot'])
    return dict(xa=xa, A=A, B=Bp, F=(P.FL_X1, G['seat_bot']))


def _knee(A, Bp, Fp, r, n=8):
    """round the re-entrant knee at Bp between segments A-Bp and Bp-Fp with radius r: list of points replacing Bp"""
    import numpy as np
    a, b, f = np.array(A, float), np.array(Bp, float), np.array(Fp, float)
    u1 = (a - b) / np.linalg.norm(a - b); u2 = (f - b) / np.linalg.norm(f - b)
    half = math.acos(float(np.clip(u1 @ u2, -1, 1))) / 2
    d = r / math.tan(half); bis = (u1 + u2) / np.linalg.norm(u1 + u2); c = b + bis * (r / math.sin(half))
    p1, p2 = b + u1 * d, b + u2 * d
    a1, a2 = math.atan2(*(p1 - c)[::-1]), math.atan2(*(p2 - c)[::-1])
    da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
    return [tuple(c + r * np.array([math.cos(a1 + da * i / n), math.sin(a1 + da * i / n)])) for i in range(n + 1)]


def flange_outline():
    """GUSSET plate outline in (x, dz) (name kept): full height over the carriage flange, free bottom edge rising to the seat (knee rounded), low seat
    zone (top at the seat-tab bend tangent) from ext_r behind the bar to the front end, a bend-relief slot behind the tab, top edge at HORN_TOP, and
    the rearward TAIL past the upright's outer face."""
    t, ri = P.GUS_T, P.SHEET[P.GUS_T]['ri']
    g = gusset_pts(); xa = g['xa']; x0, x1 = seat_x(); tl = P.GUS_TAIL
    zt = P.SEAT_Z - t - ri                      # flat top of the gusset under the seat-tab bend
    if P.CARR_PROFILE:
        p1 = (P.CARR_PROFILE[0][0], P.WEB_BOT); p2 = P.CARR_PROFILE[1]
        return [(xa, P.WEB_BOT), p1, p2] + _knee(p2, g['B'], g['F'], P.GUSSET['knee_r'])
    return [(xa, P.WEB_BOT), g['A']] + _knee(g['A'], g['B'], g['F'], P.GUSSET['knee_r']) + [(g['F'][0] - P.GUS_CHAMFER, g['F'][1]), (g['F'][0], g['F'][1] + P.GUS_CHAMFER), (x1, zt), (x0, zt), (x0, zt - P.GUS_RELIEF_D), (x0 - P.GUS_RELIEF_W, zt - P.GUS_RELIEF_D), (x0 - P.GUS_RELIEF_W - P.GUS_RAMP, P.HORN_TOP), (xa, P.HORN_TOP),   # rev 5.2k: ramp, not a step, behind the tab (FEA lift_parts4 hot spot at the tab start)
            (xa, tl['dz'][1]), (tl['x0'], tl['dz'][1]), (tl['x0'], tl['dz'][0]), (xa, tl['dz'][0])]


gusset_outline = flange_outline


def _offset_convex(poly, d):
    """inward offset of a convex CCW polygon by d (intersection of the shifted edge lines)"""
    import numpy as np
    n = len(poly); L = []
    for i in range(n):
        a, b = np.array(poly[i], float), np.array(poly[(i + 1) % n], float); e = (b - a) / np.linalg.norm(b - a); nn = np.array([-e[1], e[0]])
        L.append((a + d * nn, e))
    out = []
    for i in range(n):
        (p1, e1), (p2, e2) = L[i - 1], L[i]
        A_ = np.array([e1, -e2]).T; s_ = np.linalg.solve(A_, p2 - p1); out.append(tuple(p1 + s_[0] * e1))
    return out


def gusset_window():
    """(cost pass: the gusset has NO lightening window any more; kept as an empty list for old readers)"""
    return []


def carriage_plate0():
    """rev 5: web on the four blocks + two short forward side flanges (SCS U-channel rule: base >= 2 x flange). The gussets are separate plates
    bolted to the flanges (a 330 mm deep U cannot be formed)."""
    t, ri = P.T_CARR, P.SHEET[P.T_CARR]['ri']
    xb, xf = P.PLATE_BACK_X, P.PLATE_FRONT_X
    solids = [poly_prism(carriage_outline(), 'YZ', xb, t)]
    for sy in (-1, 1):
        y_out = sy * P.YF_OUT; y_in = sy * (P.YF_OUT - t)
        fl = box(xf + ri, P.CARR_FL_X1, min(y_out, y_in), max(y_out, y_in), P.WEB_BOT, P.HORN_TOP)
        if P.CARR_PROFILE:
          (x1_, _), (x2_, z2_) = P.CARR_PROFILE; zz = lambda x: P.WEB_BOT + (x - x1_) * (z2_ - P.WEB_BOT) / (x2_ - x1_)
          fl = fl.cut(poly_prism([(x1_, P.WEB_BOT - 1.0), (P.CARR_FL_X1 + 1.0, P.WEB_BOT - 1.0), (P.CARR_FL_X1 + 1.0, zz(P.CARR_FL_X1 + 1.0))], 'XZ', min(y_out, y_in) - 1.0, P.T_CARR + 2.0))   # rev 5.2c re-profile
        solids.append(fl)
        solids.append(bend((xf + ri, sy * P.YW, P.WEB_BOT), (0, 0, 1), (-1, 0, 0), (0, sy, 0), ri, t, P.HORN_TOP - P.WEB_BOT))
    s = fuse(*solids)
    meta = dict(bends=[('side flange (x2)', t, P.CARR_FLANGE)], holes=[], taps=[], t=t,
                u_channel=dict(base=2 * P.YF_OUT, flange=P.CARR_FLANGE, ok=2 * P.YF_OUT >= 2 * P.CARR_FLANGE))
    holes = []
    for side in (-1, 1):
        for bz in P.BLOCK_Z:
            for sy in (-1, 1):
                for sz in (-1, 1):
                    y, z = side * P.UPRIGHT_Y + sy * P.BLOCK_HOLE_DY / 2, bz + sz * P.BLOCK_HOLE_DZ / 2
                    slave = side != P.MASTER_SIDE                # F03: slave-rail blocks float laterally on slots, tightened after a full stroke
                    holes.append(((xb, y, z), 'X', P.CLR_V[5], 'Y', P.SLAVE_SLOT) if slave else ((xb, y, z), 'X', P.CLR_V[5]))     # rev 5.2: HGH20CA M5 vendor pattern: 5.4
                    d_side = P.YW - abs(y) - (P.SLAVE_SLOT / 2 if slave else 0.0)
                    meta['holes'].append((f'block M5 ({y:.0f},{z:.0f})', P.CLR_V[5], _edge_to_cl(d_side, P.CLR_V[5], t)))
    for y, z in B.housing_holes():
        holes.append(((xb, y, z), 'X', P.CLR_V[5], 'Y', P.HSG_SLOT))   # vendor pattern (DSG16H): 5.4
    if getattr(P, 'CARR_PEM_M5', None):                                # rev 5.2 (column_v2): 2 x PEM CLS-M5-2 for the lower blind hem bar
        holes += [((xb, y, P.WEB_BOT + P.CARR_PEM_M5['dz_above_web_bot']), 'X', P.CARR_PEM_M5['hole']) for y in P.CARR_PEM_M5['y']]
    if getattr(P, 'DRAW_WIRE', None):                                  # rev 5.1c: 2 x M4 clearance for the draw-wire clamp (tapped in the clamp)
        c = P.DRAW_WIRE['clamp']
        holes += [((xb, c.get('hole_y', sum(c['y']) / 2), z), 'X', P.CLR[4]) for z in c['holes_dz']]
    holes += [((x, P.YF_OUT - P.T_CARR / 2, dz), 'Y', P.TIE_HOLE_D) for x, dz in getattr(P, 'GUS_TIE_THRU', ())]   # rev 5.2q: tie hole through the +Y flange (aligned with the gusset's)
    for x, z in P.GUS_BOLTS:
        for sy in (-1, 1):
            holes.append(((x, sy * P.YF_OUT, z), 'Y', P.CLR[8]))
        meta['holes'].append((f'gusset M8 ({x:.0f},{z:.0f})', P.CLR[8], _edge_to_cl(x - (xf + ri), P.CLR[8], t)))
    s = cut_holes(s, holes)
    s, meta['corners'] = round_internal(s, t)
    return s, meta


@functools.lru_cache(None)
def gusset(side):
    """rev 5 gusset plate (5052 .187, ONE bend): bolted flat on the outside of the carriage flange (6 x M8 + nyloc), triangular toward the seat, the
    seat tab bent OUTWARD off its top under the crossbar (two-piece seat with the steel seat plate), and a tail running back past the upright's
    outer face: +Y carries the chain's mobile terminal (2 x M5 taps), -Y the limit-switch striker (2 x d4.5). Same flat pattern, mirrored bend."""
    t, ri = P.GUS_T, P.SHEET[P.GUS_T]['ri']
    zt = P.SEAT_Z - t - ri; x0, x1 = seat_x()
    ya, yb = sorted((side * P.YF_OUT, side * (P.YF_OUT + t)))
    solids = [poly_prism(flange_outline(), 'XZ', ya, t)]
    yo = P.YF_OUT + t                                             # gusset outer face
    solids.append(bend((x0, side * (yo + ri), zt), (1, 0, 0), (0, -side, 0), (0, 0, 1), ri, t, x1 - x0))
    yc, yd = sorted((side * (yo + ri), side * P.TAB_Y_OUT))
    solids.append(box(x0, x1, yc, yd, P.SEAT_Z - t, P.SEAT_Z))
    s = fuse(*solids)
    meta = dict(gusset=dict(A=gusset_pts()['A'], B=gusset_pts()['B'], window=gusset_window()), bends=[('seat tab (outward)', t, P.TAB_Y_OUT - P.YF_OUT)], holes=[], taps=[], t=t)
    holes = []
    for x, z in P.GUS_BOLTS:
        holes.append(((x, ya, z), 'Y', P.CLR[8]))
    for x, y in B.bar_hole_xy():
        if y * side > 0:
            holes.append(((x, y, P.SEAT_Z), 'Z', P.CLR[8]))                # rev 5.1b: M8 into 80/20 40-3915 T-nuts (d8.5, user hole rule)
            meta['holes'].append((f'seat M8 ({x:.0f},{y:.0f})', P.CLR[8], _edge_to_cl(abs(y) - P.SEAT_TAN_Y, P.CLR[8], t)))
    for x, y in seat_m8_xy():
        if y * side > 0:
            holes.append(((x, y, P.SEAT_Z), 'Z', P.CLR[8]))
            meta['holes'].append((f'seat-plate M8 ({x:.0f},{y:.0f})', P.CLR[8], _edge_to_cl(abs(y) - P.SEAT_TAN_Y, P.CLR[8], t)))
    for x, sy, z in (pan_screws() if P.TOF else []):
        if sy == side:
            holes.append(((x, ya, z), 'Y', P.CLR[4]))
            meta['holes'].append((f'target-pan M4 ({x:.0f},{z:.0f})', P.CLR[4], _edge_to_cl(zt - z, P.CLR[4], t)))
    for dx, dz in P.GUS_M5_TAPS:                                  # rev 5.1d (enclosure): blind-roller end brackets, SCS-tapped M5 (6.35 5052: strip > M5 proof)
        zz = (zt + dz) if dz < 0 else (P.GUSSET['seat_bot'] + dz)
        holes.append(((P.FL_X1 + dx, ya, zz), 'Y', P.PRETAP[5])); meta['taps'].append(('blind bracket M5', 5, t))
    if getattr(P, 'RELAY', None) and side == P.RELAY['side']:          # rev 5.2d: relay board on the -Y gusset's inner face: 4 x d3.2 through (an M3 pre-tap 2.6 breaks the SCS 50 %-of-t rule in .250);
        for dx, dz in P.RELAY['holes']:                                  #   M3 x 10 F-F hex standoffs (rev 5.2x L7, was x 11) held by M3x10 ISO 7380 button heads from the gusset OUTER face (no nut, no hand tap)
            holes.append(((P.RELAY['xc'] + dx, ya, P.RELAY['dzc'] + dz), 'Y', P.CLR[3]))
    for x, y in tuple(P.SLEEVE_M5_SEAT) + tuple(P.FB_M5_TAB):           # rev 5.2d: hull wings (from below) + front-deck brackets (from above), SCS-tapped M5 in the seat tab
        holes.append(((x, side * y, P.SEAT_Z), 'Z', P.PRETAP[5])); meta['taps'].append(('sleeve M5', 5, t))
        meta['holes'].append((f'tab M5 ({x:.0f},{y:.0f})', P.PRETAP[5], _edge_to_cl(y - P.SEAT_TAN_Y, P.PRETAP[5], t)))
    for x, dz in getattr(P, 'GUS_M5_TAPS_ABS', ()):                # rev 5.2 (column_v2): upper blind roller cheeks
        holes.append(((x, ya, dz), 'Y', P.PRETAP[5])); meta['taps'].append(('blind roller M5', 5, t))
    for x, dz in P.SLEEVE_M5_GUS:                                 # rev 5.2 (enclosure carriage_v1): sleeve bracket + keel pod, SCS-tapped M5
        holes.append(((x, ya, dz), 'Y', P.PRETAP[5])); meta['taps'].append(('sleeve M5', 5, t))
    if side > 0:                                                  # rev 5.2o (electrical rev 2.1): top-board standoff holes + chain-bundle tie points, +Y gusset only
        for x, dz in getattr(P, 'GUS_TOPBOARD_M3', ()):
            holes.append(((x, ya, dz), 'Y', P.CLR[3]))
            if x >= seat_x()[0]:
                meta['holes'].append((f'top-board M3 ({x:.0f},{dz:.0f})', P.CLR[3], _edge_to_cl(zt - dz, P.CLR[3], t)))
        for x, dz in tuple(getattr(P, 'GUS_TIE_HOLES', ())) + tuple(getattr(P, 'GUS_TIE_THRU', ())):
            holes.append(((x, ya, dz), 'Y', P.TIE_HOLE_D))
    for x, z in chain_tab_holes():                               # +Y: chain mobile terminal, M5 SCS-tapped (rev 5.2o); -Y: striker, d5.4 through (M5 + nyloc in the print)
        if side > 0 and getattr(P, 'CHAIN_MOV_TAPPED', False):     # rev 5.2o (column_v2): screw tips were 12.6 proud of the tail (0.2-0.9 to the rear corner post)
            holes.append(((x, ya, z), 'Y', P.PRETAP[5])); meta['taps'].append(('chain terminal M5', 5, t))
        else:
            holes.append(((x, ya, z), 'Y', P.CLR_V[5]))             # chain terminal's own holes: 5.4
    s = cut_holes(s, holes)
    s, meta['corners'] = round_internal(s, t)
    return s, meta


# ------------------------------------------------------------------ printed cam shoe (x1, PETG) on the chain tab: actuates both limit switches
def striker0():
    """Printed (PETG) striker arm on the INNER face of the -Y gusset tail, reaching inboard to behind the -Y upright: flat bottom face presses the lower
    switch's roller, flat top face the upper switch's, along the travel direction. 2 x M5x20 from outside through the tail into DIN 985 nylocs (short pockets from the top face, rev 5.2h).
    Carriage coordinates."""
    (xa, xb_), (ya, yb), (za, zb) = P.STRIKER_X, P.STRIKER_Y, P.STRIKER_DZ
    s = box(xa, xb_, ya, yb, za, zb)
    af = P.CAM_BRACKET['m5_nut'][0]; h = P.NYLOC_H[5]                                     # rev 5.2h (captive-nut rule): DIN 985 M5 nyloc, one short pocket per nut
    tools = [cyl((x, ya - 1, dz), 'Y', P.CLR[5], yb - ya + 2) for x, dz in P.STRIKER_SCREWS]   # through-bore both sides of the nut
    for x, dz in P.STRIKER_SCREWS:                                                         # pocket from the TOP face (10 mm, shortest path; clear of the roller line)
        wp = getattr(P, 'M5_POCKET_AF', 8.15)                                              # 2026-12-18 (user nut rule): slot between the nut's flats = 8.15 TRUE AF (was af + 0.4 = 8.4)
        tools.append(box(x - wp / 2, x + wp / 2, ya + P.STRIKER_NUT_Y, ya + P.STRIKER_NUT_Y + h + 0.3, dz - af / 2 / math.cos(math.radians(30)) - 0.2, zb + 1))
    return s.cut(*tools)


cam_shoe0 = striker0      # old name


# ------------------------------------------------------------------ printed limit-switch mount (x2 identical, PETG)
def switch_mount(name, handed=True):
    """Printed (PETG) switch mount, x2 identical (turned over for the upper switch; rev 5.2p: holes / pockets mirrored about the part mid-plane so it really is one part), on the BACK face of the -Y upright: a 7 mm base with 2 x M8x16 through
    ROUND d9.0 holes into 80/20 40-3915 M8 T-nuts in the back-face slot (rev 5.2q; adjustment along the travel = the continuous T-slot) and a thick block inboard of the
    striker's path carrying the switch across the travel, lever toward the striker. 2 x M3x20 through the switch body into hex nuts in the block."""
    import limit as L
    c = P.SWM
    zc = L.body_mid_z(name); sd = L.SWITCHES[name]['sd']
    z0, z1 = sorted((zc + sd * c['z_ext'][0], zc + sd * c['z_ext'][1]))
    xr = P.SW_X_MID + P.SW_T / 2                                   # switch front face = block rear face
    s = box(P.XB - c['base_t'], P.XB, c['y'][0], c['y'][1], z0, z1)
    s = s.fuse(box(xr, P.XB - c['base_t'] + 0.01, c['y_thick'], c['y'][1], z0, z1))
    tools = []
    for dz_ in c['screw_dz']:
        z = zc + sd * dz_
        tools.append(cyl((P.XB - c['base_t'] - 1, -P.UPRIGHT_Y, z), 'X', P.CLR[8], c['base_t'] + 2))      # rev 5.2q: ROUND d9.0 (M8, T-nut rule; was 4.2 x 6 Z-slot): Z set on the continuous T-slot
    zm = zc + sd * (c['z_ext'][0] + c['z_ext'][1]) / 2                 # rev 5.2p: the part's own mid-plane; every feature is mirrored about it,
    feats = []                                                         #   so lo and hi are the SAME part (z-mirror of a z-symmetric part)
    for b_, d_ in ((0.0, 0.0), (P.SW_HOLE_PITCH, P.SW_HOLE_RISE)):
        y, z = L.to_world(name, b_, d_)
        feats += [(y, z)] if handed else [(y, z), (y, 2 * zm - z)]   # 2026-12-18 (user: M3 nut pockets too big): HANDED by default. The mirrored pair at the
        #   roller-end hole sits only 0.7 apart in z, so the two 5.8 hex pockets merged into a 6.5-across-flats pocket (measured by the user on the print).
        #   handed=True cuts only this switch's own 2 holes; the lo and hi parts are no longer identical (engraved LO / HI).
    for y, z in feats:
        tools.append(cyl((xr - 1, y, z), 'X', 3.4, P.XB - xr + 2))      # rev 5.2h: through-bore on BOTH sides of the nut (any screw length, nut can be pushed out)
        # rev 5.2h (user captive-nut rule): DIN 985 M3 nyloc, hex pocket entering from the BACK face (on the upright): shortest path, trapped by the
        # upright once mounted, printed back-face down so the pocket is open to the bed (no support); 4 mm wall to the switch face, >= 2 mm around
        xn = xr + c['nut_x']; ha = P.M3_POCKET_AF / 2; hc = ha / math.cos(math.radians(30))
        tools.append(poly_prism([(y - hc, z), (y - hc / 2, z + ha), (y + hc / 2, z + ha), (y + hc, z), (y + hc / 2, z - ha), (y - hc / 2, z - ha)], 'YZ', xn, P.XB + 1.0 - xn))
    if not handed:
        for (y1, z1), (y2, z2) in ((feats[0], feats[1]), (feats[2], feats[3])):   # where a hole and its mirror nearly coincide (0.7 apart), join them into a short slot
            if abs(z1 - z2) < 3.4:
                tools.append(box(xr - 1, P.XB + 1, y1 - 1.7, y1 + 1.7, min(z1, z2), max(z1, z2)))
    s = s.cut(*tools)
    if handed:      # 2026-12-18: engrave LO / HI 0.6 deep on the base front face (x = XB - base_t, faces up in print), between the two M8 heads
        zt = zc + sd * 5.5; yt = (c['y'][0] + c['y_thick']) / 2
        pl = cq.Plane(origin=(P.XB - c['base_t'], yt, zt), xDir=(0, -1, 0), normal=(-1, 0, 0))
        s = s.cut(cq.Workplane(pl).text(name.upper(), 6.0, -0.6, combine=False, kind='bold').val())
    return s


# ------------------------------------------------------------------ printed crossbar end cap with the arm's panel connector (x2 identical, PLA)
def bar_end_cap(side):
    """Closes one end of the 4080 crossbar (arm rev 6: the bar end face is at |y| 298, UNDER the arm's JB; cap <= 12 thick, never above the bar top).
    ONE M8x25 SHCS into the rear core hole (tapped M8 x 25 by the extrusion supplier), a tongue in the bottom slot stops it turning.
    Rev 6 (integration rev 5): PLAIN cap - the arm connector moved to the bar rear face (bar_conn_bracket), so the XT30 / USB windows and the cable notch are gone."""
    y0 = side * P.CROSSBAR_L / 2; y1 = y0 + side * P.END_CAP_T
    ya, yb = sorted((y0, y1))
    s = box(P.BAR_X0, P.BAR_X0 + P.BAR_W, ya, yb, -P.BAR_H, 0.0)
    xt = P.CROSSBAR_X + 20.0
    ta, tb = sorted((y0, y0 - side * 10.0))
    s = s.fuse(box(xt - P.SLOT_OPEN / 2 + 0.3, xt + P.SLOT_OPEN / 2 - 0.3, ta, tb, -P.BAR_H, -P.BAR_H + P.SLOT_LIP))      # anti-rotation tongue (bottom slot)
    tools = [cyl((P.CROSSBAR_X - 20.0, ya - 1, -P.BAR_H / 2), 'Y', P.CLR[8], P.END_CAP_T + 2)]          # M8x25 SHCS into the rear core hole, tapped M8
    tools.append(cyl((P.CROSSBAR_X - 20.0, y1, -P.BAR_H / 2), (0, -side, 0), 13.5, P.END_CAP_UNDERHEAD_CB))   # head counterbore
    return s.cut(*tools)


def bar_conn_bracket(side):
    """Arm rev 6 L5 / C5: printed bracket on the bar REAR face (x = BAR_X0) carrying the arm's XT30PW(2+2)-M carrier PCB (pocket on the bar side, window
    at |y| 120, mating face 8 mm behind the rear face, plug pointing rearward) and (rev 5.2u) a USB-A receptacle (LCSC C456015) on its own carrier PCB through a rectangular window. 1 x M4x16 into a drop-in M4 T-nut in the
    rear BOTTOM slot via a 6 mm flange under the bar (driven from below) + a tongue in the rear-face slot (anti-rotation). Carriage coordinates."""
    c = P.BAR_CONN; x0 = P.BAR_X0 - c['t']
    ya, yb = sorted((side * c['y'][0], side * c['y'][1]))
    zb = -P.BAR_H - c['flange_t']; xs = P.CROSSBAR_X - 20.0
    s = box(x0, P.BAR_X0, ya, yb, zb, c['dz'][1])
    fa, fb_ = sorted((side * c['y'][0], side * c['y'][1]))                                                                # (rev 5: inboard of the gusset flange, |y| <= 112)
    s = s.fuse(box(P.BAR_X0 - 0.01, xs + 11.0, fa, fb_, zb, -P.BAR_H))                                                   # rev 5.2q: to xs + 11 (M8 head d13 + 6.75 PETG past the d8.5)                                                     # flange under the bar to the rear bottom slot
    s = s.fuse(box(P.BAR_X0, P.BAR_X0 + 3.0, ya + 2, yb - 2, -P.BAR_H / 2 - P.SLOT_OPEN / 2 + 0.3, -P.BAR_H / 2 + P.SLOT_OPEN / 2 - 0.3))   # tongue in the rear slot opening
    h, w = c['win']; yx = side * c['xt30_y']
    tools = [box(x0 - 1, P.BAR_X0 + 4, yx - w / 2, yx + w / 2, -20.0 - h / 2, -20.0 + h / 2)]                      # XT30PW window (through, tongue cut too)
    tools.append(box(P.BAR_X0 - c['pocket'], P.BAR_X0 + 4, yx - 13.0, yx + 13.0, -20.0 - 12.0, -20.0 + 12.0))        # carrier PCB pocket (bar side) [PCB size UNVERIFIED]
    yu = side * c['usb_y']; uw, uh = P.USB_WIN; pw, ph = P.USB_PCB['w'] / 2 + 0.2, P.USB_PCB['h'] / 2 + 0.2
    tools.append(box(x0 - 1, P.BAR_X0 + 4, yu - uw / 2, yu + uw / 2, -20.0 - uh / 2, -20.0 + uh / 2))                # rev 5.2u: USB-A receptacle window (C456015, 0.5 clearance)
    tools.append(box(P.BAR_X0 - P.USB_PCB.get('pocket', c['pocket']), P.BAR_X0 + 4, yu - pw, yu + pw, -20.0 - ph, -20.0 + ph))   # rev 5.2w: depth = board t (was 2.0); rev 5.2u: USB carrier PCB pocket (bar side), 0.2 clearance
    tools.append(cyl((xs, side * c['screw_y'], zb - 1), 'Z', P.CLR[8], c['flange_t'] + 2))                              # rev 5.2q: M8 d8.5, up into a 40-3915 in the bottom slot (T-nut rule; was M4 drop-in)
    tools += _letter_tools('L' if side > 0 else 'R', P.BAR_X0 + 2.0, side * 62.0 - (0.0 if side > 0 else 4.5), zb)       # rev 5.2x (DFA M10): handed print, 'L' / 'R' 0.6 deep on the hidden underside
    return s.cut(*tools)


def _letter_tools(ch, x0, y0, z, h=7.0, w=4.5, st=1.2, depth=0.6):
    """Stroke letters (straight segments only, so hole_reg sees no cylinders) for a deboss on a face at height z seen from BELOW: glyph right = +y, up = +x."""
    def r(u0, u1, v0, v1):
        return box(x0 + v0, x0 + v1, y0 + u0, y0 + u1, z - 1.0, z + depth)
    if ch == 'L':
        return [r(0, st, 0, h), r(0, w, 0, st)]
    pts = [(x0 + h / 2, y0 + w / 2 - 0.6), (x0 + h / 2, y0 + w / 2 + 0.9), (x0, y0 + w), (x0, y0 + w - 1.5)]
    return [r(0, st, 0, h), r(0, w, h - st, h), r(0, w, h / 2 - st / 2, h / 2 + st / 2), r(w - st, w, h / 2, h),
            poly_prism([(p[0], p[1]) for p in pts], 'XY', z - 1.0, 1.0 + depth)]


def usb_carrier(side):
    """rev 5.2u: USB carrier PCB in the bracket pocket, against the bar rear face (x BAR_X0 - t .. BAR_X0). Carriage coordinates."""
    c = P.BAR_CONN; yu = side * c['usb_y']; t = P.USB_PCB['t']
    return box(P.BAR_X0 - t, P.BAR_X0, yu - P.USB_PCB['w'] / 2, yu + P.USB_PCB['w'] / 2, -20.0 - P.USB_PCB['h'] / 2, -20.0 + P.USB_PCB['h'] / 2)


def usb_receptacle(side):
    """rev 5.2u: SHOU HAN AF 180 ZJB13.7 (LCSC C456015) body envelope 14.3 x 6.9, 13.7 from the carrier face toward -x (mating face at BAR_X0 - 1.6 - 13.7)."""
    c = P.BAR_CONN; yu = side * c['usb_y']; r = P.USB_RCPT; xf = P.BAR_X0 - P.USB_PCB['t']
    return box(xf - r['l'], xf, yu - r['w'] / 2, yu + r['w'] / 2, -20.0 - r['h'] / 2, -20.0 + r['h'] / 2)


# ------------------------------------------------------------------ cameras (integration rev 5): board camera proxy + 2 printed mounts
import numpy as _np


def _place(shape, o, xl, yl, zl):
    from OCP.gp import gp_Trsf
    t = gp_Trsf(); m = _np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = xl, yl, zl, o
    t.SetValues(*[float(v) for v in m[:3, :].ravel()])
    return shape.moved(cq.Location(t))


def _frame(c, n, side_axis=(0, 1, 0)):
    """camera frame: origin c (pad face centre), z = view direction n, x = side_axis."""
    zl = _np.asarray(n, float); zl /= _np.linalg.norm(zl); xl = _np.asarray(side_axis, float); yl = _np.cross(zl, xl)
    return _np.asarray(c, float), xl, yl, zl


def camera_board(fr):
    """Generic 38 x 38 USB board camera on 3 mm bosses, M12 holder + lens (envelope UNVERIFIED). fr = (o, x, y, z), z = view direction."""
    b = P.VCAM_BOARD; bz = P.VCAM_FRONT['boss'][1]; hw = b['w'] / 2; hx, hy, hh = b['holder']; ld, ll = b['lens']
    s = box(-hw, hw, -hw, hw, bz, bz + b['t'])
    s = s.fuse(box(-hx / 2, hx / 2, -hy / 2, hy / 2, bz + b['t'], bz + b['t'] + hh))
    s = s.fuse(cyl((0, 0, bz + b['t'] + hh), 'Z', ld, ll))
    s = s.fuse(box(-8, 8, -hw - 0.0, -hw + 6, bz - 2.5, bz))        # USB / JST header on the back, lower edge (0.5 off the pad)
    return _place(s, *fr)


def _pad_bosses(fr):
    b = P.VCAM_BOARD; d, h = P.VCAM_FRONT['boss']; q = b['hole_pitch'] / 2
    bs = [cyl((sx * q, sy * q, -0.5), 'Z', d, h + 0.5) for sx in (-1, 1) for sy in (-1, 1)]
    out = bs[0]
    for x in bs[1:]: out = out.fuse(x)
    return _place(out, *fr)


def front_camera_frame():
    c = P.VCAM_FRONT; t = math.radians(c['tilt']); xf = P.BAR_X0 + P.BAR_W + c['ear_t']
    L = c['pad']; z0 = c['z'][0]
    A = _np.array([xf, c['y'], z0]); Bp = A + L * _np.array([math.sin(t), 0, math.cos(t)])
    return _frame((A + Bp) / 2, (math.cos(t), 0, -math.sin(t)), (0, -1, 0))


def front_camera_mount():
    """Printed (PETG) wedge on the crossbar FRONT face at y 0 (carriage coordinates): ear plate 80 x 36 x 6 with 2 x M4x16 into drop-in M4 T-nuts in the
    front slot (bar top - 20), wedge whose front face (44 x 44) looks forward 35 deg down; 4 bosses with M2 heat-set inserts for the board."""
    c = P.VCAM_FRONT; t = math.radians(c['tilt']); xb = P.BAR_X0 + P.BAR_W; xf = xb + c['ear_t']; z0, z1 = c['z']; L = c['pad']
    ear = box(xb, xf, c['y'] - c['ear_w'] / 2, c['y'] + c['ear_w'] / 2, z0, z1)
    pts = [(xb, z0), (xf, z0), (xf + L * math.sin(t), z0 + L * math.cos(t)), (xb, z0 + L * math.cos(t))]
    w = L / 2
    wedge = poly_prism(pts, 'XZ', c['y'] - w, 2 * w)
    s = ear.fuse(wedge).fuse(_pad_bosses(front_camera_frame()))
    for sy in (-1, 1):
        s = s.cut(cyl((xb - 1, c['y'] + sy * c['screw_dy'], -P.BAR_H / 2), 'X', P.CLR[4], c['ear_t'] + 2))
    return s


def mast_frames():
    c = P.VCAM_MAST; z1 = P.TOP_Z + c['base_t']; L = c['pad']; out = {}
    for key, xe, sg, tl in (('front', c['x'][1], 1, c['tilt_f']), ('rear', c['x'][0], -1, c['tilt_r'])):
        t = math.radians(tl); A = _np.array([xe, c['y0'], z1]); Bp = A + L * _np.array([sg * math.sin(t), 0, math.cos(t)])
        out[key] = _frame((A + Bp) / 2, (sg * math.cos(t), 0, -math.sin(t)), (0, -sg, 0))
    return out


def camera_mast():
    """ONE printed (PETG) mast on the top cap plate's tie strip (fixed): flange 44 x 72 x 6 on the cap, 2 x M4x16 down through flange + cap, DIN 985 under
    the cap; body = inverted trapezoid whose front face carries the top (forward) camera and whose rear face carries the rear camera, both 35 deg down."""
    c = P.VCAM_MAST; z0 = P.TOP_Z; z1 = z0 + c['base_t']; L = c['pad']; xm = 0.5 * (c['x'][0] + c['x'][1])
    fl = box(xm - c['flange'][0] / 2, xm + c['flange'][0] / 2, c['y0'] - c['flange'][1] / 2, c['y0'] + c['flange'][1] / 2, z0, z1)
    tf, tr = math.radians(c['tilt_f']), math.radians(c['tilt_r'])
    pts = [(c['x'][0], z1), (c['x'][1], z1), (c['x'][1] + L * math.sin(tf), z1 + L * math.cos(tf)), (c['x'][0] - L * math.sin(tr), z1 + L * math.cos(tr))]
    body = poly_prism(pts, 'XZ', c['y0'] - c['w'] / 2, c['w'])
    s = fl.fuse(body)
    for fr in mast_frames().values(): s = s.fuse(_pad_bosses(fr))
    for sy in (-1, 1):
        s = s.cut(cyl((xm, c['y0'] + sy * c['screw_dy'], z0 - 1), 'Z', P.CLR[4], c['base_t'] + 2))
    return s


def mast_cap_holes():
    c = P.VCAM_MAST; xm = 0.5 * (c['x'][0] + c['x'][1])
    return [(xm, c['y0'] + sy * c['screw_dy']) for sy in (-1, 1)]


# ------------------------------------------------------------------ F02: steel seat angle under each seat tab (carriage coordinates)
@functools.lru_cache(None)
def seat_plate(side):
    """rev 5 two-piece seat: ONE flat A36 .375 plate per side under the (outward) seat tab, as long as the tab. 4 x d6.6 for the seat M6 (up into the bar's
    bottom-slot T-nuts) + 2 x M8 SCS-tapped at its ends for the tab screws (from above). HANDED (rev 5.2p): the crossbar rows (x 279 / 319) and the M5 are off the plate centre, so L and R are mirror parts (two part numbers)."""
    c = P.SEAT; x0, x1 = seat_x()
    ya, yb = sorted((side * (P.SEAT_TAN_Y + c['in0']), side * (P.SEAT_TAN_Y + c['in0'] + c['w'])))
    ztop = P.SEAT_Z - P.GUS_T
    s = box(x0, x1, ya, yb, ztop - c['t'], ztop)
    holes = [((x, y, ztop), 'Z', P.CLR[8]) for x, y in B.bar_hole_xy() if y * side > 0]       # rev 5.1b: M8 (d8.5)
    holes += [((x, y, ztop), 'Z', P.PRETAP[8]) for x, y in seat_m8_xy() if y * side > 0]     # rev 5.2r: SCS M8 pre-tap 6.96 (was 6.8, the ISO drill)
    holes += [((x, side * y, ztop), 'Z', P.CLR[5]) for x, y in tuple(P.SLEEVE_M5_SEAT) + tuple(P.FB_M5_TAB)]   # rev 5.2d: d5.3 through (the M5 threads into the gusset tab above)
    return cut_holes(s, holes)


def seat_plate_meta():
    return dict(bends=[], holes=[], taps=[('seat-plate M8', 8, P.SEAT['t'])] * 2, t=P.SEAT['t'], steel=True)


# ------------------------------------------------------------------ F07: rear guard (fixed), 5052 .063, 2 bends
@functools.lru_cache(None)
def rear_guard():
    """Back panel 50 mm behind the uprights from the plate to 400 mm up, side returns on the upright outer faces above the foot brackets,
    1 x M4 T-nut each side. Vent / sight slots 6 mm wide. Removed (2 screws) to reach the chain and switches."""
    t = P.GUARD_T; z0, z1 = P.GUARD_Z; xg = P.GUARD_X; yo = P.GUARD_Y + t
    back = box(xg - t, xg, -yo, yo, z0, z1)
    w, L, pitch = P.GUARD_SLOT
    cuts = []
    for zc in [z0 + 24.0 + i * pitch for i in range(int((z1 - z0 - 48.0) // pitch) + 1)]:
        for yc in (-120.0, -40.0, 40.0, 120.0):
            cuts.append(box(xg - t - 1, xg + 1, yc - L / 2, yc + L / 2, zc - w / 2, zc + w / 2))
    back = back.cut(*cuts)
    zf = P.PLATE_TOP_Z
    x_tab = P.SIDE_SLOT_X[0] + 12.0
    prof = [(xg - t, z0), (P.FB_X0 - 1.5, z0), (P.FB_X0 - 1.5, zf + P.FB_H_FRONT + 2.0), (P.XB, zf + P.FB_H + 2.0),
            (x_tab, zf + P.FB_H + 2.0), (x_tab, z1), (xg - t, z1)]
    rets = [poly_prism(prof, 'XZ', sy * P.GUARD_Y if sy > 0 else -yo, t) for sy in (-1, 1)]
    s = fuse(back, *rets)
    return cut_holes(s, [((P.SIDE_SLOT_X[0], sy * P.GUARD_Y, P.GUARD_SCREW_Z), 'Y', P.CLR[4]) for sy in (-1, 1)])


def rear_guard_meta():
    """DFM of the rear guard (5052 .063): two 90 deg returns; the M4 hole is in the return."""
    t = P.GUARD_T
    ret = (P.SIDE_SLOT_X[0] + 12.0) - (P.GUARD_X - t)                # return length along x (shortest, at the top)
    return dict(bends=[('side return (x2)', t, ret)], holes=[('M4 in the return', P.CLR[4], _edge_to_cl(P.SIDE_SLOT_X[0] - P.GUARD_X - P.SHEET[t]['ri'], P.CLR[4], t))], taps=[], t=t)


def estop_top():
    """Generic 22 mm mushroom e-stop on the cap tongue (envelope only, UNVERIFIED part). rev 5.1b: removed (ESTOP_TOP None)."""
    e = P.ESTOP_TOP
    if not e: return None
    x = P.XB + e['dx']; z = P.CAP_Z0 + P.T_CAP
    head = cyl((x, 0.0, z), 'Z', e['head'][0], e['head'][1])
    bx, by, bz = e['body']
    return fuse(head, box(x - bx / 2, x + bx / 2, -by / 2, by / 2, P.CAP_Z0 - bz, P.CAP_Z0))


def top_stop():
    """rev 5.2x (screws-only): (printed PETG stop block, PU 90A pad) under the cap-nose extension, both with 2 x d3.4 for the M3x35 from the cap top.
    Block underside = the BF12 underside plane (the old pad's seat), so the stop height is unchanged."""
    c = P.TOP_STOP; (x0, x1), (y0, y1) = c['x'], c['y']; zb = P.CAP_Z0 - P.BF_L
    if c.get('solid'):                                   # rev 5.3c (user): no pad; block 3.2 longer (underside = old pad face), M3 counterbored from below
        zs = zb - P.BUMPER_T; cd, ch = c['cbore']
        blk = box(x0, x1, y0, y1, zs, P.CAP_Z0)
        tools = [cyl((x, y, zs - 1.0), 'Z', P.CLR[3], P.BF_L + P.BUMPER_T + 2.0) for x, y in c['screws']]
        tools += [cyl((x, y, zs - 1.0), 'Z', cd, ch + 1.0) for x, y in c['screws']]
        return blk.cut(*tools), None
    blk = box(x0, x1, y0, y1, zb, P.CAP_Z0)
    pad = box(x0, x1, y0, y1, zb - P.BUMPER_T, zb)
    tools = [cyl((x, y, zb - P.BUMPER_T - 1.0), 'Z', P.CLR[3], P.BF_L + P.BUMPER_T + 2.0) for x, y in c['screws']]
    return blk.cut(*tools), pad.cut(*tools)


def bumpers():
    """F05: PU 90A pads where the carriage plate edge lands: on the BK12 face (bottom, bonded: named exception) and (rev 5.2x) under the screwed top stop block."""
    xa, xb_ = P.PLATE_BACK_X - 2.0, P.PLATE_FRONT_X + 3.0
    zl = P.Z_BK + P.BK_COLLAR_FACE + P.BUMPER_T          # bonded on the BK12 body face (the plate edge stops 0.5 above that face)
    yb0 = P.Y_SUPF - P.T_SUP                                # rev 5.2q: BK12 base face = the support plate's inner face (was Y_IN - T_SUP: missed the 5.2p +3.81 shift, pad ran into the plate)
    ylo = sorted((P.SUP_SIDE * yb0 - P.SUP_SIDE * 2.0, P.SUP_SIDE * (yb0 - P.BK_H) + P.SUP_SIDE * 2.0))
    lo = box(xa, xb_, ylo[0], ylo[1], zl - P.BUMPER_T, zl)
    zh = P.Z_MAX + P.END_CLEAR + P.WEB_TOP
    ys = sorted({y for x, y in B.bf_face_holes()})
    yhi = sorted((ys[-1] + P.BF_NOTCH[1] + 1.0, P.SUP_SIDE * (yb0 - P.BK_H) + P.SUP_SIDE * 2.0))
    hi = box(xa, xb_, yhi[0], yhi[1], zh - P.BUMPER_T, zh)            # bonded under the BF12 face
    if getattr(P, 'TOP_STOP', None):
        hi = top_stop()[1]                                              # rev 5.2x: screwed under the stop block (was bonded under BF12)
    if (getattr(P, 'TOP_STOP', None) or {}).get('solid'):
        return None, None                                               # rev 5.3c (user): no pads, metal-on-metal bottom / printed block top
    return lo, hi


# ------------------------------------------------------------------ R3 S08: printed BF12 / cap-nose finger guard (fixed)
def bf12_guard_front_x():
    return P.CROSSBAR_X + P.ARM_JB['x'][0] - (P.BF12_GUARD or {}).get('gap', 3.0)


def bf12_guard_holes():
    """the two FRONT BF12 M4 (x > SCREW_X) pass through the guard's top flange."""
    return [(x, y) for x, y in B.bf_face_holes() if x > P.SCREW_X]


@functools.lru_cache(None)
def bf12_guard():
    """Printed PETG block on the BF12 front face + a 3 mm flange on the cap top (clamped by the 2 front BF12 nylocs). Front face GAP behind the JB rear
    leg over |y| y_in..y_out, from the BF12 underside to the flange top: the JB rises past it at <= 4 mm (fingers cannot enter), and the BF12 face /
    cap nose (14.5 / 16.0 mm before) are behind it. Lead-in chamfer 2 mm on the front bottom edge."""
    g = P.BF12_GUARD; s = P.SUP_SIDE
    xf = bf12_guard_front_x(); xb = P.SCREW_X + B_BF_HALF_X()
    ya, yb = sorted((s * g['y_in'], s * g['y_out']))
    z0 = P.Z_BF - P.BF_L / 2; z1 = P.TOP_Z + g['flange_t']
    wall = box(xb + 0.2, xf, ya, yb, z0, z1)
    fl = box(max(x for x, _ in bf12_guard_holes()) - 7.0, xf, ya, yb, P.TOP_Z, z1)      # flange back edge 7 behind the front BF12 holes
    sol = wall.fuse(fl)
    sol = sol.cut(poly_prism([(xf - 2.0, z0 - 1.0), (xf + 1.0, z0 - 1.0), (xf + 1.0, z0 + 3.0)], 'XZ', ya - 1.0, (yb - ya) + 2.0))
    for x, y in bf12_guard_holes():
        sol = sol.cut(cyl((x, y, P.TOP_Z - 1.0), 'Z', P.CLR[4], g['flange_t'] + 2.0))
    return sol


def B_BF_HALF_X():
    """BF12 half extent along x (its 60 mm side; bought.bf12 bounding box)."""
    bb = B.bf12().BoundingBox(); return bb.xmax - P.SCREW_X


# ------------------------------------------------------------------ R3: drag-chain fixed-end adapter plate (T2525 terminal)
def chain_fix_plate_holes():
    """(y or x, z) world: 2 x d6.6 for the T-nut screws (the -Y upright's BACK-face slot, y = -UPRIGHT_Y) and 2 x M5 SCS-tapped for the fixed terminal (x)."""
    g = B.chain_geometry(P.Z_MIN); F_ = g['F']; c = P.CHAIN_FIX_PLATE
    tn = [(-P.UPRIGHT_Y, F_ + dz) for dz in c['tnut_dz']]
    tp = [(x, F_ + P.CHAIN_TERM_L - P.CHAIN_END_B) for x in B.terminal_holes_x()]
    return tn, tp


def chain_fix_plate():
    """rev 5 fixed-end adapter (cost pass: PRINTED PETG, was a bent 5052 plate): leg 1 lies on the -Y upright's BACK face (2 x M8x16 into 80/20 40-3915 T-nuts in
    its slot, rev 5.2q), leg 2 runs rearward in the X-Z plane at y -25: the T2525 chain's fixed terminal (floor toward -Y) screws onto leg 2's +Y face from inside
    the terminal box with 2 x M5x16 into DIN 985 nylocs pressed into pockets from leg 2's back face (rev 5.2h). A 45 deg web ties the two legs."""
    c = P.CHAIN_FIX_PLATE; t = c['t']; F_ = B.chain_geometry(P.Z_MIN)['F']
    z0, z1 = F_ + c['dz'][0], F_ + c['dz'][1]
    yf = P.CHAIN_FIX_Y - P.CHAIN_H / 2                       # terminal floor plane = leg 2's +Y face
    leg1 = box(P.XB - t, P.XB, c['y0'], yf, z0, z1)
    leg2 = box(P.CHAIN_X - c['x1_back'], P.XB, yf - t, yf, z0, z1)
    web = poly_prism([(P.XB - t, yf - t), (P.XB - t - 18.0, yf - t), (P.XB - t, yf - t - 18.0)], 'XY', z0, z1 - z0)
    s = fuse(leg1, leg2, web)
    tn, tp = chain_fix_plate_holes()
    tools = [cyl((P.XB - t - 1, y, z), 'X', P.CLR[8], t + 2) for y, z in tn]          # rev 5.2q: ROUND d9.0, M8 into 40-3915 (T-nut rule; was 4.2 x 6 Z-slots)
    tools += [cyl((x, yf - t - 1, z), 'Y', P.CLR[5], t + 2) for x, z in tp]
    af, m = P.CAM_BRACKET['m5_nut']                                                       # rev 5.1c (user): captive M5 hex nuts pressed into hex pockets on leg 2's back (-Y) face
    tools += [_hex_pocket((x, yf - t, z), (0, 1, 0), P.M5_POCKET_AF, P.NYLOC_H[5]) for x, z in tp]   # 2026-12-18 user: M5 pocket 8.15 true AF (was af + 0.2 = 8.2)     # rev 5.2h: DIN 985 nyloc pocket from the BACK face, 2.0 wall to the terminal face
    return s.cut(*tools), {}


def _hex_pocket(c, axis, af, depth):
    """hex prism (across flats af) from point c along axis for depth: a pocket a hex nut is pressed into."""
    r = af / math.sqrt(3.0)
    a = _np.asarray(axis, float); a /= _np.linalg.norm(a); e1 = _np.cross(a, [0, 0, 1.0] if abs(a[2]) < 0.9 else [1.0, 0, 0]); e1 /= _np.linalg.norm(e1); e2 = _np.cross(a, e1)
    pts = [V(*(_np.asarray(c, float) + r * (math.cos(k * math.pi / 3) * e1 + math.sin(k * math.pi / 3) * e2))) for k in range(6)]
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(cq.Wire.makePolygon(pts, close=True)), V(*(a * depth)))


# ------------------------------------------------------------------ rev 5: ToF sensor on a printed boom, target pan on the carriage, overhead camera
def tof_boom_screws():
    b = P.TOF_BOOM; y = (P.MB_FLANGE_Y[1] + b['tab_y'][1]) / 2 + 2.0
    return [(x, y) for x in b['screw_x']]


def tof_board_z0():
    """underside of the ToF board: emitter window at TOF_Z, chip 1.6 tall on a 1.6 board"""
    return P.TOF_Z - 1.6 - P.TOF_PCB[2]


@functools.lru_cache(None)
def tof_boom():
    """Printed (PETG) boom: foot on the motor-bracket flange tab (2 x M4 through 10 mm x-slots = adjustment), running forward through the carriage
    plate's centre notch to the beam axis TOF_XY; the board sits on two bosses at its end (hole pattern = parameters, 2 x M3)."""
    b = P.TOF_BOOM; z0 = P.Z_MOTOR_FACE + P.MB_T; z1 = z0 + b['t']
    sx, sy = tof_boom_screws()[0][0], tof_boom_screws()[0][1]; ex, ey = P.TOF_XY; hw = b['w'] / 2
    foot = box(b['screw_x'][0] - 12.0, b['screw_x'][1] + 12.0, sy - hw, sy + hw, z0, z1)   # on the flange tab
    xk = b['screw_x'][1] + 12.0
    arm = poly_prism([(xk - 1.0, sy - hw), (ex - 20.0, ey - hw), (ex + 9.0, ey - hw), (ex + 9.0, ey + hw), (ex - 20.0, ey + hw), (xk - 1.0, sy + hw)], 'XY', z0, b['t'])
    zb = tof_board_z0()
    s = fuse(foot, arm)
    for s_ in (-1, 1):
        s = s.fuse(cyl((ex, ey + s_ * P.TOF_HOLE_PITCH / 2, z1 - 0.5), 'Z', 6.0, zb - z1 + 0.5))
    tools = [box(x - b['slot'] / 2, x + b['slot'] / 2, y - P.CLR[4] / 2, y + P.CLR[4] / 2, z0 - 1, z1 + 1) for x, y in tof_boom_screws()]
    tools += [cyl((ex, ey + s_ * P.TOF_HOLE_PITCH / 2, z0 + 2.0), 'Z', 2.6, 40.0) for s_ in (-1, 1)]
    tools.append(box(ex + P.TOF_PCB[1] / 2 - 4.0, ex + 10.0, ey - 9.5, ey + 9.5, z0 - 1, z1 + 1))          # slot for the board's pin header / plug
    return s.cut(*tools)


def tof_cone(zc, half_deg=None):
    """The ToF cone (apex at the emitter, up to the target pan at carriage height zc) as a solid, for the beam check and the render."""
    half = P.TOF_ROI_HALF_DEG if half_deg is None else half_deg
    x, y = P.TOF_XY; D = zc + P.TOF_PAN['dz'] - P.TOF_PAN['t'] - P.TOF_Z
    return cq.Solid.makeCone(0.2, 0.2 + D * math.tan(math.radians(half)), D, V(x, y, P.TOF_Z), V(0, 0, 1))


def target_pan():
    """Flat ToF target (cost pass: PRINTED PETG tray, matte; was a 5052 .063 pan): floor between the gussets from the carriage flanges to the seat front,
    underside 130.4 below the bar top, two side walls inside the gussets (2 x M4 + nyloc each). 228 x 241: fits a 256 mm bed. Carriage coordinates."""
    c = P.TOF_PAN; t = c['t']; x0, x1 = c['x']; zb = c['dz'] - t
    yo = P.YF_OUT - c['gap']                                # wall outer face (inside the gusset's inner face)
    sol = box(x0, x1, -yo, yo, zb, zb + t)
    for sy in (-1, 1):
        ya, yb = sorted((sy * yo, sy * (yo - c['wall'])))
        sol = sol.fuse(box(x0, x1, ya, yb, zb, zb + c['flange']))
    sol = cut_holes(sol.clean(), [((x, sy * yo, z), 'Y', P.CLR[4]) for x, sy, z in pan_screws()])
    return sol, {}


def _cam_geom(which='top'):
    """front-oriented (x > 0) key points in (x, z) of the two-bend camera bracket: bend 1 (flange on the cap -> vertical wall, 90 deg up),
    bend 2 (wall -> camera plate, 40 deg forward); the board sits on the plate's INNER (forward-down) face. rev 5.1d."""
    b = P.CAM_BRACKET; t, ri = b['t'], P.SHEET[b['t']]['ri']; tl = math.radians(P.CAMS[which]['tilt'])   # rev 5.2v: per camera (was the top tilt for both)
    z0 = P.TOP_Z; xb1 = b['xb1'][which]
    C1 = _np.array([xb1, z0 + t + ri]); C2 = _np.array([xb1 + ri + t + ri, b.get('zb2_by', {}).get(which, b['zb2'])])   # rev 5.2v: per camera
    a2 = math.pi - tl                                                        # end angle of bend 2 about C2
    Pi2 = C2 + ri * _np.array([math.cos(a2), math.sin(a2)]); Po2 = C2 + (ri + t) * _np.array([math.cos(a2), math.sin(a2)])
    u = _np.array([math.sin(tl), math.cos(tl)]); n = _np.array([math.cos(tl), -math.sin(tl)])
    return dict(C1=C1, C2=C2, Pi2=Pi2, Po2=Po2, u=u, n=n, t=t, ri=ri, a2=a2, xb1=xb1, Lp=b['s_c'] + P.VCAM_BOARD['w'] / 2 + 3.0)


def cam_frame(which):
    """Camera frame: origin = centre of the board's BACK face, z = view direction, x = image horizontal, y = image up. Both at y 0, back to back."""
    c = P.CAMS[which]; b = P.CAM_BRACKET; f = c['face']; g = _cam_geom(which)
    o2 = g['Pi2'] + b['s_c'] * g['u'] + b['h_so'] * g['n']
    o = _np.array([f * o2[0], 0.0, o2[1]]); n = _np.array([f * g['n'][0], 0.0, g['n'][1]])
    return _frame(o, n, (0, f, 0))


def _open_sign(which):
    """sign of the frame x axis on the OPEN side of the L (JST plug + lead). +1 for both: the rear bracket is the front one turned 180 deg about Z,
    so the front camera opens to world +Y and the rear one to world -Y."""
    return 1.0


def cam_board(which):
    """Arducam UB0233 board 32 x 32 (28 pitch) + M12 holder + lens, on 3 x M2 F-F hex standoffs (rev 5.2h: free corner open); 4-pin JST-ZR
    header on the back at the middle of the open-side edge, plug + 20 mm lead stub leaving sideways (connector position UNSOURCED)."""
    v = P.VCAM_BOARD; b = P.CAM_BRACKET; hw = v['w'] / 2; q = v['hole_pitch'] / 2; hx, hy, hh = v['holder']; ld, ll = v['lens']; jl, jh, jd = v['jst']; so = _open_sign(which)
    s = box(-hw, hw, -hw, hw, 0.0, v['t'])
    s = cut_holes(s, [((sx * q, sy * q, -1.0), 'Z', v['hole_d']) for sx in (-1, 1) for sy in (-1, 1)])
    s = s.fuse(box(-hx / 2, hx / 2, -hy / 2, hy / 2, v['t'], v['t'] + hh))
    s = s.fuse(cyl((0, 0, v['t'] + hh), 'Z', ld, ll))
    xj = so * v.get('jst_dx', 0.0)                                                       # rev 5.2 (ELP drawing): header on the back ~4.9 right of centre
    s = s.fuse(box(xj - jd / 2, xj + jd / 2, -jl / 2, jl / 2, -jh, 0.0))                   # header
    s = s.fuse(box(xj - 3.0, xj + 3.0, -jl / 2 - 1.0, jl / 2 + 1.0, -jh - 6.0, -jh))        # plug (cable leaves straight back through the open middle)
    for x, y in cam_corners(which):
        s = s.fuse(cyl((x, y, -b['h_so']), 'Z', b['standoff'][0], b['h_so']))                  # M2 hex standoff (envelope d4)
    return _place(s, *cam_frame(which))


def cam_corners(which):
    """board holes used (camera frame): 3 of 4; the free corner (+x, +y: connector / cable side) has no material at all (rev 5.2h, user)."""
    q = P.VCAM_BOARD['hole_pitch'] / 2
    return [(-q, -q), (q, -q), (-q, q)]


def cam_lens_point(which):
    """front centre of the lens (for the FoV check)."""
    v = P.VCAM_BOARD; o, xl, yl, zl = cam_frame(which)
    return o + zl * (v['t'] + v['holder'][2] + v['lens'][1])


def cam_bolts(which):
    f = P.CAMS[which]['face']; b = P.CAM_BRACKET
    return [(f * (b['xb1'][which] - d), 0.0) for d in b.get('bolt_d_by', {}).get(which, b['bolt_d'])]


@functools.lru_cache(None)
def cam_bracket_part(which):
    """Bent 5052 .187 two-bend open-L bracket, built front-oriented (x > 0); the rear one (longer flange) is turned 180 deg about Z in cam_bracket."""
    b = P.CAM_BRACKET; g = _cam_geom(which); t, ri = g['t'], g['ri']; z0 = P.TOP_Z; C1, C2 = g['C1'], g['C2']; u = g['u']; hw = b['w'] / 2; ro = ri + t
    xa = g['xb1'] - b['flange']                                          # rev 5.2g: same part front / rear, only its position on the cap differs
    m1 = -math.pi / 4; m2 = (math.pi + g['a2']) / 2
    pl = cq.Plane(origin=(0, hw, 0), xDir=(1, 0, 0), normal=(0, -1, 0))
    Pi2, Po2, Lp = g['Pi2'], g['Po2'], g['Lp']
    wp = (cq.Workplane(pl).moveTo(xa, z0).lineTo(C1[0], z0)
          .threePointArc((C1[0] + ro * math.cos(m1), C1[1] + ro * math.sin(m1)), (C1[0] + ro, C1[1]))
          .lineTo(C1[0] + ro, C2[1])
          .threePointArc((C2[0] + ri * math.cos(m2), C2[1] + ri * math.sin(m2)), tuple(Pi2))
          .lineTo(*(Pi2 + Lp * u)).lineTo(*(Po2 + Lp * u)).lineTo(*Po2)
          .threePointArc((C2[0] + ro * math.cos(m2), C2[1] + ro * math.sin(m2)), (C1[0] + ri, C2[1]))
          .lineTo(C1[0] + ri, C1[1])
          .threePointArc((C1[0] + ri * math.cos(m1), C1[1] + ri * math.sin(m1)), (C1[0], z0 + t))
          .lineTo(xa, z0 + t).close().extrude(b['w']))
    s = wp.val()
    # frame of the FRONT-oriented part (which = geometry, face +1)
    o2 = Pi2 + b['s_c'] * u + b['h_so'] * g['n']; o = _np.array([o2[0], 0.0, o2[1]]); n3 = _np.array([g['n'][0], 0.0, g['n'][1]])
    o_, xl, yl, zl = _frame(o, n3, (0, 1, 0))
    # rev 5.2f (user): largest window behind the board that keeps the 4 M2 slot pads + a frame, open to the plate's free end (cable drops in):
    #   slot |x| <= win_slot from y -win_band to past the end + band |x| <= win_band_x, |y| <= win_band (frame coords: x = width, y = up the plate)
    q = P.VCAM_BOARD['hole_pitch'] / 2; ws, wb, wbx = b['win_slot'], b['win_band'], b['win_band_x']; zc_ = -b['h_so']
    for (xa_, xb_, ya_, yb_) in ((-ws, hw + 5.0, -wb, g['Lp'] + 5.0), (-wbx, hw + 5.0, -wb, wb)):      # rev 5.2h (user): OPEN L again: window + the whole free corner (+x, +y) cut away
        s = s.cut(_place(box(xa_, xb_, ya_, yb_, zc_ - 10.0, zc_ + 10.0), o_, xl, yl, zl))
    q2 = P.VCAM_BOARD.get('hole_pitch2', P.VCAM_BOARD['hole_pitch']) / 2; q1 = P.VCAM_BOARD['hole_pitch'] / 2
    for x, y in cam_corners(which):                                       # rev 5.2: diagonal slot from the 28-square to the 34-square hole (ELP board has both)
        for k in range(0, 7):
            f_ = (q2 + (q1 - q2) * k / 6) / q1
            p_ = o_ + xl * x * f_ + yl * y * f_
            s = s.cut(cyl(tuple(p_ + zl * 2.0), tuple(-zl), b['m2'], 40.0))
    bd = b.get('bolt_d_by', {}).get(which, b['bolt_d']); tdeg = P.CAMS[which]['tilt']
    s = cut_holes(s, [((g['xb1'] - d, 0.0, z0), 'Z', P.CLR[4]) for d in bd])      # rev 5.2g: both round
    s, corners = round_internal(s.clean(), t)
    BA = bend_allowance(t)
    meta = dict(bends=[('flange -> wall (90)', t, C2[1] - z0), (f'wall -> camera plate ({tdeg:.0f})', t, Lp + t), ('flange', t, b['flange'] + t)],
                holes=[('board M2', b['m2'], b['s_c'] - q - P.VCAM_BOARD['hole_d'] / 2 + (tdeg / 90) * BA / 2), ('board window (bottom edge)', 2 * wbx, b['s_c'] - wb + (tdeg / 90) * BA / 2), ('flange M4', P.CLR[4], min(bd) - P.CLR[4] / 2 + BA / 2)],
                taps=[], t=t, corners=corners)
    return s, meta


@functools.lru_cache(None)
def cam_bracket_strip_part():
    """rev 5.2u (part consolidation 2a, coordinator-approved): the front and rear brackets joined into ONE 5052 .187 strip, 4 bends: the two flanges
    on the cap (front from x -9.63, rear to x -14.37) are bridged into one continuous flange; each end bends 90 up then 40 out. Same 4 x M4 into the cap PEMs."""
    b = P.CAM_BRACKET; hw = b['w'] / 2; t = b['t']; z0 = P.TOP_Z
    f, mf = cam_bracket_part('top'); r, mr = cam_bracket_part('rear')
    r = r.rotate((0, 0, 0), (0, 0, 1), 180)
    xa_f = b['xb1']['top'] - b['flange']; xa_r = -(b['xb1']['rear'] - b['flange'])
    s = f.fuse(r).fuse(box(xa_r - 1.0, xa_f + 1.0, -hw, hw, z0, z0 + t)).clean()
    s = cut_holes(s, [((x, y, z0), 'Z', P.CLR[4]) for w_ in ('top', 'rear') for x, y in cam_bolts(w_)])   # rev 5.2v: re-cut all 4 M4 after the bridge (the front -2.63 hole sits under the bridge since the wall moved +5.1)
    L = b['xb1']['top'] + b['xb1']['rear']
    meta = dict(mf, bends=[('front: ' + n, tb, fl) for n, tb, fl in mf['bends'][:2]] + [('rear: ' + n, tb, fl) for n, tb, fl in mr['bends'][:2]] + [('shared flange', t, L + t)],
                holes=mf['holes'] + mr['holes'], corners=mf.get('corners'))
    return s, meta


def cam_bracket_strip():
    return cam_bracket_strip_part()[0]


def cam_bracket_front():
    return cam_bracket_part('top')


def cam_bracket(which):
    s, _ = cam_bracket_part(which)
    return s if P.CAMS[which]['face'] > 0 else s.rotate((0, 0, 0), (0, 0, 1), 180)


# ------------------------------------------------------------------ rev 5.1c: rear e-stop (Schneider XB5AS8442 STEP) on a bent 5052 .250 bracket
def _estop_geom():
    e = P.ESTOP_REAR; t, ri = e['t'], P.SHEET[e['t']]['ri']; a = math.radians(e['tilt'])
    xf = P.XB - 0.0                                  # flange front face on the upright back face
    C1 = _np.array([xf - t - ri, e['z1']]); C2 = _np.array([e['x2'], e['z1']])
    ang2 = math.pi / 2 + a                           # end angle of bend 2 (from straight up, sweeping toward -x then down)
    Po2 = C2 + (ri + t) * _np.array([math.cos(ang2), math.sin(ang2)]); Pi2 = C2 + ri * _np.array([math.cos(ang2), math.sin(ang2)])
    d = _np.array([math.cos(ang2 + math.pi / 2), math.sin(ang2 + math.pi / 2)])       # plate direction (down-back)
    n = _np.array([math.cos(ang2), math.sin(ang2)])                                    # plate upper-face normal (up-back)
    c = Po2 + e['s'] * d
    return dict(t=t, ri=ri, xf=xf, C1=C1, C2=C2, Po2=Po2, Pi2=Pi2, d=d, n=n, c=c, Lp=e['s'] + e['lp_extra'], ang2=ang2)


@functools.lru_cache(None)
def estop_bracket():
    e = P.ESTOP_REAR; g = _estop_geom(); t, ri = g['t'], g['ri']; xf = g['xf']; C1, C2 = g['C1'], g['C2']; ro = ri + t
    m1 = math.radians(45.0); m2 = (math.pi / 2 + g['ang2']) / 2
    pl = cq.Plane(origin=(0, e['y'] + e['w'] / 2, 0), xDir=(1, 0, 0), normal=(0, -1, 0))   # local (x, y) = world (X, Z), extrude toward -Y
    wp = (cq.Workplane(pl).moveTo(xf, e['z0']).lineTo(xf, C1[1])
          .threePointArc((C1[0] + ro * math.cos(m1), C1[1] + ro * math.sin(m1)), (C1[0], C1[1] + ro))
          .lineTo(C2[0], C2[1] + ro)
          .threePointArc((C2[0] + ro * math.cos(m2), C2[1] + ro * math.sin(m2)), tuple(g['Po2']))
          .lineTo(*(g['Po2'] + g['Lp'] * g['d'])).lineTo(*(g['Pi2'] + g['Lp'] * g['d'])).lineTo(*g['Pi2'])
          .threePointArc((C2[0] + ri * math.cos(m2), C2[1] + ri * math.sin(m2)), (C2[0], C2[1] + ri))
          .lineTo(C1[0], C1[1] + ri)
          .threePointArc((C1[0] + ri * math.cos(m1), C1[1] + ri * math.sin(m1)), (xf - t, C1[1]))
          .lineTo(xf - t, e['z0']).close().extrude(e['w']))
    s = wp.val()
    s = cut_holes(s, [((xf, e['bolt_y'], z), 'X', P.CLR[8]) for z in e['bolts_z']])
    cs_ = getattr(P, 'COAX_SADDLES', None)
    if cs_ and cs_.get('screw'):                                                         # rev 5.2x (DFA S24): round d3.4 for the saddle M3 (was the zip-tie slot)
        s = s.cut(*[cyl((xf - t - 1.0, cs_['screw']['y'], zs + dz), 'X', P.CLR[3], t + 2.0) for zs in cs_['z'] for dz in cs_['screw'].get('dz', (0.0,))])   # bounded to the flange (no stray hole in the 45 deg plate)
    if cs_ and cs_.get('slot'):                                                          # rev 5.2n: laser tie slots for the coax saddles (round ends)
        y0, y1, h = cs_['slot']; r = (y1 - y0) / 2
        for zs in cs_['z']:
            sl = box(xf - t - 1, xf + 1, y0, y1, zs - h / 2 + r, zs + h / 2 - r)
            for zz in (zs - h / 2 + r, zs + h / 2 - r):
                sl = sl.fuse(cyl((xf - t - 1, (y0 + y1) / 2, zz), 'X', 2 * r, t + 2))
            s = s.cut(sl)
    c3 = _np.array([g['c'][0], e['y'], g['c'][1]]); n3 = _np.array([g['n'][0], 0, g['n'][1]])
    s = s.cut(cyl(tuple(c3 + n3 * 5), tuple(-n3), e['hole_d'], 20.0))
    s, corners = round_internal(s.clean(), t)
    BA = bend_allowance(t)
    meta = dict(bends=[('flange -> arm (90)', t, e['z1'] - e['z0'] + t), ('arm -> e-stop plate (45)', t, g['Lp'] + t)],
                holes=[('e-stop d22.4', e['hole_d'], e['s'] - e['hole_d'] / 2 + 0.5 * BA / 2), ('flange M8 (top)', P.CLR[8], e['z1'] - max(e['bolts_z']) - P.CLR[8] / 2 + BA / 2)]
                      + ([('coax tie slot 3 x 5.4 (top)', 3.0, e['z1'] - max(P.COAX_SADDLES['z']) - P.COAX_SADDLES['slot'][2] / 2 + BA / 2)] if getattr(P, 'COAX_SADDLES', {}).get('slot') else [])
                      + ([('coax saddle M3 d3.4 (top)', P.CLR[3], e['z1'] - max(P.COAX_SADDLES['z']) - max(P.COAX_SADDLES['screw'].get('dz', (0.0,))) - P.CLR[3] / 2 + BA / 2)] if getattr(P, 'COAX_SADDLES', {}).get('screw') else []),
                taps=[], t=t, corners=corners)
    return s, meta


@functools.lru_cache(None)
def estop_rear():
    """COMOK ZB2-BE102C (model from listing drawing, vendor_models/estop/B07MJPRMRL), placed: local +z along the up-back normal, panel front on the bracket plate's upper face."""
    e = P.ESTOP_REAR; g = _estop_geom()
    shp = cq.importers.importStep(os.path.join(P.HERE, e['step'])).val()
    n3 = _np.array([g['n'][0], 0.0, g['n'][1]]); c3 = _np.array([g['c'][0], e['y'], g['c'][1]])
    o = c3 - n3 * e['panel_z']
    return _place(shp, o, _np.array([0.0, 1.0, 0.0]), _np.cross(n3, [0.0, 1.0, 0.0]), n3)


def estop_rear_split():
    """(red head, chrome bezel + black block, yellow ring) of the placed listing model (solid order fixed by make_model.py)."""
    sol = estop_rear().Solids()
    return sol[0], cq.Compound.makeCompound(sol[1:3]), sol[3]


def estop_point(h=None):
    """point on the e-stop axis h mm in front of the panel (default: head top)."""
    e = P.ESTOP_REAR; g = _estop_geom(); h = e['head_top'] if h is None else h
    return _np.array([g['c'][0] + g['n'][0] * h, e['y'], g['c'][1] + g['n'][1] * h])


# ------------------------------------------------------------------ rev 5.2g: draw-wire height sensor (model from listing drawing) + 2 bent 5052 brackets
def dw_top():
    return getattr(P, 'DW_TOP', None)


def dw_box_z0():
    """underside of the sensor body as drawn (rev 5.2x top mount: the body is upside down, this is its WIRE-GUIDE face, z_gap over the bracket foot)."""
    t_ = dw_top()
    if t_:
        return P.TOP_Z + t_['t'] + t_['z_gap']
    d = P.DRAW_WIRE; return P.PLATE_TOP_Z + P.DW_BODY['shelf_gap'] + d['base']['t']


def dw_body_holes():
    """world (x, y) of the 2 bottom-face M5 (drawing C 28 apart, H 18 from the back face)."""
    b = P.DW_BODY; t_ = dw_top()
    if t_:
        return [(t_['xd'] + sx * b['holes_c'] / 2, t_['yf'] - b['d'] + b['holes_h']) for sx in (-1, 1)]
    yb = b['yf'] - b['d'] + b['holes_h']
    return [(b['xd'] + sx * b['holes_c'] / 2, yb) for sx in (-1, 1)]


def drawwire_body():
    """CALT CWP-S1000-type draw-wire sensor (Amazon B0FR4M12NF), MODEL FROM LISTING DRAWING (see params DW_BODY)."""
    b = P.DW_BODY; z0 = dw_box_z0()
    if dw_top():                                                                          # rev 5.2x: upside down on the cap
        t_ = dw_top(); xd, yf = t_['xd'], t_['yf']; yb = yf - b['d']; zc = z0 + b['h'] / 2
        s = box(xd - b['w'] / 2, xd + b['w'] / 2, yb, yf, z0, z0 + b['h'])
        s = s.fuse(cyl((xd, yb, zc), (0, -1, 0), b['pot_d'], b['pot_l']))
        gd, gb = b.get('gland', (8.0, 6.0))                                               # rev 5.3c: drawing boss d10.5, ~8 from the can's back end
        s = s.fuse(cyl((xd, yb - b['pot_l'] + gb, zc + b['pot_d'] / 2 - 2.0), (0, 0, 1), gd, 8.0))   # cable gland (now on top; real clock position varies unit to unit)
        xw, yw = P.DRAW_WIRE['xc'], P.DRAW_WIRE['yc']; z = z0
        for d_, l_ in b['tube']:                                                          # wire guide pointing DOWN through the foot + cap (rev 5.3c: d13.5 x 20 fixed tube)
            s = s.fuse(cyl((xw, yw, z - l_), 'Z', d_, l_)); z -= l_
        hl = [((x, y, z0 + b['h']), 'Z', 4.2) for x, y in dw_body_holes()]               # M5 tapped, in the (upward) mounting face
        sh = b.get('side_holes')
        if sh:                                                                            # rev 5.3c: alternate face, 2 x M5 16 apart (drawing D / G), side away from the wire offset
            xs = xd - t_['exit_sign'] * b['w'] / 2
            s = s.cut(*[cyl((xs - t_['exit_sign'] * 0.01, yf - sh['from_front'], z0 + b['h'] - dz), (t_['exit_sign'], 0, 0), 4.2, 9.0) for dz in sh['dz']])   # blind, ~9 deep (drawing, scaled)
        return cut_holes(s, hl)
    xd, yf = b['xd'], b['yf']; yb = yf - b['d']; zc = z0 + b['h'] / 2
    s = box(xd - b['w'] / 2, xd + b['w'] / 2, yb, yf, z0, z0 + b['h'])
    s = s.fuse(cyl((xd, yb, zc), (0, -1, 0), b['pot_d'], b['pot_l']))                       # pot housing on the drum axis, out the back
    s = s.fuse(cyl((xd, yb - b['pot_l'] + 6.0, zc - b['pot_d'] / 2 + 2.0), (0, 0, -1), 8.0, 8.0))   # cable gland (drawing: bottom of the pot housing, rear end)
    xw, yw = P.DRAW_WIRE['xc'], P.DRAW_WIRE['yc']; z = z0 + b['h']
    for d_, l_ in b['tube']:                                                              # wire guide: d10 sleeve + d8 nose, top at A above the mounting face
        s = s.fuse(cyl((xw, yw, z), 'Z', d_, l_)); z += l_
    s = cut_holes(s, [((x, y, z0), 'Z', 4.2) for x, y in dw_body_holes()])               # M5 tapped (drawn at the tap drill)
    return s


def dw_exit():
    b = P.DW_BODY
    if dw_top():
        return (P.DRAW_WIRE['xc'], P.DRAW_WIRE['yc'], dw_box_z0() - sum(l_ for d_, l_ in b['tube']) - b.get('fitting', (0, 0))[1])   # rev 5.3c: = the retracted end fitting's lower end (zero extension)
    return (P.DRAW_WIRE['xc'], P.DRAW_WIRE['yc'], P.PLATE_TOP_Z + b['shelf_gap'] + P.DRAW_WIRE['base']['t'] + b['A'])


def dw_clamp_z(zc):
    return zc + P.DRAW_WIRE['clamp']['dz_arm']


def drawwire_wire(zc):
    x, y, z0 = dw_exit()
    if dw_top():                                                         # rev 5.2x: wire goes UP from the ring on top of the clamp arm
        z1 = dw_clamp_z(zc) + P.DRAW_WIRE['clamp']['t'] + 6.0
        w_ = cyl((x, y, z1), 'Z', P.DRAW_WIRE['wire_d'], z0 - z1)
        fd, fl = P.DW_BODY.get('fitting', (0, 0))
        if fl:                                                           # rev 5.3c: brass end fitting d10 x 26 rides on the wire end (attachment to the clamp UNVERIFIED: measure on arrival); wire from its top to the tube end
            w_ = cyl((x, y, z1 + fl), 'Z', P.DRAW_WIRE['wire_d'], z0 - z1).fuse(cyl((x, y, z1), 'Z', fd, fl))
        return w_
    z1 = dw_clamp_z(zc) - 6.0                                            # rev 5.2c (gaps audit): wire ends at its end ring, 1 mm below the M4 head (no touch)
    return cyl((x, y, z0), 'Z', P.DRAW_WIRE['wire_d'], z1 - z0)


@functools.lru_cache(None)
def dw_top_bracket():
    """rev 5.2x: ONE 5052 .187 C bracket on the cap: foot (2 x M4 PEM at +-32, outside the body; d11 guide hole) -> leg at y 72.5..77.25 (trapezoid
    76 -> 40 wide) -> top flange over the body (2 x d5.5 for the M5 into the sensor). Both bends toward -y (same direction)."""
    t_ = dw_top(); t = t_['t']; ri = P.SHEET[t]['ri']; b = P.DW_BODY
    yi = t_['yf'] + t_['leg_gap']; yo = yi + t                                   # leg inner / outer face
    zf0 = P.TOP_Z; zfu = dw_box_z0() + b['h']                                     # foot underside / flange underside (= body top)
    (fx0, fx1), (gx0, gx1) = t_['foot']['x'], t_['flange']['x']
    foot = box(fx0, fx1, t_['foot']['y0'], yi - ri, zf0, zf0 + t)
    fl = box(gx0, gx1, t_['flange']['y0'], yi - ri, zfu, zfu + t)
    za, zb_ = zf0 + t + ri, zfu - ri
    leg = poly_prism([(fx0, za), (fx1, za), (gx1, zb_), (gx0, zb_)], 'XZ', yi, t)
    b1 = bend((fx0, yi - ri, zf0 + t + ri), (1, 0, 0), (0, 0, -1), (0, 1, 0), ri, t, fx1 - fx0)
    b2 = bend((gx0, yi - ri, zfu - ri), (1, 0, 0), (0, 0, 1), (0, 1, 0), ri, t, gx1 - gx0)
    s = fuse(foot, fl, leg, b1, b2)
    holes = [((x, y, zf0), 'Z', P.CLR[4]) for x, y in t_['foot']['pem']]
    holes += [((P.DRAW_WIRE['xc'], P.DRAW_WIRE['yc'], zf0), 'Z', t_['hole'])]
    holes += [((x, y, zfu), 'Z', P.CLR[5]) for x, y in dw_body_holes()]
    s = cut_holes(s, holes)
    s, corners = round_internal(s.clean(), t)
    BA = bend_allowance(t); ft = yi - ri                                           # flat ends at the bends
    meta = dict(bends=[('leg -> foot', t, yo - t_['foot']['y0']), ('leg -> top flange', t, yo - t_['flange']['y0'])],
                holes=[('foot M4', P.CLR[4], ft - t_['foot']['pem'][0][1] - P.CLR[4] / 2 + BA / 2), (f'guide d{t_["hole"]:g}', t_['hole'], ft - P.DRAW_WIRE['yc'] - t_['hole'] / 2 + BA / 2),
                       ('flange M5', P.CLR[5], ft - dw_body_holes()[0][1] - P.CLR[5] / 2 + BA / 2)], taps=[], t=t, corners=corners)
    return s, meta


@functools.lru_cache(None)
def dw_base_bracket():
    """rev 5.2g: L in 5052 .187: flange on the +Y upright inner face (y 60), shelf toward -Y raised shelf_gap over the base plate (screw heads under it)."""
    d = P.DRAW_WIRE; b = d['base']; t, ri = b['t'], P.SHEET[b['t']]['ri']; x0, x1 = b['x']; yf = P.Y_IN
    zs = P.PLATE_TOP_Z + P.DW_BODY['shelf_gap']                     # shelf underside
    ztop = max(z for x, z in b['bolts']) + 12.0
    fl = box(x0, x1, yf - t, yf, zs + t + ri, ztop)
    sh = box(x0, x1, b['y0'], yf - t - ri, zs, zs + t)
    if b.get('motor_notch'):                                        # rev 5.2p: clear the motor (screw line +3.81 in y)
        xn, yn = b['motor_notch']; sh = sh.cut(box(xn, x1 + 1, b['y0'] - 1, yn, zs - 1, zs + t + 1))
    bd = bend((x0, yf - t - ri, zs + t + ri), (1, 0, 0), (0, 0, -1), (0, 1, 0), ri, t, x1 - x0)
    s = fuse(fl, sh, bd)
    holes = [((x, yf, z), 'Y', P.CLR[8]) for x, z in b['bolts']]
    holes += [((x, y, zs), 'Z', P.CLR[5]) for x, y in dw_body_holes()]                 # d5.3: M5 LHCS up into the sensor's own threads
    s = cut_holes(s, holes)
    s, corners = round_internal(s.clean(), t)
    BA = bend_allowance(t)
    meta = dict(bends=[('flange -> shelf', t, ztop - zs)], holes=[('M8 flange', P.CLR[8], (b['bolts'][0][1] - zs) - P.CLR[8] / 2 - t - ri + BA / 2),
                ('sensor M5', P.CLR[5], (yf - t - ri) - max(y for x, y in dw_body_holes()) - P.CLR[5] / 2 + BA / 2)], taps=[], t=t, corners=corners)
    return s, meta


@functools.lru_cache(None)
def dw_clamp0():
    """carriage coordinates (dz from the bar top): flange on the web's back face, bend at its bottom, plate toward -x to the wire axis."""
    d = P.DRAW_WIRE; c = d['clamp']; t, ri = c['t'], P.SHEET[c['t']]['ri']; xw = P.PLATE_FRONT_X - P.T_CARR       # web back face
    y0, y1 = c['y']; za = c['dz_arm']                       # arm underside
    fl = box(xw - t, xw, y0, y1, za + t + ri, c['dz_top'])
    bd = bend((xw - t - ri, y0, za + t + ri), (0, 1, 0), (1, 0, 0), (0, 0, -1), ri, t, y1 - y0)
    ty0, ty1 = c['tongue_y']; xa = d['xc'] - 9.0
    pts = [(xw - t - ri, y0), (xw - t - ri, y1), (xw - 35.0, y1), (d['xc'] + 12.0, ty1), (xa, ty1), (xa, ty0), (d['xc'] + 12.0, ty0), (xw - 35.0, y0)]
    arm = poly_prism(pts, 'XY', za, t)
    s = fuse(fl, bd, arm)
    holes = [((xw, c.get('hole_y', (y0 + y1) / 2), z), 'X', P.PRETAP[4]) for z in c['holes_dz']]
    holes.append(((d['xc'], d['yc'], za), 'Z', P.PRETAP[4]))
    s = cut_holes(s, holes)
    s, corners = round_internal(s.clean(), t)
    meta = dict(bends=[('flange -> arm', t, c['dz_top'] - za)], holes=[(f'web M4 tap dz{z:.0f}', P.PRETAP[4], _edge_to_cl(z - (za + t + ri), P.PRETAP[4], t)) for z in c['holes_dz']],   # rev 5.2s (DFM audit B5): taps now in the hole-to-bend rule
                taps=[('web M4', 4, t)] * 2 + [('wire end M4', 4, t)], t=t, corners=corners)
    return s, meta


# ------------------------------------------------------------------ rev 5.2: carriage stereo camera (Waveshare OS02G10) + relay-board spot
def _stereo_geom():
    b = P.STEREO_BR; t, ri = b['t'], P.SHEET[b['t']]['ri']; tl = math.radians(P.STEREO['tilt']); xf = P.BAR_X0 + P.BAR_W
    C2 = _np.array([xf + t + ri, b['zb']]); a2 = math.pi - tl
    Pi2 = C2 + ri * _np.array([math.cos(a2), math.sin(a2)]); Po2 = C2 + (ri + t) * _np.array([math.cos(a2), math.sin(a2)])
    u = _np.array([math.sin(tl), math.cos(tl)]); n = _np.array([math.cos(tl), -math.sin(tl)])
    return dict(xf=xf, t=t, ri=ri, C2=C2, a2=a2, Pi2=Pi2, Po2=Po2, u=u, n=n, Lp=b['s_c'] + P.STEREO['board'][1] / 2 + 4.0)


def stereo_frame0():
    """carriage coordinates: origin = centre of the board back, z = view direction, x = +Y (image horizontal), y = image up."""
    b = P.STEREO_BR; g = _stereo_geom(); o2 = g['Pi2'] + b['s_c'] * g['u'] + b['h_so'] * g['n']   # board back face h_so in front of the plate
    return _frame(_np.array([o2[0], 0.0, o2[1]]), _np.array([g['n'][0], 0.0, g['n'][1]]), (0, 1, 0))


def stereo_corners():
    hx, hy = P.STEREO['holes'][0] / 2, P.STEREO['holes'][1] / 2
    return [(-hx, -hy), (hx, -hy), (-hx, hy)]                            # 3 of 4: the (+Y end, top) corner is free (USB-C behind the top middle)


def stereo_lenses0():
    """lens front centres (carriage coords) of the left / right lens."""
    o, xl, yl, zl = stereo_frame0(); c = P.STEREO
    return {k: o + xl * sx * c['lens_dx'] + zl * c['lens_front'] for k, sx in (('L', 1), ('R', -1))}


def stereo_board0():
    c = P.STEREO; b = P.STEREO_BR; L, W, T = c['board']; hs, hh = c['holder']
    s = box(-L / 2, L / 2, -W / 2, W / 2, 0.0, T)
    s = cut_holes(s, [((x, y, -1.0), 'Z', c['hole_d']) for x in (-c['holes'][0] / 2, c['holes'][0] / 2) for y in (-c['holes'][1] / 2, c['holes'][1] / 2)])
    for sx in (-1, 1):
        s = s.fuse(box(sx * c['lens_dx'] - hs / 2, sx * c['lens_dx'] + hs / 2, -hs / 2, hs / 2, T, T + hh))
        s = s.fuse(cyl((sx * c['lens_dx'], 0, T + hh), 'Z', c['barrel'], c['lens_front'] - T - hh))
    uw, uh, ul = c['usb']; ye = c['usb_edge'] * (W / 2 - 4.0)
    s = s.fuse(box(-uw / 2, uw / 2, ye - uh / 2, ye + uh / 2, -ul, 0.0))           # USB-C receptacle on the BACK face, centred, near the top long edge
    s = s.fuse(box(-6.0, 6.0, ye - 4.0, ye + 6.0, -ul - 15.0, -ul))               # right-angle plug + lead envelope (cable leaves behind)
    for x, y in stereo_corners():
        s = s.fuse(cyl((x, y, -b['h_so']), 'Z', b['standoff'][0], b['h_so']))     # M3 x 15 M-F hex standoffs
    return _place(s, *stereo_frame0())


@functools.lru_cache(None)
def stereo_bracket0():
    b = P.STEREO_BR; g = _stereo_geom(); t, ri = g['t'], g['ri']; ro = ri + t; C2 = g['C2']; xf = g['xf']; u = g['u']
    wid = b['w'] or (P.STEREO['board'][0] + 10.0); hw = wid / 2
    m2 = (math.pi + g['a2']) / 2; Pi2, Po2, Lp = g['Pi2'], g['Po2'], g['Lp']
    pl = cq.Plane(origin=(0, hw, 0), xDir=(1, 0, 0), normal=(0, -1, 0))
    wp = (cq.Workplane(pl).moveTo(xf, b['z0']).lineTo(xf + t, b['z0']).lineTo(xf + t, C2[1])
          .threePointArc((C2[0] + ri * math.cos(m2), C2[1] + ri * math.sin(m2)), tuple(Pi2))
          .lineTo(*(Pi2 + Lp * u)).lineTo(*(Po2 + Lp * u)).lineTo(*Po2)
          .threePointArc((C2[0] + ro * math.cos(m2), C2[1] + ro * math.sin(m2)), (xf, C2[1]))
          .close().extrude(wid))
    s = wp.val()
    o_, xl, yl, zl = stereo_frame0()
    hy = P.STEREO['holes'][1] / 2; s_cut = b['s_c'] - hy + 5.0; y0 = -hw + b['closed_w']
    uu = _np.array([u[0], 0, u[1]])
    cutter = _place(box(0, Lp + 10, y0, hw + 5, -10, 10), _np.array([Pi2[0] + s_cut * u[0], 0.0, Pi2[1] + s_cut * u[1]]), uu, _np.array([0, 1.0, 0]), _np.cross(uu, _np.array([0, 1.0, 0])))
    s = s.cut(cutter)
    for x, y in stereo_corners():                                         # SCS-tapped M3 for the M-F standoffs
        p_ = o_ + xl * x + yl * y
        s = s.cut(cyl(tuple(p_ + zl * 2.0), tuple(-zl), P.PRETAP[3], 40.0))
    s = cut_holes(s, [((xf, y, b['bolt_dz']), 'X', P.CLR[4]) for y in b['bolts_y']])
    s, corners = round_internal(s.clean(), t)
    BA = bend_allowance(t)
    meta = dict(bends=[('flange -> camera plate (30)', t, Lp + t)], holes=[('standoff M3 tap', P.PRETAP[3], b['s_c'] - hy - P.PRETAP[3] / 2 + (30 / 90) * BA / 2),
                ('flange M4', P.CLR[4], (b['zb'] - b['bolt_dz']) - P.CLR[4] / 2 + (30 / 90) * BA / 2)], taps=[('standoff M3', 3, t)] * 3, t=t, corners=corners)
    return s, meta


def relay_board0():
    """rev 5.2c: vertical on the -Y gusset's INNER face (|y| 121, beyond the carriage flange end), carriage coords; 4 x M3 x 10 M-F standoffs."""
    r = P.RELAY; lx, lz, ly = r['size']; side = r['side']; yi = side * P.YF_OUT
    y0, y1 = sorted((yi - side * r['standoff'], yi - side * (r['standoff'] + ly)))
    s = box(r['xc'] - lx / 2, r['xc'] + lx / 2, y0, y1, r['dzc'] - lz / 2, r['dzc'] + lz / 2)
    for dx, dz in r['holes']:
        s = s.fuse(cyl((r['xc'] + dx, yi, r['dzc'] + dz), (0, -side, 0), 5.5, r['standoff']))
    for dx, dz in r['holes']:                                            # rev 5.2x: F-F standoff thread (drawn at M3 minor 2.6), receiver of the gusset M3x10
        s = s.cut(cyl((r['xc'] + dx, yi, r['dzc'] + dz), (0, -side, 0), 2.6, r['standoff']))
    return s


def cable_clip(z):
    """rev 5.2h: printed quarter-turn T-slot cable clip on the +Y upright back face (x = XB), centred on its slot (y 80) at height z. Prints pad-down,
    no supports (the T-head is a plain block on the neck)."""
    c = P.CABLE_CLIPS; pw, ph, pt = c['pad']; hw, hl, ht = c['head']; y = c['y']
    s = box(P.XB - pt, P.XB, y - pw / 2, y + pw / 2, z - ph / 2, z + ph / 2)                                   # pad on the face
    s = s.fuse(cyl((P.XB - 0.01, y, z), 'X', hw, P.SLOT_LIP + 0.02))                                          # round neck (turns in the 8.13 opening)
    s = s.fuse(box(P.XB + P.SLOT_LIP, P.XB + P.SLOT_LIP + ht, y - hl / 2, y + hl / 2, z - hw / 2, z + hw / 2))  # head 14 x 7.4: in along the slot, turned 90 deg it hooks both lips
    s = s.cut(box(P.XB - pt - 1, P.XB + 1, y - c['tie_dy'] - c['tie'][1] / 2, y - c['tie_dy'] + c['tie'][1] / 2, z - c['tie'][0] / 2, z + c['tie'][0] / 2))
    s = s.cut(box(P.XB - pt - 1, P.XB + 1, y + c['tie_dy'] - c['tie'][1] / 2, y + c['tie_dy'] + c['tie'][1] / 2, z - c['tie'][0] / 2, z + c['tie'][0] / 2))
    return s


def cable_bundle():
    """reference: the <= 8 mm bundle on the clips (z from the motor-bracket web to the e-stop flange)."""
    c = P.CABLE_CLIPS; r = c['bundle_d'] / 2; x = P.XB - c['pad'][2] - r
    return cyl((x, c['y'], 260.0), 'Z', c['bundle_d'], 1150.0 - 260.0)


def side_clip(z):
    """rev 5.2n (user redesign): printed PETG clip base on the +Y upright's outer side face, 2 x M5 into T-nuts in both side slots, zip-tie tunnel
    along x through the base under the bundle. Prints face-down; the tunnel is a 5 mm bridge."""
    c = P.CABLE_CLIPS2; y0 = c['face_y']; w, h, t = c['base']; tw, th, tc = c['tunnel']
    s = box(-w / 2, w / 2, y0, y0 + t, z - h / 2, z + h / 2)
    s = s.fillet(c['fillet'], [e for e in s.Edges() if abs(e.tangentAt(0.5).y) > 0.99])   # rev 5.2p: the 4 corner edges (|| Y) really filleted (was silently skipped)
    s = cut_holes(s, [((x, y0, z + c['screw_dz']), 'Y', P.CLR[8]) for x in P.SIDE_SLOT_X])     # rev 5.2q: M8x16 SHCS into 40-3915 (T-nut rule; was M5)
    zt = z + c['tunnel_dz']; yt1 = y0 + t - tc; xe = c['tie_x']
    s = s.cut(box(-xe - th / 2, xe + th / 2, yt1 - th, yt1, zt - tw / 2, zt + tw / 2))                 # tunnel under the bundle (bridged)
    for sx in (-1, 1):                                                                              # exit slots up through the top wall
        s = s.cut(box(sx * xe - th / 2, sx * xe + th / 2, yt1 - th, y0 + t + 1, zt - tw / 2, zt + tw / 2))
    n_ = getattr(P, 'CLIP_C7_NUT', None)
    if n_:                                                                                          # rev 5.2x: C7 trough M3 nut pocket (DIN 934) + d3.4 blind hole
        R_ = n_['af'] / 2 / math.cos(math.radians(30)); yf = y0 + t
        pts = [V(n_['x'] + R_ * math.cos(math.radians(a)), yf + 0.01, z + n_.get('dz', 0.0) + R_ * math.sin(math.radians(a))) for a in range(0, 360, 60)]
        s = s.cut(cq.Solid.extrudeLinear(cq.Face.makeFromWires(cq.Wire.makePolygon(pts, close=True)), V(0, -(yf + 0.01 - n_['y_pocket']), 0)))
        s = s.cut(cyl((n_['x'], n_['y_pocket'] + 0.01, z + n_.get('dz', 0.0)), (0, -1, 0), n_['d'], n_['y_pocket'] + 0.01 - n_['y_hole']))
    return s


def side_tie(z):
    """reference zip tie (4.8 x 1.3) on one clip: through the tunnel and round the bundle."""
    c = P.CABLE_CLIPS2; y0 = c['face_y']; w, h, t = c['base']; tw, th, tc = c['tunnel']; bw, bh = c['bundle']; tt = c['tie'][1]
    zt = z + c['tunnel_dz']; ya = y0 + t - tc - th / 2 - tt / 2; yb = y0 + t + bh + tt
    xo = c['tie_x'] + tt / 2
    outer = box(-xo, xo, ya, yb, zt - c['tie'][0] / 2, zt + c['tie'][0] / 2)
    inner = box(-xo + tt, xo - tt, ya + tt, yb - tt, zt - 5, zt + 5)
    return outer.cut(inner)


def side_bundle():
    """reference: the fixed-column bundle on the side clips (24 x 10 envelope, x -12..12)."""
    c = P.CABLE_CLIPS2; w, h = c['bundle']; y0 = c['face_y'] + c['base'][2]
    return box(-w / 2, w / 2, y0, y0 + h, 275.0, 1170.0)


def tie_holder(z):
    """rev 5.3c (user): printed PETG zip-tie holder on the +Y upright's BACK face (x -40): 5 thick plate x -45..-40, y 22..100, 44 tall; 2 x d9 for the
    M8x16 DIN 7984 at y 80 into 40-3915; one d6 tie hole along x at y 50, in the gap between the uprights (free on both sides). Prints flat."""
    c = P.TIE_HOLDERS; t = c['t']; (y0, y1) = c['y']; h = c['h']
    s = box(P.XB - t, P.XB, y0, y1, z - h / 2, z + h / 2)
    s = s.fillet(c['fillet'], [e for e in s.Edges() if abs(e.tangentAt(0.5).x) > 0.99])
    s = cut_holes(s, [((P.XB, c['screw_y'], z + dz), 'X', P.CLR[8]) for dz in c['screw_dz']] + [((P.XB, c['hole_y'], z), 'X', c['hole_d'])])
    return s


def tie_ref(z):
    """reference zip tie (4.8 x 1.3) on one holder: through the d6 hole, round the plate's inboard edge (y 22) and the bundle in front."""
    c = P.TIE_HOLDERS; t = c['t']; tw, tt = c['tie']; bx, by = c['bundle']['x'], c['bundle']['y']
    xa, xb_ = P.XB - t - tt, bx[1] + tt
    ya, yb = c['y'][0] - tt, c['hole_y'] + tt / 2
    outer = box(xa, xb_, ya, yb, z - tw / 2, z + tw / 2)
    return outer.cut(box(xa + tt, xb_ - tt, ya + tt, yb - tt, z - tw, z + tw))


def tie_bundle():
    """reference: the fixed-column bundle (LED, 2 x camera USB, e-stop, 2 x LMR-195; 24 x 10 envelope) against the holders' front face, inside the column."""
    b = P.TIE_HOLDERS['bundle']
    return box(b['x'][0], b['x'][1], b['y'][0], b['y'][1], b['z'][0], b['z'][1])


def _hex_x(x0, y, z, af, depth, sign):
    """hex prism along X (pocket), across-flats af, from x0 going sign * depth."""
    R = af / 2 / math.cos(math.radians(30))
    pts = [V(x0, y + R * math.cos(math.radians(a)), z + R * math.sin(math.radians(a))) for a in range(0, 360, 60)]
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(cq.Wire.makePolygon(pts, close=True)), V(sign * depth, 0, 0))


def coax_saddle(z):
    """rev 5.2x (DFA S24, screws-only): CRADLE = cheek on the e-stop flange -x face (y 89..100, 5 thick, DIN 985 M3 hex pocket from its -x face) + a block over
    the flange edge (x arm_x0..XB, y 100..113) with the LOWER half seats of the two LMR-195 and a z-narrow groove in its +x face for the lid tongue.
    One M3x16 from the lid-leg side clamps lid leg + flange + cheek. Prints on its z face, no supports."""
    c = P.COAX_SADDLES
    if not c.get('screw'):
        return _coax_saddle_tie(z)
    k = c['screw']; t = P.ESTOP_REAR['t']; xf0 = P.XB - t; ye = P.ESTOP_REAR['y'] + P.ESTOP_REAR['w'] / 2
    hc = k.get('cheek_dz', 6.0)
    s = box(xf0 - k['cheek_t'], xf0, ye - 11.0, ye, z - hc, z + hc)                         # cheek (rev 5.3c: taller for the 2nd M3)
    s = s.fuse(box(c['arm_x0'], P.XB, ye, c['y'], z - 6.0, z + 6.0))                         # block over the edge
    for x in c['x']:
        s = s.cut(cyl((x, c['y'], z - 7.0), 'Z', c['od'] + 0.3, 14.0))                       # lower half seats
    tw, td = k['tongue']
    s = s.cut(box(P.XB - td - 0.2, P.XB + 0.1, ye + 0.8, c['y'] + 0.1, z - tw / 2 - 0.2, z + tw / 2 + 0.2))   # lid-tongue groove
    for dz in k.get('dz', (0.0,)):
        s = s.cut(cyl((xf0 - k['cheek_t'] - 1.0, k['y'], z + dz), 'X', P.CLR[3], k['cheek_t'] + 2.0))
        s = s.cut(_hex_x(xf0 - k['cheek_t'] - 0.01, k['y'], z + dz, P.M3_POCKET_AF, k['nut_depth'] + 0.01, 1))    # DIN 985 M3 pocket from the -x face (M3_POCKET_AF, cad/common/nut_pockets.py)
    return s


def coax_lid(z):
    """rev 5.2x: LID = bar over the coax (UPPER half seats) + a leg down the flange +x face (d3.4 for the M3) + a tongue into the cradle groove."""
    c = P.COAX_SADDLES; k = c['screw']; ye = P.ESTOP_REAR['y'] + P.ESTOP_REAR['w'] / 2; xl = P.XB + k['leg_t']
    s = box(c['arm_x0'], xl, c['y'], c['y'] + k['lid_t'], z - 6.0, z + 6.0)                  # bar
    s = s.fuse(box(P.XB, xl, ye - 11.0, c['y'] + k['lid_t'], z - k['leg_dz'], z + k['leg_dz']))   # leg
    tw, td = k['tongue']
    s = s.fuse(box(P.XB - td, P.XB + 0.01, ye + 1.0, c['y'], z - tw / 2, z + tw / 2))          # tongue
    for x in c['x']:
        s = s.cut(cyl((x, c['y'], z - 7.0), 'Z', c['od'] + 0.3, 14.0))
    return s.cut(*[cyl((P.XB - 1.0, k['y'], z + dz), 'X', P.CLR[3], k['leg_t'] + 2.0) for dz in k.get('dz', (0.0,))])


def _coax_saddle_tie(z):
    """rev 5.2n: printed PETG saddle hooked over the e-stop bracket flange's +Y edge (y 100, flange x XB-t..XB) above the upright top:
    a cheek on the flange's -x face (y 90..103) + a cap over the edge, an arm out to y 112 with two half-round seats for the LMR-195 at x -52 / -46, y 113.
    Retention: ONE zip tie through the flange's laser slot (y 93..96) and the matching cheek slot, round the arm end and over both coax, back down the
    flange's +x face (free above z 1218: cap flange / C4 end there). Prints on its z face, no supports."""
    c = P.COAX_SADDLES; t = P.ESTOP_REAR['t']; xf0, xf1 = P.XB - t, P.XB; ye = P.ESTOP_REAR['y'] + P.ESTOP_REAR['w'] / 2
    s = box(xf0 - 2.5, xf1 + 0.0, ye - 10.0, ye + 3.0, z - 6.0, z + 6.0)                     # cheek + cap round the edge
    s = s.cut(box(xf0 - 0.1, xf1 + 0.1, ye - 10.5, ye + 0.05, z - 7.0, z + 7.0))            # edge slot (flange 4.75 + 0.15)
    s = s.fuse(box(c['arm_x0'], xf0 - 2.5 + 0.01, ye, c['y'] - 1.0, z - 6.0, z + 6.0))      # arm under the coax
    for x in c['x']:
        s = s.cut(cyl((x, c['y'], z - 7.0), 'Z', c['od'] + 0.3, 14.0))
    y0, y1, h = c['slot']
    s = s.cut(box(xf0 - 3.0, xf0 + 0.1, y0, y1, z - h / 2, z + h / 2))                       # cheek tie slot, in line with the flange slot
    return s


def saddle_tie(z):
    """reference zip tie (4.8 x 1.3) of one coax saddle: flange slot -> under the arm root -> round the arm end -> over the coax -> down the +x face."""
    c = P.COAX_SADDLES; y0, y1, h = c['slot']; tt = 1.3; ym = (y0 + y1) / 2
    xo0, xo1 = c['arm_x0'] - tt - 0.1, P.XB + tt + 0.1; yt = c['y'] + c['od'] / 2 + tt + 0.1
    outer = box(xo0, xo1, ym - tt / 2, yt, z - 2.4, z + 2.4)
    inner = box(xo0 + tt, xo1 - tt, ym + tt / 2, yt - tt, z - 5, z + 5)
    head = box(xo1 - 0.01, xo1 + 5.0, 104.0, 112.0, z - 3.5, z + 3.5)       # rev 5.2o (column_v2): tie HEAD on the +x run (x > -40), away from the C3 bezel (x -58)
    return outer.cut(inner).fuse(head)


def estop_ring_printed():
    """2026-11-28 (user): printed yellow PETG e-stop ring, the vendor ring's placement trimmed to OD ESTOP_RING_PRINT['od'] (d22 bore, 1.0 thick), clamped by the e-stop's own panel nut."""
    g = _estop_geom(); e = P.ESTOP_REAR; rg = estop_rear_split()[2]
    c3 = _np.array([g['c'][0], e['y'], g['c'][1]]); n3 = _np.array([g['n'][0], 0, g['n'][1]])
    return rg.intersect(cyl(tuple(c3 - n3 * 10.0), tuple(n3), P.ESTOP_RING_PRINT['od'], 20.0))


# ------------------------------------------------------------------ rev 5.2x (DFA M2): gusset nut keeper (printed PETG, carriage coordinates)
@functools.lru_cache(None)
def gus_keeper(side, col=0):
    """rev 5.2z: ONE BAR per GUS_BOLTS x column (col 0 = rear, 1 = front) on the carriage-flange INNER face, no rungs (the 5.2x ladder swept through the
    fixed column front panel C8a). 3 hex pockets each (DIN 985 M8, AF 13 + 0.3, flats toward +-x, 8.5 deep from the flange face), the +x flat open
    (the bar ends at that flat plane), wall 2.0 behind the -x flat, and a 2.0 back wall with d9.0 for the screw tip. Nuts go in first, the bar is held
    on the flange by hand, then its 3 M8 are driven from outside with one key. Captured by its own nuts (0.5 axial play). Handed: _L (+Y) and _R (-Y)
    are mirrors; rear and front bar of one side are the same part."""
    k = P.GUS_KEEPER; yi = side * (P.YF_OUT - P.T_CARR); dep = k['pocket'] + k['wall']
    ya, yb = sorted((yi, yi - side * dep))
    x = sorted({x for x, z in P.GUS_BOLTS})[col]; zs = sorted({z for x, z in P.GUS_BOLTS}); hf = k['af'] / 2
    x0, x1 = x - hf - k['wall_x'], x + hf
    if col == 0: assert x1 <= k['x_keepout'] + 1e-6 and x + hf + k['wall_x'] < 111.0, 'rear keeper bar crosses the column C8a keep-out'
    s = box(x0, x1, ya, yb, zs[0] - k['end_z'], zs[-1] + k['end_z'])
    L = k.get('lip')
    if L and (side, col) not in L.get('plain', ()):                                                                  # rev 5.3e-b: locating lip over the flange + gusset top edge (see params)
        zt = P.HORN_TOP; ztop = zt + L['cap']
        yf = side * P.YF_OUT                                               # flange outer face = gusset inner face
        yg = side * (P.YF_OUT + P.GUS_T + L['gap_y'])                      # inner face of the hanging lip
        ye = side * (P.YF_OUT + P.GUS_T + L['gap_y'] + L['lip'])           # outer face of the hanging lip
        assert zs[-1] + k['end_z'] < zt, 'keeper bar already reaches the flange top edge'
        xr = seat_x()[0] - P.GUS_RELIEF_W - P.GUS_RAMP                      # rev 5.3e-c: gusset top edge is at HORN_TOP only behind the ramp start
        xh = min(x1, xr); assert xh - x0 >= 10.0, 'keeper hook shorter than 10 mm'
        assert L['cap'] - L['gus_clear'] >= 1.6 and L['lip'] >= 1.2 and ya < yb
        s = s.fuse(box(x0, xh, ya, yb, zs[-1] + k['end_z'] - 0.01, ztop))                                   # neck up the flange inner face
        s = s.fuse(box(x0, xh, *sorted((yi - side * 0.01, yf)), zt, ztop))                                   # cap: rests on the flange top edge
        s = s.fuse(box(x0, xh, *sorted((yf - side * 0.01, ye)), zt + L['gus_clear'], ztop))                  # bridge over the gusset top, 1.0 of air
        s = s.fuse(box(x0, xh, *sorted((yg, ye)), zt - L['drop'], ztop)).clean()                             # lip down the gusset outer face
    R = hf / math.cos(math.radians(30)); tools = []
    yp = sorted((yi + side * 0.01, yi - side * k['pocket']))
    for z in zs:
        pts = [V(x + R * math.cos(math.radians(a)), yi + side * 0.01, z + R * math.sin(math.radians(a))) for a in range(30, 390, 60)]
        tools.append(cq.Solid.extrudeLinear(cq.Face.makeFromWires(cq.Wire.makePolygon(pts, close=True)), V(0, -side * (k['pocket'] + 0.01), 0)))
        tools.append(box(x, x1 + 0.5, yp[0], yp[1], z - R / 2, z + R / 2))          # the open +x flat (no zero-thickness skin on the bar face)
        tools.append(cyl((x, yi + side * 1.0, z), (0, -side, 0), P.CLR[8], dep + 2.0))
    return s.cut(*tools)
