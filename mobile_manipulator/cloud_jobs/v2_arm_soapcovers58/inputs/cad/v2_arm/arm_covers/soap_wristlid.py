"""soap_wristlid.py rev 1 (2026-12-16): CV3_lid, the printed lid over the wrist-pitch motor at the forearm end (user 12-16 on the rev 15 pictures: "quite a bit exposed metal").
NEVER RUN (written without a CAD kernel: ast.parse, pyflakes, numpy hand checks on the 12-12 arm clouds and the job 53 cover meshes). Notes: out/wrist_lid_notes.md.

WHAT IT IS. One PETG part fixed to the FOREARM (link 3): a 1.2 shell with a D outline about the wrist-pitch axis (flat top at 43.6 over the axis line from the forearm top
sheet's end x 469.6 to the axis x 509, then a quarter drum of outer radius 43.6 forward and down to 1.5 above the axis height), spanning y Y0 .. Y1 inside the outboard wall.
It drops on from above. A key block on its outboard edge sits in the outboard wall's own bend-relief slot (x 469 .. 476, open at the top), and an ear outside the wall takes
ONE flanged M3 x 8 into the new outboard wall tap (T15, x 484.0, z 326.0). The inboard wall tap (T16) is NOT used: see below.

WHY IT DIFFERS FROM THE BRIEF (numbers in the notes; every one is re-measured by this script):
 a) The cable bay (y -41 .. about +2) stays OPEN. The pitch-joint loops leave the forearm radially to their ties on the fork (camera lead tie at radius 54, motor lead at
    radius 50) and sweep the whole arc from the forearm top to the front; the J5 keeper on the fork (printed, link 4) reaches in to radius 37.7 at y -22 .. -5 and dips to
    29 mm above the axis at full pitch up. Nothing fixed to the forearm can sit in that band at radius 38 .. 46.
 b) A NOTCH y < YN for x < XNE: the pitch motor lead (loop J4b) lies on the motor can at y up to +11 with its top 44.8 above the axis at pitch +30 (the fork cross-plate
    passes at radius 46, so the lid cannot rise over it). With the usual 3 mm to every cable the lid cannot be there. NOTCH=0 closes it (then loop J4b touches: printed).
 c) The inboard ear is impossible: the inboard fork leg runs 3.01 from the inboard wall's outer face and sweeps over (484, 326) from pitch +66 up. An ear (0.8) + a flanged
    head (1.65) + 2 clearance needs 4.45. So: one screw, outboard, plus the key in the relief slot against turning.
 d) Nothing goes over the outboard wall's top edge: the outboard fork-leg cover's roof passes 1.6 above it. That is why the lid reaches the ear THROUGH the relief slot.

Env: TAPOX / TAPOZ (outboard tap, default 484.0 / 326.0), TAPIX / TAPIZ (inboard tap, printed only), NOTCH=0, Y0, YN, XNE, SEAT (ear thickness under the head, default 2.5:
the arm session wants the tip <= 1.5 past the wall's inner face, the motor can is 2.5 behind it), CBORE=0 (no counterbore: the head then stands 1.65 proud of a plain 2.5 boss; default 1 = head sunk in a d9.1 boss,
hand sweep 3.7 to the outboard fork-leg cover), SW=0 (build + own rows only, no pose sweep / cables), NOARM=1 (lid only).
Run: python3 -u soap_wristlid.py   (after soap_forearm.py T14=1 and soap_wrist.py OWNONLY=1 wrote their STEPs to out/soap). Exit: 0 all gates true, 2 a gate false, 3 not one valid solid."""
import os, sys, json, math, time, hashlib, io, contextlib, itertools
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.join(HERE, 'out', 'soap'); os.makedirs(BASE, exist_ok=True)
ARM = os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'arm_v2b.py'))
t0 = time.time(); REV = 1
# ---- the two tap positions (arm session 12-16, Onshape 'Arm V2 metal A' version abf18d87). The arm session may shift them: change HERE (or by env) only.
TAP_OUT = dict(name='T15 outboard wall', x=float(os.environ.get('TAPOX', 484.0)), z=float(os.environ.get('TAPOZ', 326.0)), y_outer=45.65, y_inner=40.90)
TAP_IN = dict(name='T16 inboard wall', x=float(os.environ.get('TAPIX', 484.0)), z=float(os.environ.get('TAPIZ', 326.0)), y_outer=-45.75, y_inner=-41.00)
print('TAPS used by this script:', TAP_OUT, '| NOT used (see header c):', TAP_IN, flush=True)
SMD5 = hashlib.md5(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:8]; print('script soap_wristlid.py md5', SMD5, 'rev', REV, flush=True)
NOARM = bool(os.environ.get('NOARM')); SW = os.environ.get('SW', '1') != '0'; NOTCH = os.environ.get('NOTCH', '1') != '0'; CBORE = os.environ.get('CBORE', '1') != '0'
def log(*a): print(*a, round(time.time() - t0), 's', flush=True)
if NOARM:
    import cadquery as cq; P = {}; g = {}; MD5 = 'noarm'; posed_one = None
else:
    os.environ['LIB'] = '1'; g = {'__file__': ARM, '__name__': 'arm_lib'}
    try: exec(compile(open(ARM).read(), ARM, 'exec'), g)
    except SystemExit: pass
    cq = g['cq']; P = g['P']; posed_one = g['posed_one']
    MD5 = hashlib.md5(open(ARM, 'rb').read()).hexdigest()[:8]
log('arm', MD5)
RES = dict(script_md5=SMD5, rev=REV, arm=MD5, taps=dict(used=TAP_OUT, unused=TAP_IN)); NOTES = []
def note(s): NOTES.append(s); print('NOTE', s, flush=True)
def dump(): json.dump(RES, open(os.path.join(BASE, 'soap_wristlid.json'), 'w'), indent=1, default=str)

# ---- numbers of the arm (read from arm_v2b when loaded; the fallbacks are r14 96658724)
def armv(k, d):
    v = g.get(k, d)
    if not NOARM and k not in g: note('arm_v2b has no variable %s: fallback %s used' % (k, d))
    return float(v)
X4 = armv('X4', 509.0); Z4 = armv('Z4', 292.2); HF = armv('HF', 44.0); FWE = armv('FWE', X4 - 40.0); RWR = armv('RWR', 7.0)
FO0 = armv('fo0', 40.90); FO1 = armv('fo1', 45.65)             # outboard wall, inner / outer face
WT = Z4 + HF                                                   # wall top edge 336.2
if abs(FO1 - TAP_OUT['y_outer']) > 0.011 or abs(FO0 - TAP_OUT['y_inner']) > 0.011: note('outboard wall faces of arm_v2b (%.2f / %.2f) differ from the tap record (%.2f / %.2f)' % (FO0, FO1, TAP_OUT['y_inner'], TAP_OUT['y_outer']))
if not NOARM and not any(k in g for k in ('T15', 'TAP15', 'T15X')): note('arm_v2b.py %s carries no T15 / T16: the taps are modelled here from the arm session numbers (no hole in the wall solid; the screw is a body of this script)' % MD5)

# ---- lid numbers
RO = 43.6                      # outer level of the D outline (flat: height over the axis; drum: radius). Fork cross-plate sweeps at radius 46.0 -> 2.4
T = 1.2                        # shell
XA = FWE + 0.6                 # rear edge: butts the top sheet's end face (x 469) with 0.6
Y1 = FO0 - 0.3                 # outboard edge, 0.3 inside the wall's inner face
Y0 = float(os.environ.get('Y0', 4.5))      # inboard edge. The J5 keeper on the fork comes in to y -5 at radius 37.7; its y +2 part passes at 44.6 at pitch +87
YN = float(os.environ.get('YN', 18.0)); XNE = float(os.environ.get('XNE', X4 + 10.0))    # notch for the pitch motor lead (header b)
ZLOW = Z4 + 1.5                # lower front edge (the part drops on from above: no undercut below the axis height)
LIPD = 3.6; LIPW = 1.2         # stiffening lips under the long edges: down to level 40.0 (motor can radius 38.0 -> 2.0 nominal), 1.2 wide
GE = 0.1                       # ear to the wall face
TE = 1.0                       # ear plate
SEAT = float(os.environ.get('SEAT', 2.5))  # plastic under the screw head
SCR = dict(d=3.0, L=8.0, L_tol=0.29, head_d=6.9, head_k=1.65, hole=3.4, name='M3 x 8 flanged button head, ISO 7380-2, McMaster 97654A675, 2 mm hex key')
BOSS_D = 9.1; CB_D = 7.5; CB_H = SCR['head_k'] + 0.1
KX = (FWE + 0.35, FWE + RWR - 0.35)        # key block in the wall's bend-relief slot (slot x FWE .. FWE + 7, round bottom at wall top - 11.7 - 3.5): 0.35 a side
KZ0 = 325.0                    # key bottom: above the centre of the slot's round end (wall top - 11.7), so it sits between the straight sides only
ZE = Z4 + RO - 2.0             # top of everything OUTSIDE the wall's mid plane: the outboard fork-leg cover passes at y >= 48.96, z 336.1+ at pitch +66 .. +87
TX, TZ = TAP_OUT['x'], TAP_OUT['z']
EARP = [(KX[0], ZE), (KX[1], ZE), (TX + 6.0, TZ + 3.5), (TX + 6.0, TZ - 3.5), (TX + 2.5, TZ - 6.0), (TX - 6.0, TZ - 6.0), (KX[0], TZ)]   # ear outline (x, z) outside the wall
RES['numbers'] = dict(RO=RO, T=T, XA=XA, Y0=Y0, Y1=Y1, YN=YN, XNE=XNE, NOTCH=NOTCH, ZLOW=ZLOW, ZE=ZE, LIPD=LIPD, LIPW=LIPW, TE=TE, SEAT=SEAT, CBORE=CBORE, KX=KX, KZ0=KZ0, EARP=EARP, screw=SCR)
print('LID numbers', json.dumps(RES['numbers']), flush=True)

V = cq.Vector
def box(x0, x1, y0, y1, z0, z1): return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))
def ycyl(r, x, z, y0, y1): return cq.Solid.makeCylinder(r, y1 - y0, V(x, y0, z), V(0, 1, 0))
def fuse(a, *bs):
    for b in bs: a = a.fuse(b)
    return a.clean()
def dsol(r, y0, y1, xa):
    """the D outline filled, level r: a block from xa to the axis up to r over the axis + the cylinder of radius r about the axis"""
    return box(xa, X4, y0, y1, Z4 - 6.0, Z4 + r).fuse(ycyl(r, X4, Z4, y0, y1))
def ring(r_out, r_in, y0, y1):
    """the D shell between two levels, y0 .. y1, cut to the lid's extent (x >= XA, z >= ZLOW)"""
    s = dsol(r_out, y0, y1, XA - 8.0).cut(dsol(r_in, y0 - 1.0, y1 + 1.0, XA - 9.0))
    return s.intersect(box(XA, X4 + r_out + 1.0, y0 - 0.5, y1 + 0.5, ZLOW, Z4 + r_out + 1.0))
def build():
    lid = ring(RO, RO - T, Y0, Y1)                                             # the skin
    if NOTCH: lid = lid.cut(box(XA - 1.0, XNE, Y0 - 1.0, YN, Z4 - 10.0, Z4 + RO + 2.0))
    lips = [ring(RO - T + 0.05, RO - LIPD, Y1 - LIPW, Y1)]                     # outboard lip, whole length (0.05 into the skin: no coincident faces)
    if NOTCH:
        lips.append(ring(RO - T + 0.05, RO - LIPD, YN, YN + LIPW).intersect(box(XA - 1.0, XNE + LIPW, YN - 1.0, YN + LIPW + 1.0, Z4 - 10.0, Z4 + RO + 2.0)))      # along the notch
        lips.append(ring(RO - T + 0.05, RO - LIPD, Y0, YN + LIPW).intersect(box(XNE, XNE + LIPW, Y0 - 1.0, YN + LIPW + 1.0, Z4 - 10.0, Z4 + RO + 2.0)))             # across its front end
        lips.append(ring(RO - T + 0.05, RO - LIPD, Y0, Y0 + LIPW).intersect(box(XNE, X4 + RO + 2.0, Y0 - 1.0, Y0 + LIPW + 1.0, Z4 - 10.0, Z4 + RO + 2.0)))          # inboard edge ahead of the notch
    else: lips.append(ring(RO - T + 0.05, RO - LIPD, Y0, Y0 + LIPW))
    key = box(KX[0], KX[1], Y1 - LIPW, FO1 - 0.6, KZ0, Z4 + RO).fuse(box(KX[0], KX[1], FO1 - 0.7, FO1 + GE + TE, KZ0, ZE))   # through the relief slot, from the lip to the ear; lower outside
    ear = cq.Workplane('XZ').polyline(EARP).close().extrude(TE).val()
    bb = ear.BoundingBox(); ear = ear.translate(V(0, FO1 + GE - bb.ymin, 0))   # whichever way the plane extrudes: put it at y FO1 + GE .. + TE
    bh = SEAT + (CB_H if CBORE else 0.0)
    boss = ycyl(BOSS_D / 2.0, TX, TZ, FO1 + GE, FO1 + GE + bh)
    lid = fuse(lid, *lips, key, ear, boss)
    lid = lid.cut(ycyl(SCR['hole'] / 2.0, TX, TZ, FO1 - 1.0, FO1 + GE + bh + 1.0))
    if CBORE: lid = lid.cut(ycyl(CB_D / 2.0, TX, TZ, FO1 + GE + SEAT, FO1 + GE + bh + 1.0))
    return lid
lid = build()
YSEAT = FO1 + GE + SEAT                                                        # head seat plane
screw = ycyl(SCR['head_d'] / 2.0, TX, TZ, YSEAT + 0.02, YSEAT + SCR['head_k']).fuse(ycyl(SCR['d'] / 2.0, TX, TZ, YSEAT - SCR['L'], YSEAT + 0.03))   # nominal, head 0.02 off its seat
tool = ycyl(3.0, TX, TZ, YSEAT + SCR['head_k'] + 0.6, YSEAT + SCR['head_k'] + 50.6)          # 2 mm key with a d6 x 50 handle envelope, from outboard

# ---- one valid solid, volume, tolerance, export (K-KERNELVOL1: mesh volume, not the kernel's)
def meshvol(s, tol=0.005, ang=0.05):
    vs, ts = s.tessellate(tol, ang); v = np.array([(p.x, p.y, p.z) for p in vs], float); t = np.array(ts, int)
    return float(np.einsum('ij,ij->i', v[t[:, 0]], np.cross(v[t[:, 1]], v[t[:, 2]])).sum() / 6.0)
def tolmax(s):
    try:
        from OCP.BRep import BRep_Tool
        return round(max([BRep_Tool.Tolerance_s(x.wrapped) for x in s.Vertices()] + [BRep_Tool.Tolerance_s(x.wrapped) for x in s.Edges()] + [BRep_Tool.Tolerance_s(x.wrapped) for x in s.Faces()]), 6)
    except Exception as e: return 'failed: ' + str(e)[:60]
def bbl(b): return [round(v_, 2) for v_ in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)]
sol = lid.Solids(); nsol = len(sol); valid = bool(lid.isValid()); mv = meshvol(lid); tm = tolmax(lid)
if nsol != 1:
    for i_, s_ in enumerate(sol): print('  STRAY solid', i_, bbl(s_.BoundingBox()), round(s_.Volume(), 2), flush=True)
RES['parts'] = dict(CV3_lid=dict(solids=nsol, valid=valid, vol_mesh_mm3=round(mv, 3), vol_kernel_mm3=round(float(lid.Volume()), 3), g_PETG=round(mv / 1000.0 * 1.27, 2), tol_max=tm, bbox=bbl(lid.BoundingBox())))
print('SOLID CV3_lid', RES['parts']['CV3_lid'], flush=True)
print('SOLIDTOL CV3_lid', tm, 'ok' if isinstance(tm, float) and tm <= 0.01 else 'LOOSE', flush=True)
lid.exportStep(os.path.join(BASE, 'CV3_lid.step'))
try: cq.exporters.export(cq.Workplane(obj=lid), os.path.join(BASE, 'CV3_lid.stl'), tolerance=0.01, angularTolerance=0.1)
except Exception as e: note('STL export failed: ' + str(e)[:80])
screw.exportStep(os.path.join(BASE, 'CV3_lid_ref_screw.step'))
try:
    _m = lid.mirror('XZ'); cq.exporters.export(cq.Workplane(obj=_m), os.path.join(BASE, 'CV3_lid_R.stl'), tolerance=0.01, angularTolerance=0.1)
    print('mirrored (right arm) CV3_lid_R.stl: valid', bool(_m.isValid()), 'mesh volume', round(abs(meshvol(_m)), 3), flush=True)
except Exception as e: note('mirrored STL failed: ' + str(e)[:80])
log('lid built')
G = {}                                                                          # gates
G['one_valid_solid'] = bool(nsol == 1 and valid)
G['thinnest_wall_ge_0p8'] = bool(round(min(T, TE, LIPW, (BOSS_D - CB_D) / 2.0 if CBORE else 9.9, (BOSS_D - SCR['hole']) / 2.0), 3) >= 0.8)
print('MINWALL skin %.2f | ear %.2f | lips %.2f | boss wall round the hole %.2f%s | need 0.8' % (T, TE, LIPW, (BOSS_D - SCR['hole']) / 2.0, (' | counterbore rim %.2f' % ((BOSS_D - CB_D) / 2.0)) if CBORE else ''), flush=True)

# ---- the screw row with its tolerances (K-STACKTOL1): wall .187 = 4.75 (the tap record), sheet +-0.23 assumed (SCS .187 5052), ear print +-0.15, screw length js15 +-0.29
WALL = TAP_OUT['y_outer'] - TAP_OUT['y_inner']; WTOL = 0.23; PTOL = 0.15
def srow(L_, seat_, wall_):
    under = L_ - seat_ - GE; eng = min(under, wall_); tip = under - wall_
    return dict(thread_in_wall=round(eng, 2), tip_past_inner_face=round(tip, 2))
nom = srow(SCR['L'], SEAT, WALL)
w_eng = min(srow(SCR['L'] - SCR['L_tol'], SEAT + PTOL, w_)['thread_in_wall'] for w_ in (WALL - WTOL, WALL + WTOL))        # shortest screw on the thickest seat
w_tip = srow(SCR['L'] + SCR['L_tol'], SEAT - PTOL, WALL - WTOL)['tip_past_inner_face']                                 # longest screw, thinnest seat, thinnest wall (GE closed: + 0.1)
w_tip = round(w_tip + GE, 2)
head_proud = 0.0 if CBORE else SCR['head_k']
SROW = dict(screw=SCR['name'], tap=TAP_OUT, seat=SEAT, nominal=nom, worst_thread_in_wall=round(w_eng, 2), need_thread=4.5, worst_tip_past_inner_face=w_tip, tip_limit=1.5,
            motor_can_behind_inner_face=2.5, worst_tip_to_can=round(2.5 - w_tip, 2), head_top_y=round(YSEAT + SCR['head_k'], 2), head_proud_of_seat=head_proud,
            head='SUNK 0.1 in a counterbored d9.1 boss (outer face y %.2f)' % (YSEAT + CB_H) if CBORE else 'NOT sunk (CBORE=0): it stands 1.65 on the 2.5 seat')
G['screw_thread_ge_4p5_worst'] = bool(w_eng >= 4.5); G['screw_tip_le_1p5_worst'] = bool(w_tip <= 1.5)
print('STACKTOL lid screw:', json.dumps(SROW), flush=True); RES['screw_row'] = SROW
print('plate screws (lid): ONE screw. nominal %s | worst thread %.2f (need 4.5; the wall alone is %.2f +- %.2f, so the thinnest wall sets it) | worst tip past the inner face %.2f (limit 1.5, can at 2.5)' % (nom, w_eng, WALL, WTOL, w_tip), flush=True)
if NOARM:
    RES['gates'] = G; dump(); print('done (NOARM=1: lid only, nothing checked against the arm)', flush=True); sys.exit(0 if G['one_valid_solid'] else 3)

# ---- sampling and poses (as soap_wrist.py)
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
        _XF[key] = (R_, o)
    return _XF[key]
def fw_all(q2, q3, q4, q5=0.0, q6=0.0):
    """firmware coupled limits, the same expression as soap_wrist.py fw_all"""
    return not ((q3 < -155 and q2 < 120) or (q3 < -175 and q2 < 130) or (q3 < -140 and q4 < 30) or (q3 < -105 and (q4 < 0 or abs(q5) > 60)) or (abs(q5) >= 40 and q4 < -30) or (q5 < -88 and 75 <= q6 <= 110))
Q4S = (-89.0, 86.0)            # soft limits -88 / +85 and 1 deg of overshoot (soap_wrist.py Q4S)
Q4G = np.unique(np.r_[np.arange(Q4S[0], Q4S[1] + 1e-9, 1.0), 0.0, 87.0])        # + 87: the arm clouds were swept to 87 by hand; kept as a margin row
Q5G = (-90.0, -45.0, 0.0, 45.0, 90.0); Q6G = (-135.0, 0.0, 135.0)

# ---- neighbours: every arm body, the exported covers
INPUTS = {}; MISSING = []
def fmd5(p): return hashlib.md5(open(p, 'rb').read()).hexdigest()[:8]
def opt(name, path):
    if not os.path.exists(path): print('  !! MISSING input (inputs_complete False):', name, path, flush=True); MISSING.append(name); INPUTS[name] = dict(path=path, missing=True); return None
    s_ = cq.importers.importStep(path).val(); INPUTS[name] = dict(md5=fmd5(path), bbox=bbl(s_.BoundingBox())); print('  input', name, INPUTS[name], flush=True); return s_
NB = {}; NBS = {}                                                              # name -> (points at home, link, kind); name -> solid
for k, (s_, li, kind) in P.items():
    if k == 'GRIP' or li < 3: continue
    NB[k] = (sample(s_, 1.0), li, kind); NBS[k] = s_
for nm, li in (('CV3_out', 3), ('CV3_in', 3), ('CV4_out', 4), ('CV4_in', 4), ('CV5_L', 5), ('CV5_R', 5)):
    s_ = opt(nm, os.path.join(BASE, nm + '.step'))
    if s_ is not None: NB[nm] = (sample(s_, 1.0, 0.05, 0.1), li, 'cover'); NBS[nm] = s_
G['inputs_complete'] = not MISSING; RES['inputs'] = INPUTS
note('the fork-leg cover screws are not in the cover STEPs: they sit on the outer faces of the fork legs (y > 69 outboard, y < -55 inboard), 19 mm or more to the side of this lid (y <= %.1f); not swept here' % (YSEAT + SCR['head_k']))
LP = sample(lid, 0.5, 0.03, 0.1); SP = sample(screw, 0.4, 0.03, 0.1); TP = sample(tool, 0.8)
TREE = dict(lid=cKDTree(LP), screw=cKDTree(SP)); BB = dict(lid=(LP.min(0), LP.max(0)), screw=(SP.min(0), SP.max(0)))
log('sampled: lid %d screw %d points, %d neighbours' % (len(LP), len(SP), len(NB)))
def near(tk, Q, cap=12.0):
    """(distance, neighbour point, lid point) of the nearest pair, or None beyond cap"""
    lo, hi = BB[tk]; m = np.all((Q > lo - cap) & (Q < hi + cap), axis=1)
    if not m.any(): return None
    d, i = TREE[tk].query(Q[m], distance_upper_bound=cap); j = int(np.argmin(d))
    if not np.isfinite(d[j]): return None
    return float(d[j]), Q[m][j], (LP if tk == 'lid' else SP)[i[j]]
def r1(p): return [round(float(c), 1) for c in p]

# ---- own link (static): need 1.2 except the declared seats on the outboard half's sheet metal
SEATS = {'B3u': 'outboard forearm half: the ear lies on the wall (0.1), the key sits in the bend-relief slot (0.35 a side), the outboard lip runs 0.3 inside the wall, the rear edge butts the top sheet end (0.6)'}
OWN = {}
for k, (pts, li, kind) in NB.items():
    if li != 3: continue
    for tk in ('lid', 'screw'):
        r_ = near(tk, pts, 8.0)
        if r_ is not None: OWN[k + ' / ' + tk] = dict(min=round(r_[0], 2), at=r1(r_[1]), lid_at=r1(r_[2]), kind=kind, seat=k in SEATS or (tk == 'screw' and k == 'B3u'))
for k, v in sorted(OWN.items(), key=lambda kv: kv[1]['min']): print('  own', k, v, flush=True)
_ng = {k: v['min'] for k, v in OWN.items() if not v['seat']}
G['own_link_ge_1p2_except_seats'] = bool(min(_ng.values(), default=99.0) >= 1.2)
print('row own link (lid on the forearm, static) | min outside the seats %s (need 1.2) | seats: %s' % (min(_ng.items(), key=lambda kv: kv[1]) if _ng else None, SEATS), flush=True)
EX = {}
for k in ('B3u', 'B3c', 'J4', 'CV3_out', 'CV3_in', 'KP_J4A', 'CAP4', 'h_J4sh'):
    if k in NBS:
        try: EX[k] = round(float(lid.intersect(NBS[k]).Volume()), 3)
        except Exception as e: EX[k] = 'failed: ' + str(e)[:60]
G['exact_home_overlap_none'] = bool(EX) and all(isinstance(v, float) and v <= 0.01 for v in EX.values())
print('neighbour exact (lid at home, common volume mm3):', EX, flush=True)
try:
    _thr = float(screw.intersect(NBS['B3u']).Volume()); print('  screw in the wall solid: %.1f mm3 common (expected about %.1f: the tap is not cut in arm_v2b)' % (_thr, math.pi * 1.5 ** 2 * min(WALL, SCR['L'] - SEAT - GE)), flush=True)
    _sj = near('screw', NB['J4'][0], 8.0) if 'J4' in NB else None; print('  screw tip to the pitch motor body (nominal):', None if _sj is None else round(_sj[0], 2), flush=True)
except Exception as e: note('screw checks failed: ' + str(e)[:80])
RES['own'] = OWN; RES['exact'] = EX; dump()

# ---- driver access at home: the d6 x 50 envelope from outboard
TT = cKDTree(TP); TOOLR = {}
for k, (pts, li, kind) in NB.items():
    R_, o_ = xform(li, {}); Q = pts @ R_.T + o_
    m = np.all((Q > TP.min(0) - 6) & (Q < TP.max(0) + 6), axis=1)
    if m.any():
        d = TT.query(Q[m], distance_upper_bound=6.0)[0]
        if np.isfinite(d.min()): TOOLR[k] = round(float(d.min()), 2)
G['driver_access_home'] = bool(min(TOOLR.values(), default=99.0) >= 0.5)
print('row driver access at home (d6 x 50 from outboard on the screw axis): bodies within 6:', dict(sorted(TOOLR.items(), key=lambda kv: kv[1])), '| need 0.5', flush=True)

# ---- on / off: the lid lifts straight up (z) with the fork at home and the fork-leg covers on; the forearm halves slide off sideways with the lid on
def slide(ax, sgn, steps, names, cap=6.0):
    out = {}
    for k in names:
        if k not in NB: continue
        R_, o_ = xform(NB[k][1], {}); Q = NB[k][0] @ R_.T + o_; best = (99.0, 0.0)
        for s_ in steps:
            Qs = Q.copy(); Qs[:, ax] += sgn * s_
            for tk in ('lid', 'screw') if ax == 1 else ('lid',):
                r_ = near(tk, Qs, cap)
                if r_ is not None and r_[0] < best[0]: best = (round(r_[0], 2), float(s_))
        out[k] = dict(min=best[0], at_travel=best[1])
    return out
LIFT = slide(2, -1.0, np.arange(0.0, 40.01, 1.0), [k for k in NB if k != 'B3u'])           # neighbours moved DOWN = lid moved up (the screw is out)
LIFT = {k: v for k, v in LIFT.items() if v['min'] < 6.0}
G['lid_lifts_off_with_fork_covers_on'] = bool(min([v['min'] for v in LIFT.values()], default=99.0) >= 1.0)
print('slide-off lid +z 0..40 at home, fork-leg covers on (screw out first; the wall under the key / beside the ear and lip is a straight prism in z, not in this row):', dict(sorted(LIFT.items(), key=lambda kv: kv[1]['min'])), '| need 1.0', flush=True)
SLO = slide(1, 1.0, np.arange(0.0, 70.01, 1.0), ['CV3_out']); SLI = slide(1, -1.0, np.arange(0.0, 70.01, 1.0), ['CV3_in'])
G['forearm_covers_slide_off_with_lid_on'] = bool(min([v['min'] for v in list(SLO.values()) + list(SLI.values())], default=99.0) >= 1.0) and bool(SLO) and bool(SLI)
print('slide-off forearm halves with the lid and its screw on: outboard half +y 0..70', SLO, '| inboard half -y 0..70', SLI, '| need 1.0', flush=True)
RES['tool'] = TOOLR; RES['lift'] = LIFT; RES['slide_cv3'] = dict(out=SLO, inn=SLI); dump()

# ---- COVERAGE from above at home (the method of soap_wrist.py: 1.5 cells, a cover cell counts when it is over the top-most point of the target in that cell)
def covg(target, covers):
    lo = target[:, :2].min(0) - 3.0; shp = tuple(int(c_) for c_ in np.ceil((target[:, :2].max(0) + 3.0 - lo) / 1.5).astype(int) + 1)
    def dm(P_):
        ij = np.floor((P_[:, :2] - lo) / 1.5).astype(int); ok = np.all((ij >= 0) & (ij < np.array(shp)), axis=1); M_ = np.full(shp, -1e9); np.maximum.at(M_, (ij[ok, 0], ij[ok, 1]), P_[ok, 2]); return M_
    Mm, Mc = dm(target), dm(covers); has = Mm > -1e8
    return round(100.0 * float(((Mc >= Mm - 0.3) & has).sum()) / max(int(has.sum()), 1), 1), round(float(has.sum()) * 2.25 / 100.0, 1)
try:
    home = {k: (pts @ xform(li, {})[0].T + xform(li, {})[1]) for k, (pts, li, kind) in NB.items()}
    cov0 = np.vstack([home[k] for k in home if NB[k][2] == 'cover']); cov1 = np.vstack([cov0, LP])
    gy, gx = np.meshgrid(np.arange(TAP_IN['y_inner'] + 0.75, FO0, 1.5), np.arange(FWE + 0.75, X4 + HF, 1.5))
    TG = {'pitch motor (whole body)': home.get('J4'),
          'pitch motor between the walls': None if 'J4' not in home else home['J4'][home['J4'][:, 1] < FO0],
          'opening between the forearm walls, sheet end to the round end (x %.0f..%.0f, y %.1f..%.1f)' % (FWE, X4 + HF, TAP_IN['y_inner'], FO0): np.c_[gx.ravel(), gy.ravel(), np.full(gx.size, Z4 + 20.0)],
          'cable bay part of it (y < 0)': np.c_[gx.ravel(), gy.ravel(), np.full(gx.size, Z4 + 20.0)][gy.ravel() < 0.0],
          'motor part of it (y >= 0)': np.c_[gx.ravel(), gy.ravel(), np.full(gx.size, Z4 + 20.0)][gy.ravel() >= 0.0],
          'wrist fork metal (link 4)': np.vstack([home[k] for k in home if NB[k][1] == 4 and NB[k][2] not in ('cover', 'screw')])}
    COVG = {}
    for k, tg in TG.items():
        if tg is None or not len(tg): continue
        a_, cm2 = covg(tg, cov0); b_, _ = covg(tg, cov1); COVG[k] = dict(without_lid=a_, with_lid=b_, top_view_cm2=cm2)
        print('COVERAGE from above, %s: without the lid %.0f %% | with the lid %.0f %% | top-view area %.1f cm2' % (k, a_, b_, cm2), flush=True)
    RES['coverage_top'] = COVG
except Exception as e: note('coverage failed: ' + str(e)[:120])
dump()
if not SW:
    V_ = dict(G); RES['gates'] = V_; dump()
    print('pass_own_only', V_, '| False:', [k for k, v in V_.items() if not v], '| NOT evaluated (SW=0): fork_side_ge_2, cables_ge_3', flush=True)
    print('done (SW=0)', round(time.time() - t0), 's', flush=True); sys.exit(3 if not G['one_valid_solid'] else 0 if all(V_.values()) else 2)

# ---- the fork side over the whole pitch range (K-SWEEPMETAL1: metal, motors, prints, screws AND covers of links 4 / 5 / 6), need 2
SWR = {}; nposes = 0
for k, (pts, li, kind) in NB.items():
    if li < 4: continue
    grid = [(a, 0.0, 0.0) for a in Q4G] if li == 4 else [(a, b, 0.0) for a in Q4G for b in Q5G] if li == 5 else [(a, b, c) for a in Q4G[::3] for b in Q5G for c in Q6G]
    best = {}
    for q4, q5, q6 in grid:
        if not fw_all(186.0, 0.0, q4, q5, q6): continue
        R_, o_ = xform(li, {4: q4, 5: q5, 6: q6}); Q = pts @ R_.T + o_; nposes += 1
        for tk in ('lid', 'screw'):
            r_ = near(tk, Q, 8.0)
            if r_ is not None and r_[0] < best.get(tk, (99.0,))[0]: best[tk] = (round(r_[0], 2), dict(q4=q4, q5=q5, q6=q6), r1(r_[1]), r1(r_[2]))
    for tk, b_ in best.items(): SWR[k + ' / ' + tk] = dict(min=b_[0], pose=b_[1], at=b_[2], lid_at=b_[3], kind=kind, link=li)
    print('sweep1 %s link %d done' % (k, li), {tk: b_[0] for tk, b_ in best.items()}, round(time.time() - t0), 's', flush=True)
for k, v in sorted(SWR.items(), key=lambda kv: kv[1]['min']): print('  row fork side', k, v, flush=True)
_m = min(SWR.items(), key=lambda kv: kv[1]['min']) if SWR else None
G['fork_side_ge_2'] = bool(SWR) and _m[1]['min'] >= 2.0
print('row fork side vs lid + screw over q4 %s (1 deg; link 5 x q5 %s; link 6 every 3 deg x q5 x q6 %s) | poses %d | min %s | need 2 | verdict row %s' % ((float(Q4G[0]), float(Q4G[-1])), Q5G, Q6G, nposes, _m, 'PASS' if G['fork_side_ge_2'] else 'FAIL'), flush=True)
RES['fork_side'] = SWR; dump()

# ---- cables: every modelled run of links 3 / 4 / 5 (cable_screen.py items; the pitch-joint loops are the measured-shape files in v2_arm_r14/diag/loops), need 3 to the lid and its screw
CAB = {}
try:
    src = open(os.path.join(HERE, 'cable_screen.py')).read(); src = src[:src.index('def gap(')]
    cs = {'__name__': 'cs', '__file__': os.path.join(HERE, 'cable_screen.py')}
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, 'cable_screen_head', 'exec'), cs)
    items, QR, fk, allowed = cs['items'], cs['QR'], cs['fk'], cs['allowed']
    for n_, L_, dc, xc, own in items:
        n_ = str(n_)
        if L_ not in (3, 4, 5): continue
        js = [j for j in range(min(L_, 3) + 1, max(L_, 3) + 1) if j not in own]
        if len(js) > 2: continue
        grids = [np.unique(np.r_[0.0, np.linspace(QR[j][0], QR[j][1], 59 if j == 4 else 7)]) for j in js]; xc = np.asarray(xc, float); best = (99.0,)
        for combo in (itertools.product(*grids) if js else [()]):
            q = {int(a): float(b) for a, b in dict(own).items()}; q.update({int(j): float(v) for j, v in zip(js, combo)})
            if not allowed(q): continue
            Rc, tc = fk(L_, q); Rs, ts = fk(3, q); loc = (xc @ Rc.T + tc - ts) @ Rs                    # the cable in the forearm's frame = the home frame of the lid
            for tk in ('lid', 'screw'):
                r_ = near(tk, loc, 14.0)
                if r_ is not None and r_[0] - dc / 2.0 < best[0]: best = (round(r_[0] - dc / 2.0, 2), {k: round(v) for k, v in q.items()}, r1(r_[1]), r1(r_[2]), tk)
        if best[0] < 20.0: CAB[n_] = dict(min=best[0], pose=best[1], at=best[2], lid_at=best[3], body=best[4], d=dc, link=L_)
    for k, v in sorted(CAB.items(), key=lambda kv: kv[1]['min']): print('  row cable', k, v, flush=True)
    _c = min(CAB.items(), key=lambda kv: kv[1]['min']) if CAB else ('none within 14', dict(min=99.0))
    G['cables_ge_3'] = bool(_c[1]['min'] >= 3.0)
    print('row cables vs lid + screw (surface distance, every modelled run of links 3 / 4 / 5; loop shapes exist at 15 pitch angles -80 .. 85) | min %s | need 3 | verdict row %s' % (_c, 'PASS' if G['cables_ge_3'] else 'FAIL'), flush=True)
except Exception as e:
    G['cables_ge_3'] = False; note('cable row failed (gate False): ' + repr(e)[:160])
RES['cables'] = CAB

RES['gates'] = G; RES['notes'] = NOTES; dump()
print('PRINT: on its flat top, open side up (as a tray): the drum quarter rises from the bed as a curved wall, lips, key and ear stand up from the skin; the boss axis is horizontal (a d3.4 hole'
      ' printed sideways: ream with a 3.4 drill if tight). No support. 0.20 Standard, PETG. Bed footprint about %.0f x %.0f.' % (X4 + RO - XA, FO1 + GE + SEAT + (CB_H if CBORE else 0) - Y0), flush=True)
print('VERDICT lid', G, flush=True)
print('all_true_lid', all(G.values()), '| False:', [k for k, v in G.items() if not v], flush=True)
print('done', round(time.time() - t0), 's', flush=True)
sys.exit(3 if not G['one_valid_solid'] else 0 if all(G.values()) else 2)
