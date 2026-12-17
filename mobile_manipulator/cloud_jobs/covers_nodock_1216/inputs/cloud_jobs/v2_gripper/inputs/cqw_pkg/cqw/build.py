"""CadQuery backend: Recipe -> OCC bodies in milliseconds, with per-step timing and selected-edge counts.

    b = Build(R, {'cupX': '70 mm'}).run()          # or .run(until='Rim') for the state before a step
    b.shape, b.bodies, b.log, b.counts            # counts: step name -> selected entity count

Builds are cached on disk (cqw.cache): a recipe whose first k steps were built before resumes from that checkpoint,
so changing the last fillet costs one fillet, and `cqw render` after `cqw check` costs nothing. CQW_NO_CACHE=1 disables.
"""
import math, time
import cadquery as cq
from OCP.BRep import BRep_Tool
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE
from OCP.gp import gp_Pnt
from cadquery.occ_impl.shapes import BoundBox
from .expr import ev
from .recipe import Step, Sketch

BUILD_VERSION = 3                                   # bump when build semantics change (invalidates the disk cache)
PLANES = {'Top': ((0, 0, 1), (1, 0, 0)), 'Front': ((0, -1, 0), (1, 0, 0)), 'Right': ((1, 0, 0), (0, 1, 0))}
TIP_ANGLE = 118.0                                   # Onshape Hole default drill tip for blind holes

def _robust(fn):
    """Edge.positionAt/tangentAt in 'length' mode invert arc length with GCPnts_AbscissaPoint, which raises
    Standard_Failure on some blend-boundary BSplines; fall back to parameter mode (same end points, close enough
    for history probes and sampling)."""
    def g(self, d=0.5, mode='length', *a, **k):
        try: return fn(self, d, mode, *a, **k)
        except Exception:
            if mode != 'length': raise
            return fn(self, d, 'parameter', *a, **k)
    g._cqw_robust = True
    return g
for _n in ('positionAt', 'tangentAt'):
    if not getattr(getattr(cq.Edge, _n), '_cqw_robust', False): setattr(cq.Edge, _n, _robust(getattr(cq.Edge, _n)))

class BuildError(RuntimeError):
    def __init__(self, step, msg): super().__init__(f'[{step}] {msg}'); self.step = step

def _bbox(shape, cache, optimal=False):
    k = (shape.hashCode(), optimal)
    if k not in cache: cache[k] = BoundBox._fromTopoDS(shape.wrapped, tol=None, optimal=optimal)
    return cache[k]

class Ctx:
    """Geometry context for evaluating a selector on one body (the body that owns `bstep`)."""
    def __init__(self, B, solid, tol=1e-3, bstep=None):
        self.B, self.solid, self.tol, self.ftol, self.bstep = B, solid, tol, 2e-3, bstep
        self.V, self.vertex = cq.Vector, lambda p: cq.Vertex.makeVertex(*p)
        self._emap = {}                                                     # edge -> adjacent faces (TopExp_Explorer: 1 ms; iterating OCP lists costs 600 ms)
        for f in solid.Faces():
            ex = TopExp_Explorer(f.wrapped, TopAbs_EDGE)
            while ex.More():
                self._emap.setdefault(cq.Edge(ex.Current()), []).append(f); ex.Next()
        self._edges = self._faces = None; self._bb = B._bb; self._smp = B._smp; self._on = B._on; self._ext = {}
    def faces_of(self, e): return self._emap.get(e, [])
    def edges(self):
        if self._edges is None:
            def seam(e): return any(BRep_Tool.IsClosed_s(e.wrapped, f.wrapped) for f in self.faces_of(e))
            self._edges = [e for e in self._emap if not seam(e)]
        return self._edges
    def faces(self):
        if self._faces is None: self._faces = self.solid.Faces()
        return self._faces
    def tool(self, st):
        """Boundary (faces) of a step's tool body: 'on' must mean on its surface, not inside its volume."""
        if st.name not in self.B.tools: raise BuildError(st.name, f'created()/noncap() is not available for a {st.kind} step (only extrude/revolve/hole/pattern/mirror/fillet/chamfer)')
        return self.B.shell(st.name)
    def cap(self, st, which):
        c = self.B.caps.get(st.name)
        if c is None: raise BuildError(st.name, f'cap() needs an extrude or a partial revolve, not a {st.kind}' + (' (full revolve has no caps)' if st.kind == 'revolve' else ''))
        return c[which]
    def samples(self, x):
        k = x.hashCode()
        if k not in self._smp:
            if isinstance(x, cq.Edge):
                try: self._smp[k] = [x.positionAt(t) for t in (0.0, 0.1, 0.5, 0.9, 1.0)]
                except Exception:                                       # arc-length inversion can fail on some blend boundary curves
                    self._smp[k] = [x.positionAt(t, mode='parameter') for t in (0.0, 0.1, 0.5, 0.9, 1.0)]
            else: self._smp[k] = face_points(x)
        return self._smp[k]
    def extent(self, x, d):
        """Farthest reach of x along unit direction d: exact for lines and full circles, sampled + refined for other
        curves (OCC bounding boxes carry a tolerance gap and cannot resolve ties)."""
        k = (x.hashCode(), d)
        if k in self._ext: return self._ext[k]
        dv = self.V(*d)
        if isinstance(x, cq.Edge):
            g = x.geomType()
            if g == 'LINE': r = max(x.startPoint().dot(dv), x.endPoint().dot(dv))
            elif g == 'CIRCLE' and x.IsClosed():
                n = x.normal() if hasattr(x, 'normal') else None
                c = x.Center() if g == 'CIRCLE' else None
                from OCP.BRepAdaptor import BRepAdaptor_Curve
                ci = BRepAdaptor_Curve(x.wrapped).Circle(); ax = ci.Axis().Direction(); loc = ci.Location()
                nv = self.V(ax.X(), ax.Y(), ax.Z()); cv = self.V(loc.X(), loc.Y(), loc.Z())
                perp = dv - nv * dv.dot(nv); r = cv.dot(dv) + ci.Radius() * perp.Length
            else:
                f = lambda t: x.positionAt(t).dot(dv)
                ts = [i / 64 for i in range(65)]; vs = [f(t) for t in ts]; i = max(range(65), key=lambda j: vs[j])
                a, b = ts[max(i - 1, 0)], ts[min(i + 1, 64)]
                for _ in range(40):
                    m1, m2 = a + (b - a) / 3, b - (b - a) / 3
                    if f(m1) < f(m2): a = m1
                    else: b = m2
                r = max(vs[i], f((a + b) / 2))
        else: r = max(p.dot(dv) for p in self.samples(x))
        self._ext[k] = r; return r
    def on(self, x, shape, key=None):
        """x (edge/face) lies on shape (within tol): cheap bbox reject, then exact distance at sample points."""
        ck = (x.hashCode(), key if key is not None else shape.hashCode())
        if ck in self._on: return self._on[ck]
        tol = self.tol if isinstance(x, cq.Edge) else self.ftol
        bb, sb = _bbox(x, self._bb), _bbox(shape, self._bb)
        if bb.xmin > sb.xmax + tol or bb.xmax < sb.xmin - tol or bb.ymin > sb.ymax + tol or bb.ymax < sb.ymin - tol \
           or bb.zmin > sb.zmax + tol or bb.zmax < sb.zmin - tol: r = False
        else: r = all(shape.distance(self.vertex(p.toTuple())) < tol for p in self.samples(x))
        self._on[ck] = r; return r
    def _eligible(self, st):
        """Tool steps whose faces count as 'native' for history rules on st: same declared body, not later than st."""
        body = st.kw.get('body')
        return [s for s in self.B.R.steps if s.name in self.B.tools and s.idx <= st.idx and s.kw.get('body') is body]
    def native(self, e, st):
        """History emulation for qCreatedBy/qCapEntity edges: every face adjacent to e must, NEXT TO e, lie on the tool
        surface of `st` or of an EARLIER step of the same body. Faces made by later features (hole bores, fillet/chamfer
        faces, later cuts, boolean intersections) belong to that later feature in Onshape, so their edges are excluded.
        A face merged from several flush features (plate + flush boss, half + mirror) is probed beside the edge, so the
        part of it that came from an earlier feature still counts."""
        tools = [self.B.shell(s.name) for s in self._eligible(st)]
        if not tools: return False
        eps, tol = 0.5, self.ftol                                               # 0.5 mm: a tangent fillet face deviates from the plane by eps^2/2R > tol for R < 60 mm
        def ok(f):
            k = (e.hashCode(), f.hashCode(), st.name)
            if k in self.B._native: return self.B._native[k]
            r = None
            for t in (0.5, 0.25, 0.75):
                try: p = e.positionAt(t); tg = e.tangentAt(t)
                except Exception: continue                                    # degenerate / zero-length tangent
                try: n = f.normalAt(p)
                except Exception: continue
                d = n.cross(tg)
                if d.Length < 1e-9: continue
                d = d.normalized()
                for sgn in (1, -1):
                    v = self.vertex((p + d * (sgn * eps)).toTuple())
                    if f.distance(v) < tol:                                   # the probe is inside f, beside e
                        r = any(tl.distance(v) < tol for tl in tools)
                        if r: break
                if r: break
            if r is None:                                                     # degenerate/tiny face: fall back to face samples
                r = any(any(tl.distance(self.vertex(q.toTuple())) < tol for tl in tools) for q in self.samples(f))
            self.B._native[k] = r; return r
        return all(ok(f) for f in self.faces_of(e))
    def adjacent(self, e, f): return any(f.isSame(g) for g in self.faces_of(e))
    def convexity(self, e):
        fs = self.faces_of(e)
        if len(fs) != 2: return 'NONE'
        p = e.positionAt(0.5); n1, n2 = fs[0].normalAt(p), fs[1].normalAt(p)
        d = n2 - n1
        if d.Length < 0.02: return 'SMOOTH'
        q = p + d.normalized() * 0.02
        return 'CONCAVE' if self.solid.isInside(q, 1e-7) else 'CONVEX'
    def describe(self, x):
        """Short human description of an edge/face for error messages."""
        if isinstance(x, cq.Edge):
            m = x.positionAt(0.5); return f'{x.geomType()} L={x.Length():.2f} mid=({m.x:.1f}, {m.y:.1f}, {m.z:.1f})'
        c = x.Center(); return f'{x.geomType()} A={x.Area():.1f} c=({c.x:.1f}, {c.y:.1f}, {c.z:.1f})'

_GRID = [(0.5, 0.5), (0.3, 0.3), (0.7, 0.7), (0.3, 0.7), (0.7, 0.3)] + [(i / 8, j / 8) for i in range(1, 8) for j in range(1, 8)]
def face_points(f, n=12):
    """Up to n points exactly on face f and inside its trimmed region (triangle centroids / UV grid + 2D classifier)."""
    from OCP.BRepTools import BRepTools
    from OCP.BRepTopAdaptor import BRepTopAdaptor_FClass2d
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.gp import gp_Pnt2d
    from OCP.TopAbs import TopAbs_IN
    def tri_centroids():
        vs, tris = f.tessellate(0.01, 0.2)
        tris = sorted(tris, key=lambda t: -((vs[t[1]] - vs[t[0]]).cross(vs[t[2]] - vs[t[0]])).Length)[:n]
        return [(vs[a] + vs[b] + vs[c]) * (1 / 3) for a, b, c in tris]
    if f.geomType() == 'PLANE': return tri_centroids() or [f.Center()]      # exact: planar triangles lie in the face
    u0, u1, v0, v1 = BRepTools.UVBounds_s(f.wrapped); cls = BRepTopAdaptor_FClass2d(f.wrapped, 1e-9); S = BRepAdaptor_Surface(f.wrapped)
    out = []
    for a, b in _GRID:
        u, v = u0 + a * (u1 - u0), v0 + b * (v1 - v0)
        if cls.Perform(gp_Pnt2d(u, v)) == TopAbs_IN:
            p = S.Value(u, v); out.append(cq.Vector(p.X(), p.Y(), p.Z()))
            if len(out) >= min(n, 5): break
    if len(out) < 2:                                                        # thin curved face: project centroids
        from OCP.GeomAPI import GeomAPI_ProjectPointOnSurf
        srf = BRep_Tool.Surface_s(f.wrapped)
        for c in tri_centroids():
            pr = GeomAPI_ProjectPointOnSurf(gp_Pnt(*c.toTuple()), srf)
            if pr.NbPoints(): p = pr.NearestPoint(); out.append(cq.Vector(p.X(), p.Y(), p.Z()))
    return out or [f.Center()]

def plane_frame(pl, V):
    """('Top'|'Front'|'Right'|plane Step) -> cq.Plane (offset planes keep the base frame)."""
    if isinstance(pl, str):
        n, x = PLANES[pl]; return cq.Plane(origin=(0, 0, 0), xDir=x, normal=n)
    base = plane_frame(pl.kw['base'], V); off = ev(pl.kw['offset'], V, 'length') * (-1 if pl.kw['flip'] else 1)
    return cq.Plane(origin=base.origin + base.zDir * off, xDir=base.xDir, normal=base.zDir)

class Build:
    def __init__(self, recipe, overrides=None, tol=1e-3, cache=None):
        self.R, self.tol, self.overrides = recipe, tol, overrides or {}
        self.V = recipe.values(overrides)
        self.bodies, self.tools, self.caps, self.sk, self.log, self.counts = {}, {}, {}, {}, [], {}
        self.entities = {}; self._shells = {}; self.owner = {}
        self._keep = []                                                     # every intermediate shape stays alive, so hashCode keys stay unique
        self._bb, self._smp, self._on, self._native = {}, {}, {}, {}
        self.cache = cache; self.restored = 0; self.built = 0
    # ---------- helpers
    def e(self, x, want='length'): return ev(x, self.V, want)
    def P(self, pl, p): return pl.toWorldCoords((self.e(p[0]), self.e(p[1])))
    def _sketch(self, s):
        pl = plane_frame(s.kw['plane'], self.V); wires, pts = [], {}
        for it in s.items:
            k = it[0]
            if k == 'poly':
                vs = [self.P(pl, p) for p in it[2]]; wires.append(cq.Wire.makePolygon(vs + [vs[0]]))
            elif k == 'circle':
                wires.append(cq.Wire.assembleEdges([cq.Edge.makeCircle(self.e(it[3]) / 2, self.P(pl, it[2]), pl.zDir)]))
            elif k == 'slot':
                a, b, r = self.P(pl, it[2]), self.P(pl, it[3]), self.e(it[4]) / 2
                if (b - a).Length < 1e-9: raise BuildError(s.name, f'slot {it[1]}: end points coincide')
                u = (b - a).normalized(); v = pl.zDir.cross(u)
                wires.append(cq.Wire.assembleEdges([
                    cq.Edge.makeLine(a - v * r, b - v * r), cq.Edge.makeThreePointArc(b - v * r, b + u * r, b + v * r),
                    cq.Edge.makeLine(b + v * r, a + v * r), cq.Edge.makeThreePointArc(a + v * r, a - u * r, a - v * r)]))
            elif k == 'point': pts[it[1]] = self.P(pl, it[2])
            elif k == 'axis': pts[it[1]] = (self.P(pl, it[2]), self.P(pl, it[3]))
        return wires, pts, pl
    @staticmethod
    def region(wires):
        """qSketchRegion(.., filterInnerLoops=true): outer loops minus the loops nested directly inside them."""
        faces = sorted([cq.Face.makeFromWires(w) for w in wires], key=lambda f: -f.Area())
        outer = []
        for f in faces:
            host = next((o for o in outer if o[0].intersect(f).Area() > f.Area() * 0.999), None)
            if host: host[1].append(f)
            else: outer.append([f, []])
        out = []
        for o, holes in outer:
            for h in holes: o = o.cut(h)
            out += o.Faces()
        return out
    @staticmethod
    def fuse(shapes):
        shapes = list(shapes)
        if len(shapes) == 1: return shapes[0]
        return shapes[0].fuse(*shapes[1:]).clean()
    def cur(self, body):
        """Current solid of the body a step was declared on (follows boolean merges)."""
        n = body.name
        while n in self.owner: n = self.owner[n]
        if n not in self.bodies: raise BuildError(body.name, 'body no longer exists (consumed by a boolean?)')
        return n, self.bodies[n]
    def apply(self, body, tool, op):
        if op == 'NEW': self.bodies[body.name] = tool; self._keep.append(tool); return
        n, cur = self.cur(body)
        if op == 'ADD':
            gap = cur.distance(tool)
            if gap > 1e-4:   # Onshape's scoped ADD then makes a SEPARATE part (status INFO), and every blend across it fails
                raise BuildError(body.name, f'ADD tool does not touch the current body (gap {gap:.3f} mm): Onshape would create a new part. '
                                            'Reorder the features so each ADD touches what is already built.')
        new = (cur.fuse(tool) if op == 'ADD' else cur.cut(tool)).clean()
        self.bodies[n] = new; self._keep += [tool, new]
    def select(self, st):
        b = st.kw['body']; bn, solid = self.cur(b); ctx = Ctx(self, solid, self.tol, b)
        t = time.perf_counter(); sel = st.kw['sel']
        try: xs = sel.cq(ctx)
        except BuildError: raise
        except Exception as ex: raise BuildError(st.name, f'rule {sel!r} failed: {type(ex).__name__}: {ex}') from ex
        ms = (time.perf_counter() - t) * 1000
        self.counts[st.name] = len(xs); self.entities[st.name] = xs
        exp = st.kw.get('expect')
        if not xs or (exp is not None and len(xs) != exp):
            stages = '\n'.join(f'    {n:>4}  {k}' for k, n in sel.explain(ctx))
            cand = '\n'.join(f'    - {ctx.describe(x)}' for x in xs[:12]) + ('\n    ...' if len(xs) > 12 else '')
            if not xs:
                hint = 'loosen the last stage that drops to 0, or check the step/plane it refers to.'
                ex = sel.explain(ctx)
                if ex and ex[0][1] == 0 and ex[0][0].startswith('E.noncap('):
                    hint = 'noncap() of a round extrude has no edges (its circles belong to the caps): use E.cap(step, "END").circles() or E.created(step).'
                elif ex and ex[0][1] == 0 and ex[0][0].startswith(('E.cap(', 'E.created(')):
                    hint = 'the cap/created edges of this step were all consumed by later features (merged faces, cuts): select from the step that owns them now, or blend earlier in the recipe.'
                raise BuildError(st.name, f'rule selected 0 entities. Counts per stage (leaves first):\n{stages}\n  Fix: {hint}')
            raise BuildError(st.name, f'rule selected {len(xs)} entities, expect={exp}. Counts per stage:\n{stages}\n  Selected:\n{cand}\n'
                             f'  Fix: set expect={len(xs)} if these are right, else narrow the rule (.parallel(), .circles(), E.between(F.., F..)).')
        return xs, ms
    def xform_tools(self, st):
        """[(cq transform fn)] for pattern/mirror instances."""
        k, kw = st.kind, st.kw
        if k == 'mirror':
            pl = plane_frame(kw['plane'], self.V); return [lambda s, pl=pl: s.mirror(pl.zDir, pl.origin)]
        if k == 'lpattern':
            from .sel import vec
            d = cq.Vector(*vec(kw['direction'])) * self.e(kw['distance'])
            return [lambda s, i=i: s.translate(d * i) for i in range(1, int(self.e(kw['count'], 'number')))]
        if k == 'cpattern':
            sk, tag = kw['axis']; a0, a1 = self.sk[sk.name][1][tag]
            n = int(self.e(kw['count'], 'number')); ang = self.e(kw['angle'], 'angle')
            if n < 2: return []
            stp = ang / n if abs(abs(ang) - 360) < 1e-9 else ang / (n - 1)
            return [lambda s, i=i: s.rotate(a0, a1, stp * i) for i in range(1, n)]
    def _blend_faces(self, before, after, tol=2e-3):
        """Faces of `after` that a blend created. An untouched face keeps its TShape (IsSame); a face the blend only
        trimmed still lies on an old face's surface, so points sampled inside it are on `before`. Everything else is
        a blend face. Returned as a compound (the step's 'tool' for E/F.created(<blend step>))."""
        from OCP.BRepExtrema import BRepExtrema_DistShapeShape
        old = before.Faces(); out = []
        for f in after.Faces():
            if any(f.isSame(g) for g in old): continue
            pts = face_points(f, 5)
            def on_old(p):
                v = cq.Vertex.makeVertex(*p.toTuple()).wrapped
                return any(BRepExtrema_DistShapeShape(g.wrapped, v).Value() < tol for g in old)
            if sum(on_old(p) for p in pts) * 2 < len(pts): out.append(f)
        return cq.Compound.makeCompound(out)
    def shell(self, name):
        if name not in self._shells: self._shells[name] = cq.Compound.makeCompound(self.tools[name].Faces())
        return self._shells[name]
    # ---------- main
    def run(self, until=None):
        steps = self.R.steps
        if until is not None:
            names = [s.name for s in steps]
            if until not in names: raise BuildError(until, f'until={until!r} is not a step of {self.R.name} (steps: {names})')
            steps = steps[:names.index(until)]
        from . import cache as CC
        use = CC.enabled() if self.cache is None else self.cache
        start = CC.restore(self, len(steps)) if use else 0
        for st in steps[start:]:
            t0 = time.perf_counter(); n = sel_ms = None
            try: n, sel_ms = self._step(st)
            except BuildError: raise
            except Exception as ex: raise BuildError(st.name, f'{type(ex).__name__}: {ex}') from ex
            self.log.append((st.name, st.kind, round((time.perf_counter() - t0) * 1000, 1), n, sel_ms and round(sel_ms, 1)))
            self._snap(st)
        self.restored, self.built = start, len(steps) - start
        if use and self.built: CC.store(self, len(steps))
        return self
    def _snap(self, st):
        """Remember the bodies after each step (shapes are immutable; dict copies are cheap) for the checkpoint file."""
        self._snaps = getattr(self, '_snaps', []); self._snaps.append((dict(self.bodies), dict(self.owner)))
    def _hole_tool(self, st):
        kw = st.kw; _, pts, pl = self.sk[kw['sk'].name]; d = self.e(kw['dia'])
        n = pl.zDir * (1 if kw['flip'] else -1)
        L = self.e(kw['depth']) if kw['end'] == 'BLIND' else 1e4
        cyl = []
        for p in pts.values():
            if isinstance(p, tuple): continue
            c = cq.Solid.makeCylinder(d / 2, L, p, n)
            if kw['end'] == 'BLIND':                                        # Onshape default: 118 deg drill tip below the depth
                h = (d / 2) / math.tan(math.radians(TIP_ANGLE / 2)); c = c.fuse(cq.Solid.makeCone(d / 2, 0, h, p + n * L, n))
            if kw['cbore']:
                cd, ch = self.e(kw['cbore'][0]), self.e(kw['cbore'][1]); c = c.fuse(cq.Solid.makeCylinder(cd / 2, ch, p, n))
            if kw['csink']:
                sd, sa = self.e(kw['csink'][0]), self.e(kw['csink'][1], 'angle')
                h = (sd - d) / 2 / math.tan(math.radians(sa / 2))
                c = c.fuse(cq.Solid.makeCone(sd / 2, d / 2, h, p, n))
            cyl.append(c)
        if not cyl: raise BuildError(st.name, 'hole sketch has no points')
        return self.fuse(cyl)
    def _step(self, st):
        k, kw = st.kind, st.kw
        if k == 'plane': return None, None
        if k == 'sketch': self.sk[st.name] = self._sketch(st); return None, None
        if k == 'extrude':
            wires, _, pl = self.sk[kw['sk'].name]; faces = self.region(wires)
            if not faces: raise BuildError(st.name, f'sketch {kw["sk"].name!r} has no closed region (points/axes only?)')
            d = self.e(kw['depth']); n = pl.zDir * (-1 if kw['flip'] else 1)
            off = n * (-d / 2) if kw['symmetric'] else cq.Vector(0, 0, 0)
            tool = self.fuse([cq.Solid.extrudeLinear(f.translate(off).outerWire(), f.translate(off).innerWires(), n * d) for f in faces])
            self.tools[st.name] = tool
            self.caps[st.name] = {'START': [f.translate(off) for f in faces], 'END': [f.translate(off + n * d) for f in faces]}
            self.apply(kw['body'], tool, kw['op'])
        elif k == 'revolve':
            wires, pts, pl = self.sk[kw['sk'].name]; a0, a1 = pts[kw['axis']]
            ang = 360 if kw['angle'] is None else self.e(kw['angle'], 'angle')
            faces = self.region(wires)
            if not faces: raise BuildError(st.name, f'sketch {kw["sk"].name!r} has no closed region')
            tool = self.fuse([cq.Solid.revolve(f.outerWire(), f.innerWires(), ang, a0, a1) for f in faces])
            self.tools[st.name] = tool
            if kw['angle'] is not None: self.caps[st.name] = {'START': faces, 'END': [f.rotate(a0, a1, ang) for f in faces]}
            self.apply(kw['body'], tool, kw['op'])
        elif k == 'hole':
            tool = self._hole_tool(st); self.tools[st.name] = tool; self.apply(kw['body'], tool, 'REMOVE')
        elif k in ('fillet', 'chamfer'):
            xs, ms = self.select(st); v = self.e(kw['r' if k == 'fillet' else 'w']); bn, cur = self.cur(kw['body'])
            try:
                new = cur.fillet(v, xs) if k == 'fillet' else cur.chamfer(v, None, xs)
                if not new.isValid(): raise ValueError('result invalid')
            except Exception as ex:
                hint = self._blend_hint(st, cur, xs, v)
                raise BuildError(st.name, f'OCC {k} {v:g} mm on {len(xs)} edges failed ({type(ex).__name__}). {hint}') from None
            self.bodies[bn] = new; self._keep.append(new)
            self.tools[st.name] = self._blend_faces(cur, new)          # so E/F.created(<blend step>) works (qCreatedBy(blend, FACE))
            return len(xs), ms
        elif k == 'shell':
            xs, ms = self.select(st); bn, cur = self.cur(kw['body']); t = self.e(kw['t'])
            try:
                new = cur.hollow(xs, -t, kind='intersection')
                if not new.isValid(): raise ValueError('result invalid')
            except Exception as ex:
                raise BuildError(st.name, f'OCC shell {t:g} mm removing {len(xs)} faces failed ({type(ex).__name__}): '
                                 f'the wall is thicker than the thinnest feature it meets, or an inner fillet is smaller than the wall. '
                                 f'Try a thinner wall or move blends after the shell.') from None
            self.bodies[bn] = new; self._keep.append(new); return len(xs), ms
        elif k in ('mirror', 'lpattern', 'cpattern'):
            fns, body = self.xform_tools(st), kw['body']
            feats = kw.get('features')
            if feats is None:                                    # whole-body mirror, merged
                bn, cur = self.cur(body); self.tools[st.name] = fns[0](cur)
                self.bodies[bn] = self.fuse([cur] + [f(cur) for f in fns]); self._keep.append(self.bodies[bn]); return None, None
            made = []
            for fn in fns:
                for f in feats:
                    t = fn(self.tools[f.name]); made.append(t); self.apply(f.kw['body'], t, f.kw['op'])
            self.tools[st.name] = cq.Compound.makeCompound(made) if made else cq.Compound.makeCompound([])
        elif k == 'boolean':
            an, A = self.cur(kw['target']); bn, Bs = self.cur(kw['tool'])
            if an == bn: raise BuildError(st.name, 'target and tool are already the same body')
            new = {'UNION': A.fuse, 'SUBTRACT': A.cut, 'INTERSECT': A.intersect}[kw['op']](Bs).clean()
            self.bodies[an] = new; self._keep.append(new)
            if not kw['keep']: del self.bodies[bn]; self.owner[bn] = an
        else: raise BuildError(st.name, f'unknown step kind {k}')
        return None, None
    def _blend_hint(self, st, cur, xs, v):
        """Largest radius OCC accepts on this edge set (quick bisection, <= 10 trials) for the error message."""
        from .checks import _bisect_blend
        try: m = _bisect_blend(cur, xs, st.kind, lo=min(0.1, v / 4), hi=v, tol=max(v / 40, 0.02))
        except Exception: m = None
        if m is None or m <= 0: return f'No radius down to {min(0.1, v / 4):g} mm works on this edge set: the rule probably includes an edge that cannot be blended (check counts with cqw check; try E.between or .parallel to narrow it).'
        return f'Max feasible on these edges is about {m:g} mm (use <= {0.8 * m:.2f} mm, or `cqw fillet part.py "{st.name}" --per-edge` to find the limiting edge).'
    # ---------- results
    @property
    def shape(self):
        bs = list(self.bodies.values())
        return bs[0] if len(bs) == 1 else cq.Compound.makeCompound(bs)
    def body(self, name=None): return self.bodies[name] if name else self.shape
    def timing(self): return sum(r[2] for r in self.log)

def build(recipe, overrides=None, until=None, cache=None):
    return Build(recipe, overrides, cache=cache).run(until)
