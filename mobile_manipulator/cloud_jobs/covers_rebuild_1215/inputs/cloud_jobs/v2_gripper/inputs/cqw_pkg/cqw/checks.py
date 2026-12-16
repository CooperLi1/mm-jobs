"""Fast local checks (all mm): props, interference/clearance, printability, fillet radius search, section properties.

    props(shape, density=1.27)                   volume/area/mass(g)/bbox/centre of mass/valid
    interference(a, b)                           {'volume': common mm3, 'distance': min gap mm, 'state': clear|contact|INTERFERES}
    clearances({'a': s1, 'b': s2, ...})          all pairs, worst first
    printability(shape, up='+Z')                 overhangs > 45 deg, bridges, bed contact, min wall by ray sampling
    fillet_max(R, 'Rim')                         bisect the largest radius OCC accepts for that rule (per rule / per edge)
    section(shape, origin, normal)               area, centroid, I about in-plane centroidal axes, extreme fibres
"""
import math, time
import numpy as np
import cadquery as cq
from .sel import vec

def bbox(s):
    b = s.BoundingBox(); return {'min': (round(b.xmin, 3), round(b.ymin, 3), round(b.zmin, 3)), 'max': (round(b.xmax, 3), round(b.ymax, 3), round(b.zmax, 3)),
                                 'size': (round(b.xlen, 3), round(b.ylen, 3), round(b.zlen, 3))}

def props(s, density=1.27):
    """density g/cm3 (PETG 1.27, PLA 1.24, Al 2.70, steel 7.85)."""
    v = s.Volume(); c = cq.Shape.centerOfMass(s)
    return {'volume': round(v, 3), 'area': round(s.Area(), 3), 'mass_g': round(v * density / 1000, 3), 'bbox': bbox(s),
            'com': tuple(round(x, 3) for x in c.toTuple()), 'valid': s.isValid(), 'solids': len(s.Solids())}

def interference(a, b, contact_tol=1e-3):
    t = time.perf_counter()
    try: vol = a.intersect(b).Volume()
    except Exception as ex:
        return {'volume': None, 'distance': None, 'state': 'ERROR', 'error': f'{type(ex).__name__}: {ex}', 'ms': round((time.perf_counter() - t) * 1000, 1)}
    d = 0.0 if vol > 1e-6 else a.distance(b)
    st = 'INTERFERES' if vol > 1e-6 else 'contact' if d < contact_tol else 'clear'
    return {'volume': round(vol, 4), 'distance': round(d, 4), 'state': st, 'ms': round((time.perf_counter() - t) * 1000, 1)}

def clearances(parts, min_gap=0.0):
    """parts: name -> shape. Returns pairs sorted worst first; 'ok' False when interfering or gap < min_gap."""
    names = list(parts); out = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            r = interference(parts[names[i]], parts[names[j]]); r['pair'] = (names[i], names[j])
            r['ok'] = r['state'] in ('clear', 'contact') and (r['distance'] >= min_gap)
            out.append(r)
    return sorted(out, key=lambda r: (-(r['volume'] if r['volume'] is not None else 1e18), r['distance'] if r['distance'] is not None else -1))

# ---------------------------------------------------------------- printability
def _rot_to_z(up):
    """Rotation (axis, angle deg) taking part direction `up` to +Z."""
    u = np.array(vec(up)); z = np.array([0, 0, 1.0]); c = float(u @ z)
    if c > 1 - 1e-12: return None
    if c < -1 + 1e-12: return ((1, 0, 0), 180.0)
    ax = np.cross(u, z); return (tuple(ax / np.linalg.norm(ax)), math.degrees(math.acos(c)))

def oriented(s, up='+Z'):
    """Copy of s rotated so `up` (part frame) points to +Z, resting on z = 0."""
    r = _rot_to_z(up)
    if r: s = s.rotate((0, 0, 0), r[0], r[1])
    from OCP.Bnd import Bnd_Box; from OCP.BRepBndLib import BRepBndLib
    b = Bnd_Box(); BRepBndLib.AddOptimal_s(s.wrapped, b, False, False)      # tight box: the default one can sit 0.1 mm low on
    return s.translate((0, 0, -b.Get()[2]))                                   # curved faces, which hid the whole bed (2026-11-07)

def face_meshes(s, tol=0.05, ang=0.3):
    """[(face, P (n,3), T (m,3))] from ONE BRepMesh pass over the whole shape (5-10x faster than per-face tessellate).
    Faces that produced no triangulation are skipped, so use the face object, never a running index, to identify them."""
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.BRep import BRep_Tool
    from OCP.TopLoc import TopLoc_Location
    from OCP.TopAbs import TopAbs_REVERSED
    BRepMesh_IncrementalMesh(s.wrapped, tol, False, ang, True); out = []
    for f in s.Faces():
        loc = TopLoc_Location(); tri = BRep_Tool.Triangulation_s(f.wrapped, loc)
        if tri is None: continue
        tr = loc.Transformation()
        P = np.array([(lambda p: (p.X(), p.Y(), p.Z()))(tri.Node(i + 1).Transformed(tr)) for i in range(tri.NbNodes())])
        T = np.array([tri.Triangle(i + 1).Get() for i in range(tri.NbTriangles())]) - 1
        if f.wrapped.Orientation() == TopAbs_REVERSED: T = T[:, [0, 2, 1]]
        out.append((f, P, T))
    return out

def mesh(s, tol=0.05, ang=0.3):
    """Per-face triangle soup: V (n,3,3), face index per triangle."""
    tris, fidx = [], []
    for i, (f, P, T) in enumerate(face_meshes(s, tol, ang)):
        tris.append(P[T]); fidx += [i] * len(T)
    return np.concatenate(tris), np.array(fidx)

def _ray_min(O, D, V0, E1, E2, N, mask_dot=0.3, chunk=48):
    """For each ray (O + tD), nearest t > 0 hitting a triangle facing away from the ray start (N.D > mask_dot, i.e. the
    exit face is within ~72 deg of the ray). The mask keeps the ray from hitting the adjacent face of a chamfered corner."""
    out = np.full(len(O), np.inf)
    for k in range(0, len(O), chunk):
        o, d = O[k:k + chunk, None, :], D[k:k + chunk, None, :]
        dd = D[k:k + chunk]; fac = (dd @ N.T) > mask_dot                     # only triangles facing away from the ray start
        p = np.cross(d, E2[None]); det = np.einsum('ijk,ijk->ij', np.broadcast_to(E1[None], p.shape), p)
        ok = fac & (np.abs(det) > 1e-12); inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
        tv = o - V0[None]; u = np.einsum('ijk,ijk->ij', tv, p) * inv
        q = np.cross(tv, E1[None]); v = np.einsum('ijk,ijk->ij', np.broadcast_to(d, q.shape), q) * inv
        t = np.einsum('ijk,ijk->ij', np.broadcast_to(E2[None], q.shape), q) * inv
        hit = ok & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) & (t > 1e-4)
        out[k:k + chunk] = np.where(hit, t, np.inf).min(1)
    return out

def printability(s, up='+Z', max_overhang=45.0, min_wall=1.2, bridge_max=10.0, samples=800, small_hole=8.0, seed=0):
    """Report for printing with part direction `up` pointing up (bed at the lowest point).
    overhangs: downward faces steeper than max_overhang from vertical (bed-touching triangles excluded);
    bridges: near-horizontal downward faces above the bed with their span; walls: thickness by inward ray casting."""
    t0 = time.perf_counter(); so = oriented(s, up); T, fi = mesh(so)
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; cr = np.cross(e1, e2); A = np.linalg.norm(cr, axis=1) / 2
    N = cr / (2 * A[:, None] + 1e-15); nz = N[:, 2]; zmin = T[:, :, 2].min(1); zmax = T[:, :, 2].max(1)
    on_bed = (zmax < 1e-3)
    bed = (-nz > 0.999) & on_bed
    over = (-nz > math.cos(math.radians(max_overhang))) & ~on_bed
    faces = [f for f, _, _ in face_meshes(so)]; rep_over, rep_bridge = [], []
    for f in np.unique(fi[over]):
        m = over & (fi == f); a = A[m].sum()
        if a < 0.05: continue
        P = T[m].reshape(-1, 3); lo, hi = P.min(0), P.max(0); span = float(min(hi[0] - lo[0], hi[1] - lo[1]))
        g = faces[f].geomType(); flat = bool((-nz[m] > 0.996).all())
        item = {'face': int(f), 'type': g, 'area': round(float(a), 2), 'z': (round(float(lo[2]), 2), round(float(hi[2]), 2)),
                'xy_min': tuple(np.round(lo[:2], 1)), 'xy_max': tuple(np.round(hi[:2], 1)), 'span': round(span, 2)}
        if g == 'CYLINDER' and span <= small_hole: item['note'] = 'small horizontal hole/arc: usually prints'
        (rep_bridge if flat else rep_over).append(item)
    for b in rep_bridge: b['needs_support'] = b['span'] > bridge_max
    # walls: area-weighted random points on the surface (triangles with replacement, random barycentric coords), ray inward
    rng = np.random.default_rng(seed); p = A / A.sum(); k = min(max(samples, len(A)), 2000)       # ray cost is k x triangles
    idx = rng.choice(len(A), size=k, replace=True, p=p)
    r1, r2 = rng.random(k), rng.random(k); sw = r1 > r2; r1[sw], r2[sw] = r2[sw], r1[sw]       # uniform barycentric
    tri = T[idx]; C = tri[:, 0] * (1 - r2)[:, None] + tri[:, 1] * (r1)[:, None] + tri[:, 2] * (r2 - r1)[:, None]
    if len(A) <= samples: C = np.concatenate([C, T.mean(1)]); idx = np.concatenate([idx, np.arange(len(A))])
    D = -N[idx]
    th = _ray_min(C + D * 1e-4, D, T[:, 0], e1, e2, N)
    fin = np.isfinite(th); thin = fin & (th < min_wall)
    thin_pts = sorted(((round(float(th[i]), 3), tuple(np.round(C[i], 1))) for i in np.where(thin)[0]))[:10]
    bb = so.BoundingBox()
    out = {'up': up, 'height': round(bb.zlen, 2), 'footprint': (round(bb.xlen, 2), round(bb.ylen, 2)),
           'bed_contact_area': round(float(A[bed].sum()), 1),
           'overhang_area': round(sum(o['area'] for o in rep_over), 1), 'overhangs': sorted(rep_over, key=lambda o: -o['area']),
           'bridges': sorted(rep_bridge, key=lambda o: -o['span']),
           'min_wall': round(float(th[fin].min()), 3) if fin.any() else None,
           'wall_p5': round(float(np.percentile(th[fin], 5)), 3) if fin.any() else None,
           'thin_fraction': round(float(thin.sum() / max(fin.sum(), 1)), 4), 'thin_samples': thin_pts, 'min_wall_req': min_wall,
           'triangles': int(len(T)), 'ms': round((time.perf_counter() - t0) * 1000, 1)}
    out['support_needed'] = bool(any(b['needs_support'] for b in rep_bridge) or any('note' not in o for o in rep_over))
    return out

def best_orientation(s, candidates=('+Z', '-Z', '+X', '-X', '+Y', '-Y'), **kw):
    """Rank orientations: least unsupported overhang area, then largest bed contact."""
    rs = [printability(s, up=u, samples=300, **kw) for u in candidates]
    unsup = lambda r: sum(o['area'] for o in r['overhangs'] if 'note' not in o) + sum(b['area'] for b in r['bridges'] if b['needs_support'])
    return sorted(({'up': r['up'], 'unsupported_area': round(unsup(r), 1), 'bed_contact_area': r['bed_contact_area'],
                    'height': r['height'], 'min_wall': r['min_wall']} for r in rs), key=lambda r: (r['unsupported_area'], -r['bed_contact_area']))

# ---------------------------------------------------------------- fillet / chamfer radius search
def _bisect_blend(body, edges, kind, lo=0.1, hi=20.0, tol=0.05, counter=None):
    """Largest r in [lo, hi] (tol) for which OCC's fillet/chamfer of `edges` on `body` is valid; 0.0 if even lo fails; hi if hi works."""
    vol = body.Volume()
    def ok(r):
        if counter is not None: counter[0] += 1
        try:
            x = body.fillet(r, edges) if kind == 'fillet' else body.chamfer(r, None, edges)
            return x.isValid() and abs(x.Volume() - vol) > 0
        except Exception: return False
    if not ok(lo): return 0.0
    if ok(hi): return hi
    a, z = lo, hi
    while z - a > tol:
        m = (a + z) / 2
        if ok(m): a = m
        else: z = m
    return round(a, 3)

def fillet_max(R, step, lo=0.1, hi=20.0, tol=0.05, per_edge=False, overrides=None):
    """Largest radius (or chamfer width) OCC accepts for one recipe blend step, by bisection on the pre-step solid.
    OCC != Parasolid: treat as a screen (Onshape usually accepts at least this). Returns dict with timings."""
    from .build import Build, Ctx, BuildError
    t0 = time.perf_counter(); st = next((s for s in R.steps if s.name == step), None)
    if st is None: raise BuildError(step, f'no step named {step!r} (blend steps: {[s.name for s in R.steps if s.kind in ("fillet", "chamfer")]})')
    if st.kind not in ('fillet', 'chamfer'): raise BuildError(step, f'{step!r} is a {st.kind}, not a fillet/chamfer')
    b = Build(R, overrides).run(until=step); bn, body = b.cur(st.kw['body'])
    edges = st.kw['sel'].cq(Ctx(b, body, bstep=st.kw['body'])); kind = st.kind; n = [0]
    if not edges: raise BuildError(step, 'the rule selects 0 edges')
    search = lambda es: _bisect_blend(body, es, kind, lo, hi, tol, n)
    cur = b.e(st.kw['r' if kind == 'fillet' else 'w'])
    out = {'step': step, 'edges': len(edges), 'current': cur, 'max': search(edges)}
    out['current_ok'] = cur <= out['max']
    if out['max'] >= hi: out['note'] = f'accepted the upper bound {hi}: the real limit is higher (pass hi=)'
    if per_edge:
        out['per_edge'] = [{'edge': i, 'type': e.geomType(), 'mid': tuple(round(c, 1) for c in e.positionAt(0.5).toTuple()),
                            'max': search([e])} for i, e in enumerate(edges)]
    out['trials'], out['ms'] = n[0], round((time.perf_counter() - t0) * 1000, 1)
    return out

# ---------------------------------------------------------------- section properties
def section(s, origin, normal, u=None):
    """Planar section of s through origin with normal. In-plane axes: u (default = world X or Y projected), v = n x u.
    Iu = integral v^2 dA (bending about u), Iv, Iuv about the centroid; c_v/c_u = extreme fibre distances;
    Zu = Iu / c_v. Units mm, mm^2, mm^4."""
    from OCP.GProp import GProp_GProps
    from OCP.BRepGProp import BRepGProp
    n = np.array(vec(normal)); O = np.array(origin, float)
    if u is None:
        u = np.array([1.0, 0, 0]) if abs(n[0]) < 0.9 else np.array([0, 1.0, 0])
    u = np.array(vec(u)) if isinstance(u, str) else np.array(u, float); u = u - (u @ n) * n; u /= np.linalg.norm(u); v = np.cross(n, u)
    L = 4 * s.BoundingBox().DiagonalLength + 4 * np.linalg.norm(O)
    pf = cq.Face.makePlane(L, L, cq.Vector(*O), cq.Vector(*n))
    sec = s.intersect(pf); fs = sec.Faces()
    if not fs: return {'area': 0.0, 'faces': 0}
    g = GProp_GProps(); BRepGProp.SurfaceProperties_s(sec.wrapped, g)
    A = g.Mass(); c = g.CentreOfMass(); C = np.array([c.X(), c.Y(), c.Z()]); M = g.MatrixOfInertia()
    Mm = np.array([[M.Value(i, j) for j in (1, 2, 3)] for i in (1, 2, 3)])
    S = 0.5 * np.trace(Mm) * np.eye(3) - Mm                      # integral r r^T dA about the centroid
    Iu, Iv, Iuv = float(v @ S @ v), float(u @ S @ u), float(u @ S @ v)
    avg, rad = (Iu + Iv) / 2, math.hypot((Iu - Iv) / 2, Iuv)
    P = np.concatenate([np.array([x.toTuple() for x in f.tessellate(0.01)[0]]) for f in fs]) - C
    pu, pv = P @ u, P @ v
    return {'area': round(A, 4), 'faces': len(fs), 'centroid': tuple(np.round(C, 4)), 'u': tuple(np.round(u, 6)), 'v': tuple(np.round(v, 6)),
            'Iu': round(Iu, 3), 'Iv': round(Iv, 3), 'Iuv': round(Iuv, 3), 'I1': round(avg + rad, 3), 'I2': round(avg - rad, 3),
            'theta_deg': round(0.5 * math.degrees(math.atan2(-2 * Iuv, Iu - Iv)), 3), 'J_polar': round(Iu + Iv, 3),
            'c_v': round(float(np.abs(pv).max()), 4), 'c_u': round(float(np.abs(pu).max()), 4),
            'Zu': round(Iu / max(np.abs(pv).max(), 1e-9), 3), 'Zv': round(Iv / max(np.abs(pu).max(), 1e-9), 3)}


def hole_report(s, r_max=12.0, probe=0.25, end_mm=1.0):
    """Every cylindrical HOLE (concave cylinder face, radius <= r_max): is it THROUGH?  A thin probe cylinder (probe x r) on the
    hole axis is intersected with the solid over end_mm beyond EACH end of the bore face: material there means that end is closed
    (blind).  Returns [{'center', 'axis', 'r', 'through', 'closed_mm' (per end), 'length'}], one per axis.  Concave fillet faces
    also appear (they are 'through'); judge blind ones against the part's stated intent.
    Added 2026-11-09 after the mixer link pin bores were blind in CQ and Onshape (volume parity cannot see that)."""
    import cadquery as cq
    sol = s if hasattr(s, 'wrapped') else s.val()
    bb = sol.BoundingBox(); diag = (bb.xlen ** 2 + bb.ylen ** 2 + bb.zlen ** 2) ** 0.5 + 2
    seen, out = [], []
    for f in sol.Faces():
        if f.geomType() != 'CYLINDER': continue
        from OCP.BRepAdaptor import BRepAdaptor_Surface
        cy = BRepAdaptor_Surface(f.wrapped).Cylinder(); r = cy.Radius()
        if r > r_max: continue
        ax = cy.Axis(); o = ax.Location(); d = ax.Direction()
        O = cq.Vector(o.X(), o.Y(), o.Z()); D = cq.Vector(d.X(), d.Y(), d.Z())
        c = f.Center()
        try: n = f.normalAt(c)
        except Exception:
            u0, u1, v0, v1 = f._uvBounds(); n = f.normalAt((u0 + u1) / 2, (v0 + v1) / 2)[0] if False else f.normalAt(f.positionAt((u0 + u1) / 2, (v0 + v1) / 2)) if False else None
        if n is None:
            from OCP.BRepAdaptor import BRepAdaptor_Surface as _S
            from OCP.gp import gp_Pnt, gp_Vec
            u0, u1, v0, v1 = f._uvBounds(); sa = _S(f.wrapped); p_, du, dv = gp_Pnt(), gp_Vec(), gp_Vec(); sa.D1((u0 + u1) / 2, (v0 + v1) / 2, p_, du, dv)
            nn = du.Crossed(dv); nn = nn.Reversed() if f.wrapped.Orientation().name == 'TopAbs_REVERSED' else nn
            c = cq.Vector(p_.X(), p_.Y(), p_.Z()); n = cq.Vector(nn.X(), nn.Y(), nn.Z())
        foot = O + D * (c - O).dot(D)
        if (foot - c).dot(n) <= 0: continue                     # convex (a boss), not a hole
        key = (round(foot.x, 2), round(foot.y, 2), round(foot.z, 2))
        if any(abs(abs(D.dot(sd)) - 1) < 1e-6 and ((cq.Vector(*key) - sp) - D * (cq.Vector(*key) - sp).dot(D)).Length < 0.05 for sp, sd in seen): continue
        seen.append((cq.Vector(*key), D))
        ts = [(cq.Vector(*v.toTuple()) - foot).dot(D) for v in f.Vertices()] or [0.0]
        t0, t1 = min(ts), max(ts); ends = []
        for ta, tb in ((t0 - end_mm, t0), (t1, t1 + end_mm)):          # material just beyond each end of the bore, on its axis
            pr = cq.Solid.makeCylinder(probe * r, tb - ta, foot + D * ta, D)
            ends.append(pr.intersect(sol).Volume() / (3.141592653589793 * (probe * r) ** 2))
        out.append({'center': key, 'axis': (round(D.x, 3), round(D.y, 3), round(D.z, 3)), 'r': round(r, 3), 'through': max(ends) < 0.01,
                    'closed_mm': [round(e, 2) for e in ends], 'length': round(t1 - t0, 2)})
    return out
