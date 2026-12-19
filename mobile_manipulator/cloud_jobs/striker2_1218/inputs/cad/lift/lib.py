"""Small CadQuery helpers for the lift module: sheet-metal plates + bends, holes, slots, T-slot profiles, screws."""
import math
import sys

import cadquery as cq

import params_lift as P

if P.CQW_ROOT not in sys.path:
    sys.path.insert(0, P.CQW_ROOT)

V = cq.Vector
AX = {'X': (1, 0, 0), 'Y': (0, 1, 0), 'Z': (0, 0, 1)}


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(center, axis, d, length, both=False):
    """Cylinder starting at `center`, going `length` along `axis` (or centred on it when both=True)."""
    a = V(*AX[axis]) if isinstance(axis, str) else V(*axis).normalized()
    c = V(*center)
    if both:
        c = c - a * (length / 2)
    return cq.Solid.makeCylinder(d / 2, length, c, a)


def poly_prism(pts, plane, offset, thickness):
    """Extrude a closed polygon. plane 'XY' (pts = (x, y), offset = z0), 'XZ' (pts = (x, z), offset = y0),
    'YZ' (pts = (y, z), offset = x0). The solid spans offset .. offset + thickness along the plane normal."""
    if plane == 'XY':
        w = cq.Wire.makePolygon([V(a, b, offset) for a, b in pts], close=True); d = V(0, 0, thickness)
    elif plane == 'XZ':
        w = cq.Wire.makePolygon([V(a, offset, b) for a, b in pts], close=True); d = V(0, thickness, 0)
    else:
        w = cq.Wire.makePolygon([V(offset, a, b) for a, b in pts], close=True); d = V(thickness, 0, 0)
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), d)


def bend(origin, along, start_dir, end_dir, ri, t, length):
    """Quarter-ring bend. `origin` = one end of the bend AXIS (centre of the inside radius), `along` = bend-line
    direction, the ring sweeps from start_dir to end_dir (unit vectors, perpendicular to `along`)."""
    o, a, s, e = V(*origin), V(*along).normalized(), V(*start_dir).normalized(), V(*end_dir).normalized()
    n = s.cross(e)                       # plane normal; y-dir of the plane = n x s = e
    if n.dot(a) < 0:                     # extrude always runs along +n: start from the other end
        o = o + a * length
    pl = cq.Plane(origin=o, xDir=s, normal=n)
    ro = ri + t
    c45 = math.sqrt(0.5)
    wp = (cq.Workplane(pl).moveTo(ri, 0).lineTo(ro, 0).threePointArc((ro * c45, ro * c45), (0, ro))
          .lineTo(0, ri).threePointArc((ri * c45, ri * c45), (ri, 0)).close().extrude(length))
    return wp.val()


def fuse(*solids):
    s = solids[0]
    for o in solids[1:]:
        s = s.fuse(o)
    return s.clean()


def cut_holes(shape, holes):
    """holes: list of (center, axis, d) through-cuts (long cylinders, both directions) or
    (center, axis, d, slot_dir, slot_len) for slots."""
    tools = []
    for h in holes:
        c, ax, d = h[0], h[1], h[2]
        if len(h) == 3 or not h[4]:                     # rev 5.2q: slot length 0 / None = round hole
            tools.append(cyl(c, ax, d, 60.0, both=True))
        else:
            sd, sl = V(*(AX[h[3]] if isinstance(h[3], str) else h[3])), h[4]
            c0, c1 = V(*c) - sd * (sl / 2), V(*c) + sd * (sl / 2)
            a = V(*AX[ax])
            side = a.cross(sd).normalized()
            lo = [min(p) for p in zip(*[(q - a * 30).toTuple() for q in (c0 + side * (d / 2), c1 - side * (d / 2), c0 - side * (d / 2), c1 + side * (d / 2))],
                                      *[(q + a * 30).toTuple() for q in (c0 + side * (d / 2), c1 - side * (d / 2), c0 - side * (d / 2), c1 + side * (d / 2))])]
            hi = [max(p) for p in zip(*[(q - a * 30).toTuple() for q in (c0 + side * (d / 2), c1 - side * (d / 2), c0 - side * (d / 2), c1 + side * (d / 2))],
                                      *[(q + a * 30).toTuple() for q in (c0 + side * (d / 2), c1 - side * (d / 2), c0 - side * (d / 2), c1 + side * (d / 2))])]
            tools.append(box(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]).fuse(cyl(c0.toTuple(), ax, d, 60.0, both=True))
                         .fuse(cyl(c1.toTuple(), ax, d, 60.0, both=True)))          # axis-aligned slots only; fused so the tools never overlap
    if not tools:
        return shape
    return shape.cut(*tools).clean()


def bend_allowance(t, steel=False):
    s = (P.SHEET_ST if steel else P.SHEET)[t]
    return math.pi / 2 * (s['ri'] + s['k'] * t)


# ------------------------------------------------------------------ T-slot extrusion (40 series, slot 8)
def _slot_pts():
    """Half T-slot outline in (u = across the slot, d = depth from the face), opening at d = 0."""
    o, lip, cw, dep = P.SLOT_OPEN / 2, P.SLOT_LIP, P.SLOT_CAV_W / 2, P.SLOT_DEPTH
    # rev 5.2t: 80/20 catalog p.157 40-series slot (P.SLOT_SRC): 45 deg taper depth = SLOT_TAPER_C - |u|, floor corner fillet as an inscribed chord
    d_taper = P.SLOT_TAPER_C - cw
    (c1u, c1d), (c2u, c2d) = P.SLOT_FLOOR_CHORD
    return [(o, -0.01), (o, lip), (cw, lip), (cw, d_taper), (c1u, c1d), (c2u, c2d), (-c2u, c2d), (-c1u, c1d), (-cw, d_taper), (-cw, lip), (-o, lip), (-o, -0.01)]


def tslot_profile_face(nx, ny):
    """2D face of an (nx*40) x (ny*40) profile centred on the origin: T-slot per 40 mm module on every outer face,
    core hole per module, 2 mm corner chamfer-free square corners (first pass)."""
    W, H = nx * P.P40, ny * P.P40
    f = cq.Workplane('XY').rect(W, H)
    solid = f.extrude(1.0)
    cuts = []
    sp = _slot_pts()
    for i in range(nx):                   # slots on the +-Y faces
        cx = -W / 2 + P.P40 / 2 + i * P.P40
        for sgn in (1, -1):
            pts = [(cx + u, sgn * (H / 2 - d)) for u, d in sp]
            cuts.append(cq.Workplane('XY').polyline(pts).close().extrude(1.0).val())
    for j in range(ny):                   # slots on the +-X faces
        cy = -H / 2 + P.P40 / 2 + j * P.P40
        for sgn in (1, -1):
            pts = [(sgn * (W / 2 - d), cy + u) for u, d in sp]
            cuts.append(cq.Workplane('XY').polyline(pts).close().extrude(1.0).val())
    for i in range(nx):
        for j in range(ny):
            cuts.append(cq.Workplane('XY').center(-W / 2 + P.P40 / 2 + i * P.P40, -H / 2 + P.P40 / 2 + j * P.P40).circle(P.EXT_CORE_D / 2).extrude(1.0).val())
    s = solid.val().cut(cq.Compound.makeCompound(cuts))
    return [f for f in s.Faces() if f.geomType() == 'PLANE' and abs(f.Center().z) < 1e-6][0]


def extrusion(nx, ny, length, axis='Z'):
    """Profile centred on the axis line through the origin, starting at 0, running `length` along +axis.
    axis 'Z': profile x-size = nx*40 (world X), y-size = ny*40 (world Y).  axis 'Y': profile lies in XZ."""
    f = tslot_profile_face(nx, ny)
    s = cq.Solid.extrudeLinear(f, V(0, 0, length))
    if axis == 'Y':                       # local Z -> world Y, local X -> world X, local Y -> world -Z
        s = s.rotate(V(0, 0, 0), V(1, 0, 0), -90)
    return s


# ------------------------------------------------------------------ fasteners
def screw(spec, pos, out_dir):
    """spec = P.HW key. pos = centre of the head's seating plane, out_dir = direction the head points (driver side).
    Returns (head solid, shank solid)."""
    name, m, L = P.HW[spec]
    kind = name.split()[-1]
    hd, hh, _ = P.HEAD[(kind, m)]
    o = V(*(AX[out_dir] if isinstance(out_dir, str) else out_dir)).normalized()
    p = V(*pos)
    head = cq.Solid.makeCylinder(hd / 2, hh, p, o)
    shank = cq.Solid.makeCylinder(m / 2, L, p, o * -1)
    return head, shank


def tnut(pos, depth_dir, slot_dir, dims=None):
    """Roll-in T-nut envelope. pos = point on the extrusion face at the slot centre, depth_dir = into the profile,
    slot_dir = along the slot."""
    d = V(*(AX[depth_dir] if isinstance(depth_dir, str) else depth_dir)).normalized()
    s = V(*AX[slot_dir]).normalized()
    w = d.cross(s)
    p = V(*pos) + d * P.SLOT_LIP
    dm = dims or P.TNUT; l, wd, t = dm['l'], dm['w'], dm['t']
    c = [p + s * (sa * l / 2) + w * (sb * wd / 2) for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(cq.Wire.makePolygon(c, close=True)), d * t)


def comp(shapes):
    return cq.Compound.makeCompound(list(shapes))


def move(shape, dx=0.0, dy=0.0, dz=0.0):
    return shape.translate(V(dx, dy, dz))


# ------------------------------------------------------------------ rev 5: internal-corner rule (user): every concave corner of a plate part gets a radius
def concave_sheet_edges(solid, t, tol=0.02):
    """Sharp CONCAVE edges that run through the sheet thickness (straight, length t, between two planar faces): the internal corners a laser / mill
    cannot leave square. Returns a list of cq.Edge."""
    from OCP.TopTools import TopTools_IndexedDataMapOfShapeListOfShape
    from OCP.TopExp import TopExp
    from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE
    m = TopTools_IndexedDataMapOfShapeListOfShape()
    TopExp.MapShapesAndAncestors_s(solid.wrapped, TopAbs_EDGE, TopAbs_FACE, m)
    out = []
    for i in range(1, m.Extent() + 1):
        e = cq.Edge(m.FindKey(i))
        if e.geomType() != 'LINE' or abs(e.Length() - t) > tol:
            continue
        fs = [cq.Face(f) for f in m.FindFromIndex(i)]
        if len(fs) != 2 or any(f.geomType() != 'PLANE' for f in fs):
            continue
        p = e.positionAt(0.5)
        n1, n2 = fs[0].normalAt(p), fs[1].normalAt(p)
        if abs(n1.dot(n2)) > 0.985:
            continue
        q = p + (n1 - n2).normalized() * 0.05          # concave: material fills 3 quadrants round the edge, so this point is inside
        if solid.isInside(q, 1e-4):
            out.append(e)
    return out


def round_internal(solid, t, r=None, rmin=None):
    """Fillet every sharp concave through-thickness edge with r (falling back to rmin edge by edge). Returns (solid, report)."""
    r = P.INT_R if r is None else r; rmin = P.INT_R_MIN if rmin is None else rmin
    rep = dict(n=0, r=0, rmin=0, failed=0)
    edges = concave_sheet_edges(solid, t); rep['n'] = len(edges)
    if not edges:
        return solid, rep
    try:
        s2 = solid.fillet(r, edges)
        if s2.isValid() and abs(s2.Volume() - solid.Volume()) < 0.02 * solid.Volume():
            rep['r'] = len(edges); return s2, rep
    except Exception:
        pass
    for rr, key in ((r, 'r'), (rmin, 'rmin')):
        for _ in range(len(edges) + 2):
            es = concave_sheet_edges(solid, t)
            done = False
            for e in es:
                try:
                    s2 = solid.fillet(rr, [e])
                    if s2.isValid() and len(concave_sheet_edges(s2, t)) < len(es):
                        solid = s2; rep[key] += 1; done = True; break
                except Exception:
                    continue
            if not done:
                break
    rep['failed'] = len(concave_sheet_edges(solid, t))
    return solid, rep


def cable(points, d):
    """Round cable along a smooth spline through `points` (list of xyz)."""
    pts = [V(*p) for p in points]
    path = cq.Wire.assembleEdges([cq.Edge.makeSpline(pts)])
    tan = path.tangentAt(0.0)
    prof = cq.Wire.makeCircle(d / 2, pts[0], tan)
    return cq.Solid.sweep(prof, [], path)
