"""Lift module assembly, rev 2 (two uprights), at a given crossbar-TOP height zc.
build(zc) -> list of Part.  Run:  python assembly.py [zc]  (exports STEP to out/)."""
import math
import os
import sys
from dataclasses import dataclass, field

import cadquery as cq

import params_lift as P
import lib
from lib import V, comp
import bought as B
import fab as F

# rev 5.1c (user rule): real-material colours. ALU = clear-anodised 80/20 + machined aluminium; ORANGE (name kept) = 5052 sheet (mill finish);
# STEEL = bright steel (rails, screw, blocks); DARK = black oxide fasteners / black bought parts; PRINT = white PETG
ALU, STEEL, BLACK, PRINT, GREEN, ORANGE, DARK = (0.80, 0.82, 0.86), (0.60, 0.62, 0.66), (0.13, 0.13, 0.14), (0.96, 0.96, 0.93), (0.60, 0.62, 0.66), (0.72, 0.74, 0.77), (0.12, 0.12, 0.13)
BLUE = (0.80, 0.82, 0.86)          # (jaw coupler hubs: aluminium)


@dataclass
class Part:
    name: str
    shape: object
    kind: str            # fab | print | buy | hw | ref
    color: tuple
    mass: float          # kg
    moving: bool = False
    item: str = ''
    meta: dict = field(default_factory=dict)


@dataclass
class Screw:
    spec: str
    pos: tuple
    out: tuple
    stack: float
    into: str                    # 'tnut' | 'tap:<depth>' | 'selftap'
    group: str
    moving: bool = False
    tnut: tuple = None


def vol_mass(shape, rho):
    return shape.Volume() * rho


def fixed_screws():
    s = []
    sup = P.SUP_SIDE; ch = -P.SUP_SIDE
    for sy in (-1, 1):
        yo_ = sy * (P.UPRIGHT_Y + P.UPR_DY / 2)
        for x, sy2, z in F.cap_flange_screws():
            if sy2 == sy:
                s.append(Screw('cap', (x, yo_ + sy * (P.T_CAP + P.C4_T), z), (0, sy, 0), P.T_CAP + P.C4_T, 'tnut', 'top cap flange -> upright outer-face slot', tnut=((x, yo_, z), (0, -sy, 0), 'Z', 'M8')))
        for z in B.rail_hole_z(used_only=True):
            s.append(Screw('rail', (P.XF + P.RAIL_H - P.RAIL_CBORE_H, sy * P.UPRIGHT_Y, z), (1, 0, 0), P.RAIL_H - P.RAIL_CBORE_H, 'tnut', 'rail -> upright',
                           tnut=((P.XF, sy * P.UPRIGHT_Y, z), (-1, 0, 0), 'Z', 'M5')))
        for x, y in F.foot_bolts(sy):
            tb = P.T_BAR if P.FB_CLAMP else 0.0
            ti = P.FB_INNER.get('t', P.T_FB) if getattr(P, 'FB_INNER', None) else 0.0
            s.append(Screw('foot', (x, y, P.PLATE_TOP_Z + P.T_FB + ti + tb), (0, 0, 1), P.T_FB + ti + tb, f'tap:{P.PLATE_T} base plate', 'foot bracket + nested inner angle -> base plate (from above)'))
        yo = sy * (P.UPRIGHT_Y + P.UPR_DY / 2)
        for xs, dz in F.foot_tnut_pts(sy):
            inn = getattr(P, 'FB_INNER', None) and dz in P.FB_INNER['rows']; tt = P.T_FB + (P.FB_INNER.get('t', P.T_FB) if inn else 0.0)
            s.append(Screw('tnut_foot2' if inn else 'tnut_foot', (xs, yo + sy * tt, P.PLATE_TOP_Z + dz), (0, sy, 0), tt, 'tnut', 'foot bracket (+ inner angle) -> upright (side)',
                           tnut=((xs, yo, P.PLATE_TOP_Z + dz), (0, -sy, 0), 'Z', 'M8')))
        for dz in P.FB_XBOLT_Z:
            s.append(Screw('xbolt', (P.FB_XBOLT_X[sy], yo + sy * P.T_FB, P.PLATE_TOP_Z + dz), (0, sy, 0), P.T_FB + P.UPR_DY + P.T_BACK, 'locknut', 'cross-bolt through bracket + upright (M8 10.9 + lock nut)'))
        for front in (True, False):
            sx = 1 if front else -1; xface = P.XF if front else P.XB
            for dz in (P.EA_TNUT_Z if front else P.EA_TNUT_Z_REAR):
                c9 = front and dz == max(P.EA_TNUT_Z) and getattr(P, 'C9_T', 0)          # rev 5.2q: column_v2 C9 foot clamped under the head (C9 is a column part: stack only)
                if c9:
                    s.append(Screw('ea_c9', (xface + sx * (P.EA_T + P.C9_T), sy * P.UPRIGHT_Y, P.PLATE_TOP_Z + dz), (sx, 0, 0), P.EA_T + P.C9_T, 'tnut', 'front end angle + column C9 foot -> upright front face (top row)',
                                   tnut=((xface, sy * P.UPRIGHT_Y, P.PLATE_TOP_Z + dz), (-sx, 0, 0), 'Z', 'M8')))
                    continue
                s.append(Screw('ea_tnut', (xface + sx * P.EA_T, sy * P.UPRIGHT_Y, P.PLATE_TOP_Z + dz), (sx, 0, 0), P.EA_T, 'tnut', 'end angle -> upright (front / back face)',
                               tnut=((xface, sy * P.UPRIGHT_Y, P.PLATE_TOP_Z + dz), (-sx, 0, 0), 'Z', 'M8')))
            bx, by = F.end_angle_bolt(sy, front)
            tb = P.T_BAR if ((front and P.FOOT_LINK) or (not front and P.FOOT_REAR_BAR)) else 0.0
            s.append(Screw('ea_m8', (bx, by, P.PLATE_TOP_Z + P.EA_T + tb), (0, 0, 1), P.EA_T + tb, f'tap:{P.PLATE_T} base plate', 'end angle -> base plate (from above)'))
        if P.FOOT_LINK:
            s.append(Screw('ea_m8', (P.LINK_BASE[0], sy * P.LINK_BASE[1], P.PLATE_TOP_Z + P.EA_T + P.T_BAR), (0, 0, 1), P.EA_T + P.T_BAR, f'tap:{P.PLATE_T} base plate', 'link plate + base stiffener angle -> base plate (from above)'))
    for z in P.MB_TNUT_Z:
        s.append(Screw('tnut_brkt', (P.XB - P.MB_T, sup * P.UPRIGHT_Y, z), (-1, 0, 0), P.MB_T, 'tnut', 'motor bracket -> upright (Y-slotted for screw alignment)', tnut=((P.XB, sup * P.UPRIGHT_Y, z), (1, 0, 0), 'Z', 'M8')))
    yf = sup * P.Y_IN; yo = -sup                     # support-plate screws point away from the face (toward the middle)
    for xs in P.SIDE_SLOT_X:
        for dz in P.SUP_TNUT_ZS:
            s.append(Screw('tnut_sup', (xs, yf + yo * (P.T_SUP + P.SUP_GAP), P.Z_SUP_BK + dz), (0, yo, 0), P.T_SUP + P.SUP_GAP, 'tnut', 'BK12 support plate -> upright',
                           tnut=((xs, yf, P.Z_SUP_BK + dz), (0, -yo, 0), 'Z', 'M8')))
    ybolt = yf + yo * (P.T_SUP + P.SUP_GAP + P.BK_BOLT_THRU)
    for hx, hz in P.BK_BASE_HOLES:
        s.append(Screw('bkbf', (P.SCREW_X + hx, ybolt, P.Z_BK + hz), (0, yo, 0), P.BK_BOLT_THRU, f'tap:{P.T_SUP}', 'BK12 -> support plate'))
    gx = [xy for xy in F.bf12_guard_holes()] if getattr(P, 'BF12_GUARD', None) else []
    for x, y in B.bf_face_holes():
        g = P.BF12_GUARD['flange_t'] if (x, y) in gx else 0.0
        s.append(Screw('bfpem', (x, y, P.Z_BF - P.BF_L / 2 - P.BF_WASHER_T), (0, 0, -1),   # rev 5.2t: DIN 125-A M4 0.8 (was WASHER_T 1.0, the M5 washer)
                     # rev 5.2q (hole_reg): head seat on the washer under BF12 (was on BF12: tip modelled 1 mm high, into the camera bracket)
                   P.BF_L + g + P.BF_WASHER_T, f'tap:{P.T_CAP}', 'BF12 (+ DIN 125-A M4 washer) -> top cap (SCS-tapped M4 in the cap, from below; rev 5.3a, was a PEM nut)' + (' + guard flange' if g else '')))
    for x, y in B.motor_holes():
        s.append(Screw('motor', (x, y, P.Z_MOTOR_FACE - P.MOT_FLANGE_T), (0, 0, -1), P.MOT_FLANGE_T, f'tap:{P.MB_T}', 'motor -> bracket (SCS-tapped M5 in the .250 flange, from below)'))
    import limit as L
    for nm in ('lo', 'hi'):
        zc = L.body_mid_z(nm)
        for dz_ in P.SWM['screw_dz']:
            z = zc + L.SWITCHES[nm]['sd'] * dz_
            s.append(Screw('sw_mount', (P.XB - P.SWM['base_t'], -P.UPRIGHT_Y, z), (-1, 0, 0), P.SWM['base_t'], 'tnut', 'switch mount -> -Y upright back-face slot (round holes, Z on the T-slot)',
                           tnut=((P.XB, -P.UPRIGHT_Y, z), (1, 0, 0), 'Z', 'M8')))
        for b_, d_ in ((0.0, 0.0), (P.SW_HOLE_PITCH, P.SW_HOLE_RISE)):
            y, z = L.to_world(nm, b_, d_)
            s.append(Screw('sw', (P.SW_X_MID - P.SW_T / 2, y, z), (-1, 0, 0), P.SW_T + P.SWM['nut_x'], 'nut', 'switch -> printed mount (M3 + DIN 985 nyloc, pocket from the back)'))
    zb = F.tof_board_z0() + P.TOF_PCB[2]
    for sy_ in ((-1, 1) if P.TOF else ()):
        s.append(Screw('tof', (P.TOF_XY[0], P.TOF_XY[1] + sy_ * P.TOF_HOLE_PITCH / 2, zb), (0, 0, 1), P.TOF_PCB[2], 'selftap', 'ToF board -> printed boom (M3 into the print)'))
    zt = P.Z_MOTOR_FACE + P.MB_T + P.TOF_BOOM['t']
    for x, y in (F.tof_boom_screws() if P.TOF else []):
        s.append(Screw('boom', (x, y, zt), (0, 0, 1), P.TOF_BOOM['t'] + P.MB_T, f'nut:{P.NYLOC_H[4]}', 'ToF boom -> motor-bracket tab (x-slotted, adjustable; M4 nyloc underneath)'))
    if getattr(P, 'DRAW_WIRE', None) and getattr(P, 'DW_TOP', None):      # rev 5.2x: sensor on the cap: bracket foot -> cap PEMs, sensor M5 from above
        t_ = P.DW_TOP; zfu = F.dw_box_z0() + P.DW_BODY['h']
        for x, y in t_['foot']['pem']:
            s.append(Screw('dwfoot', (x, y, P.TOP_Z + t_['t']), (0, 0, 1), t_['t'], f'tap:{P.T_CAP}', 'draw-wire bracket foot -> top cap (SCS-tapped M4 in the cap; rev 5.3a, was a PEM nut)'))
        for x, y in F.dw_body_holes():
            s.append(Screw('dwbody', (x, y, zfu + t_['t']), (0, 0, 1), t_['t'], 'tap:8.0 sensor body (M5 thread depth UNVERIFIED)', 'draw-wire sensor -> bracket top flange (M5 down into the sensor mounting face)'))
    elif getattr(P, 'DRAW_WIRE', None):                                   # rev 5.1c: draw-wire base bracket -> +Y upright inner-face slots
        b_ = P.DRAW_WIRE['base']
        for x, z in b_['bolts']:
            s.append(Screw('dwbase', (x, P.Y_IN - b_['t'], z), (0, -1, 0), b_['t'], 'tnut', 'draw-wire base bracket -> +Y upright inner-face slot (40-3915)', tnut=((x, P.Y_IN, z), (0, 1, 0), 'Z', 'M8')))
        for x, y in F.dw_body_holes():                                       # rev 5.2g: sensor M5 from below the raised shelf, into its own threads
            s.append(Screw('dwbody', (x, y, P.PLATE_TOP_Z + P.DW_BODY['shelf_gap']), (0, 0, -1), b_['t'], 'tap:8.0 sensor body (M5 thread depth UNVERIFIED)', 'draw-wire sensor -> shelf (M5 in the sensor body)'))
    if getattr(P, 'CABLE_CLIPS2', None):                                  # rev 5.2n: 2 x M5 per side clip into roll-in T-nuts (both +Y side slots)
        c_ = P.CABLE_CLIPS2
        for zc_ in c_['z']:
            for x_ in P.SIDE_SLOT_X:
                s.append(Screw('clip', (x_, c_['face_y'] + c_['base'][2], zc_ + c_['screw_dz']), (0, 1, 0), c_['base'][2], 'tnut', 'cable clip -> +Y upright outer-face slot (40-3915)',
                               tnut=((x_, c_['face_y'], zc_ + c_['screw_dz']), (0, -1, 0), 'Z', 'M8')))
    for z in (P.ESTOP_REAR['bolts_z'] if getattr(P, 'ESTOP_REAR', None) else ()):
        t_ = P.ESTOP_REAR['t']
        s.append(Screw('estop', (P.XB - t_, P.ESTOP_REAR['bolt_y'], z), (-1, 0, 0), t_, 'tnut', 'e-stop bracket -> +Y upright back slot (80/20 40-3915)', tnut=((P.XB, P.ESTOP_REAR['bolt_y'], z), (1, 0, 0), 'Z', 'M8')))
    th_ = getattr(P, 'TIE_HOLDERS', None)
    for zc_ in (th_['z'] if th_ else ()):                                 # rev 5.3c: zip-tie holders, 2 x M8x16 DIN 7984 into 40-3915 in the +Y back-face slot
        for dz in th_['screw_dz']:
            s.append(Screw('clip', (P.XB - th_['t'], th_['screw_y'], zc_ + dz), (-1, 0, 0), th_['t'], 'tnut', 'zip-tie holder -> +Y upright back-face slot (40-3915)',
                           tnut=((P.XB, th_['screw_y'], zc_ + dz), (1, 0, 0), 'Z', 'M8')))
    ts_ = getattr(P, 'TOP_STOP', None)
    if ts_ and ts_.get('solid'):                                          # rev 5.3c: M3x20 BHCS up from the block's counterbore, DIN 125-A + DIN 985 on the cap top
        zs_ = P.CAP_Z0 - P.BF_L - P.BUMPER_T + ts_['cbore'][1]
        for x, y in ts_['screws']:
            s.append(Screw('topstop', (x, y, zs_), (0, 0, -1), P.TOP_Z - zs_ + ts_['washer'], f'nut:{P.NYLOC_H[3]}', 'top stop block -> cap nose (M3 up from the counterbore + DIN 125-A washer + DIN 985 on the cap top)'))
        ts_ = None
    for x, y in (ts_['screws'] if ts_ else ()):                          # rev 5.2x: top stop block + PU pad, M3 from the cap top, washer + nyloc under the pad
        s.append(Screw('topstop', (x, y, P.TOP_Z), (0, 0, 1), P.T_CAP + P.BF_L + P.BUMPER_T + ts_['washer'], f'nut:{P.NYLOC_H[3]}', 'top stop block + PU pad -> cap nose (M3 + DIN 125-A washer + DIN 985 under the pad)'))
    cs_ = getattr(P, 'COAX_SADDLES', None)
    if cs_ and cs_.get('screw'):                                          # rev 5.2x (DFA S24): coax saddle lid + flange + cradle cheek, 1 x M3 each
        k_ = cs_['screw']
        for z_ in [zz + dz for zz in cs_['z'] for dz in k_.get('dz', (0.0,))]:   # rev 5.3c: 2 x M3 per lid (cover audit: >= 2 fastener points)
            s.append(Screw('coax', (P.XB + k_['leg_t'], k_['y'], z_), (1, 0, 0), k_['leg_t'] + P.ESTOP_REAR['t'] + (k_['cheek_t'] - k_['nut_depth']), f'nut:{P.NYLOC_H[3]}',
                           'coax saddle lid + e-stop flange + saddle cheek (M3 + DIN 985 in the cheek pocket)'))
    for x, y in F.topcam_screws():
        s.append(Screw('vcam', (x, y, P.TOP_Z + P.TOPCAM['base_t']), (0, 0, 1), P.TOPCAM['base_t'], f'tap:{P.T_CAP}', 'camera bracket -> top cap (SCS-tapped M4 in the cap; rev 5.3a, was a PEM nut)'))
    tn, tp = F.chain_fix_plate_holes(); t = P.CHAIN_FIX_PLATE['t']        # rev 5: bent chain fixed-end bracket on the -Y upright's back face
    for y, z in tn:
        s.append(Screw('chain_fix', (P.XB - t, y, z), (-1, 0, 0), t, 'tnut', 'chain fixed-end bracket -> -Y upright back-face slot', tnut=((P.XB, y, z), (1, 0, 0), 'Z', 'M8')))
    yf = P.CHAIN_FIX_Y - P.CHAIN_H / 2
    for x, z in tp:
        s.append(Screw('chain', (x, yf + P.CHAIN_FLANGE_T, z), (0, 1, 0), P.CHAIN_FLANGE_T + P.CHAIN_FIX_PLATE['t'] - P.NYLOC_H[5], f'nut:{P.NYLOC_H[5]}', 'chain fixed terminal -> printed adapter (M5 + DIN 985 nyloc in a pocket from the adapter back face, from inside the terminal)'))
    return s


def carriage_screws():
    """In carriage coordinates (dz from the bar top)."""
    s = []
    for side in (-1, 1):
        for bz in P.BLOCK_Z:
            for sy in (-1, 1):
                for sz in (-1, 1):
                    s.append(Screw('block', (P.PLATE_FRONT_X + P.WASHER_T, side * P.UPRIGHT_Y + sy * P.BLOCK_HOLE_DY / 2, bz + sz * P.BLOCK_HOLE_DZ / 2), (1, 0, 0), P.T_CARR + P.WASHER_T,
                                   f'tap:{P.BLOCK_TAP_DEPTH}', 'carriage plate -> blocks', True))
    for y, z in B.housing_holes():
        s.append(Screw('housing', (P.PLATE_FRONT_X + 1.0, y, z), (1, 0, 0), P.T_CARR + 1.0, f'tap:{P.HSG_TAP_DEPTH}', 'carriage plate -> nut housing (+ DIN 125 M5 washer)', True))
    for x, y in B.bar_hole_xy():
        st = P.GUS_T + P.SEAT['t']
        s.append(Screw('bar', (x, y, P.SEAT_Z - st), (0, 0, -1), st, 'tnut', 'seat plate + tab -> crossbar bottom slots (from below, 80/20 40-3915 M8 T-nuts)', True, tnut=((x, y, P.SEAT_Z), (0, 0, 1), 'Y', 'M8')))
    for x, y in F.seat_m8_xy():                                          # rev 5: tab -> SCS-tapped seat plate, from above
        s.append(Screw('seat', (x, y, P.SEAT_Z), (0, 0, 1), P.GUS_T, f"tap:{P.SEAT['t']}", 'seat tab -> seat plate (M8 into the tapped plate, from above)', True))
    if getattr(P, 'STEREO_MOUNT', False):                                 # rev 5.2: stereo bracket -> M4 T-nuts in the bar FRONT slot (ON HOLD)
        b_ = P.STEREO_BR; xf_ = P.BAR_X0 + P.BAR_W
        for y in b_['bolts_y']:
            s.append(Screw('stereo', (xf_ + b_['t'], y, b_['bolt_dz']), (1, 0, 0), b_['t'], 'tnut', 'stereo camera bracket -> crossbar front slot (40-3915, ON HOLD)', True,
                           tnut=((xf_, y, b_['bolt_dz']), (-1, 0, 0), 'Y', 'M8')))
    if getattr(P, 'DRAW_WIRE', None):                                     # rev 5.1c: draw-wire clamp, from the FRONT of the web into the tapped clamp flange
        c = P.DRAW_WIRE['clamp']
        for z in c['holes_dz']:
            s.append(Screw('dwclamp', (P.PLATE_FRONT_X, c.get('hole_y', sum(c['y']) / 2), z), (1, 0, 0), P.T_CARR, f"tap:{c['t']}", 'draw-wire clamp -> carriage web (SCS-tapped M4 in the clamp)', True))
        if getattr(P, 'DW_TOP', None):                                    # rev 5.2x: wire pulls UP: ring on top of the arm, screw from above
            s.append(Screw('dwend', (P.DRAW_WIRE['xc'], P.DRAW_WIRE['yc'], c['dz_arm'] + c['t'] + 1.0), (0, 0, 1), 1.0, f"tap:{c['t']}", 'draw-wire end ring -> clamp arm (SCS-tapped M4)', True))
        else:
            s.append(Screw('dwend', (P.DRAW_WIRE['xc'], P.DRAW_WIRE['yc'], c['dz_arm'] - 1.0), (0, 0, -1), 1.0, f"tap:{c['t']}", 'draw-wire end ring -> clamp arm (SCS-tapped M4)', True))
    r_ = getattr(P, 'RELAY', None)
    for dx, dz in (r_['holes'] if r_ else ()):                            # rev 5.2x (DFA doc item): relay standoff stack now in the screw table + hole_reg
        s.append(Screw('relay', (r_['xc'] + dx, r_['side'] * (P.YF_OUT + P.GUS_T), r_['dzc'] + dz), (0, r_['side'], 0), P.GUS_T, f"tap:{r_['standoff']} relay standoff (M3 x 10 F-F hex, threaded through)",
                       'relay board standoff -> -Y gusset (M3x10 ISO 7380 from the gusset outer face; board end M3x6 is electrical)', True))
    for x, dz in getattr(P, 'GUS_TOPBOARD_M3', ()):
        s.append(Screw('topboard', (x, P.YF_OUT + P.GUS_T, dz), (0, 1, 0), P.GUS_T, 'tap:10.0 top-board standoff (electrical M3 x 10 F-F, not modelled)',
                       'top-board standoff -> +Y gusset (M3x10 ISO 7380 from the gusset outer face; board end M3x6 is electrical)', True))
    for x, sy, z in (F.pan_screws() if P.TOF else []):
        s.append(Screw('vcam', (x, sy * (P.YF_OUT + P.GUS_T), z), (0, sy, 0), P.GUS_T + P.TOF_PAN['gap'] + P.TOF_PAN['t'], f'nut:{P.NYLOC_H[4]}', 'ToF target pan -> gusset (M4 + nyloc inside)', True))
    for x, z in P.GUS_BOLTS:
        for sy in (-1, 1):
            s.append(Screw('gus', (x, sy * (P.YF_OUT + P.GUS_T), z), (0, sy, 0), P.GUS_T + P.T_CARR, f'nut:{P.NYLOC_H[8]}', 'gusset -> carriage flange (M8 + nyloc inside the channel)', True))
    for sy in ((-1, 1) if P.END_CAPS else ()):                           # crossbar end caps (deleted R3): 1 x M8 into the bar's tapped rear core hole
        y1 = sy * (P.CROSSBAR_L / 2 + P.END_CAP_T - P.END_CAP_UNDERHEAD_CB)
        s.append(Screw('endcap', (P.CROSSBAR_X - 20.0, y1, -P.BAR_H / 2), (0, sy, 0), P.END_CAP_T - P.END_CAP_UNDERHEAD_CB, 'tap:25 bar core (M8)', 'end cap -> crossbar rear core hole', True))
    for sy in (-1, 1):                                                   # rev 5 (arm rev 6 L5): bar rear-face connector bracket, 1 x M4 up into a drop-in T-nut in the rear bottom slot
        c = P.BAR_CONN
        s.append(Screw('conn', (P.CROSSBAR_X - 20.0, sy * c['screw_y'], -P.BAR_H - c['flange_t']), (0, 0, -1), c['flange_t'], 'tnut', 'connector bracket -> crossbar rear bottom slot (from below)', True,
                       tnut=((P.CROSSBAR_X - 20.0, sy * c['screw_y'], -P.BAR_H), (0, 0, 1), 'Y', 'M8')))
    cb = getattr(P, 'CV2_BRIDGE', None)                                   # rev 5.2q: carriage_v2 camera bridge (their part, stack only) -> bar rear-face slot
    for y in (cb['y'] if cb else ()):
        st_b = cb['t'] + cb.get('washer', 0.0)      # 2026-12-15: mast web + DIN 125-A washer
        s.append(Screw('cv2_bridge', (P.BAR_X0 - st_b, y, cb['dz']), (-1, 0, 0), st_b, 'tnut', 'carriage_v2 stereo mast web (+ DIN 125-A washer) -> crossbar rear-face slot (40-3915, no slider)', True,
                       tnut=((P.BAR_X0, y, cb['dz']), (1, 0, 0), 'Y', 'M8')))
    am = getattr(P, 'ARM_MODULE_AB', None)                                # rev 5.2x: arm bolt-on module AB-F / AB-R (arm parts, stack only) -> crossbar front / rear face slots
    for y in (am['y'] if am else ()):
        st_ = am['t'] + am['washer']
        for xf, sx, nm in ((P.BAR_X0 + P.BAR_W, 1, 'AB-F front'), (P.BAR_X0, -1, 'AB-R rear')):
            s.append(Screw('armab', (xf + sx * st_, y, am['dz']), (sx, 0, 0), st_, 'tnut', f'arm module {nm} bracket web (+ DIN 125-A washer) -> crossbar face slot (40-3915 roll-in, no slider)', True,
                           tnut=((xf, y, am['dz']), (-sx, 0, 0), 'Y', 'M8')))
    cm = getattr(P, 'CV2_MAST_TOP', None)                                 # rev 5.2s: carriage_v2 stereo-mast gussets (their parts, stack only) -> bar TOP rear slot
    for y in (cm['y'] if cm else ()):
        st_ = cm['foot_t'] + cm['washer']
        s.append(Screw('cv2_mast', (cm['x'], y, st_), (0, 0, 1), st_, 'tnut', 'carriage_v2 stereo-mast gusset foot (+ DIN 125-A washer) -> crossbar top rear slot (40-3915 roll-in, no slider: rev 5.2x, the arm module M6 / CB1 tips need the top slots empty at |y| 138 / 174.5 / 301.5)', True,
                       tnut=((cm['x'], y, 0.0), (0, 0, -1), 'Y', 'M8')))
    c = P.VCAM_FRONT                                                     # rev 5: front camera mount, 2 x M4 into drop-in T-nuts in the bar front slot (removed R3)
    for sy in ((-1, 1) if P.CAMERAS else ()):
        xb = P.BAR_X0 + P.BAR_W
        s.append(Screw('vcam', (xb + c['ear_t'], c['y'] + sy * c['screw_dy'], -P.BAR_H / 2), (1, 0, 0), c['ear_t'], 'tnut', 'front camera mount -> crossbar front slot', True,
                       tnut=((xb, c['y'] + sy * c['screw_dy'], -P.BAR_H / 2), (-1, 0, 0), 'Y')))
    sgn = -1 if P.NUT_FLANGE_DOWN else 1
    zf = P.HSG_DZ + sgn * P.HSG_L / 2 + sgn * P.NUT_FLANGE_T
    for nx, ny in [B.nut_hole_xy()[i] for i in P.NUT_SCREW_IDX]:
        s.append(Screw('nut', (nx, ny, zf), (0, 0, sgn), P.NUT_FLANGE_T, f'tap:{P.HSG_TAP_DEPTH}', 'ball nut -> housing', True))
    for x, dz in P.STRIKER_SCREWS:
        s.append(Screw('striker', (x, -(P.YF_OUT + P.GUS_T), dz), (0, -1, 0), P.GUS_T + P.STRIKER_NUT_Y, f'nut:{P.NYLOC_H[5]}', 'striker -> -Y gusset tail (M5 + DIN 985 nyloc in a short pocket from the striker top)', True))
    for x, z in F.chain_tab_holes():
        if getattr(P, 'CHAIN_MOV_TAPPED', False):                        # rev 5.2o: M5x16 SHCS from inside the terminal into the SCS-tapped tail; tip y 131.5 (<= 133, column_v2 corner post)
            s.append(Screw('block', (x, P.YF_OUT - P.CHAIN_FLANGE_T, z), (0, -1, 0), P.CHAIN_FLANGE_T, f'tap:{P.GUS_T} gusset tail', 'chain mobile terminal -> +Y gusset tail (from inside the terminal, M5x10 DIN 7984 into SCS-tapped M5, tip inside the tail)', True))
        else:
            s.append(Screw('chain_mov', (x, P.YF_OUT - P.CHAIN_FLANGE_T, z), (0, -1, 0), P.CHAIN_FLANGE_T + P.GUS_T + 1.0, f'nut:{P.NYLOC_H[5]}', 'chain mobile terminal -> +Y gusset tail (from inside the terminal, DIN 125 M5 washer + M5 nyloc outside)', True))
    return s


def screw_solids(screws, dz=0.0):
    heads, shanks, nuts = [], [], []
    for sc in screws:
        h, sh = lib.screw(sc.spec, sc.pos, sc.out)
        heads.append(h); shanks.append(sh)
        if sc.tnut:
            nuts.append(lib.tnut(*sc.tnut[:3], dims=P.TNUT_M8 if sc.tnut[3:] == ('M8',) else P.TNUT))
    mv = lambda L: comp(L).translate(V(0, 0, dz)) if L else None
    return mv(heads), mv(shanks), mv(nuts)


_ROUND = {}


def _rounded(name, shape, meta):
    """internal-corner rule: fillet every concave through-thickness corner of a sheet part (cached by part name)."""
    if name not in _ROUND:
        _ROUND[name] = lib.round_internal(shape, meta['t']) if 'corners' not in meta else (shape, meta['corners'])
    return _ROUND[name]


_BUILD = {}


def build(zc=None, chain_links=True):
    """(cached per carriage height: callers must not mutate the returned list)"""
    zc = P.Z_MIN + P.STROKE / 2 if zc is None else zc
    key = (round(zc, 3), chain_links)
    if key not in _BUILD:
        _BUILD[key] = _build(zc, chain_links)
    return list(_BUILD[key])


def _build(zc, chain_links):
    parts = []
    def add(*a, **k):
        p = Part(*a, **k)
        if p.kind == 'fab' and p.meta and 't' in p.meta and not p.moving:
            p.shape, rep = _rounded(p.name, p.shape, p.meta); p.meta = dict(p.meta, corners=rep)
        parts.append(p)
    for nm, sy in (('R', -1), ('L', 1)):
        add(f'upright_4080_{nm}', B.upright(sy), 'buy', ALU, P.UPR_KGM * P.COL_L / 1000, item=f'T-slot extrusion 40x80 slot 8 (40 series), cut {P.COL_L:.0f} mm, NO end machining')
        add(f'rail_hgr15_{nm}', B.rail(sy), 'buy', STEEL, P.HG['kgm_rail'] * P.RAIL_L / 1000, item=f'HGR20R rail {P.RAIL_L:.0f} mm')
    for nm, sy in (('R', -1), ('L', 1)):
        if getattr(P, 'FB_INNER', None):
            fi_, fim_ = F.foot_inner(sy)
            add(f'foot_inner_{nm}', fi_, 'fab', (0.45, 0.47, 0.5), vol_mass(fi_, P.RHO_ST), item='foot-bracket nested inner angle (A36 .187, 1 bend), rev 5.2m / 5.3b', meta=fim_)
        so, sometadata = F.foot_bracket(sy)
        add(f'foot_bracket_{nm}', so, 'fab', (0.45, 0.47, 0.5) if P.FB_RHO == P.RHO_ST else ORANGE, vol_mass(so, P.FB_RHO), item='foot bracket (mild steel .250)' if P.FB_RHO == P.RHO_ST else 'foot bracket', meta=sometadata)
        STEELC = (0.45, 0.47, 0.5)
        if P.FB_CLAMP:
            cb = F.clamp_bar(sy); add(f'clamp_bar_{nm}', cb, 'fab', STEELC, vol_mass(cb, P.RHO_ST), item='clamp bar (steel)')
        if P.FB_XBOLT_Z:
            bs = F.backing_strip(sy); add(f'xbolt_backing_{nm}', bs, 'fab', STEELC, vol_mass(bs, P.RHO_ST), item='cross-bolt backing strip (steel)')
        for fr, tag in ((True, 'front'), (False, 'rear')):
            ea, eam = F.end_angle(sy, fr); add(f'end_angle_{tag}_{nm}', ea, 'fab', STEELC, vol_mass(ea, P.RHO_ST), item='end angle (steel)', meta=eam)
        if P.FOOT_REAR_BAR:
            rb = F.rear_bar(sy); add(f'rear_bar_{nm}', rb, 'fab', STEELC, vol_mass(rb, P.RHO_ST), item='rear clamp bar (steel)')
        if P.FOOT_LINK:
            lk = F.link_plate(sy); add(f'link_plate_{nm}', lk, 'fab', STEELC, vol_mass(lk, P.RHO_ST), item='link plate to the base stiffener angle (steel)')
    sp, smeta = F.support_plate()
    add('support_plate_bk', sp, 'fab', ORANGE, vol_mass(sp, P.RHO_AL), item='BK12 support plate', meta=smeta)
    for i, zc_ in enumerate((getattr(P, 'CABLE_CLIPS2', None) or {}).get('z', ())):          # rev 5.2n: moved to the +Y outer side face (C7 route)
        cc_ = F.side_clip(zc_); add(f'cable_clip_{i + 1}', cc_, 'print', PRINT, vol_mass(cc_, P.RHO_PLA), item='cable clip, printed PETG base, 2 x M5x16 DIN 7984 into roll-in T-nuts, zip-tie tunnel (+Y upright outer face, under C7)')
    if getattr(P, 'CABLE_CLIPS2', None): add('zip_tie_ref', F.side_tie(P.CABLE_CLIPS2['z'][1]), 'ref', (0.1, 0.1, 0.1), 0.0, item='(zip tie 4.8 wide, reference, clip 2)')
    if getattr(P, 'CABLE_CLIPS2', None): add('cable_bundle', F.side_bundle(), 'ref', (0.15, 0.15, 0.15), 0.0, item='(fixed-column bundle incl. 2 x LMR-195, 24 x 10 envelope, reference)')
    th_ = getattr(P, 'TIE_HOLDERS', None)
    for i, zc_ in enumerate(th_['z'] if th_ else ()):                     # rev 5.3c (user): zip-tie holders on the +Y upright BACK face, d6 tie hole between the uprights
        tc_ = F.tie_holder(zc_); add(f'tie_holder_{i + 1}', tc_, 'print', PRINT, vol_mass(tc_, P.RHO_PLA), item='zip-tie holder, printed PETG 78 x 44 x 5, 2 x M8x16 DIN 7984 into 40-3915 (+Y upright back face), d6 tie hole between the uprights (rev 5.3c)')
    if th_:
        add('zip_tie_ref', F.tie_ref(th_['z'][1]), 'ref', (0.1, 0.1, 0.1), 0.0, item='(zip tie 4.8 wide, reference, holder 2)')
        add('cable_bundle', F.tie_bundle(), 'ref', (0.15, 0.15, 0.15), 0.0, item='(fixed-column bundle incl. 2 x LMR-195, 24 x 10 envelope, reference: against the tie holders inside the column)')
    for i, zc_ in enumerate(getattr(P, 'COAX_SADDLES', {}).get('z', ())):
        cs_ = F.coax_saddle(zc_)
        if P.COAX_SADDLES.get('screw'):
            add(f'coax_saddle_{i + 1}', cs_, 'print', PRINT, vol_mass(cs_, P.RHO_PLA), item='LMR-195 2-cable saddle CRADLE, printed PETG, on the e-stop bracket +Y flange edge; 2 x M3x16 + DIN 985 (cheek pockets) with its lid (rev 5.3c: 2 fastener points; rev 5.2x, no zip tie)')
            cl_ = F.coax_lid(zc_); add(f'coax_lid_{i + 1}', cl_, 'print', PRINT, vol_mass(cl_, P.RHO_PLA), item='LMR-195 saddle LID, printed PETG: closes both coax bores, leg down the flange +x face, same 2 x M3 (rev 5.3c)')
        else:
            add(f'coax_saddle_{i + 1}', cs_, 'print', PRINT, vol_mass(cs_, P.RHO_PLA), item='LMR-195 2-cable saddle, printed PETG, hooks the e-stop bracket +Y edge above the upright, held by 1 zip tie through the flange tie slot')
    if getattr(P, 'COAX_SADDLES', {}).get('slot'): add('saddle_tie_ref', F.saddle_tie(P.COAX_SADDLES['z'][0]), 'ref', (0.1, 0.1, 0.1), 0.0, item='(zip tie 4.8 wide, reference, coax saddle 1)')
    if getattr(P, 'SUP_SHIM', None):
        shp_, shm_ = F.support_shim()
        add('support_shim', shp_, 'fab', ORANGE, vol_mass(shp_, P.RHO_AL), item='BK12 support-plate shim, 5052 .250, full contact on the -Y upright face (replaces the washers)', meta=shm_)
    if P.GUARD_ENABLED: add('rear_guard', F.rear_guard(), 'fab', ALU, vol_mass(F.rear_guard(), P.RHO_AL), item='rear guard (F07), 5052 .063, 2 bends', meta=F.rear_guard_meta())
    if getattr(P, 'ESTOP_REAR', None):                                    # rev 5.1c: real e-stop on the back of the +Y upright
        eb, em = F.estop_bracket()
        add('estop_bracket', eb, 'fab', ORANGE, vol_mass(eb, P.RHO_AL), item='e-stop bracket, 5052 .187, 2 bends (90 + 45 deg), on the +Y upright back slot', meta=em)
        hd_, bd_, rg_ = F.estop_rear_split()
        add('estop_rear', hd_, 'buy', (0.85, 0.1, 0.1), 0.10, item='22 mm e-stop, COMOK ZB2-BE102C, Amazon B07MJPRMRL (model from listing drawing)')
        add('estop_rear_body', bd_, 'buy', (0.2, 0.2, 0.22), 0.0, item='(e-stop bezel + contact block, part of the e-stop above)')
        if getattr(P, 'ESTOP_RING_PRINT', None):
            rg_ = F.estop_ring_printed(); add('estop_ring', rg_, 'print', (0.95, 0.8, 0.1), vol_mass(rg_, P.RHO_PLA), item=f"e-stop ring, printed yellow PETG, OD {P.ESTOP_RING_PRINT['od']:.0f} / d22.4 bore, 1.0 thick, under the e-stop panel nut (no supports)")
        else:
            add('estop_ring', rg_, 'buy', (0.95, 0.8, 0.1), 0.005, item='60 mm yellow EMERGENCY STOP ring, uxcell, Amazon B07FKSWSB4')
    if P.ESTOP_TOP: add('estop_top', F.estop_top(), 'buy', (0.85, 0.1, 0.1), 0.12, item='22 mm mushroom e-stop, latching, on the cap tongue (R11; generic envelope)')
    for nm, b in zip(('bumper_lo', 'bumper_hi'), F.bumpers()):
        if b is None: continue                                            # rev 5.3c (user): no pads
        add(nm, b, 'buy', BLACK, b.Volume() * 1.2e-6, item=('polyurethane 90A pad 3.2 mm, bonded on the BK12 (named screws-only exception)' if nm == 'bumper_lo' else 'polyurethane 90A pad 3.2 mm, screwed under the top stop block (2 x M3)'))
    if getattr(P, 'TOP_STOP', None):
        sb_ = F.top_stop()[0]
        add('top_stop_block', sb_, 'print', PRINT, vol_mass(sb_, P.RHO_PLA), item=('top stop block, printed PA12-CF 26 x 16 x 23.2 (100 % infill), under the cap-nose extension; the carriage plate top edge lands on it (no pad); 2 x M3x20 ISO 7380 up from d6.5 x 13.5 counterbores + DIN 125-A + DIN 985 on the cap top (rev 5.3c)' if P.TOP_STOP.get('solid') else 'top stop block, printed PETG 26 x 16 x 20 (100 % infill), under the cap-nose extension, 2 x M3x35 + DIN 125-A + DIN 985 (rev 5.2x)'))
    pl_, plm_ = F.chain_fix_plate()
    add('chain_fix_adapter', pl_, 'print', PRINT, vol_mass(pl_, P.RHO_PLA), item='drag-chain fixed-end adapter (printed PETG), 2 x M5 DIN 985 nylocs in back-face pockets')
    brs, brm = F.cam_bracket_strip_part()                               # rev 5.2u (consolidation 2a): ONE 4-bend strip carries both column-top cameras
    add('camera_bracket_strip', brs, 'fab', ORANGE, vol_mass(brs, P.RHO_AL), item='camera bracket strip (both column-top cameras), 5052 .187, 4 bends (90 up + 40 out at each end), windows behind both boards, 4 x M4 into the SCS-tapped M4 in the cap (rev 5.3a)', meta=brm)
    for wh, nm_ in (('top', 'camera_top'), ('rear', 'camera_rear')):
        add(nm_, F.cam_board(wh), 'buy', BLACK, P.VCAM_BOARD['mass'], item=P.VCAM_BOARD['model'])
    if getattr(P, 'DRAW_WIRE', None):
        add('drawwire_sensor', F.drawwire_body(), 'buy', (0.75, 0.75, 0.78), 0.6, item='draw-wire sensor 1000 mm, CALT CWP-S1000, 0-5 kOhm potentiometer (Amazon B0FR4M317B, ~$197.25; rev 5.3c), model from the CALT lettered drawing')
        add('drawwire_wire', F.drawwire_wire(zc), 'ref', (0.55, 0.56, 0.58), 0.0, item='(draw wire, length for this carriage height)')
        if getattr(P, 'DW_TOP', None):
            dbb, dbm = F.dw_top_bracket()
            add('drawwire_bracket', dbb, 'fab', ORANGE, vol_mass(dbb, P.RHO_AL), item='draw-wire sensor bracket, 5052 .187, 2 bends (C), on the top cap: 2 x M4 into SCS-tapped M4 in the cap (rev 5.3a), sensor on 2 x M5 from above (rev 5.2x)', meta=dbm)
        else:
            dbb, dbm = F.dw_base_bracket()
            add('drawwire_base_bracket', dbb, 'fab', ORANGE, vol_mass(dbb, P.RHO_AL), item='draw-wire sensor bracket, 5052 .187, 1 bend, +Y upright inner face, raised shelf', meta=dbm)
    tb = F.tof_boom() if P.TOF else None
    if tb is not None: add('tof_boom', tb, 'print', PRINT, vol_mass(tb, P.RHO_PLA), item='ToF boom (printed PETG), x-slotted on the motor-bracket tab')
    cp_, cmeta_ = F.cap_plate()
    add('top_cap_plate', cp_, 'fab', ORANGE, vol_mass(cp_, P.RHO_AL), item='top cap plate', meta=cmeta_)
    if getattr(P, 'BF12_GUARD', None):
        gd = F.bf12_guard()
        add('bf12_guard', gd, 'print', PRINT, vol_mass(gd, P.RHO_PLA), item='BF12 / cap-nose finger guard (R3 S08), printed PETG, on the 2 front BF12 M4')
    if P.CAMERAS:
      cm = F.camera_mast()
      add('camera_mast', cm, 'print', PRINT, vol_mass(cm, P.RHO_PLA), item='camera mast on the top cap: top (forward) + rear camera (printed PETG, rev 5)')
      for k, fr in F.mast_frames().items():
        add(f'camera_{"top" if k == "front" else "rear"}', F.camera_board(fr), 'buy', BLACK, P.VCAM_BOARD['mass'], item='USB 2.0 board camera 38 x 38, M12 wide lens (envelope UNVERIFIED)')
    add('bk12', B.bk12(), 'buy', DARK, B.bk12().Volume() * P.RHO_ST, item='BK12 fixed support')
    add('bf12', B.bf12(), 'buy', DARK, B.bf12().Volume() * P.RHO_ST, item='BF12 floating support')
    add('ballscrew_sfu1610', B.screw(), 'buy', STEEL, B.screw().Volume() * P.RHO_ST, item=f'SFU1605 screw {P.SCREW_L:.0f} mm (kit B09DY2RWQ1)')
    add('coupler', B.coupler(), 'buy', BLUE, 0.05, item='jaw coupler 10 x 14 keyed')
    add('motor_nema24', B.motor(), 'buy', BLACK, P.MOT_MASS, item='DSY-RS400L2B2-M17S servo with brake')
    mb, mmeta = F.motor_bracket()
    add('motor_bracket', mb, 'fab', ORANGE, vol_mass(mb, P.RHO_AL), item='motor bracket', meta=mmeta)
    if P.TOF: add('tof400c', B.tof(), 'buy', GREEN, 0.003, item='TOF400C VL53L1X module (Amazon B0CLDKMGZR)')
    import limit as L
    for nm in ('lo', 'hi'):
        add(f'limit_switch_{nm}', B.switch(nm), 'buy', BLACK, 0.007, item='Omron V-156-1C25 hinge-roller-lever switch')
        th, _touch = L.lever_angle(nm, zc)
        add(f'switch_lever_{nm}', B.switch_lever(nm, th), 'buy', STEEL, 0.0, item='(lever of the switch, posed for this carriage height)')
        m = F.switch_mount(nm)
        add(f'switch_mount_{nm}', m, 'print', PRINT, vol_mass(m, P.RHO_PLA), item='switch mount (printed, Z-adjustable)')
    h, sh, tn = screw_solids(fixed_screws())
    add('hw_fixed_heads', h, 'hw', DARK, 0.0); add('hw_fixed_shanks', sh, 'hw', DARK, 0.0); add('hw_fixed_tnuts', tn, 'hw', STEEL, 0.0)
    # ---- moving
    mv = lambda s: s.translate(V(0, 0, zc))
    cp, cmeta = F.carriage_plate0()
    add('carriage_plate', mv(cp), 'fab', ORANGE, vol_mass(cp, P.RHO_AL), True, item='carriage plate', meta=cmeta)
    for nm, sy in (('R', -1), ('L', 1)):
        gs_, gm_ = F.gusset(sy)
        add(f'gusset_{nm}', mv(gs_), 'fab', ORANGE, vol_mass(gs_, P.RHO_AL), True, item='gusset plate, 5052 .250, 1 bend (seat tab); one flat pattern, bent as a mirror pair', meta=gm_)
        sp_ = F.seat_plate(sy)
        add(f'seat_plate_{nm}', mv(sp_), 'fab', (0.45, 0.47, 0.5), vol_mass(sp_, P.RHO_ST), True, item='seat plate, mild steel A36 .375 flat, 2 x M8 SCS-tapped', meta=F.seat_plate_meta())
    if getattr(P, 'STEREO_MOUNT', False):
        sb, sbm = F.stereo_bracket0()
        add('stereo_bracket', mv(sb), 'fab', ORANGE, vol_mass(sb, P.RHO_AL), True, item='stereo camera bracket, 5052 .187, 1 bend (30 deg), open L, on the crossbar front face', meta=sbm)
        add('camera_stereo', mv(F.stereo_board0()), 'buy', BLACK, 0.04, True, item=f"{P.STEREO['model']} (envelope from the Waveshare drawing), baseline {2 * P.STEREO['lens_dx']:.0f}")
    if getattr(P, 'RELAY', None):
        add('relay_board', mv(F.relay_board0()), 'buy', (0.1, 0.35, 0.15), 0.08, True, item='carriage camera-relay board (electrical, ~80 x 60 x 20 envelope) on 4 x M3 x 10 standoffs')
    if getattr(P, 'DRAW_WIRE', None):
        dc, dcm = F.dw_clamp0()
        add('drawwire_clamp', mv(dc), 'fab', ORANGE, vol_mass(dc, P.RHO_AL), True, item='draw-wire clamp, 5052 .250, 1 bend, behind the carriage web', meta=dcm)
    if getattr(P, 'GUS_KEEPER', None):                                    # rev 5.2x (DFA M2)
        for nm, sy in (('R', -1), ('L', 1)):
            for ci in (0, 1):                                             # rev 5.2z: 2 separate bars per side (no rungs: column C8a); handed L / R, 2 each
                kp_ = F.gus_keeper(sy, ci)
                pl_ = 'p' if (sy, ci) in (P.GUS_KEEPER.get('lip') or {}).get('plain', ()) else ''      # rev 5.3e-c: the +Y rear bar has no lip: its own part row (keeper_Lp)
                add(f'gusset_nut_keeper_{nm}{pl_}{ci + 1}', mv(kp_), 'print', PRINT, vol_mass(kp_, P.RHO_PLA), True, item=f'gusset nut keeper bar, printed PETG, 3 hex pockets (open toward +x) for the DIN 985 M8 inside the carriage flange; HANDED: keeper_{nm} x 2 (rear + front bar of the {"+Y" if sy > 0 else "-Y"} side), no rungs (rev 5.2z)')
    if getattr(P, 'SLIDERS', False):                                      # rev 5.2h (user): numbered printed T-slot sliders, one row per slot line
        import sliders as SL_
        for nm_, sh_, mov_, r_, L_ in SL_.all_sliders():
            add(nm_, mv(sh_) if mov_ else sh_, 'print', PRINT, vol_mass(sh_, P.RHO_PLA), mov_, item=f"T-slot slider {nm_[7:]} ({L_} mm, {len(r_['s'])} nuts in the row): {r_['name'][:70]}")
    tp_, tpm_ = F.target_pan() if P.TOF else (None, None)
    if P.TOF: add('tof_target_pan', mv(tp_), 'print', (0.85, 0.85, 0.8), vol_mass(tp_, P.RHO_PLA), True, item='ToF target tray (printed PETG, matte), 228 x 241')
    bar = B.crossbar0()
    add('crossbar_4080', mv(bar), 'buy', ALU, P.BAR['kgm'] * P.CROSSBAR_L / 1000, True, item=f'T-slot extrusion 40x80 slot 8, cut {P.CROSSBAR_L:.0f} mm')
    for nm, sy in (('R', -1), ('L', 1)):
        ec = F.bar_end_cap(sy) if P.END_CAPS else None
        if ec is not None: add(f'bar_end_cap_{nm}', mv(ec), 'print', PRINT, vol_mass(ec, P.RHO_PLA), True, item='crossbar end cap (printed, plain: rev 5)')
        bc = F.bar_conn_bracket(sy)
        add(f'bar_conn_bracket_{nm}', mv(bc), 'print', PRINT, vol_mass(bc, P.RHO_PLA), True, item='arm connector bracket on the bar rear face (XT30PW + USB, printed, rev 5)')
        add(f'usb_carrier_{nm}', mv(F.usb_carrier(sy)), 'buy', (0.1, 0.45, 0.2), 0.001, True, item='USB carrier PCB 15.6 x 18 x 1.6 (electrical; arm wrist-camera wires soldered on, leave sideways into the bar rear slot)')
        add(f'usb_rcpt_{nm}', mv(F.usb_receptacle(sy)), 'buy', (0.75, 0.75, 0.78), 0.003, True, item='USB-A female receptacle, vertical TH (LCSC C456015 SHOU HAN AF 180 ZJB13.7)')
    if P.CAMERAS:
      fm = F.front_camera_mount()
      add('camera_mount_front', mv(fm), 'print', PRINT, vol_mass(fm, P.RHO_PLA), True, item='front camera mount on the crossbar front face (printed PETG, rev 5)')
      add('camera_front', mv(F.camera_board(F.front_camera_frame())), 'buy', BLACK, P.VCAM_BOARD['mass'], True, item='USB 2.0 board camera 38 x 38, M12 wide lens (envelope UNVERIFIED)')
    i = 0
    for sy in (-1, 1):
        for bz in P.BLOCK_Z:
            add(f'block_hgh15ca_{i}', mv(B.block(sy, bz)), 'buy', GREEN, P.HG['m_block'], True, item='HGH20CA block'); i += 1
    add('striker', mv(F.striker0()), 'print', PRINT, vol_mass(F.striker0(), P.RHO_PLA), True, item='limit-switch striker (printed)')
    add('nut_housing_16h', mv(B.housing0()), 'buy', ALU, vol_mass(B.housing0(), P.RHO_AL), True, item='DSG16H nut housing')
    add('ballnut_sfu1610', mv(B.nut0()), 'buy', STEEL, P.NUT_MASS, True, item='SFU1605 ball nut')
    h, sh, tn = screw_solids(carriage_screws(), zc)
    add('hw_carriage_heads', h, 'hw', DARK, 0.0, True); add('hw_carriage_shanks', sh, 'hw', DARK, 0.0, True); add('hw_carriage_tnuts', tn, 'hw', STEEL, 0.0, True)
    ch = B.chain(zc) if chain_links else B.chain_envelope(zc)
    add('drag_chain', ch, 'buy', BLACK, P.CHAIN_KGM * P.CHAIN_LEN / 1000, True, item=f'{P.CHAIN_PART}, {P.CHAIN_LINKS} links + 2 end connectors')
    return parts


def reference_base():
    """Base plate with the requested cut-out and the four holes that swallow the sole-screw heads (reference only)."""
    from lib import box, cyl
    pl = box(-399.0, 399.0, -319, 319, P.PLATE_TOP_Z - P.PLATE_T, P.PLATE_TOP_Z)      # rev 5: X base plate (reference: the free middle of the 798 x 638 octagon)
    cx0, cx1, cy0, cy1 = motor_cutout()
    tools = [box(cx0, cx1, cy0, cy1, 0, 100)]
    pl = pl.cut(*tools)
    for sx in (-1, 1):                                            # rev 5: base stiffener-angle ENVELOPES (base agent: |y| 117..162, x +-95..+-230, 80 tall), reference
        for sy in (-1, 1):
            xa, xb = sorted((sx * 0.0, sx * 212.0)); ya, yb = sorted((sy * 152.0, sy * 197.0))
            pl = pl.fuse(box(xa, xb, ya, yb, P.PLATE_TOP_Z, P.PLATE_TOP_Z + 80.0))
    pl = pl.fuse(box(-370.0, -110.0, -100.0, 100.0, P.PLATE_TOP_Z, P.PLATE_TOP_Z + 150.0))   # rev 5: rear battery / electronics / ballast zone (base agent), reference
    for x, y in F.foot_dowels():                                  # two d8 dowel pins standing 8 mm proud = locating features
        pl = pl.fuse(cyl((x, y, P.PLATE_TOP_Z - 8.0), 'Z', 8.0, 16.0))
    return pl


def reference_zones():
    """Base agent's rear-edge blocks (charge port, e-stop, main switch): reference only."""
    from lib import box, comp
    return comp([box(x[0], x[1], y[0], y[1], z[0], z[1]) for x, y, z in P.BASE_ZONES.values()])


def motor_cutout():
    h = P.MOT_SQ / 2
    return (P.SCREW_X - h - P.MOT_CONN[1] - 8.0, P.SCREW_X + h + 5.0, P.SCREW_Y - h - 5.0, P.SCREW_Y + h + 5.0)


def hardware_mass(screws):
    m = 0.0
    for sc in screws:
        name, d, L = P.HW[sc.spec]
        hd, hh, _ = P.HEAD[(name.split()[-1], d)]
        m += (math.pi / 4 * d * d * L + math.pi / 4 * hd * hd * hh) * P.RHO_ST
        if sc.tnut:
            m += P.TNUT['l'] * P.TNUT['w'] * P.TNUT['t'] * P.RHO_ST
    return m


def export(parts, path):
    a = cq.Assembly(name='lift_module')
    for p in parts:
        a.add(p.shape, name=p.name, color=cq.Color(*p.color))
    a.save(path)


if __name__ == '__main__':
    out = os.path.join(P.HERE, 'out'); os.makedirs(out, exist_ok=True)
    zc = float(sys.argv[1]) if len(sys.argv) > 1 else P.Z_MIN + P.STROKE / 2
    parts = build(zc)
    for p in parts:
        bb = p.shape.BoundingBox()
        print(f'{p.name:22s} {p.kind:5s} m={p.mass:6.3f} kg  X[{bb.xmin:7.1f},{bb.xmax:7.1f}] Y[{bb.ymin:7.1f},{bb.ymax:7.1f}] Z[{bb.zmin:7.1f},{bb.zmax:7.1f}] valid={p.shape.isValid()}')
    tmp = os.path.join(out, 'lift_module.tmp.step')
    export(parts, tmp)
    os.replace(tmp, os.path.join(out, 'lift_module.step'))            # atomic: the integration agent reads this file
    import datetime
    print('STEP written (atomic replace) at', datetime.datetime.now().strftime('%H:%M:%S'))
