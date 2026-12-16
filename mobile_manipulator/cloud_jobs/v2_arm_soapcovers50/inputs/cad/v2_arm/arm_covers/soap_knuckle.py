"""Rev 3 (2026-12-16): one ISO 7089 M4 washer (Bolt Depot #4514) under each flanged head. The printed boss is now 2.0 high (was 2.8) and r 5.0 (was 4.5), flush with the skin; washer 0.8 on top, so the head, the tip (K2 worst 0.94 past the B2u inner face, need <= 1.0) and the engagement (4.75) are as rev 2, and the washer (r 4.5) fills the space the old boss top had. Bearing 42.87 mm2 = 23.3 MPa at 0.6 N m (limit 24, as soap_upperarm.py); gate screws_bearing_stress_le_limit, measured on the solid. NOT RUN.
Rev 2 (2026-12-16): geometry as rev 1. + gate k2_tip_le_1p0_past_inner_face (K2 tip <= 1.0 past the B2u inner face at the longest screw on a low seat, nominal <= 0.5, full 4.75 engagement) + a SOLID line. NOT changed: the two heads still bear on print without a washer (see soap_upperarm.py rev 8 F1: about 64 / 75 MPa at 0.6 N m): open.
CV2_knuckle: strap over the open rear end of the upper-arm bar at J2 (link 2). PART 2: needs two NEW M3 taps (K1, K2) in the upper-arm bar, which is frozen until the
simulation is through; nothing here is in the 12-16 metal order. Rev 1 (2026-12-16). NOT RUN: ast.parse + name scan + hand arithmetic only.

Why: the bar has no web behind x 0, so from behind the J2 joint is an open slot between the two walls (y -38 .. 23.9). User 12-15: close the gaps where possible.
Form: 0.8 PETG. Half cylinder about the J2 axis behind x 0, inner r HB + 1.23 = 45.3 (the bar's round end is R 44.07), y -36.4 .. 23.9 (2.1 beside the J2 can face at y -38.5,
  3.0 beside the B1 lip at y 26.9), with two flat tongues running forward to x 31: one 1.23 over the bar's top web, one 1.23 under its bottom web. A d9 boss on each tongue
  stands on the web at the tap. Goes on from behind along +x (the bosses slide along the webs), comes off along -x.
Taps (KT, the table the checks use; arm frame at home; flanged ISO 7380-2 M3 x 8, McMaster 97654A675, on a 2.8 seat):
  K1 B2c top web    (25.0, -8.0, zt2 206.27), top face, axis +z     K2 B2u bottom web (25.0, -8.0, zb2 118.13), bottom face, axis -z
  Hand checks: 35 outside the simulated box x 60..170 / z 115..200 (need 15); free edge x 0: 25.0; bends: K1 25.3 (inboard wall), K2 27.2 (outboard wall) / 20.5 (lip tab,
  from x 26); engagement 4.71 (shortest screw, high seat; need 4.5); the tip of the longest screw on a low seat ends 0.94 INSIDE the bar (a .187 web cannot hold 1.5 D and the tip).
  The head is not sunk: the seat (web + 2.8) is 0.77 over the tongue's outer face, the flanged head stands 1.85 over that: farthest point r 56.4 from J2.
Gates (all exact OCC unless said): one valid solid; taps (disc r pilot 1.25 + 1 t through the web is solid; box distance >= 15); own link 2 >= 1.2 outside the two boss seats
  (r 6 about the taps) and no overlap; band covers CV2_* >= 1.2; links 0 / 1 and the CV1_* covers >= 2.0 over q2 -10 .. 186 in 4 deg steps (strap + heads), screw tips >= 1.0
  to everything of links 0 / 1 / 2 but their own web over the same q2 (SPP / CORE sit inside the bar on link 1); links 3 .. 6 and CV3_* >= 2.0 over q3 -181.5 .. 5 in 7.5 deg
  steps with q4 .. q6 = 0 (LIMIT: wrist poses are not swept here); loops J2 / J3 >= 3.0 (cloud, tube radius taken off); slide-off along -x in 2 mm steps: no overlap > 0.5 mm3.
  Not done here: 0.4 % shrink (88 mm between the taps: 0.35, taken by the d4.0 hole at K2; K1 d3.4 is the datum), fine pose refinement, wrist poses, cable fixed runs.
Env: CHECK=0, RENDER=0. Outputs: out/soap/CV2_knuckle.step, soap_knuckle.json, CV2K_*.png.
"""
import os, sys, json, math, time, hashlib
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out', 'soap'); os.makedirs(OUT, exist_ok=True)
ARM = os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'arm_v2b.py')); LOOPD = os.path.join(os.path.dirname(ARM), 'diag', 'loops')
RENDER = int(os.environ.get('RENDER', '1')); CHECK = int(os.environ.get('CHECK', '1'))
CQW = os.environ.get('CQW', '/Users/yl526/Documents/ChatGPT/cad/products/cadquery-workshop')
os.environ['LIB'] = '1'; g = {'__file__': ARM, '__name__': 'arm_lib'}; t0 = time.time()
try: exec(compile(open(ARM).read(), ARM, 'exec'), g)
except SystemExit: pass
cq = g['cq']; P = g['P']; posed_one = g['posed_one']; GRIP_REAL = g['GRIP_REAL']; Z2 = g['Z2']; dist = g['dist']; cylS = g['cyl']; HB = g['HB']; TL = g['TL']; zt2 = g['zt2']; zb2 = g['zb2']
MD5 = hashlib.md5(open(ARM, 'rb').read()).hexdigest()[:8]; print('arm', MD5, round(time.time() - t0), 's', flush=True)
T = 0.8; OWN_GAP = 1.23; RI = HB + OWN_GAP; RO = RI + T; Y0, Y1 = -36.4, 23.9; XT = 31.0
KT = dict(K1=dict(part='B2c', x=25.0, y=-8.0, z=zt2, s=1.0, face='top web, top face', hole_r=1.7), K2=dict(part='B2u', x=25.0, y=-8.0, z=zb2, s=-1.0, face='bottom web, bottom face', hole_r=2.0))
WT = 0.8; W_RO, W_RI = 8.64 / 2, 4.48 / 2; FPRE = 0.6 / (0.2 * 0.003); BEAR_LIM = 24.0   # rev 3: ISO 7089 M4 washer (OD min, ID max), 0.6 N m, PETG limit (soap_upperarm.py rev 8)
SEAT = 2.8; SEAT_TOL = 0.2; BOSS_R = 5.0; SEAT_R = 6.0; PILOT_R = 1.25; ENG_NEED = 4.5
SCREW = dict(std='ISO 7380-2 M3 x 8 A2 flanged (McMaster 97654A675)', d=3.0, L=8.0, tol=0.29, head_d=6.9, head_h=1.65)
SIMBOX = (60.0, 170.0, 115.0, 200.0); SIM_NEED = 15.0
NEED_OWN, NEED_NB, NEED_TIP, NEED_CAB = 1.2, 2.0, 1.0, 3.0
def ybox(x0, x1, z0, z1, y0, y1): return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
def ycyl(cx, cz, r, y0, y1): return cq.Workplane('XZ').center(cx, cz).circle(r).extrude(-(y1 - y0)).translate((0, y0, 0))
def zcyl(cx, cy, r, z0, z1): return cq.Workplane('XY').center(cx, cy).circle(r).extrude(z1 - z0).translate((0, 0, z0))
def zspan(k, a, b):
    """z interval from a to b mm outward of tap k's face (outward = +z for K1, -z for K2), sorted"""
    t = KT[k]; return tuple(sorted((t['z'] + t['s'] * a, t['z'] + t['s'] * b)))
# ------------------------------------------------ the part
outer = ycyl(0, Z2, RO, Y0, Y1).union(ybox(0, XT, Z2 - RO, Z2 + RO, Y0, Y1))
inner = ycyl(0, Z2, RI, Y0 - 1, Y1 + 1).union(ybox(0, XT + 50, Z2 - RI, Z2 + RI, Y0 - 1, Y1 + 1))
strap = outer.cut(inner)
for k, t in KT.items(): z0, z1 = zspan(k, 0.0, SEAT - WT); strap = strap.union(zcyl(t['x'], t['y'], BOSS_R, z0, z1))
for k, t in KT.items(): z0, z1 = zspan(k, -1.0, SEAT + 5.0); strap = strap.cut(zcyl(t['x'], t['y'], t['hole_r'], z0, z1))
strap = strap.clean(); SV = strap.val(); bb = SV.BoundingBox()
RES = dict(arm=MD5, rev=3, washer='ISO 7089 M4 A2 under each head (OD 8.64..9.0, ID max 4.48, 0.8): printed boss %.1f + washer %.1f = under-head %.1f' % (SEAT - WT, WT, SEAT), status='PART 2: needs the new taps K1 / K2 in the frozen upper-arm bar; not in the 12-16 metal order', taps={k: dict(part=t['part'], xyz=[t['x'], t['y'], round(t['z'], 2)], face=t['face'], axis='+z' if t['s'] > 0 else '-z', hole_d=2 * t['hole_r']) for k, t in KT.items()},
           screw=SCREW, seat=SEAT, part=dict(solids=len(SV.Solids()), valid=bool(SV.isValid()), vol_cm3=round(SV.Volume() / 1000.0, 2), g_PETG=round(SV.Volume() / 1000.0 * 1.27, 1),
                                             bbox=[round(v, 1) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)]),
           print_note='on its side (y -36.4 edge on the bed): the U stands upright, no support, layer lines run round the strap; the two bosses print as short horizontal cylinders (bridged, r 4.5)',
           install='after the band covers, before or after the hub: push on from behind along +x until the holes line up, 2 screws from above / below, snug only (0.2 N m)')
print('CV2_knuckle', RES['part'], flush=True)
cq.exporters.export(strap, os.path.join(OUT, 'CV2_knuckle.step'))
def dump(): json.dump(RES, open(os.path.join(OUT, 'soap_knuckle.json'), 'w'), indent=1, default=str)
dump()
def bbhit(a, b, tol=0.0): return not (a.xmax < b.xmin - tol or b.xmax < a.xmin - tol or a.ymax < b.ymin - tol or b.ymax < a.ymin - tol or a.zmax < b.zmin - tol or b.zmax < a.zmin - tol)
def cloud(s, h=1.0):
    vs, ts = s.tessellate(0.05, 0.2); v = np.array([(p.x, p.y, p.z) for p in vs]); o = [v]
    for a, b, c in ts:
        A, B, C = v[a], v[b], v[c]; n = min(int(max(np.linalg.norm(A - B), np.linalg.norm(B - C), np.linalg.norm(A - C)) / h) + 1, 60)
        if n < 2: continue
        i, j = np.meshgrid(range(n + 1), range(n + 1)); m = i + j <= n; i, j = i[m] / n, j[m] / n; o.append(A + i[:, None] * (B - A) + j[:, None] * (C - A))
    return np.vstack(o)
VERDICT = {}
_bb = SV.BoundingBox(); print('SOLID CV2_knuckle vol %.1f bbox %.2f %.2f %.2f %.2f %.2f %.2f valid %s solids %d' % (SV.Volume(), _bb.xmin, _bb.xmax, _bb.ymin, _bb.ymax, _bb.zmin, _bb.zmax, bool(SV.isValid()), len(SV.Solids())), flush=True)   # rev 2
if CHECK:
    S = {}                                                         # name -> (solid, link, group)
    for k, (s_, li, kind) in P.items(): S[k] = (GRIP_REAL if k == 'GRIP' else s_, li, kind)
    INPUTS = {}
    for f, li in (('CV1_hub', 1), ('CV1_front', 1), ('CV1_rear', 1), ('CV1_cheek', 1), ('CV2_out', 2), ('CV2_in', 2), ('CV3_out', 3), ('CV3_in', 3)):
        p_ = os.path.join(OUT, f + '.step')
        if os.path.exists(p_): S[f] = (cq.importers.importStep(p_).val(), li, 'cover'); INPUTS[f] = hashlib.md5(open(p_, 'rb').read()).hexdigest()[:8]; print('input', f, INPUTS[f], flush=True)
        else: INPUTS[f] = 'MISSING'; print('MISSING', p_, flush=True)
    RES['inputs'] = INPUTS; need_in = ('CV1_hub', 'CV1_front', 'CV1_rear', 'CV2_out', 'CV2_in', 'CV3_out', 'CV3_in'); VERDICT['inputs_complete'] = all(INPUTS[f] != 'MISSING' for f in need_in)
    # ---- screw bodies: head (high seat) and tip (longest screw on a low seat, from the web's outer face inward)
    Ls, Ll = SCREW['L'] - SCREW['tol'], SCREW['L'] + SCREW['tol']; HEAD = {}; TIP = {}; scr = {}
    for k, t in KT.items():
        z0, z1 = zspan(k, SEAT, SEAT + SEAT_TOL + SCREW['head_h']); HEAD[k] = zcyl(t['x'], t['y'], SCREW['head_d'] / 2, z0, z1).val()
        reach = Ll + SEAT_TOL - SEAT; z0, z1 = zspan(k, -reach, -0.05); TIP[k] = zcyl(t['x'], t['y'], SCREW['d'] / 2, z0, z1).val()
        eng = [round(min(Ls - SEAT - SEAT_TOL, TL), 2), round(min(SCREW['L'] - SEAT, TL), 2), round(min(Ll - SEAT + SEAT_TOL, TL), 2)]
        scr[k] = dict(engagement=eng, engagement_ok=bool(eng[0] >= ENG_NEED), tip_past_inner_face=[round(Ls - SEAT - SEAT_TOL - TL, 2), round(SCREW['L'] - SEAT - TL, 2), round(reach - TL, 2)],
                      columns='shortest screw on the high seat / nominal / longest screw on the low seat', head_top_over_tongue=round(SEAT + SEAT_TOL + SCREW['head_h'] - (RO - HB), 2),
                      **(dict(k2_tip_limit=dict(need_worst_le=1.0, need_nominal_le=0.5, worst=round(reach - TL, 2), nominal=round(SCREW['L'] - SEAT - TL, 2), z_limit=123.9, why='spring 1 coil 2.6 from the B2u inner face at q2 186 (arm session 12-16)',
                                               ok=bool(reach - TL <= 1.0 + 1e-9 and SCREW['L'] - SEAT - TL <= 0.5 + 1e-9 and eng[1] >= TL - 1e-9))) if k == 'K2' else {}),
                      head_far_point_r_from_J2=round(math.hypot(t['x'] + SCREW['head_d'] / 2, HB + SEAT + SEAT_TOL + SCREW['head_h']), 1), head_note='NOT sunk: washer + head stand proud of the tongue')
    for k, t in KT.items():                                         # rev 3: washer ring on the printed boss top, measured on the solid
        z0, z1 = zspan(k, SEAT - WT - 0.06, SEAT - WT - 0.01); ar_ = zcyl(t['x'], t['y'], W_RO, z0, z1).cut(zcyl(t['x'], t['y'], W_RI, z0 - 1.0, z1 + 1.0)).val().intersect(SV).Volume() / 0.05
        scr[k].update(washer='ISO 7089 M4', printed_boss_h=SEAT - WT, bearing_area_min_mm2=round(ar_, 2), bearing_full_annulus_mm2=round(math.pi * (W_RO ** 2 - W_RI ** 2), 2), bearing_stress_MPa_at_design_torque=round(FPRE / ar_, 1) if ar_ > 0 else None, bearing_limit_MPa=BEAR_LIM, bearing_stress_ok=bool(ar_ > 0 and FPRE / ar_ <= BEAR_LIM + 1e-3))
    VERDICT['screws_bearing_stress_le_limit'] = all(v.get('bearing_stress_ok') for v in scr.values())
    # ---- tap rule on the solid webs
    tap = {}
    for k, t in KT.items():
        try:
            web = S[t['part']][0]; zi0, zi1 = zspan(k, -TL + 0.2, -0.2); dsc = zcyl(t['x'], t['y'], PILOT_R + TL, zi0, zi1).val(); fr = dsc.intersect(web).Volume() / dsc.Volume()
            dx = max(SIMBOX[0] - t['x'], t['x'] - SIMBOX[1], 0.0); dz = max(SIMBOX[2] - t['z'], t['z'] - SIMBOX[3], 0.0); db = math.hypot(dx, dz)
            tap[k] = dict(part=t['part'], solid_fraction_r_pilot_plus_1t=round(fr, 4), web_edge_bend_ok=bool(fr >= 0.999), outside_sim_box=round(db, 2), sim_box_ok=bool(db >= SIM_NEED), ok=bool(fr >= 0.999 and db >= SIM_NEED),
                          note='the disc test proves web >= 1 t to every hole and edge >= pilot + 1 t; the bend distances (hand: 25.3 / 27.2 / 20.5, need 12.5) are not measured here')
        except Exception as e: tap[k] = dict(error=str(e)[:120], ok=False)
    RES['tap_rule'] = tap; print('taps (part 2)', tap, flush=True); VERDICT['taps_ok'] = all(v.get('ok') for v in tap.values())
    # ---- own link (2), static at home: the part without its two seat zones against every link-2 body; whole part: no overlap
    seatv = None
    for k, t in KT.items(): z0, z1 = zspan(k, -0.5, SEAT + 0.1); c_ = zcyl(t['x'], t['y'], SEAT_R, z0, z1); seatv = c_ if seatv is None else seatv.union(c_)
    PNS = strap.cut(seatv).val(); pb = SV.BoundingBox(); own = {}; ovl = {}
    for k, (s_, li, gp) in S.items():
        if li != 2 or not bbhit(pb, s_.BoundingBox(), 8.0): continue
        try:
            d_ = dist(PNS, s_); own[k] = round(d_, 3); v_ = SV.intersect(s_).Volume()
            if v_ > 0.01: ovl[k] = round(v_, 3)
        except Exception as e: own[k] = 'failed: %s' % str(e)[:60]
    RES['own_link2_gap_outside_seats'] = dict(sorted(own.items(), key=lambda kv: kv[1] if isinstance(kv[1], float) else -1.0)); RES['own_overlap_mm3'] = ovl
    own_low = {k: v for k, v in own.items() if not isinstance(v, float) or v < NEED_OWN}; print('own link 2 (need %g outside the seats)' % NEED_OWN, RES['own_link2_gap_outside_seats'], '| under need', own_low, '| overlap', ovl, flush=True)
    VERDICT['own'] = bool(own) and not own_low and not ovl
    for k in TIP:                                                  # tips at home against link 2 but their own web
        tb = TIP[k].BoundingBox(); r_ = {}
        for kk, (s_, li, gp) in S.items():
            if li != 2 or kk == KT[k]['part'] or not bbhit(tb, s_.BoundingBox(), 8.0): continue
            r_[kk] = round(dist(TIP[k], s_), 3)
        scr[k]['tip_to_link2'] = dict(sorted(r_.items(), key=lambda kv: kv[1])) if r_ else '> 8 to everything'
    dump()
    # ---- links 0 / 1 over q2: strap + heads need 2.0, tips need 1.0
    MOV = [('strap', SV, NEED_NB)] + [('head_' + k, HEAD[k], NEED_NB) for k in HEAD] + [('tip_' + k, TIP[k], NEED_TIP) for k in TIP]
    L01 = [(k, s_, s_.BoundingBox()) for k, (s_, li, gp) in S.items() if li in (0, 1)]; sw = {}; t1 = time.time()
    for q2 in np.arange(-10.0, 186.1, 4.0):
        for nm, b_, need in MOV:
            m_ = posed_one(b_, 2, {2: float(q2)}); mb = m_.BoundingBox()
            for k, s_, sb in L01:
                if not bbhit(mb, sb, 8.0): continue
                try: d_ = dist(m_, s_)
                except Exception: d_ = -1.0
                key = nm + ' | ' + k
                if key not in sw or d_ < sw[key][0]: sw[key] = (round(d_, 3), float(q2), need)
    RES['q2_sweep_links01'] = dict(sorted(sw.items(), key=lambda kv: kv[1][0] - kv[1][2])); low = {k: v for k, v in sw.items() if v[0] < v[2]}
    print('q2 sweep against links 0 / 1 (gap, q2, need), nearest 12:', list(RES['q2_sweep_links01'].items())[:12], '| under need', low, round(time.time() - t1), 's', flush=True); VERDICT['q2_links01'] = not low
    for k in TIP: scr[k]['tip_to_links01_over_q2'] = {kk.split(' | ')[1]: v for kk, v in sw.items() if kk.startswith('tip_' + k)} or '> 8 to everything'
    VERDICT['k2_tip_le_1p0_past_inner_face'] = bool(scr.get('K2', {}).get('k2_tip_limit', {}).get('ok'))   # rev 2 (arm session 12-16): hard limit, worst screw + 0.29 on a seat 0.2 low
    RES['screws'] = scr; VERDICT['screws'] = all(v['engagement_ok'] for v in scr.values()) and all(not isinstance(v['tip_to_link2'], dict) or min(v['tip_to_link2'].values()) >= NEED_TIP for v in scr.values())
    for k in scr: print('  screw', k, scr[k], flush=True)
    dump()
    # ---- links 3..6 over q3 (q4..q6 = 0): strap + heads static, need 2.0
    L36 = [(k, s_) for k, (s_, li, gp) in S.items() if li >= 3]; fd = {}; t1 = time.time(); STAT = [('strap', SV, pb)] + [('head_' + k, HEAD[k], HEAD[k].BoundingBox()) for k in HEAD]
    for q3 in np.arange(-181.5, 5.01, 7.5):
        for k, s_ in L36:
            m_ = posed_one(s_, S[k][1], {3: float(q3)}); mb = m_.BoundingBox()
            for nm, b_, sb in STAT:
                if not bbhit(mb, sb, 8.0): continue
                try: d_ = dist(m_, b_)
                except Exception: d_ = -1.0
                key = nm + ' | ' + k
                if key not in fd or d_ < fd[key][0]: fd[key] = (round(d_, 3), float(q3))
    RES['q3_sweep_links3to6'] = dict(sorted(fd.items(), key=lambda kv: kv[1][0])); low = {k: v for k, v in fd.items() if v[0] < NEED_NB}
    print('q3 sweep, links 3..6 with q4..q6 = 0 (gap, q3; need %g; nothing listed = nothing within 8):' % NEED_NB, list(RES['q3_sweep_links3to6'].items())[:12], '| under need', low, round(time.time() - t1), 's', flush=True); VERDICT['q3_links3to6'] = not low
    # ---- band covers (same link): need 1.2
    c2 = {k: round(dist(SV, S[k][0]), 3) for k in ('CV2_out', 'CV2_in') if k in S}; RES['band_cover_gap'] = c2; print('band covers', c2, flush=True); VERDICT['band_covers'] = len(c2) == 2 and all(v >= NEED_OWN for v in c2.values())
    # ---- loops J2 (moves with q2 against link 2) and J3 (link-2 frame, moves with q3): cloud distance minus the tube radius, need 3.0
    cab = {}
    try:
        z = np.load(os.path.join(LOOPD, 'J2.npz')); r_ = float(z['d']) / 2; worst = (1e9, None)
        for q2, pp in zip(z['q'], z['pts']):
            tr = cKDTree(np.vstack([cloud(posed_one(b_, 2, {2: float(q2)})) for b_ in [SV] + list(HEAD.values())])); d_ = float(tr.query(pp)[0].min()) - r_
            if d_ < worst[0]: worst = (round(d_, 2), float(q2))
        cab['loop J2'] = worst
        z = np.load(os.path.join(LOOPD, 'J3.npz')); r_ = float(z['d']) / 2; tr = cKDTree(np.vstack([cloud(b_) for b_ in [SV] + list(HEAD.values())])); worst = (1e9, None)
        for q3, pp in zip(z['q'], z['pts']):
            d_ = float(tr.query(pp)[0].min()) - r_
            if d_ < worst[0]: worst = (round(d_, 2), float(q3))
        cab['loop J3'] = worst
    except Exception as e: cab['error'] = str(e)[:120]
    RES['cables'] = cab; print('loops (gap, pose; need %g)' % NEED_CAB, cab, flush=True); VERDICT['cables'] = 'error' not in cab and len(cab) == 2 and all(v[0] >= NEED_CAB for v in cab.values())
    # ---- slide-off along -x at home against links 0 / 1 / 2 and the covers: exact overlap, 2 mm steps
    sl = {}; HOME = [(k, s_, s_.BoundingBox()) for k, (s_, li, gp) in S.items() if li in (0, 1, 2)]
    for step in [1.0] + [float(v) for v in range(2, 111, 2)]:
        mv = SV.translate(cq.Vector(-step, 0, 0)); mb = mv.BoundingBox()
        for k, s_, sb in HOME:
            if not bbhit(mb, sb): continue
            try:
                v_ = mv.intersect(s_).Volume()
                if v_ > 0.5: sl.setdefault('%g' % step, {})[k] = round(v_, 2)
            except Exception as e: sl.setdefault('%g' % step, {})[k] = 'failed: %s' % str(e)[:60]
    RES['slide_off_hooks_mm3'] = sl; print('slide-off along -x, home (need {})', sl, flush=True); VERDICT['slide_off'] = not sl
    VERDICT['one_valid_solid'] = RES['part']['solids'] == 1 and RES['part']['valid']
    RES['verdict'] = VERDICT; RES['all_true'] = all(VERDICT.values()); RES['not_done'] = ['0.4 % shrink', 'wrist poses q4..q6', 'fine pose refinement', 'fixed cable runs', 'bend distances measured on the solid']
    print('VERDICT', VERDICT, flush=True); print('all_true', RES['all_true'], '| not True now:', [k for k, v in VERDICT.items() if not v], '| PART 2: taps K1 / K2 are not released', flush=True); dump()
if RENDER:
    try:
        sys.path.insert(0, CQW); from cqw import render as R
    except Exception as e: print('renders skipped: cqw not importable from', CQW, e, flush=True); R = None
    if R is not None:
        COL = dict(screw=(0.25, 0.25, 0.27), bracket=(0.55, 0.57, 0.6), motor=(0.16, 0.16, 0.18), rotor=(0.35, 0.35, 0.38), proxy=(0.62, 0.66, 0.72), bought=(0.8, 0.62, 0.35), spring=(0.55, 0.62, 0.2), print=(0.22, 0.22, 0.24))
        W = (0.95, 0.95, 0.93); GR = (0.8, 0.8, 0.82)
        def scene(q, with_strap=True):
            it = []
            def add(s, col):
                Pp, Tt, _ = R._tris(s, 0.3); it.append((Pp, Tt, np.tile(col, (len(Tt), 1)), []))
            for k, (s_, li, kind) in P.items():
                if k == 'GRIP' or kind == 'capenv' or k.startswith('h_CVsk'): continue
                add(posed_one(s_, li, q), COL.get(kind, (0.6, 0.6, 0.6)))
            for f, li in (('CV1_hub', 1), ('CV1_front', 1), ('CV1_rear', 1), ('CV1_cheek', 1), ('CV2_out', 2), ('CV2_in', 2), ('CV3_out', 3), ('CV3_in', 3)):
                p_ = os.path.join(OUT, f + '.step')
                if os.path.exists(p_): add(posed_one(cq.importers.importStep(p_).val(), li, q), GR)
            if with_strap: add(posed_one(SV, 2, q), W)
            return R._vtk_scene(it, (1500, 1050))
        def shot(vt, dvec, path, f, sc):
            vtk_, ren, w = vt; cam = ren.GetActiveCamera(); cam.ParallelProjectionOn(); f = np.array(f, float); d = np.asarray(dvec, float); d /= np.linalg.norm(d)
            cam.SetFocalPoint(*f); cam.SetPosition(*(f + 3000 * d)); cam.SetViewUp(0, 0, 1); cam.SetParallelScale(sc); ren.ResetCameraClippingRange()
            light = vtk_.vtkLight(); light.SetLightTypeToCameraLight(); light.SetPosition(0.3, 0.6, 1); ren.RemoveAllLights(); ren.AddLight(light)
            w.Render(); f_ = vtk_.vtkWindowToImageFilter(); f_.SetInput(w); f_.ReadFrontBufferOff(); f_.Update()
            wr = vtk_.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(f_.GetOutputPort()); wr.Write(); print('wrote', path, flush=True)
        try:
            va = scene({}); vb = scene({}, with_strap=False)
            for vn, d in (('rear', (-1, 0.001, 0.2)), ('rear_out', (-1, 1, 0.5)), ('rear_in', (-1, -1, 0.5)), ('top', (0.001, 0.001, 1)), ('under', (-0.4, 0.3, -1))):
                shot(va, d, os.path.join(OUT, 'CV2K_%s.png' % vn), (0, -10, 162), 110)
            shot(vb, (-1, 1, 0.5), os.path.join(OUT, 'CV2K_rear_out_without.png'), (0, -10, 162), 110)
            for q2_ in (-10.0, 90.0, 186.0): shot(scene({2: q2_}), (-0.6, 1, 0.4), os.path.join(OUT, 'CV2K_q2_%g.png' % q2_), (0, -10, 162), 150)
            Pp, Tt, _ = R._tris(SV, 0.2); shot(R._vtk_scene([(Pp, Tt, np.tile(W, (len(Tt), 1)), [])], (1500, 1050)), (1, -0.6, 0.5), os.path.join(OUT, 'CV2K_alone_inside.png'), (0, -6, 162), 70)
            print('render colour map (K-RENDERCOLOR1): the strap white, the other covers light grey (0.8, 0.8, 0.82), metal by kind', flush=True)
        except Exception as e: print('renders failed:', repr(e), flush=True)
print('done', round(time.time() - t0), 's', flush=True)
