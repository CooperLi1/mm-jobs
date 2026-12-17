"""Job 60: cover-to-cover gaps round the NEW forearm bottom skin (soap_forearm.py rev 12 checks the forearm halves against the arm's metal only, not against the
other printed covers). Point clouds, numpy + cKDTree; the arm's joint transforms come from cable_screen.py's fk (as the cover scripts use it).
NEW in job 60, never ran: crashes may be fixed freely (no dimension of a cover is in here). It builds nothing; it prints COVERGAP rows and one last line.
Rows (need 2.0 between parts that move against each other; sampling 1.0 mm, so a row within 0.7 of its need is to be read as 'check exactly'):
  A  upper-arm band halves + rear strap / shield (link 2) against the forearm halves over the whole elbow range incl. 1 deg overshoot each end
  B  shoulder covers (link 1) against the forearm halves over shoulder pitch x elbow
  C  fork-leg covers (link 4) and wrist-head covers (link 5) against the forearm halves over wrist pitch (and wrist yaw for the head covers)
Each row is given twice: against the whole forearm cover, and against its new floor only (cover points with x 350..401 and z < 247.5 in the forearm's own frame).
Run: python3 -u covergap60.py <src out/soap>      (must sit in cad/v2_arm/arm_covers)"""
import os, sys, io, time, itertools, contextlib
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); src = sys.argv[1]; t0 = time.time()
ARM = os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'arm_v2b.py'))
os.environ['LIB'] = '1'; g = {'__file__': ARM, '__name__': 'arm_lib'}
try: exec(compile(open(ARM).read(), ARM, 'exec'), g)
except SystemExit: pass
cq = g['cq']; posed_one = g['posed_one']
cs_src = open(os.path.join(HERE, 'cable_screen.py')).read(); cs_src = cs_src[:cs_src.index('def gap(')]
cs = {'__name__': 'cs', '__file__': os.path.join(HERE, 'cable_screen.py')}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(cs_src, 'cable_screen.py', 'exec'), cs)
fk = cs['fk']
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
# FK self-test: the numpy transform must put a forearm point where the CAD transform puts it
F3 = [load('CV3_out'), load('CV3_in')]
if None in F3: print('COVERGAP60 not run: forearm halves missing'); sys.exit(2)
X3 = np.vstack([pts(s_) for s_ in F3]); FL = (X3[:, 0] > 350.0) & (X3[:, 0] < 401.0) & (X3[:, 2] < 247.5); print('forearm cover points', len(X3), 'of them new floor zone', int(FL.sum()), flush=True)
qt = {2: 40.0, 3: -70.0}; bb = posed_one(F3[0], 3, qt).BoundingBox(); R3, t3 = fk(3, qt); Xp = pts(F3[0], 2.0) @ R3.T + t3
fk_err = max(abs(Xp[:, 0].min() - bb.xmin), abs(Xp[:, 0].max() - bb.xmax), abs(Xp[:, 2].min() - bb.zmin), abs(Xp[:, 2].max() - bb.zmax), abs(Xp[:, 1].min() - bb.ymin), abs(Xp[:, 1].max() - bb.ymax))
FK_OK = bool(fk_err < 0.3); print('FK self-test: numpy fk against posed_one at', qt, 'bounding-box difference', round(float(fk_err), 3), 'ok', FK_OK, flush=True)
T3 = cKDTree(X3); TF = cKDTree(X3[FL]) if FL.any() else None
NEED = 2.0; ROWS = []
def row(tag, nm, li, grids):
    s_ = load(nm)
    if s_ is None: ROWS.append((tag, nm, None, None)); return
    X = pts(s_); best = (1e9, None); bestf = (1e9, None); n = 0
    js = sorted(grids)
    for combo in itertools.product(*[grids[j] for j in js]):
        q = {j: float(v) for j, v in zip(js, combo)}; n += 1
        Rn, tn = fk(li, q); R3, t3 = fk(3, q); Xh = ((X @ Rn.T + tn) - t3) @ R3
        d, _ = T3.query(Xh, distance_upper_bound=25.0); dm = float(d.min())
        if dm < best[0]: best = (dm, q)
        if TF is not None:
            d, _ = TF.query(Xh, distance_upper_bound=25.0); dm = float(d.min())
            if dm < bestf[0]: bestf = (dm, q)
    fmt = lambda b: ('%.2f at %s' % (b[0], b[1])) if np.isfinite(b[0]) and b[0] < 1e8 else 'over 25'
    ok = bool(best[0] >= NEED); okf = bool(bestf[0] >= NEED)
    print('COVERGAP %s %-20s poses %4d | whole forearm cover: %s ok %s | new floor only: %s ok %s' % (tag, nm, n, fmt(best), ok, fmt(bestf), okf), flush=True); ROWS.append((tag, nm, best[0], bestf[0]))
Q3A = np.r_[np.arange(-182.5, 6.01, 0.5)]
for nm in ('CV2_in', 'CV2_out', 'CV2_knuckle_shield', 'CV2_knuckle'): row('A', nm, 2, {3: Q3A})
Q2B = np.arange(-10.0, 186.01, 7.0); Q3B = np.r_[np.arange(-181.5, 5.01, 6.0), 5.0]
for nm in ('CV1_hub', 'CV1_front', 'CV1_rear', 'CV1_cheek'): row('B', nm, 1, {2: Q2B, 3: Q3B})
Q4C = np.r_[np.arange(-89.0, 86.01, 2.5), 86.0]
for nm in ('CV4_in', 'CV4_out'): row('C', nm, 4, {4: Q4C})
Q4D = np.r_[np.arange(-89.0, 86.01, 7.0), 86.0]; Q5D = np.arange(-90.0, 90.01, 15.0)
for nm in ('CV5_L', 'CV5_R'): row('C', nm, 5, {4: Q4D, 5: Q5D})
have = [r for r in ROWS if r[2] is not None]; low = [(r[0], r[1], round(r[2], 2)) for r in have if r[2] < NEED]; lowf = [(r[0], r[1], round(r[3], 2)) for r in have if r[3] < NEED]
print('COVERGAP60 rows', len(have), 'missing', [r[1] for r in ROWS if r[2] is None], '| fk_ok', FK_OK, '| under 2 against the whole forearm cover:', low, '| under 2 against the new floor:', lowf,
      '| new_floor_ge_2', bool(FK_OK and have and not lowf), '|', round(time.time() - t0), 's', flush=True)
