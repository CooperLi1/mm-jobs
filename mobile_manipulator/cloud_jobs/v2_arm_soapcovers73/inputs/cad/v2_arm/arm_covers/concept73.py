"""concept73.py: CONCEPT E4 = concept E3 (concept72.py, job 72) with a new body-side shoulder slice in TWO variants and the fixes from the coordinator's look at E3.
PICTURES ONLY: solid white bodies, nothing gated. Run twice: SHOULDER=a and SHOULDER=b (everything but the body-side shoulder slice is identical).
Cable hump keep-out (arm owner, cad/v2_arm_r14/diag/j2_hump_1217/envelope.json, md5 04def4fd): about the shoulder axis (x 0, z 162.2, along y), y -78..-50:
r <= 72 all round, plus r <= 128 over 95..235 deg (from +x toward +z). Corners (-11.2, 289.7) and (-73.4, 57.4).
  E1  SHOULDER=a  ONE round drum, eccentric: the smallest circle holding the keep-out is the circle on the chord between the two sector corners (everything else
                  lies inside it), plus 3 margin: centre x -42.3, z 173.5 (11.3 above and 42.3 behind the shoulder axis), r 123.3. y -99 .. -50 (it also covers the
                  motor end, so there is no separate motor cap), R 20 round on its body-side face. Bottom cut flat at z 56.1 (2.7 over the tray lid; only seen from below).
      SHOULDER=b  a fairing: one outline of true arcs and tangent lines: front circle r 78 about the shoulder axis, R 30 shoulders, the hump's own arc r 131
                  (128 + 3) over 95..235 deg; y -86 .. -50, R 10 round on its body-side face; motor cap r 78 behind it as in E3; same flat bottom at z 56.1;
                  the crease where its lower rear enters the turret gets a concave blend R 25 (or smaller, NOTE) if the kernel accepts one.
      both        on the arm side the slice has a raised face to y -48.4 out to r 114.7 about the shoulder axis and is recessed to y -50 (the band's own edge) from
                  r 114.7 outward, so the spring post's head (r 126, y -47.5, 13 across) and its cover blister pass 2 mm clear; a link-1 face never runs over r 119..132 at
                  y -50..-48. Turret slot starts at y -48.4. Pedestal x +-70 under the slice (the yoke cheek's lower front corner, x 66, z 68.5..118). The E4 draft's
                  round boss over the motor's arm-side end is gone (the arm owner's inner cable ring, link 2, r 61..64, runs there).
  E2  upper arm: thick body-side panel to y -46.4 (2 mm from the slice's raised face) from the shoulder to 76 short of the elbow, hole r 62 round the motor can;
      a round blister r 9 to y -48.0 over the spring post's head; outer panel from x 72 (covers the button head 109 from the shoulder axis).
  E3  forearm: slot for the wrist cable carrier arms y -27..-4 through the neck's round end, now r 38..54 and from 36 behind the wrist axis (the arms reach
      36 behind it at full tilt); unchanged otherwise.
  E4  fork: cheeks and bridge raised to the deck (one top level z 334, no plate standing on the body); deck as E3's footprint (x to 577) with R 12 front corners
      and its underside front edge rounded R 8; a concave lip r 46.5..52 about the wrist axis in the cable band (y -25..-6) behind the bridge (fork drum skin);
      cheek rear radius 41 about the wrist axis (was 47; the metal leg is r 30.2 there): at park the wrist axis is only 43.4 from the variant-a drum,
      so a 47 cheek would sit 3.6 inside it. Both variants get 41 so they stay identical away from the shoulder.
  E5  head as E3 + a lip ring r 29.6 on the cup's top edge inside the cap rim (1 mm under the cap), so the seam under the cap is not a black line.
  E6  collar as E3 (cone r 52 -> 69; the gripper bracket corners r 47.6 start at x 680.5).
Frame: x forward, y outboard, z up, mm, home pose; every body is drawn on its own link at home.
Run (cloud, must sit in cad/v2_arm/arm_covers): SHOULDER=a python3 -u concept73.py   -> out/concept73/E4a/*.step + concept73.json   (same with b -> E4b)
Never ran on this Mac (no CAD kernel): py_compile only; the bodies were checked with a numpy model of the same numbers (notes: out/concept73_notes.md)."""
import os, sys, json, math, time, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); VAR = (os.environ.get('SHOULDER') or 'a').strip().lower()[:1]; assert VAR in ('a', 'b'), 'SHOULDER must be a or b'; CONCEPT = 'E4' + VAR
OUT = os.path.join(HERE, 'out', 'concept73', CONCEPT); os.makedirs(OUT, exist_ok=True)
ARM = os.environ.get('ARM73') or os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'arm_v2b.py'))
os.environ['LIB'] = '1'; g = {'__file__': ARM, '__name__': 'arm_lib'}; t0 = time.time()
try: exec(compile(open(ARM).read(), ARM, 'exec'), g)
except SystemExit: pass
cq = g['cq']; box = g['box']; cyl = g['cyl']
MD5 = hashlib.md5(open(ARM, 'rb').read()).hexdigest()[:8]; print('arm', MD5, round(time.time() - t0), 's', flush=True)
SMD5 = hashlib.md5(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:8]; print('script concept73.py md5', SMD5, 'CONCEPT', CONCEPT, 'SHOULDER', VAR, flush=True)
def gv(k, d):
    try: return float(g.get(k, d))
    except Exception: return float(d)
Z2 = gv('Z2', 162.2); X3 = gv('X3', 264.0); Z3 = gv('Z3', 162.2); X4 = gv('X4', 509.0); Z4 = gv('Z4', 292.2); X5 = gv('X5', 595.0); ZR = Z4 - gv('TSH5', 0.762)
PETG = 1.27e-3; SKIN = 1.6
NOTES = []
def note(s): NOTES.append(s); print('NOTE', s, flush=True)
def W(s): return cq.Workplane('XY').add(s)
def ok(s):
    try: return bool(s.isValid()) and float(s.Volume()) > 0.0
    except Exception: return False
def fil(s, pick, radii, what):
    """fillet the edges pick(workplane) with the first radius of radii the kernel accepts; plain edges if none"""
    for r in radii:
        try:
            o = pick(W(s)).fillet(r).val()
            if ok(o):
                if r != radii[0]: note('FILLET SMALLER %s: r %g instead of %g' % (what, r, radii[0]))
                return o
        except Exception: pass
    note('FILLET FALLBACK %s (r %s): edges left plain' % (what, '/'.join('%g' % r for r in radii))); return s
def fuse(a, b, what):
    try:
        o = a.fuse(b)
        try:
            o2 = o.clean()
            if ok(o2): o = o2
        except Exception: pass
        if ok(o): return o
        raise ValueError('result not valid')
    except Exception as e:
        note('BOOLEAN FALLBACK %s: %s -> piece left out' % (what, str(e)[:80])); return a
def bop_cut(a, b, what):
    try:
        o = a.cut(b)
        if ok(o): return o
        raise ValueError('result not valid')
    except Exception as e:
        note('BOOLEAN FALLBACK %s: %s -> cut left out' % (what, str(e)[:80])); return a
def bop_common(a, b, what):
    try:
        o = a.intersect(b)
        if ok(o): return o
        raise ValueError('result not valid')
    except Exception as e:
        note('BOOLEAN FALLBACK %s: %s -> piece left out' % (what, str(e)[:80])); return None
def ycyl(r, x, z, y0, y1): return cyl(2.0 * r, (x, y0, z), (x, y1, z))
def hullprism(circles, plane, a0, a1):
    """prism over the convex hull of circles [(u, v, r)] (given in counter-clockwise order, true arcs + tangent lines). plane 'XZ': (x, z) from y a0 to a1; 'XY': (x, y) from z a0 to a1"""
    n = len(circles); tp = []
    for i in range(n):
        (ui, vi, ri), (uj, vj, rj) = circles[i], circles[(i + 1) % n]; du, dv = uj - ui, vj - vi; L = math.hypot(du, dv); du, dv = du / L, dv / L
        s = (ri - rj) / L; c = math.sqrt(max(0.0, 1.0 - s * s)); nu, nv = du * s + dv * c, dv * s - du * c          # outward normal of the tangent line (right of the travel direction)
        tp.append(((ui + ri * nu, vi + ri * nv), (uj + rj * nu, vj + rj * nv)))
    w = cq.Workplane('XZ', origin=(0, a0, 0)) if plane == 'XZ' else cq.Workplane('XY', origin=(0, 0, a0))
    w = w.moveTo(*tp[0][0])
    for i in range(n):
        j = (i + 1) % n; w = w.lineTo(*tp[i][1]); (uj, vj, rj) = circles[j]; pin, pout = tp[i][1], tp[j][0]
        ain = math.atan2(pin[1] - vj, pin[0] - uj); aout = math.atan2(pout[1] - vj, pout[0] - uj); da = (aout - ain) % (2 * math.pi)
        if da > 1e-4:
            am = ain + da / 2.0; mid = (uj + rj * math.cos(am), vj + rj * math.sin(am))
            w = w.threePointArc(mid, pout) if j != 0 else w.threePointArc(mid, tp[0][0])
    w = w.close()
    return w.extrude(-(a1 - a0)).val() if plane == 'XZ' else w.extrude(a1 - a0).val()
def rrect(x0, x1, y0, y1, z0, z1, r, what):
    """box with its four vertical edges rounded r (plain box if the kernel refuses)"""
    b_ = box(x0, x1, y0, y1, z0, z1)
    return fil(b_, lambda w: w.edges('|Z'), (r, r * 0.6), what)
def sector_xz(cx, cz, r0, r1, a0, a1, y0, y1):
    """ring sector about the y-parallel axis (cx, cz): radii r0..r1, angles a0..a1 deg (from +x toward +z), y0..y1; true arcs"""
    p = lambda r, a: (cx + r * math.cos(math.radians(a)), cz + r * math.sin(math.radians(a))); am = (a0 + a1) / 2.0
    w = (cq.Workplane('XZ', origin=(0, y0, 0)).moveTo(*p(r0, a0)).lineTo(*p(r1, a0)).threePointArc(p(r1, am), p(r1, a1)).lineTo(*p(r0, a1))
         .threePointArc(p(r0, am), p(r0, a0)).close())
    return w.extrude(-(y1 - y0)).val()

# ---------------------------------------------------------------- the cable hump and the drum of variant a (computed, not typed)
HUMP = dict(r0=72.0, r1=128.0, ang=(95.0, 235.0), y=(-78.0, -50.0), m=3.0)
_c = [(HUMP['r1'] * math.cos(math.radians(a_)), HUMP['r1'] * math.sin(math.radians(a_))) for a_ in HUMP['ang']]
DRUM_C = ((_c[0][0] + _c[1][0]) / 2.0, (_c[0][1] + _c[1][1]) / 2.0)                    # centre of the chord between the two sector corners (rel. to the shoulder axis)
DRUM_R0 = math.hypot(_c[0][0] - _c[1][0], _c[0][1] - _c[1][1]) / 2.0
def _inside_all():
    """the diametral circle of the two corners holds the whole keep-out: the r 72 circle and the r 128 arc (checked here, at 0.25 deg)"""
    worst = -1e9
    for k in range(1441):
        a_ = math.radians(k * 0.25); worst = max(worst, math.hypot(HUMP['r0'] * math.cos(a_) - DRUM_C[0], HUMP['r0'] * math.sin(a_) - DRUM_C[1]) - DRUM_R0)
    a0, a1 = HUMP['ang']
    for k in range(561):
        a_ = math.radians(a0 + (a1 - a0) * k / 560.0); worst = max(worst, math.hypot(HUMP['r1'] * math.cos(a_) - DRUM_C[0], HUMP['r1'] * math.sin(a_) - DRUM_C[1]) - DRUM_R0)
    return worst
_w = _inside_all(); assert _w <= 1e-6, 'keep-out not inside the corner circle (%.3f)' % _w
RDRUM = round(DRUM_R0 + HUMP['m'], 1)
print('SHOULDER drum (variant a): centre x %.2f z %.2f (%.1f behind, %.1f above the shoulder axis), radius %.2f + margin %.1f = %.1f'
      % (DRUM_C[0], Z2 + DRUM_C[1], -DRUM_C[0], DRUM_C[1], DRUM_R0, HUMP['m'], RDRUM), flush=True)

# ---------------------------------------------------------------- the numbers of the concept (one place)
S = dict(
    y2=(-37.5, 26.0), y2pad=28.2, y2padin=-39.8, y2pan=-46.4, x2pan=126.0, r2hole=62.0, pad2=(132.0, 60.0),   # upper-arm bar faces (metal walls -38 / 23.9); body-side panels; outer panel rear circle (x, r)
    blister=(123.25, Z2 - 24.5, 9.0, -48.0, -40.0),   # blister over the spring post's head (arm file PBX, PBZ: head 13 across, face y -47.5): centre x, z, radius, y range
    r2s=62.0, r2e=66.0,               # bar radius about the shoulder axis (motor can r 60) / the elbow axis
    drum_c=DRUM_C, rdrum=RDRUM, ydrum=(-99.0, -50.0), rdrum_edge=20.0,          # variant a
    yfair=(-86.0, -50.0), rF=78.0, rb=HUMP['r1'] + HUMP['m'], rcorn=30.0, r1in=78.0, y1in=(-104.0, -83.0),   # variant b: fairing y range, front circle, hump arc radius, shoulder rounds; motor cap
    yface=(-50.0, -48.4), rface=(66.0, 114.7), ztrim=56.1, ped_in=(70.0, -86.0),   # raised arm-side face of the slice (annulus about the shoulder axis); flat bottom; pedestal half width / far face
    r1out=62.0, y1out=(28.0, 54.0),   # shoulder drum, outer slice (cheek plate r 50 to y 39.6)
    rt=120.0, zt0=54.2, zt1=76.5, redge=14.0, rcove=25.0, rcol=81.0, zcol=104.0, zslot=78.5, yslot=-48.4,   # turret: disc radius, bottom (0.8 over the tray lid), flat top (plate top 74.92), rolled edge, cove, collar; slot for the upper arm
    y3=(-52.0, 53.0), r3r=52.0, x3r=X3 - 28.0, r3m=46.0, x3m=X4 - 95.0,          # forearm rear tube: faces, rear circle, front circle (its tip is 5 behind the fork cheeks)
    y3n=(-47.2, 51.5), r3w=44.5,                                                   # forearm neck inside the fork's reach (fork leg at -48.76, fork web passes at r 46)
    y3in=(-52.0, -40.5), y3out=(29.5, 53.0), xe2=X3 + 96.0,                        # elbow ears and the front circle of their outline (radius r3m)
    ycap3=(-74.0, -52.0), rcap3=40.0, yboss3=(51.5, 61.5),
    slot3=(-27.0, -4.0, 38.0, 54.0, 36.0),                                         # slot through the forearm neck's round end: y band, radii, how far behind the wrist axis it starts
    y4in=(-81.0, -48.5), y4out=(62.5, 75.0), r4=41.0, x4f=X4 + 39.0, r4f=14.0, z4f=(257.0, 320.0),
    xb4=(X4 + 46.2, X4 + 53.0), zb4=(243.0, 334.0),
    zdeck=(317.2, 334.0), xdeck=X5 - 18.0, ydeck=(-60.0, 74.0),                    # top deck over the fork's metal tab (tab z 317.7 .. 324.05, wide to x 577)
    lip4=(46.5, 52.0, -31.0, 34.0, -25.0, -6.0),                                   # fork drum skin in the cable band: radii, angles, y range
    rcap4=30.6, zcap4=(309.0, 334.0), lip5=(29.6, 308.0),                          # cap over the yaw motor (printed socket lid r 30.4); head lip ring radius / top
    r5=31.5, z5=(249.0, 307.0), x5f=680.0, x5d=X5 + 31.5, r5d=30.0,                # head: cup radius, heights, roll seam plane, roll drum start and radius (motor can r 28.5)
    ridge=(16.5, 350.0, 11.0, 235.5, 6.0),                                         # ridges over the roll motor's plug keepers: top half width, top circle centre height (tie tongue to z 349.4), bottom half width, bottom circle centre height, circle radius
    x6=(681.5, 733.0), r6=(52.0, 69.0))                              # gripper collar: start, end; radii (bracket legs r 47.6, flanges r 66.2)
PARTS = {}

def tang(ci, cj):
    """outer tangent segment from circle ci to circle cj for a counter-clockwise outline (as in hullprism)"""
    (ui, vi, ri), (uj, vj, rj) = ci, cj; du, dv = uj - ui, vj - vi; L = math.hypot(du, dv); du, dv = du / L, dv / L
    s = (ri - rj) / L; c = math.sqrt(max(0.0, 1.0 - s * s)); nu, nv = du * s + dv * c, dv * s - du * c
    return (ui + ri * nu, vi + ri * nv), (uj + rj * nu, vj + rj * nv)
def arc_to(w, c, p_in, p_out):
    """counter-clockwise true arc on circle c = (u, v, r) from p_in to p_out"""
    ain = math.atan2(p_in[1] - c[1], p_in[0] - c[0]); aout = math.atan2(p_out[1] - c[1], p_out[0] - c[0]); am = ain + ((aout - ain) % (2 * math.pi)) / 2.0
    return w.threePointArc((c[0] + c[2] * math.cos(am), c[1] + c[2] * math.sin(am)), p_out)
def fairing(y0, y1):
    """variant b: one closed outline, counter-clockwise: front circle -> tangent line -> R shoulder -> the hump's own arc (r 128 + margin) -> R shoulder -> tangent line -> front circle"""
    rb = S['rb']; rc = S['rcorn']; a0, a1 = (math.radians(a_) for a_ in HUMP['ang']); am = (a0 + a1) / 2.0
    F = (0.0, Z2, S['rF']); A = ((rb - rc) * math.cos(a0), Z2 + (rb - rc) * math.sin(a0), rc); B_ = ((rb - rc) * math.cos(a1), Z2 + (rb - rc) * math.sin(a1), rc)
    pt = lambda a_: (rb * math.cos(a_), Z2 + rb * math.sin(a_))
    pF1, pA1 = tang(F, A); pB2, pF2 = tang(B_, F)
    w = cq.Workplane('XZ', origin=(0, y0, 0)).moveTo(*pF1).lineTo(*pA1); w = arc_to(w, A, pA1, pt(a0)); w = w.threePointArc(pt(am), pt(a1)); w = arc_to(w, B_, pt(a1), pB2)
    w = w.lineTo(*pF2); w = arc_to(w, F, pF2, pF1).close()
    return w.extrude(-(y1 - y0)).val()
def blend(s, p0, p1, radii, what, vmax=90000.0):
    """concave blend on the edges whose centres lie in the box p0..p1; kept only if valid and local (LESSONS K-FILLETCHAIN1: a picked edge drags its whole tangent chain)"""
    try: sel = cq.selectors.BoxSelector(p0, p1); v0 = float(s.Volume()); ne = len(W(s).edges(sel).vals())
    except Exception as e: note('BLEND FALLBACK %s: %s -> crease left sharp' % (what, str(e)[:60])); return s
    if ne == 0: note('BLEND FALLBACK %s: no edge in the box -> crease left sharp' % what); return s
    for r in radii:
        try:
            o = W(s).edges(sel).fillet(r).val()
            if not ok(o): continue
            dv = float(o.Volume()) - v0
            if abs(dv) > vmax or dv < 0.0: note('BLEND REJECTED %s r %g: volume change %.0f mm3 (not a local concave blend)' % (what, r, dv)); continue
            if r != radii[0]: note('BLEND SMALLER %s: r %g instead of %g' % (what, r, radii[0]))
            print('BLEND ok %s r %g on %d edges, volume +%.0f mm3' % (what, r, ne, dv), flush=True); return o
        except Exception: pass
    note('BLEND FALLBACK %s (r %s, %d edges): crease left sharp' % (what, '/'.join('%g' % r for r in radii), ne)); return s
def face_plate(outline):
    """the slice's raised arm-side face: annulus r 66..114.7 about the shoulder axis, y -50..-48.4, cut to the slice's own outline"""
    y0, y1 = S['yface']; r0, r1 = S['rface']
    ann = bop_cut(ycyl(r1, 0.0, Z2, y0, y1), ycyl(r0, 0.0, Z2, y0 - 1.0, y1 + 1.0), 'raised face: inner hole round the cable ring')
    return bop_common(ann, outline, 'raised face cut to the slice outline')
def build_e1():
    R, e, c, rc = S['rt'], S['redge'], S['rcove'], S['rcol']; z0, z1, zc = S['zt0'], S['zt1'], S['zcol']; q = math.sqrt(0.5)
    s = (cq.Workplane('XZ').moveTo(0.0, z0).lineTo(R, z0).lineTo(R, z1 - e).threePointArc((R - e + e * q, z1 - e + e * q), (R - e, z1))
         .threePointArc((R - e - c * q, z1 + c - c * q), (rc, z1 + c)).lineTo(rc, zc).lineTo(0.0, zc).close().revolve(360.0, (0, 0, 0), (0, 1, 0)).val())
    assert abs((R - e - c) - rc) < 1e-6, 'cove must end on the collar'
    s = bop_cut(s, box(-R - 5, R + 5, S['yslot'], S['y1out'][0], S['zslot'], zc + 5), 'slot for the upper arm through the collar')
    hw, yp = S['ped_in']; ys = S['yface'][0]
    ped = rrect(-hw, hw, yp, ys, z1 - 6.0, Z2, 10.0, 'body-side pedestal corners')
    trim = box(-400.0, 400.0, -200.0, -40.0, -100.0, S['ztrim'])
    if VAR == 'a':
        cx, cz = S['drum_c']; rd = S['rdrum']; y0, y1 = S['ydrum']
        a = cyl(2.0 * rd, (cx, y0, Z2 + cz), (cx, y1, Z2 + cz))
        a = fil(a, lambda w: w.faces('<Y').edges(), (S['rdrum_edge'], 15.0, 10.0), 'round drum, body-side edge')
        a = fil(a, lambda w: w.faces('>Y').edges(), (3.0, 2.0), 'round drum, arm-side edge')
        fp = face_plate(cyl(2.0 * rd, (cx, S['yface'][0] - 1.0, Z2 + cz), (cx, S['yface'][1] + 1.0, Z2 + cz)))
        if fp is not None: a = fuse(a, fp, 'raised arm-side face')
        a = bop_cut(a, trim, 'flat bottom of the drum (z %.1f)' % S['ztrim'])
        a = fuse(a, ped, 'shoulder body-side pedestal')
        print('SHOULDER a: round drum r %.1f, centre x %.1f z %.1f (%.1f from the shoulder axis), y %.1f .. %.1f; top z %.1f, rear x %.1f, front x %.1f, bottom cut at z %.1f'
              % (rd, cx, Z2 + cz, math.hypot(cx, cz), y0, y1, Z2 + cz + rd, cx - rd, cx + rd, S['ztrim']), flush=True)
    else:
        y0, y1 = S['y1in']; r = S['r1in']
        a = fil(ycyl(r, 0.0, Z2, y0, y1), lambda w: w.faces('<Y').edges(), (18.0, 15.0, 10.0), 'shoulder motor cap end')
        eg = fairing(*S['yfair'])
        eg = fil(eg, lambda w: w.faces('<Y').edges(), (10.0, 6.0, 3.0), 'fairing, body-side edge')
        eg = fil(eg, lambda w: w.faces('>Y').edges(), (3.0, 2.0), 'fairing, arm-side edge')
        fp = face_plate(fairing(S['yface'][0] - 1.0, S['yface'][1] + 1.0))
        if fp is not None: eg = fuse(eg, fp, 'raised arm-side face')
        eg = bop_cut(eg, trim, 'flat bottom of the fairing (z %.1f)' % S['ztrim'])
        a = fuse(fuse(a, eg, 'fairing round the cable hump'), ped, 'shoulder body-side pedestal')
        rb = S['rb']
        print('SHOULDER b: fairing: front circle r %.1f, hump arc r %.1f over %g..%g deg, shoulders R %.1f, y %.1f .. %.1f; top z %.1f, rear x %.1f, bottom cut at z %.1f'
              % (S['rF'], rb, HUMP['ang'][0], HUMP['ang'][1], S['rcorn'], S['yfair'][0], S['yfair'][1], Z2 + (rb - S['rcorn']) * math.sin(math.radians(HUMP['ang'][0])) + S['rcorn'], -rb, S['ztrim']), flush=True)
    y0, y1 = S['y1out']; r = S['r1out']
    b = fuse(ycyl(r, 0.0, Z2, y0, y1), box(-r, r, y0, y1, z1 - 6.0, Z2), 'shoulder outer slice')
    b = fil(b, lambda w: w.faces('>Y').edges(), (10.0, 6.0, 3.0), 'shoulder outer slice end')
    s = fuse(fuse(s, a, 'shoulder body-side slice onto the turret'), b, 'shoulder outer slice onto the turret')
    if VAR == 'b': s = blend(s, (-150.0, S['yfair'][0] - 1.0, z0 + 1.0), (-40.0, ys - 0.5, z1 + c + 2.0), (25.0, 16.0, 10.0), 'fairing into the turret')
    PARTS['E1_turret_shoulder'] = (s, 1, 'revolved turret with cove and collar, body-side slice round the cable hump (variant %s: %s), and the outer slice' % (VAR, 'one eccentric round drum' if VAR == 'a' else 'fairing with the motor cap'))
def build_e2():
    y0, y1 = S['y2']
    s = hullprism([(0.0, Z2, S['r2s']), (X3, Z3, S['r2e'])], 'XZ', y0, y1)
    s = fil(s, lambda w: w.faces('<Y or >Y').edges(), (6.0, 4.0, 2.0), 'upper-arm bar edges')
    pad = hullprism([(S['pad2'][0], Z2, S['pad2'][1]), (X3, Z3, S['r2e'] - 2.0)], 'XZ', y1 - 1.0, S['y2pad'])      # nearest point 72 from the shoulder axis (yoke lip corner 64.7, outer slice r 62)
    pad = fil(pad, lambda w: w.faces('>Y').edges(), (1.8, 1.2, 0.8), 'upper-arm outer panel edge')
    s = fuse(s, pad, 'upper-arm outer panel')
    pin = hullprism([(200.0, Z2, 60.0), (X3, Z3, S['r2e'])], 'XZ', S['y2padin'], y0 + 1.0)      # nearest point 140 from the shoulder axis
    pin = fil(pin, lambda w: w.faces('<Y').edges(), (1.8, 1.2, 0.8), 'upper-arm body-side panel edge')
    s = fuse(s, pin, 'upper-arm body-side panel')
    pn = hullprism([(0.0, Z2, S['r2s']), (S['x2pan'], Z2, S['r2s'])], 'XZ', S['y2pan'], y0 + 1.0)
    pn = fil(pn, lambda w: w.faces('<Y').edges(), (4.0, 2.5, 1.5), 'upper-arm thick body-side panel edge')
    pn = bop_cut(pn, ycyl(S['r2hole'], 0.0, Z2, S['y2pan'] - 1.0, y0 + 2.0), 'hole round the shoulder motor can in the thick panel')
    s = fuse(s, pn, 'upper-arm thick body-side panel')
    bx, bz, br, by0, by1 = S['blister']
    bl = fil(ycyl(br, bx, bz, by0, by1), lambda w: w.faces('<Y').edges(), (2.5, 1.5), 'blister over the spring post head')
    s = fuse(s, bl, 'blister over the spring post head')
    PARTS['E2_upper_arm'] = (s, 2, 'upper arm: tapered bar between the shoulder drum and the elbow drum, thick body-side panel with a blister over the spring post head')
def build_e3():
    y0, y1 = S['y3']; rear = (S['x3r'], Z4, S['r3r']); mid = (S['x3m'], Z4, S['r3m'])
    s = hullprism([rear, mid], 'XZ', y0, y1)
    s = fil(s, lambda w: w.faces('<Y or >Y').edges(), (12.0, 8.0, 4.0), 'forearm tube edges')
    nk = hullprism([(S['x3m'], Z4, S['r3w']), (X4, Z4, S['r3w'])], 'XZ', *S['y3n'])
    nk = fil(nk, lambda w: w.faces('<Y or >Y').edges(), (2.5, 1.5), 'forearm neck edges')
    ear = [(X3, Z3, S['r2e']), (S['xe2'], Z4, S['r3m']), rear]
    ei = fil(hullprism(ear, 'XZ', *S['y3in']), lambda w: w.faces('<Y').edges(), (8.0, 5.0, 3.0), 'elbow ear, body side, outer edge')
    eo = fil(hullprism(ear, 'XZ', *S['y3out']), lambda w: w.faces('>Y').edges(), (12.0, 8.0, 4.0), 'elbow ear, outer side, outer edge')
    cap = fil(ycyl(S['rcap3'], X3, Z3, *S['ycap3']), lambda w: w.faces('<Y').edges(), (12.0, 8.0), 'elbow bearing cap end')
    boss = fil(ycyl(S['r3w'], X4, Z4, *S['yboss3']), lambda w: w.faces('>Y').edges(), (6.0, 3.0), 'wrist-pitch motor boss end')
    for p_, nm in ((nk, 'forearm neck'), (ei, 'elbow ear, body side'), (eo, 'elbow ear, outer side'), (cap, 'elbow bearing cap'), (boss, 'wrist-pitch motor boss')): s = fuse(s, p_, nm)
    ya, yb, ri, ro, xb = S['slot3']
    try:
        ring = ycyl(ro, X4, Z4, ya, yb).cut(ycyl(ri, X4, Z4, ya - 1.0, yb + 1.0)).intersect(box(X4 - xb, X4 + 80.0, ya - 1.0, yb + 1.0, Z4 - 80.0, Z4 + 80.0))
        s = bop_cut(s, ring, 'cable-arm slot through the forearm neck end')
    except Exception as e: note('BOOLEAN FALLBACK cable-arm slot cutter: %s -> slot not drawn' % str(e)[:80])
    PARTS['E3_forearm'] = (s, 3, 'forearm: tapering elbow ears, fat rear tube, slim neck through the wrist fork')
def build_e4():
    ck = [(X4, Z4, S['r4']), (S['x4f'], S['z4f'][0], S['r4f']), (S['x4f'], S['z4f'][1], S['r4f'])]
    ci = fil(hullprism(ck, 'XZ', *S['y4in']), lambda w: w.faces('<Y').edges(), (12.0, 8.0, 4.0), 'fork cheek, body side, outer edge')
    co = fil(hullprism(ck, 'XZ', *S['y4out']), lambda w: w.faces('>Y').edges(), (10.0, 6.0, 3.0), 'fork cheek, outer side, outer edge')
    xa, xb = S['xb4']; ya, yb = S['y4in'][0] + 4.0, S['y4out'][1] - 4.0
    br = box(xa, xb, ya, yb, S['zb4'][0], S['zb4'][1])
    z0, z1 = S['zdeck']; r = S['rcap4']; xd = S['xdeck']; yd0, yd1 = S['ydeck']
    deck = fil(box(xa, xd, yd0, yd1, z0, z1), lambda w: w.edges('|Z').edges('>X'), (12.0, 8.0, 5.0), 'fork deck front corners')
    deck = fil(deck, lambda w: w.faces('<Z').edges(cq.selectors.BoxSelector((xa + 1.0, yd0 - 1.0, z0 - 1.0), (xd + 1.0, yd1 + 1.0, z0 + 1.0))), (8.0, 6.0, 4.0), 'fork deck underside front and side edges')
    nk = fuse(cyl(2 * r, (X5, 0.0, S['zcap4'][0]), (X5, 0.0, z1)), box(xa, X5, -r, r, S['zcap4'][0], z1), 'fork neck')
    top = fuse(deck, nk, 'fork deck and cap')
    s = fuse(fuse(fuse(ci, br, 'fork bridge'), co, 'fork cheek, outer side'), top, 'fork deck and cap')
    r0, r1, a0, a1, ly0, ly1 = S['lip4']
    s = fuse(s, sector_xz(X4, Z4, r0, r1, a0, a1, ly0, ly1), 'fork drum skin over the cable carrier arms')
    s = fil(s, lambda w: w.faces('>Z').edges(), (8.0, 5.0, 3.0), 'fork top edge (bridge, deck and cap, one level)')
    PARTS['E4_wrist_fork'] = (s, 4, 'wrist fork, one body: two cheeks, bridge, deck over the metal tab running into the cap over the yaw motor, drum skin over the cable arms')
def build_e5():
    z0, z1 = S['z5']; r = S['r5']
    s = hullprism([(X5, 0.0, r), (S['x5f'] - r, 0.0, r)], 'XY', z0, z1)
    s = fuse(s, box(S['x5f'] - r - 1.0, S['x5f'], -r, r, z0, z1), 'head front block')
    s = fil(s, lambda w: w.faces('<Z').edges(), (10.0, 6.0, 3.0), 'head underside edge')
    d = cyl(2 * S['r5d'], (S['x5d'], 0.0, ZR), (S['x5f'], 0.0, ZR))
    wt, zt, wb, zb, rr = S['ridge']; xr0 = S['x5d']
    def ridge(zc, zin, hw, what):       # side outline (hull of three circles) extruded over the keeper's width: flat over the keeper, sloping to the roll seam
        pts = [(xr0 + rr, zc, rr), (xr0 + 20.0, zc, rr), (S['x5f'] - rr - 1.0, zin, rr), (xr0 + rr, zin, rr)]
        if zc > zin: pts = pts[::-1]       # counter-clockwise for the outline helper
        b_ = hullprism(pts, 'XZ', -hw, hw)
        return fil(b_, lambda w: w.faces('<Y or >Y').edges(), (4.0, 2.5), what)
    s = fuse(fuse(s, d, 'roll drum'), ridge(zt, ZR + 18.0, wt, 'top ridge edges'), 'ridge over the roll motor top plug keeper')
    s = fuse(s, ridge(zb, ZR - 18.0, wb, 'bottom ridge edges'), 'ridge over the roll motor bottom plug keeper')
    s = fuse(s, cyl(2 * S['lip5'][0], (X5, 0.0, z1 - 1.0), (X5, 0.0, S['lip5'][1])), 'lip ring inside the cap rim')
    PARTS['E5_wrist_head'] = (s, 5, 'wrist head, one body: cup round the yaw motor, roll drum, ridges over the two roll-motor plug keepers')
def build_e6():
    xa, xd = S['x6']; ra, rb = S['r6']
    s = (cq.Workplane('XZ').moveTo(xa, ZR).lineTo(xa, ZR + ra).lineTo(xd, ZR + rb).lineTo(xd, ZR).close().revolve(360.0, (0, ZR, 0), (1, ZR, 0)).val())
    s = fil(s, lambda w: w.faces('<X').edges(), (8.0, 6.0, 4.0), 'gripper collar rear edge')
    PARTS['E6_gripper_collar'] = (s, 6, 'gripper collar: cone over the two gripper brackets, turns with the gripper')

def step(name, fn):
    t1 = time.time()
    try: fn(); print('BUILD ok', name, round(time.time() - t1, 1), 's', flush=True)
    except Exception:
        import traceback; traceback.print_exc(); print('BUILD FAILED', name, '(the other bodies are still built)', flush=True); NOTES.append('BUILD FAILED ' + name)
step('turret + shoulder', build_e1); step('upper arm', build_e2); step('forearm', build_e3); step('wrist fork', build_e4); step('wrist head', build_e5); step('gripper collar', build_e6)

DRUMS = [('turret disc', 2 * S['rt'], S['zt1'] - S['zt0']), ('turret collar', 2 * S['rcol'], S['zcol'] - S['zt1']),
         (('shoulder: eccentric round drum', 2 * S['rdrum'], S['ydrum'][1] - S['ydrum'][0]) if VAR == 'a' else ('shoulder: fairing (front circle; rear reach %.1f)' % S['rb'], 2 * S['rF'], S['yfair'][1] - S['yfair'][0])),
         ('shoulder: motor cap (variant b only)', 2 * S['r1in'] if VAR == 'b' else 0.0, S['y1in'][1] - S['y1in'][0] if VAR == 'b' else 0.0),
         ('shoulder: upper-arm end / outer slice', 2 * S['r1out'], S['y1out'][1] - S['y1out'][0]),
         ('elbow drum (ear, bar end, ear) + bearing cap', 2 * S['r2e'], S['y3out'][1] - S['ycap3'][0]), ('wrist-pitch drum (cheek, forearm neck, cheek)', 2 * S['r4'], S['y4out'][1] - S['y4in'][0]),
         ('yaw cup + cap', 2 * S['r5'], S['zcap4'][1] - S['z5'][0]), ('roll drum', 2 * S['r5d'], S['x5f'] - S['x5d']), ('gripper collar (cone to d %.0f)' % (2 * S['r6'][1]), 2 * S['r6'][0], S['x6'][1] - S['x6'][0])]
RES = dict(concept=CONCEPT, shoulder=VAR, arm=MD5, script=SMD5, parts=[], screws=[], notes=NOTES, numbers=S, drums=[dict(name=n, diameter=d, length=l) for n, d, l in DRUMS])
tot = 0.0
for nm, (s_, li, where) in PARTS.items():
    row = dict(name=nm, link=li, where=where)
    try:
        v = float(s_.Volume()); a = float(s_.Area()); bb = s_.BoundingBox(); ns = len(s_.Solids()); m = a * SKIN * PETG; tot += m
        row.update(volume_mm3=round(v, 1), area_mm2=round(a, 1), skin_mass_g=round(m, 1), solids=ns, valid=bool(s_.isValid()),
                   box=[round(float(v_), 1) for v_ in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)])
        cq.exporters.export(W(s_), os.path.join(OUT, nm + '.step'))
        print('PART %-20s link %d  skin %6.1f g (area %.0f cm2 x %.1f mm)  solids %d valid %s  box %s  | %s' % (nm, li, m, a / 100.0, SKIN, ns, row['valid'], row['box'], where), flush=True)
    except Exception as e:
        row['error'] = str(e)[:200]; print('PART %s EXPORT FAILED: %s' % (nm, str(e)[:200]), flush=True)
    RES['parts'].append(row)
for n, d, l in DRUMS: print('DRUM %-48s d %5.1f x %5.1f' % (n, d, l), flush=True)
print('CONCEPT ' + CONCEPT + ': 6 bodies = 16 printed shells in the plan (4 + 2 + 4 + 2 + 2 + 2; today 14 parts without a gripper collar), about 29 screws planned (today 28), 0 new tapped holes planned; none of that is modelled', flush=True)
print('CONCEPT ' + CONCEPT + ': skin mass %.0f g PETG at %.1f mm (outer area of the solid bodies incl. their flat seam faces; ribs and bosses not counted)' % (tot, SKIN), flush=True)
print('CONCEPT ' + CONCEPT + ': fallbacks / notes: %d' % len(NOTES), flush=True)
for n_ in NOTES: print('   ', n_, flush=True)
RES.update(part_count=len(PARTS), skin_mass_g=round(tot, 1))
json.dump(RES, open(os.path.join(OUT, 'concept73.json'), 'w'), indent=1, default=str)
nok = len([r for r in RES['parts'] if 'error' not in r])
print('CONCEPT73 %s done: %d of %d bodies exported to %s, %d s' % (CONCEPT, nok, len(PARTS), OUT, round(time.time() - t0)), flush=True)
sys.exit(0 if nok == len(PARTS) and nok == 6 else 3)
