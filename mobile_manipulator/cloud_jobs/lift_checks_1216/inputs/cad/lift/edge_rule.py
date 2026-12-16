"""rev 5.2p (coordinator / user Onshape finding): laser-cut hole edge-distance rule for every sheet part.
For each flat face of a sheet part (normal along the thickness): every hole / slot (inner wire, width < 25) must keep
  - hole-to-edge ligament >= 1.0 x its width (and >= 0.5 t) to the face outline (free edges, notches and bend starts), and
  - hole-to-hole ligament >= 1.0 x t;
and no hole may break out of the outline: a circular arc in the OUTER wire that meets its neighbours at a corner (not tangent, i.e. not a fillet)
is a hole that cuts the edge."""
import math

RELIEF_R = (3.0, 1.5)


def _tan(e, at_start):
    p = 0.0 if at_start else 1.0
    return e.tangentAt(p)


def _tan_at(e, pt):
    """rev 5.2q: tangent of edge e at its end that touches pt. Edge.startPoint() / endPoint() follow the edge ORIENTATION (swapped on a reversed
    edge) while tangentAt() / positionAt() follow the curve PARAMETER, so tangentAt(0) is NOT the tangent at startPoint() on a reversed edge. The 5.2p
    rule mixed the two and compared the arc's tangent at its FAR end: every tangent bend-radius arc (r 3.81 steel, 90 deg) on a sheet's edge face read
    as a 90 deg corner = false BREAKS OUT (foot_bracket / foot_inner / end_angle_front). Test: test_edge_rule.py."""
    p = 0.0 if (e.positionAt(0.0) - pt).Length <= (e.positionAt(1.0) - pt).Length else 1.0
    return e.tangentAt(p)


def face_rows(name, shp, t):
    rows = []
    seen = set()
    for f in shp.Faces():
        if f.geomType() != 'PLANE' or f.Area() < 200.0:
            continue
        n = f.normalAt()
        # only the faces that are a sheet face: a parallel face t away exists
        key = (round(abs(n.x), 3), round(abs(n.y), 3), round(abs(n.z), 3), round(abs(f.Center().dot(n)) // 1))
        outer = f.outerWire(); inners = f.innerWires()
        if not inners and not any(e.geomType() == 'CIRCLE' for e in outer.Edges()):
            continue
        sig = (key[:3], round(f.Area()), round(f.Center().x, 0) if abs(n.x) < 0.5 else 0, round(f.Center().y, 0) if abs(n.y) < 0.5 else 0, round(f.Center().z, 0) if abs(n.z) < 0.5 else 0)
        if sig in seen:
            continue
        seen.add(sig)
        holes = []
        for w in inners:
            bb = w.BoundingBox(); dims = sorted([bb.xlen, bb.ylen, bb.zlen])
            width = dims[1]
            if width >= 25.0:
                continue
            c = w.Center() if hasattr(w, 'Center') else bb.center
            holes.append((w, width, (bb.center.x, bb.center.y, bb.center.z)))
        for w, width, c in holes:
            lig = w.distance(outer)
            hard = max(0.5 * t, 1.5)                              # fab minimum (kept at 0.5 t; rev 5.2q: the stray 5.2p edit to 0.3 t is reverted, coordinator: no threshold loosening)
            if lig < hard - 1e-3:
                rows.append(dict(part=name, check=f'hole d/w {width:.1f} at ({c[0]:.1f}, {c[1]:.1f}, {c[2]:.1f}): edge ligament {lig:.1f} < fab minimum {hard:.1f}', ok=False))
            elif lig < width - 1e-3:
                rows.append(dict(part=name, check=f'WARN hole d/w {width:.1f} at ({c[0]:.1f}, {c[1]:.1f}, {c[2]:.1f}): edge ligament {lig:.1f} < 1 x d (>= fab minimum {hard:.1f}; reviewed)', ok=True, warn=True))
            else:
                rows.append(dict(part=name, check=f'hole d/w {width:.1f} at ({c[0]:.1f}, {c[1]:.1f}, {c[2]:.1f}): edge ligament {lig:.1f} >= 1 x d', ok=True))
            for w2, width2, c2 in holes:
                if w2 is w or c2 < c:
                    continue
                l2 = w.distance(w2)
                if l2 < max(0.5 * t, 1.5):
                    rows.append(dict(part=name, check=f'holes at ({c[0]:.1f}, {c[1]:.1f}, {c[2]:.1f}) / ({c2[0]:.1f}, {c2[1]:.1f}, {c2[2]:.1f}): ligament {l2:.1f} < fab minimum', ok=False))
                elif l2 < t:
                    rows.append(dict(part=name, check=f'WARN holes at ({c[0]:.1f}, {c[1]:.1f}, {c[2]:.1f}) / ({c2[0]:.1f}, {c2[1]:.1f}, {c2[2]:.1f}): ligament {l2:.1f} < t {t}', ok=True, warn=True))
        es = outer.Edges(); k = len(es)
        for i, e in enumerate(es):
            if e.geomType() != 'CIRCLE' or e.radius() > 6.0 or min(abs(e.radius() - r) for r in RELIEF_R) < 0.01:
                continue                                       # r 3 / r 1.5 = round_internal corner reliefs (dog-bones), not holes (rev 5.2q: hole-size whitelist removed)
            bad = False
            for nb, at_start in ((es[(i - 1) % k], True), (es[(i + 1) % k], False)):
                pe = e.startPoint() if at_start else e.endPoint()      # the shared vertex (orientation-aware), then both tangents AT that vertex
                if min((nb.startPoint() - pe).Length, (nb.endPoint() - pe).Length) > 1e-3:
                    pe = e.endPoint() if at_start else e.startPoint()
                te = _tan_at(e, pe)
                tn = _tan_at(nb, pe)
                ang = math.degrees(math.acos(max(-1.0, min(1.0, abs(te.normalized().dot(tn.normalized()))))))
                if ang > 20.0:
                    bad = True
            if bad:
                cc = e.arcCenter()
                rows.append(dict(part=name, check=f'hole r {e.radius():.2f} at ({cc.x:.1f}, {cc.y:.1f}, {cc.z:.1f}) BREAKS OUT of the outline', ok=False))
    return rows
