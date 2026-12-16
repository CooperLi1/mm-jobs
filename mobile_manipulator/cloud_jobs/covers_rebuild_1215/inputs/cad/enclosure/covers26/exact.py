"""Build-machine stage (CadQuery): build every part from the same definition, prove it equals the light definition, then repeat all checks finer and on the true solids.
usage: exact.py build MODULE | check MODULE | arm | gate        outputs: out/*.step, out/*.stl, out/build_*.json, out/check_*.log, out/arm.json, out/GATE.json"""
import os, sys, json, importlib, itertools, time, io, contextlib, numpy as np
from prims import *
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, 'out'); os.makedirs(OUT, exist_ok=True)
BEDS = dict(H2S=(340.0, 320.0, 340.0), P1P=(256.0, 256.0, 256.0))      # user 12-11: H2S + P1P, no A2L
def save(n, d): json.dump(d, open(os.path.join(OUT, n), 'w'), indent=1, default=float)
def tess(w, tol=0.15):
    v, t = w.val().tessellate(tol, 0.2) if hasattr(w, 'val') else w.tessellate(tol, 0.2); return np.array([(p.x, p.y, p.z) for p in v]), np.array(t)
class Solid(N):
    """a built solid as a point-testable node (closed tessellation, vtk)"""
    def __init__(s, P, T):
        import vtk; from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
        s.mesh = (P, T); s.bb = tuple(float(v) for p in zip(P.min(0), P.max(0)) for v in p); d = vtk.vtkPolyData(); p = vtk.vtkPoints(); p.SetData(numpy_to_vtk(np.ascontiguousarray(P), deep=True)); d.SetPoints(p); c = vtk.vtkCellArray()
        c.SetData(numpy_to_vtkIdTypeArray(np.arange(0, 3 * len(T) + 1, 3, dtype=np.int64), deep=True), numpy_to_vtkIdTypeArray(T.astype(np.int64).ravel(), deep=True)); d.SetPolys(c); k = vtk.vtkCleanPolyData(); k.SetInputData(d); k.Update(); s.d = k.GetOutput()
    def inside(s, Q):
        import vtk; from vtk.util.numpy_support import numpy_to_vtk, vtk_to_numpy
        if not len(Q): return np.zeros(0, bool)
        d = vtk.vtkPolyData(); p = vtk.vtkPoints(); p.SetData(numpy_to_vtk(np.ascontiguousarray(Q), deep=True)); d.SetPoints(p); e = vtk.vtkSelectEnclosedPoints(); e.SetSurfaceData(s.d); e.SetInputData(d); e.CheckSurfaceOff(); e.SetTolerance(1e-7); e.Update()
        return vtk_to_numpy(e.GetOutput().GetPointData().GetArray('SelectedPoints')).astype(bool)
class Deep(N):
    """counts only points deeper than 0.1, so parts that merely touch do not raise a false alarm"""
    def __init__(s, n): s.n, s.bb, s.mesh = n, n.bb, n.mesh
    def inside(s, Q):
        m = s.n.inside(Q)
        for d in np.vstack([np.eye(3), -np.eye(3)]) * 0.1:
            if not m.any(): break
            m[m] = s.n.inside(Q[m] + d)
        return m
def volume(P, T): A = P[T]; return float(abs(np.einsum('ij,ij->i', A[:, 0], np.cross(A[:, 1], A[:, 2])).sum() / 6))
def mc_volume(n, k=1500000):
    b = np.array(n.bb); q = np.random.default_rng(4).uniform(b[::2], b[1::2], (k, 3)); return float(n.inside(q).mean() * np.prod(b[1::2] - b[::2]))
def fits(d):
    """best axis-parallel placement, also turned 0-45 deg on the bed (z up stays a part axis)"""
    r = {}
    for n, (a, b, c) in BEDS.items():
        ok = []
        for z in range(3):
            u, v = [d[i] for i in range(3) if i != z]
            if d[z] <= c and any((u * np.cos(t) + v * np.sin(t) <= a and u * np.sin(t) + v * np.cos(t) <= b) or (u * np.cos(t) + v * np.sin(t) <= b and u * np.sin(t) + v * np.cos(t) <= a) for t in np.radians(np.arange(0, 91, 1.0))): ok.append('xyz'[z] + ' up')
        r[n] = ok
    return r
def build(mod):
    import cadquery as cq; R = {}
    M = importlib.import_module(mod)
    for k, v in {**M.parts(), **(M.internals() if hasattr(M, 'internals') else {})}.items():
        t0 = time.time(); r = R[k] = dict(mat=v['mat'], bed=v['bed'], ok=False)
        try:
            s = v['s']
            if isinstance(s, Ext) and s.fn is None: r.update(ok=True, note='existing part, only holes added'); continue
            w = s.cq(); sh = w.val(); P, T = tess(w); b = sh.BoundingBox(); d = (b.xlen, b.ylen, b.zlen); r.update(valid=bool(sh.isValid()), solids=len(w.solids().vals()), volume_cm3=round(sh.Volume() / 1000, 1), size=[round(q, 1) for q in d])
            if not isinstance(s, Ext): r['volume_light_cm3'] = round(mc_volume(s) / 1000, 1); r['same_as_light'] = abs(r['volume_cm3'] - r['volume_light_cm3']) < max(3.0, .015 * r['volume_cm3'])
            if v['mat'][0] in 'PT':
                import print_files as PF; q = PF.turn(P.astype(float), PF.DOWN[k]); r['fits'] = {n: round(float(m[0]), 1) if m else None for n, m in ((n, PF.fit(q, b)) for n, b in BEDS.items())}      # spare mm on the bed, real bed side down
            r['mesh_closed'] = abs(volume(P, T) / sh.Volume() - 1) < .01; np.savez_compressed(os.path.join(OUT, f'm_{mod}_{k}.npz'), P=P, T=T)
            cq.exporters.export(w, os.path.join(OUT, k + '.step')); cq.exporters.export(w, os.path.join(OUT, k + '.stl'), tolerance=0.05, angularTolerance=0.1)
            r['ok'] = r['valid'] and r['solids'] == 1 and r['mesh_closed'] and r.get('same_as_light', True) and (('fits' not in r) or (r['fits']['H2S'] or -1) >= 3.0)
        except Exception as e: r['error'] = f'{type(e).__name__}: {e}'[:400]
        finally: r['s'] = round(time.time() - t0); print(k, r, flush=True); save(f'build_{mod}.json', R)
    if mod == 'column': cq.exporters.export(M.tube().cq(), os.path.join(OUT, 'x_tube.step'))
    stamp(f'build {mod}')
def solids(mod):
    r = {}
    M = importlib.import_module(mod)
    for k in [*M.parts(), *(M.internals() if hasattr(M, 'internals') else {})]:
        f = os.path.join(OUT, f'm_{mod}_{k}.npz')
        if os.path.exists(f): z = np.load(f); r[k] = Solid(z['P'], z['T'])
    return r
def boolean_pairs(mod):
    import cadquery as cq; S = {}; R = []
    M = importlib.import_module(mod)
    for k in [*M.parts(), *(M.internals() if hasattr(M, 'internals') else {})]:
        f = os.path.join(OUT, k + '.step')
        if os.path.exists(f): S[k] = cq.importers.importStep(f)
    for a, b in itertools.combinations(S, 2):
        A, B = S[a].val().BoundingBox(), S[b].val().BoundingBox()
        if min(A.xmax, B.xmax) < max(A.xmin, B.xmin) or min(A.ymax, B.ymax) < max(A.ymin, B.ymin) or min(A.zmax, B.zmax) < max(A.zmin, B.zmin): continue
        try: v = sum(s.Volume() for s in S[a].intersect(S[b]).solids().vals())
        except Exception as e: v = -1.0; print('   boolean failed', a, b, e)
        if v < 0 or v > 1.0: R.append((a, b, round(v, 1))); print(f'   OVERLAP {a} x {b}: {v:.1f} mm3', flush=True)
    print('overlapping pairs', mod, len(R)); return R
def check(mod):
    """the light checks run on the built solids, so the wrapped ones (crown, dome, shrouds) are covered too"""
    import light; S = {k: Deep(v) for k, v in solids(mod).items()}; light.KEEP_COL = ('C4 crown',)      # the old crown and shrouds are replaced by the built ones
    light.load = lambda m, only=(): {k: v for k, v in S.items() if not only or k in only}; buf = io.StringIO(); R = dict(pairs=boolean_pairs(mod))
    with contextlib.redirect_stdout(buf):
        light.static(mod)
        if mod in ('column', 'carriage'): light.slide(mod)
        if mod in ('base', 'column'): light.sweep(mod)
    t = buf.getvalue(); print(t); open(os.path.join(OUT, f'check_{mod}.log'), 'w').write(t)
    R['static'] = [l for l in t.splitlines() if l.startswith('== ') and 'slide' not in l and not l.endswith(': 0 bodies')]; R['slide'] = [l for l in t.splitlines() if l.startswith('== slide') and ': 0 bodies' not in l]; R['sweep'] = [l for l in t.splitlines() if 'MOVING' in l]
    if mod == 'carriage': R['covers_vs_covers_sweep'] = travel()
    save(f'check_{mod}.json', R)
    stamp(f'check {mod}')
def travel():
    """carriage covers against the base and column covers over the whole travel, +-1.5 sideways"""
    import ctx; from light import thin, box6; C = solids('carriage'); F = {**solids('base'), **solids('column')}; R = []
    for k, c in C.items():
        Q = thin(ctx.sample(*c.mesh, 3.0), 2.0)
        for n, f in F.items():
            b = np.array(f.bb); q = Q[(Q[:, 0] > b[0] - 2) & (Q[:, 0] < b[1] + 2) & (Q[:, 1] > b[2] - 2) & (Q[:, 1] < b[3] + 2)]; hit = []
            if not len(q): continue
            for z in np.r_[np.arange(ctx.LO - ctx.OT_LO, ctx.HI + ctx.OT_HI, 8.0), ctx.HI + ctx.OT_HI]:
                for d in ((0, 0), (1.5, 0), (-1.5, 0), (0, 1.5), (0, -1.5)):
                    r = q + [d[0], d[1], z]; r = r[(r[:, 2] > b[4]) & (r[:, 2] < b[5])]
                    if len(r):
                        h = f.inside(r)
                        if h.any(): hit.append(r[h])
            if hit: h = np.vstack(hit); R.append((k, n, len(h), box6(h))); print('   TRAVEL', R[-1], flush=True)
    print('carriage covers x fixed covers:', len(R)); return R
AXES_FMT = 'q1 about z through J1 (299, 238, bar top); signs as arm_v2b.AXES'
def arm():
    """V2 arm against all covers: named poses must be clear by 5; the full grid reports where the arm can reach a cover (an operator limit, not a cover fault)"""
    V = os.path.join(H, '..', '..', 'v2_arm_r5'); os.environ['LIB'] = '1'; os.environ['OUTD'] = 'out_cov'; sys.path.insert(0, V)
    g = dict(__name__='arm_v2b', __file__=os.path.join(V, 'arm_v2b.py'))      # LIB mode leaves with sys.exit: run the file and keep its globals
    try: exec(compile(open(g['__file__']).read(), g['__file__'], 'exec'), g)
    except SystemExit: pass
    A = g
    import ctx; from light import thin; from scipy.spatial import cKDTree; L = {}
    for k, (s, li, kind) in A['P'].items():
        if li < 1 or kind == 'spring': continue
        L.setdefault(li, []).append(ctx.sample(*tess(s, .5), 5.0))
    L = {li: thin(np.vstack(q), 5.0) for li, q in L.items()}; print({k: len(v) for k, v in L.items()}, flush=True); R = sweep_arm(L, A['AXES'], {**solids('base'), **solids('column')}, solids('carriage'), cKDTree, full=os.environ.get('ARM_GRID') == '1'); save('arm.json', R)
def rot(p, a, deg):
    a = np.array(a, float); a /= np.linalg.norm(a); t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); M = np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K; p = np.array(p, float); return M, p - M @ p
def place(L, AX, q):
    """links at joint angles q (dict), same order as arm_v2b.posed: the last joint turns first"""
    out = {}
    for li, Q in L.items():
        for j in sorted(q, reverse=True):
            if q[j] and li >= j: M, t = rot(*AX[j], q[j]); Q = Q @ M.T + t
        out[li] = Q
    return out
def sweep_arm(L, AX, F, C, Tree, full=True):
    import ctx; J = np.array([299.0, 238.0, 0.0]); S = lambda n: ctx.sample(*n.mesh, 4.0); TF, TC = ({k: Tree(S(v)) for k, v in D.items()} for D in (F, C)); R = dict(named={}, grid={}); BAR = [379.65, 480.0, 600.0, 784.45, 1000.0, 1192.45]
    side = lambda Q, q: (Q + J) * [1, q, 1]
    for n, q in dict(home={}, park={2: 186, 3: -181.5, 4: 92}, reach_down={2: -10, 3: -60, 4: -30}).items():
        W = np.vstack(list(place(L, AX, q).values())); m = {}
        for s in (1, -1):
            Q = side(W, s)
            for k, t in TC.items(): m[f'{k} {s:+d}'] = float(t.query(Q)[0].min())
            for z in BAR:
                for k, t in TF.items(): key = f'{k} {s:+d}'; m[key] = min(m.get(key, 1e9), float(t.query(Q + [0, 0, z], distance_upper_bound=300)[0].min()))
        R['named'][n] = dict(sorted(((k, round(v, 1)) for k, v in m.items()), key=lambda e: e[1])[:8]); print(n, R['named'][n], flush=True)
    if not full: return R
    hit, N = {}, 0
    for q1, q2, q3, q4 in itertools.product(range(-90, 171, 20), range(-15, 187, 20), range(-180, 6, 30), range(-100, 93, 48)):
        W = place(L, AX, {1: q1, 2: q2, 3: q3, 4: q4}); N += 1
        for li, Q0 in W.items():
            for s in (1, -1):
                Q = side(Q0, s)
                for D, B in ((C, [0.0]), (F, BAR)):
                    for z in B:
                        q = Q + [0, 0, z]
                        for k, f in D.items():
                            b = np.array(f.bb); r = q[((q > b[::2]) & (q < b[1::2])).all(1)]
                            if len(r) and f.inside(r).any(): e = hit.setdefault(f'{k} x link {li} {s:+d}', [0, None]); e[0] += 1; e[1] = e[1] or [q1, q2, q3, q4, z]
    R['grid'] = dict(poses=N, contacts=hit); print('grid', N, 'contacts', hit, flush=True); return R
MODS = ('base', 'column', 'carriage')
def stamp(key):
    """Codex C08 (12-13): one source stamp per build / check, so a partial rebuild no longer marks every module current. 'src' (gate_onshape.py) only when all three builds match"""
    f = os.path.join(OUT, 'build_src.json'); d = json.load(open(f)) if os.path.exists(f) else {}; d[key] = srcsum()
    d['src'] = d[key] if all(d.get(f'build {m}') == d[key] for m in MODS) else 'partial'; save('build_src.json', d)
def srcsum():
    import hashlib; h = hashlib.sha256()
    for f in ('prims.py', 'options.py', 'base.py', 'column.py', 'carriage.py', 'gaps.py', 'exact.py', 'stage_splash.sh'): h.update(open(os.path.join(H, f), 'rb').read())      # 12-13: the checks too
    return h.hexdigest()[:12]
def gate():
    R = dict(sources=srcsum()); J = lambda n: json.load(open(os.path.join(OUT, n))) if os.path.exists(os.path.join(OUT, n)) else None
    for m in ('base', 'column', 'carriage'):
        b, c = J(f'build_{m}.json'), J(f'check_{m}.json'); R[f'{m} build'] = [k for k, v in b.items() if not v['ok']] if b else ['NOT RUN']
        R[f'{m} check'] = [f'{k}: {v}' for k, v in c.items() if v] if c else ['NOT RUN']
    a = J('arm.json'); R['arm named poses < 5'] = [f'{n}: {k} {d}' for n, m in a['named'].items() for k, d in m.items() if d < 5.0] if a else ['NOT RUN']
    # upper band: people lean on it, so <= 3 mm. Lower skirt: it rests on the column after 2.5 mm (the gap over its glide pads), so there the limit is stress at the FREE deflection: 25 MPa = half of PETG 50
    f = J('fea_collar.json'); R['collar band > 3 mm, or stress > 25 MPa, at 50 N'] = [f"{k}: {v['disp_mm_at_50N']} mm, {v['vm_MPa']} MPa" for k, v in f['cases'].items() if (v['disp_mm_at_50N'] > 3.0 and 'lower' not in k) or v['vm_MPa'] > 25.0] if f else ['NOT RUN']
    p = J('fea_panel.json'); R['panel > 3 mm or panel / bracket > 128 MPa (yield / 1.5)'] = [f"{k}: {v['disp_mm']} mm, {v['vm_MPa']} MPa" for k, v in p.items() if v['vm_MPa'] > 128.0 or ('panel: ' in k and v['disp_mm'] > 3.0)] if p else ['NOT RUN']
    q = J('fea_joint.json'); R['foot bracket > 128 MPa at 50 N, tiers + bracket + panel together'] = [f"{k}: {v['bracket_MPa']} MPa" for k, v in q.items() if v['bracket_MPa'] > 128.0] if q else ['NOT RUN']
    t = J('fea_tube_x_tube.json'); R['column wall alone > 5 mm at 50 N, ears rigid'] = [f'{k}: {v} mm' for k, v in t.items() if 'ears 1' in k and v > 5.0] if t else ['NOT RUN']
    def log(n, end, N=1):      # a crashed, unfinished or old check is NOT RUN, never a pass
        f = os.path.join(OUT, n + '.log'); t = open(f).read() if os.path.exists(f) else ''; src = os.path.join(OUT, 'build_src.json'); ok = sum(l.startswith(end) for l in t.splitlines()) >= N and 'Traceback' not in t and os.path.getmtime(f) >= os.path.getmtime(src)
        return t if ok else None
    t = log('fitting', 'fitting + service: pairs in the way'); X = J('fitting.json'); R['fitting and service, every cover'] = ['NOT RUN'] if t is None or not X else [m['step'] + ': ' + ', '.join(' / '.join(h) for h in m['hits'])[:200] for m in X['moves'] if m['hits']] + ['never fitted: ' + k for k in X['not_fitted']]
    t = log('leads', 'leads touching a cover:'); R['J1/USB leads touching a cover'] = ['NOT RUN'] if t is None else [l[:200] for l in t.splitlines() if 'TOUCHES' in l]      # V07 12-13: leads.py, own curtain slit allowed
    t = log('gaps', 'gaps: pairs under the fit rule'); R['fixed cover pairs closer than the fit rule'] = ['NOT RUN'] if t is None else [l[:200] for l in t.splitlines() if l.endswith('FAIL') or 'NOT BUILT' in l]      # 12-13 P-ZEROGAP1: gaps.py, 0.3 at declared laps, 0.5 elsewhere
    t = log('collar_fit', 'bar ', 8); R['collar at 8 bar heights'] = ['NOT RUN'] if t is None else [l[:160] for l in t.splitlines() if l.startswith('bar') and 'CLEAR' not in l]
    t = log('view', 'view: covers in a camera view'); R['in a camera view'] = ['NOT RUN'] if t is None else [l for l in t.splitlines() if 'volume in view' in l]
    TF = lambda v: 50 * 2.7 / v['disp_mm']      # push at which the front edge reaches the screw heads
    R['ACCEPTED BY THE USER 2026-12-11: column side wall touches the moving screw heads near its front edge at about 29 N (info, not a fault)'] = None
    R['INFO side wall near the front edge, touch force'] = [f"{k}: {v['disp_mm']} mm at 50 N, touches at about {TF(v):.0f} N" for k, v in (q or {}).items() if 'near the front edge' in k]
    OPEN = {'DECISION side wall now touches below the 25 N the user accepted (about 29 N)': [f"{k}: about {TF(v):.0f} N" for k, v in (q or {}).items() if 'near the front edge' in k and TF(v) < 25.0]}
    b = J('fea_base.json'); R['base skin > 10 mm or > 25 MPa at 50 N (hems rest on the base plate after 0.5 mm, not counted)'] = [f'{k}: {v}' for k, v in b.items() if 'hem' not in k and (v['disp_mm'] > 10 or v['vm_MPa'] > 25)] if b else ['NOT RUN']
    t = log('lower', 'lowering: bodies in the way') or ''; X = [l for l in t.splitlines() if ' above the seat' in l and 'VELCRO' not in l and 'S1 inlet' not in l]
    R['base parts cannot be lowered'] = [l.strip()[:140] for l in X] if t else ['NOT RUN']      # known: a soft strap; the inlet pod comes off first
    for n, e in (('tools', 'screws without a straight driver path:'), ('joints', 'screws to fix:')): t = log(n, e); R[n] = ['NOT RUN'] if t is None else [l for l in t.splitlines() if l.startswith(e) and not l.endswith(' 0')]
    s = J('build_src.json') or {}; R['solids older than the sources'] = [f'{a} {m}: rebuild' for a in ('build', 'check') for m in MODS if s.get(f'{a} {m}') != R['sources']]      # C08: every module built AND checked on these sources
    FM = {'fea_collar.json': 'carriage', 'fea_panel.json': 'column', 'fea_tube_x_tube.json': 'column', 'fea_joint.json': 'column', 'fea_base.json': 'base'}      # 12-13 Codex X06/V02: FEA from before the last build of its module (stage_splash runs no FEA) can neither pass nor fail the gate
    T = lambda n: os.path.getmtime(os.path.join(OUT, n)) if os.path.exists(os.path.join(OUT, n)) else None
    R['FEA older than its module build (rerun stage_fea.sh)'] = [f'{n}: older than build_{m}.json' for n, m in FM.items() if T(n) and T(f'build_{m}.json') and T(n) < T(f'build_{m}.json')]
    R['PASS'] = not any(v for k, v in R.items() if k != 'sources' and not k.startswith(('INFO', 'ACCEPTED'))); R['CHECKS PASS'] = R.pop('PASS'); R.update(OPEN); R['PASS'] = R['CHECKS PASS'] and not any(OPEN.values()); save('GATE.json', R); print(json.dumps(R, indent=1)); return 0 if R['PASS'] else 1
if __name__ == '__main__':
    c = sys.argv[1]; sys.exit({'build': lambda: build(sys.argv[2]), 'check': lambda: check(sys.argv[2]), 'arm': arm, 'gate': gate}[c]() or 0)
