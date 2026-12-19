"""Edge / face rules that compile to BOTH a FeatureScript history query (Onshape) and a CadQuery geometric evaluation.

    E.noncap(plate)                                   side edges of an extrude      -> qNonCapEntity
    E.cap(plate, 'END').parallel('X')                 cap edges along X             -> qParallelEdges(qCapEntity(..), vector(1,0,0))
    E.created(ring).circles().farthest('+Z')          top circle of a revolve       -> qFarthestAlong(qGeometry(qCreatedBy..))
    E.between(F.cap(plate,'END'), F.created(strut))   root edges where two features meet (no over-selection)
    E.created(rib).concave()                          root edges of a rib           -> qEdgeConvexityFilter(.., CONCAVE)
    F.cap(box, 'END')                                 a face set (shell, between)
Combine with + (union), - (subtract), & (intersect).

Every function in VERIFIED was used live in a stored Part Studio/Assembly query; anything else is flagged by
Recipe.check_rules() and confirmed after a push by the edge-count comparison (onshape.verify)."""
import math

VERIFIED = {'qCreatedBy', 'qCapEntity', 'qNonCapEntity', 'qGeometry', 'qFarthestAlong', 'qSubtraction', 'qClosestTo',
            'qOwnedByBody', 'qUnion',
            # verified live 2026-11-06 (tests/live_probe.py, counts equal to CadQuery's):
            'qParallelEdges', 'qAdjacent', 'qIntersection', 'qParallelPlanes', 'qCoincidesWithPlane'}
BROKEN = {'qEdgeConvexityFilter': 'feature ERROR in a stored Part Studio query (live 2026-11-06): use E.between(Fa, Fb) '
                                  'or .parallel() instead; .convex()/.concave() are local-only filters'}
AXES = {'X': (1, 0, 0), 'Y': (0, 1, 0), 'Z': (0, 0, 1)}

def vec(d):
    """'X' | '+Z' | '-Y' | (x, y, z) -> unit tuple."""
    if isinstance(d, str):
        s = -1 if d.startswith('-') else 1; v = AXES[d.lstrip('+-').upper()]; return tuple(float(s * c) for c in v)
    n = math.sqrt(sum(c * c for c in d)); return tuple(c / n for c in d)

def _v(d): return 'vector({:g}, {:g}, {:g})'.format(*d)

class Sel:
    def __init__(self, et, op, *a): self.et, self.op, self.a = et, op, a
    def _f(self, op, *a): return Sel(self.et, op, self, *a)
    # ---- filters (both entity types)
    def lines(self):     return self._f('geom', 'LINE')
    def circles(self):   return self._f('geom', 'CIRCLE')       # full circles (Onshape CIRCLE); partial -> arcs()
    def arcs(self):      return self._f('geom', 'ARC')
    def planes(self):    return self._f('geom', 'PLANE')
    def cylinders(self): return self._f('geom', 'CYLINDER')
    def farthest(self, d): return self._f('far', vec(d))       # entities whose extreme point along d is the farthest (ties kept)
    def closest(self, p):  return self._f('close', tuple(float(c) for c in p))
    def in_plane(self, origin, normal): return self._f('inplane', tuple(map(float, origin)), vec(normal))
    # ---- edge filters
    def parallel(self, d): assert self.et == 'EDGE', 'parallel() is an edge filter'; return self._f('par', vec(d))
    def convex(self):  return self._f('cvx', 'CONVEX')
    def concave(self): return self._f('cvx', 'CONCAVE')
    # ---- face filters
    def normal(self, d): assert self.et == 'FACE', 'normal() is a face filter'; return self._f('nrm', vec(d))
    def edges(self): assert self.et == 'FACE'; return Sel('EDGE', 'of', self)
    # ---- set algebra
    def __add__(self, o): return Sel(self.et, 'union', self, o)
    def __sub__(self, o): return Sel(self.et, 'sub', self, o)
    def __and__(self, o): return Sel(self.et, 'inter', self, o)
    def __repr__(self):
        try: return self.fs(lambda s: f'<{s.name}>')
        except NotImplementedError: return self.key()
    def key(self):
        """Canonical text of the rule AST (steps by name); stable across processes, used for digests and errors."""
        def k(x):
            if isinstance(x, Sel): return x.key()
            if hasattr(x, 'kind'): return f'<{x.name}>'
            if isinstance(x, tuple): return '(' + ','.join(f'{c:g}' if isinstance(c, float) else str(c) for c in x) + ')'
            return str(x)
        return f'{self.et[0]}.{self.op}(' + ', '.join(k(x) for x in self.a) + ')'
    def nodes(self):
        """Sub-rules from the leaves up (for explain())."""
        out = []
        for x in self.a:
            if isinstance(x, Sel): out += x.nodes()
        return out + [self]
    def explain(self, ctx):
        """[(rule text, count)] for every stage of the rule, leaves first: shows where a selection went to 0 or too many."""
        rows = []
        for n in self.nodes():
            try: rows.append((n.key(), len(n.cq(ctx))))
            except Exception as ex: rows.append((n.key(), f'error: {ex}'))
        return rows

    def steps(self):
        """Recipe steps this rule references (for dependency checks)."""
        out = []
        for x in self.a:
            if isinstance(x, Sel): out += x.steps()
            elif hasattr(x, 'kind'): out.append(x)
        return out

    def funcs(self):
        import re
        if self.op == 'cvx': return {'qEdgeConvexityFilter'} | self.a[0].funcs()
        return set().union(*[x.funcs() for x in self.a if isinstance(x, Sel)]) | set(re.findall(r'\b(q[A-Z]\w+)\(', self._fs1()))
    def _fs1(self):
        try: return self.fs(lambda st: 'X')
        except NotImplementedError: return ''

    # ---------------- FeatureScript
    def fs(self, fid):
        o, a, T = self.op, self.a, f'EntityType.{self.et}'
        if o == 'cap':     return f'qCapEntity(makeId("{fid(a[0])}"), CapType.{a[1]}, {T})'
        if o == 'noncap':  return f'qNonCapEntity(makeId("{fid(a[0])}"), {T})'
        if o == 'created': return f'qCreatedBy(makeId("{fid(a[0])}"), {T})'
        if o == 'body':    return f'qOwnedByBody(qCreatedBy(makeId("{fid(a[0])}"), EntityType.BODY), {T})'
        if o == 'geom':    return f'qGeometry({a[0].fs(fid)}, GeometryType.{a[1]})'
        if o == 'far':     return f'qFarthestAlong({a[0].fs(fid)}, {_v(a[1])})'
        if o == 'close':   return f'qClosestTo({a[0].fs(fid)}, {_v(a[1])} * millimeter)'
        if o == 'inplane': return f'qCoincidesWithPlane({a[0].fs(fid)}, plane({_v(a[1])} * millimeter, {_v(a[2])}))'
        if o == 'par':     return f'qParallelEdges({a[0].fs(fid)}, {_v(a[1])})'
        if o == 'cvx':     raise NotImplementedError(BROKEN['qEdgeConvexityFilter'])
        if o == 'nrm':     return f'qParallelPlanes({a[0].fs(fid)}, {_v(a[1])}, true)'    # oneDirection: normal == d (the emulation is one-sided too)
        if o == 'of':      return f'qAdjacent({a[0].fs(fid)}, AdjacencyType.EDGE, EntityType.EDGE)'
        if o == 'between': return f'qIntersection([qAdjacent({a[0].fs(fid)}, AdjacencyType.EDGE, EntityType.EDGE), qAdjacent({a[1].fs(fid)}, AdjacencyType.EDGE, EntityType.EDGE)])'
        if o == 'sub':     return f'qSubtraction({a[0].fs(fid)}, {a[1].fs(fid)})'
        if o == 'union':   return f'qUnion([{a[0].fs(fid)}, {a[1].fs(fid)}])'
        if o == 'inter':   return f'qIntersection([{a[0].fs(fid)}, {a[1].fs(fid)}])'
        raise ValueError(o)

    # ---------------- CadQuery evaluation (ctx = cqw.build.Ctx)
    def cq(self, ctx):
        o, a = self.op, self.a
        base = ctx.edges() if self.et == 'EDGE' else ctx.faces()
        nat = (lambda x: ctx.native(x, a[0])) if self.et == 'EDGE' else (lambda x: True)
        if o == 'cap':     return [x for x in base if any(ctx.on(x, f) for f in ctx.cap(a[0], a[1])) and nat(x)]
        if o == 'created': return [x for x in base if ctx.on(x, ctx.tool(a[0])) and nat(x)]
        if o == 'noncap':
            caps = ctx.cap(a[0], 'START') + ctx.cap(a[0], 'END')
            return [x for x in base if ctx.on(x, ctx.tool(a[0])) and not any(ctx.on(x, f) for f in caps) and nat(x)]
        if o == 'body':    return base                      # ctx.solid is that body already
        if o == 'of':
            fs = a[0].cq(ctx); return [e for e in base if any(ctx.adjacent(e, f) for f in fs)]
        if o == 'between':
            f1, f2 = a[0].cq(ctx), a[1].cq(ctx)
            return [e for e in base if any(ctx.adjacent(e, f) for f in f1) and any(ctx.adjacent(e, f) for f in f2)]
        if o in ('sub', 'union', 'inter'):
            A, B = a[0].cq(ctx), a[1].cq(ctx)
            inB = lambda x: any(x.isSame(y) for y in B)
            if o == 'sub': return [x for x in A if not inB(x)]
            if o == 'inter': return [x for x in A if inB(x)]
            return A + [y for y in B if not any(y.isSame(x) for x in A)]
        xs = a[0].cq(ctx)
        if o == 'geom':
            if a[1] in ('CIRCLE', 'ARC'):
                return [x for x in xs if x.geomType() == 'CIRCLE' and (x.IsClosed() == (a[1] == 'CIRCLE'))]
            return [x for x in xs if x.geomType() == a[1]]
        if o == 'far':
            if not xs: return []
            h = [ctx.extent(x, a[1]) for x in xs]; m = max(h)
            return [x for x, v in zip(xs, h) if v > m - 1e-4]
        if o == 'close':
            if not xs: return []
            p = ctx.vertex(a[1]); d = [x.distance(p) for x in xs]; m = min(d)
            return [x for x, v in zip(xs, d) if v < m + 1e-4]
        if o == 'inplane':
            O, N = ctx.V(*a[1]), ctx.V(*a[2])
            return [x for x in xs if all(abs((p - O).dot(N)) < ctx.tol for p in ctx.samples(x))]
        if o == 'par':
            d = ctx.V(*a[1])
            return [x for x in xs if x.geomType() == 'LINE' and abs(abs(x.tangentAt(0.5).dot(d)) - 1) < 1e-6]
        if o == 'nrm':
            d = ctx.V(*a[1])
            return [x for x in xs if x.geomType() == 'PLANE' and x.normalAt().dot(d) > 1 - 1e-6]
        if o == 'cvx': return [x for x in xs if ctx.convexity(x) == a[1]]
        raise ValueError(o)

class _Factory:
    def __init__(self, et): self.et = et
    def cap(self, step, which='END'):
        assert which in ('START', 'END'); return Sel(self.et, 'cap', step, which)
    def noncap(self, step): return Sel(self.et, 'noncap', step)
    def created(self, step): return Sel(self.et, 'created', step)
    def body(self, step): return Sel(self.et, 'body', step)
    def between(self, fa, fb):
        assert self.et == 'EDGE' and fa.et == fb.et == 'FACE', 'E.between(F..., F...)'; return Sel('EDGE', 'between', fa, fb)

E, F = _Factory('EDGE'), _Factory('FACE')
