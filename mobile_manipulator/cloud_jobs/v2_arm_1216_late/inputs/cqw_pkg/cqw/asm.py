"""Lightweight assembly: named parts, mate connectors, Onshape-style mates, a tree solver, motion sweeps, export.

    A = Assembly('station')
    A.add('frame', frame_shape, fixed=True)
    A.add('holder', R)                                     # a Recipe (built on demand), a shape, or a STEP path
    A.connector('frame', 'face', (0, 0, 0), z='+X')         # frame in PART coordinates: origin, z axis, x axis
    A.connector('holder', 'back', (0, 0, 0), z='-X')
    A.mate('fix', 'FASTENED', ('frame', 'face'), ('holder', 'back'))
    A.mate('slide', 'SLIDER', ('rail', 'ax'), ('carriage', 'ax'), param='travel', limits=(0, 900))
    A.solve({'travel': 300}); A.shapes({'travel': 300}); A.check({'travel': 300})
    A.sweep('travel', range(0, 901, 50))                   # worst clearance per pair over the motion
    A.export('asm.json')                                   # placements + connectors + mates for the Onshape backend

Mate convention (matches the Onshape lesson "two bottom circles flip the part"): the child's connector frame is the
parent's rotated 180 deg about X (Z axes opposed, X aligned), i.e. face-to-face contact. flip=True aligns Z instead.
REVOLUTE: rotate value deg about the parent Z; SLIDER: translate value mm along parent Z; CYLINDRICAL: (mm, deg).
"""
import json, math, time
import numpy as np
import cadquery as cq
from .sel import vec

def _frame(origin, z, x=None):
    z = np.array(vec(z), float); x = np.array(vec(x), float) if x is not None else (np.array([1.0, 0, 0]) if abs(z[0]) < 0.9 else np.array([0, 1.0, 0]))
    x = x - (x @ z) * z; x /= np.linalg.norm(x); y = np.cross(z, x)
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, origin; return M
def rot(axis, deg):
    a = np.array(vec(axis)); c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    M = np.eye(4); M[:3, :3] = np.eye(3) + s * K + (1 - c) * K @ K; return M
def trans(v): M = np.eye(4); M[:3, 3] = v; return M
FLIP = rot('X', 180)

def to_loc(M):
    from OCP.gp import gp_Trsf
    t = gp_Trsf(); t.SetValues(*[float(M[i, j]) for i in range(3) for j in range(4)]); return cq.Location(t)

class Assembly:
    def __init__(self, name):
        self.name, self.parts, self.conns, self.mates, self._shape_cache = name, {}, {}, [], {}
    def add(self, name, src, fixed=False, at=None, overrides=None, color=None):
        """src: cq shape | Recipe | STEP path. at: 4x4 placement for fixed (or unmated) parts."""
        self.parts[name] = {'src': src, 'fixed': fixed, 'at': np.eye(4) if at is None else np.asarray(at, float),
                            'overrides': overrides or {}, 'color': color}
        return name
    def shape(self, name):
        if name not in self._shape_cache:
            src = self.parts[name]['src']
            if isinstance(src, str):
                from .vendor import load_step; s = load_step(src)
            elif hasattr(src, 'steps'):
                from .build import build; s = build(src, self.parts[name]['overrides']).shape
            else: s = src
            self._shape_cache[name] = s
        return self._shape_cache[name]
    def connector(self, part, name, origin, z='+Z', x=None):
        assert part in self.parts, part
        self.conns[(part, name)] = {'origin': tuple(map(float, origin)), 'z': vec(z), 'x': vec(x) if x is not None else None,
                                    'M': _frame(np.array(origin, float), z, x)}
    def mate(self, name, mtype, a, b, param=None, value=0.0, limits=None, flip=False, offset=None):
        """a = (parent part, connector), b = (child part, connector). param: name of a motion parameter driving the DOF.
        offset: 4x4 applied in the parent connector frame (e.g. trans((0,0,2)) for a 2 mm gap)."""
        assert mtype in ('FASTENED', 'REVOLUTE', 'SLIDER', 'CYLINDRICAL'), mtype
        for c in (a, b): assert c in self.conns, f'unknown connector {c}'
        self.mates.append({'name': name, 'type': mtype, 'a': a, 'b': b, 'param': param, 'value': value, 'limits': limits,
                           'flip': flip, 'offset': offset})
    # ---------------- solve (tree from fixed parts)
    def _joint(self, m, params):
        v = params.get(m['param'], m['value']) if m['param'] else m['value']
        if m['limits'] and not isinstance(v, tuple) and not (m['limits'][0] - 1e-9 <= v <= m['limits'][1] + 1e-9):
            raise ValueError(f'mate {m["name"]}: {m["param"]}={v} outside limits {m["limits"]}')
        t = m['type']
        if t == 'FASTENED': J = np.eye(4)
        elif t == 'REVOLUTE': J = rot('Z', v)
        elif t == 'SLIDER': J = trans((0, 0, v))
        else: J = trans((0, 0, v[0])) @ rot('Z', v[1])
        return (m['offset'] if m['offset'] is not None else np.eye(4)) @ J @ (np.eye(4) if m['flip'] else FLIP)
    def solve(self, params=None):
        """part -> 4x4 world placement. Raises if a part is unreachable or over-constrained by a loop that disagrees."""
        params = params or {}
        P = {n: p['at'] for n, p in self.parts.items() if p['fixed']}
        if not P: raise ValueError('fix one part (fixed=True)')
        todo = list(self.mates); progress = True
        while todo and progress:
            progress = False
            for m in list(todo):
                (pa, ca), (pb, cb) = m['a'], m['b']
                if pa in P or pb in P:
                    if pa not in P: (pa, ca), (pb, cb) = (pb, cb), (pa, ca); inv = True
                    else: inv = False
                    J = self._joint(m, params); J = np.linalg.inv(J) if inv else J
                    T = P[pa] @ self.conns[(pa, ca)]['M'] @ J @ np.linalg.inv(self.conns[(pb, cb)]['M'])
                    if pb in P:
                        if np.abs(P[pb] - T).max() > 1e-6: raise ValueError(f'mate loop at {m["name"]} disagrees ({pb})')
                    else: P[pb] = T
                    todo.remove(m); progress = True
        if todo: raise ValueError('mates not reachable from a fixed part: ' + ', '.join(m['name'] for m in todo) + ' (fix one part in that chain)')
        for n, p in self.parts.items():
            if n not in P: P[n] = p['at']           # unmated, unfixed: stays at its own placement
        return P
    def shapes(self, params=None):
        P = self.solve(params); return {n: self.shape(n).moved(to_loc(M)) for n, M in P.items()}
    # ---------------- checks
    def check(self, params=None, pairs=None, min_gap=0.0):
        """Pairwise interference / min distance at one pose (bbox pre-filter skips far pairs)."""
        from .checks import interference
        S = self.shapes(params); names = list(S); out = []
        pairs = pairs or [(names[i], names[j]) for i in range(len(names)) for j in range(i + 1, len(names))]
        for a, b in pairs:
            ba, bb = S[a].BoundingBox(), S[b].BoundingBox()
            gap = max(ba.xmin - bb.xmax, bb.xmin - ba.xmax, ba.ymin - bb.ymax, bb.ymin - ba.ymax, ba.zmin - bb.zmax, bb.zmin - ba.zmax)
            if gap > max(min_gap, 0) + 1e-3: r = {'volume': 0.0, 'distance': None, 'state': 'clear', 'bbox_gap': round(gap, 3)}
            else: r = interference(S[a], S[b])
            r['pair'] = (a, b); r['ok'] = r['state'] in ('clear', 'contact') and (r['distance'] is None or r['distance'] >= min_gap)
            out.append(r)
        return sorted(out, key=lambda r: (-(r['volume'] if r['volume'] is not None else 1e18), r['distance'] if r['distance'] is not None else 1e9))
    def sweep(self, param, values, base=None, pairs=None, min_gap=0.0):
        """Check every pose param=v (others from base). Returns per-pair worst case + a per-value table."""
        t0 = time.perf_counter(); table, worst = [], {}; values = list(values)
        for v in values:
            ps = dict(base or {}); ps[param] = v
            for r in self.check(ps, pairs, min_gap):
                key = r['pair']; table.append((v, key, r['state'], r['volume'], r['distance']))
                w = worst.get(key)
                score = (r['volume'] if r['volume'] is not None else 1e18, -(r['distance'] if r['distance'] is not None else 1e9))
                if w is None or score > w['score']: worst[key] = {'score': score, 'at': v, **{k: r[k] for k in ('state', 'volume', 'distance')}}
        bad = [(k, w) for k, w in worst.items() if w['state'] not in ('clear', 'contact') or (w['distance'] is not None and w['distance'] < min_gap)]
        return {'param': param, 'n': len(values), 'worst': {f'{a}|{b}': {k: v for k, v in w.items() if k != 'score'} for (a, b), w in worst.items()},
                'problems': [f'{a}|{b}' for (a, b), _ in bad], 'table': table, 'ms': round((time.perf_counter() - t0) * 1000, 1)}
    # ---------------- export for the Onshape backend
    def export(self, path=None, params=None):
        P = self.solve(params)
        src = lambda s: s if isinstance(s, str) else ('recipe:' + s.name) if hasattr(s, 'steps') else 'shape'
        d = {'name': self.name, 'units': 'mm', 'convention': 'child connector = parent connector * offset * joint * Rx(180) (Z opposed); flip -> Z aligned',
             'parts': [{'name': n, 'source': src(p['src']), 'fixed': p['fixed'], 'overrides': p['overrides'],
                        'transform': np.round(P[n], 6).tolist()} for n, p in self.parts.items()],
             'connectors': [{'part': k[0], 'name': k[1], 'origin': c['origin'], 'z': c['z'], 'x': c['x']} for k, c in self.conns.items()],
             'mates': [{**{k: m[k] for k in ('name', 'type', 'param', 'flip')}, 'a': list(m['a']), 'b': list(m['b']),
                        'value': (params or {}).get(m['param'], m['value']) if m['param'] else m['value'], 'limits': m['limits'],
                        'offset': None if m['offset'] is None else np.round(m['offset'], 6).tolist()} for m in self.mates]}
        if path: json.dump(d, open(path, 'w'), indent=1)
        return d

def onshape_plan(export):
    """STUB (v0): ordered actions for an Onshape assembly push from Assembly.export() data. Nothing is sent.
    Intended mapping (onshape-workshop lessons): insert each part once (Part Studio of its pushed recipe / imported
    vendor element) -> fix the fixed ones -> one mate connector per cqw connector, built as a PART_ORIGIN connector on the
    instance (templates/mate_connector_instance_origin.json) with the connector frame as its transform (prefer a history
    query when the frame sits on a feature) -> fb.mate(type, a, b, limits) -> set the pose with transformOccurrences
    and compare occurrence transforms with export['parts'][i]['transform'] (full rotation matrix, not the first row)."""
    acts = [{'op': 'insert', 'part': p['name'], 'source': p['source']} for p in export['parts']]
    acts += [{'op': 'fix', 'part': p['name']} for p in export['parts'] if p['fixed']]
    acts += [{'op': 'mate_connector', 'part': c['part'], 'name': c['name'], 'inference': 'PART_ORIGIN',
              'transform': {'origin_mm': c['origin'], 'z': c['z'], 'x': c['x']}} for c in export['connectors']]
    for m in export['mates']:
        lim = None
        if m['limits']:
            u = 'deg' if m['type'] == 'REVOLUTE' else 'mm'; ax = 'limitAxialZ' if u == 'deg' else 'limitZ'
            lim = {f'{ax}Min': f'{m["limits"][0]} {u}', f'{ax}Max': f'{m["limits"][1]} {u}'}
        acts.append({'op': 'mate', 'name': m['name'], 'type': m['type'], 'a': m['a'], 'b': m['b'], 'limits': lim, 'flip': m['flip']})
    acts.append({'op': 'verify', 'check': 'occurrence transforms == export transforms (1e-3 mm, full rotation)'})
    return acts
