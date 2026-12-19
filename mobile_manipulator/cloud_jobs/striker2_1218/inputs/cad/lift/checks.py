"""Geometry checks on the real solids: interference over the full travel (incl. both hard stops), clearances, screw stacks,
straight-driver access to every screw, sheet-metal DFM (bend / hole / tap rules), drag-chain loop, mass and CG.
python checks.py  -> out/checks.json + printed report"""
import itertools
import json
import math
import os

import cadquery as cq

import params_lift as P
import lib
from lib import V, box, cyl, comp
import assembly as A
import bought as B
import fab as F

OUT = os.path.join(P.HERE, 'out')
_PAD_SQ = 0.0 if (getattr(P, 'TOP_STOP', None) or {}).get('solid') else 0.5   # rev 5.3c: solid stops (metal on BK12 / plate on the printed block): checked AT contact; was pad 0.5 compressed
ZS = {'hard stop low': P.ZC_STOP_LO - _PAD_SQ, 'min': P.Z_MIN, 'mid': P.Z_MIN + P.STROKE / 2, 'max': P.Z_MAX, 'hard stop high': P.ZC_STOP_HI + _PAD_SQ}
# pairs that touch / nest by design (vendor internals, threads); reported but not counted as clashes
ALLOW = {frozenset(p) for p in [('rail_hgr15_R', 'block_hgh15ca_0'), ('rail_hgr15_R', 'block_hgh15ca_1'), ('rail_hgr15_L', 'block_hgh15ca_2'),
                                ('rail_hgr15_L', 'block_hgh15ca_3'), ('ballscrew_sfu1610', 'bk12'), ('ballscrew_sfu1610', 'bf12'),
                                ('ballscrew_sfu1610', 'coupler'), ('motor_nema24', 'coupler')]}


def reference_base():
    return A.reference_base()


def is_allowed(a, b, v):
    """Overlaps that are modelling conventions, each with a volume cap:
    chain end-link screw heads sit inside the solid chain envelope; ball screw nests in BK/BF bearings and coupler."""
    if frozenset((a, b)) in ALLOW:
        return True
    if v is None:
        return False
    if (a.startswith(('slider_', 'cable_clip_')) or b.startswith(('slider_', 'cable_clip_'))) and (a.startswith(('upright', 'crossbar')) or b.startswith(('upright', 'crossbar'))):
        return True                                        # rev 5.2h: sliders / clip heads live IN the T-slots (the extrusion solid's slot detail is not exact)
    if 'drag_chain' in (a, b) and (a.startswith('hw_') or b.startswith('hw_')):
        return v < 400.0
    if ('switch_lever_lo' in (a, b) or 'switch_lever_hi' in (a, b)) and 'striker' in (a, b):
        return v < 2.0                                     # roller drawn at the nominal lever angle (numerical touch)
    if {a, b} <= {'estop_rear', 'estop_rear_body', 'estop_ring'}:
        return v < 200.0                                   # parts of the one bought e-stop kit touching / nested
    if 'drawwire_wire' in (a, b) and 'hw_carriage_heads' in (a, b):
        return v < 5.0                                     # rev 5.1d: the wire's end ring sits under the M4x10 head on the clamp (by design)
    if 'carriage_plate' in (a, b) and ('bumper_lo' in (a, b) or 'bumper_hi' in (a, b)):
        return v < 300.0                                   # plate edge squeezes the PU pad 0.5 mm at the hard stop (by design)
    return False


def bb_overlap(a, b, gap=0.0):
    return not (a.xmax + gap < b.xmin or b.xmax + gap < a.xmin or a.ymax + gap < b.ymin or b.ymax + gap < a.ymin or a.zmax + gap < b.zmin or b.zmax + gap < a.zmin)


def interf(a, b):
    """Intersection volume; vendor compounds (BK12 = 35 solids) are intersected solid by solid."""
    try:
        return a.intersect(b).Volume()
    except Exception:
        pass
    v = 0.0
    try:
        for sa in a.Solids():
            if sa.Volume() < 300.0:
                continue                                   # skip balls, seals, circlips inside the vendor models
            for sb in b.Solids():
                if sb.Volume() >= 300.0 and bb_overlap(sa.BoundingBox(), sb.BoundingBox()):
                    v += sa.intersect(sb).Volume()
        return v
    except Exception:
        return None


def sweep():
    rows, worst_gap = [], {}
    plate = reference_base()
    for label, zc in ZS.items():
        parts = [p for p in A.build(zc, chain_links=False) if p.name not in ('hw_fixed_shanks', 'hw_fixed_tnuts', 'hw_carriage_shanks', 'hw_carriage_tnuts')]
        parts.append(A.Part('REF_base_plate', plate, 'ref', (0, 0, 0), 0))
        bbs = {p.name: p.shape.BoundingBox() for p in parts}
        for a, b in itertools.combinations(parts, 2):
            if a.name.startswith('REF') and b.name.startswith('REF'):
                continue
            if not (a.moving or b.moving) and label != 'mid':
                continue                                   # fixed-fixed pairs once
            if a.moving and b.moving and label != 'mid' and 'drag_chain' not in (a.name, b.name):
                continue                                   # carriage-internal pairs once
            if not bb_overlap(bbs[a.name], bbs[b.name], 0.0):
                continue
            v = interf(a.shape, b.shape)
            if v is None or v > 1e-3:
                rows.append(dict(at=label, zc=zc, a=a.name, b=b.name, volume=None if v is None else round(v, 3),
                                 allowed=is_allowed(a.name, b.name, v)))
    return rows


def named_clearances(limit=8.0):
    """Minimum distance of every moving-vs-fixed pair (and chain vs everything) whose bounding boxes come within `limit` mm, over the travel."""
    out = {}
    for label, zc in ZS.items():
        parts = [p for p in A.build(zc, chain_links=False) if p.name not in ('hw_fixed_shanks', 'hw_fixed_tnuts', 'hw_carriage_shanks', 'hw_carriage_tnuts')]
        parts.append(A.Part('REF_base_plate', reference_base(), 'ref', (0, 0, 0), 0))
        bbs = {p.name: p.shape.BoundingBox() for p in parts}
        for a, b in itertools.combinations(parts, 2):
            if a.moving == b.moving and 'drag_chain' not in (a.name, b.name):
                continue
            if frozenset((a.name, b.name)) in ALLOW or not bb_overlap(bbs[a.name], bbs[b.name], limit):
                continue
            try:
                d = a.shape.distance(b.shape)
            except Exception:
                continue
            k = f'{a.name} | {b.name}'
            if d <= limit and (k not in out or d < out[k][0]):
                out[k] = (round(d, 2), label)
    return out


def screw_stacks():
    rows = []
    for sc in A.fixed_screws() + A.carriage_screws():
        name, d, L = P.HW[sc.spec]
        proj = L - sc.stack
        ok, note = True, ''
        if sc.into == 'tnut':
            tn = P.TNUT_M8 if d == 8 else P.TNUT
            lo, hi = P.SLOT_LIP + 0.75 * tn['t'], P.SLOT_DEPTH - 0.5       # rev 5.1b: >= 0.75 x nut thread engaged (was 0.8: M6 rows unchanged, all >= 0.8)
            ok = lo <= proj <= hi; note = f'needs {lo:.1f}..{hi:.1f} below the face (lip {P.SLOT_LIP} + 0.75 x nut {tn["t"]}, slot depth {P.SLOT_DEPTH}); engaged {min(max(proj - P.SLOT_LIP, 0), tn["t"]):.2f} = {min(max(proj - P.SLOT_LIP, 0), tn["t"]) / tn["t"]:.2f} of the nut'
        elif sc.into.startswith('pem:'):                                   # rev 5.1d: press-in nut (PEM CLS-M4-2, thread ~2.0 UNVERIFIED): screw must pass the whole nut
            h = float(sc.into.split(':')[1])
            ok = h <= proj <= P.T_CAP + 3.0; note = f'{proj:.2f} mm into / past the PEM nut (thread {h}, needs >= {h}; tip <= {P.T_CAP + 3.0:.2f} past the cap face)'
        elif sc.into.startswith('tap:'):
            depth = float(sc.into.split(':')[1].split()[0])
            eng = min(proj, depth)
            ok = eng >= 0.7 * d and (proj <= depth + 3.0 or 'upright end' in sc.into or 'base plate' in sc.into) and (proj <= depth or 'tap:' + str(P.UPR_END_TAP_DEPTH) not in sc.into)
            note = f'engagement {eng:.2f} mm = {eng / d:.2f} D in {depth} mm' + ('' if proj <= depth else (f', tip {proj - depth:.2f} mm BELOW THE PLATE UNDERSIDE' if 'base plate' in sc.into else f', tip {proj - depth:.2f} mm beyond'))
        elif sc.into == 'locknut':
            ok = 8.0 <= proj <= 16.0; note = f'{proj:.1f} mm beyond the backing strip for a washer + M8 lock nut (8 mm)'
        elif sc.into.startswith('nut:'):
            h = float(sc.into.split(':')[1])
            ok = h + 0.7 <= proj <= h + 8.0; note = f'{proj:.1f} mm beyond the clamped parts for a {h:.0f} mm nyloc (needs >= {h + 0.7:.1f})'
        elif sc.into == 'nut':
            ok = P.SWM_NUT_T <= proj <= P.SWM_NUT_T + 4.0; note = f'{proj:.1f} mm beyond the slot floor for a {P.SWM_NUT_T} mm hex nut'
        rows.append(dict(group=sc.group, screw=name, stack=round(sc.stack, 2), projection=round(proj, 2), ok=bool(ok), note=note))
    uniq = {}
    for r in rows:
        k = (r['group'], r['screw']); uniq.setdefault(k, dict(r, qty=0)); uniq[k]['qty'] += 1
    return list(uniq.values())


def trip_check():
    """Rev 5 switches (pressed along the travel by the flat striker): kinematics from limit.py (datasheet numbers) + CAD distances at three positions."""
    import limit as L
    out = {}
    for nm in ('lo', 'hi'):
        r = L.report(nm)
        sgn = L.SWITCHES[nm]['sd']
        r['unit_OP_plus_tol_mount_not_adjusted'] = {k: L.report(nm, op_err=P.SW_OP_TOL)[k] for k in ('trip_before_stop', 'ot_ok', 'solid_margin_at_bumper_contact')}
        r['unit_OP_minus_tol_mount_not_adjusted'] = {k: L.report(nm, op_err=-P.SW_OP_TOL)[k] for k in ('trip_before_stop', 'ot_ok', 'solid_margin_at_bumper_contact')}
        r['unit_OP_plus_tol_mount_adjusted'] = {k: L.report(nm, op_err=P.SW_OP_TOL, dz_mount=-P.SW_OP_TOL)[k] for k in ('trip_before_stop', 'ot_ok')}
        r['adjust_range_mm'] = 'continuous (T-slot; round d9.0 holes, rev 5.2q)'
        cad = {}
        for label, zc in (('before_contact', r['zc_contact'] + sgn * 3.0), ('trip', r['zc_trip']), ('hard_stop', r['zc_stop'])):
            parts = {p.name: p for p in A.build(zc, chain_links=False)}
            d = lambda a, b: round(parts[a].shape.distance(parts[b].shape), 2)
            cad[label] = dict(zc=round(zc, 2), striker_to_roller=d('striker', f'switch_lever_{nm}'), striker_to_switch_body=d('striker', f'limit_switch_{nm}'),
                              striker_to_mount=d('striker', f'switch_mount_{nm}'), carriage_plate_to_switch_body=d('gusset_R', f'limit_switch_{nm}'),
                              carriage_plate_to_mount=d('gusset_R', f'switch_mount_{nm}'), switch_to_chain=d(f'limit_switch_{nm}', 'drag_chain'),
                              mount_to_chain=d(f'switch_mount_{nm}', 'drag_chain'), switch_to_fixed_screw_heads=d(f'limit_switch_{nm}', 'hw_fixed_heads'))
        r['cad'] = cad
        c = cad['hard_stop']
        r['checks'] = dict(pressed_along_travel=True, contact_occurs=cad['before_contact']['striker_to_roller'] > 0.5 and cad['trip']['striker_to_roller'] < 0.1,
                           trips_before_bumper=r['trip_before_stop'] > 0.5, within_guaranteed_overtravel_at_bumper=r['ot_ok'],
                           not_crushed_with_pad_0p5_compressed=r['solid_margin_at_bumper_contact'] >= 0.5,
                           roller_on_striker_margin_3mm=min(r['roller_side_margin'], r['roller_y_margin']) >= 3.0, roller_x_edge_margin_2mm=r['roller_x_edge_margin'] >= 2.0,   # 2026-12-18 striker v2: true x edge margin 2.6 (roller lateral error < 1: mount print +-0.3, lever play)
                           striker_clear_of_body_and_mount=min(c['striker_to_switch_body'], c['striker_to_mount'], c['carriage_plate_to_switch_body'], c['carriage_plate_to_mount']) >= 0.6,
                           wiring_clear_of_chain=min(c['switch_to_chain'], cad['trip']['switch_to_chain']) >= 5.0)
        r['ok'] = all(r['checks'].values())
        out[nm] = r
    return out


def driver_access(length=100.0):
    """A straight hex driver (key + 1.5 mm, `length` long) must reach every screw head at some carriage position."""
    zlist = [P.Z_MIN + P.STROKE / 2, P.Z_MIN, P.Z_MAX, P.Z_MIN + 0.75 * P.STROKE, P.Z_MIN + 0.25 * P.STROKE]
    builds = {}
    def obstacles(zc):
        if zc not in builds:
            ps = [p for p in A.build(zc, chain_links=False) if not p.name.startswith('hw_') and p.name != 'rear_guard']   # guard off for service
            ps.append(A.Part('REF_base_plate', reference_base(), 'ref', (0, 0, 0), 0))
            from lib import box as _box
            ps.append(A.Part('REF_floor', _box(-600, 600, -600, 600, -20, 0), 'ref', (0, 0, 0), 0))
            builds[zc] = [(p.name, p.shape, p.shape.BoundingBox()) for p in ps]
        return builds[zc]
    res = []
    for moving, screws in ((False, A.fixed_screws()), (True, A.carriage_screws())):
        for sc in screws:
            name, d, L = P.HW[sc.spec]
            hd, hh, key = P.HEAD[(name.split()[-1], d)]
            best = None
            for zc in zlist:
                dz = zc if moving else 0.0
                o = V(*sc.out).normalized(); p = V(sc.pos[0], sc.pos[1], sc.pos[2] + dz) + o * (hh + 0.3)
                tool = cq.Solid.makeCylinder((key + 1.5) / 2, length, p, o); tb = tool.BoundingBox()
                hits = []
                for nm, shp, bbx in obstacles(zc):
                    if 'chain' in sc.group and nm == 'drag_chain':
                        continue
                    if sc.spec == 'sw_mount' and nm.startswith('switch_mount'):
                        v = interf(tool, shp)
                        if v and v > 0.5: hits.append(nm)
                        continue
                    if bb_overlap(tb, bbx):
                        v = interf(tool, shp)
                        if v is None or v > 0.5:
                            hits.append(nm)
                if best is None or len(hits) < len(best[1]):
                    best = (zc, hits)
                if not hits:
                    break
            res.append(dict(group=sc.group, screw=name, pos=[round(c, 1) for c in sc.pos], out=list(sc.out), clear_at=best[0] if not best[1] else None, blocked_by=best[1]))
    return res


def sheet_parts():
    """(name, solid, meta) of every laser-cut / bent part, after the internal-corner pass."""
    parts = {p.name: p for p in A.build(P.Z_MIN + P.STROKE / 2, chain_links=False)}
    return [(n, p.shape, p.meta) for n, p in parts.items() if p.kind == 'fab' and p.meta and 't' in p.meta]


def dfm():
    rows = []
    for nm, meta in (('foot bracket', F.foot_bracket(1)[1]), ('end angle front', F.end_angle(1, True)[1]), ('end angle rear', F.end_angle(1, False)[1]), ('BK12 support plate', F.support_plate()[1]), ('motor bracket', F.motor_bracket()[1]),
                     ('top cap plate', F.cap_plate()[1]), ('carriage plate', F.carriage_plate0()[1]), ('gusset +Y', F.gusset(1)[1]), ('gusset -Y', F.gusset(-1)[1]), ('seat plate', F.seat_plate_meta()), ('camera bracket strip', F.cam_bracket_strip_part()[1]), ('e-stop bracket', F.estop_bracket()[1]), ('draw-wire clamp', F.dw_clamp0()[1])) + ((('draw-wire bracket (cap)', F.dw_top_bracket()[1]),) if getattr(P, 'DW_TOP', None) else ()) + (((('stereo bracket', F.stereo_bracket0()[1]),) if P.STEREO_MOUNT else ())):
        t = meta['t']; TB = P.SHEET_ST if meta.get('steel') else P.SHEET; mat = 'steel' if meta.get('steel') else '5052'
        for bname, tb, fl in meta['bends']:
            rows.append(dict(part=nm, check=f'bend "{bname}": flange {fl:.1f} >= min {TB[tb]["min_flange"]:.1f} ({mat} t {tb})', ok=fl >= TB[tb]['min_flange']))
        for label, d, dist in meta['holes']:
            need = TB[t]['die'] / 2
            rows.append(dict(part=nm, check=f'hole {label}: edge to bend centreline {dist:.1f} >= {need:.1f}', ok=dist >= need))
        for label, m, tt in set(meta['taps']):
            rows.append(dict(part=nm, check=f'tap {label}: M{m} in {tt} mm = {tt / m:.2f} D (rule >= 0.8 D)', ok=tt / m >= 0.8))
    # rule: every laser hole >= 50 % of the sheet thickness; rule (user): no sharp internal corner (r >= 3, >= 1.5 where tight)
    import edge_rule                                                   # rev 5.2p: hole edge distance / break-out rule on every sheet part
    for nm, shp, meta in sheet_parts():
        rows += edge_rule.face_rows(nm, shp, meta['t'])
    for nm, shp, meta in sheet_parts():
        t = meta['t']
        ds = [2 * e.radius() for e in shp.Edges() if e.geomType() == 'CIRCLE' and e.radius() < 15.0]
        dmin = min(ds) if ds else None
        if dmin is not None:
            rows.append(dict(part=nm, check=f'smallest hole / radius feature d {dmin:.2f} >= 50 % of t {t} = {t / 2:.2f}', ok=dmin >= t / 2 - 1e-6))
        sharp = lib.concave_sheet_edges(shp, t)
        c = meta.get('corners', {})
        rows.append(dict(part=nm, check=f'internal corners: {c.get("n", 0)} found, {c.get("r", 0)} at r {P.INT_R}, {c.get("rmin", 0)} at r {P.INT_R_MIN}, {len(sharp)} left sharp', ok=len(sharp) == 0))
    return rows


def draw_wire_check():
    """wire length at both travel ends vs the 1000 mm range; wire line (d 1 + 2 mm) vs every other part over the travel."""
    d = P.DRAW_WIRE; out = {}
    x, y, z0 = F.dw_exit()
    top_ = bool(getattr(P, 'DW_TOP', None)); ct = d['clamp']['t'] if top_ else 0.0     # rev 5.2x: sensor on the cap, wire runs DOWN to the clamp top
    zend = lambda zc: F.dw_clamp_z(zc) + ct
    L = {k: abs(zend(zc) - z0) for k, zc in (('bottom (hard stop)', ZS['hard stop low']), ('top (hard stop)', ZS['hard stop high']))}
    out['extension_mm'] = {k: round(v, 1) for k, v in L.items()}
    out['margin_mm'] = dict(low=round(min(L.values()), 1), high=round(d['range'] - max(L.values()), 1))
    near = (1e9, None)
    for lab, zc in ZS.items():
        za_, zb2 = sorted((z0, zend(zc)))
        line = cyl((x, y, za_ + 0.5), 'Z', d['wire_d'] + 4.0, zb2 - za_ - 1.0)
        for p in A.build(zc, chain_links=False):
            if p.name.startswith(('drawwire', 'hw_')): continue
            try: dd = line.distance(p.shape)
            except Exception: continue
            if dd < near[0]: near = (round(dd + 2.0, 2), f'{p.name} at {lab}')
    out['wire_nearest_mm'] = near
    out['wire_angle_deg'] = 0.0
    return out


def tof_cone_check():
    """The 15 deg ROI cone (and the full 27 deg FoV, for information) from the emitter to the target pan at 5 carriage heights: it may touch only the pan."""
    out = {}
    for label, zc in ZS.items():
        parts = [p for p in A.build(zc, chain_links=False) if p.name not in ('tof_target_pan', 'tof400c', 'tof_boom', 'hw_fixed_shanks', 'hw_fixed_tnuts', 'hw_carriage_shanks', 'hw_carriage_tnuts')]
        for half, key in ((P.TOF_ROI_HALF_DEG, 'roi15'), (P.TOF_FOV_HALF_DEG, 'fov27')):
            cone = F.tof_cone(zc - 0.3, half); cb = cone.BoundingBox(); hits = []; near = (1e9, None)
            for p in parts:
                if not bb_overlap(cb, p.shape.BoundingBox(), 30.0):
                    continue
                v = interf(cone, p.shape)
                if v is None or v > 1.0:
                    hits.append((p.name, None if v is None else round(v, 0)))
                else:
                    try:
                        d = cone.distance(p.shape)
                        if d < near[0]: near = (round(d, 1), p.name)
                    except Exception:
                        pass
            D = zc + P.TOF_PAN['dz'] - P.TOF_PAN['t'] - P.TOF_Z
            out.setdefault(label, {})[key] = dict(zc=round(zc, 1), distance=round(D, 1), spot_radius=round(D * math.tan(math.radians(half)), 1), hits=hits, nearest_other_part=near)
    pan_half_y = P.YF_OUT - P.TOF_PAN['gap'] - P.TOF_PAN['wall']
    out['pan'] = dict(half_y=round(pan_half_y, 1), x=P.TOF_PAN['x'], axis=P.TOF_XY)
    return out


def envelope_check():
    """Narrow-column rule: everything BEHIND the crossbar's rear face stays inside |y| <= 150 at every height (parked arms lie beside the column)."""
    out = {}
    for label, zc in ZS.items():
        rows = []
        for p in A.build(zc, chain_links=False):
            if p.name.startswith('crossbar') or p.name.startswith('hw_carriage') or p.name in ('seat_plate_R', 'seat_plate_L', 'bar_conn_bracket_R', 'bar_conn_bracket_L'):
                continue
            bb = p.shape.BoundingBox()
            if bb.xmin >= P.BAR_X0 - P.SEAT['ext_r'] - 1.0:
                continue
            ymax = max(abs(bb.ymin), abs(bb.ymax))
            if p.name.startswith('gusset_'):        # the outward seat tabs are under the bar (x >= BAR_X0 - ext_r): take the part behind them
                cut = p.shape.intersect(box(-500, P.BAR_X0 - P.SEAT['ext_r'] - 1.0, -500, 500, 0, 2000)); b2 = cut.BoundingBox(); ymax = max(abs(b2.ymin), abs(b2.ymax))
            rows.append((round(ymax, 1), p.name, round(bb.zmin), round(bb.zmax)))
        rows.sort(reverse=True)
        out[label] = rows[:6]
    return out


def chain_report():
    out = {}
    for label, zc in ZS.items():
        g = B.chain_geometry(zc); out[label] = {k: round(v, 1) for k, v in g.items()}
    return out


def mass_cg():
    res = {}
    for label in ('min', 'mid', 'max'):
        zc = ZS[label]; parts = A.build(zc, chain_links=False)
        rows = []; M = 0.0; C = V(0, 0, 0)
        for p in parts:
            if p.kind == 'hw':
                continue
            c = cq.Shape.centerOfMass(p.shape); M += p.mass; C = C + c * p.mass
            rows.append((p.name, p.kind, round(p.mass, 3), p.moving))
        hw_f, hw_c = A.hardware_mass(A.fixed_screws()), A.hardware_mass(A.carriage_screws())
        for sc, mv in [(s, False) for s in A.fixed_screws()] + [(s, True) for s in A.carriage_screws()]:
            name, d, L = P.HW[sc.spec]
            m = (math.pi / 4 * d * d * L) * P.RHO_ST * 1.6 + ((P.TNUT_M8 if d == 8 else P.TNUT)['l'] * (P.TNUT_M8 if d == 8 else P.TNUT)['w'] * (P.TNUT_M8 if d == 8 else P.TNUT)['t'] * P.RHO_ST if sc.tnut else 0)
            M += m; C = C + V(sc.pos[0], sc.pos[1], sc.pos[2] + (zc if mv else 0)) * m
        cg = C * (1 / M)
        moving = sum(p.mass for p in parts if p.moving and p.kind != 'hw') + hw_c
        mz_fixed = sum(p.mass * cq.Shape.centerOfMass(p.shape).z for p in parts if not p.moving and p.kind != 'hw')
        res[label] = dict(total=round(M, 2), cg=[round(c, 1) for c in cg.toTuple()], moving=round(moving, 2), hardware=round(hw_f + hw_c, 2), sum_mz=round(M * cg.z / 1000, 2), rows=rows)
    return res


def split_mass():
    """fixed / moving mass and CG at mid height (moving CG given relative to the column plane x and the bar top z), for the simulation agent."""
    zc = ZS['mid']; out = {}
    for mv_ in (False, True):
        M = 0.0; C = V(0, 0, 0)
        for p in A.build(zc, chain_links=False):
            if p.kind == 'hw' or p.moving != mv_: continue
            M += p.mass; C = C + cq.Shape.centerOfMass(p.shape) * p.mass
        for sc in (A.carriage_screws() if mv_ else A.fixed_screws()):
            name, d, L = P.HW[sc.spec]
            m = (math.pi / 4 * d * d * L) * P.RHO_ST * 1.6 + ((P.TNUT_M8 if d == 8 else P.TNUT)['l'] * (P.TNUT_M8 if d == 8 else P.TNUT)['w'] * (P.TNUT_M8 if d == 8 else P.TNUT)['t'] * P.RHO_ST if sc.tnut else 0)
            M += m; C = C + V(sc.pos[0], sc.pos[1], sc.pos[2] + (zc if mv_ else 0)) * m
        c = C * (1 / M)
        if mv_: out.update(moving_mass=round(M, 3), moving_cg_rel=[round(c.x - P.COLUMN_X, 1), round(c.y, 1), round(c.z - zc, 1)], moving_note='drag chain counted as moving; z relative to the crossbar top')
        else: out.update(fixed_mass=round(M, 3), fixed_cg=[round(c.x, 1), round(c.y, 1), round(c.z, 1)])
    return out


def main():
    import sys
    sys.stdout.reconfigure(line_buffering=True)
    os.makedirs(OUT, exist_ok=True)
    rep = dict(params=P.summary())
    print('--- interference sweep'); rep['interference'] = sweep()
    for r in rep['interference']:
        print(('   allowed ' if r['allowed'] else '   CLASH   '), r)
    print('--- named clearances (min over travel)'); rep['clearances'] = named_clearances()
    for k, v in sorted(rep['clearances'].items(), key=lambda kv: kv[1][0]):
        print(f'   {v[0]:8.2f} mm  at {v[1]:15s} {k}')
    print('--- screw stacks'); rep['screws'] = screw_stacks()
    for r in rep['screws']:
        print('   ', 'ok ' if r['ok'] else 'BAD', r['qty'], r['screw'], '|', r['group'], '| projection', r['projection'], '|', r['note'])
    print('--- limit switches'); rep['limit_switches'] = trip_check()
    for nm, r in rep['limit_switches'].items():
        print('   ', nm, 'OK' if r['ok'] else 'FAIL', {k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items() if k not in ('cad', 'checks', 'lever_deg')})
        print('      ', r['checks']); print('      ', r['lever_deg'])
        for k, v in r['cad'].items(): print('      ', k, v)
    print('--- driver access'); rep['access'] = driver_access()
    bad = [r for r in rep['access'] if r['clear_at'] is None]
    print(f'   {len(rep["access"]) - len(bad)} of {len(rep["access"])} screws reachable with a 100 mm straight driver')
    for r in bad:
        print('   BLOCKED', r)
    print('--- sheet-metal DFM'); rep['dfm'] = dfm()
    for r in rep['dfm']:
        if not r['ok']:
            print('   FAIL', r)
    print(f'   {sum(r["ok"] for r in rep["dfm"])} of {len(rep["dfm"])} rules pass')
    print('--- T-slot sliders (rev 5.2s: one solid each, no overlap with the extrusion or each other)')
    ps_ = A.build(P.Z_MIN + P.STROKE / 2, chain_links=False)
    sl_ = [p for p in ps_ if p.name.startswith('slider_')]
    ex_ = [p for p in ps_ if p.name.startswith('upright_') or p.name.startswith('crossbar')]
    sfails = []
    for p in sl_:
        n_ = len(p.shape.Solids())
        if n_ != 1 or not p.shape.isValid():
            sfails.append(f'{p.name}: {n_} solids, valid {p.shape.isValid()}')
        bb = p.shape.BoundingBox()
        for e in ex_ + [q for q in sl_ if q.name > p.name]:
            if not bb_overlap(bb, e.shape.BoundingBox()):
                continue
            v = interf(p.shape, e.shape)
            if v is None or v > 0.05:
                sfails.append(f'{p.name} overlaps {e.name}: {v} mm3')
    rep['sliders'] = dict(n=len(sl_), fails=sfails)
    for f_ in sfails: print('   FAIL', f_)
    print(f'   {len(sl_)} sliders, {len(sfails)} FAIL')
    print('--- hole registration (hole_reg.py, rev 5.2q user rule)')
    import hole_reg
    hr = hole_reg.run(log=print)
    json.dump(hr, open(os.path.join(OUT, 'hole_reg.json'), 'w'), indent=1, default=str)
    open(os.path.join(OUT, 'hole_reg.md'), 'w').write(hole_reg.fmt_table(hr) + '\n')
    rep['hole_reg'] = dict(n_fail=hr['n_fail'], n_screws=len(hr['screws']), fails=[r for r in hr['screws'] if not r['ok']], unused_bad=[u for u in hr['unused_holes'] if not u['ok']], exceptions=hr['exceptions'])
    print(f'   {len(hr["screws"]) - sum(not r["ok"] for r in hr["screws"])} of {len(hr["screws"])} screws register; {hr["n_fail"]} FAIL (table: out/hole_reg.md)')
    if P.TOF:
        print('--- ToF cone'); rep['tof_cone'] = tof_cone_check()
        for k, v in rep['tof_cone'].items(): print('   ', k, v)
    if getattr(P, 'DRAW_WIRE', None):
        print('--- draw-wire sensor'); rep['draw_wire'] = draw_wire_check()
        for k, v in rep['draw_wire'].items(): print('   ', k, v)
    print('--- narrow-column envelope (max |y| behind the crossbar)'); rep['envelope'] = envelope_check()
    for k, v in rep['envelope'].items(): print('   ', k, v)
    print('--- drag chain'); rep['chain'] = chain_report()
    for k, v in rep['chain'].items():
        print('   ', k, v)
    print('--- mass / CG'); rep['mass'] = mass_cg()
    for k, v in rep['mass'].items():
        print('   ', k, {a: b for a, b in v.items() if a != 'rows'})
    for r in rep['mass']['mid']['rows']:
        print('      ', r)
    rep['split'] = split_mass(); print('   ', rep['split'])
    json.dump(rep, open(os.path.join(OUT, 'checks.json'), 'w'), indent=1, default=str)


if __name__ == '__main__':
    main()
