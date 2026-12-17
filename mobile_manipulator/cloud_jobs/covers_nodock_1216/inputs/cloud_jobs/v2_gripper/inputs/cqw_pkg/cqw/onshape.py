"""Onshape backend: Recipe -> native parametric features through onshape-workshop/tools (fb.py builders, ws.py client).

    P = Push(R, ws=None)                 # dry: P.compile() -> [(key, feature, intent)], no network
    P = Push(R, WS(d=..., target=URL), state='out/x.push.json')
    P.push()                             # resumable: reads the feature list, skips what exists (by name / #var), saves fids each feature
    P.sync()                             # changed features -> update_feature in place; new ones inserted after their predecessor
    P.verify(build)                      # all features OK/INFO, sketches WELL_DEFINED, volume within 0.1 %, blend edge counts == CQ

Never imports STEP: everything is Variables, constrained sketches and real features with history queries.
"""
import hashlib, json, os, re, sys, time
from .expr import ev, os_expr, vtype
from .sel import vec

TOOLS = os.environ.get('CQW_ONSHAPE_TOOLS', os.path.join(os.path.dirname(__file__), '..', '..', 'onshape-workshop', 'tools'))
TOOLS = os.path.abspath(TOOLS)
if TOOLS not in sys.path: sys.path.insert(0, TOOLS)
import fb  # noqa: E402  (onshape-workshop/tools/fb.py, imported not forked)

TEMPLATES = os.path.join(os.path.dirname(__file__), 'templates')

class VerifyError(AssertionError): pass

def _h(feat):
    """Semantic hash of OUR payload: canon() ignores sketch geometry guesses (which move with every variable), so a sync after a
    variable change re-sends only the variable, not every sketch that references it."""
    return hashlib.sha1(json.dumps(canon(feat), sort_keys=True).encode()).hexdigest()[:16]
def _qs(s): return re.sub(r'\s+', '', re.sub(r'^query\s*=\s*|;$', '', (s or '').strip()))

def canon(f):
    """Comparable summary of a feature definition (ours or as read back from Onshape)."""
    c = {'type': f.get('featureType'), 'name': f.get('name')}
    for p in f.get('parameters', []):
        k = p.get('parameterId')
        if 'expression' in p: c[k] = re.sub(r'\s+', '', str(p['expression']))
        elif 'queries' in p: c[k] = sorted(_qs(q.get('queryString')) for q in p['queries'])
        elif 'featureIds' in p: c[k] = list(p['featureIds'])
        elif 'value' in p: c[k] = p['value']
    if f.get('featureType') == 'newSketch':
        c['entities'] = sorted(e.get('entityId') for e in f.get('entities', []))
        c['constraints'] = sorted(json.dumps([x.get('constraintType')] + [canon({'parameters': x.get('parameters', [])})], sort_keys=True)
                                  for x in f.get('constraints', []))
    return c

class Push:
    def __init__(self, recipe, ws=None, state=None, log=print, overrides=None):
        self.R, self.w, self.log, self.state_path = recipe, ws, log, state
        self.V = recipe.values(overrides); self.overrides = overrides or {}
        self.st = json.load(open(state)) if state and os.path.exists(state) else {'fids': {}, 'hashes': {}}
        tgt = getattr(ws, 'target', None)
        if tgt and self.st.get('target') and self.st['target'] != tgt:            # state from another Part Studio: ids/hashes are meaningless
            self.log(f'[push] state file was for {self.st["target"]}, now {tgt}: resetting fids/hashes')
            self.st = {'fids': {}, 'hashes': {}}
        if tgt: self.st['target'] = tgt
        self.fids = dict(self.st.get('fids', {})); self.timings = []; self.statuses = {}
    # ------------------------------------------------------------ compile (pure)
    def fid(self, st): return self.fids.get(st.name, f'<{st.name}>')
    def e(self, x, want='length'): return ev(x, self.V, want)
    def plane_q(self, pl):
        return fb.plane(pl) if isinstance(pl, str) else fb.created(self.fid(pl), 'FACE')
    def _pt(self, s, pid, p):
        for e, h in ((p[0], s.hdist), (p[1], s.vdist)):
            v = self.e(e); ex = os_expr(e)
            h(pid, None, ex if v >= 0 else f'-({ex})', ext=fb.origin(), aligned=v <= 0)
    def sketch(self, st):
        s = fb.Sketch(st.name, self.plane_q(st.kw['plane'])); num = lambda p: (self.e(p[0]), self.e(p[1]))
        import math
        for it in st.items:
            k = it[0]
            if k == 'poly':
                L = s.poly(it[1], [num(p) for p in it[2]], dims=False, hv=False)
                for i, p in enumerate(it[2]): self._pt(s, f'{L[i]}.start', p)
            elif k == 'circle':
                s.circle(it[1], num(it[2]), self.e(it[3]) / 2); s.diameter(it[1], os_expr(it[3])); self._pt(s, f'{it[1]}.center', it[2])
            elif k == 'point': s.point(it[1], num(it[2])); self._pt(s, it[1], it[2])
            elif k == 'axis':
                s.line(it[1], num(it[2]), num(it[3]), construction=True)
                self._pt(s, f'{it[1]}.start', it[2]); self._pt(s, f'{it[1]}.end', it[3])
            elif k == 'slot':
                from .recipe import ehalf
                t = it[1]; a, b = num(it[2]), num(it[3]); r = self.e(it[4]) / 2
                ux, uy = b[0] - a[0], b[1] - a[1]; L = math.hypot(ux, uy); ux, uy = ux / L, uy / L; vx, vy = -uy, ux
                ang = math.degrees(math.atan2(vy, vx))
                s.line(f'{t}l0', (a[0] - vx * r, a[1] - vy * r), (b[0] - vx * r, b[1] - vy * r))
                s.arc(f'{t}ab', b, r, ang - 180, ang); s.line(f'{t}l1', (b[0] + vx * r, b[1] + vy * r), (a[0] + vx * r, a[1] + vy * r))
                s.arc(f'{t}aa', a, r, ang, ang + 180)
                for x, y in ((f'{t}l0.end', f'{t}ab.start'), (f'{t}ab.end', f'{t}l1.start'), (f'{t}l1.end', f'{t}aa.start'), (f'{t}aa.end', f'{t}l0.start')):
                    s.coincident(x, y)
                for l, c in ((f'{t}l0', f'{t}ab'), (f'{t}l1', f'{t}ab'), (f'{t}l1', f'{t}aa'), (f'{t}l0', f'{t}aa')): s.tangent(l, c)
                s.radius(f'{t}ab', os_expr(ehalf(it[4]))); s.radius(f'{t}aa', os_expr(ehalf(it[4])))
                self._pt(s, f'{t}ab.center', it[3]); self._pt(s, f'{t}aa.center', it[2])
        return s.build()
    def scope(self, st): return [fb.created(self.fid(st.kw['body']))]
    def direction(self, d):
        v = vec(d); i = max(range(3), key=lambda k: abs(v[k])); assert abs(abs(v[i]) - 1) < 1e-9, 'pattern direction must be an axis'
        name, sign = [('Right', 1), ('Front', -1), ('Top', 1)][i]            # plane normals: Right +X, Front -Y, Top +Z
        return fb.plane(name), (v[i] * sign) < 0
    def _count(self, c):
        p = fb.p_qty('instanceCount', os_expr(c, '')); p['isInteger'] = True; return p
    def feature(self, st):
        """Native feature definition for one step (featureType + parameters only)."""
        k, kw, n = st.kind, st.kw, st.name
        if k == 'plane':   # Onshape refuses a negative offset expression ("does not match its feature spec"): negate via oppositeDirection
            off, flip = os_expr(kw['offset']), kw['flip']
            if ev(kw['offset'], self.V, 'length') < 0:          # value-based: '#fx0' with a negative #fx0 fails too
                o = str(off).strip()
                off = o[1:].strip() if o.startswith('-') and not any(ch in o[1:] for ch in '+-*/') else f'-({o})'
                flip = not flip
            return fb.offset_plane(n, self.plane_q(kw['base']), off, flip)
        if k == 'sketch': return self.sketch(st)
        if k == 'extrude':
            return fb.extrude(n, fb.region(self.fid(kw['sk'])), os_expr(kw['depth']), op=kw['op'], flip=kw['flip'], symmetric=kw['symmetric'],
                              scope=None if kw['op'] == 'NEW' else self.scope(st))
        if k == 'revolve':
            return fb.revolve(n, fb.region(self.fid(kw['sk'])), fb.skent(self.fid(kw['sk']), kw['axis']), op=kw['op'],
                              angle=None if kw['angle'] is None else os_expr(kw['angle'], 'deg'), scope=None if kw['op'] == 'NEW' else self.scope(st))
        if k == 'hole':
            pts = kw['sk'].tags('point')
            return fb.hole(n, [fb.skpoint(self.fid(kw['sk']), p) for p in pts], self.scope(st), os_expr(kw['dia']),
                           cbore=kw['cbore'] and tuple(os_expr(x) for x in kw['cbore']),
                           csink=kw['csink'] and (os_expr(kw['csink'][0]), os_expr(kw['csink'][1], 'deg')),
                           flip=kw['flip'], end=kw['end'], depth=kw['depth'] and os_expr(kw['depth']))
        if k in ('fillet', 'chamfer'):
            q = fb.Q(kw['sel'].fs(self.fid))
            return fb.fillet(n, [q], os_expr(kw['r'])) if k == 'fillet' else fb.chamfer(n, [q], os_expr(kw['w']))
        if k == 'shell': return fb.shell(n, [fb.Q(kw['sel'].fs(self.fid))], os_expr(kw['t']))
        feats = lambda: {"btType": "BTMParameterFeatureList-1749", "featureIds": [self.fid(f) for f in kw['features']], "parameterId": "instanceFunction"}
        if k == 'mirror':
            mp = self.plane_q(kw['plane'])
            if kw['features'] is None: return fb.mirror_bodies(n, [fb.created(self.fid(kw['body']))], mp, merge=True)
            return fb.feature('mirror', n, [fb.p_enum('patternType', 'MirrorType', 'FEATURE'), feats(), fb.p_q('mirrorPlane', mp),
                                            fb.p_enum('operationType', 'NewBodyOperationType', 'ADD'), fb.p_bool('defaultScope', True)])
        if k == 'lpattern':
            q, flip = self.direction(kw['direction'])
            return fb.feature('linearPattern', n, [fb.p_enum('patternType', 'PatternType', 'FEATURE'), feats(), fb.p_q('directionOne', q),
                fb.p_qty('distance', os_expr(kw['distance'])), self._count(kw['count']), fb.p_bool('oppositeDirection', flip),
                fb.p_enum('operationType', 'NewBodyOperationType', 'ADD'), fb.p_bool('defaultScope', True)])
        if k == 'cpattern':
            sk, tag = kw['axis']
            return fb.feature('circularPattern', n, [fb.p_enum('patternType', 'PatternType', 'FEATURE'), feats(),
                fb.p_q('axis', fb.skent(self.fid(sk), tag)), fb.p_qty('angle', os_expr(kw['angle'], 'deg')),
                self._count(kw['count']), fb.p_bool('equalSpace', True), fb.p_bool('oppositeDirection', False),
                fb.p_enum('operationType', 'NewBodyOperationType', 'ADD'), fb.p_bool('defaultScope', True)])
        if k == 'boolean':
            op = {'UNION': 'UNION', 'SUBTRACT': 'SUBTRACTION', 'INTERSECT': 'INTERSECTION'}[kw['op']]
            A, B = fb.created(self.fid(kw['target'])), fb.created(self.fid(kw['tool']))
            return fb.boolean(n, op, [B] if op == 'SUBTRACTION' else [A, B], targets=[A] if op == 'SUBTRACTION' else None, keep=kw['keep'])
        raise ValueError(k)
    def compile(self):
        """[(key, feature, intent)] in tree order (variables first, as native assignVariable features). No network.
        Raises on rules that cannot be expressed as a working Onshape query (sel.BROKEN)."""
        return list(self._compile_live())
    # ------------------------------------------------------------ live
    def save(self):
        if not self.state_path: return
        self.st['fids'] = self.fids; self.st['statuses'] = self.statuses; os.makedirs(os.path.dirname(os.path.abspath(self.state_path)), exist_ok=True)
        json.dump(self.st, open(self.state_path, 'w'), indent=1)
    def live(self):
        """key -> (featureId, featureType, status, definition) for features already in the Part Studio."""
        c, b, _ = self.w.explorer('PartStudio', 'getPartStudioFeatures', intent='cqw: read features to resume or sync the recipe push')
        if not isinstance(b, dict) or 'features' not in b: raise RuntimeError(f'getPartStudioFeatures -> {c}: {str(b)[:300]}')
        out = {}; states = b.get('featureStates') or {}
        for f in b['features']:
            key = f['name']
            if f['featureType'] == 'assignVariable':
                nm = [p.get('value') for p in f.get('parameters', []) if p.get('parameterId') == 'name']
                if nm: key = 'var_' + nm[0]
            if key in out: self.log(f'[push] WARNING: two live features are keyed {key!r} ({out[key][0]}, {f["featureId"]}); using the first')
            out.setdefault(key, (f['featureId'], f['featureType'], (states.get(f['featureId']) or {}).get('featureStatus', 'UNKNOWN'), f))
        self._live_order = [f['featureId'] for f in b['features']]; self._live_by_id = {f['featureId']: f for f in b['features']}
        self._live_states = {k: (states.get(k) or {}).get('featureStatus', 'UNKNOWN') for k in self._live_by_id}
        return out
    def _add(self, key, feat, intent, after=None, top=False):
        t0 = time.time(); st = 'OK'
        try:
            if after: fid = self.w.insert_after(after, [(feat, intent)])[0]
            elif top:
                self.w.rollback(0, f'cqw: insert {key} at the top of the tree')
                try: fid, st, _ = self.w.add_feature(feat, intent)
                finally: self.w.rollback(-1, 'cqw: return rollback bar to the end')
            else: fid, st, _ = self.w.add_feature(feat, intent)
        except Exception as ex:
            fid = getattr(ex, 'fid', None); st = f'ERR {str(ex)[:200]}'
            if not fid:                                   # uncertain write: re-read before deciding
                lv = self.live()
                if key in lv: fid, st = lv[key][0], lv[key][2]
        dt = time.time() - t0; self.timings.append((key, feat.get('featureType'), round(dt, 1), st)); self.log(f'[push] {key:28s} {dt:5.1f}s {st}')
        if not fid: raise RuntimeError(f'{key}: {st}')
        self.fids[key] = fid; self.statuses[key] = st
        if st in ('OK', 'INFO'): self.st.setdefault('hashes', {})[key] = _h(feat)   # ERROR/WARNING: no hash, so sync retries it
        self.save(); return fid
    def _match(self, key, feat, lv):
        """The live feature for `key`, after checking it is the same kind of feature (never adopt a human's feature of that name)."""
        fid, ftype, status, cur = lv[key]
        if ftype != feat['featureType']:
            raise RuntimeError(f'{key}: a live feature with this name is a {ftype}, the recipe wants {feat["featureType"]}: rename one of them')
        return fid, ftype, status, cur
    def push(self, trust_ledger=False, pace=0.0):
        """Append every missing feature (resumable). Existing features are matched by name / #variable and never re-added.
        trust_ledger=True: skip the getPartStudioFeatures resume read (the one big call that trips the Onshape rate limit) and
        trust the local state file: features with a recorded fid and an OK/INFO status are skipped, everything else is added.
        Use it only on a tab that nobody else edits (a fresh tab has an empty ledger). pace: seconds to sleep after each write.
        Returns {'fids', 'added', 'skipped', 'bad'}; bad = features whose status is not OK/INFO (check before trusting the model)."""
        if trust_ledger:
            st0 = self.st.get('statuses') or {}
            lv = {k: (fid, None, st0.get(k, 'OK'), None) for k, fid in (self.st.get('fids') or {}).items()}
        else: lv = self.live()
        added, skipped = [], []
        for key, feat, intent in self._compile_live():
            if trust_ledger and key in lv:
                self.fids[key] = lv[key][0]; self.statuses[key] = lv[key][2]; skipped.append(key); continue
            if key in lv:
                fid, _, status, _ = self._match(key, feat, lv); self.fids[key] = fid; self.statuses[key] = status; skipped.append(key)
            else:
                self._add(key, feat, intent); added.append(key)
                if pace: time.sleep(pace)
        self.save()
        bad = {k: s for k, s in self.statuses.items() if s not in ('OK', 'INFO')}
        if bad: self.log(f'[push] features not OK: {bad}')
        return {'fids': dict(self.fids), 'added': added, 'skipped': skipped, 'bad': bad}
    def _compile_live(self):
        """compile() lazily so later features see fids assigned during this push."""
        for n, e, d in self.R.vars:
            e = self.overrides.get(n, e)
            yield 'var_' + n, fb.variable(n, os_expr(e), d, vtype(e, self.V)), f'cqw variable #{n} = {os_expr(e)}'
        for st in self.R.steps:
            yield st.name, self.feature(st), f'cqw {st.kind} feature {st.name}'
    def sync(self, prune=False):
        """Bring the Part Studio to the recipe: update changed features in place (update_feature), insert new ones after their
        predecessor, report (or with prune=True delete) features the recipe no longer has. Returns a change summary."""
        lv = self.live(); done = {'updated': [], 'added': [], 'same': [], 'orphans': [], 'bad': {}, 'order_ok': True}
        prev = None; keys = []
        for key, feat, intent in self._compile_live():
            keys.append(key)
            if key in lv:
                fid, ftype, status, cur = self._match(key, feat, lv); self.fids[key] = fid
                h = _h(feat); known = self.st.get('hashes', {}).get(key)
                if (known == h and status in ('OK', 'INFO')) or (known is None and canon(cur) == canon(feat) and status in ('OK', 'INFO')):
                    done['same'].append(key); self.statuses[key] = status
                else:
                    t0 = time.time(); s, _ = self.w.update_feature(fid, feat, f'cqw sync: update {key}')
                    self.log(f'[sync] {key:28s} {time.time() - t0:5.1f}s update {s}'); self.statuses[key] = s
                    if s in ('OK', 'INFO'): self.st.setdefault('hashes', {})[key] = h
                    else: self.st.get('hashes', {}).pop(key, None)
                    done['updated'].append((key, s)); self.save()
            else:
                later = any(k in lv for k in [x for x in self._order_keys() if x not in keys])
                if later and prev: self._add(key, feat, intent + ' (sync)', after=self.fids[prev])
                elif later: self._add(key, feat, intent + ' (sync)', top=True)
                else: self._add(key, feat, intent + ' (sync)')
                done['added'].append(key)
            prev = key
        done['orphans'] = [k for k in lv if k not in keys]
        if prune:
            for k in done['orphans']: self.w.delete_feature(lv[k][0], f'cqw sync: delete orphan feature {k}')
        live_pos = {fid: i for i, fid in enumerate(self._live_order)}
        ours = [live_pos[self.fids[k]] for k in keys if self.fids.get(k) in live_pos]
        done['order_ok'] = ours == sorted(ours)
        if not done['order_ok']: self.log('[sync] WARNING: live feature order differs from the recipe order (a feature may reference a later one)')
        done['bad'] = {k: s for k, s in self.statuses.items() if s not in ('OK', 'INFO')}
        self.save(); return done
    def _order_keys(self): return ['var_' + n for n, _, _ in self.R.vars] + [s.name for s in self.R.steps]
    def sketch_states(self, names):
        """Solve status of many sketches in ONE getSketchInfo call. The Explorer form keeps the previous call's id list and
        cannot shrink it ("Removing string-array items is not safely supported"), so on that error the element is re-opened
        (fresh form) and the call retried; then one call per sketch; unreadable sketches are reported as None."""
        sids = {self.fids[n]: n for n in names}
        if not sids: return {}
        def batch(pad=0):
            ids = list(sids) + [list(sids)[0]] * max(0, pad - len(sids))      # the form can grow but not shrink: pad with a repeated id
            c, b, _ = self.w.explorer('Sketch', 'getSketchInfo', params={'sketchId': ids}, intent='cqw verify: solve status of all sketches')
            got = {x['featureId']: x.get('sketchSolveStatus') for x in b.get('sketches', [])}
            if set(got) >= set(sids): return {sids[k]: got[k] for k in sids}
            raise RuntimeError(f'getSketchInfo returned {len(got)} of {len(sids)} sketches')
        try: return batch()
        except Exception as ex:
            self.log(f'[verify] batch sketch read failed: {str(ex)[:120]}; re-opening the element and retrying')
        for pad in (12, 24, 48):
            try: return batch(pad)
            except Exception as ex: self.log(f'[verify] padded ({pad}) read failed: {str(ex)[:100]}')
        try: self.w.open(self.w.target); return batch()
        except Exception as ex: self.log(f'[verify] retry failed: {str(ex)[:120]}; reading sketches one by one')
        out = {}
        for f, n in sids.items():
            try: out[n] = self.w.sketch_status(f)[0]
            except Exception as ex: out[n] = None; self.log(f'[verify] {n}: sketch status unreadable: {str(ex)[:100]}')
        return out
    def verify(self, build=None, tol=1e-3, sketches=True, counts=True, pose=True):
        """Post-push gate. build: cqw.build.Build of the same recipe/overrides (made if None). Raises VerifyError on failure."""
        from .build import Build
        b = build or Build(self.R, self.overrides).run(); rep = {'errors': []}
        lv = self.live(); rep['features'] = len(self._live_by_id)
        byfid = {v[0]: k for k, v in lv.items()}                                  # featureId -> our key (variables are keyed var_<name>, not by their shared name)
        rep['bad'] = {byfid.get(fid, fid): s for fid, s in self._live_states.items() if s not in ('OK', 'INFO')}
        if rep['bad']: rep['errors'].append(f'features not OK: {rep["bad"]}')
        missing = [k for k in self._order_keys() if k not in lv]
        if missing: rep['errors'].append(f'features missing from the Part Studio: {missing}')
        if sketches:
            rep['sketches'] = self.sketch_states([s.name for s in self.R.steps if s.kind == 'sketch'])
            nd = {k: v for k, v in rep['sketches'].items() if v != 'WELL_DEFINED'}
            if nd: rep['errors'].append(f'sketches not WELL_DEFINED (None = status unreadable through the Explorer form): {nd}')
        c, m, _ = self.w.explorer('PartStudio', 'getPartStudioMassProperties', intent='cqw verify: volume, centroid and bbox vs CadQuery')
        bd = m['bodies']; k = '-all-' if '-all-' in bd else list(bd)[0]
        vo, vc = bd[k]['volume'][0] * 1e9, sum(s.Volume() for s in b.bodies.values())
        rep['volume'] = {'onshape': round(vo, 2), 'cq': round(vc, 2), 'rel': round(vo / vc - 1, 6) if vc else None}
        if not vc or abs(vo / vc - 1) > tol: rep['errors'].append(f'volume differs {100 * (vo / vc - 1) if vc else float("nan"):+.3f} % (> {100 * tol:.2f} %)')
        shape = b.shape; diag = shape.BoundingBox().DiagonalLength or 1.0; ptol = max(0.05, 1e-3 * diag)
        cen = bd[k].get('centroid'); mass = (bd[k].get('mass') or [0])[0]
        if pose and cen and len(cen) >= 3 and mass > 0:                           # mirrored / misplaced features pass the volume gate; the centroid catches them
            cc = __import__('cadquery').Shape.centerOfMass(shape); co = [x * 1e3 for x in cen[:3]]
            d = sum((a - bb) ** 2 for a, bb in zip(co, cc.toTuple())) ** 0.5
            rep['centroid'] = {'onshape': [round(x, 3) for x in co], 'cq': [round(x, 3) for x in cc.toTuple()], 'dist': round(d, 4)}
            if d > ptol: rep['errors'].append(f'centroid differs by {d:.3f} mm (> {ptol:.3f})')
        elif pose:                                                              # no material assigned: Onshape reports mass/centroid 0 (live 2026-11-06); use the bounding box
            c, bx, _ = self.w.explorer('PartStudio', 'getPartStudioBoundingBoxes', intent='cqw verify: bounding box vs CadQuery (pose check)')
            if isinstance(bx, dict) and 'lowX' in bx:
                bb = shape.BoundingBox(); on = [bx[k_] * 1e3 for k_ in ('lowX', 'lowY', 'lowZ', 'highX', 'highY', 'highZ')]
                cq_ = [bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax]; d = max(abs(a - b_) for a, b_ in zip(on, cq_))
                rep['bbox'] = {'onshape': [round(x, 3) for x in on], 'cq': [round(x, 3) for x in cq_], 'max_diff': round(d, 4)}
                if d > ptol: rep['errors'].append(f'bounding box differs by {d:.3f} mm (> {ptol:.3f}): a feature is misplaced, mirrored or missing')
            else: rep['errors'].append(f'bounding box read failed ({c}): cannot check the pose')
        if counts:
            rep['counts'] = {}
            for s in self.R.steps:
                if s.kind not in ('fillet', 'chamfer', 'shell') or s.name not in lv: continue
                f = lv[s.name][3]
                ids = [i for p in f['parameters'] if p.get('parameterId') == 'entities' for q in p.get('queries', []) for i in q.get('deterministicIds') or []]
                rep['counts'][s.name] = {'cq': b.counts.get(s.name), 'onshape': len(ids) if ids else None}
                if not ids: rep['errors'].append(f'{s.name}: Onshape returned no resolved entity ids (feature failed or query empty)')
                elif len(ids) != b.counts.get(s.name):
                    rep['errors'].append(f'{s.name}: Onshape resolved {len(ids)} entities, CadQuery selected {b.counts.get(s.name)}')
        rep['ok'] = not rep['errors']
        if not rep['ok']: raise VerifyError(json.dumps(rep, indent=1, default=str))
        return rep

# ------------------------------------------------------------ Variable Studio (one call for all variables)
def _open_plain(ws, url):
    """Open an element that has no feature tree (Variable Studio): ws.open() waits for tree rows and would time out."""
    ws.call('workshop_open', {'url': url}, timeout=120)
    try: ws.call('workshop_settle', {'seconds': 10})
    except Exception: pass

def push_variable_studio(R, ws, name=None, overrides=None, vs_eid=None):
    """Set every recipe variable in ONE Variables/setVariables call in a Variable Studio (created when vs_eid is None and no
    element of that name exists). ws must be pinned (target=<Part Studio URL>); it is re-opened afterwards. The Part Studio
    then needs a Variable Studio reference (variable_studio_reference)."""
    V = R.values(overrides); name = name or f'{R.name} vars'; back = ws.target; doc = back.split('/e/')[0]
    if vs_eid is None:
        try:
            c, els, _ = ws.explorer('Document', 'getElementList', intent=f'cqw: find an existing Variable Studio named {name}')
            vs_eid = next((e['id'] for e in els if isinstance(els, list) and e.get('name') == name and e.get('elementType') == 'VARIABLESTUDIO'), None)
        except Exception: vs_eid = None
    if vs_eid is None:
        c, b, _ = ws.explorer('Variables', 'createVariableStudio', body={'name': name}, intent=f'cqw: create Variable Studio {name}')
        vs_eid = b['id']
    ws.target = f'{doc}/e/{vs_eid}'; _open_plain(ws, ws.target)
    try:
        body = [{'name': n, 'expression': os_expr(e), 'type': vtype(e, V), 'description': d} for n, e, d in R.vars]
        c, b, _ = ws.explorer('Variables', 'setVariables', body=body, intent=f'cqw: set {len(body)} variables in one call')
        if c not in (200, 204): raise RuntimeError(f'setVariables -> {c}: {str(b)[:300]}')
    finally:
        ws.target = back; ws.open(back)
    return vs_eid

def variable_studio_reference(ws, vs_eid, variables=None):
    """Make the pinned Part Studio use a Variable Studio through Variables/updateVariableStudioReferences (body format read
    back live 2026-11-07 from getVariableStudioReferences). NOT YET USABLE: the Explorer adapter lists that operation as
    undocumented ("Unknown documented operation"), so the reference has to be made in the Onshape UI for now."""
    c, cur, _ = ws.explorer('Variables', 'getVariableStudioReferences', intent='cqw: current Variable Studio references')
    refs = [r for r in (cur.get('references', []) if isinstance(cur, dict) else []) if r.get('referenceElementId') != vs_eid]
    refs.append({'referenceElementId': vs_eid, 'variableNames': list(variables or []), 'entireVariableStudio': not variables,
                 'configurationIdToValue': {}, 'referenceDocumentId': '', 'referenceVersionId': ''})
    c, b, _ = ws.explorer('Variables', 'updateVariableStudioReferences', body={'references': refs}, intent=f'cqw: reference Variable Studio {vs_eid} from this Part Studio')
    if c not in (200, 204): raise RuntimeError(f'updateVariableStudioReferences -> {c}: {str(b)[:300]}')
    c, after, _ = ws.explorer('Variables', 'getVariableStudioReferences', intent='cqw: references after the update')
    return after

def variable_studio_ref(vs_eid):
    p = os.path.join(TEMPLATES, 'variable_studio_ref.json')
    if not os.path.exists(p):
        raise NotImplementedError('No captured Part Studio "Variable Studio reference" feature template yet (README: gaps). '
                                  'Variables are pushed as native assignVariable features instead.')
    f = json.load(open(p)); s = json.dumps(f).replace('{{VS_EID}}', vs_eid); return json.loads(s)
