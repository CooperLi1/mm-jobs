"""Job 66 copy of covergap61.py (names changed; + the FOLDLOW switch, see fw_all). Job 61: cover-to-cover gaps between the forearm cover (CV3_out / CV3_in) and every other printed cover, with the FIRMWARE RULE applied (covergap60.py had none: its two
low rows, 0.07 / 0.01, were at forbidden poses, and the smallest gap over ALLOWED poses was printed nowhere: Astra 4, independent review 1; K-FWRULES1).
Point clouds find the place (numpy + cKDTree; joint transforms = cable_screen.py's fk); every LEGAL row under NEED + 1.0 is then refined on a 1 deg local grid and measured
EXACTLY (OCC distance between the two posed solids). It builds nothing. Check-only: crashes may be fixed freely.
Rows (need 2.0 between parts that move against each other):
  A  upper-arm band halves + rear strap / shield (link 2) against the forearm halves over the elbow range incl. 1 deg overshoot each end
  B  shoulder covers (link 1) against the forearm halves over shoulder pitch x elbow, incl. the rule boundaries (elbow -155 / -175 with shoulder 120 / 130)
  C  fork-leg covers (link 4) and wrist-head covers (link 5) against the forearm halves over wrist pitch (and wrist yaw for the head covers)
Legal / forbidden: fw_all below is the expression of soap_wrist.py (line 297) / soap_upperarm.py fw_ok. A pose of two links counts as LEGAL when the joints that do not move
the pair can be set so that the rule allows it: shoulder 186 where the pair does not depend on it, and the WRIST at a feasible angle: q4 = 30 when the elbow is folded
below -140 (the rule forbids q4 < 30 there), else 0; q5 = q6 = 0. Each row prints the LEGAL and the FORBIDDEN minimum separately, against the whole forearm cover and against
its new floor (cover points with x 350..401 and z < 247.5 in the forearm's own frame). Overshoot poses (1 deg past a soft limit) are legal for this purpose and tagged.
Run: python3 -u covergap66.py <src out/soap>      (must sit in cad/v2_arm/arm_covers)"""
import os, sys, io, time, itertools, contextlib
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); src = sys.argv[1]; t0 = time.time()
ARM = os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'arm_v2b.py'))
os.environ['LIB'] = '1'; g = {'__file__': ARM, '__name__': 'arm_lib'}
try: exec(compile(open(ARM).read(), ARM, 'exec'), g)
except SystemExit: pass
cq = g['cq']; posed_one = g['posed_one']; dist = g['dist']
cs_src = open(os.path.join(HERE, 'cable_screen.py')).read(); cs_src = cs_src[:cs_src.index('def gap(')]
cs = {'__name__': 'cs', '__file__': os.path.join(HERE, 'cable_screen.py')}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(cs_src, 'cable_screen.py', 'exec'), cs)
fk = cs['fk']
# job 66 (coordinator 12-16 night, CHECK ONLY): proposed firmware rule V2-FOLDLOW = no elbow under -140 while the shoulder is under 15. Env FOLDLOW='-140,15' (default) / 'off' (= job 61).
# soap_wrist.py fw_all does NOT have this rule yet; the other six conditions are unchanged. A row whose pose has no shoulder angle passes 186, so the rule does not touch it.
# job 67 (coordinator 12-17): the two numbers are named constants from env, FOLDLOW_Q3 (elbow, default -140) and FOLDLOW_Q2 (shoulder, default 15); FOLDLOW=off still switches the rule off and the
# job 66 form FOLDLOW='a,b' still works when neither new variable is set. The arm owner may move the shoulder number to 25: a stricter rule only removes poses.
FOLDLOW_Q3 = float(os.environ.get('FOLDLOW_Q3', '-140')); FOLDLOW_Q2 = float(os.environ.get('FOLDLOW_Q2', '15')); _fl = os.environ.get('FOLDLOW', 'on').strip().lower()
if ',' in _fl and 'FOLDLOW_Q3' not in os.environ and 'FOLDLOW_Q2' not in os.environ: FOLDLOW_Q3, FOLDLOW_Q2 = [float(v_) for v_ in _fl.split(',')][:2]
FOLDLOW = None if _fl in ('off', '0', '', 'none') else (FOLDLOW_Q3, FOLDLOW_Q2)
print('FOLDLOW constants: FOLDLOW_Q3 %g (elbow), FOLDLOW_Q2 %g (shoulder)' % (FOLDLOW_Q3, FOLDLOW_Q2), flush=True)
print('FOLDLOW rule:', FOLDLOW, flush=True)
def fw_all(q2, q3, q4, q5=0.0, q6=0.0):
    """firmware coupled limits: the same expression as soap_wrist.py fw_all / soap_upperarm.py fw_ok (K-FWRULES1)"""
    return not ((q3 < -155 and q2 < 120) or (q3 < -175 and q2 < 130) or (q3 < -140 and q4 < 30) or (q3 < -105 and (q4 < 0 or abs(q5) > 60)) or (abs(q5) >= 40 and q4 < -30) or (q5 < -88 and 75 <= q6 <= 110) or (FOLDLOW is not None and q3 < FOLDLOW[0] and q2 < FOLDLOW[1]))
def legal(q):
    """q = the joints of the row. Missing joints are set feasibly: q2 186, q3 0, q4 30 if the elbow is under -140 else 0, q5 = q6 = 0"""
    q3 = q.get(3, 0.0); q4 = q.get(4, 30.0 if q3 < -140.0 else 0.0)
    return bool(fw_all(q.get(2, 186.0), q3, q4, q.get(5, 0.0), q.get(6, 0.0)))
RNG = np.random.default_rng(5)
def pts(shape, h=1.0, tol=0.2):
    v, tri = shape.tessellate(tol); V = np.array([[p.x, p.y, p.z] for p in v]); F = np.array(tri, int)
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; ar = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1); n = np.maximum(1, np.ceil(ar / (h * h)).astype(int))
    idx = np.repeat(np.arange(len(F)), n); r1 = RNG.random(len(idx)); r2 = RNG.random(len(idx)); m = r1 + r2 > 1; r1[m] = 1 - r1[m]; r2[m] = 1 - r2[m]
    return np.vstack([V, a[idx] + r1[:, None] * (b[idx] - a[idx]) + r2[:, None] * (c[idx] - a[idx])])
def load(nm):
    p = os.path.join(src, nm + '.step')
    if not os.path.exists(p): print('MISSING', nm, flush=True); return None
    return cq.importers.importStep(p).val()
F3N = ('CV3_out', 'CV3_in'); F3 = [load(n_) for n_ in F3N]
if None in F3: print('COVERGAP66 not run: forearm halves missing'); sys.exit(2)
X3 = np.vstack([pts(s_) for s_ in F3]); FL = (X3[:, 0] > 350.0) & (X3[:, 0] < 401.0) & (X3[:, 2] < 247.5); print('forearm cover points', len(X3), 'of them new floor zone', int(FL.sum()), flush=True)
qt = {2: 40.0, 3: -70.0}; bb = posed_one(F3[0], 3, qt).BoundingBox(); R3, t3 = fk(3, qt); Xp = pts(F3[0], 2.0) @ R3.T + t3
fk_err = max(abs(Xp[:, 0].min() - bb.xmin), abs(Xp[:, 0].max() - bb.xmax), abs(Xp[:, 2].min() - bb.zmin), abs(Xp[:, 2].max() - bb.zmax), abs(Xp[:, 1].min() - bb.ymin), abs(Xp[:, 1].max() - bb.ymax))
FK_OK = bool(fk_err < 0.3); print('FK self-test: numpy fk against posed_one at', qt, 'bounding-box difference', round(float(fk_err), 3), 'ok', FK_OK, flush=True)
_fwt = [legal({2: 4.0, 3: -181.5}), legal({2: -10.0, 3: -181.5}), legal({2: 130.0, 3: -181.5}), legal({2: 120.0, 3: -160.0}), legal({2: 119.0, 3: -160.0}), legal({3: -181.5}), legal({4: -89.0}), legal({4: -40.0, 5: 45.0})]
_fwt += [legal({2: FOLDLOW_Q2 - 15.0, 3: FOLDLOW_Q3 - 10.0}), legal({2: FOLDLOW_Q2, 3: FOLDLOW_Q3 - 10.0}), legal({2: FOLDLOW_Q2 - 15.0, 3: FOLDLOW_Q3})]   # job 67: from the named constants (defaults: (0, -150), (15, -150), (0, -140) as job 66); holds for FOLDLOW_Q2 up to 119 and FOLDLOW_Q3 -140 .. -145   # job 66: FOLDLOW (forbidden / legal on the shoulder boundary / legal on the elbow boundary)
FW_OK = _fwt == [False, False, True, True, False, True, True, False, FOLDLOW is None, True, True]; print('firmware rule self-test (job 60 minima {2: 4, 3: -181.5} and {2: -10, 3: -181.5} must be FORBIDDEN):', _fwt, 'ok', FW_OK, flush=True)
T3 = cKDTree(X3); TF = cKDTree(X3[FL]) if FL.any() else None; B3LO, B3HI = X3.min(0), X3.max(0)
NEED = 2.0; XWIN = 1.0; CAP = 25.0; ROWS = []
def gap_at(X, li, q, tree=None):
    Rn, tn = fk(li, q); R3_, t3_ = fk(3, q); Xh = ((X @ Rn.T + tn) - t3_) @ R3_
    m = np.all((Xh > B3LO - CAP) & (Xh < B3HI + CAP), axis=1)
    if not m.any(): return 1e9
    d, _ = (tree if tree is not None else T3).query(Xh[m], distance_upper_bound=CAP); return float(d.min())
def exact(s_, li, q):
    """exact OCC distance between the posed neighbour and each posed forearm half"""
    try:
        b_ = posed_one(s_, li, q); return {n_: round(float(dist(b_, posed_one(f_, 3, q))), 3) for n_, f_ in zip(F3N, F3)}
    except Exception as e: return 'failed: %s' % str(e)[:80]
def fmt(b): return ('%.2f at %s' % (b[0], b[1])) if b[1] is not None and b[0] < 1e8 else 'over %g' % CAP
def row(tag, nm, li, grids, over=None):
    """over = {joint: (soft lo, soft hi)}: a pose outside is an overshoot pose (legal here, tagged)"""
    s_ = load(nm)
    if s_ is None: ROWS.append(dict(tag=tag, nm=nm, missing=True)); return
    Xc = pts(s_, 1.5); X = pts(s_, 1.0); js = sorted(grids); B = {(a, b): (1e9, None) for a in ('legal', 'forbidden') for b in ('whole', 'floor')}; n = {'legal': 0, 'forbidden': 0}
    for combo in itertools.product(*[grids[j] for j in js]):
        q = {j: float(v) for j, v in zip(js, combo)}; kl = 'legal' if legal(q) else 'forbidden'; n[kl] += 1
        for kw, tr_ in (('whole', None), ('floor', TF)):
            if kw == 'floor' and TF is None: continue
            dm = gap_at(Xc, li, q, tr_)
            if dm < B[(kl, kw)][0]: B[(kl, kw)] = (dm, q)
    e = dict(tag=tag, nm=nm, poses=n, coarse={'%s_%s' % k: (round(v[0], 2) if v[1] is not None else None, v[1]) for k, v in B.items()})
    # LEGAL rows: local 1 deg refinement round the coarse worst pose (legal poses only), then the exact solid distance there
    for kw, tr_ in (('whole', None), ('floor', TF)):
        b0 = B[('legal', kw)]
        if kw == 'floor' and TF is None: e['legal_floor'] = dict(sampled=None, q=None, gated=99.0, exact=None); continue
        if b0[1] is None or b0[0] >= NEED + XWIN + 0.8: e['legal_' + kw] = dict(sampled=round(b0[0], 2) if b0[1] is not None else None, q=b0[1], gated=round(b0[0], 2) if b0[1] is not None else 99.0, exact=None); continue
        best = (gap_at(X, li, b0[1], tr_), b0[1])
        for combo in itertools.product(*[[b0[1][j] + d_ for d_ in (-4.0, -3.0, -2.0, -1.0, -0.5, 0.0, 0.5, 1.0, 2.0, 3.0, 4.0)] for j in js]):
            q = {j: float(v) for j, v in zip(js, combo)}
            if any(v < min(grids[j]) - 1e-9 or v > max(grids[j]) + 1e-9 for j, v in q.items()) or not legal(q): continue
            dm = gap_at(X, li, q, tr_)
            if dm < best[0]: best = (dm, q)
        ex = exact(s_, li, best[1]) if kw == 'whole' else None
        gated = min(ex.values()) if isinstance(ex, dict) else best[0]
        e['legal_' + kw] = dict(sampled=round(best[0], 2), q=best[1], exact=ex, gated=round(gated, 3) if kw == 'whole' else round(best[0], 2), overshoot=bool(over and any(best[1].get(j, 0.0) < lo - 1e-9 or best[1].get(j, 0.0) > hi + 1e-9 for j, (lo, hi) in over.items())))
    fb = B[('forbidden', 'whole')]; e['forbidden_whole'] = dict(sampled=round(fb[0], 2) if fb[1] is not None else None, q=fb[1]); fbf = B[('forbidden', 'floor')]
    lw, lf = e['legal_whole'], e['legal_floor'] if 'legal_floor' in e else dict(gated=99.0, q=None, sampled=None)
    e['ok_legal'] = bool(lw['gated'] >= NEED - 1e-3); e['ok_floor'] = bool(lf['gated'] >= NEED - 1e-3)
    print('COVERGAP %s %-20s poses legal %4d forbidden %4d | LEGAL min, whole forearm cover: sampled %s, exact %s, gated %s%s ok %s | LEGAL min, new floor only: %s ok %s | FORBIDDEN min (not gated), whole: %s, floor: %s'
          % (tag, nm, n['legal'], n['forbidden'], fmt((lw['sampled'] if lw['sampled'] is not None else 1e9, lw['q'])), lw.get('exact'), lw['gated'], ' (overshoot pose)' if lw.get('overshoot') else '', e['ok_legal'],
             fmt((lf['sampled'] if lf.get('sampled') is not None else 1e9, lf.get('q'))), e['ok_floor'], fmt(fb), fmt(fbf)), flush=True)
    ROWS.append(e)
def grid(lo, hi, step, extra=()): return np.unique(np.round(np.r_[np.arange(lo, hi + 1e-6, step), hi, np.array(extra, float)], 3))
Q3A = grid(-182.5, 6.0, 0.5)
for nm in ('CV2_in', 'CV2_out', 'CV2_knuckle_shield', 'CV2_knuckle'): row('A', nm, 2, {3: Q3A}, over={3: (-181.5, 5.0)})
Q2B = grid(-10.0, 186.0, 4.0, (0.0, 119.9, 120.0, 129.9, 130.0)); Q3B = grid(-181.5, 5.0, 3.0, (-175.1, -175.0, -155.1, -155.0, -140.1, -140.0, 0.0))
for nm in ('CV1_hub', 'CV1_front', 'CV1_rear', 'CV1_cheek'): row('B', nm, 1, {2: Q2B, 3: Q3B})
Q4C = grid(-89.0, 86.0, 2.5, (-88.0, 85.0, 0.0, -30.0))
for nm in ('CV4_in', 'CV4_out'): row('C', nm, 4, {4: Q4C}, over={4: (-88.0, 85.0)})
Q4D = grid(-89.0, 86.0, 7.0, (-88.0, 85.0, 0.0, -30.1, -30.0)); Q5D = grid(-90.0, 90.0, 15.0, (-40.0, 40.0, -39.9, 39.9))
for nm in ('CV5_L', 'CV5_R'): row('C', nm, 5, {4: Q4D, 5: Q5D}, over={4: (-88.0, 85.0)})
have = [r for r in ROWS if not r.get('missing')]
low = [(r['tag'], r['nm'], r['legal_whole']['gated'], r['legal_whole']['q']) for r in have if not r['ok_legal']]; lowf = [(r['tag'], r['nm'], r['legal_floor']['gated']) for r in have if not r['ok_floor']]
fbl = [(r['tag'], r['nm'], r['forbidden_whole']['sampled']) for r in have if r['forbidden_whole']['sampled'] is not None and r['forbidden_whole']['sampled'] < NEED]
nox = [(r['tag'], r['nm']) for r in have if r['legal_whole'].get('sampled') is not None and r['legal_whole']['sampled'] < NEED + XWIN and not isinstance(r['legal_whole'].get('exact'), dict)]
print('COVERGAP66 rows', len(have), 'missing', [r['nm'] for r in ROWS if r.get('missing')], '| fk_ok', FK_OK, '| fw_selftest_ok', FW_OK, '| LEGAL under 2 against the whole forearm cover (exact where taken):', low,
      '| LEGAL under 2 against the new floor:', lowf, '| legal rows under 3 WITHOUT an exact value:', nox, '| FORBIDDEN-pose rows under 2 (reported, not gated):', fbl,
      '| legal_ge_2', bool(FK_OK and FW_OK and have and not low and not lowf and not nox and not [r for r in ROWS if r.get('missing')]), '|', round(time.time() - t0), 's', flush=True)
