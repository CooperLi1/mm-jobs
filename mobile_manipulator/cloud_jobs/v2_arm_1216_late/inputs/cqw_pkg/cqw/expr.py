"""Onshape-syntax expressions evaluated locally WITH unit checking (a small AST walker, no eval).

    ev('#w / 2 + 3 mm', V)            -> 23.0 (mm)      V values are Qty (see Recipe.values())
    ev('#w + 3', V)                   -> UnitError       (Onshape rejects length + number too; caught here in ms)

Lengths are mm, angles deg, numbers dimensionless. A bare python number given as a length means mm (os_expr adds ' mm').
Supported: + - * / ^ (or **), unary -, parentheses, #var, numbers with units (mm cm m in inch deg rad),
functions sqrt sin cos tan asin acos atan atan2 abs min max floor ceil round, constants PI/pi.
"""
import ast, math, re

class UnitError(ValueError): pass

class Qty:
    """value in mm / deg; L = length exponent, A = angle exponent."""
    __slots__ = ('v', 'L', 'A')
    def __init__(self, v, L=0, A=0): self.v, self.L, self.A = float(v), L, A
    def _c(self, o): return o if isinstance(o, Qty) else Qty(o)
    def _zero(self): return self.v == 0 and self.L == 0 and self.A == 0
    def _same(self, o, op):
        o = self._c(o)
        if (o.L, o.A) != (self.L, self.A) and not o._zero() and not self._zero():
            raise UnitError(f'{op}: {self.dim()} vs {o.dim()} (add units, e.g. "3 mm")')
        return o
    def dim(self): return {(0, 0): 'number', (1, 0): 'length', (0, 1): 'angle', (2, 0): 'area', (3, 0): 'volume'}.get((self.L, self.A), f'L^{self.L} A^{self.A}')
    def _res(self, o): return (o.L, o.A) if self._zero() else (self.L, self.A)
    def __add__(self, o): o = self._same(o, '+'); L, A = self._res(o); return Qty(self.v + o.v, L, A)
    def __radd__(self, o): return self._c(o) + self
    def __sub__(self, o): o = self._same(o, '-'); L, A = self._res(o); return Qty(self.v - o.v, L, A)
    def __rsub__(self, o): return self._c(o) - self
    def __mul__(self, o): o = self._c(o); return Qty(self.v * o.v, self.L + o.L, self.A + o.A)
    __rmul__ = __mul__
    def __truediv__(self, o):
        o = self._c(o)
        if o.v == 0: raise UnitError('division by zero')
        return Qty(self.v / o.v, self.L - o.L, self.A - o.A)
    def __rtruediv__(self, o): return self._c(o) / self
    def __pow__(self, n):
        n = self._c(n)
        if n.L or n.A: raise UnitError('exponent must be a number')
        if (self.L or self.A) and n.v != int(n.v): raise UnitError('fractional power of a dimensioned quantity')
        return Qty(self.v ** n.v, int(self.L * n.v), int(self.A * n.v))
    def __neg__(self): return Qty(-self.v, self.L, self.A)
    def __pos__(self): return self
    def __abs__(self): return Qty(abs(self.v), self.L, self.A)
    def __lt__(self, o): return self.v < self._same(o, '<').v
    def __gt__(self, o): return self.v > self._same(o, '>').v
    def __float__(self): return self.v
    def __repr__(self): return f'Qty({self.v:g} {self.dim()})'

UNITS = {'mm': Qty(1, 1), 'cm': Qty(10, 1), 'm': Qty(1000, 1), 'in': Qty(25.4, 1), 'inch': Qty(25.4, 1),
         'deg': Qty(1, 0, 1), 'rad': Qty(180 / math.pi, 0, 1), 'degree': Qty(1, 0, 1), 'millimeter': Qty(1, 1), 'meter': Qty(1000, 1)}

def _trig(f):
    def g(x):
        x = x if isinstance(x, Qty) else Qty(x)
        if x.A == 1 and x.L == 0: return Qty(f(math.radians(x.v)))
        if x.A == 0 and x.L == 0: return Qty(f(x.v))           # radians as a plain number
        raise UnitError(f'{f.__name__} of a {x.dim()}')
    return g
def _atrig(f):
    def g(x):
        x = x if isinstance(x, Qty) else Qty(x)
        if x.L or x.A: raise UnitError(f'{f.__name__} of a {x.dim()} (needs a number)')
        return Qty(math.degrees(f(x.v)), 0, 1)
    return g
def _atan2(y, x):
    y, x = (q if isinstance(q, Qty) else Qty(q) for q in (y, x)); y._same(x, 'atan2'); return Qty(math.degrees(math.atan2(y.v, x.v)), 0, 1)
def _sqrt(x):
    x = x if isinstance(x, Qty) else Qty(x)
    if x.L % 2 or x.A % 2: raise UnitError(f'sqrt of a {x.dim()}')
    if x.v < 0: raise UnitError('sqrt of a negative value')
    return Qty(math.sqrt(x.v), x.L // 2, x.A // 2)
def _mm(f):
    def g(*a):
        a = [q if isinstance(q, Qty) else Qty(q) for q in a]
        for q in a[1:]: a[0]._same(q, f)
        return max(a, key=lambda q: q.v) if f == 'max' else min(a, key=lambda q: q.v)
    return g
def _round(f):
    def g(x):
        x = x if isinstance(x, Qty) else Qty(x); return Qty(f(x.v), x.L, x.A)
    return g

ENV = {'sqrt': _sqrt, 'sin': _trig(math.sin), 'cos': _trig(math.cos), 'tan': _trig(math.tan), 'asin': _atrig(math.asin),
       'acos': _atrig(math.acos), 'atan': _atrig(math.atan), 'atan2': _atan2, 'abs': abs, 'min': _mm('min'), 'max': _mm('max'),
       'floor': _round(math.floor), 'ceil': _round(math.ceil), 'round': _round(round),
       'PI': Qty(math.pi), 'pi': Qty(math.pi)}
_NUM_UNIT = re.compile(r'(?<![\w.#])(\d+(?:\.\d*)?(?:[eE][-+]?\d+)?|\.\d+)\s*([A-Za-z]+)\b')
_OPS = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b, ast.Mult: lambda a, b: a * b, ast.Div: lambda a, b: a / b,
        ast.Pow: lambda a, b: a ** b}

def _unit(m):
    u = m.group(2)
    if u not in UNITS: raise UnitError(f'unknown unit {u!r} (use mm cm m in deg rad)')
    return f'(Qty({m.group(1)})*U_{u})'

def _walk(n, V):
    if isinstance(n, ast.Expression): return _walk(n.body, V)
    if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool): return Qty(n.value)
    if isinstance(n, ast.BinOp) and type(n.op) in _OPS: return _OPS[type(n.op)](_walk(n.left, V), _walk(n.right, V))
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
        x = _walk(n.operand, V); return -x if isinstance(n.op, ast.USub) else x
    if isinstance(n, ast.Name):
        if n.id.startswith('U_'): return UNITS[n.id[2:]]
        if n.id.startswith('V_'):
            k = n.id[2:]
            if k not in V: raise UnitError(f'unknown variable #{k} (declare it with R.var first)')
            x = V[k]; return x if isinstance(x, Qty) else Qty(x)
        if n.id in ENV and isinstance(ENV[n.id], Qty): return ENV[n.id]
        raise UnitError(f'unknown name {n.id!r}')
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and not n.keywords:
        if n.func.id == 'Qty': return Qty(_walk(n.args[0], V).v)
        if n.func.id in ENV and not isinstance(ENV[n.func.id], Qty): return ENV[n.func.id](*[_walk(a, V) for a in n.args])
        raise UnitError(f'unknown function {n.func.id!r}')
    raise UnitError(f'unsupported syntax: {type(n).__name__}')

def qty(expr, V):
    """Evaluate an expression to a Qty. V: name -> Qty (or float = number)."""
    if isinstance(expr, Qty): return expr
    if isinstance(expr, bool): raise UnitError('bool is not an expression')
    if isinstance(expr, (int, float)): return Qty(expr, 1)     # bare python number = mm
    if not isinstance(expr, str): raise UnitError(f'expression must be a string or number, got {type(expr).__name__}')
    s = expr.strip()
    if not s: raise UnitError('empty expression')
    try:
        s = _NUM_UNIT.sub(_unit, s)
        s = re.sub(r'#(\w+)', r'V_\1', s).replace('^', '**')
        r = _walk(ast.parse(s, mode='eval'), V)
    except UnitError as e: raise UnitError(f'{expr!r}: {e}') from None
    except (SyntaxError, ValueError, TypeError, OverflowError, ZeroDivisionError, RecursionError) as e:
        raise UnitError(f'{expr!r}: cannot parse ({type(e).__name__}: {e})') from None
    return r if isinstance(r, Qty) else Qty(r)

def ev(expr, V, want=None):
    """Float value (mm / deg / number). want='length'|'angle'|'number' asserts the dimension."""
    if want == 'number' and isinstance(expr, (int, float)) and not isinstance(expr, bool): return float(expr)
    q = qty(expr, V)
    if want and q.dim() != want and not (q.v == 0 and q.dim() == 'number'):
        raise UnitError(f'{expr!r} is a {q.dim()}, expected a {want}')
    return q.v

def _num(x):
    r = repr(float(x))
    return r[:-2] if r.endswith('.0') else r

def os_expr(expr, unit='mm'):
    """Expression string for Onshape (bare numbers get a unit; full float precision)."""
    if isinstance(expr, bool): raise TypeError('bool is not an expression')
    if isinstance(expr, int) and unit == '': return str(expr)
    if isinstance(expr, (int, float)): return f'{_num(expr)} {unit}'.strip()
    return str(expr)

def vtype(expr, V=None):
    """Onshape VariableType for an expression: LENGTH / ANGLE / NUMBER."""
    d = qty(expr, V or {}).dim()
    return {'length': 'LENGTH', 'angle': 'ANGLE', 'number': 'NUMBER'}.get(d, 'ANY')
