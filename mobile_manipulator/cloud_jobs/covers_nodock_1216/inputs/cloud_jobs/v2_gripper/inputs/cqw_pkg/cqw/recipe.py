"""Recipe: one parametric part description, two backends (cqw.build = CadQuery, cqw.onshape = native Onshape features).

    R = Recipe('Bracket')
    R.var('w', '40 mm', 'plate width'); R.var('t', '6 mm')
    s = R.sketch('Plate sk', 'Top').rect('p', (0, 0), '#w', '#w')
    plate = R.extrude('Plate', s, '#t')                                  # NEW body
    R.fillet('Corners', E.noncap(plate).parallel('Z'), '3 mm', expect=4)
    h = R.hole('M5', R.sketch('M5 pts', 'Top').point('a', (10, 10)), '5.5 mm', flip=True)
    R.circular_pattern('M5 x4', [h], (axis_sketch, 'z'), 4)                  # see examples/

Coordinates/expressions are Onshape syntax ('#a / 2 + 3 mm'); a bare python number is mm.
Planes: Top x=+X y=+Y n=+Z | Front x=+X y=+Z n=-Y | Right x=+Y y=+Z n=+X  (Onshape convention, mirrored in CadQuery).
"""
import hashlib, json
from .expr import qty, ev, os_expr, Qty, UnitError
from .sel import Sel, VERIFIED, BROKEN, vec

class RecipeError(ValueError):
    """A recipe is malformed (duplicate names, missing body, bad reference). Raised at definition time."""

import re as _re
import re
def _p(e):
    if isinstance(e, (int, float)): return os_expr(e)
    return e if _re.fullmatch(r'#?\w+(\.\d+)?(\s*(mm|deg|in|cm))?', str(e).strip()) else f'({e})'
def esum(a, b, s=1):
    """Expression a + s*b (keeps plain numbers numeric)."""
    if isinstance(a, (int, float)) and isinstance(b, (int, float)): return a + s * b
    if isinstance(b, (int, float)) and b == 0: return a
    if isinstance(a, (int, float)) and a == 0: return b if s > 0 else f'-{_p(b)}'
    return f'{_p(a)} {"+" if s > 0 else "-"} {_p(b)}'
def ehalf(e): return e / 2 if isinstance(e, (int, float)) else f'{_p(e)} / 2'

class Step:
    def __init__(self, R, kind, name, **kw):
        self.R, self.kind, self.name, self.kw = R, kind, name, kw; self.idx = len(R.steps)
    def __repr__(self): return f'<{self.kind} {self.name}>'
    def key(self):
        """JSON-able description (steps by name, rules by their AST) for Recipe.digest()."""
        def k(v):
            if isinstance(v, Step): return {'@step': v.name}
            if isinstance(v, Sel): return {'@sel': v.key()}
            if isinstance(v, (list, tuple)): return [k(x) for x in v]
            if isinstance(v, dict): return {a: k(b) for a, b in v.items()}
            return v
        d = {'kind': self.kind, 'name': self.name, 'kw': k(self.kw)}
        if isinstance(self, Sketch): d['items'] = k(self.items)
        return d

class Sketch(Step):
    """Sketch on a plane ('Top'|'Front'|'Right' or a R.plane step). Every vertex/centre is dimensioned from the origin
    by its expression on push, so the Onshape sketch is WELL_DEFINED by construction."""
    def __init__(self, R, name, plane):
        super().__init__(R, 'sketch', name, plane=plane); self.items = []
    def _tag(self, tag):
        if not isinstance(tag, str) or not re.fullmatch(r'\w+', tag): raise RecipeError(f'{self.name}: tag {tag!r} must be a word (letters, digits, _)')
        if tag in self.tags(): raise RecipeError(f'{self.name}: duplicate tag {tag!r}')
        return tag
    def poly(self, tag, pts):
        pts = [tuple(p) for p in pts]
        if len(pts) < 3: raise RecipeError(f'{self.name}.{tag}: a polygon needs at least 3 points')
        if any(len(p) != 2 for p in pts): raise RecipeError(f'{self.name}.{tag}: points are (x, y) pairs')
        self.items.append(('poly', self._tag(tag), pts)); return self
    def rect(self, tag, c, w, h):
        x0, x1 = esum(c[0], ehalf(w), -1), esum(c[0], ehalf(w)); y0, y1 = esum(c[1], ehalf(h), -1), esum(c[1], ehalf(h))
        return self.poly(tag, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    def ngon(self, tag, c, r, n=6, rot=0):
        """Regular n-gon, circumradius r (expression), first vertex at angle rot (deg)."""
        pts = []
        for i in range(n):
            a = rot + 360 * i / n
            pts.append((esum(c[0], f'{_p(r)} * cos({a:g} deg)'), esum(c[1], f'{_p(r)} * sin({a:g} deg)')))
        return self.poly(tag, pts)
    def circle(self, tag, c, d): self.items.append(('circle', self._tag(tag), tuple(c), d)); return self
    def point(self, tag, p): self.items.append(('point', self._tag(tag), tuple(p))); return self
    def axis(self, tag, a, b): self.items.append(('axis', self._tag(tag), tuple(a), tuple(b))); return self     # construction line
    def slot(self, tag, a, b, w):
        """Stadium (obround) between centre points a and b, width w."""
        self.items.append(('slot', self._tag(tag), tuple(a), tuple(b), w)); return self
    def tags(self, kind=None): return [it[1] for it in self.items if kind is None or it[0] == kind]

class Recipe:
    def __init__(self, name):
        self.name, self.vars, self.steps = name, [], []
        self._last_body = None
    # ---------------- variables
    def var(self, name, expr, desc=''):
        """Declare #name. expr is a string WITH units ('6 mm', '30 deg') or a plain count ('4'); bare python numbers are
        refused here because 6 could mean 6 mm or a count of 6. Returns '#name' for use in later expressions."""
        if not isinstance(name, str) or not re.fullmatch(r'[A-Za-z_]\w*', name): raise RecipeError(f'variable name {name!r} must be an identifier')
        if any(n == name for n, _, _ in self.vars): raise RecipeError(f'duplicate variable {name}')
        if not isinstance(expr, str): raise RecipeError(f'variable {name}: give a string with units, e.g. "{expr} mm" (or "{expr}" for a count)')
        try: qty(expr, self.values())
        except UnitError as e: raise RecipeError(f'variable {name}: {e}') from None
        self.vars.append((name, expr, desc)); return f'#{name}'
    def values(self, overrides=None):
        """name -> Qty, evaluated in order with unit checking (overrides: name -> expr)."""
        V = {}
        for n, e, _ in self.vars:
            V[n] = qty(overrides[n] if overrides and n in overrides else e, V)
        unknown = set(overrides or ()) - set(V)
        if unknown: raise KeyError(f'override of unknown variable(s) {sorted(unknown)}')
        return V
    # ---------------- steps
    def _name(self, name):
        if not isinstance(name, str) or not name.strip(): raise RecipeError(f'step name {name!r} must be a non-empty string')
        if any(s.name == name for s in self.steps): raise RecipeError(f'duplicate step name {name!r} (names are push keys)')
        return name
    def _add(self, kind, name, **kw):
        self._name(name)
        for k, v in kw.items():
            if isinstance(v, Step) and v.R is not self: raise RecipeError(f'{name}: {k} refers to step {v.name!r} of another recipe ({v.R.name})')
        st = Step(self, kind, name, **kw); self.steps.append(st); return st
    def _body(self, op, body, st=None):
        if op == 'NEW': return None
        b = body or self._last_body
        if b is None: raise RecipeError(f'{op} needs a body: create one with op="NEW" first')
        if b.kw.get('op') != 'NEW': raise RecipeError(f'body= must be a NEW step, not {b!r}')
        return b
    def _new(self, st):
        st.kw['body'] = st if st.kw.get('op') == 'NEW' else st.kw['body']
        if st.kw.get('op') == 'NEW': self._last_body = st
        return st
    def plane(self, name, base='Top', offset=0, flip=False):
        """Offset plane: keeps base's sketch frame (Onshape: oppositeDirection only flips the offset)."""
        return self._add('plane', name, base=base, offset=offset, flip=flip)
    def sketch(self, name, plane='Top'):
        self._name(name)
        if isinstance(plane, str):
            if plane not in ('Top', 'Front', 'Right'): raise RecipeError(f'{name}: plane must be Top|Front|Right or a R.plane() step, not {plane!r}')
        elif not (isinstance(plane, Step) and plane.kind == 'plane'): raise RecipeError(f'{name}: plane must be Top|Front|Right or a R.plane() step')
        s = Sketch(self, name, plane); self.steps.append(s); return s
    def _sk(self, name, sk, need=None):
        if not isinstance(sk, Sketch): raise RecipeError(f'{name}: expected a R.sketch(...) step, got {sk!r}')
        if need and not sk.tags(need): raise RecipeError(f'{name}: sketch {sk.name!r} has no {need} items')
        return sk
    def _op(self, name, op):
        if op not in ('NEW', 'ADD', 'REMOVE'): raise RecipeError(f'{name}: op must be NEW|ADD|REMOVE, not {op!r}')
        return op
    def extrude(self, name, sk, depth, op='NEW', flip=False, symmetric=False, body=None):
        self._sk(name, sk); self._op(name, op)
        return self._new(self._add('extrude', name, sk=sk, depth=depth, op=op, flip=bool(flip), symmetric=bool(symmetric), body=self._body(op, body)))
    def revolve(self, name, sk, axis, op='NEW', angle=None, body=None):
        """Revolve the sketch regions about construction line `axis` (a sk.axis(tag, a, b) tag). angle=None: full 360."""
        self._sk(name, sk, 'axis'); self._op(name, op)
        if axis not in sk.tags('axis'): raise RecipeError(f'{name}: axis {axis!r} is not a construction axis of {sk.name!r} (have {sk.tags("axis")})')
        return self._new(self._add('revolve', name, sk=sk, axis=axis, op=op, angle=angle, body=self._body(op, body)))
    def hole(self, name, sk, dia, flip=False, end='THROUGH', depth=None, cbore=None, csink=None, body=None):
        """Native Hole at every point of sk; drills along -normal of the sketch plane (flip=True: +normal).
        cbore=(dia, depth), csink=(dia, angle). Blind holes get Onshape's default 118 deg drill tip."""
        self._sk(name, sk, 'point')
        if end not in ('THROUGH', 'BLIND'): raise RecipeError(f'{name}: end must be THROUGH|BLIND')
        if end == 'BLIND' and depth is None: raise RecipeError(f'{name}: BLIND needs depth=')
        if cbore and csink: raise RecipeError(f'{name}: cbore and csink are exclusive')
        for k, v in (('cbore', cbore), ('csink', csink)):
            if v is not None and (not isinstance(v, (tuple, list)) or len(v) != 2): raise RecipeError(f'{name}: {k} must be a (diameter, depth|angle) pair')
        return self._add('hole', name, sk=sk, dia=dia, flip=bool(flip), end=end, depth=depth, cbore=cbore and tuple(cbore), csink=csink and tuple(csink),
                         op='REMOVE', body=self._body('REMOVE', body))
    def _rule(self, name, sel, et):
        if not isinstance(sel, Sel) or sel.et != et: raise RecipeError(f'{name}: needs an {"E" if et == "EDGE" else "F"}.* rule, got {sel!r}')
        return sel
    def fillet(self, name, sel, r, expect=None):
        self._rule(name, sel, 'EDGE'); return self._add('fillet', name, sel=sel, r=r, expect=expect, body=self._sel_body(sel))
    def chamfer(self, name, sel, w, expect=None):
        self._rule(name, sel, 'EDGE'); return self._add('chamfer', name, sel=sel, w=w, expect=expect, body=self._sel_body(sel))
    def shell(self, name, faces, t, body=None, expect=None):
        """Hollow inward by t, removing `faces` (an F rule)."""
        self._rule(name, faces, 'FACE')
        return self._add('shell', name, sel=faces, t=t, expect=expect, body=body or self._sel_body(faces))
    def _feats(self, name, features):
        features = list(features)
        if not features: raise RecipeError(f'{name}: features list is empty')
        for f in features:
            if not isinstance(f, Step) or f.kw.get('op') not in ('ADD', 'REMOVE'):
                raise RecipeError(f'{name}: can only pattern/mirror ADD/REMOVE features (extrude/revolve/hole), not {f!r}')
        return features
    def mirror(self, name, plane, features=None, body=None):
        """features=None: mirror the whole body and merge (Onshape PART mirror, ADD). Else re-apply those ADD/REMOVE features mirrored."""
        if isinstance(plane, str) and plane not in ('Top', 'Front', 'Right'): raise RecipeError(f'{name}: plane must be Top|Front|Right or a R.plane() step')
        if features is not None: features = self._feats(name, features)
        return self._add('mirror', name, plane=plane, features=features, op='ADD', body=self._body('ADD', body))
    def linear_pattern(self, name, features, direction, distance, count, body=None):
        """Feature pattern: count instances (incl. original) spaced `distance` along direction ('X', '-Y', ...)."""
        vec(direction)
        return self._add('lpattern', name, features=self._feats(name, features), direction=direction, distance=distance, count=count,
                         op='ADD', body=self._body('ADD', body))
    def circular_pattern(self, name, features, axis, count, angle='360 deg', body=None):
        """Feature pattern about a sketch construction line: axis=(sketch, 'tag'). Equal spacing over `angle`
        (360: count instances around; partial: first at 0, last at `angle`)."""
        if not (isinstance(axis, (tuple, list)) and len(axis) == 2 and isinstance(axis[0], Sketch) and axis[1] in axis[0].tags('axis')):
            raise RecipeError(f'{name}: axis must be (sketch, tag) naming a sk.axis(tag, a, b) construction line')
        return self._add('cpattern', name, features=self._feats(name, features), axis=tuple(axis), count=count, angle=angle, op='ADD',
                         body=self._body('ADD', body))
    def boolean(self, name, op, target, tool, keep=False):
        """op UNION | SUBTRACT | INTERSECT between two NEW bodies (target keeps its identity and becomes the current body)."""
        if op not in ('UNION', 'SUBTRACT', 'INTERSECT'): raise RecipeError(f'{name}: op must be UNION|SUBTRACT|INTERSECT')
        for k, b in (('target', target), ('tool', tool)):
            if not (isinstance(b, Step) and b.kw.get('op') == 'NEW'): raise RecipeError(f'{name}: {k} must be a NEW body step, not {b!r}')
        if target is tool: raise RecipeError(f'{name}: target and tool are the same body')
        st = self._add('boolean', name, op=op, target=target, tool=tool, keep=bool(keep), body=target)
        self._last_body = target; return st
    def _sel_body(self, sel):
        for s in sel.steps():
            b = s.kw.get('body')
            if b is not None: return b
        return self._last_body

    # ---------------- static checks (no geometry): run before every build/push
    def check(self, overrides=None):
        """Unit-check every expression; check references go backwards; list unverified FeatureScript query functions."""
        V = self.values(overrides); msgs, idx = [], {s.name: i for i, s in enumerate(self.steps)}
        def chk(e, want, where):
            if e is None: return
            try: ev(e, V, want)
            except UnitError as x: msgs.append(f'ERROR {where}: {x}')
        for i, s in enumerate(self.steps):
            k, kw = s.kind, s.kw
            if k == 'sketch':
                for it in s.items:
                    pts = [it[2]] if it[0] in ('circle', 'point') else it[2] if it[0] == 'poly' else [it[2], it[3]]
                    for p in pts:
                        chk(p[0], 'length', f'{s.name}.{it[1]} x'); chk(p[1], 'length', f'{s.name}.{it[1]} y')
                    if it[0] == 'circle': chk(it[3], 'length', f'{s.name}.{it[1]} d')
                    if it[0] == 'slot':
                        chk(it[4], 'length', f'{s.name}.{it[1]} w')
                        try:
                            if abs(ev(it[2][0], V) - ev(it[3][0], V)) < 1e-9 and abs(ev(it[2][1], V) - ev(it[3][1], V)) < 1e-9:
                                msgs.append(f'ERROR {s.name}.{it[1]}: slot end points coincide')
                        except UnitError: pass
                    if it[0] == 'axis':
                        try:
                            if abs(ev(it[2][0], V) - ev(it[3][0], V)) < 1e-9 and abs(ev(it[2][1], V) - ev(it[3][1], V)) < 1e-9:
                                msgs.append(f'ERROR {s.name}.{it[1]}: axis end points coincide')
                        except UnitError: pass
                if not s.items: msgs.append(f'ERROR {s.name}: empty sketch')
            for key, want in (('depth', 'length'), ('dia', 'length'), ('r', 'length'), ('w', 'length'), ('t', 'length'),
                              ('distance', 'length'), ('offset', 'length'), ('angle', 'angle'), ('count', 'number')):
                if key in kw and not (k == 'sketch') and kw[key] is not None: chk(kw[key], want, f'{s.name}.{key}')
            if k == 'hole':
                if kw.get('cbore'): chk(kw['cbore'][0], 'length', f'{s.name}.cbore d'); chk(kw['cbore'][1], 'length', f'{s.name}.cbore depth')
                if kw.get('csink'): chk(kw['csink'][0], 'length', f'{s.name}.csink d'); chk(kw['csink'][1], 'angle', f'{s.name}.csink angle')
            for key in ('depth', 'dia', 'r', 'w', 't', 'distance'):
                if key in kw and kw[key] is not None and k != 'sketch':
                    try:
                        if ev(kw[key], V) <= 0: msgs.append(f'ERROR {s.name}.{key}: must be positive ({ev(kw[key], V):g})')
                    except UnitError: pass
            if k in ('lpattern', 'cpattern'):
                try:
                    c = ev(kw['count'], V, 'number')
                    if c < 1 or c != int(c): msgs.append(f'ERROR {s.name}.count: must be an integer >= 1 ({c:g})')
                except UnitError: pass
            refs = [kw.get('sk'), kw.get('target'), kw.get('tool'), kw.get('body'), kw.get('plane'), kw.get('base')] + list(kw.get('features') or []) \
                + (kw['sel'].steps() if 'sel' in kw else []) + ([kw['axis'][0]] if k == 'cpattern' else [])
            for ref in refs:
                if isinstance(ref, Step) and ref is not s and (ref.R is not self or idx.get(ref.name, 1e9) >= i):
                    msgs.append(f'ERROR {s.name}: references later/unknown step {ref.name}')
            if 'sel' in kw:
                fn = kw['sel'].funcs(); un = fn - VERIFIED - set(BROKEN)
                for b in fn & set(BROKEN): msgs.append(f'ERROR {s.name}: {b}: {BROKEN[b]}')
                if un: msgs.append(f'WARN {s.name}: query uses {sorted(un)} not yet verified live; confirm with onshape.verify edge counts')
        return msgs

    # ---------------- identity (build cache keys)
    def key(self, overrides=None):
        """JSON-able canonical description: name, variables (with overrides applied) and every step."""
        ov = overrides or {}
        return {'name': self.name, 'vars': [[n, str(ov.get(n, e))] for n, e, _ in self.vars], 'steps': [s.key() for s in self.steps]}
    def digest(self, overrides=None, upto=None):
        """sha1 of key() (first `upto` steps when given): equal digests build equal geometry."""
        k = self.key(overrides)
        if upto is not None: k['steps'] = k['steps'][:upto]
        return hashlib.sha1(json.dumps(k, sort_keys=True, default=str).encode()).hexdigest()[:20]
