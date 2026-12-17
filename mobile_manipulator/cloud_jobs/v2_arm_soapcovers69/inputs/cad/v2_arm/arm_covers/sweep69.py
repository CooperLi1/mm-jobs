"""sweep69.py: checks for the concept 69 covers (2026-12-17, job 69). CHECK ONLY: it builds nothing and a FAIL never stops anything (exit 0 unless it crashes).
Run (cloud, must sit in cad/v2_arm/arm_covers):  python3 -u sweep69.py out/concept69/D [out/concept69/B]      -> <first dir>/sweep69.json + the tables below
Method = covergap66.py's (surface point clouds + cKDTree to find the place, then the EXACT solid distance and common volume at the worst pose), joints from arm_v2b.py AXES.

  TABLE 1  same link, not moving: every cover against every body of its own link: exact distance + common volume. Need: common volume 0.
  TABLE 2  moving pairs, for the covers that reach over a motor (upper-arm sleeve halves, forearm outer half, wrist-head halves): against every body and every
           other cover of the neighbouring links, over the joint between them at 2.5 deg steps incl. the limits and 1 deg overshoot each end (wrist pitch: to +90).
           Need: 2.0 between parts that move against each other, common volume 0. Firmware rules as covergap66.py fw_all, fold rule = elbow < -140 not while shoulder < 25.
           A pose of two links is LEGAL when the other joints can be set so the rules allow it; forbidden poses are printed, not gated.
  TABLE 3  cover against cover at wrist pitch +90 (yaw -90 / 0 / 90): exact common volume. Need 0.
  TABLE 4  cables (cable_fast.py runs + diag/loops, as cable_screen.py loads them): every cover against every cable over the joints between them. Need 3.0.
  TABLE 5  how much of each motor's side surface is open to view (rays from the can, 5 directions per point, blocked by any metal / print / cover within 1.3 mm of the ray)
           at home, elbow folded, wrist pitched up / down, yaw 90: for the first folder and, if given, the second one (B) for comparison.
Never ran on this Mac (no CAD kernel, no scipy): py_compile only; the cable part was run here with numpy on hand-made samples of the same skins (numbers in concept69.py)."""
import os, sys, io, json, time, math, itertools, contextlib, traceback
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.abspath(sys.argv[1]); SRC2 = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else None; t0 = time.time()
AR = os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14')); ARM = os.environ.get('ARM69') or os.path.join(AR, 'arm_v2b.py')
os.environ['LIB'] = '1'; g = {'__file__': ARM, '__name__': 'arm_lib'}
try: exec(compile(open(ARM).read(), ARM, 'exec'), g)
except SystemExit: pass
cq = g['cq']; P = g['P']; posed_one = g['posed_one']; dist = g['dist']; AXES = g['AXES']
NEED, NEEDC, CAP = 2.0, 3.0, 20.0
T1MAX = int(os.environ.get('T1MAX', '16'))
STEP = float(os.environ.get('SWEEP_STEP', '2.5'))
FOLD_Q3, FOLD_Q2 = float(os.environ.get('FOLDLOW_Q3', '-140')), float(os.environ.get('FOLDLOW_Q2', '25'))
RES = dict(src=SRC, need=NEED, need_cable=NEEDC, step=STEP, fold_rule=[FOLD_Q3, FOLD_Q2], t1=[], t2=[], t3=[], t4=[], t5=[], errors=[])
def P_(*a):
    print(*a, flush=True)

# ---------------------------------------------------------------- joints (numpy, from the arm's own AXES) and the firmware rules
def rot(j, d):
    p, a = np.array(AXES[j][0], float), np.array(AXES[j][1], float); a = a / np.linalg.norm(a); t = math.radians(d)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); R = np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K; return R, p - R @ p
def fk(l, q):
    R, t = np.eye(3), np.zeros(3)
    for j in range(l, 0, -1):
        if q.get(j): r, s = rot(j, q[j]); t = r @ t + s; R = r @ R
    return R, t
def fw_all(q2, q3, q4, q5=0.0, q6=0.0):
    return not ((q3 < -155 and q2 < 120) or (q3 < -175 and q2 < 130) or (q3 < -140 and q4 < 30) or (q3 < -105 and (q4 < 0 or abs(q5) > 60)) or (abs(q5) >= 40 and q4 < -30)
                or (q5 < -88 and 75 <= q6 <= 110) or (q3 < FOLD_Q3 and q2 < FOLD_Q2))
def legal(q):
    q3 = q.get(3, 0.0); q4 = q.get(4, 30.0 if q3 < -140.0 else 0.0)
    return bool(fw_all(q.get(2, 186.0), q3, q4, q.get(5, 0.0), q.get(6, 0.0)))
SOFT = {2: (-10.0, 186.0), 3: (-181.5, 5.0), 4: (-88.0, 85.0), 5: (-90.0, 90.0), 6: (-135.0, 135.0)}
def over(q): return any(v < SOFT[j][0] - 1e-9 or v > SOFT[j][1] + 1e-9 for j, v in q.items() if j in SOFT)
def grid(lo, hi, step, extra=()): return np.unique(np.round(np.r_[np.arange(lo, hi + 1e-6, step), hi, np.array(extra, float)], 3))

# ---------------------------------------------------------------- shapes -> points
RNG = np.random.default_rng(5)
def pts(shape, h=1.0, tol=0.2):
    v, tri = shape.tessellate(tol); V = np.array([[p.x, p.y, p.z] for p in v]); F = np.array(tri, int)
    if len(F) == 0: return V
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; ar = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1); n = np.maximum(1, np.ceil(ar / (h * h)).astype(int))
    idx = np.repeat(np.arange(len(F)), n); r1 = RNG.random(len(idx)); r2 = RNG.random(len(idx)); m = r1 + r2 > 1; r1[m] = 1 - r1[m]; r2[m] = 1 - r2[m]
    return np.vstack([V, a[idx] + r1[:, None] * (b[idx] - a[idx]) + r2[:, None] * (c[idx] - a[idx])])
def load_set(src):
    """covers of one concept folder: name -> (solid, link)"""
    jf = os.path.join(src, 'concept69.json'); out = {}
    if not os.path.exists(jf): P_('MISSING', jf); return out
    for r in json.load(open(jf))['parts']:
        p = os.path.join(src, r['name'] + '.step')
        if not os.path.exists(p): P_('MISSING', p); continue
        try: out[r['name']] = (cq.importers.importStep(p).val(), int(r['link']))
        except Exception as e: P_('LOAD FAILED', p, str(e)[:100])
    return out
COV = load_set(SRC); P_('covers loaded from', SRC, ':', ', '.join('%s (link %d)' % (k, v[1]) for k, v in COV.items()))
# arm bodies: everything except today's covers and their screws (this concept replaces them)
BOD = {k: (s_, li, kind) for k, (s_, li, kind) in P.items() if kind != 'cover' and not k.startswith('h_CV') and not k.startswith('CV')}
P_('arm bodies used:', len(BOD), 'of', len(P), '(today\'s covers and their screws left out)')
_pc = {}
def cloud(key, shape, h):
    k = (key, h)
    if k not in _pc:
        try: _pc[k] = pts(shape, h)
        except Exception as e: P_('TESSELLATION FAILED', key, str(e)[:80]); _pc[k] = np.zeros((0, 3))
    return _pc[k]
def step_(name, fn):
    t1 = time.time()
    try: fn(); P_('SWEEP step ok:', name, round(time.time() - t1), 's')
    except Exception:
        traceback.print_exc(); P_('SWEEP step FAILED:', name, '(the other tables still run)'); RES['errors'].append(name)
def common(a, b):
    try: return float(a.intersect(b).Volume())
    except Exception as e: return 'failed: %s' % str(e)[:60]
def fmtq(q): return '{' + ', '.join('%s %g' % ({2: 'shoulder', 3: 'elbow', 4: 'wrist pitch', 5: 'wrist yaw', 6: 'wrist roll'}[j], v) for j, v in sorted(q.items())) + '}' if q else 'home'

# ================================================================ TABLE 1: same link
def table1():
    P_('\nTABLE 1  cover against the bodies of its own link (not moving): need common volume 0')
    bad = 0
    for nm, (s_, li) in COV.items():
        Xc = cloud(nm, s_, 1.5); tr = cKDTree(Xc); lo, hi = Xc.min(0) - 5, Xc.max(0) + 5; near = []
        for bn, (b_, bl, kind) in BOD.items():
            if bl != li: continue
            Xb = cloud(bn, b_, 1.5)
            if not len(Xb): continue
            m = np.all((Xb > lo) & (Xb < hi), axis=1)
            if not m.any(): continue
            d, _ = tr.query(Xb[m], distance_upper_bound=5.0); dm = float(d.min())
            if dm < 2.5: near.append((dm, bn, b_, kind))
        for on, (o_, ol) in COV.items():
            if on <= nm or ol != li: continue
            near.append((0.0, on, o_, 'cover'))
        worst = None
        for dm, bn, b_, kind in sorted(near, key=lambda r: r[0])[:T1MAX]:      # exact numbers for the nearest T1MAX only (time)
            try: ex = float(dist(s_, b_))
            except Exception: ex = -1.0
            vol = common(s_, b_) if ex < 0.05 else 0.0
            row = dict(cover=nm, body=bn, kind=kind, exact=round(ex, 3), common_mm3=vol if isinstance(vol, str) else round(vol, 2)); RES['t1'].append(row)
            hit = isinstance(vol, str) or vol > 0.5
            if hit:
                bad += 1; P_('  %-8s x %-14s (%s)  distance %.2f  common volume %s mm3  FAIL' % (nm, bn, kind, ex, vol if isinstance(vol, str) else '%.1f' % vol))
            if worst is None or ex < worst[0]: worst = (ex, bn)
        P_('  %-8s link %d: %d bodies within 2.5; nearest %s' % (nm, li, len(near), ('%.2f to %s' % worst) if worst else 'none'))
    RES['t1_pass'] = bad == 0; P_('TABLE 1 verdict:', 'PASS' if bad == 0 else 'FAIL (%d overlapping pairs)' % bad)

# ================================================================ TABLE 2: moving pairs
def sweep_pair(Xa, tra, la, loA, hiA, Xb, lb, grids):
    """min sampled distance over the grid, split legal / forbidden; returns {kind: (d, q)}"""
    js = sorted(grids); best = {'legal': (1e9, None), 'forbidden': (1e9, None)}
    for combo in itertools.product(*[grids[j] for j in js]):
        q = {j: float(v) for j, v in zip(js, combo)}; kl = 'legal' if legal(q) else 'forbidden'
        Ra, ta = fk(la, q); Rb, tb = fk(lb, q); Xh = ((Xb @ Rb.T + tb) - ta) @ Ra
        m = np.all((Xh > loA - CAP) & (Xh < hiA + CAP), axis=1)
        if not m.any(): continue
        d, _ = tra.query(Xh[m], distance_upper_bound=CAP); dm = float(d.min())
        if dm < best[kl][0]: best[kl] = (dm, q)
    return best
def exact_at(sa, la, sb, lb, q):
    try:
        a_, b_ = posed_one(sa, la, q), posed_one(sb, lb, q); ex = float(dist(a_, b_)); vol = common(a_, b_) if ex < 0.05 else 0.0
        return ex, vol
    except Exception as e: return None, 'failed: %s' % str(e)[:60]
def table2():
    P_('\nTABLE 2  moving pairs: need %.1f at every LEGAL pose (overshoot poses count as legal), common volume 0; step %.2f deg' % (NEED, STEP))
    Q3 = grid(-182.5, 6.0, STEP, (-181.5, 5.0, 0.0, -140.0, -140.1)); Q2 = grid(-11.0, 187.0, STEP, (-10.0, 186.0, 0.0))
    Q4 = grid(-89.0, 90.0, STEP, (-88.0, 85.0, 86.0, 0.0)); Q5 = grid(-91.0, 91.0, STEP, (-90.0, 90.0, 0.0))
    Q4c = grid(-89.0, 90.0, 2 * STEP, (-88.0, 85.0, 86.0, 0.0, -30.0, -30.1)); Q5c = grid(-91.0, 91.0, 4 * STEP, (-90.0, 90.0, 0.0, 40.0, -40.0, 39.9, -39.9))
    JOBS = []     # (cover, neighbour link, grids, text)
    for nm in ('K2_in', 'K2_out'):
        JOBS.append((nm, 3, {3: Q3}, 'elbow -182.5 .. +6')); JOBS.append((nm, 1, {2: Q2}, 'shoulder -11 .. 187'))
    JOBS.append(('K3_out', 4, {4: Q4}, 'wrist pitch -89 .. +90')); JOBS.append(('K3_out', 5, {4: Q4c, 5: Q5c}, 'wrist pitch x yaw'))
    for nm in ('K5_L', 'K5_R'):
        JOBS.append((nm, 4, {5: Q5}, 'wrist yaw -91 .. 91')); JOBS.append((nm, 3, {4: Q4c, 5: Q5c}, 'wrist pitch x yaw'))
    fails = 0; npairs = 0
    for nm, lb, grids, txt in JOBS:
        if nm not in COV: P_('  %s missing: not swept' % nm); continue
        sa, la = COV[nm]; Xa = cloud(nm, sa, 1.0); tra = cKDTree(Xa); loA, hiA = Xa.min(0), Xa.max(0); rows = []
        others = [(bn, b_, kind) for bn, (b_, bl, kind) in BOD.items() if bl == lb] + [(on, o_, 'cover') for on, (o_, ol) in COV.items() if ol == lb]
        for bn, b_, kind in others:
            Xb = cloud(bn, b_, 1.5)
            if not len(Xb): continue
            best = sweep_pair(Xa, tra, la, loA, hiA, Xb, lb, grids); npairs += 1
            rows.append((best['legal'][0], bn, b_, kind, best))
        rows.sort(key=lambda r: r[0]); shown = 0
        P_('  %s (link %d) against link %d over %s: %d bodies / covers' % (nm, la, lb, txt, len(rows)))
        for dl, bn, b_, kind, best in rows:
            ql = best['legal'][1]; e = dict(cover=nm, other=bn, kind=kind, link=lb, joints=txt, legal_sampled=round(dl, 2) if ql is not None else None, legal_q=ql,
                                            forbidden_sampled=round(best['forbidden'][0], 2) if best['forbidden'][1] is not None else None, forbidden_q=best['forbidden'][1])
            if ql is not None and dl < NEED + 1.5:
                # local 0.5 deg refinement round the coarse worst pose, then the exact numbers there
                js = sorted(grids); Xb1 = cloud(bn, b_, 1.0); bq = (dl, ql)
                for combo in itertools.product(*[[ql[j] + d_ for d_ in (-2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0)] for j in js]):
                    q = {j: float(v) for j, v in zip(js, combo)}
                    if any(v < min(grids[j]) - 1e-9 or v > max(grids[j]) + 1e-9 for j, v in q.items()) or not legal(q): continue
                    Ra, ta = fk(la, q); Rb, tb = fk(lb, q); Xh = ((Xb1 @ Rb.T + tb) - ta) @ Ra; d, _ = tra.query(Xh, distance_upper_bound=CAP); dm = float(d.min())
                    if dm < bq[0]: bq = (dm, q)
                ex, vol = exact_at(sa, la, b_, lb, bq[1]); e.update(refined=round(bq[0], 2), refined_q=bq[1], exact=None if ex is None else round(ex, 3), common_mm3=vol if isinstance(vol, str) else round(vol, 2), overshoot=over(bq[1]))
                gated = ex if ex is not None else bq[0]; okp = gated >= NEED - 1e-3 and not (isinstance(vol, str) or vol > 0.5); e['pass'] = bool(okp); fails += 0 if okp else 1
                P_('    %-8s x %-16s (%-7s) min %.2f exact %s common %s mm3 at %s%s  %s | forbidden poses min %s'
                   % (nm, bn, kind, bq[0], 'n/a' if ex is None else '%.2f' % ex, vol if isinstance(vol, str) else '%.1f' % vol, fmtq(bq[1]), ' (overshoot)' if over(bq[1]) else '', 'PASS' if okp else 'FAIL',
                      'none' if best['forbidden'][1] is None else '%.2f at %s' % (best['forbidden'][0], fmtq(best['forbidden'][1])))); shown += 1
            else:
                e['pass'] = True
                if shown < 4 and ql is not None and dl < 1e8:
                    P_('    %-8s x %-16s (%-7s) min %.2f at %s  PASS (sampled, over %.1f)' % (nm, bn, kind, dl, fmtq(ql), NEED + 1.5)); shown += 1
            RES['t2'].append(e)
    RES['t2_pass'] = fails == 0; RES['t2_pairs'] = npairs
    P_('TABLE 2 verdict:', 'PASS' if fails == 0 else 'FAIL (%d pairs under %.1f or overlapping)' % (fails, NEED), '-', npairs, 'pairs swept')

# ================================================================ TABLE 3: cover against cover at wrist pitch +90
def table3():
    P_('\nTABLE 3  cover against cover with the wrist pitched to +90 (5 past the soft limit), yaw -90 / 0 / 90: need common volume 0')
    bad = 0; names = sorted(COV)
    for q5 in (-90.0, 0.0, 90.0):
        q = {4: 90.0, 5: q5}; posed = {n_: posed_one(COV[n_][0], COV[n_][1], q) for n_ in names}
        for a_, b_ in itertools.combinations(names, 2):
            la, lb = COV[a_][1], COV[b_][1]
            if la == lb or max(la, lb) < 4: continue
            try: ex = float(dist(posed[a_], posed[b_]))
            except Exception: ex = -1.0
            vol = common(posed[a_], posed[b_]) if ex < 0.05 else 0.0; hit = isinstance(vol, str) or vol > 0.5; bad += 1 if hit else 0
            RES['t3'].append(dict(a=a_, b=b_, yaw=q5, exact=round(ex, 3), common_mm3=vol if isinstance(vol, str) else round(vol, 2)))
            if hit or ex < 5.0: P_('  yaw %4.0f  %-8s x %-8s distance %.2f common %s mm3  %s' % (q5, a_, b_, ex, vol if isinstance(vol, str) else '%.1f' % vol, 'FAIL' if hit else ('under 2.0' if ex < NEED else 'ok')))
    RES['t3_pass'] = bad == 0; P_('TABLE 3 verdict:', 'PASS (no two covers share volume at wrist pitch +90)' if bad == 0 else 'FAIL (%d pairs)' % bad)

# ================================================================ TABLE 4: cables
def table4():
    P_('\nTABLE 4  cables (cable_fast.py runs + loops) against every cover: need %.1f. Skin sampled at 1.5 mm, cable centre lines at 0.8 mm: reads up to 0.4 high.' % NEEDC)
    src = open(os.path.join(AR, 'cable_fast.py')).read(); src = src[:src.index('R = {}; SC = {}')]
    class _Z: files = []
    src = src.replace('Z = np.load(sys.argv[1])', 'Z = _Z()').replace('LIM = float(sys.argv[2]) if len(sys.argv) > 2 else 1.5', 'LIM = 1.5')
    CF = {'__file__': os.path.join(AR, 'cable_fast.py'), '_Z': _Z, '__name__': 'cf'}
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, 'cable_fast.py', 'exec'), CF)
    items, QR, cfk = CF['items'], CF['QR'], CF['fk']; P_('  cable items', len(items), 'names', len(set(i[0] for i in items)))
    def cloud_in(Ls):
        out = {}
        for n, L, d, x, own in items:
            lo, hi = min(L, Ls), max(L, Ls); js = [j for j in range(lo + 1, hi + 1) if j not in own]
            if len(js) > 2: continue
            st = 37 if len(js) == 1 else 11; grids = [np.unique(np.r_[0.0, np.linspace(*QR[j], st)]) for j in js]
            for combo in itertools.product(*grids) if js else [()]:
                q = dict(own); q.update({j: float(v) for j, v in zip(js, combo)})
                if not legal(q): continue
                Rc, tc = cfk(L, q); Rs, ts = cfk(Ls, q); out.setdefault((n, d), []).append(((x @ Rc.T + tc) - ts) @ Rs)
        return {k: np.vstack(v) for k, v in out.items()}
    bad = 0; cache = {}
    for nm, (s_, li) in COV.items():
        if li not in cache: cache[li] = cloud_in(li)
        Xc = cloud(nm, s_, 1.5); tr = cKDTree(Xc); lo, hi = Xc.min(0) - 25, Xc.max(0) + 25; rows = []
        for (n, d), X in cache[li].items():
            m = np.all((X > lo) & (X < hi), axis=1)
            if not m.any(): continue
            dd, ii = tr.query(X[m], distance_upper_bound=25.0); k = int(np.argmin(dd))
            if not np.isfinite(dd[k]): continue
            rows.append((float(dd[k]) - d / 2.0, n, Xc[ii[k]].round(1).tolist()))
        rows.sort(); low = [r for r in rows if r[0] < NEEDC]; bad += len(low)
        RES['t4'].append(dict(cover=nm, link=li, rows=[dict(cable=n, gap=round(g_, 2), at=at) for g_, n, at in rows[:6]]))
        P_('  %-8s %s%s' % (nm, 'PASS' if not low else 'FAIL', ''.join('\n      %-32s gap %6.2f at cover point %s%s' % (n, g_, at, '  UNDER %.1f' % NEEDC if g_ < NEEDC else '') for g_, n, at in rows[:4])))
    RES['t4_pass'] = bad == 0; P_('TABLE 4 verdict:', 'PASS' if bad == 0 else 'FAIL (%d cover / cable rows under %.1f)' % (bad, NEEDC))

# ================================================================ TABLE 5: how much of each motor shows
def table5():
    X3, Z3, X4, Z4, X5, Z2 = (float(g[k]) for k in ('X3', 'Z3', 'X4', 'Z4', 'X5', 'Z2')); zr = Z4 - float(g.get('TSH5', 0.762))
    # motor cans as cylinders (axis point, axis, [(radius, a0, a1)]), from arm_v2b.py m6248 / m4340 / m4310 / m10010; link the can is fixed to; body names left out of the scene
    MOT = [('shoulder motor', 1, (0.0, 0.0, Z2), (0, 1, 0), [(60.0, -76.2, -38.5), (47.0, -91.2, -76.2)], ('J2',)),
           ('elbow motor', 2, (X3, 0.0, Z3), (0, 1, 0), [(38.0, -21.6, 19.15), (30.5, 19.15, 39.15)], ('J3',)),
           ('wrist-pitch motor', 3, (X4, 0.0, Z4), (0, 1, 0), [(38.0, 0.15, 40.9), (30.5, 40.9, 60.9)], ('J4',)),
           ('wrist-yaw motor', 4, (X5, 0.0, 0.0), (0, 0, 1), [(28.5, 262.7, 317.7)], ('J5',)),
           ('wrist-roll motor', 5, (0.0, 0.0, zr), (1, 0, 0), [(28.5, 631.25, 678.8)], ('J6',))]
    POSES = [('home', {}), ('elbow folded (shoulder 30, elbow -150, wrist pitch 30)', {2: 30.0, 3: -150.0, 4: 30.0}), ('wrist pitched up 85', {4: 85.0}), ('wrist pitched down -88', {4: -88.0}), ('wrist yaw 90', {5: 90.0})]
    def samples(p0, ax, segs):
        p0, ax = np.array(p0, float), np.array(ax, float); u = np.cross(ax, (0.3, 0.5, 0.81)); u /= np.linalg.norm(u); v = np.cross(ax, u); Pp, Nn = [], []
        for r, a0, a1 in segs:
            for a in np.arange(a0 + 2.0, a1 - 1.9, 4.0):
                for th in np.radians(np.arange(0, 360, 6.0)):
                    n = u * math.cos(th) + v * math.sin(th); Pp.append(p0 + ax * a + n * r); Nn.append(n)
        return np.array(Pp), np.array(Nn), ax
    def scene(covers, q, skip):
        X = []
        for bn, (b_, bl, kind) in BOD.items():
            if bn in skip: continue
            c = cloud(bn, b_, 2.0)
            if len(c): R, t = fk(bl, q); X.append(c @ R.T + t)
        for cn, (c_, cl) in covers.items():
            c = cloud('%s|%s' % (id(covers), cn), c_, 2.0)
            if len(c): R, t = fk(cl, q); X.append(c @ R.T + t)
        return cKDTree(np.vstack(X))
    S = np.arange(3.0, 180.0, 1.5)
    sets = [('first folder ' + os.path.basename(SRC), COV)] + ([('second folder ' + os.path.basename(SRC2), load_set(SRC2))] if SRC2 else []) + [('no covers at all', {})]
    P_('\nTABLE 5  share of each motor can\'s side surface that is open to view (0 % = fully covered). Rays: the surface normal + 4 at 35 deg; blocked within 1.3 mm of any body.')
    for pn, q in POSES:
        P_('  pose: ' + pn)
        for label, covers in sets:
            row = {}; tr = scene(covers, q, ())      # the cans stay in the scene: a ray starts 3 mm off its own can and leaves it
            for mn, ml, p0, ax, segs, skip in MOT:
                Pp, Nn, axv = samples(p0, ax, segs); R, t = fk(ml, q); Pw = Pp @ R.T + t; Nw = Nn @ R.T; aw = R @ axv; open_ = 0; tot = 0
                for k_ in range(5):
                    if k_ == 0: D_ = Nw
                    else:
                        tng = np.cross(aw, Nw) if k_ in (1, 2) else np.tile(aw, (len(Nw), 1)); sg = 1.0 if k_ in (1, 3) else -1.0
                        D_ = Nw * math.cos(math.radians(35)) + sg * tng * math.sin(math.radians(35))
                    Q_ = (Pw[:, None, :] + D_[:, None, :] * S[None, :, None]).reshape(-1, 3); d, _ = tr.query(Q_, distance_upper_bound=1.3)
                    blocked = np.isfinite(d).reshape(len(Pw), len(S)).any(axis=1); open_ += int((~blocked).sum()); tot += len(Pw)
                row[mn] = round(100.0 * open_ / max(1, tot), 1)
            RES['t5'].append(dict(pose=pn, covers=label, open_percent=row))
            P_('    %-28s ' % label + '  '.join('%s %5.1f %%' % (k, v) for k, v in row.items()))

step_('table 1 same link', table1)
step_('table 2 moving pairs', table2)
step_('table 3 covers at wrist pitch +90', table3)
step_('table 4 cables', table4)
json.dump(RES, open(os.path.join(SRC, 'sweep69.json'), 'w'), indent=1, default=str)
step_('table 5 motor exposure', table5)
json.dump(RES, open(os.path.join(SRC, 'sweep69.json'), 'w'), indent=1, default=str)
P_('\nSWEEP69 SUMMARY for', os.path.basename(SRC))
for k, t in (('t1_pass', 'TABLE 1 same-link overlap'), ('t2_pass', 'TABLE 2 moving clearance >= %.1f' % NEED), ('t3_pass', 'TABLE 3 covers at wrist pitch +90'), ('t4_pass', 'TABLE 4 cables >= %.1f' % NEEDC)):
    P_('  %-40s %s' % (t, 'not run' if k not in RES else ('PASS' if RES[k] else 'FAIL')))
P_('  steps that crashed:', RES['errors'] or 'none')
P_('SWEEP69 done', round(time.time() - t0), 's')
