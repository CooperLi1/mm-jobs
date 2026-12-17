"""Job 66 copy of shieldfold61.py (names changed; + the FOLDLOW switch, see fw_all). Job 61, CHECK ONLY (builds nothing, edits nothing): the shoulder shield (CV2_knuckle_shield, job 57 STEP, strap + round plate; link 2) against everything that folds
onto it. Why: soap_shoulder2.py's fold row puts link 3 at q4 = 0 and then drops every pose the firmware rule forbids, so for link 3 every elbow angle under -140 was
skipped (the rule wants q4 >= 30 there); it ran against the older band and forearm covers, with the wrist covers absent, q6 = 0 only, and its cable row left out the
link-0 rise leads (Astra 5, independent review 6). soap_shoulder2.py is not edited.
Rows (point clouds, 1.0 / 1.5 mm; numpy + cKDTree; joint transforms = cable_screen.py's fk, self-tested against posed_one):
  S  static, same link: the shield against the band halves of THIS job (CV2_in / CV2_out) and the upper arm's own metal: need 1.2 (K-PAIRCHK1)
  F3 link 3 (forearm metal, motors, screws + CV3_out / CV3_in of this job) over the elbow range -181.5 .. +5 in 1.5 deg steps + the rule boundaries. Link 3 against a
     link-2 part depends on the elbow only; every elbow angle is legal for some shoulder / wrist pose (q2 186, q4 30 when the elbow is under -140): nothing is dropped
  F4 links 4 / 5 / 6 (wrist metal, gripper + CV4_in / CV4_out / CV5_L / CV5_R from job 54) over elbow x wrist pitch x wrist yaw x wrist roll, LEGAL poses only
     (fw_all, the expression of soap_wrist.py; q2 186), forbidden-pose minima reported apart. Need 2
  C  cables of links 0 .. 4 incl. the four link-0 rise leads (over base yaw x shoulder pitch), surface distance, need 3; legal and forbidden poses apart
A row within 0.7 of its need is measured exactly (OCC distance of the posed solids) where both solids exist.
Run: python3 -u shieldfold66.py <src out/soap>      (must sit in cad/v2_arm/arm_covers). Exit 0 all rows ok, 2 a row under its need or missing."""
import os, sys, io, time, math, itertools, contextlib
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); src = sys.argv[1]; t0 = time.time()
ARM = os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'arm_v2b.py'))
os.environ['LIB'] = '1'; g = {'__file__': ARM, '__name__': 'arm_lib'}
try: exec(compile(open(ARM).read(), ARM, 'exec'), g)
except SystemExit: pass
cq = g['cq']; P = g['P']; posed_one = g['posed_one']; dist = g['dist']
cs_src = open(os.path.join(HERE, 'cable_screen.py')).read(); cs_src = cs_src[:cs_src.index('def gap(')]
cs = {'__name__': 'cs', '__file__': os.path.join(HERE, 'cable_screen.py')}
try:
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(cs_src, 'cable_screen.py', 'exec'), cs)
    fk = cs['fk']; CS_ERR = None
except Exception as e: CS_ERR = repr(e)[:160]; fk = None
if fk is None: print('SHIELDFOLD66 not run: cable_screen.py did not load (%s)' % CS_ERR, flush=True); sys.exit(2)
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
RNG = np.random.default_rng(7)
def pts(shape, h=1.0, tol=0.1):
    v, tri = shape.tessellate(tol, 0.2); V = np.array([[p.x, p.y, p.z] for p in v], float).reshape(-1, 3); F = np.array(tri, int).reshape(-1, 3)
    if len(F) == 0: return V
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; ar = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1); n = np.minimum(np.ceil(ar / (h * h)).astype(int), 20000)
    idx = np.repeat(np.arange(len(F)), n); r1 = RNG.random(len(idx)); r2 = RNG.random(len(idx)); m = r1 + r2 > 1; r1[m] = 1 - r1[m]; r2[m] = 1 - r2[m]
    return np.vstack([V, a[idx] + r1[:, None] * (b[idx] - a[idx]) + r2[:, None] * (c[idx] - a[idx])])
MISSING = []
def load(nm):
    p = os.path.join(src, nm + '.step')
    if not os.path.exists(p): print('  !! MISSING input', nm, flush=True); MISSING.append(nm); return None
    s_ = cq.importers.importStep(p).val(); b = s_.BoundingBox(); print('  input', nm, 'bbox', [round(v, 1) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)], flush=True); return s_
SH = load('CV2_knuckle_shield')
if SH is None: print('SHIELDFOLD66 not run: shield STEP missing', flush=True); sys.exit(2)
SP = pts(SH, 0.5, 0.03); TREE = cKDTree(SP); BLO, BHI = SP.min(0), SP.max(0); print('shield points', len(SP), 'bbox', BLO.round(1), BHI.round(1), flush=True)
qt = {2: 40.0, 3: -70.0}; bb = posed_one(SH, 2, qt).BoundingBox(); R2_, t2_ = fk(2, qt); Xp = SP @ R2_.T + t2_
fk_err = max(abs(Xp[:, 0].min() - bb.xmin), abs(Xp[:, 0].max() - bb.xmax), abs(Xp[:, 2].min() - bb.zmin), abs(Xp[:, 2].max() - bb.zmax), abs(Xp[:, 1].min() - bb.ymin), abs(Xp[:, 1].max() - bb.ymax))
FK_OK = bool(fk_err < 0.3); print('FK self-test: numpy fk against posed_one at', qt, 'bounding-box difference', round(float(fk_err), 3), 'ok', FK_OK, flush=True)
def rel2(X, li, q):
    """points of link li (home coordinates) at pose q, seen from the upper arm (link 2), in the upper arm's home coordinates"""
    R_, o_ = fk(li, q); R2, o2 = fk(2, q); return ((X @ R_.T + o_) - o2) @ R2
def near(Q, cap=10.0):
    m = np.all((Q > BLO - cap) & (Q < BHI + cap), axis=1)
    if not m.any(): return None
    d, i = TREE.query(Q[m], distance_upper_bound=cap); j = int(np.argmin(d))
    if not np.isfinite(d[j]): return None
    return float(d[j]), Q[m][j], SP[i[j]]
def r1(p): return [round(float(c), 1) for c in p]
def exact(s_, li, q):
    try: return round(float(dist(posed_one(s_, li, q), posed_one(SH, 2, q))), 3)
    except Exception as e: return 'failed: %s' % str(e)[:60]
# ---- bodies
NB = {}
for k, (s_, li, kind) in P.items():
    if kind == 'cover' or k in ('CV_SH', 'CV_UAR') or k.startswith('h_CVsk'): continue     # arm_v2b's cover placeholders and placeholder cover screws: the real covers are loaded below
    if li < 2: continue
    NB[k] = (pts(s_, 1.0 if li <= 3 else 1.5), li, kind, s_)
for nm, li in (('CV2_in', 2), ('CV2_out', 2), ('CV3_out', 3), ('CV3_in', 3), ('CV4_in', 4), ('CV4_out', 4), ('CV5_L', 5), ('CV5_R', 5)):
    s_ = load(nm)
    if s_ is not None: NB[nm] = (pts(s_, 1.0, 0.05), li, 'cover', s_)
print('bodies', {li: sum(1 for v in NB.values() if v[1] == li) for li in (2, 3, 4, 5, 6)}, round(time.time() - t0), 's', flush=True)
G = {}; ROW = {}
# ---- S: static, same link (need 1.2). The strap sits ON the bar: metal rows of the bar the strap is screwed to are listed, gated only for the band covers and non-seat metal further than the strap
S = {}
for k, (X, li, kind, s_) in NB.items():
    if li != 2: continue
    r_ = near(X, 8.0)
    if r_ is not None: S[k] = dict(min=round(r_[0], 2), at=r1(r_[1]), shield_at=r1(r_[2]), kind=kind)
for k, v in sorted(S.items(), key=lambda kv: kv[1]['min'])[:12]: print('  row S', k, v, flush=True)
SB = {k: v for k, v in S.items() if k in ('CV2_in', 'CV2_out')}
for k, v in SB.items():
    if v['min'] < 1.2 + 0.7: v['exact'] = exact(NB[k][3], 2, {}); v['gated'] = v['exact'] if isinstance(v['exact'], float) else v['min']
    else: v['gated'] = v['min']
G['shield_to_band_rev12_ge_1p2'] = bool(all(k in NB for k in ('CV2_in', 'CV2_out')) and all(v['gated'] >= 1.2 - 1e-3 for v in SB.values()))
print('SHIELDFOLD S  shield against the band halves of this job, static (need 1.2; a half further than 8 away is not listed):', {k: (v['min'], v.get('exact')) for k, v in SB.items()}, '| ok', G['shield_to_band_rev12_ge_1p2'],
      '| own metal rows are listed above, not gated here (the strap is seated on the bar; soap_knuckle.py / soap_shoulder2.py gate them)', flush=True)
# ---- F3: link 3 over the whole elbow range, nothing dropped
Q3G = np.unique(np.round(np.r_[np.arange(-181.5, 5.01, 1.5), 5.0, 0.0, -105.0, -105.1, -140.0, -140.1, -155.0, -155.1, -175.0, -175.1], 3)); F3 = {}
for k, (X, li, kind, s_) in NB.items():
    if li != 3: continue
    best = None
    for q3 in Q3G:
        r_ = near(rel2(X, 3, {3: float(q3)}), 8.0)
        if r_ is not None and (best is None or r_[0] < best[0]): best = (round(r_[0], 2), float(q3), r1(r_[1]), r1(r_[2]))
    if best is not None:
        F3[k] = dict(min=best[0], q3=best[1], q4_feasible=30.0 if best[1] < -140.0 else 0.0, at=best[2], shield_at=best[3], kind=kind)
        if best[0] < 2.0 + 0.7: F3[k]['exact'] = exact(s_, 3, {3: best[1]})
        F3[k]['gated'] = F3[k]['exact'] if isinstance(F3[k].get('exact'), float) else best[0]
for k, v in sorted(F3.items(), key=lambda kv: kv[1]['min']): print('  row F3', k, v, flush=True)
_m = min(F3.items(), key=lambda kv: kv[1]['gated']) if F3 else None
G['fold_link3_ge_2'] = bool(_m is None or _m[1]['gated'] >= 2.0 - 1e-3)
print('SHIELDFOLD F3 link 3 (forearm metal + CV3 covers) against the shield, elbow -181.5 .. 5 in 1.5 deg (%d angles, none dropped; %d of them under -140, which job 57 skipped) | min %s | need 2 | ok %s'
      % (len(Q3G), int((Q3G < -140).sum()), ('nothing within 8' if _m is None else (_m[0], _m[1]['gated'], 'q3', _m[1]['q3'])), G['fold_link3_ge_2']), flush=True)
# ---- F4: links 4 / 5 / 6, legal poses (forbidden apart)
Q3W = np.unique(np.r_[np.arange(-181.5, 5.01, 3.0), 5.0, 0.0, -140.0, -140.1, -105.0, -105.1]); Q4W = (-88.0, -60.0, -30.0, 0.0, 30.0, 45.0, 60.0, 85.0); Q5W = (-90.0, -60.0, -40.0, 0.0, 40.0, 60.0, 90.0); Q6W = (-135.0, -90.0, -45.0, 0.0, 45.0, 90.0, 135.0)
F4 = {}; F4X = {}; NP = dict(legal=0, forbidden=0)
CEN = {k: (X.mean(0), float(np.linalg.norm(X - X.mean(0), axis=1).max())) for k, (X, li, kind, s_) in NB.items() if li >= 4}; SC = (BLO + BHI) / 2.0; SR = float(np.linalg.norm(BHI - BLO) / 2.0)
for q3 in Q3W:
    for q4 in Q4W:
        for q5 in Q5W:
            for q6 in Q6W:
                q = {3: float(q3), 4: float(q4), 5: float(q5), 6: float(q6)}; ok = fw_all(186.0, q3, q4, q5, q6); NP['legal' if ok else 'forbidden'] += 1
                R2, o2 = fk(2, q); FKC = {li_: fk(li_, q) for li_ in (4, 5, 6)}
                def rel2c(X_, li_): R_, o_ = FKC[li_]; return ((X_ @ R_.T + o_) - o2) @ R2
                for k, (X, li, kind, s_) in NB.items():
                    if li < 4 or (li == 4 and (q5 != 0.0 or q6 != 0.0)) or (li == 5 and q6 != 0.0): continue      # a link is swept once per pose of the joints that move it
                    c_, rad = CEN[k]
                    if np.linalg.norm(rel2c(c_[None, :], li)[0] - SC) > rad + SR + 8.0: continue
                    r_ = near(rel2c(X, li), 8.0)
                    if r_ is None: continue
                    tgt = F4 if ok else F4X
                    if k not in tgt or r_[0] < tgt[k]['min']: tgt[k] = dict(min=round(r_[0], 2), q=dict(q), at=r1(r_[1]), shield_at=r1(r_[2]), kind=kind, link=li)
for k, v in F4.items():
    if v['min'] < 2.0 + 0.7: v['exact'] = exact(NB[k][3], v['link'], v['q'])
    v['gated'] = v['exact'] if isinstance(v.get('exact'), float) else v['min']
for k, v in sorted(F4.items(), key=lambda kv: kv[1]['min']): print('  row F4 legal', k, v, flush=True)
for k, v in sorted(F4X.items(), key=lambda kv: kv[1]['min'])[:8]: print('  row F4 FORBIDDEN pose (not gated)', k, v, flush=True)
_w = min(F4.items(), key=lambda kv: kv[1]['gated']) if F4 else None
G['fold_wrist_links_ge_2'] = bool(_w is None or _w[1]['gated'] >= 2.0 - 1e-3)
print('SHIELDFOLD F4 links 4 / 5 / 6 (metal, gripper, CV4 / CV5 covers) against the shield, poses %s | LEGAL min %s | FORBIDDEN min (not gated) %s | need 2 | ok %s'
      % (NP, 'nothing within 8' if _w is None else (_w[0], _w[1]['gated'], _w[1]['q']), (min(F4X.items(), key=lambda kv: kv[1]['min'])[0], min(v['min'] for v in F4X.values())) if F4X else 'nothing within 8', G['fold_wrist_links_ge_2']), flush=True)
# ---- C: cables of links 0 .. 4, the link-0 rise leads included
CAB = {}; CABX = {}; CERR = None; NAMES = []
try:
    items, QR = cs['items'], cs['QR']; NAMES = sorted(set(str(it[0]) for it in items))
    for n_, L_, dc, xc, own in items:
        n_ = str(n_)
        if L_ > 4: continue
        js = [j for j in range(min(L_, 2) + 1, max(L_, 2) + 1) if j not in own]
        if len(js) > 2: continue
        grids = [np.unique(np.r_[0.0, np.linspace(QR[j][0], QR[j][1], 50 if j == 2 else 26 if j == 3 else 12 if j == 1 else 5)]) for j in js]; xc = np.asarray(xc, float)
        for combo in (itertools.product(*grids) if js else [()]):
            q = {int(a): float(b) for a, b in dict(own).items()}; q.update({int(j): float(v) for j, v in zip(js, combo)})
            if q.get(4, 0.0) > 85.0: continue                              # cable_screen.allowed() is NOT used: it reads a missing q4 as 0 and so drops every elbow angle under -140 for cables that do not move with the wrist
            q3_ = q.get(3, 0.0); ok = fw_all(q.get(2, 186.0) if L_ <= 2 else 186.0, q3_, q.get(4, 30.0 if (q3_ < -140.0 and 4 not in q) else 0.0), q.get(5, 0.0), q.get(6, 0.0))
            r_ = near(rel2(xc, L_, q), 14.0)
            if r_ is None: continue
            gv = round(r_[0] - dc / 2.0, 2); tgt = CAB if ok else CABX
            if n_ not in tgt or gv < tgt[n_]['min']: tgt[n_] = dict(min=gv, pose={k: round(v, 1) for k, v in q.items()}, at=r1(r_[1]), shield_at=r1(r_[2]), d=dc, link=L_)
except Exception as e: CERR = repr(e)[:160]
RISE = [n_ for n_ in NAMES if n_.startswith('rise')]
for k, v in sorted(CAB.items(), key=lambda kv: kv[1]['min']): print('  row C legal', k, v, flush=True)
for k, v in sorted(CABX.items(), key=lambda kv: kv[1]['min'])[:6]: print('  row C FORBIDDEN pose (not gated)', k, v, flush=True)
_c = min(CAB.items(), key=lambda kv: kv[1]['min']) if CAB else None
G['cables_incl_rise_leads_ge_3'] = bool(CERR is None and len(RISE) >= 4 and (_c is None or _c[1]['min'] >= 3.0 + 0.1))
print('SHIELDFOLD C  cables of links 0 .. 4 against the shield (surface distance, sampled: gated at 3 + 0.1; a cable further than 14 from the shield is not listed) | rise leads in the model: %s | rise leads within 14: %s | LEGAL min %s | error %s | ok %s'
      % (RISE, {k: v['min'] for k, v in CAB.items() if k.startswith('rise')} or 'none', 'none within 14' if _c is None else (_c[0], _c[1]['min'], _c[1]['pose']), CERR, G['cables_incl_rise_leads_ge_3']), flush=True)
# ---- K: the two strap screws (numbers of soap_knuckle.py rev 3, which builds the strap; arithmetic only, no geometry): seat = printed boss 2.0 + M4 washer 0.8, flanged M3 x 8 (7.71 .. 8.29),
# wall 4.75, seat tolerance 0.2. Hard limit for the BOTTOM screw (out/TAP_RULES.md): tip at most 1.0 past the inner face of the bottom web (a spring coil passes 2.6 away).
KS = dict(boss=2.0, washer=0.8, washer_tol=0.1, seat_tol=0.2, L=8.0, L_tol=0.29, wall=4.75, boss_r=5.0, hole_r=dict(top=1.7, bottom=2.0), plate=1.0, rim=1.0)
k_tip = round(KS['L'] + KS['L_tol'] - (KS['boss'] + KS['washer'] - KS['seat_tol']) - KS['wall'], 2); k_tip_thin = round(k_tip + KS['washer_tol'], 2); k_eng = round(min(KS['L'] - KS['L_tol'] - (KS['boss'] + KS['washer'] + KS['seat_tol']), KS['wall']), 2)
k_wall = round(KS['boss_r'] - max(KS['hole_r'].values()), 2)
G['strap_bottom_screw_tip_le_1p0'] = bool(k_tip <= 1.0 + 1e-9); G['strap_walls_ge_0p84'] = bool(min(k_wall, KS['plate'], KS['rim'], KS['boss']) >= 0.84)
print('SHIELDFOLD K  strap screws (arithmetic from soap_knuckle.py rev 3 numbers): tip past the inner face, longest screw on a seat 0.2 low: %.2f (hard limit 1.0, ok %s); the same with a washer at its thin end (0.7): %.2f = %s the limit, NOT in soap_knuckle.py\'s gate (spring coil 2.6 away: %.2f left) | engagement, shortest screw on a high seat: %.2f of the 4.75 wall | printed boss ring round the hole (no recess: the washer lies on a flat boss r 5.0): %.2f, boss height 2.0, shield plate %.1f, rim %.1f (need 0.84, ok %s; soap_shoulder2.py gates 0.8)'
      % (k_tip, G['strap_bottom_screw_tip_le_1p0'], k_tip_thin, 'OVER' if k_tip_thin > 1.0 else 'within', 2.6 - k_tip_thin, k_eng, k_wall, KS['plate'], KS['rim'], G['strap_walls_ge_0p84']), flush=True)
G['inputs_complete'] = not MISSING; G['fk_ok'] = FK_OK
print('SHIELDFOLD66', G, '| missing', MISSING, '| all_true', all(G.values()), '| False:', [k for k, v in G.items() if not v], '|', round(time.time() - t0), 's', flush=True)
sys.exit(0 if all(G.values()) else 2)
