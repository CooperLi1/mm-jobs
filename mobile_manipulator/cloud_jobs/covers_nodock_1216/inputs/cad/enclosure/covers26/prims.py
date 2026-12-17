"""One definition, two back ends. Every node has
  .inside(Q) : numpy point test (light; runs on the 16 GB Mac without CadQuery)
  .cq()      : CadQuery solid (build machine only)
  .bb        : bounding box (x0, x1, y0, y1, z0, z1)
Operators: a + b union, a - b cut, a & b intersect. Units mm, robot frame."""
import math, numpy as np
INF = 1e4
def _cq():
    import cadquery as cq; return cq
class N:
    def __add__(s, o): return Op('+', s, o)
    def __sub__(s, o): return Op('-', s, o)
    def __and__(s, o): return Op('&', s, o)
    def mir(s): return Mir(s)
def _cull(n, Q):
    m = _in(Q, n.bb)
    if m.all(): return n.inside(Q) if len(Q) else m
    if m.any(): m[m] = n.inside(Q[m])
    return m
class Op(N):
    def __init__(s, k, a, b):
        s.k, s.a, s.b = k, a, b; A, B = a.bb, b.bb
        s.bb = A if k == '-' else tuple((min if i % 2 == 0 else max)(A[i], B[i]) if k == '+' else (max if i % 2 == 0 else min)(A[i], B[i]) for i in range(6))
    def inside(s, Q):
        r = _cull(s.a, Q)                                  # points outside a branch's box are skipped
        if s.k == '+':
            m = ~r
            if m.any(): r[m] = _cull(s.b, Q[m])
        elif r.any():
            b = _cull(s.b, Q[r]); r[r] = b if s.k == '&' else ~b
        return r
    def cq(s):
        a, b = s.a.cq(), s.b.cq(); return a.union(b) if s.k == '+' else a.cut(b) if s.k == '-' else a.intersect(b)
class Mir(N):
    """mirror in y"""
    def __init__(s, a): s.a = a; b = a.bb; s.bb = (b[0], b[1], -b[3], -b[2], b[4], b[5])
    def inside(s, Q): return s.a.inside(Q * np.array([1.0, -1.0, 1.0]))
    def cq(s): return s.a.cq().mirror('XZ')
def _in(Q, b):
    return (Q[:, 0] >= b[0]) & (Q[:, 0] <= b[1]) & (Q[:, 1] >= b[2]) & (Q[:, 1] <= b[3]) & (Q[:, 2] >= b[4]) & (Q[:, 2] <= b[5])
class Box(N):
    def __init__(s, x0, x1, y0, y1, z0, z1):
        s.bb = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)); assert all(s.bb[i + 1] - s.bb[i] > 1e-6 for i in (0, 2, 4)), s.bb
    def inside(s, Q): return _in(Q, s.bb)
    def cq(s):
        b = s.bb; return _cq().Workplane('XY').box(b[1] - b[0], b[3] - b[2], b[5] - b[4], centered=False).translate((b[0], b[2], b[4]))
class Cyl(N):
    """axis 'x' (c = y, z) / 'y' (c = x, z) / 'z' (c = x, y), from a0 to a1, diameter d"""
    def __init__(s, ax, c, a0, a1, d):
        s.ax, s.c, s.a, s.d = ax, c, (min(a0, a1), max(a0, a1)), d; r = d / 2; u, v = (c[0] - r, c[0] + r), (c[1] - r, c[1] + r)
        s.bb = {'x': s.a + u + v, 'y': u + s.a + v, 'z': u + v + s.a}[ax]
    def inside(s, Q):
        i = 'xyz'.index(s.ax); j, k = [q for q in (0, 1, 2) if q != i]
        return (Q[:, i] >= s.a[0]) & (Q[:, i] <= s.a[1]) & ((Q[:, j] - s.c[0]) ** 2 + (Q[:, k] - s.c[1]) ** 2 <= s.d ** 2 / 4)
    def cq(s):
        cq = _cq(); V = cq.Vector; d, o = {'x': ((1, 0, 0), (s.a[0], *s.c)), 'y': ((0, 1, 0), (s.c[0], s.a[0], s.c[1])), 'z': ((0, 0, 1), (*s.c, s.a[0]))}[s.ax]
        return cq.Workplane(obj=cq.Solid.makeCylinder(s.d / 2, s.a[1] - s.a[0], V(*o), V(*d)))
class Prism(N):
    """polygon extruded along ax from a0 to a1. Plane coordinates: 'x' -> (y, z), 'y' -> (x, z), 'z' -> (x, y). r = corner radius (one value or per vertex)."""
    def __init__(s, pts, ax, a0, a1, r=0.0):
        s.p = [tuple(map(float, p)) for p in pts]; s.ax, s.a = ax, (min(a0, a1), max(a0, a1)); s.r = list(r) if isinstance(r, (list, tuple)) else [r] * len(pts)
        A = s.poly(); u, v = (A[:, 0].min(), A[:, 0].max()), (A[:, 1].min(), A[:, 1].max()); s.bb = {'x': s.a + u + v, 'y': u + s.a + v, 'z': u + v + s.a}[ax]
    def corners(s):
        """per vertex (start, mid, end) of its arc, or (p, None, p)"""
        out = []; n = len(s.p)
        for i in range(n):
            p0, p1, p2 = (np.array(s.p[j % n]) for j in (i - 1, i, i + 1)); r = s.r[i]
            if r <= 0: out.append((p1, None, p1)); continue
            u, v = (p0 - p1) / np.linalg.norm(p0 - p1), (p2 - p1) / np.linalg.norm(p2 - p1); an = math.acos(max(-1, min(1, float(u @ v)))); d = r / math.tan(an / 2)
            c = p1 + (u + v) / np.linalg.norm(u + v) * r / math.sin(an / 2); m = c + (p1 - c) / np.linalg.norm(p1 - c) * r; out.append((p1 + u * d, m, p1 + v * d, c, r))
        return out
    def poly(s, n=10):
        out = []
        for k in s.corners():
            if k[1] is None: out.append(k[0]); continue
            a, m, b, c, r = k; t0 = math.atan2(*(a - c)[::-1]); t1 = math.atan2(*(b - c)[::-1]); dt = (t1 - t0 + math.pi) % (2 * math.pi) - math.pi
            out += [c + r * np.array([math.cos(t0 + dt * i / n), math.sin(t0 + dt * i / n)]) for i in range(n + 1)]
        return np.array(out)
    def inside(s, Q):
        i = 'xyz'.index(s.ax); j, k = [q for q in (0, 1, 2) if q != i]; m = (Q[:, i] >= s.a[0]) & (Q[:, i] <= s.a[1]); x, y = Q[m, j], Q[m, k]; A = s.poly(); B = np.roll(A, -1, 0); c = np.zeros(len(x), bool)
        for (x0, y0), (x1, y1) in zip(A, B):
            if y0 == y1: continue
            h = (y0 > y) != (y1 > y); c[h] ^= x[h] < (x1 - x0) * (y[h] - y0) / (y1 - y0) + x0
        out = np.zeros(len(Q), bool); out[m] = c; return out
    def cq(s):
        cq = _cq(); V = {'x': lambda p: cq.Vector(s.a[0], *p), 'y': lambda p: cq.Vector(p[0], s.a[0], p[1]), 'z': lambda p: cq.Vector(*p, s.a[0])}[s.ax]; K = s.corners(); e = []; n = len(K)
        for i, k in enumerate(K):
            if k[1] is not None: e.append(cq.Edge.makeThreePointArc(V(k[0]), V(k[1]), V(k[2])))
            q = K[(i + 1) % n][0]
            if np.linalg.norm(np.array(k[2]) - q) > 1e-6: e.append(cq.Edge.makeLine(V(k[2]), V(q)))
        d = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[s.ax]
        return cq.Workplane(obj=cq.Solid.extrudeLinear(cq.Face.makeFromWires(cq.Wire.assembleEdges(e)), cq.Vector(*d) * (s.a[1] - s.a[0])))
def rrect(x0, x1, hy, r_rear, r_front, z0, z1):
    return Prism([(x1, -hy), (x1, hy), (x0, hy), (x0, -hy)], 'z', z0, z1, [r_front, r_front, r_rear, r_rear])
class Oct(N):
    """base octagon (inner band face a, b, diagonal) offset by off(z), piecewise linear through prof = [(off, z), ...]"""
    A, B, DG, RI = 399.5, 319.5, 423.0, 55.0
    def __init__(s, prof): s.f = [(float(o), float(z)) for o, z in prof]; m = max(o for o, _ in s.f); s.bb = (-s.A - m, s.A + m, -s.B - m, s.B + m, s.f[0][1], s.f[-1][1])
    @classmethod
    def off(c, x, y):
        """signed plan offset from the inner band face (rounded octagon)"""
        x, y = np.abs(x), np.abs(y); a, b, g = c.A - c.RI, c.B - c.RI, c.DG - c.RI; t = math.sqrt(2)
        P = [np.array([a, -1e5]), np.array([a, g * t - a]), np.array([g * t - b, b]), np.array([-1e5, b])]; d = np.full(len(x), 1e9)
        for p, q in zip(P, P[1:]):
            e = q - p; u = np.clip(((x - p[0]) * e[0] + (y - p[1]) * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(x - p[0] - u * e[0], y - p[1] - u * e[1]))
        return np.where((x <= a) & (y <= b) & ((x + y) / t <= g), -d, d) - c.RI
    def inside(s, Q):
        z = Q[:, 2]; o = np.interp(z, [f[1] for f in s.f], [f[0] for f in s.f]); return (z >= s.f[0][1]) & (z <= s.f[-1][1]) & (s.off(Q[:, 0], Q[:, 1]) <= o)
    def wire(s, o, z):
        cq = _cq(); a, b = s.A + o, s.B + o; g = (s.DG + o) * math.sqrt(2); r = s.RI + o; Pz = Prism([(a, g - a), (g - b, b), (b - g, b), (-a, g - a), (-a, a - g), (b - g, -b), (g - b, -b), (a, a - g)], 'z', z, z + 1, r); K = Pz.corners(); e = []; V = lambda p: cq.Vector(*p, z)
        for i, k in enumerate(K): e += [cq.Edge.makeThreePointArc(V(k[0]), V(k[1]), V(k[2])), cq.Edge.makeLine(V(k[2]), V(K[(i + 1) % len(K)][0]))]
        return cq.Wire.assembleEdges(e)
    def cq(s):
        cq = _cq(); w = None
        for (o0, z0), (o1, z1) in zip(s.f, s.f[1:]):
            q = cq.Workplane(obj=cq.Solid.makeLoft([s.wire(o0, z0), s.wire(o1, z1)], True)); w = q if w is None else w.union(q)
        return w
class Ext(N):
    """an existing solid from a builder fn() -> cq Workplane (build machine), or its cached mesh (P, T) for renders and bounding boxes; not point-tested"""
    light = False
    def __init__(s, fn, mesh=None, bb=None): s.fn, s.mesh = fn, mesh; s.bb = bb or tuple(float(v) for p in zip(mesh[0].min(0), mesh[0].max(0)) for v in p)
    def inside(s, Q): raise NotImplementedError('Ext solid')
    def cq(s): return s.fn()
def slot(ax, c, L, w, a0, a1):
    """vertical slot (long side along z) through ax, centre c, length L, width w, round ends"""
    u, z = c; h = L / 2 - w / 2; b = Box(a0, a1, u - w / 2, u + w / 2, z - h, z + h) if ax == 'x' else Box(u - w / 2, u + w / 2, a0, a1, z - h, z + h)
    return b + Cyl(ax, (u, z - h), a0, a1, w) + Cyl(ax, (u, z + h), a0, a1, w)
def usum(L):
    L = list(L)
    while len(L) > 1: L = [L[i] + L[i + 1] if i + 1 < len(L) else L[i] for i in range(0, len(L), 2)]
    return L[0]
class Fin(N):
    """node a with a CadQuery finish f(workplane) -> workplane (fillets, blends): the light point test and bb stay a's (finish changes the surface by its radii only)"""
    def __init__(s, a, f, b=None): s.a, s.f, s.b, s.bb = a, f, b, a.bb      # b: the node the finish starts from (holes cut after the fillets), default a
    def inside(s, Q): return s.a.inside(Q)
    def cq(s): return s.f((s.b or s.a).cq())
