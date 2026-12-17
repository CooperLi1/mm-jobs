"""2026-12-04 G0 (d16 -> d22.225, Heyco SB 875-10 snap bushing) + H0 strain-relief collar + stereo regulator clamshell: exact-solid checks (BRepExtrema distances + boolean volumes). Small: local OK.
    <cqw venv>/bin/python verify_g0.py   -> out/verify_g0.json, out/TI_g0.step, out/g0_reg_local.step, out/reg_clamshell_{base,lid}.step
Sleeve parts other than TI are read from out/sleeve2_B.step (the last full export); arm-module parts from cad/arm_b/out/module_*.step (frame A ->
robot: x 299 + xA, y 238 + yA; R side = mirror y); leads rebuilt as swept tubes from the polylines in electrical/carriage (carriage_fit.py CABLES
H0 L / R as of 2026-12-04 05:31, h0_r19.log U0 break-out)."""
import os, sys, json, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cadquery as cq, g2 as G, sleeve2 as S
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
box, cyl = S.box, S.cyl
def sh(w): return w.val().wrapped if hasattr(w, 'val') else (w.wrapped if hasattr(w, 'wrapped') else w)
def dist(a, b):
    d = BRepExtrema_DistShapeShape(sh(a), sh(b)); d.Perform(); p = d.PointOnShape1(1); q = d.PointOnShape2(1)
    return [round(d.Value(), 3), [round(p.X(), 1), round(p.Y(), 1), round(p.Z(), 1)], [round(q.X(), 1), round(q.Y(), 1), round(q.Z(), 1)]]
def W(o): return o if isinstance(o, cq.Workplane) else cq.Workplane('XY').add(o)
def ovl(a, b):
    try:
        c = W(a).intersect(W(b)); return round(sum(s.Volume() for s in c.solids().vals()), 3) if c.vals() else 0.0
    except Exception as e: return 'ERR %s' % e
V = lambda w: round(sum(s.Volume() for s in W(w).solids().vals()), 2)
def tube(pts, d):
    """swept round tube along a polyline whose inner points may carry a corner radius (x, y, z, R)."""
    P = [np.array(p[:3], float) for p in pts]; Rr = [p[3] if len(p) > 3 else 0.0 for p in pts]; E = []; cur = P[0]
    for i in range(1, len(P) - 1):
        a = P[i - 1] - P[i]; b = P[i + 1] - P[i]; la, lb = np.linalg.norm(a), np.linalg.norm(b); a /= la; b /= lb
        th = math.acos(max(-1.0, min(1.0, float(a @ b)))); r = Rr[i]
        if r <= 0 or abs(th - math.pi) < 1e-6:
            E.append(cq.Edge.makeLine(cq.Vector(*cur), cq.Vector(*P[i]))); cur = P[i]; continue
        t = min(r / math.tan(th / 2), 0.499 * la, 0.499 * lb); r = t * math.tan(th / 2)
        p1 = P[i] + a * t; p2 = P[i] + b * t; bis = (a + b) / np.linalg.norm(a + b); c = P[i] + bis * (r / math.sin(th / 2)); pm = c - bis * r
        if np.linalg.norm(p1 - cur) > 1e-6: E.append(cq.Edge.makeLine(cq.Vector(*cur), cq.Vector(*p1)))
        E.append(cq.Edge.makeThreePointArc(cq.Vector(*p1), cq.Vector(*pm), cq.Vector(*p2))); cur = p2
    E.append(cq.Edge.makeLine(cq.Vector(*cur), cq.Vector(*P[-1])))
    w = cq.Wire.assembleEdges(E); t0 = P[1] - P[0]
    return cq.Workplane(cq.Plane(origin=tuple(P[0]), normal=tuple(t0))).circle(d / 2).sweep(cq.Workplane('XY').add(w), transition='round')
R = dict(note='exact solids; distances in mm, overlaps in mm3; [value, point on first, point on second]')
A = G.ARM_MODULE['g0']; q = A['bushing']; gx, gy = A['xy']; CO = G.ARM_MODULE['collar']
kit = S.camera_kit(); ti = S.T_inner(); mast = kit['mast']; hc = S.h0_collar()
bu = {2.0: S.g0_bushings(2.0), 1.6: S.g0_bushings(1.6)}                    # head 2.0 = highest above TI; head 1.6 = deepest below TI (electrical's value)
ti_old = cq.importers.importStep(HERE + '/out/TI_mastslot.step')
R['TI'] = dict(valid=ti.val().isValid(), solids=len(ti.solids().vals()), vol=V(ti), vol_mastslot=V(ti_old), dvol=round(V(ti) - V(ti_old), 2),
               dvol_analytic=round(-2 * math.pi / 4 * (A['d'] ** 2 - A['d_prev'] ** 2) * 3.0, 2), mass_kg=round(V(ti) / 1e6 * 1.19, 3),
               bbox=[round(v, 3) for v in (lambda b: (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))(ti.val().BoundingBox())])
# ---- A1 webs of the acrylic round the new hole (tools 0..40 high)
hole = cyl(gx, gy, A['d'] / 2, 0, 40); mo = S.mast_opening(0, 40); n = G.ARM_MODULE['ti_notch']
R['web_G0_to_mast_opening'] = dist(hole, mo)
R['web_G0_to_mast_opening_SHARP_corner_point(253.825,34) (electrical 5.15: not on the real R8.355 edge)'] = round(math.hypot(253.825 - gx, 34.0 - gy) - A['d'] / 2, 3)
R['web_G0_to_MD_notch'] = dist(hole, box(n['x'][0], n['x'][1], n['y'][0], n['y'][1], 0, 40))
R['web_G0_to_TI_screw_hole'] = dist(hole, cyl(160.0, 104.0, 2.25, 0, 40))
out_ = box(100, 450, -400, 400, 0, 40).cut(S.T_inner(stereo=False).union(box(100, 450, -400, 400, G.ZT, 40)).union(box(100, 450, -400, 400, 0, G.ZT - 3)))   # everything that is NOT acrylic in the deck plane
hl = cyl(gx, gy, A['d'] / 2 + 0.02, G.ZT - 2.9, G.ZT - 0.1)
R['web_G0_to_any_other_TI_edge_min'] = dist(hl, out_.cut(cyl(gx, gy, A['d'] / 2 + 0.05, 0, 40)))
R['acrylic_rule'] = dict(t=3.0, sendcutsend='acrylic FAQ guideline: hole to edge >= 1.5 x thickness = 4.5 (sendcutsend.com/materials/acrylic, read 2026-12-04); this folder used >= 1 t before',
                         web_over_t=round(R['web_G0_to_mast_opening'][0] / 3.0, 2))
R['bushing'] = dict(pn=q['pn'], side=A.get('side'), head_under_TI_dz=[[round(G.ZT - 3 - 2.0, 2), G.ZT - 3], [round(G.ZT - 3 - 1.6, 2), G.ZT - 3]], finger_top_dz=[round(G.ZT - 3 - 2.0 + q['h'], 2), round(G.ZT - 3 - 1.6 + q['h'], 2)],
                    panel=3.0, panel_max_for_latch=q['panel_max'], overlap_TI=[ovl(bu[2.0], ti), ovl(bu[1.6], ti)], head_over_hole_edge=round((q['head_d'] - A['d']) / 2, 3))
sleeve = cq.importers.importStep(HERE + '/out/sleeve2_B_pre_g0.step')
sol = sleeve.solids().vals(); R['sleeve_step'] = dict(file='out/sleeve2_B_pre_g0.step (mast-slot export 2026-12-04 00:11; every part except TI is unchanged)', solids=len(sol))
def label(s):
    b = s.BoundingBox(); return '%.0f..%.0f/%.0f..%.0f/%.0f..%.0f' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)
def is_ti(s): b = s.BoundingBox(); return abs(b.zmin - (G.ZT - 3)) < 0.01 and abs(b.zmax - G.ZT) < 0.01 and b.xlen > 200
def is_usb(s): b = s.BoundingBox(); return b.ylen < 13 and b.xlen < 30 and (b.zlen > 300 or (b.zmin > 440 and b.ylen > 11.5 and b.xlen < 17))
others = [s for s in sol if not is_ti(s) and not is_usb(s)]
R['sleeve_solids_used'] = len(others)
mod = {}
AD = os.path.join(G.CAD, 'arm_b', 'out')
for k in ('AT06_plug', 'AT04_receptacle', 'AT_finger_zone', 'CB1', 'MD', 'JBP', 'F_AT_M4x16', 'F_CB1_M6x16', 'F_MD_M6x16', 'F_JB_M6x16', 'ABR', 'ABF', 'S1_env'):
    f = os.path.join(AD, 'module_%s.step' % k)
    if os.path.exists(f): mod[k] = cq.importers.importStep(f).val().translate(cq.Vector(G.J1X, G.J1Y, 0))
R['arm_module_parts_loaded'] = sorted(mod)
# leads: electrical/carriage/carriage_fit.py CABLES (r19c rev 2, file 2026-12-04 05:31) + calc/h0_r19.json U0 break-out
H0 = dict(L=[(201.5, 103, -21), (201.5, 103, -3, 15), (201.5, 50, -3, 20), (251, 50, -12, 12.8), (251, 50, 23)],
          R=[(233.5, 103, -21), (233.5, 103, 8, 20), (234, 40, 8, 20), (237, -28, -2, 19), (251, -50, -12, 12.8), (251, -50, 23)])
U0 = dict(L=[(197, 58.3, -109.2), (178, 58.3, -109.2, 15), (178, 58.3, -40, 24), (212, 53, -16, 24), (228, 50, -7.82)],
          R=[(197, 41.5, -109.2), (175, 41.5, -109.2, 15), (176, 41.5, -50, 24), (230, 20, -14, 24), (236.2, -10, 0.65)])
LEAD_D = 10.4   # under-deck H0 (+ U0) tubes of the OTHER lead: electrical's conservative modelled diameter (H0 alone is d8.3 where it passes the L bushing)
OX = CO.get('off_x', 0.0)
OWN = {sd_: cyl(gx + OX, s__ * gy, CO['grip']['min'] / 2, CO['z'][0] - CO['grip']['z_below'], CO['z'][0] - CO['grip']['z_below'] + CO['grip']['length']) for s__, sd_ in ((1, 'L'), (-1, 'R'))}   # the sleeved H0 through collar + bushing
T = {('H0', k): tube(v, LEAD_D) for k, v in H0.items()}; T.update({('U0', k): tube(v, 6.2) for k, v in U0.items()})
brk = [(243.3, 50, 28), (243.3, 50, 48, 12.8), (195.5, 70, 25, 12.8), (195.5, 88, 25)]
T[('U0 break-out', 'L')] = tube(brk, 6.2); T[('U0 break-out', 'R')] = tube([(p[0], -p[1]) + tuple(p[2:]) for p in brk], 6.2)
JB = {s_: box(186.0, 205.0, *sorted((s_ * 88.0, s_ * 120.0)), 20.5, 29.5) for s_ in (1, -1)}
f = G.MAST['foot']
def m8(s_): return cyl(f['m8'][0], s_ * f['m8'][1], 8.0, G.MAST['t'], G.MAST['t'] + 1.6).union(cyl(f['m8'][0], s_ * f['m8'][1], 6.5, G.MAST['t'] + 1.6, G.MAST['t'] + 9.6))
tp = box(305.0, 335.0, 25.0, 55.0, 0.0, G.ZT - 3)
bar = box(259.0, 299.0, -320.0, 320.0, -40.0, 0.0)                                              # crossbar (40 x 40, top at dz 0)
def side(w, s_): return W(w).intersect(box(150, 350, *sorted((0, s_ * 150)), -60, 80))
# riser straight: where the R12.8 corner at (251, +-50, -12) ends on the vertical leg
a_ = np.array([201.5 - 251, 0, -3 + 12.0]); a_ /= np.linalg.norm(a_); th = math.acos(float(a_ @ np.array([0, 0, 1.0])))
R['H0_L_riser_vertical_from_dz'] = round(-12 + 12.8 / math.tan(th / 2), 2)
for s_, sd in ((1, 'L'), (-1, 'R')):
    oth = 'R' if sd == 'L' else 'L'; r = {}
    for ht in (2.0, 1.6):
        g = side(bu[ht], s_); k = 'head%.1f' % ht
        d_ = sorted((dist(g, o) + [label(o)] for o in others), key=lambda v: v[0])
        r[k] = dict(to_mast=dist(g, mast), to_sleeve_parts_not_TI_min2=[[v[0], v[3], v[1]] for v in d_[:2]], overlap_sleeve_parts=sum(ovl(g, o) for o in others if dist(g, o)[0] < 0.01),
                    to_foot_M8_head_washer=dist(g, m8(s_))[0], to_bar_top=dist(g, bar)[0], to_TP_pad=dist(g, tp if s_ > 0 else tp.mirror('XZ'))[0],
                    to_kit_bracket_hood_camera_usb=min(dist(g, kit[kk])[0] for kk in ('bracket', 'hood', 'camera', 'usb', 'standoffs', 'mask')),
                    to_X10_X11_joint_box=dist(g, JB[s_])[0], to_U0_breakout_tube_d6=dist(g, T[('U0 break-out', sd)]),
                    own_H0_sleeve_room_in_ID=dist(g, OWN[sd])[0], to_other_H0_tube=dist(g, T[('H0', oth)]),
                    to_U0_tubes_under_deck={kk: dist(g, T[('U0', kk)])[0] for kk in ('L', 'R')}, head_edge_to_mast_opening_plan=dist(cyl(gx, s_ * gy, q['head_d'] / 2, 0, 40), mo)[0])
        if sd == 'L':
            r[k]['to_arm_module_parts'] = dict(sorted(((kk, dist(g, v)[0]) for kk, v in mod.items()), key=lambda kv: kv[1])[:4])
        else:
            r[k]['to_arm_module_parts_mirrored_L_set_min'] = min(dist(g.mirror('XZ'), v)[0] for v in mod.values())
    # collar (both halves + screws) of this side
    ca, cb_, cs = side(hc['a'], s_), side(hc['b'], s_), side(hc['screws'], s_); call = ca.union(cb_).union(cs)
    c = dict(valid=[ca.val().isValid(), cb_.val().isValid()], solids=[len(ca.solids().vals()), len(cb_.solids().vals())], vol=[V(ca), V(cb_)], mass_g=[round(V(ca) * 1.27e-3, 2), round(V(cb_) * 1.27e-3, 2)],
             overlap=dict(a_b=ovl(ca, cb_), a_screws=ovl(ca, cs), b_screws=ovl(cb_, cs), own_H0=ovl(call, OWN[sd]), bushing_head1p6=ovl(call, side(bu[1.6], s_))),
             gap_to_bushing_bottom=[dist(call, side(bu[1.6], s_))[0], dist(call, side(bu[2.0], s_))[0]],
             to_other_H0_tube=dist(call, T[('H0', oth)]), to_U0_tubes={kk: dist(call, T[('U0', kk)])[0] for kk in ('L', 'R')},
             to_mast=dist(call, mast), to_foot_M8=dist(call, m8(s_))[0], to_bar_top=dist(call, bar)[0], to_TI_underside=dist(call, ti)[0],
             to_sleeve_parts_min=min(dist(call, o)[0] for o in others), own_H0_tube_in_bore=dist(ca, OWN[sd])[0],
             axis_to_ribs_half_a=dist(ca, cyl(gx + OX, s_ * gy, 0.005, CO['z'][0], CO['z'][1]))[0], axis_to_ribs_half_b=dist(cb_, cyl(gx + OX, s_ * gy, 0.005, CO['z'][0], CO['z'][1]))[0],
             pocket_outside_bushing_bore_mm3=V(cyl(gx + OX, s_ * gy, CO['pocket']['r'], 0, 1).intersect(box(gx + OX - 30, gx + OX + CO['pocket']['ch_x'], s_ * gy - CO['pocket']['ch_hy'], s_ * gy + CO['pocket']['ch_hy'], 0, 1)).cut(cyl(gx, s_ * gy, q['id'] / 2, -1, 2))),
             sleeve_env_max_to_bushing_bore_wall=round(q['id'] / 2 - OX - CO.get('grip', dict(max=CO['sleeve']['env_max']))['max'] / 2, 2))
    rot = {}
    for ang in range(0, 360, 15):
        cr = call.rotate((gx + OX, s_ * gy, 0), (gx + OX, s_ * gy, 1), ang)
        rot[ang] = min(dist(cr, T[('H0', oth)])[0], dist(cr, mast)[0], dist(cr, m8(s_))[0])
    c['any_rotation_min_to_H0other_mast_M8'] = [min(rot.values()), min(rot, key=rot.get)]
    c['max_radius'] = round(max(math.hypot(v.X - gx - OX, v.Y - s_ * gy) for v in call.vertices().vals()), 2)
    r['collar'] = c
    gtop = side(bu[1.6], s_).intersect(box(0, 500, -500, 500, G.ZT + 0.01, 100)); bt_ = gtop.val().BoundingBox()
    r['above_TI'] = dict(what='finger ring only (the head is under TI)', dia=[q['body_d'], 2 * q['finger_r']], top_dz=[round(G.ZT - 3 - 2.0 + q['h'], 2), round(G.ZT - 3 - 1.6 + q['h'], 2)],
                         height_above_TI=[round(q['h'] - 2.0 - 3.0, 2), round(q['h'] - 1.6 - 3.0, 2)], was_head_on_top='d24.2 x 1.6-2.0',
                         to_arm_module_min=(min(dist(gtop, v)[0] for v in mod.values()) if sd == 'L' else None), to_U0_breakout=dist(gtop, T[('U0 break-out', sd)])[0], to_X10_box=dist(gtop, JB[s_])[0])
    r['bundle_in_ID'] = dict(ID=q['id'], enclosing_circle='see pack results (scratch pack.py) in FROZEN.md', rule='+4')
    R['G0_' + sd] = r
R['X10_box_on_TI'] = dict(to_new_hole_edge=dist(JB[1], hole)[0], overlap_TI=ovl(JB[1].translate((0, 0, 0.01)), ti))
# collar walls round the M2 holes (ring grown until it leaves the part)
def wallx(part, y, z, r0, X0, X1):
    for w_ in np.arange(0.2, 6.01, 0.1):
        ring = cq.Workplane('YZ', origin=(X0, 0, 0)).center(y, z).circle(r0 + w_).circle(r0 + 0.01).extrude(X1 - X0)
        if V(ring) - V(ring.intersect(part)) > 0.02: return round(float(w_ - 0.1), 1)
    return 6.0
zm = sum(CO['z']) / 2
R['collar_walls'] = dict(pilot_wall_min=min(wallx(hc['a'], gy + sy * CO['sy'], zm, CO['pilot'] / 2, gx + OX - (CO['screw']['l'] - CO['ear']['x'][1]), gx + OX - CO['gap'] / 2 - 0.2) for sy in (1, -1)),
                         clearance_wall_min=min(wallx(hc['b'], gy + sy * CO['sy'], zm, CO['clear'] / 2, gx + OX + CO['gap'] / 2 + 0.2, gx + OX + CO['ear']['x'][1] - 0.2) for sy in (1, -1)),
                         engaged=round(CO['screw']['l'] - (CO['ear']['x'][1] - CO['gap'] / 2) - CO['gap'], 2), under_head=round(CO['ear']['x'][1] - CO['gap'] / 2, 2),
                         tip_inside_ear=round(-CO['ear']['x'][0] - (CO['screw']['l'] - CO['ear']['x'][1]), 2), bearing_on_bushing_end_mm2=round(V(cyl(gx, gy, q['head_d'] / 2, CO['z'][1] - 0.2, CO['z'][1]).cut(cyl(gx, gy, q['id'] / 2, 0, 20)).intersect(hc['a'].union(hc['b']))) / 0.2, 1),
                         head_on_TI_underside_mm2=round(math.pi * ((q['head_d'] / 2) ** 2 - (A['d'] / 2) ** 2), 1),
                         g2_collar={k: v for k, v in CO.items()})
# ---- A3 assembly: what passes what
R['pass_through'] = dict(bushing_ID=q['id'], bare_hole=A['d'], XT30_2p2_F_plug_section=[13.5, 14.4], XT30_diag=round(math.hypot(13.5, 14.4), 1), SM6_housing=[15.7, 8.7], SM6_diag=round(math.hypot(15.7, 8.7), 1),
    note='XT30 section = the fit envelope in carriage_fit.py (13.5 x 14.4 incl. boot), SM 6-pin = README r19c (mated 23 x 15.7 x 8.7). Rigid nylon ID 15.9: neither passes the bushing; both pass the bare d22.2 hole; AT06-12SA passes neither')
# ---- B regulator clamshell
if G.REG['on']:
    D = G.REG; rb, rl, rm, rs = kit['regbase'], kit['reglid'], kit['reg'], kit['regscrews']
    bb = lambda w: [round(v, 2) for v in (lambda b: (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))(W(w).val().BoundingBox())]
    B = dict(base=dict(valid=rb.val().isValid(), solids=len(rb.solids().vals()), vol=V(rb), bbox=bb(rb), mass_g=round(V(rb) * 1.27e-3 * 1.0, 2)),
             lid=dict(valid=rl.val().isValid(), solids=len(rl.solids().vals()), vol=V(rl), bbox=bb(rl), mass_g=round(V(rl) * 1.27e-3, 2)),
             module=dict(bbox=bb(rm), vendor_step_bbox=[7.62, 11.43, 4.17], drawing=[7.6, 11.4, '1.02 + 1.8 + 1.4 = 4.22'], edge_tol=0.3))
    pairs = dict(base_lid=(rb, rl), base_module=(rb, rm), lid_module=(rl, rm), base_screws=(rb, rs), lid_screws=(rl, rs), base_mast=(rb, mast), lid_mast=(rl, mast),
                 base_usb=(rb, kit['usb']), lid_usb=(rl, kit['usb']), screws_usb=(rs, kit['usb']), base_bracket=(rb, kit['bracket']), lid_bracket=(rl, kit['bracket']), usb_bracket=(kit['usb'], kit['bracket']), usb_mast=(kit['usb'], mast))
    B['overlap_mm3'] = {k: ovl(a, b) for k, (a, b) in pairs.items()}
    B['dist'] = {k: dist(a, b)[0] for k, (a, b) in pairs.items()}
    x0 = G.MAST['web_x1']; z0 = D['z']
    B['module_in_recess'] = dict(side_play=round((D['pocket'][0] - D['mod'][0]) / 2, 2), end_play=round((D['pocket'][1] - D['mod'][1]) / 2, 2), side_play_at_board_max=round((D['pocket'][0] - D['mod'][0] - 0.6) / 2, 2),
                                 end_play_at_board_max=round((D['pocket'][1] - D['mod'][1] - 0.6) / 2, 2), under_pad_play=dist(rl, rm)[0], floor_under_module=D['floor'], under_pad_play_at_max_material=round(D['t_play'], 2), mod_max_t=D['mod_max_t'],
                                 module_body='vendor STEP ' + D['mod_step'].split('/')[-1], module_vol=V(rm), module_floor_gap=dist(rm, box(x0, x0 + D['floor'], -5, 5, z0 - 5, z0 + 5))[0])
    B['provisional_inputs'] = dict(cable_entry_d=D['cable']['d'], lead_proxy_d=G.MAST_DECK['usb']['d'], placeholder_lead_OD=4.5, entry_radial_play_at_4p5=round((D['cable']['d'] - 4.5) / 2, 2))
    R['grip'] = dict(sleeve=CO['sleeve'], grip_sleeve=CO.get('grip'), grip_zone_dz=[CO['z'][0] - CO['grip']['z_below'], CO['z'][0] - CO['grip']['z_below'] + CO['grip']['length']], tip_nominal=CO['rib_tip'], tip_band_electrical=CO['rib_tip_band'], tip_printed=[round(CO['rib_tip'] - CO['print_tol_d'], 2), round(CO['rib_tip'] + CO['print_tol_d'], 2)], bite_nominal_tip=[round((CO['grip']['min'] - CO['rib_tip']) / 2, 3), round((CO['grip']['max'] - CO['rib_tip']) / 2, 3)], bite_with_print_tol=[round((CO['grip']['min'] - CO['rib_tip'] - CO['print_tol_d']) / 2, 3), round((CO['grip']['max'] - CO['rib_tip'] + CO['print_tol_d']) / 2, 3)], wall_left_min=round(0.542 - (CO['grip']['max'] - CO['rib_tip'] + CO['print_tol_d']) / 2, 3), halves_apart_before_tightening=[round(CO['grip']['min'] - CO['rib_tip'], 3), round(CO['grip']['max'] - CO['rib_tip'], 3)], axial_window_for_both_ribs_on_sleeve=dict(up=round(CO['z'][0] + CO['rib']['z'][0] - CO['rib']['w'] / 2 - (CO['z'][0] - CO['grip']['z_below']), 2), down=round(CO['z'][0] - CO['grip']['z_below'] - R['H0_L_riser_vertical_from_dz'], 2)), H0_riser_straight_from_dz=R['H0_L_riser_vertical_from_dz'], grip_sleeve_wall_from_ODs=dict(at_min=round((CO['grip']['min'] - CO['sleeve']['min']) / 2, 3), at_max=round((CO['grip']['max'] - CO['sleeve']['max']) / 2, 3)), rib_d=CO['rib_d'], bore=CO['bore'], radial_squeeze=CO['squeeze'], gap_at_min=CO['gap'], gap_at_max=round(CO['gap'] + 2 * (CO['squeeze']['max'] - CO['squeeze']['min']), 2),
        M2_engaged_at_min=R['collar_walls']['engaged'], M2_engaged_at_max=round(R['collar_walls']['engaged'] - 2 * (CO['squeeze']['max'] - CO['squeeze']['min']), 2), ribs_z=[round(CO['z'][0] + z_, 2) for z_ in CO['rib']['z']], rib_w=CO['rib']['w'], rib_flat=round(CO['rib']['w'] - 2 * CO['rib']['edge_r'], 2),
        noses=dict(r=CO['pocket']['nose_r'], xy=CO['pocket']['nose_xy'], seat_half_angle_deg=round(math.degrees(math.asin(CO['pocket']['nose_xy'][1] / (CO['rib_d'] / 2 + CO['pocket']['nose_r']))), 1), nose_force_per_clamp_force=round(0.5 / math.cos(math.asin(CO['pocket']['nose_xy'][1] / (CO['rib_d'] / 2 + CO['pocket']['nose_r']))), 2)),
        U0='NOT gripped: loose in the pocket (mouth %.1f wide, chamber %.1f wide to r %.1f); pocket free area vs U0 section below' % (2 * CO['pocket']['hy'], 2 * CO['pocket']['ch_hy'], CO['pocket']['r']),
        pocket_free_mm2=round(V(cyl(gx + OX, gy, CO['pocket']['r'], 0, 1).intersect(box(gx + OX - 30, gx + OX + CO['pocket']['ch_x'], gy - CO['pocket']['ch_hy'], gy + CO['pocket']['ch_hy'], 0, 1)).union(box(gx + OX + CO['pocket']['ch_x'] - 0.01, gx + OX, gy - CO['pocket']['hy'], gy + CO['pocket']['hy'], 0, 1)).cut(cyl(gx + OX, gy, CO['sleeve']['env_max'] / 2, -1, 2))), 1),
        U0_section_mm2=dict(Gore_DXN2604_plus_VBUS_sleeved_2p7_plus_3x1p7=round(math.pi / 4 * (2.0 ** 2 + 2.7 ** 2 + 3 * 1.7 ** 2), 1)), data_cable_radial_room_at_grip_max=round(CO['pocket']['r'] - CO['grip']['max'] / 2, 2),
        enclosing_circle_packed=dict(grip_max_8p654_Gore_VBUS2p7_3x1p7=11.36, grip_nom_8p35_Gore_VBUS2p5_3x1p6=10.86,  method='SLSQP circle packing, scratch pack2.py; the grip sleeve runs through the bushing'), plus4_rule_margin_ID15p9=dict(grip_max=round(15.9 - 11.36 - 4, 2), grip_nom=round(15.9 - 10.86 - 4, 2)))
    R['pull_50N'] = dict(path='collar (clamped on the H0 sleeve) -> bushing head underside -> TI underside -> TI screws / edges; the snap latch carries nothing',
        collar_on_head_MPa=round(50.0 / R['collar_walls']['bearing_on_bushing_end_mm2'], 2), head_on_TI_MPa=round(50.0 / R['collar_walls']['head_on_TI_underside_mm2'], 2),
        head_shear_MPa_at_t1p6=round(50.0 / (math.pi * A['d'] * 1.6), 2), nylon66_yield_MPa='~ 50-80 (dry / conditioned)', TI_bending_MPa_estimate=20, cast_acrylic_flexural_MPa='~ 100')
    # walls round the pilots (exact: pilot cylinder grown until it leaves the base)
    def wall(c_y, c_z, r0, part, X0, X1):
        for w_ in np.arange(0.2, 6.01, 0.1):
            ring = cq.Workplane('YZ', origin=(x0 + X0, 0, 0)).center(c_y, z0 + c_z).circle(r0 + w_).circle(r0 + 0.01).extrude(X1 - X0)
            if V(ring) - V(ring.intersect(part)) > 0.02: return round(float(w_ - 0.1), 1)
        return 6.0
    bs = D['boss']; wg = D['wing']
    B['pilot_wall_M2_min'] = min(wall(-s_ * bs['y'], s_ * bs['z'], bs['pilot'] / 2, rb, bs['pilot_floor'] + 0.1, D['floor'] + D['seat']) for s_ in (1, -1))
    B['vents_mm2'] = dict(side=2 * 1.5 * 8.0, lid=4 * 1.5 * 10.0, side_slot_open_mm3=[round(1.5 * 8.0 * (D['hy'] - D['cav'][0]) - V(box(x0 + 4.4, x0 + 5.9, *sorted((s_ * D['cav'][0], s_ * D['hy'])), *sorted((z0 + s_ * 5.5, z0 + s_ * 13.5))).intersect(rb)), 2) for s_ in (1, -1)])
    B['pilot_wall_M2_upper_part_min'] = min(wall(-s_ * bs['y'], s_ * bs['z'], bs['pilot'] / 2, rb, D['floor'] + D['seat'] + 0.1, D['depth'] - 0.1) for s_ in (1, -1))
    B['wing_hole_wall_min'] = min(wall(s_ * wg['hole_y'], 0.0, wg['d'] / 2, rb, 0.1, D['depth'] - 0.1) for s_ in (1, -1))
    B['M2x8'] = dict(lid=D['lid'], engaged=round(D['screw']['l'] - D['lid'], 2), engaged_D=round((D['screw']['l'] - D['lid']) / 2.0, 2), pilot_depth=round(D['depth'] - bs['pilot_floor'], 2), tip_to_pilot_floor=round(D['depth'] - bs['pilot_floor'] - (D['screw']['l'] - D['lid']), 2))
    web_holes = [cq.Workplane('YZ', origin=(x0 - 10, 0, 0)).center(s_ * 16.0, 360.0).circle(2.25).extrude(40) for s_ in (1, -1)]
    B['wing_hole_concentric_with_web_hole'] = [round(V(h_.intersect(rb)) - (math.pi * (2.25 ** 2 - (wg['d'] / 2) ** 2) * D['depth']), 3) for h_ in web_holes]
    B['web_hole_exists_in_mast_mm3_left'] = [V(cq.Workplane('YZ', origin=(x0 - 5, 0, 0)).center(s_ * 16.0, 360.0).circle(2.2).extrude(7).intersect(mast)) for s_ in (1, -1)]
    ch = box(x0, G.MAST['x'][1], -(G.MAST['hy'] - G.MAST['t']), G.MAST['hy'] - G.MAST['t'], 0, 425)
    allc = rb.union(rl).union(rs)
    B['inside_channel_envelope'] = dict(outside_mm3=round(V(allc) - V(allc.intersect(ch)), 3), to_flange_tip_plane_x=round(G.MAST['x'][1] - bb(allc)[1], 2), to_flange_inner_face_y=round(G.MAST['hy'] - G.MAST['t'] - max(abs(bb(allc)[2]), abs(bb(allc)[3])), 2),
                                        to_bracket_leg_bottom_z=round(G.CAM['leg_z0'] - bb(allc)[5], 2), top_to_mast_top=round(G.MAST['z'][1] - bb(allc)[5], 2))
    sw = [(float(dz), dist(ti.translate((0, 0, float(dz))), allc)[0], dist(ti.translate((0, 0, float(dz))), kit['usb'])[0]) for dz in np.arange(290.0, 400.0, 5.0)]
    B['TI_liftoff_sweep_dz290_395'] = dict(min_to_clamshell=min(s[1] for s in sw), min_to_usb=min(s[2] for s in sw))
    tie_strap = box(x0 - G.MAST['t'] - 1.2, x0 - G.MAST['t'], -18.0, 18.0, 358.5, 361.5)                 # 2.5 x 1.2 strap across the web rear face between the two holes
    B['mount_tie_strap_vs_TI_lifted'] = min(dist(ti.translate((0, 0, float(dz))), tie_strap)[0] for dz in (335.0, 338.5, 340.0, 341.5, 345.0))
    m4 = None
    for s_ in (1, -1):
        b_ = cq.Workplane('YZ', origin=(x0 - G.MAST['t'] - 2.2, 0, 0)).center(s_ * 16.0, 360.0).circle(3.8).extrude(2.2)
        m4 = b_ if m4 is None else m4.union(b_)
    B['alt_M4x10_heads_vs_TI_lifted'] = dict(min_dist=min(dist(ti.translate((0, 0, float(dz))), m4)[0] for dz in (338.5, 340.0, 341.5)), overlap_mm3=ovl(ti.translate((0, 0, 340.0)), m4),
                                             engaged=round(10.0 - G.MAST['t'], 2), tip_below_wing_top=round(D['depth'] - (10.0 - G.MAST['t']), 2))
    # lead length from the camera plug to the cut (upper cavity wall): plug body bottom -> run
    ub = [s for s in kit['usb'].solids().vals()]
    B['usb_solids'] = [dict(vol=round(s.Volume(), 1), bbox=bb(s)) for s in ub]
    R['REG'] = B
else: R['REG'] = 'deleted 2026-12-04 EC2 (MP1584 module architecture: no stereo S9V11F5)'; bb = lambda w: [round(v, 2) for v in (lambda b: (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))(W(w).val().BoundingBox())]
if G.PS11['on']:
    P = G.PS11; pb, pm, psc = kit['psbase'], kit['ps11'], kit['psscrews']; zp = P['z']
    xb = P['plate'] + P['air'] + P['below']; xtop = xb + P['board'][2] + P['above']
    Q = dict(base=dict(valid=pb.val().isValid(), solids=len(pb.solids().vals()), vol=V(pb), bbox=bb(pb), mass_g=round(V(pb) * 1.27e-3, 2)), module=dict(bbox=bb(pm), vol=V(pm), body='vendor STEP' if len(pm.faces().vals()) > 50 else 'BOX FALLBACK'))
    pp = dict(base_module=(pb, pm), base_screws=(pb, psc), module_screws=(pm, psc), base_mast=(pb, mast), base_usb=(pb, kit['usb']), module_usb=(pm, kit['usb']), base_regbase=(pb, rb), usb_mast=(kit['usb'], mast), usb_regbase=(kit['usb'], rb))
    Q['overlap_mm3'] = {k: ovl(a, b) for k, (a, b) in pp.items()}; Q['dist'] = {k: dist(a, b)[0] for k, (a, b) in pp.items()}
    plate = box(x0, x0 + P['plate'], -30, 30, zp - 30, zp + 30)
    fp = lambda X0, X1, Z0, Z1: box(x0 + X0, x0 + X1, P['y0'], P['y0'] + P['board'][0], zp + Z0, zp + Z1)      # prisms on the board footprint
    xr1 = xtop + P['rail_over']
    Q['free_air'] = dict(underside_parts_to_plate=dist(pm, plate)[0], petg_in_front_of_footprint_mm3=V(fp(xtop, 60, -P['board'][1] / 2, P['board'][1] / 2).intersect(pb)),
                         petg_between_plate_and_board_in_footprint_mm3_posts_only=V(fp(P['plate'] + 0.01, xb, -P['board'][1] / 2, P['board'][1] / 2).intersect(pb)),
                         petg_above_board_edge_in_plume_mm3=V(box(x0 + P['plate'] + 0.01, x0 + 60, P['y0'] - P['side_play'], P['y0'] + P['board'][0] + P['side_play'], zp + P['board'][1] / 2, zp + 300).intersect(pb.union(rb).union(rl))),
                         front_of_tallest_part_to_flange_tip_plane=round(G.MAST['x'][1] - x0 - xtop, 2), board_edge_to_rails=P['side_play'], rails_proud_of_tallest_part=P['rail_over'], rail_inner_gap=round(P['board'][0] + 2 * P['side_play'], 2),
                         next_body_above_in_channel=dict(name='regulator clamshell base (KIT_regbase) lower tie tongue', gap_dz=round(bb(rb)[4] - (zp + P['board'][1] / 2), 1), in_footprint_column_mm3=V(box(x0, x0 + 60, P['y0'], P['y0'] + P['board'][0], zp, zp + 300).intersect(rb.union(rl)))),
                         ends='top and bottom open over the full %.1f x %.1f section' % (P['board'][0] + 2 * P['side_play'], xr1 - P['plate']))
    hd = pm.intersect(psc)
    Q['module_screw_overlap_bbox'] = (bb(hd) if V(hd) > 0 else None)
    Q['wires'] = dict(pad_edge_dz=round(zp - P['board'][1] / 2, 2), clear_below_to_dz=round(zp - P['board'][1] / 2 - 12.0, 2), usb_in_12mm_zone=dist(box(x0, x0 + 32, P['y0'], P['y0'] + P['board'][0], zp - P['board'][1] / 2 - 12.0, zp - P['board'][1] / 2), kit['usb'])[0], web_slot_top_dz=G.MAST['cable_slot']['dz'][1])
    allp = pb.union(psc)
    Q['inside_channel'] = dict(outside_mm3=round(V(allp) - V(allp.intersect(ch)), 3), to_flange_tip_plane_x=round(G.MAST['x'][1] - bb(allp)[1], 2), to_flange_inner_face_y=round(G.MAST['hy'] - G.MAST['t'] - max(abs(bb(allp)[2]), abs(bb(allp)[3])), 2))
    Q['TI_liftoff_min'] = min(dist(ti.translate((0, 0, float(dz))), allp)[0] for dz in np.arange(80.0, 125.0, 5.0))
    Q['posts'] = dict(height=round(P['air'] + P['below'], 2), pilot_wall_tip=round((P['post']['tip_d'] - P['post']['pilot']) / 2, 2), pilot_wall_shaft=round((P['post']['d'] - P['post']['pilot']) / 2, 2), M2x6_engaged=round(P['screw']['l'] - P['board'][2], 2),
                      tip_deflection_mm_at_5N=round(5.0 * (P['air'] + P['below']) ** 3 / (3 * 2000.0 * math.pi * P['post']['d'] ** 4 / 64), 3))
    Q['tie_holes_concentric'] = [V(h_.translate((0, 0, zp - 360.0)).intersect(pb)) for h_ in web_holes] if False else 'd3.8 at y +-16 (same pattern as the clamshell)'
    R['PS11'] = Q
else: R['PS11'] = 'deleted 2026-12-04 (camera pass 4: one RECOM on the injector board)'
ud = G.MAST_DECK['usb']; sl = G.MAST['cable_slot']
web_solid = box(G.MAST['web_x1'] - G.MAST['t'], G.MAST['web_x1'], -G.MAST['hy'], G.MAST['hy'], 0, 425)
R['lead_route'] = dict(R=ud['R'], d=ud['d'], sbend_slot=dict(start_dz=ud['slot_start']), jog_y='none (clamshell deleted)',
                       usb_to_mast=dist(kit['usb'], mast), usb_overlap_mast=ovl(kit['usb'], mast), usb_solids=len(kit['usb'].solids().vals()), unchanged_note='upper tail 265 -> 266 over 3 mm (1 mm step beside the bracket leg) is not an R 18 bend')
json.dump(R, open(HERE + '/out/verify_g0.json', 'w'), indent=1, default=str); print(json.dumps(R, indent=1, default=str))
a = cq.Assembly(); a.add(ti, name='TI'); a.add(bu[2.0], name='G0'); a.add(hc['a'], name='HCa'); a.add(hc['b'], name='HCb'); a.add(hc['screws'], name='HCs')
for k, w in kit.items(): a.add(w, name='KIT_' + k)
a.save(HERE + '/out/g0_reg_local.step')
gg = S.h0_gauge() if hasattr(S, 'h0_gauge') else S2.h0_gauge()
for k_, w_ in gg.items(): cq.exporters.export(w_, HERE + '/out/h0_gauge_%s.step' % k_); print('gauge', k_, w_.val().isValid(), len(w_.solids().vals()), round(w_.val().Volume(), 1), G.ARM_MODULE['collar']['gauge']['length'][k_])
cq.exporters.export(ti, HERE + '/out/TI_g0.step'); cq.exporters.export(rb, HERE + '/out/reg_clamshell_base.step'); cq.exporters.export(rl, HERE + '/out/reg_clamshell_lid.step')
cq.exporters.export(side(hc['a'], 1), HERE + '/out/h0_collar_half_a.step'); cq.exporters.export(side(hc['b'], 1), HERE + '/out/h0_collar_half_b.step')
t2 = cq.importers.importStep(HERE + '/out/TI_g0.step'); print('TI_g0.step re-imported volume', round(t2.val().Volume(), 2), 'solids', len(t2.solids().vals()))
