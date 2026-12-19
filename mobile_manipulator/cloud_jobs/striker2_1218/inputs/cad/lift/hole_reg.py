"""rev 5.2q (user rule via coordinator 2026-11-29): HOLE REGISTRATION. Every screw hole must match what it screws into.

For EVERY fastener in assembly.fixed_screws() + carriage_screws(), walk its stack along the screw axis
(head seat -> clamped parts -> thread receiver) on the real B-rep of the assembled lift (vendor STEPs included):
  1. every part in the stack has a hole on that axis, concentric within 0.1 mm (cylindrical faces measured from the B-rep);
     a part that sits round the axis with no coaxial round hole is a SLOT / non-round hole: FAIL unless named in SLOT_OK;
  2. clearance holes in OUR parts (fab / print): >= nominal + 0.2 and <= ISO 273 coarse;
  3. the receiver matches the screw: tapped / vendor threaded hole d in [0.8 d, d + 0.05] (minor-diameter or nominal-modelled thread),
     PEM hole = PEM_M4 hole, T-nut size tag = screw size and the screw centred in the slot opening;
  4. engagement in range and no bottoming (blind vendor holes), T-nut window as screw_stacks;
  5. no hole in our parts lacks a fastener (named exceptions in NO_FASTENER_OK), no fastener lacks holes.
Plus a whole-pattern cross-check of each vendor part against our mating part (count, pitch, max offset).
Run: python hole_reg.py  -> out/hole_reg.json, out/hole_reg.log. checks.py calls run() and publish_step.py gates on its FAILs."""
import collections
import json
import math
import os
import sys

import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder

import assembly as A
import params_lift as P

V = cq.Vector
TOL_CONC = 0.1          # rule 1
TOL_FIND = 0.6          # search radius for a coaxial cylinder (larger offsets = a slot end or a different hole)
ISO273_MEDIUM = {2: 2.4, 3: 3.4, 4: 4.5, 5: 5.5, 6: 6.6, 8: 9.0, 10: 11.0}
ISO273_COARSE = {2: 2.6, 3: 3.6, 4: 4.8, 5: 5.8, 6: 7.0, 8: 10.0, 10: 12.0}

# Slots kept on purpose (rule 1 exception: named, with the reason). Key = substring of the screw group.
SLOT_OK = {
    'motor bracket -> upright': 'Y slot 13.0 x 9.0: aligns the motor to the ball screw across the slot (the T-slot gives Z only; coupler takes ~0.1 mm)',
    'carriage plate -> blocks': 'slave (+Y) side block holes slotted +-1 in Y (SLAVE_SLOT): parallel-rail float, tightened after a full stroke; washers bridge them',
    'carriage plate -> nut housing': 'Y slot +-1.5 (HSG_SLOT): aligns the ball nut to the screw axis set by BK12 / BF12 on the column (bolted laser parts cannot hold nut-to-screw alignment without it)',
    'switch -> printed mount': 'M3 through-bore joined to its own mirror image 0.7 mm away (one switch_mount part used lo and hi, rev 5.2p); the switch body holes locate the switch',
}
# Clamped layers that are not lift parts (rule 1 coverage): named, with the owner. Key = group substring, value = (thickness, reason).
CLAMP_NOT_MODELLED = {
    'top cap flange -> upright outer-face slot': (P.C4_T, 'column_v2 C4 handle leg (5052 .250) clamped under the cap-flange screws; hole checked by the column agent against the CHECKED STEP'),
    'carriage_v2 stereo-mast gusset foot': (P.CV2_MAST_TOP['foot_t'] + P.CV2_MAST_TOP['washer'], 'carriage_v2 stereo-mast gusset foot (5052 .125) + DIN 125-A M8 washer, their parts; checked by the carriage_v2 agent'),
    'arm module AB-': (P.ARM_MODULE_AB['t'] + P.ARM_MODULE_AB['washer'], 'arm bolt-on module AB-F / AB-R web (6061 .375, arm part) + DIN 125-A M8 washer; holes checked by the arm module agent'),
    'carriage_v2 stereo mast web': (P.CV2_BRIDGE['t'] + P.CV2_BRIDGE.get('washer', 0.0), 'carriage_v2 stereo mast v4 web (5052 .125) + DIN 125-A M8 washer, their parts (2026-12-15; was the .250 camera bridge); its holes are checked by the carriage_v2 agent'),
    'column C9 foot': (P.C9_T, 'column_v2 C9 foot (5052 .250, open-bottom slot 9 wide) under the front end-angle top screw; checked by the column agent'),
    'draw-wire end ring -> clamp arm': (1.0, 'the sensor wire end ring (~1 mm, bought, not modelled)'),
}
# Receivers that live in another module's CAD (rule 3 cannot be measured here): named, with who checks them.
EXTERNAL = {
    'base plate': 'base module plate (cad/base, 5.1h-2e): tapped M8 holes checked by the base agent against these screw positions (BASE_REQUESTS.md)',
    'sensor body': 'draw-wire sensor body M5 threads: modelled from the listing drawing without thread holes (UNVERIFIED depth 8, OPEN_ISSUES)',
    'top-board standoff': 'electrical passive top board M3 x 10 F-F hex standoff (electrical part, not in the lift model); stack + tip sum in params HW topboard',
}
# Our-part holes that carry no screw on purpose (rule 5 exception). Key = (part-name prefix, hole d rounded to 0.1).
# Value = (expected count per part, reason); a part with MORE unused holes of that size than expected fails.
NO_FASTENER_OK = {
    ('motor_bracket', round(P.MOT_PILOT_D + 0.5, 1)): (1, 'motor spigot / pilot bore'),
    ('foot_bracket', round(P.FB_DOWEL_HOLE, 1)): (2, 'ISO 8752 d8 spring-pin hole (dowel, not a screw)'),
    ('foot_inner', round(P.FB_DOWEL_HOLE, 1)): (2, 'ISO 8752 d8 spring-pin hole (dowel, not a screw)'),
    ('end_angle', P.PRETAP[5]): (1, 'EA_HOOK_DZ: SCS-tapped M5 hook point for the column enclosure (column_v2 screw, not in the lift list)'),
    ('switch_mount', 3.4): (1, 'mirror twin of a switch M3 bore (one part used lo and hi): unused on this side by design'),
    ('gusset_R', P.PRETAP[5]): (len(P.SLEEVE_M5_GUS) + len(P.SLEEVE_M5_SEAT) + len(P.FB_M5_TAB), 'carriage_v2 SCS-tapped M5: SLEEVE_M5_GUS (sleeve bracket SB) + SLEEVE_M5_SEAT (hull wings) + FB_M5_TAB (front deck) (carriage_v2 screws)'),
    ('gusset_L', P.PRETAP[5]): (len(P.SLEEVE_M5_GUS) + len(P.SLEEVE_M5_SEAT) + len(P.FB_M5_TAB), 'carriage_v2 SCS-tapped M5: SLEEVE_M5_GUS + SLEEVE_M5_SEAT + FB_M5_TAB (carriage_v2 screws)'),
    # rev 5.2x: the gusset M3 (relay on gusset_R, top board on gusset_L) now carry modelled screws (assembly 'relay' / 'topboard'): exception removed
    ('top_cap_plate', round(P.DW_TOP['hole'], 1)): (1, 'draw-wire guide-tube pass-through (rev 5.3c d17.5 = tube d13.5 + 4; tube, no screw)'),
    ('drawwire_bracket', round(P.DW_TOP['hole'], 1)): (1, 'draw-wire guide-tube pass-through in the bracket foot (rev 5.3c d17.5; tube, no screw)'),
    ('tie_holder', round(P.TIE_HOLDERS['hole_d'], 1)): (1, 'rev 5.3c: d6 zip-tie hole (tie, no screw)'),
    ('cable_clip', 3.4): (1, 'rev 5.2x: column C7 trough M3x16 into a DIN 934 M3 in the clip pocket (column screw + nut, not in the lift list)'),
    ('gusset_L', 4.2): (len(P.GUS_TIE_HOLES) + len(P.GUS_TIE_THRU), 'GUS_TIE_HOLES + GUS_TIE_THRU d4.2: cable-tie holes (electrical rev 2.1 / review 6), no screw'),
    ('carriage_plate', 4.2): (len(P.GUS_TIE_THRU), 'GUS_TIE_THRU d4.2: tie hole through the +Y flange, aligned with the gusset (electrical review 6), no screw'),
    # rev 5.2u: the d12 USB window is now rectangular (USB_WIN), no cylinder left to except
    ('seat_plate', P.CLR[5]): (len(P.SLEEVE_M5_SEAT) + len(P.FB_M5_TAB), 'd5.3 through for the carriage_v2 M5 that thread into the gusset seat tab above (hull wings / front deck)'),
}


def _cyls(shape):
    """full and partial cylindrical faces: (loc, dir, r, frac, verts, concave) with r < 8."""
    out = []
    for f in shape.Faces():
        ad = BRepAdaptor_Surface(f.wrapped)
        if ad.GetType() != GeomAbs_Cylinder:
            continue
        c = ad.Cylinder(); r = c.Radius()
        if r > 8.0:
            continue
        ax = c.Axis(); loc = V(ax.Location().X(), ax.Location().Y(), ax.Location().Z()); d = V(ax.Direction().X(), ax.Direction().Y(), ax.Direction().Z()).normalized()
        ts = [(V(*v.toTuple()) - loc).dot(d) for v in f.Vertices()]
        if not ts:
            bb = f.BoundingBox(); ts = [(V(bb.xmin, bb.ymin, bb.zmin) - loc).dot(d), (V(bb.xmax, bb.ymax, bb.zmax) - loc).dot(d)]
        h = max(ts) - min(ts)
        frac = f.Area() / (2 * math.pi * r * h) if h > 1e-6 else 0.0
        # concave (a hole: material outside the cylinder) <=> the outward normal points toward the axis
        try:
            pc = f.Center(); n = f.normalAt(pc)
            radial = (pc - loc) - d * ((pc - loc).dot(d))
            concave = n.dot(radial) < 0
        except Exception:
            concave = True
        out.append(dict(loc=loc, d=d, r=r, frac=frac, t0=min(ts), t1=max(ts), concave=concave, area=f.Area()))
    # vendor STEPs split a hole wall into 2+ faces (frac 0.5 each): merge faces on the same axis line and radius
    merged = []
    for c in out:
        for m in merged:
            if abs(m['r'] - c['r']) < 0.005 and abs(abs(m['d'].dot(c['d'])) - 1) < 1e-6 and _perp(c['loc'], m['loc'], m['d']) < 0.01 and m['concave'] == c['concave']:
                sh = (c['loc'] - m['loc']).dot(m['d']); sg = 1 if m['d'].dot(c['d']) > 0 else -1
                t0, t1 = sorted((sh + sg * c['t0'], sh + sg * c['t1']))
                if t0 <= m['t1'] + 0.01 and t1 >= m['t0'] - 0.01:
                    m['t0'], m['t1'] = min(m['t0'], t0), max(m['t1'], t1); m['area'] += c['area']
                    h = m['t1'] - m['t0']; m['frac'] = m['area'] / (2 * math.pi * m['r'] * h) if h > 1e-6 else 0.0
                    break
        else:
            merged.append(dict(c))
    return merged


_CY = {}


def cyls(name, shape):
    if name not in _CY:
        _CY[name] = _cyls(shape)
    return _CY[name]


def _perp(p, loc, d):
    w = p - loc
    return (w - d * w.dot(d)).Length


def _vol(a, b):
    try:
        x = a.intersect(b)
        return x.Volume() if x is not None else 0.0
    except Exception:
        return -1.0


def _bb_hit(bb, lo, hi, m):
    return not (bb.xmax < lo.x - m or bb.xmin > hi.x + m or bb.ymax < lo.y - m or bb.ymin > hi.y + m or bb.zmax < lo.z - m or bb.zmin > hi.z + m)


def walk(sc, moving, parts, bbs):
    name, d, L = P.HW[sc.spec]
    a = V(*sc.out).normalized() * -1.0                  # into the stack
    dz = parts['__zc__'] if moving else 0.0
    p0 = V(sc.pos[0], sc.pos[1], sc.pos[2] + dz)
    p1 = p0 + a * (L + 1.0)
    lo = V(min(p0.x, p1.x), min(p0.y, p1.y), min(p0.z, p1.z)); hi = V(max(p0.x, p1.x), max(p0.y, p1.y), max(p0.z, p1.z))
    shank = cq.Solid.makeCylinder(d / 2 - 0.05, L, p0, a)
    tube = cq.Solid.makeCylinder(d / 2 + 1.2, max(sc.stack - 0.4, 0.2), p0 + a * 0.2, a)
    rec_tube = cq.Solid.makeCylinder(d / 2 + 1.2, max(L - sc.stack - 0.2, 0.2), p0 + a * (sc.stack + 0.1), a) if L - sc.stack > 0.4 else None
    found = []
    for nm, v in parts.items():
        if nm.startswith('__'):
            continue
        pt, kind = v
        if nm.startswith('hw_') or kind == 'ref':
            continue
        if not _bb_hit(bbs[nm], lo, hi, d / 2 + 4.5):
            continue
        hits = []
        for c in cyls(nm, pt):
            if abs(c['d'].dot(a)) < 0.9995:
                continue
            off = _perp(p0, c['loc'], c['d'])
            if off > TOL_FIND:
                continue
            sgn = c['d'].dot(a)
            s_a = (c['loc'] - p0).dot(a) + (c['t0'] if sgn > 0 else -c['t1'])
            s_b = (c['loc'] - p0).dot(a) + (c['t1'] if sgn > 0 else -c['t0'])
            if s_b < -0.05 or s_a > L + 0.5:
                continue
            hits.append(dict(d=2 * c['r'], off=off, s0=s_a, s1=s_b, full=c['frac'] > 0.8, concave=c['concave']))
        v_sh = _vol(shank, pt)
        v_tb = _vol(tube, pt) if sc.stack > 0.5 else 0.0
        v_rc = _vol(rec_tube, pt) if rec_tube is not None else 0.0
        if hits or v_sh > 0.05 or v_tb > 0.5 or v_rc > 0.5:
            found.append(dict(part=nm, kind=kind, hits=hits, v_shank=v_sh, v_clamp=v_tb, v_recv=v_rc))
    return dict(screw=name, d=d, L=L, p0=p0, a=a), found


def judge(sc, moving, parts, bbs):
    g, found = walk(sc, moving, parts, bbs)
    d, L, st = g['d'], g['L'], sc.stack
    rows = []; defects = []; notes = []
    clamp_cov = []
    into = sc.into
    ext = next((v for k, v in EXTERNAL.items() if k in into), None)
    slot_ok = next((v for k, v in SLOT_OK.items() if k in sc.group), None)
    tap = into.startswith('tap:'); pem = into.startswith('pem:')
    recv_found = None
    for f in found:
        nm, kind = f['part'], f['kind']
        holes_c = [h for h in f['hits'] if h['concave'] and h['s1'] > 0.3 and h['s0'] < st - 0.3]          # within the clamped length
        holes_r = [h for h in f['hits'] if h['concave'] and h['s1'] > st + 0.3]                            # beyond: receiver
        if pem and any(abs(h['d'] - P.PEM_M4['hole']) <= 0.05 for h in f['hits'] if h['concave']):
            holes_r = [h for h in f['hits'] if h['concave'] and abs(h['d'] - P.PEM_M4['hole']) <= 0.05]; holes_c = []
            f = dict(f, v_clamp=0.0, v_recv=1.0)
        in_clamp = f['v_clamp'] > 0.5 or bool(holes_c)
        in_recv = f['v_recv'] > 0.5 or bool(holes_r)
        is_upr = nm.startswith('upright_') or nm.startswith('crossbar')
        if into == 'tnut' and is_upr:
            if f['v_shank'] > 0.05:
                defects.append(f'{nm}: shank cuts the extrusion ({f["v_shank"]:.2f} mm3): not centred in the slot opening or too long')
            continue
        if in_clamp and not (tap and in_recv and not holes_c and f['v_clamp'] <= 0.5):
            full = [h for h in holes_c if h['full']]
            if full:
                h = min(full, key=lambda h: h['d'])
                clamp_cov.append((max(h['s0'], 0.0), min(h['s1'], st)))
                ok_c = h['off'] <= TOL_CONC
                if not ok_c:
                    defects.append(f'{nm}: hole d{h["d"]:.2f} off-axis {h["off"]:.2f} > {TOL_CONC}')
                if kind in ('fab', 'print'):
                    # rule 2 (rev 5.2q, coordinator option a): ISO 273 MEDIUM (>= d + 0.2, and the ISO 4762 under-head fillet seats with the deburr / edge
                    # break note) .. ISO 273 coarse. Fine holes (the old 2026-11-26 table) now fail here.
                    lo_, hi_ = ISO273_MEDIUM.get(d, d + 0.5) - 0.05, ISO273_COARSE.get(d, d * 1.25)
                    if not (lo_ - 1e-3 <= h['d'] <= hi_ + 1e-3):
                        defects.append(f'{nm}: clearance d{h["d"]:.2f} outside [ISO 273 medium {lo_ + 0.05:.1f}, coarse {hi_:.1f}]')
                elif h['d'] < d + 0.1 - 1e-3:
                    defects.append(f'{nm} (vendor): clearance d{h["d"]:.2f} < M{d} + 0.1')
                rows.append(dict(part=nm, role='clamp', kind=kind, hole_d=round(h['d'], 2), off=round(h['off'], 3), s=(round(h['s0'], 2), round(h['s1'], 2))))
            elif f['v_shank'] <= 0.05:
                if slot_ok:
                    notes.append(f'{nm}: slot (allowed: {slot_ok})')
                    rows.append(dict(part=nm, role='clamp', kind=kind, hole_d='slot', off=None, s=None))
                    clamp_cov.append((0.0, st))
                else:
                    defects.append(f'{nm}: no round coaxial hole (slot / non-round), not in SLOT_OK')
            elif not (tap and in_recv):
                defects.append(f'{nm}: screw passes through material with NO hole ({f["v_shank"]:.2f} mm3 in the clamped length)')
        if in_recv and not (in_clamp and not holes_r and f['v_recv'] <= 0.5):
            hr = sorted([h for h in holes_r if h['full']], key=lambda h: h['d'])
            if tap or pem:
                if hr:
                    h = hr[0]
                    if pem:
                        good = abs(h['d'] - P.PEM_M4['hole']) <= 0.05
                        what = f'PEM hole d{h["d"]:.2f} (CLS-M4 needs {P.PEM_M4["hole"]})'
                    elif kind in ('fab', 'print'):      # rev 5.2r (user tapped-hole rule): OUR tapped holes = SCS pre-tap (we tap nothing ourselves) +-0.05
                        good = abs(h['d'] - P.PRETAP[d]) <= 0.05
                        what = f'tapped hole d{h["d"]:.2f} for M{d} (must be the SCS pre-tap {P.PRETAP[d]} +-0.05)'
                    else:                               # vendor part: as the vendor modelled it (minor / tap drill .. nominal)
                        good = 0.8 * d - 1e-3 <= h['d'] <= d + 0.05
                        what = f'vendor threaded hole d{h["d"]:.2f} for M{d} (needs {0.8 * d:.2f}..{d + 0.05:.2f})'
                    if not good:
                        defects.append(f'{nm}: {what}')
                    if h['off'] > TOL_CONC:
                        defects.append(f'{nm}: receiver hole off-axis {h["off"]:.2f}')
                    eng = max(0.0, min(L, h['s1']) - max(st, h['s0']))
                    blind = f['v_shank'] > 0.05 and not pem and h['s1'] < L - 0.05 and _blind(parts[nm][0], g['p0'] + g['a'] * (h['s1'] + 0.3), d)
                    if tap and eng < 0.7 * d - 1e-3:
                        defects.append(f'{nm}: engagement {eng:.2f} < 0.7 D')
                    if blind and L > h['s1'] - 0.5:
                        defects.append(f'{nm}: screw BOTTOMS in the blind hole (tip at {L:.2f}, hole ends {h["s1"]:.2f})')
                    rows.append(dict(part=nm, role='receiver', kind=kind, hole_d=round(h['d'], 2), off=round(h['off'], 3), s=(round(h['s0'], 2), round(h['s1'], 2)), engaged=round(eng, 2), blind=bool(blind)))
                    recv_found = nm
                elif f['v_shank'] > 0.05:
                    defects.append(f'{nm}: receiver has NO modelled hole (screw cuts {f["v_shank"]:.2f} mm3)')
            else:
                if f['v_shank'] > 0.05:
                    defects.append(f'{nm}: shank hits material beyond the clamp ({f["v_shank"]:.2f} mm3)')
                elif hr:
                    rows.append(dict(part=nm, role='pass-through', kind=kind, hole_d=round(hr[0]['d'], 2), off=round(hr[0]['off'], 3)))
    # coverage of the clamped length by modelled parts (washers / shims that are not parts show as a gap)
    cov = 0.0; last = 0.0
    for s0, s1 in sorted(clamp_cov):
        s0 = max(s0, last)
        if s1 > s0:
            cov += s1 - s0; last = s1
    gap = st - cov
    nm_ = next(((t_, why) for k, (t_, why) in CLAMP_NOT_MODELLED.items() if k in sc.group), None)
    if nm_ and gap > 0.3 and abs(gap - nm_[0]) <= 0.3:
        notes.append(f'{gap:.2f} of the clamp is not a lift part: {nm_[1]}'); gap = 0.0
    if gap > 0.3:
        if 'washer' in sc.group.lower() or sc.spec in ('block', 'housing', 'bfpem', 'tnut_sup'):
            notes.append(f'{gap:.2f} of the {st:.2f} clamp not modelled (washer / shim in the stack)')
        else:
            defects.append(f'clamped length {st:.2f} but only {cov:.2f} has parts with a hole on the axis')
    if not found:
        defects.append('no part with a hole on the screw axis (fastener lacks holes)')
    if (tap or pem) and recv_found is None:
        if ext:
            notes.append(f'receiver external: {ext}')
        else:
            defects.append('thread receiver not found on the axis')
    if into == 'tnut':
        tag = sc.tnut[3] if len(sc.tnut) > 3 else None
        if tag != f'M{d}':
            defects.append(f'T-nut tag {tag} != screw M{d}')
        off = _slot_centre(sc, moving, parts, g)
        if off is None:
            defects.append('slot opening not found on the axis')
        elif off > TOL_CONC:
            defects.append(f'screw {off:.2f} off the slot centre')
        rows.append(dict(part='T-nut', role='receiver', kind='buy', hole_d=f'M{d} ({"80/20 40-3915" if d == 8 else "80/20 40-3913" if d == 5 else "?"})', off=None if off is None else round(off, 3), engaged=round(min(max(L - st - P.SLOT_LIP, 0.0), P.TNUT_M8['t']), 2)))
    return dict(group=sc.group, screw=g['screw'], spec=sc.spec, into=into, pos=[round(c, 2) for c in sc.pos], moving=moving, stack=rows, notes=notes, defects=defects, ok=not defects)


def _blind(shape, p, d):
    """True if there is material just past the end of the receiver hole (blind)."""
    try:
        return shape.isInside(p, 0.01)
    except Exception:
        return False


def _slot_centre(sc, moving, parts, g):
    """screw offset from the slot-opening centre, measured on the extrusion B-rep half a lip below the face."""
    pos, dd, sdir = sc.tnut[0], V(*sc.tnut[1]).normalized(), sc.tnut[2]
    s = V(*{'X': (1, 0, 0), 'Y': (0, 1, 0), 'Z': (0, 0, 1)}[sdir])
    w = dd.cross(s).normalized()
    dz = parts['__zc__'] if moving else 0.0
    pf = V(pos[0], pos[1], pos[2] + dz) + dd * (P.SLOT_LIP / 2)
    # screw axis point at that depth
    t = (pf - g['p0']).dot(g['a']); pa = g['p0'] + g['a'] * t
    ext = [nm for nm in parts if (nm.startswith('upright_') or nm.startswith('crossbar')) and parts[nm][0].isInside(pf + w * 6.0, 0.01)]
    if not ext:
        return None
    shp = parts[ext[0]][0]

    def edge(sign):
        lo_, hi_ = 0.0, 8.0
        if shp.isInside(pa, 0.01):
            return 0.0
        for _ in range(30):
            m = (lo_ + hi_) / 2
            if shp.isInside(pa + w * (sign * m), 0.01):
                hi_ = m
            else:
                lo_ = m
        return (lo_ + hi_) / 2
    e1, e2 = edge(1), edge(-1)
    return abs(e1 - e2) / 2


def unused_holes(parts, screws_axes):
    """rule 5: concave full cylinders (d < 14) in fab / print parts with no screw axis through them."""
    out = []
    for nm, v in parts.items():
        if nm.startswith('__'):
            continue
        pt, kind = v
        if kind not in ('fab', 'print') or nm.startswith('slider_'):
            continue
        seen = []
        for c in cyls(nm, pt):
            if not (c['concave'] and c['frac'] > 0.8):
                continue
            mid = c['loc'] + c['d'] * ((c['t0'] + c['t1']) / 2)
            if any(_perp(mid, q, c['d']) < 0.05 and abs(abs(c['d'].dot(e)) - 1) < 1e-4 for q, e in seen):
                continue
            seen.append((mid, c['d']))
            used = any(abs(c['d'].dot(a)) > 0.9995 and _perp(mid, p0, a) < TOL_FIND and -25.0 <= (mid - p0).dot(a) <= L + 1.0 for p0, a, L in screws_axes)
            if not used:
                ex = next(((pre, dd, n_, w_) for (pre, dd), (n_, w_) in NO_FASTENER_OK.items() if nm.startswith(pre) and abs(dd - 2 * c['r']) < 0.06), None)
                out.append(dict(part=nm, d=round(2 * c['r'], 2), at=[round(v, 1) for v in mid.toTuple()], ex=ex))
    cnt = collections.Counter((u['part'], u['ex'][0], u['ex'][1]) for u in out if u['ex'])
    for u in out:
        ex = u.pop('ex')
        if ex is None:
            u['ok'], u['why'] = False, None
        else:
            n = cnt[(u['part'], ex[0], ex[1])]
            u['ok'] = n <= ex[2]; u['why'] = ex[3] if u['ok'] else f'{n} unused d{u["d"]} holes in {u["part"]}, only {ex[2]} expected ({ex[3]})'
    return out


def patterns(results):
    """whole-pattern cross-check: for each vendor part in a stack, its used holes vs our mating holes (count, pitch, max offset)."""
    by = collections.defaultdict(list)
    for r in results:
        vend = [s for s in r['stack'] if s['kind'] == 'buy' and isinstance(s.get('hole_d'), float)]
        ours = [s for s in r['stack'] if s['kind'] in ('fab', 'print')]
        for v in vend:
            key = (v['part'].rstrip('0123456789').rstrip('_'), r['group'])
            by[key].append(dict(pos=r['pos'], vend_off=v['off'], ours=[(o['part'], o['hole_d'], o['off']) for o in ours], ok=r['ok']))
    rows = []
    for (vp, grp), L in sorted(by.items()):
        pts = [tuple(x['pos']) for x in L]
        pitches = sorted({round(abs(p[i] - q[i]), 1) for p in pts for q in pts for i in range(3) if abs(p[i] - q[i]) > 0.5})[:6]
        rows.append(dict(vendor=vp, group=grp, screws=len(L), max_vendor_off=max(x['vend_off'] for x in L), max_our_off=max([o[2] for x in L for o in x['ours'] if o[2] is not None] or [0.0]), pitches=pitches, all_ok=all(x['ok'] for x in L)))
    return rows


def run(zc=None, log=print):
    zc = P.Z_MIN + P.STROKE / 2 if zc is None else zc
    ps = A.build(zc, chain_links=False)
    parts = {p.name: (p.shape, p.kind) for p in ps}
    parts['__zc__'] = zc
    bbs = {n: v[0].BoundingBox() for n, v in parts.items() if not n.startswith('__')}
    res = []; axes = []
    for moving, L_ in ((False, A.fixed_screws()), (True, A.carriage_screws())):
        for sc in L_:
            r = judge(sc, moving, parts, bbs); res.append(r)
            g = (V(sc.pos[0], sc.pos[1], sc.pos[2] + (zc if moving else 0.0)), V(*sc.out).normalized() * -1.0, P.HW[sc.spec][2])
            axes.append(g)
            if not r['ok']:
                log(f'   FAIL {r["screw"]} | {r["group"]} | at {r["pos"]} | ' + '; '.join(r['defects']))
    un = unused_holes(parts, axes)
    for u in un:
        if not u['ok']:
            log(f'   FAIL hole without a fastener: {u["part"]} d{u["d"]} at {u["at"]}')
    pat = patterns(res)
    summ = collections.OrderedDict()
    for r in res:
        k = (r['group'], r['screw']); s = summ.setdefault(k, dict(group=r['group'], screw=r['screw'], qty=0, ok=0, stack=None, notes=set(), defects=set()))
        s['qty'] += 1; s['ok'] += r['ok']; s['stack'] = s['stack'] or r['stack']; s['notes'] |= set(r['notes']); s['defects'] |= set(r['defects'])
    table = [dict(v, notes=sorted(v['notes']), defects=sorted(v['defects'])) for v in summ.values()]
    return dict(screws=res, table=table, unused_holes=un, patterns=pat,
                n_fail=sum(not r['ok'] for r in res) + sum(not u['ok'] for u in un),
                exceptions=dict(slot_ok=SLOT_OK, external=EXTERNAL, no_fastener_ok={f'{k[0]} d{k[1]}': v for k, v in NO_FASTENER_OK.items()}, clamp_not_modelled=CLAMP_NOT_MODELLED))


def fmt_table(rep):
    lines = ['| screw | qty | ok | group | stack (part: hole d / offset) | notes / defects |', '|---|---|---|---|---|---|']
    for t in rep['table']:
        st = '; '.join(f'{s["part"]} {s["role"]}: {s["hole_d"]}' + (f' / {s["off"]}' if s.get('off') is not None else '') for s in (t['stack'] or []))
        lines.append(f'| {t["screw"]} | {t["qty"]} | {t["ok"]} | {t["group"]} | {st} | {"; ".join(t["defects"]) or "; ".join(t["notes"]) or "-"} |')
    lines += ['', '| vendor part | group | screws | max vendor-hole offset | max our-hole offset | pitches seen | ok |', '|---|---|---|---|---|---|---|']
    for p in rep['patterns']:
        lines.append(f'| {p["vendor"]} | {p["group"]} | {p["screws"]} | {p["max_vendor_off"]} | {p["max_our_off"]} | {p["pitches"]} | {p["all_ok"]} |')
    return '\n'.join(lines)


if __name__ == '__main__':
    sys.stdout.reconfigure(line_buffering=True)
    rep = run()
    json.dump(rep, open(os.path.join(P.HERE, 'out', 'hole_reg.json'), 'w'), indent=1, default=str)
    open(os.path.join(P.HERE, 'out', 'hole_reg.md'), 'w').write(fmt_table(rep) + '\n')
    print(fmt_table(rep))
    print('unused holes:', [u for u in rep['unused_holes']])
    print('FAILS', rep['n_fail'])
