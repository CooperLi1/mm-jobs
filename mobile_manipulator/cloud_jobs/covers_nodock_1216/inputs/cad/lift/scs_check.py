"""rev 5.3b (SCS quote of 5.3a found 4 blockers the meta-based DFM missed): check every quote file in cad/quote/lift against the
SendCutSend rules GEOMETRICALLY, from the exported STEP itself (no self-declared metadata):
  F1 faces: only PLANE / CYLINDER faces (a freeform face makes SCS quote the part as CNC);
  F2 thickness: every planar face is either a sheet face (an opposite parallel face at exactly t) or an edge face (one in-plane size <= t);
  B1 bend radius = the SCS radius for the material / gauge;
  B2 flange: formed (outside) flange >= SCS min flange over >= 60 % of the bend length, on both sides of every bend;
  B4 collinear bend segments with a gap between them (SCS merges them: the gap is inside the die area).
  F3 micro-step faces (a plug / fill ending 0.005 off the sheet face).
  B3 die zone: every hole / cut-out (inner wire) of a flange keeps its edge >= die/2 + 0.5 from the bend centreline (flat distance = from the
     tangent + half the neutral arc; rev 5.3d SCS-calibrated: 20.1 warned at die 40, 20.7 / 22.0 passed; WARN below die/2 + 2. t < 4.7: FAIL below die/2, WARN below die/2 + 1, since SCS carted .063 / .090 at die/2 exactly), when it lies within the bend's length (+- die/2);
  T1 tapping: a tapped part (manifest tapped_holes) is >= 0.89 in (22.6 mm) in its smallest outline size (SCS tapping minimum seen in the 5.3a quote);
  L1 laser: smallest hole >= 0.5 t.
  L2 (2026-12-03) SCS laser MIN PART SIZE per material + gauge (MIN_PART, sendcutsend.com/materials/min-max): e.g. 6061 .250 12.7 x 19.05,
     6061 .500 25.4 x 25.4. T1 / T2 tapping minimum per material: steel / CRS 25.4 (1.00 in), aluminium 22.6 (warn < 25.4 x 38.1).
  T3 (arm manifest mode) the pre-tap holes in the STEP (2.60 / 3.41 / 4.32 / 5.16, grouped per axis) == the tap list, exactly.
Arm / other projects: python scs_check.py --manifest parts.csv  (columns part,file,mat,gauge + any of M2,M2.5,M3,M4,M5,M6,M8,M10).
Usage: python scs_check.py [quote_dir]  -> prints one block per file, writes out/scs_check.json; exit 1 on any FAIL."""
import csv, glob, json, math, os, re, sys
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
import params_lift as P

QDIR = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else os.path.join(P.HERE, '..', 'quote', 'lift')
GAUGE = {'187': 4.75, '250': 6.35, '375': 9.53, '063': 1.60, '075': 1.90, '074': 1.88, '090': 2.29, '100': 2.54, '125': 3.18, '313': 7.95, '500': 12.7}
TAP_MIN = 22.6
# 2026-12-03 (arm CD1 quote: UL_STRIP, DOG1, JSB rejected by SCS; LESSONS F49). SCS laser MINIMUM PART SIZE per material and gauge
# (sendcutsend.com/materials/min-max, read 2026-12-03), (short side, long side) in mm. Mild steel / CRS share the steel row.
MIN_PART = {
    ('6061', '063'): (6.35, 9.53), ('6061', '080'): (6.35, 9.53), ('6061', '100'): (6.35, 9.53), ('6061', '125'): (6.35, 9.53),
    ('6061', '187'): (12.7, 12.7), ('6061', '250'): (12.7, 19.05), ('6061', '313'): (19.05, 25.4), ('6061', '375'): (19.05, 25.4),
    ('6061', '500'): (25.4, 25.4),
    ('5052', '063'): (6.35, 9.53), ('5052', '080'): (6.35, 9.53), ('5052', '090'): (6.35, 9.53), ('5052', '100'): (6.35, 9.53),
    ('5052', '125'): (6.35, 9.53), ('5052', '187'): (12.7, 19.05), ('5052', '250'): (12.7, 19.05), ('5052', '313'): (12.7, 19.05),
    ('5052', '375'): (19.05, 25.4), ('5052', '500'): (25.4, 25.4),
    ('STEEL', '059'): (6.35, 9.53), ('STEEL', '074'): (6.35, 9.53), ('STEEL', '075'): (6.35, 9.53), ('STEEL', '104'): (6.35, 9.53),
    ('STEEL', '119'): (6.35, 9.53), ('STEEL', '135'): (6.35, 9.53), ('STEEL', '187'): (12.7, 19.05), ('STEEL', '250'): (12.7, 19.05),
    ('STEEL', '375'): (25.4, 25.4), ('STEEL', '500'): (25.4, 25.4),
}
# SCS TAPPING minimum flat part size (sendcutsend.com/materials/processing-min-max: 1" x 1.5" for every listed stock). Steel / CRS is
# enforced at 1.00 in (the cart refused the 22.6 CRS strip); aluminium has been accepted by the instant quote down to 0.89 in (22.6), so
# aluminium FAILS below 22.6 and WARNS below 25.4 x 38.1.
TAP_MIN_PART = {'STEEL': (25.4, 38.1, 25.4), '5052': (22.6, 38.1, 25.4), '6061': (22.6, 38.1, 25.4)}   # (fail short, published long, published short)
# Extra bend tables (SCS bending guideline, research/fab_and_models.md / FAB_VERIFY 1.3), same keys as params_lift.SHEET.
BEND_X = {
    '5052': {2.29: dict(ri=0.81, k=0.37, die=12.0, min_flange=8.28), 3.18: dict(ri=3.18, k=0.44, die=16.0, min_flange=12.09),
             2.54: dict(ri=3.18, k=0.40, die=16.0, min_flange=11.76)},
    'STEEL': {1.90: dict(ri=1.60, k=0.40, die=12.0, min_flange=7.85), 1.88: dict(ri=1.60, k=0.40, die=12.0, min_flange=7.85)},
}
# SCS tap size range per stock (smallest, largest metric), research/fab_verify/FAB_VERIFY.md 1.1 (datasheets, read 2026-12-02; the
# lower ends there are an INFERENCE from inch sizes). 6061 .375 M4: accepted by the SCS cart 2026-12-03 (upper_J3B 4 x M4).
_ORD = ['M2', 'M2.5', 'M3', 'M4', 'M5', 'M6', 'M8', 'M10']
TAP_RANGE = {('STEEL', '059'): ('M2', 'M3'), ('STEEL', '074'): ('M2', 'M6'), ('STEEL', '075'): ('M2', 'M6'), ('STEEL', '104'): ('M2', 'M6'),
             ('STEEL', '119'): ('M2', 'M8'), ('STEEL', '135'): ('M2', 'M10'), ('STEEL', '187'): ('M2.5', 'M10'), ('STEEL', '250'): ('M2.5', 'M10'),
             ('STEEL', '375'): ('M6', 'M10'), ('STEEL', '500'): ('M6', 'M10'),
             ('5052', '063'): ('M2', 'M4'), ('5052', '080'): ('M2', 'M6'), ('5052', '090'): ('M2', 'M6'), ('5052', '100'): ('M2', 'M6'),
             ('5052', '125'): ('M2', 'M10'), ('5052', '187'): ('M3', 'M10'), ('5052', '250'): ('M3', 'M10'), ('5052', '313'): ('M3', 'M10'),
             ('5052', '375'): ('M5', 'M10'), ('5052', '500'): ('M5', 'M10'),
             ('6061', '063'): ('M2', 'M6'), ('6061', '125'): ('M2', 'M10'), ('6061', '187'): ('M2', 'M10'), ('6061', '250'): ('M2.5', 'M10'),
             ('6061', '313'): ('M2.5', 'M10'), ('6061', '375'): ('M4', 'M10'), ('6061', '500'): ('M5', 'M10')}
PRETAP_D = {1.66: 'M2', 2.11: 'M2.5', 2.60: 'M3', 3.41: 'M4', 4.32: 'M5', 5.16: 'M6', 6.96: 'M8', 8.74: 'M10'}   # sendcutsend.com/services/tapping (sheet), read 2026-12-03


def matkey(mat):
    m = mat.upper()
    return 'STEEL' if m in ('A36', 'CRS', 'STEEL', 'MILD', 'HRPO', '1008') else ('6061' if '6061' in m else '5052')


def table(mat, t):
    k = matkey(mat)
    if k == '6061':
        return None                                                 # SCS does not bend 6061
    base = P.SHEET_ST if k == 'STEEL' else P.SHEET
    return base.get(t) or BEND_X.get(k, {}).get(t)


def hole_counts(shp):
    """count holes by pre-tap diameter: cylinder faces grouped by axis line (a through hole split in 2 faces counts once); edge notches excluded"""
    seen = {}
    planes = [(pf.normalAt(), pf.outerWire().Edges()) for pf in shp.Faces() if pf.geomType() == 'PLANE']
    for f in shp.Faces():
        if f.geomType() != 'CYLINDER':
            continue
        cy = f._geomAdaptor().Cylinder(); d = round(2 * cy.Radius(), 2)
        key = next((k for k in PRETAP_D if abs(k - d) < 0.005), None)   # 3.40 = M3 clearance is NOT a 3.41 pre-tap
        if key is None:
            continue
        a = cy.Axis(); dv = cq.Vector(a.Direction().X(), a.Direction().Y(), a.Direction().Z()); o = cq.Vector(a.Location().X(), a.Location().Y(), a.Location().Z())
        # 2026-12-03 (sheet_j2, LESSONS P80): a pre-tap circle that BREAKS the part outline (its arc is in the OUTER wire of a plate face
        # normal to the axis) is a notch, not a hole: SCS does not tap it (YK inboard cover taps at (+-52, 120): SCS 22 vs our 24).
        if any(abs(abs(n.dot(dv)) - 1) < 1e-3 and any(e.isSame(oe) for e in f.Edges() for oe in ow) for n, ow in planes):
            continue
        p = o - dv * o.dot(dv)                                       # axis point closest to the origin
        # 2026-12-03 (sheet_j2): COAXIAL taps in two different walls (UB inboard + outboard cover taps at x 60 / 140) are separate taps:
        # the key also carries the face's axial position (2 mm bins, axis sign normalised); the 2 halves of one split bore share a bin.
        sg = next((1.0 if c > 0 else -1.0) for c in dv.toTuple() if abs(c) > 1e-6); u = round(f.Center().dot(dv * sg) / 2.0)
        seen.setdefault(key, set()).add(tuple(round(x, 1) for x in p.toTuple()) + tuple(round(abs(x), 3) for x in dv.toTuple()) + (u,))
    return {PRETAP_D[k]: len(v) for k, v in seen.items()}


def micro_steps(shp, tol=0.05):
    """F3: parallel overlapping planar faces offset by 0 < d < tol (a plug / fill that ends 0.005 off the sheet face leaves a ring
    step round the new hole). 2026-12-03 CD1 r2 (LESSONS P83): SCS refused to tap every pre-tap hole sitting in such a ring
    (forearm_IS 0/2, OS 1/4, CF 2/5; the clean holes were all offered). Returns [(d, centre, area of the smaller face)]."""
    pl = []
    for f in shp.Faces():
        if f.geomType() != 'PLANE':
            continue
        p = BRepAdaptor_Surface(f.wrapped).Plane(); a = p.Axis().Direction(); n = (a.X(), a.Y(), a.Z()); o = p.Location()
        i = max(range(3), key=lambda k: abs(n[k])); sg = 1.0 if n[i] > 0 else -1.0; n = tuple(sg * c for c in n)
        pl.append((n, n[0] * o.X() + n[1] * o.Y() + n[2] * o.Z(), f, f.BoundingBox()))
    out = []
    for i, (n, k, f, b) in enumerate(pl):
        for n2, k2, f2, b2 in pl[i + 1:]:
            if abs(n[0] * n2[0] + n[1] * n2[1] + n[2] * n2[2]) > 0.99999 and 1e-6 < abs(k - k2) < tol and \
               b.xmin <= b2.xmax + 0.5 and b2.xmin <= b.xmax + 0.5 and b.ymin <= b2.ymax + 0.5 and b2.ymin <= b.ymax + 0.5 and b.zmin <= b2.zmax + 0.5 and b2.zmin <= b.zmax + 0.5:
                sm = f if f.Area() < f2.Area() else f2; c = sm.Center()
                out.append((round(abs(k - k2), 4), (round(c.x, 1), round(c.y, 1), round(c.z, 1)), round(sm.Area(), 2)))
    return out


def size_rows(shp, mat, g, t, tapped):
    """L2 SCS min part size per material / gauge; T2 tapping min part size per material. Smallest outline sizes of the solid,
    sheet thickness excluded (a bent part is checked on its 3D outline, which is never larger than its flat pattern)."""
    rows = []
    bb = shp.BoundingBox(); dims = sorted((bb.xlen, bb.ylen, bb.zlen))
    if dims[0] <= t + 0.1:
        dims = dims[1:]
    a, b = dims[0], dims[1]
    k = matkey(mat); mp = MIN_PART.get((k, g))
    if mp is None:
        rows.append(dict(rule='L2', ok=False, warn=True, msg=f'no SCS min part size on file for {k} .{g}'))
    else:
        rows.append(dict(rule='L2', ok=a >= mp[0] - 0.01 and b >= mp[1] - 0.01, warn=False, msg=f'part {a:.1f} x {b:.1f} >= SCS min {mp[0]} x {mp[1]} ({k} .{g})'))
    if tapped:
        fs, pl, ps = TAP_MIN_PART[k]
        ok = a >= fs - 0.01 and b >= ps - 0.01
        rows.append(dict(rule='T2', ok=ok, warn=False, msg=f'tapped: part {a:.1f} x {b:.1f}, short side >= {fs} ({k} tapping minimum)'))
        if ok and (a < ps - 0.01 or b < pl - 0.01):
            rows.append(dict(rule='T2', ok=False, warn=True, msg=f'tapped: below the published 1 x 1.5 in ({ps} x {pl}); instant quote has accepted {fs} in {k}'))
    return rows


def check_any(fn, mat, g, taps=None):
    """arm / other projects: SCS check of one STEP with explicit material ('5052' / '6061' / 'CRS') and gauge ('125' ...).
    taps = {'M3': n, 'M4': n} expected SCS taps (the pre-tap holes in the STEP must match exactly)."""
    t = GAUGE[g]
    tmp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '_scs_any'); os.makedirs(tmp, exist_ok=True)
    m_ = 'A36' if matkey(mat) == 'STEEL' else '5052'
    link = os.path.join(tmp, f'lift_{re.sub("[^A-Za-z0-9]", "", os.path.basename(fn)[:-5])}_{m_}_{g}_qty1.step')
    if os.path.lexists(link):
        os.remove(link)
    os.symlink(os.path.abspath(fn), link)
    try:
        _, _, _, rows = check_file(link, mat_override=mat)
    finally:
        os.remove(link)
    shp = cq.importers.importStep(fn).val()
    hc = hole_counts(shp)
    tapped = bool(taps) and any(taps.values())
    rows += size_rows(shp, mat, g, t, tapped)
    ms = micro_steps(shp)
    big = [m for m in ms if m[2] >= 1.0]
    rows.append(dict(rule='F3', ok=not big, warn=False, msg=f'no micro-step faces (parallel planes < 0.05 apart, >= 1 mm2): {big[:6] if big else "none"}'))
    if ms and not big:
        rows.append(dict(rule='F3', ok=False, warn=True, msg=f'tiny micro-steps < 1 mm2 (frozen geometry?): {ms[:4]}'))
    if taps is not None:
        exp = {k: v for k, v in taps.items() if v}
        got = {k: v for k, v in hc.items() if v}
        rows.append(dict(rule='T3', ok=exp == got, warn=False, msg=f'pre-tap holes in the STEP {got or "none"} == list {exp or "none"}'))
        rg = TAP_RANGE.get((matkey(mat), g))
        for k in got:
            if rg is None:
                rows.append(dict(rule='T4', ok=False, warn=True, msg=f'no SCS tap range on file for {matkey(mat)} .{g} ({k})'))
            else:
                ok_ = _ORD.index(rg[0]) <= _ORD.index(k) <= _ORD.index(rg[1])
                rows.append(dict(rule='T4', ok=ok_, warn=False, msg=f'{k} inside the SCS tap range {rg[0]}..{rg[1]} for {matkey(mat)} .{g}'))
    return rows


def V3(v):
    return cq.Vector(v.x, v.y, v.z)


def samples(edge, n=24):
    if edge.geomType() == 'LINE':
        return [edge.startPoint(), edge.endPoint()]
    return [edge.positionAt(i / n) for i in range(n + 1)]


def wire_pts(w):
    pts = []
    for e in w.Edges():
        pts += samples(e)
    return pts


def check_file(fn, mat_override=None):
    base = os.path.basename(fn)
    m = re.match(r'lift_(.+)_(5052|A36)_(\d{3})_qty(\d+)\.(step|dxf)$', base)
    name, mat, g = m.group(1), m.group(2), m.group(3); t = GAUGE[g]
    if mat_override:
        mat = mat_override
    rows = []
    def add(rule, ok, msg, warn=False):
        rows.append(dict(rule=rule, ok=bool(ok), warn=warn, msg=msg))
    if base.endswith('.dxf'):
        add('B0', True, 'flat DXF part (no bends)')
        return name, t, mat, rows
    shp = cq.importers.importStep(fn).val()
    faces = shp.Faces()
    bad = [f for f in faces if f.geomType() not in ('PLANE', 'CYLINDER')]
    add('F1', not bad, f'{len(faces)} faces, non plane/cylinder: ' + (', '.join(f'{f.geomType()} {f.Area():.1f} mm2 at {tuple(round(c, 1) for c in f.Center().toTuple())}' for f in bad) or 'none'))
    planes = [f for f in faces if f.geomType() == 'PLANE']
    # F2: thickness / edge faces
    badt = []
    axes = []                                                       # bend axes (SCS radius cylinders): faces normal to them are profile faces
    tb0 = table(mat, t)
    for f in faces:
        if f.geomType() == 'CYLINDER' and tb0:
            cy_ = f._geomAdaptor().Cylinder()
            if min(abs(cy_.Radius() - tb0['ri']), abs(cy_.Radius() - tb0['ri'] - t)) < 0.05:
                a_ = cy_.Axis().Direction(); axes.append(cq.Vector(a_.X(), a_.Y(), a_.Z()))
    for f in planes:
        n = f.normalAt(); c = f.Center(); bb = f.BoundingBox()
        if any(abs(abs(n.dot(a_)) - 1) < 1e-4 for a_ in axes):
            continue
        # in-plane extents: project the face's vertices on two in-plane axes
        a1 = n.cross(cq.Vector(0, 0, 1)) if abs(n.z) < 0.9 else n.cross(cq.Vector(1, 0, 0)); a1 = a1.normalized(); a2 = n.cross(a1)
        vs = wire_pts(f.outerWire())
        e1 = max(v.dot(a1) for v in vs) - min(v.dot(a1) for v in vs); e2 = max(v.dot(a2) for v in vs) - min(v.dot(a2) for v in vs)
        if min(e1, e2) <= t + 0.05:
            continue
        opp = [g_ for g_ in planes if g_ is not f and g_.normalAt().dot(n) < -0.999 and abs(abs((g_.Center() - c).dot(n)) - t) < 0.02]
        if not opp:
            badt.append(f'{f.Area():.0f} mm2 n {tuple(round(x, 2) for x in n.toTuple())} at {tuple(round(x, 1) for x in c.toTuple())}')
    badt.sort(key=lambda x: -float(x.split(' mm2')[0]))
    add('F2', not badt, 'every wide planar face has its opposite face at t' if not badt else f'no opposite face at t ({len(badt)} faces, largest first): ' + '; '.join(badt[:6]),
        warn=bool(badt) and mat_override is not None and all(float(x.split(' mm2')[0]) <= 300.0 for x in badt))   # arm manifest: small faces at bend corners / reliefs are a heuristic miss (SCS quoted IS / OS / KD as sheet)
    tb = table(mat, t)
    cyls = [f for f in faces if f.geomType() == 'CYLINDER']
    bends = []
    for f in cyls:
        s = f._geomAdaptor(); cy = s.Cylinder(); r = cy.Radius()
        ax = cy.Axis(); d = cq.Vector(ax.Direction().X(), ax.Direction().Y(), ax.Direction().Z()); o = cq.Vector(ax.Location().X(), ax.Location().Y(), ax.Location().Z())
        lines = [e for e in f.Edges() if e.geomType() == 'LINE' and abs(abs((e.endPoint() - e.startPoint()).normalized().dot(d)) - 1) < 1e-4]
        if len(lines) < 2 or f.Area() < 5 * t or max(e.Length() for e in lines) <= t + 0.05:
            continue                                                  # a hole / fillet, not a bend
        if tb is None:
            add('B1', False, f'bend in a gauge SCS does not bend ({mat} {t})'); continue
        if abs(r - tb['ri']) > 0.05 and abs(r - tb['ri'] - t) > 0.05:
            if r < 3 * t + tb['ri'] + 1:                              # a large-radius cylinder would be an outline feature; small ones = wrong bend radius
                add('B1', False, f'cylinder r {r:.2f} with 2 axial edges: not the SCS radius {tb["ri"]} / {tb["ri"] + t:.2f}', warn=True)
            continue
        if abs(r - tb['ri']) <= 0.05:
            bends.append((f, o, d, r, lines))
    add('B1', True, f'{len(bends)} bend(s), inside r {tb["ri"] if tb else "-"}')
    # 2026-12-03 (arm manifest): refine F1 now that the bends are known. A CONE is a countersink: legal only as the SCS countersink
    # service (aluminium, part >= 1 x 4 in) -> WARN + rule C1. A freeform face on a FLAT part (no bends) is a laser profile side wall,
    # which SCS cuts (W1P, JBP were quoted as laser) -> WARN. Freeform on a bent part stays a FAIL (SCS offers CNC only).
    for x in rows:
        if x['rule'] == 'F1' and not x['ok']:
            kinds = {f.geomType() for f in bad}
            if kinds <= {'CONE'} or (not bends and kinds <= {'CONE', 'BSPLINE', 'BEZIER', 'SURFACE_OF_EXTRUSION'}):
                x['warn'] = True; x['msg'] += ' [countersinks / flat-profile side walls: allowed, see C1]'
    if any(f.geomType() == 'CONE' for f in bad):
        bb_ = shp.BoundingBox(); dd_ = sorted((bb_.xlen, bb_.ylen, bb_.zlen))
        dd_ = dd_[1:] if dd_[0] <= t + 0.1 or bends else dd_[1:]
        okc = matkey(mat) in ('5052', '6061') and dd_[0] >= 25.4 - 0.01 and dd_[1] >= 101.6 - 0.01
        add('C1', okc, f'{sum(f.geomType() == "CONE" for f in bad)} countersink cone face(s): order SCS countersinking (aluminium, part >= 25.4 x 101.6); part {dd_[0]:.1f} x {dd_[1]:.1f}')
    # B4 (2026-12-03, AB D2 quote, LESSONS D46): SCS merges COLLINEAR bend segments (same axis line, same radius) into ONE bend line;
    # a gap between them is a cut-out ON that line -> inside the die area ("Deformation Warning: n Bends Affected").
    segs_ = []; adjf_ = []
    for f, o, d, r, lines in bends:
        u = [p.dot(d) for e in lines for p in (e.startPoint(), e.endPoint())]
        segs_.append((d, o - d * o.dot(d), min(u), max(u)))
        ed_ = f.Edges(); adjf_.append({k_ for k_, g_ in enumerate(planes) if any(e1.isSame(e2) for e1 in g_.Edges() for e2 in ed_)})
    done_ = set()
    for i, (d1, p1, a1, b1) in enumerate(segs_):
        if i in done_:
            continue
        grp = [i] + [j for j, (d2, p2, a2, b2) in enumerate(segs_) if j > i and abs(abs(d1.dot(d2)) - 1) < 1e-4 and (p1 - p2).Length < 0.05]
        done_.update(grp)
        if len(grp) < 2:
            continue
        iv = sorted((min(segs_[k][2] * (1 if segs_[k][0].dot(d1) > 0 else -1), segs_[k][3] * (1 if segs_[k][0].dot(d1) > 0 else -1)),
                     max(segs_[k][2] * (1 if segs_[k][0].dot(d1) > 0 else -1), segs_[k][3] * (1 if segs_[k][0].dot(d1) > 0 else -1))) for k in grp)
        # merged only when neighbouring segments share a flat face (one flange bent along the line, the gap = a cut-out IN the bend, as AB D2);
        # separate tabs on a common line (AB G) are separate bends: SCS quoted G with no warning (2026-12-03 calibration)
        kk = sorted(grp, key=lambda k: min(segs_[k][2] * (1 if segs_[k][0].dot(d1) > 0 else -1), segs_[k][3] * (1 if segs_[k][0].dot(d1) > 0 else -1)))
        gaps = [(iv[k][1], iv[k + 1][0]) for k in range(len(iv) - 1) if iv[k + 1][0] - iv[k][1] > 0.1 and adjf_[kk[k]] & adjf_[kk[k + 1]]]
        if not gaps:
            continue
        # material inside each gap: its flat distance from the merged bend centreline must be >= die/2 (same as B3)
        from OCP.BRepExtrema import BRepExtrema_DistShapeShape
        ax_i = max(range(3), key=lambda k: abs(d1.toTuple()[k])); bb_ = shp.BoundingBox()
        lo_ = [bb_.xmin - 1, bb_.ymin - 1, bb_.zmin - 1]; hi_ = [bb_.xmax + 1, bb_.ymax + 1, bb_.zmax + 1]
        rng_ = tb['ri'] + t; need4 = tb['die'] / 2; worst4 = None
        for g0, g1 in gaps:
            sgn = 1 if d1.toTuple()[ax_i] > 0 else -1
            a_, b_ = sorted((g0 * sgn + 0.5 * sgn, g1 * sgn - 0.5 * sgn)) if g1 - g0 > 1.0 else (None, None)
            if a_ is None:
                continue
            l2, h2 = list(lo_), list(hi_); l2[ax_i], h2[ax_i] = a_, b_
            slab = cq.Solid.makeBox(h2[0] - l2[0], h2[1] - l2[1], h2[2] - l2[2], cq.Vector(*l2))
            try:
                mat_ = shp.intersect(slab)
            except Exception:
                continue
            if not mat_.Solids():
                continue
            line_ = cq.Edge.makeLine(p1 + d1 * (sgn * (a_ + b_) / 2 * sgn - 1000), p1 + d1 * (sgn * (a_ + b_) / 2 * sgn + 1000))
            ex = BRepExtrema_DistShapeShape(line_.wrapped, mat_.wrapped); ex.Perform(); dist = ex.Value()
            v = math.sqrt(max(dist * dist - rng_ * rng_, 0.0)); dcl = v + 0.5 * math.radians(90) * (tb['ri'] + tb['k'] * t) / 2 * 0 + 0.0
            dcl = v + (math.radians(90) * (tb['ri'] + tb['k'] * t)) / 2
            worst4 = dcl if worst4 is None else min(worst4, dcl)
        if worst4 is not None:
            add('B4', worst4 >= need4 - 0.05, warn=worst4 < need4 - 0.05, msg=f'{len(grp)} collinear bend segments on one line (axis {tuple(round(x, 2) for x in d1.toTuple())}): SCS merges them; material in the gap(s) {worst4:.1f} from the merged bend centreline (need >= die/2 {need4}) [WARN only: not yet calibrated to SCS: D2 warned, G clean (main 2026-12-03)]')
    b5_far = {}
    for bi, (f, o, d, r, lines) in enumerate(bends):
        u = [p.dot(d) for e in lines for p in (e.startPoint(), e.endPoint())]; u0, u1 = min(u), max(u)
        # angle from the two tangent lines
        pa = [e.startPoint() for e in lines]
        rad = [(p - o) - d * ((p - o).dot(d)) for p in pa]
        ang = max(math.degrees(rad[0].getAngle(q)) for q in rad[1:])
        neutral = math.radians(ang) * (tb['ri'] + tb['k'] * t)
        tag = f'bend {bi + 1} (axis {tuple(round(x, 2) for x in d.toTuple())}, length {u1 - u0:.1f}, {ang:.0f} deg)'
        seen_side = []
        for e in lines:
            p = e.startPoint(); rv = ((p - o) - d * ((p - o).dot(d))).normalized()
            if any(abs(rv.dot(q) - 1) < 1e-3 for q in seen_side):
                continue
            seen_side.append(rv)
            adj = [g_ for g_ in planes if abs(g_.normalAt().dot(rv)) > 0.999 and abs((p - g_.Center()).dot(g_.normalAt())) < 0.02 and g_.BoundingBox().xmin - 0.05 <= p.x <= g_.BoundingBox().xmax + 0.05 and g_.BoundingBox().ymin - 0.05 <= p.y <= g_.BoundingBox().ymax + 0.05 and g_.BoundingBox().zmin - 0.05 <= p.z <= g_.BoundingBox().zmax + 0.05]
            if not adj:
                add('B2', False, f'{tag}: no flat face at the tangent line {tuple(round(x, 1) for x in p.toTuple())}'); continue
            fl = max(adj, key=lambda g_: g_.Area())
            away = d.cross(rv).normalized()
            if (fl.Center() - p).dot(away) < 0:
                away = -away
            # 2D polygon of the flange face (outer wire) in (u, v): v from the tangent line along `away`
            segs = []                                                # per edge (wire edge order / orientation is not a closed chain)
            for e_ in fl.outerWire().Edges():
                pl_ = [(q.dot(d), (q - p).dot(away)) for q in samples(e_)]
                segs += list(zip(pl_, pl_[1:]))
            n_ok = 0; n = 41; worst = 1e9; vfar = 0.0
            # SCS-calibrated (J5D_S probes 2026-12-03, 5052 .187): formed flange 20.32 (flat 15.8 from the bend line) -> 'Bend Minimum Flange
            # Contact Error'; 20.82 (flat 16.3) carted clean. The published .798 / .619 in is not enough at the line: +0.5 from .187 up.
            mfc_ = tb['min_flange'] + (0.5 if t >= 4.7 else 0.0)
            for i in range(n):
                us = u0 + (u1 - u0) * (i + 0.5) / n
                xs = sorted(v1 + (v2 - v1) * (us - a1) / (a2 - a1) for (a1, v1), (a2, v2) in segs if (a1 - us) * (a2 - us) < 0 and abs(a2 - a1) > 1e-9)
                ends = [v for v in xs if v > 0.05]
                vend = ends[0] if ends else 0.0
                vfar = max([vfar] + ends)
                formed = vend + tb['ri'] + t
                worst = min(worst, formed)
                n_ok += formed >= mfc_ - 0.01
            frac = n_ok / n
            b5_far.setdefault(bi, []).append(vfar)
            # from .187 up SCS wants the minimum over (nearly) the FULL bend: J5D_S V8 (5052 .187, r2 flange corners, 71 %) got the cart-blocking
            # 'Bend Minimum Flange Contact Error ... requires a minimum flange length of at least 0.619"' (flat; = formed 0.798 = 20.27);
            # forearm_CF at 98 % carted clean. -> t >= 4.7: FAIL < 90 %, WARN 90..99.9 %.
            need2 = 0.9 if t >= 4.7 else 0.6
            w2_ = t >= 4.7 and 0.9 <= frac < 0.999
            add('B2', frac >= need2 and not w2_, f'{tag} side {len(seen_side)}: formed flange >= {mfc_:.2f} over {100 * frac:.0f} % of the bend length (shortest {worst:.1f}; need >= {100 * need2:.0f} %'
                + (', WARN < 100 % from .187 up)' if t >= 4.7 else ')'), warn=w2_)
            # B3: holes / cut-outs in faces of this flange (both skins)
            skins = [g_ for g_ in planes if abs(abs(g_.normalAt().dot(fl.normalAt())) - 1) < 1e-4 and abs((g_.Center() - fl.Center()).dot(fl.normalAt())) < t + 0.05]
            need = tb['die'] / 2; worst_h = None
            for sk in skins:
                for w in sk.innerWires():
                    pts = wire_pts(w)
                    vmin = min((q - p).dot(away) for q in pts); um = [q.dot(d) for q in pts]
                    if vmin < -0.5 or max(um) < u0 - need or min(um) > u1 + need:
                        continue                                    # other side of the bend, or beside the bend's length
                    dcl = vmin + neutral / 2
                    c_ = sum((q for q in pts), cq.Vector()) / len(pts)
                    if worst_h is None or dcl < worst_h[0]:
                        worst_h = (dcl, tuple(round(x, 1) for x in c_.toTuple()))
            if worst_h:
                # rev 5.3d (SCS 'Deformation Warning' on lift gusset L/R, SCS probes 2026-12-03, LESSONS D47): the published 'edge >= die/2 from the
                # centreline' is NOT enough at the limit. SCS warned on a hole edge 20.1 from the CL (die 40) and accepted 20.7 (gusset relay hole), 22.0
                # (A36 .250 end angles), 16.7 / 14.0 (die 25), 27.6 (probe C). Calibrated: FAIL below die/2 + 0.5; WARN below die/2 + 2.0 (keep margin).
                # Thin gauges (arm CD1, 2026-12-03): SCS carted 5052 .063 / .090 at edge = die/2 exactly and .125 at die/2 + 0.3, no warning ->
                # the +0.5 FAIL margin applies only from .187 up (observed at .250); thinner: FAIL < die/2, WARN < die/2 + 1.
                dcl_ = worst_h[0]; mf_, mw_ = ((0.5, 2.1) if t < 5.5 else (0.5, 2.0)) if t >= 4.7 else (0.0, 1.0)
                # 2026-12-14 arm B3c (LESSONS K-BENDZONE3): SCS flagged a d2.6 tap edge 13.4 from the CL on 5052 .187 (die 25) and the flat view's die zone measured 14.1 half-width but SCS raised NO deformation flag on B3u / B2u tie holes and taps at edge 13.2 (same .187, web side) -> the zone is not a single number: .187 FAIL < die/2 + 0.5 (13.0), WARN < die/2 + 2.1 (14.6) = 'needs an SCS DFM look'
                add('B3', dcl_ >= need + mw_, f'{tag} side {len(seen_side)}: nearest cut-out edge {dcl_:.1f} from the bend centreline (FAIL < die/2 + {mf_} = {need + mf_}, WARN < die/2 + {mw_} = {need + mw_}, SCS-calibrated; {dcl_ - neutral / 2:.1f} from the tangent) at {worst_h[1]}',
                    warn=need + mf_ - 0.05 <= dcl_ < need + mw_)
    # B5 (arm CD1 2026-12-03, LESSONS P91): SCS minimum FLAT part size for bending = .375 x 1.5 in (9.53 x 38.1) for every stock
    # (sendcutsend.com/materials/processing-min-max). SCS cut J5D_S (5052 .187, flat ~37 x 37) but dropped the bend ("Operations were removed
    # from your part ... Bending"). Flat estimate: across each bend = both flanges' far edges + 2 (ri + t)... using the neutral arc; along = the
    # part's extent along the bend axis. Formed bbox is a lower bound of the flat size, so take the max.
    if bends:
        bbf = shp.BoundingBox(); dims = sorted([bbf.xlen, bbf.ylen, bbf.zlen])
        flat_l, flat_s = dims[2], dims[1]
        for bi, (f, o, d, r, lines) in enumerate(bends):
            if len(b5_far.get(bi, [])) < 2:
                continue
            pa_ = [e.startPoint() for e in lines]; rad_ = [(q - o) - d * ((q - o).dot(d)) for q in pa_]
            ang_ = max(math.degrees(rad_[0].getAngle(q)) for q in rad_[1:])
            across = sum(sorted(b5_far[bi])[-2:]) + math.radians(ang_) * (tb['ri'] + tb['k'] * t)
            us_ = [v.toTuple() for v in shp.Vertices()]; ua = [cq.Vector(*q).dot(d) for q in us_]; along = max(ua) - min(ua)
            flat_l = max(flat_l, across, along); flat_s = max(flat_s, min(across, along))
        add('B5', flat_l >= 38.1 - 0.05 and flat_s >= 9.53 - 0.05, f'flat part ~{flat_s:.1f} x {flat_l:.1f} (estimate) vs the SCS bending minimum 9.53 x 38.1 (.375 x 1.5 in): below it SCS cuts the part flat and drops the bend')
    # L1 smallest hole
    ds = [2 * e.radius() for e in shp.Edges() if e.geomType() == 'CIRCLE' and e.radius() < 15.0 and e.Length() > 1.9 * math.pi * e.radius()]   # full holes only (2026-12-03: a fillet arc r 1.5 is not a d3 hole)
    if ds:
        if min(ds) >= t / 2 - 1e-6:
            add('L1', True, f'smallest circle d {min(ds):.2f} >= 0.5 t {t / 2:.2f}')
        else:                                                       # 2026-12-03: 0.5 t is SCS's rule of thumb; the datasheet hard minimum is ~0.22-0.3 t
            add('L1', min(ds) >= 0.25 * t - 1e-6, f'smallest circle d {min(ds):.2f} < 0.5 t {t / 2:.2f} (rule of thumb); hard min ~0.25 t {0.25 * t:.2f}', warn=min(ds) >= 0.25 * t - 1e-6)
    return name, t, mat, rows


def main_manifest(mf):
    """python scs_check.py --manifest X.csv : columns part,file,mat,gauge + any of M2,M2.5,M3,M4,M5,M6,M8,M10 (file relative to the csv or absolute).
    Writes <csv stem>_result.json beside it; exit 1 on any FAIL."""
    out = {}; nfail = 0; base = os.path.dirname(os.path.abspath(mf))
    for r in csv.DictReader(open(mf)):
        if not r.get('part') or r['part'].startswith('#'):
            continue
        fn = r['file'] if os.path.isabs(r['file']) else os.path.normpath(os.path.join(base, r['file']))
        taps = {k: int(r.get(k) or 0) for k in ('M2', 'M2.5', 'M3', 'M4', 'M5', 'M6', 'M8', 'M10')}
        if not os.path.exists(fn):
            rows = [dict(rule='F0', ok=False, warn=False, msg=f'missing file {fn}')]
        else:
            rows = check_any(fn, r['mat'], r['gauge'], taps)
        f_ = [x for x in rows if not x['ok'] and not x['warn']]; nfail += len(f_)
        print(f'{r["part"]} ({r["mat"]} .{r["gauge"]}): {"FAIL" if f_ else "ok"}')
        for x in rows:
            print(f'   {"FAIL" if not x["ok"] and not x["warn"] else ("WARN" if not x["ok"] else "ok  ")} {x["rule"]} {x["msg"]}')
        out[r['part']] = dict(file=fn, rows=rows)
    json.dump(out, open(os.path.splitext(mf)[0] + '_result.json', 'w'), indent=1)
    print(f'SCS check: {len(out)} parts, {nfail} FAIL')
    sys.exit(1 if nfail else 0)


def main():
    if '--manifest' in sys.argv:
        return main_manifest(sys.argv[sys.argv.index('--manifest') + 1])
    man = {}
    mf = os.path.join(QDIR, 'manifest.csv')
    if os.path.exists(mf):
        man = {r['part']: r for r in csv.DictReader(open(mf))}
    out = {}; nfail = 0
    for fn in sorted(glob.glob(os.path.join(QDIR, 'lift_*.step')) + glob.glob(os.path.join(QDIR, 'lift_*.dxf'))):
        name, t, mat, rows = check_file(fn)
        r = man.get(name, {})
        if r.get('tapped_holes'):
            if fn.endswith('.step'):
                bb = cq.importers.importStep(fn).val().BoundingBox(); dims = sorted((bb.xlen, bb.ylen, bb.zlen))
                size = dims[0] if dims[0] > t + 0.1 else dims[1]     # smallest outline size of the part (the sheet thickness excluded)
            else:
                size = None
            tmin = TAP_MIN_PART[matkey(mat)][0]                          # 2026-12-03: steel / CRS 25.4, aluminium 22.6
            rows.append(dict(rule='T1', ok=size is None or size >= tmin, warn=size is None, msg=f'tapped ({r["tapped_holes"]}): smallest part size {size if size is None else round(size, 1)} >= {tmin}'))
        if fn.endswith('.step'):
            g_ = re.match(r'.*_(\d{3})_qty', os.path.basename(fn)).group(1)
            rows += [x for x in size_rows(cq.importers.importStep(fn).val(), mat, g_, t, False) if x['rule'] == 'L2']
        if r.get('pem') and r['pem'] != 'none':
            rows.append(dict(rule='N1', ok=False, warn=False, msg=f'press-in hardware {r["pem"]} (user rule: no special nuts)'))
        f_ = [x for x in rows if not x['ok'] and not x['warn']]; nfail += len(f_)
        print(f'{os.path.basename(fn)}: {"FAIL" if f_ else "ok"}')
        for x in rows:
            print(f'   {"FAIL" if not x["ok"] and not x["warn"] else ("WARN" if not x["ok"] else "ok  ")} {x["rule"]} {x["msg"]}')
        out[os.path.basename(fn)] = rows
    json.dump(out, open(os.path.join(P.HERE, 'out', 'scs_check.json'), 'w'), indent=1)
    print(f'SCS check: {len(out)} files, {nfail} FAIL')
    sys.exit(1 if nfail else 0)


if __name__ == '__main__':
    main()
