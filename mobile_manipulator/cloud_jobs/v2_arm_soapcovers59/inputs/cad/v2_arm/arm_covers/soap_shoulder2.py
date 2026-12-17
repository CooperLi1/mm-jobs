"""soap_shoulder2.py rev 1 (2026-12-16): the SHIELD that closes the open side of the shoulder hub cover (user 12-16: "why are the covers around J2 not completed yet?").
NEVER RUN (written without a CAD kernel: ast.parse, pyflakes, numpy hand checks on the 12-12 arm clouds and the job 50 / 53 cover meshes). Notes: out/shoulder_shield_notes.md.

WHAT IT BUILDS. ONE replacement part: the rear strap of the upper arm (CV2_knuckle rev 3, loaded as built by soap_knuckle.py in the same job) with a round FLANGE fused to its
inboard edge = CV2_knuckle_shield. The flange is a 1.0 plate in the plane y -36.4 .. -35.4, concentric with the shoulder pitch axis, radius RSH, everywhere OUTSIDE the
upper-arm bar's outline (above its top, round its round rear end, below its bottom), with a 3 mm stiffening rim on its outer edge pointing outboard. It turns with the upper arm
and stands 2.1 in front of the pitch motor's end face at every pitch angle. Same two screws as the strap (K1 / K2, flanged M3 x 8 + M4 washer), same way on (from behind, +x).
Nothing else is rebuilt: soap_shoulder.py / soap_upperarm.py / soap_knuckle.py are not edited; their STEPs are loaded from out/soap.

WHY THIS AND NOT THE OTHER TWO (numbers in the notes, re-measured here where a row exists):
 - a separate plate on the band's screws: the only band screw near the joint (T06) is a locator in an open U-slot, its head already 2.15 from the hub cover's rim: no tab fits.
 - a replacement band inner half with the plate on it: that half comes off sideways (-y); a plate that covers the motor face (radius < 60.5, 2.1 in front of it) cannot move -y.
 - a plate nearer to the hub cover's rim (y -40.8): any part with y < -38.5 and radius < 60.5 + 2 is in the motor; and the strap slides on along x, through the motor's height.
 So the 6.4 gap between the flange and the hub cover's rim stays (you can see about 4 mm of the drum through it from above; the `VIEW` lines say how much).
 - the hub cover (CV1_hub) is NOT replaced: its arc already runs from 41 degrees above horizontal at the REAR over the top to 13 degrees below horizontal at the FRONT and from
   there straight down to the base (measured on the job 50 mesh; this script prints it again). The open side is the rear, where the shoulder cable loop lies on the drum
   (radius 72 .. 90, from 30 degrees above to 30 below horizontal at the rear) and the four cables from the base drum rise to it: left open.

Env: RSH (flange radius, default 74.0), XF (front end of the flange's top part, default 46.6), SW=0 (build + own rows + views only).
Run: python3 -u soap_shoulder2.py   (after soap_shoulder.py, soap_upperarm.py, soap_knuckle.py and, for the fold row, soap_forearm.py T14=1 wrote their STEPs to out/soap).
Exit: 0 all gates true, 2 a gate false, 3 not one valid solid."""
import os, sys, json, math, time, hashlib, io, contextlib, itertools
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.join(HERE, 'out', 'soap'); os.makedirs(BASE, exist_ok=True)
ARM = os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'arm_v2b.py'))
t0 = time.time(); REV = 1; SW = os.environ.get('SW', '1') != '0'
SMD5 = hashlib.md5(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:8]; print('script soap_shoulder2.py md5', SMD5, 'rev', REV, flush=True)
def log(*a): print(*a, round(time.time() - t0), 's', flush=True)
os.environ['LIB'] = '1'; g = {'__file__': ARM, '__name__': 'arm_lib'}
try: exec(compile(open(ARM).read(), ARM, 'exec'), g)
except SystemExit: pass
cq = g['cq']; P = g['P']; posed_one = g['posed_one']
MD5 = hashlib.md5(open(ARM, 'rb').read()).hexdigest()[:8]; log('arm', MD5)
RES = dict(script_md5=SMD5, rev=REV, arm=MD5); NOTES = []
def note(s): NOTES.append(s); print('NOTE', s, flush=True)
def dump(): json.dump(RES, open(os.path.join(BASE, 'soap_shoulder2.json'), 'w'), indent=1, default=str)
def armv(k, d):
    if k not in g: note('arm_v2b has no variable %s: fallback %s used' % (k, d))
    return float(g.get(k, d))
Z2 = armv('Z2', 162.2); HB = armv('HB', 44.07); WI0 = armv('wi0', -38.0)      # pitch axis height, bar half height, inboard wall outer face (the motor's end face is 0.5 behind it)
print('ARM numbers used (K-RECALLNUM1): Z2 %.2f HB %.2f wi0 %.2f' % (Z2, HB, WI0), flush=True)

# ---- flange numbers
RSH = float(os.environ.get('RSH', 74.0))   # outer radius. Base covers under the axis: radius 78.3 -> 4.3; hub cover rim radius 71.2 .. 72.0 (6.4 to the side)
TP = 1.0                                   # plate
YP0 = WI0 + 1.6; YP1 = YP0 + TP            # plate y -36.4 .. -35.4: the strap's inboard edge is -36.4; motor end face -38.5 -> 2.1
RIN = HB + 1.23 + 0.4                      # inner edge 45.70: 0.4 into the strap's 0.8 wall (strap inner radius HB + 1.23 = 45.30, outer 46.10) so the two fuse
XF = float(os.environ.get('XF', 46.6))     # front end of the top part: the band outer half's top skin starts at x 48.0 -> 1.4
RIMW = 1.0; RIMH = 3.0                     # rim on the outer edge, pointing outboard (+y): y -35.4 .. -32.4
RES['numbers'] = dict(RSH=RSH, TP=TP, YP0=YP0, YP1=YP1, RIN=RIN, XF=XF, RIMW=RIMW, RIMH=RIMH)
print('SHIELD numbers', json.dumps(RES['numbers']), flush=True)
V = cq.Vector
def box(x0, x1, y0, y1, z0, z1): return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))
def ycyl(r, y0, y1): return cq.Solid.makeCylinder(r, y1 - y0, V(0.0, y0, Z2), V(0, 1, 0))
def region(s, y0, y1):
    """keep of s what is outside the bar's outline: outside radius RIN, and ahead of the axis only above / below the strap's tongues; the top part ends at XF"""
    s = s.cut(ycyl(RIN, y0 - 1.0, y1 + 1.0)).cut(box(0.0, RSH + 5.0, y0 - 1.0, y1 + 1.0, Z2 - RIN, Z2 + RIN))
    return s.cut(box(XF, RSH + 5.0, y0 - 1.0, y1 + 1.0, Z2, Z2 + RSH + 5.0))
plate = region(ycyl(RSH, YP0, YP1), YP0, YP1)
rim = region(ycyl(RSH, YP1 - 0.05, YP1 + RIMH).cut(ycyl(RSH - RIMW, YP1 - 1.0, YP1 + RIMH + 1.0)), YP1 - 0.05, YP1 + RIMH)
flange = plate.fuse(rim).clean()

def bbl(b): return [round(v_, 2) for v_ in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)]
def meshvol(s, tol=0.005, ang=0.05):
    vs, ts = s.tessellate(tol, ang); v = np.array([(p.x, p.y, p.z) for p in vs], float); t = np.array(ts, int)
    return float(np.einsum('ij,ij->i', v[t[:, 0]], np.cross(v[t[:, 1]], v[t[:, 2]])).sum() / 6.0)
def tolmax(s):
    try:
        from OCP.BRep import BRep_Tool
        return round(max([BRep_Tool.Tolerance_s(x.wrapped) for x in s.Vertices()] + [BRep_Tool.Tolerance_s(x.wrapped) for x in s.Edges()] + [BRep_Tool.Tolerance_s(x.wrapped) for x in s.Faces()]), 6)
    except Exception as e: return 'failed: ' + str(e)[:60]
INPUTS = {}; MISSING = []
def opt(name, need=True):
    path = os.path.join(BASE, name + '.step')
    if not os.path.exists(path):
        print('  %s input:' % ('!! MISSING' if need else 'optional, absent'), name, flush=True)
        if need: MISSING.append(name)
        return None
    s_ = cq.importers.importStep(path).val(); INPUTS[name] = dict(md5=hashlib.md5(open(path, 'rb').read()).hexdigest()[:8], bbox=bbl(s_.BoundingBox())); print('  input', name, INPUTS[name], flush=True); return s_
G = {}
strap = opt('CV2_knuckle')
fl_v = meshvol(flange); print('SOLID flange alone', dict(solids=len(flange.Solids()), valid=bool(flange.isValid()), vol_mesh_mm3=round(fl_v, 2), bbox=bbl(flange.BoundingBox())), flush=True)
flange.exportStep(os.path.join(BASE, 'CV2_shield_flange_only.step'))
if strap is not None:
    part = strap.fuse(flange).clean(); st_v = meshvol(strap)
    try: common = float(strap.intersect(flange).Volume())
    except Exception as e: common = -1.0; note('strap / flange common volume failed: ' + str(e)[:80])
else: part = flange; st_v = 0.0; common = 0.0; note('CV2_knuckle.step missing: the flange alone is checked, NOT a part')
nsol = len(part.Solids()); valid = bool(part.isValid()); mv = meshvol(part); tm = tolmax(part)
if nsol != 1:
    for i_, s_ in enumerate(part.Solids()): print('  STRAY solid', i_, bbl(s_.BoundingBox()), round(s_.Volume(), 2), flush=True)
RES['parts'] = dict(CV2_knuckle_shield=dict(solids=nsol, valid=valid, vol_mesh_mm3=round(mv, 2), g_PETG=round(mv / 1000.0 * 1.27, 1), tol_max=tm, bbox=bbl(part.BoundingBox()),
                                            strap_vol=round(st_v, 2), flange_vol=round(fl_v, 2), strap_flange_common=round(common, 2), sum_check=round(st_v + fl_v - common - mv, 2)))
print('SOLID CV2_knuckle_shield', RES['parts']['CV2_knuckle_shield'], flush=True)
print('SOLIDTOL CV2_knuckle_shield', tm, 'ok' if isinstance(tm, float) and tm <= 0.01 else 'LOOSE', flush=True)
part.exportStep(os.path.join(BASE, 'CV2_knuckle_shield.step'))
for nm_, s_ in (('CV2_knuckle_shield', part), ('CV2_knuckle_shield_R', part.mirror('XZ'))):
    try: cq.exporters.export(cq.Workplane(obj=s_), os.path.join(BASE, nm_ + '.stl'), tolerance=0.01, angularTolerance=0.1)
    except Exception as e: note('STL export failed %s: %s' % (nm_, str(e)[:80]))
G['one_valid_solid'] = bool(nsol == 1 and valid)
G['flange_fused_to_strap'] = bool(strap is not None and nsol == 1 and common > 5.0 and abs(st_v + fl_v - common - mv) <= 2.0)
G['thinnest_wall_ge_0p8'] = bool(min(TP, RIMW) >= 0.8)
print('MINWALL plate %.2f | rim %.2f | need 0.8' % (TP, RIMW), flush=True)
log('built')

# ---- sampling, poses
def sample(s, sp, tol=0.1, ang=0.2):
    v, t = s.tessellate(tol, ang); V_ = np.array([[p.x, p.y, p.z] for p in v], float).reshape(-1, 3); T_ = np.array(t, int).reshape(-1, 3)
    if len(T_) == 0: return V_
    A_, B_, C_ = V_[T_[:, 0]], V_[T_[:, 1]], V_[T_[:, 2]]
    L = np.maximum.reduce([np.linalg.norm(B_ - A_, axis=1), np.linalg.norm(C_ - B_, axis=1), np.linalg.norm(A_ - C_, axis=1)]); n = np.clip(np.ceil(L / sp), 1, 150).astype(int)
    out = [V_]
    for k in np.unique(n):
        if k == 1: continue
        m = n == k; i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1)); mk = (i + j) <= k; u = i[mk] / k; w = j[mk] / k
        out.append((A_[m][:, None, :] * (1 - u - w)[None, :, None] + B_[m][:, None, :] * u[None, :, None] + C_[m][:, None, :] * w[None, :, None]).reshape(-1, 3))
    return np.vstack(out)
_XF = {}
def xform(li, q):
    key = (li, tuple(sorted((j, round(v, 4)) for j, v in q.items() if v)))
    if key not in _XF:
        o = np.array(posed_one(cq.Vertex.makeVertex(0, 0, 0), li, q).Center().toTuple())
        R_ = np.column_stack([np.array(posed_one(cq.Vertex.makeVertex(*e), li, q).Center().toTuple()) - o for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))])
        if len(_XF) > 30000: _XF.clear()
        _XF[key] = (R_, o)
    return _XF[key]
def rel2(pts, li, q):
    """points of link li (home coordinates) at pose q, seen from the upper arm (link 2), in the upper arm's home coordinates"""
    R_, o_ = xform(li, q); R2, o2 = xform(2, q); return ((pts @ R_.T + o_) - o2) @ R2
def fw_all(q2, q3, q4, q5=0.0, q6=0.0):
    """firmware coupled limits, the same expression as soap_wrist.py fw_all"""
    return not ((q3 < -155 and q2 < 120) or (q3 < -175 and q2 < 130) or (q3 < -140 and q4 < 30) or (q3 < -105 and (q4 < 0 or abs(q5) > 60)) or (abs(q5) >= 40 and q4 < -30) or (q5 < -88 and 75 <= q6 <= 110))
NB = {}; NBS = {}
for k, (s_, li, kind) in P.items():
    if k in ('CV_SH', 'CV_UAR') or kind == 'cover': print('  arm_v2b cover placeholder skipped:', k, flush=True); continue
    NB[k] = (sample(s_, 1.0 if li <= 3 else 1.5), li, kind); NBS[k] = s_
for nm, li, need in (('CV1_hub', 1, True), ('CV1_front', 1, True), ('CV1_rear', 1, True), ('CV1_cheek', 1, True), ('CV2_in', 2, True), ('CV2_out', 2, True), ('CV3_out', 3, True), ('CV3_in', 3, True),
                     ('CV4_out', 4, False), ('CV4_in', 4, False), ('CV5_L', 5, False), ('CV5_R', 5, False)):
    s_ = opt(nm, need)
    if s_ is not None: NB[nm] = (sample(s_, 1.0, 0.05, 0.1), li, 'cover'); NBS[nm] = s_
if strap is not None: NB['CV2_knuckle_rev3'] = (sample(strap, 1.0, 0.05, 0.1), 2, 'cover')
G['inputs_complete'] = not MISSING; RES['inputs'] = INPUTS
FP = sample(flange, 0.5, 0.03, 0.1); TREE = cKDTree(FP); BLO, BHI = FP.min(0), FP.max(0)
log('sampled: flange %d points, %d neighbours' % (len(FP), len(NB)))
def near(Q, cap=10.0):
    m = np.all((Q > BLO - cap) & (Q < BHI + cap), axis=1)
    if not m.any(): return None
    d, i = TREE.query(Q[m], distance_upper_bound=cap); j = int(np.argmin(d))
    if not np.isfinite(d[j]): return None
    return float(d[j]), Q[m][j], FP[i[j]]
def r1(p): return [round(float(c), 1) for c in p]

# the hub cover's arc, measured (header: it is not replaced)
try:
    H = NB['CV1_hub'][0]; rr = np.hypot(H[:, 0], H[:, 2] - Z2); th = np.degrees(np.arctan2(H[:, 2] - Z2, H[:, 0])); m_ = (H[:, 1] > -80.0) & (rr < 73.0)
    print('HUB ARC (CV1_hub as built, skin within radius 73, angle from +x, up positive): %.1f .. %.1f deg | its edge facing the arm y %.2f' % (th[m_].min(), th[m_].max(), H[:, 1].max()), flush=True)
except Exception as e: note('hub arc print failed: ' + str(e)[:80])

# ---- own link (static): need 1.2; the strap it is fused to is the seat
OWN = {}
for k, (pts, li, kind) in NB.items():
    if li != 2: continue
    r_ = near(pts, 8.0)
    if r_ is not None: OWN[k] = dict(min=round(r_[0], 2), at=r1(r_[1]), flange_at=r1(r_[2]), kind=kind, seat=k == 'CV2_knuckle_rev3')
for k, v in sorted(OWN.items(), key=lambda kv: kv[1]['min']): print('  own', k, v, flush=True)
_ng = {k: v['min'] for k, v in OWN.items() if not v['seat']}
G['own_link_ge_1p2_except_strap'] = bool(min(_ng.values(), default=99.0) >= 1.2)
print('row own link (flange on the upper arm, static) | min outside the strap %s | need 1.2' % str(min(_ng.items(), key=lambda kv: kv[1]) if _ng else None), flush=True)   # rev 1a: str(): a tuple after % was read as the argument list (job 56 crash, print only)
EX = {}
for k in ('B2c', 'B2u', 'J2rot', 'CV2_in', 'CV2_out', 'J2'):
    if k in NBS:
        try: EX[k] = round(float(flange.intersect(NBS[k]).Volume()), 3)
        except Exception as e: EX[k] = 'failed: ' + str(e)[:60]
G['exact_home_overlap_none'] = bool(EX) and all(isinstance(v, float) and v <= 0.01 for v in EX.values())
print('neighbour exact (flange at home, common volume mm3):', EX, flush=True); RES['own'] = OWN; RES['exact'] = EX; dump()

# ---- on / off: the strap goes on from behind along +x. Everything of links 0 .. 2 and their covers moved +x = the flange moved back, at home, 0 .. 130
SL = {}
for k, (pts, li, kind) in NB.items():
    if li > 2 or k == 'CV2_knuckle_rev3': continue
    Q = rel2(pts, li, {}); best = (99.0, 0.0)
    for s_ in np.arange(0.0, 130.01, 1.0):
        Qs = Q.copy(); Qs[:, 0] += s_; r_ = near(Qs, 6.0)
        if r_ is not None and r_[0] < best[0]: best = (round(r_[0], 2), float(s_))
    if best[0] < 6.0: SL[k] = dict(min=best[0], at_travel=best[1])
G['slides_on_from_behind'] = bool(min([v['min'] for v in SL.values()], default=99.0) >= 1.0)
print('slide-off flange -x 0..130 at home (the strap itself was gated by soap_knuckle.py):', dict(sorted(SL.items(), key=lambda kv: kv[1]['min'])), '| need 1.0', flush=True); RES['slide'] = SL

# ---- what the user sees: the pitch motor from the front-outboard-above camera (direction +x +y +z), 1.5 cells; hidden = something nearer the camera in that cell
def view(q2, with_shield):
    d = np.array([1.0, 1.0, 1.0]) / math.sqrt(3.0); u = np.array([1.0, -1.0, 0.0]) / math.sqrt(2.0); w = np.cross(d, u)
    q = {2: q2}; tgt = NB['J2'][0] @ xform(1, q)[0].T + xform(1, q)[1]
    cov = [pts @ xform(li, q)[0].T + xform(li, q)[1] for k, (pts, li, kind) in NB.items() if kind == 'cover']; met = [pts @ xform(li, q)[0].T + xform(li, q)[1] for k, (pts, li, kind) in NB.items() if kind != 'cover' and k != 'J2']
    if with_shield: cov.append(FP @ xform(2, q)[0].T + xform(2, q)[1])
    cov = np.vstack(cov); met = np.vstack(met)
    lo = np.array([(tgt @ u).min(), (tgt @ w).min()]) - 3.0; shp = tuple(int(c_) for c_ in np.ceil((np.array([(tgt @ u).max(), (tgt @ w).max()]) + 3.0 - lo) / 1.5).astype(int) + 1)
    def dm(P_):
        ij = np.floor((np.c_[P_ @ u, P_ @ w] - lo) / 1.5).astype(int); ok = np.all((ij >= 0) & (ij < np.array(shp)), axis=1); M_ = np.full(shp, -1e9); np.maximum.at(M_, (ij[ok, 0], ij[ok, 1]), (P_ @ d)[ok]); return M_
    Mt, Mc, Mm = dm(tgt), dm(cov), dm(met); has = Mt > -1e8; n = max(int(has.sum()), 1)
    by_cover = (Mc >= Mt - 0.3) & has; by_metal = (Mm >= Mt - 0.3) & has & ~by_cover
    return dict(motor_cm2=round(n * 2.25 / 100.0, 1), hidden_by_covers_pct=round(100.0 * by_cover.sum() / n, 1), hidden_by_arm_metal_pct=round(100.0 * by_metal.sum() / n, 1), visible_pct=round(100.0 * (has & ~by_cover & ~by_metal).sum() / n, 1))
VIEW = {}
try:
    for q2 in (0.0, 45.0, 90.0, 135.0):
        VIEW[q2] = dict(without=view(q2, False), with_shield=view(q2, True))
        print('VIEW pitch motor from +x +y +z, shoulder pitch %3.0f: without the shield %s | with %s' % (q2, VIEW[q2]['without'], VIEW[q2]['with_shield']), flush=True)
except Exception as e: note('view coverage failed: ' + repr(e)[:120])
RES['view'] = VIEW; dump()
if not SW:
    RES['gates'] = G; dump(); print('pass_own_only', G, '| False:', [k for k, v in G.items() if not v], '| NOT evaluated (SW=0): yoke_side_ge_2, fold_side_ge_2, cables_ge_3', flush=True)
    sys.exit(3 if not G['one_valid_solid'] else 0 if all(G.values()) else 2)

# ---- the yoke side (links 0 / 1, their covers) over the whole shoulder pitch range; link 0 also over the yaw range. Need 2 (K-SWEEPMETAL1: metal, motors, prints, screws, covers)
Q2G = np.unique(np.r_[np.arange(-10.0, 186.01, 1.0), 0.0]); Q1G = np.linspace(-90.0, 155.0, 8)
YK = {}
for k, (pts, li, kind) in NB.items():
    if li > 1: continue
    best = None
    for q2 in Q2G:
        for q1 in (Q1G if li == 0 else (0.0,)):
            r_ = near(rel2(pts, li, {1: float(q1), 2: float(q2)}), 8.0)
            if r_ is not None and (best is None or r_[0] < best[0]): best = (round(r_[0], 2), dict(q1=float(q1), q2=float(q2)), r1(r_[1]), r1(r_[2]))
    if best is not None: YK[k] = dict(min=best[0], pose=best[1], at=best[2], flange_at=best[3], kind=kind, link=li)
    print('sweep1 yoke side %s done' % k, None if best is None else best[0], round(time.time() - t0), 's', flush=True)
for k, v in sorted(YK.items(), key=lambda kv: kv[1]['min']): print('  row yoke side', k, v, flush=True)
_m = min(YK.items(), key=lambda kv: kv[1]['min']) if YK else None
G['yoke_side_ge_2'] = bool(YK) and _m[1]['min'] >= 2.0
print('row yoke side (links 0 / 1 + CV1 covers vs flange, q2 -10 .. 186 in 1 deg, link 0 x 8 yaw angles) | min %s | need 2 | verdict row %s' % (_m, 'PASS' if G['yoke_side_ge_2'] else 'FAIL'), flush=True)
RES['yoke_side'] = YK; dump()

# ---- the fold: links 3 .. 6 and their covers over the elbow range, with wrist poses the firmware allows there. Need 2
FD = {}; Q3G = np.unique(np.r_[np.arange(-181.5, 5.01, 2.5), 0.0])
for k, (pts, li, kind) in NB.items():
    if li < 3: continue
    grid = [(a, 0.0, 0.0) for a in Q3G] if li == 3 else [(a, b, c) for a in Q3G for b in (-88.0, -45.0, 0.0, 30.0, 60.0, 85.0) for c in ((0.0,) if li == 4 else (-90.0, -45.0, 0.0, 45.0, 90.0))]
    best = None
    for q3, q4, q5 in grid:
        if not fw_all(186.0, q3, q4, q5, 0.0): continue
        r_ = near(rel2(pts, li, {3: float(q3), 4: float(q4), 5: float(q5)}), 8.0)
        if r_ is not None and (best is None or r_[0] < best[0]): best = (round(r_[0], 2), dict(q3=float(q3), q4=float(q4), q5=float(q5)), r1(r_[1]), r1(r_[2]))
    if best is not None: FD[k] = dict(min=best[0], pose=best[1], at=best[2], flange_at=best[3], kind=kind, link=li)
    print('sweep1 fold %s link %d done' % (k, li), None if best is None else best[0], round(time.time() - t0), 's', flush=True)
for k, v in sorted(FD.items(), key=lambda kv: kv[1]['min']): print('  row fold', k, v, flush=True)
_f = min(FD.items(), key=lambda kv: kv[1]['min']) if FD else ('nothing within 8', dict(min=99.0))
G['fold_side_ge_2'] = bool(_f[1]['min'] >= 2.0)
print('row fold (links 3 .. 6 + their covers vs flange, q3 -181.5 .. 5 in 2.5 deg x q4 x q5, firmware rules with q2 186; q6 = 0 only) | min %s | need 2 | verdict row %s' % (_f, 'PASS' if G['fold_side_ge_2'] else 'FAIL'), flush=True)
RES['fold'] = FD; dump()

# ---- cables: every modelled run of links 1 .. 4 seen from the upper arm, need 3
CAB = {}
try:
    src = open(os.path.join(HERE, 'cable_screen.py')).read(); src = src[:src.index('def gap(')]
    cs = {'__name__': 'cs', '__file__': os.path.join(HERE, 'cable_screen.py')}
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, 'cable_screen_head', 'exec'), cs)
    items, QR, fk, allowed = cs['items'], cs['QR'], cs['fk'], cs['allowed']; R20, t20 = fk(2, {})
    for n_, L_, dc, xc, own in items:
        n_ = str(n_)
        if L_ < 1 or L_ > 4: continue
        js = [j for j in range(min(L_, 2) + 1, max(L_, 2) + 1) if j not in own]
        if len(js) > 2: continue
        grids = [np.unique(np.r_[0.0, np.linspace(QR[j][0], QR[j][1], 50 if j == 2 else 26 if j == 3 else 5)]) for j in js]; xc = np.asarray(xc, float); best = (99.0,)
        for combo in (itertools.product(*grids) if js else [()]):
            q = {int(a): float(b) for a, b in dict(own).items()}; q.update({int(j): float(v) for j, v in zip(js, combo)})
            if not allowed(q): continue
            Rc, tc = fk(L_, q); Rs, ts = fk(2, q); loc = ((xc @ Rc.T + tc - ts) @ Rs) @ R20.T + t20
            r_ = near(loc, 14.0)
            if r_ is not None and r_[0] - dc / 2.0 < best[0]: best = (round(r_[0] - dc / 2.0, 2), {k: round(v) for k, v in q.items()}, r1(r_[1]), r1(r_[2]))
        if best[0] < 20.0: CAB[n_] = dict(min=best[0], pose=best[1], at=best[2], flange_at=best[3], d=dc, link=L_)
    for k, v in sorted(CAB.items(), key=lambda kv: kv[1]['min']): print('  row cable', k, v, flush=True)
    _c = min(CAB.items(), key=lambda kv: kv[1]['min']) if CAB else ('none within 14', dict(min=99.0))
    G['cables_ge_3'] = bool(_c[1]['min'] >= 3.0)
    print('row cables vs flange (surface distance; the shoulder loop exists at 16 pitch angles) | min %s | need 3 | verdict row %s' % (_c, 'PASS' if G['cables_ge_3'] else 'FAIL'), flush=True)
except Exception as e:
    G['cables_ge_3'] = False; note('cable row failed (gate False): ' + repr(e)[:160])
RES['cables'] = CAB; RES['gates'] = G; RES['notes'] = NOTES; dump()
print('PRINT: as the rev 3 strap, on its inboard edge: the flange plate lies flat on the bed, the rim and the strap stand up from it. No support. PETG, 0.20 Standard. Bed about %.0f x %.0f.' % (2 * RSH, 2 * RSH), flush=True)
print('VERDICT shield', G, flush=True)
print('all_true_shield', all(G.values()), '| False:', [k for k, v in G.items() if not v], flush=True)
print('done', round(time.time() - t0), 's', flush=True)
sys.exit(3 if not G['one_valid_solid'] else 0 if all(G.values()) else 2)
