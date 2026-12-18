"""concept74.py: CONCEPT E5 = concept E4 (concept73.py, job 73) + colour scheme H, separate hub cap discs, the spring-post recess, wrist keeper rev A,
and the look fixes from the E4 pictures. PICTURES ONLY: solid bodies, nothing gated. SHOULDER=b is the default; SHOULDER=a still builds.
Every body carries a colour (scheme H, user 12-17): dark grey #3E3F42 on every arm shell incl. the joints, black #151516 on the wrist head and the gripper
collar, light grey #B8BBBE only on the two shoulder hub cap discs (separate bodies so they can take their own colour).
Changes against concept73.py (E4):
  1 colours + caps   E1 is split: turret + shoulder (dark), inboard hub cap disc (light), outboard hub cap disc (light). Variant b: the motor cap r 77 (was r 78
                     fused into the fairing) is its own body, y -104..-84 (KP_J2 keepers reach r 71.9 / y -90 in the 12-13 metal data); variant a: a flat disc
                     r 56 on the drum's face. Outboard: a disc r 50 on the outer slice's end face (y 53.5..56.5).
  2 spring post      head (ISO 7379 d8: 13 across, 5.5 tall; x 123.25, z Z2-24.5; face y -49.05) sweeps r 119.16..132.16 about the shoulder axis. The shoulder
                     piece's arm-side face is recessed to y -52.05 over r 117.05..135.5 (round R 2.05 at the step, centre r 115), over the head's angles
                     (shoulder -10..186 -> -27..181 deg incl. 4.3 deg for the head's own radius). Head clearance 3.0 (floor), 3.08 (step round), 3.47 (outer step).
                     Owner's keep-out envelope.json md5 cda1f9b5 'local_narrowing': the loop keeps y <= -55 for r >= 117. The E4 blister is gone (its face was
                     inside the head); the upper arm's thick panel gets a hole r 8 round the head instead.
  3 keeper rev A     KP_J5A_L (cad/v2_arm_r14/out/kp_j5_A, fixed to the fork). Forearm end slot: band y -27..+3 (was -4), floor r 31.7 (was 38), outer r 56 (was 54).
                     Fork: a pocket = the keeper's side outline (convex hull of its 7 corners, read from KP_J5A_L.stl) grown 2 mm, y -25.2..9.1, cut from the fork.
  4a/4b fork         ONE side profile (true arcs and tangent lines: rear circle r 41 about the wrist axis, front-bottom circle r 14, cheek front face x 562, a
                     concave R 5 under the deck, deck underside z 317.2, a full round nose r 8.4 at x 577, top line to the rear circle) extruded over the full
                     width y -81..75 and its two side edges rounded while it is still a plain prism (no fillet after booleans). Then the middle (y -48.5..62.5)
                     is cut along the forearm end's swing outline (r 44.5 swung over pitch -88..85, + 1.7). The cap over the yaw motor (plan: two circles r 30.6)
                     keeps its own top round. No plate stands proud of the cheeks any more.
  4c variant b       the fairing-to-turret crease: the blend is tried on the turret + fairing pair only, on the junction edges alone (found as edges lying on both
                     bodies' surfaces), radii 16/12/8/5; NOTE BLEND FALLBACK if none applies (LESSONS E23: a junction running over the turret's rolled edge
                     and cove may not take one).
  4e collar          starts r 50 (was 52) at x 680.8 (was 681.5): bracket corners r 47.8 from x 680.5 (shell 1.6 + 0.6). Two pads over the gripper cable keepers
                     (KP_GT / KP_GB reach r 59.5 / 57.9 at x 686..690, |y| <= 7) to r 62.
Frame: x forward, y outboard, z up, mm, home pose; every body is drawn on its own link at home.
Run (cloud, must sit in cad/v2_arm/arm_covers): python3 -u concept74.py   (SHOULDER=b default)  -> out/concept74/E5b/*.step + concept74.json; SHOULDER=a -> E5a
Never ran on this Mac (no CAD kernel): py_compile only; the bodies were checked with a numpy model of the same numbers (notes: out/concept74_notes.md)."""
import os, sys, json, math, time, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); VAR = (os.environ.get('SHOULDER') or 'b').strip().lower()[:1]; assert VAR in ('a', 'b'), 'SHOULDER must be a or b'; CONCEPT = 'E5' + VAR
OUT = os.path.join(HERE, 'out', 'concept74', CONCEPT); os.makedirs(OUT, exist_ok=True)
ARM = os.environ.get('ARM74') or os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'arm_v2b.py'))
ENV = os.path.normpath(os.path.join(os.path.dirname(ARM), 'diag', 'j2_hump_1217', 'envelope.json'))
os.environ['LIB'] = '1'; g = {'__file__': ARM, '__name__': 'arm_lib'}; t0 = time.time()
try: exec(compile(open(ARM).read(), ARM, 'exec'), g)
except SystemExit: pass
cq = g['cq']; box = g['box']; cyl = g['cyl']
MD5 = hashlib.md5(open(ARM, 'rb').read()).hexdigest()[:8]; print('arm', MD5, round(time.time() - t0), 's', flush=True)
SMD5 = hashlib.md5(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:8]; print('script concept74.py md5', SMD5, 'CONCEPT', CONCEPT, 'SHOULDER', VAR, flush=True)
def gv(k, d):
    try: return float(g.get(k, d))
    except Exception: return float(d)
Z2 = gv('Z2', 162.2); X3 = gv('X3', 264.0); Z3 = gv('Z3', 162.2); X4 = gv('X4', 509.0); Z4 = gv('Z4', 292.2); X5 = gv('X5', 595.0); ZR = Z4 - gv('TSH5', 0.762)
PBX = gv('PBX', 123.25); PBZ = gv('PBZ', Z2 - 24.5)
PETG = 1.27e-3; SKIN = 1.6
COLOURS = dict(dark=('dark grey', '#3E3F42'), black=('black', '#151516'), light=('light grey', '#B8BBBE'))
NOTES = []
def note(s): NOTES.append(s); print('NOTE', s, flush=True)
# the arm owner's hump keep-out (read, not typed): the recess floor must stay over the owner's narrowed band
try:
    EJ = json.load(open(ENV)); EMD5 = hashlib.md5(open(ENV, 'rb').read()).hexdigest()[:8]; LN = EJ['local_narrowing']
    print('envelope.json', EMD5, 'local_narrowing r %g..%g y %g..%g sector %s' % (LN['r_min'], LN['r_max'], LN['y_band'][0], LN['y_band'][1], LN['sector_deg']), flush=True)
except Exception as e:
    EMD5 = 'missing'; LN = dict(r_min=117.0, r_max=128.0, y_band=[-78.0, -55.0], sector_deg=[95.0, 235.0]); note('envelope.json not read (%s): typed local_narrowing used' % str(e)[:60])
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
def tang(ci, cj):
    """outer tangent segment from circle ci to circle cj for a counter-clockwise outline"""
    (ui, vi, ri), (uj, vj, rj) = ci, cj; du, dv = uj - ui, vj - vi; L = math.hypot(du, dv); du, dv = du / L, dv / L
    s = (ri - rj) / L; c = math.sqrt(max(0.0, 1.0 - s * s)); nu, nv = du * s + dv * c, dv * s - du * c
    return (ui + ri * nu, vi + ri * nv), (uj + rj * nu, vj + rj * nv)
def arc_to(w, c, p_in, p_out):
    """counter-clockwise true arc on circle c = (u, v, r) from p_in to p_out"""
    ain = math.atan2(p_in[1] - c[1], p_in[0] - c[0]); aout = math.atan2(p_out[1] - c[1], p_out[0] - c[0]); am = ain + ((aout - ain) % (2 * math.pi)) / 2.0
    return w.threePointArc((c[0] + c[2] * math.cos(am), c[1] + c[2] * math.sin(am)), p_out)
def hullprism(circles, plane, a0, a1):
    """prism over the convex hull of circles [(u, v, r)] (given in counter-clockwise order, true arcs + tangent lines). plane 'XZ': (x, z) from y a0 to a1; 'XY': (x, y) from z a0 to a1"""
    n = len(circles); tp = [tang(circles[i], circles[(i + 1) % n]) for i in range(n)]
    w = cq.Workplane('XZ', origin=(0, a0, 0)) if plane == 'XZ' else cq.Workplane('XY', origin=(0, 0, a0))
    w = w.moveTo(*tp[0][0])
    for i in range(n):
        j = (i + 1) % n; w = w.lineTo(*tp[i][1]); pin, pout = tp[i][1], tp[j][0]
        uj, vj, rj = circles[j]; da = (math.atan2(pout[1] - vj, pout[0] - uj) - math.atan2(pin[1] - vj, pin[0] - uj)) % (2 * math.pi)
        if da > 1e-4: w = arc_to(w, circles[j], pin, pout if j != 0 else tp[0][0])
    w = w.close()
    return w.extrude(-(a1 - a0)).val() if plane == 'XZ' else w.extrude(a1 - a0).val()
def sector_xz(cx, cz, r0, r1, a0, a1, y0, y1):
    """ring sector about the y-parallel axis (cx, cz): radii r0..r1, angles a0..a1 deg (from +x toward +z), y0..y1; true arcs"""
    p = lambda r, a: (cx + r * math.cos(math.radians(a)), cz + r * math.sin(math.radians(a))); am = (a0 + a1) / 2.0
    w = (cq.Workplane('XZ', origin=(0, y0, 0)).moveTo(*p(r0, a0)).lineTo(*p(r1, a0)).threePointArc(p(r1, am), p(r1, a1)).lineTo(*p(r0, a1))
         .threePointArc(p(r0, am), p(r0, a0)).close())
    return w.extrude(-(y1 - y0)).val()
def wedge_xz(cx, cz, a0, a1, R, y0, y1):
    """angular wedge about the y-parallel axis (cx, cz) over a0..a1 deg (straight chords at radius R), y0..y1"""
    n = max(2, int(math.ceil((a1 - a0) / 10.0))); pts = [(cx, cz)] + [(cx + R * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cz + R * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    return cq.Workplane('XZ', origin=(0, y0, 0)).polyline(pts).close().extrude(-(y1 - y0)).val()

# ---------------------------------------------------------------- the cable hump and the drum of variant a (computed, not typed)
HUMP = dict(r0=72.0, r1=128.0, ang=(95.0, 235.0), y=(-78.0, -50.0), m=3.0)
_c = [(HUMP['r1'] * math.cos(math.radians(a_)), HUMP['r1'] * math.sin(math.radians(a_))) for a_ in HUMP['ang']]
DRUM_C = ((_c[0][0] + _c[1][0]) / 2.0, (_c[0][1] + _c[1][1]) / 2.0)
DRUM_R0 = math.hypot(_c[0][0] - _c[1][0], _c[0][1] - _c[1][1]) / 2.0
def _inside_all():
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

# ---------------------------------------------------------------- the spring post head and its recess (computed from the arm file's PBX / PBZ)
HEAD = dict(d=13.0, h=5.5, yface=-49.05)                     # ISO 7379 d8 head: 13 across, 5.5 tall; outer face y -49.05 (outboard plate 12.8 - spacer 6.35 - shank 50 - head 5.5)
RHEAD = math.hypot(PBX, PBZ - Z2); HR0, HR1 = RHEAD - HEAD['d'] / 2.0, RHEAD + HEAD['d'] / 2.0; AHEAD = math.degrees(math.atan2(PBZ - Z2, PBX))
REC = dict(yf=HEAD['yface'] - 3.0, r0=115.0, rs=2.05, r1=round(HR1 + 3.35, 1), a=(math.floor(-10.0 + AHEAD - 4.4 - 1.0), math.ceil(186.0 + AHEAD + 4.4 + 1.0)))
_cs = math.hypot(HR0 - REC['r0'], HEAD['yface'] - REC['yf']) - REC['rs']; _co = math.hypot(REC['r1'] - HR1, -50.0 - HEAD['yface'])
print('SPRING POST head: r %.2f about the shoulder axis (sweeps %.2f..%.2f), at %.1f deg at home; recess floor y %.2f (%.2f below the head face) over r %.2f..%.1f, angles %g..%g;'
      ' step round R %.2f at r %.1f: %.2f to the head; outer step %.2f; owner keep-out there y <= %g for r >= %g (%.2f under the floor)'
      % (RHEAD, HR0, HR1, AHEAD, REC['yf'], HEAD['yface'] - REC['yf'], REC['r0'] + REC['rs'], REC['r1'], REC['a'][0], REC['a'][1], REC['rs'], REC['r0'], _cs, _co,
         LN['y_band'][1], LN['r_min'], REC['yf'] - LN['y_band'][1]), flush=True)
if min(_cs, _co, HEAD['yface'] - REC['yf']) < 2.99: note('SPRING POST head clearance under 3 mm (%.2f / %.2f)' % (_cs, _co))

# ---------------------------------------------------------------- the wrist keeper rev A (KP_J5A_L): convex hull of its side outline (x, z), read from KP_J5A_L.stl (md5 in the notes)
KP = dict(hull=[(537.61, 309.94), (553.07, 309.24), (561.22, 309.24), (591.53, 324.05), (591.53, 327.05), (552.97, 327.05), (537.61, 316.14)], y=(-23.19, 7.14), grow=2.0)

# ---------------------------------------------------------------- the numbers of the concept (one place)
S = dict(
    y2=(-37.5, 26.0), y2pad=28.2, y2padin=-39.8, y2pan=-46.4, x2pan=126.0, r2hole=62.0, pad2=(132.0, 60.0), rpb=8.0,   # upper-arm faces; body-side panels; outer panel; hole round the spring post head
    r2s=62.0, r2e=66.0,
    drum_c=DRUM_C, rdrum=RDRUM, ydrum=(-99.0, -50.0), rdrum_edge=20.0,          # variant a
    yfair=(-86.0, -50.0), rF=78.0, rb=HUMP['r1'] + HUMP['m'], rcorn=30.0,        # variant b fairing
    capin_b=(77.0, -104.0, -84.0), capin_a=(56.0, -101.0, -98.5), capout=(50.0, 53.5, 56.5),   # hub cap discs (light grey): radius, y range
    yface=(-50.0, -48.4), rface=(66.0, 114.7), ztrim=56.1, ped_in=(70.0, -86.0),
    r1out=62.0, y1out=(28.0, 54.0),
    rt=120.0, zt0=54.2, zt1=76.5, redge=14.0, rcove=25.0, rcol=81.0, zcol=104.0, zslot=78.5, yslot=-48.4,
    y3=(-52.0, 53.0), r3r=52.0, x3r=X3 - 28.0, r3m=46.0, x3m=X4 - 95.0,
    y3n=(-47.2, 51.5), r3w=44.5,
    y3in=(-52.0, -40.5), y3out=(29.5, 53.0), xe2=X3 + 96.0,
    ycap3=(-74.0, -52.0), rcap3=40.0, yboss3=(51.5, 61.5),
    slot3=(-27.0, 3.0, 31.7, 56.0, 36.0),                                          # slot through the forearm end: y band, radii, how far behind the wrist axis it starts
    # fork (one side profile over the full width)
    f_cr=(X4, Z4, 41.0), f_cb=(X4 + 39.0, 257.0, 14.0), f_nose=(X5 - 26.4, 325.6, 8.4), f_xf=X4 + 53.0, f_rcc=5.0, f_zu=317.2, f_y=(-81.0, 75.0), f_ymid=(-48.5, 62.5),
    f_side=((6.0, 5.0, 4.0, 3.0), (6.0, 5.0, 4.0, 3.0)), f_swing=(44.5, 1.7, -88.0, 85.0, 62.5),   # side rounds body / outer; forearm end radius, clearance, pitch range, angle span of the cut curve
    rcap4=30.6, xcap4=(X5 - 9.0, X5), zcap4=(309.0, 334.0), rcap4top=(6.0, 4.0, 3.0),
    skin4=(46.5, 52.0, -31.0, 14.0, -25.0, 1.0),                                   # fork drum skin in the cable band: radii, angles, y range
    lip5=(29.6, 308.0),
    r5=31.5, z5=(249.0, 307.0), x5f=680.0, x5d=X5 + 31.5, r5d=30.0,
    ridge=(16.5, 350.0, 11.0, 235.5, 6.0),
    x6=(680.8, 733.0), r6=(50.0, 69.0), pad6=(681.5, 694.0, 10.5, 40.0, 62.0))     # gripper collar: start, end; radii; keeper pads: x range, half width, inner / outer radius
PARTS = {}

def fairing(y0, y1):
    rb = S['rb']; rc = S['rcorn']; a0, a1 = (math.radians(a_) for a_ in HUMP['ang']); am = (a0 + a1) / 2.0
    F = (0.0, Z2, S['rF']); A = ((rb - rc) * math.cos(a0), Z2 + (rb - rc) * math.sin(a0), rc); B_ = ((rb - rc) * math.cos(a1), Z2 + (rb - rc) * math.sin(a1), rc)
    pt = lambda a_: (rb * math.cos(a_), Z2 + rb * math.sin(a_))
    pF1, pA1 = tang(F, A); pB2, pF2 = tang(B_, F)
    w = cq.Workplane('XZ', origin=(0, y0, 0)).moveTo(*pF1).lineTo(*pA1); w = arc_to(w, A, pA1, pt(a0)); w = w.threePointArc(pt(am), pt(a1)); w = arc_to(w, B_, pt(a1), pB2)
    w = w.lineTo(*pF2); w = arc_to(w, F, pF2, pF1).close()
    return w.extrude(-(y1 - y0)).val()
def face_plate(outline):
    y0, y1 = S['yface']; r0, r1 = S['rface']
    ann = bop_cut(ycyl(r1, 0.0, Z2, y0, y1), ycyl(r0, 0.0, Z2, y0 - 1.0, y1 + 1.0), 'raised face: inner hole round the cable ring')
    return bop_common(ann, outline, 'raised face cut to the slice outline')
def recess_cutter():
    """ring about the shoulder axis, section in (r, y): r r0..r1, from y -49 down to the floor yf, the inner step rounded R rs (centre r0, yf); limited to the head's angles"""
    r0, r1, yf, rs = REC['r0'], REC['r1'], REC['yf'], REC['rs']; q = math.sqrt(0.5)
    w = (cq.Workplane('XY', origin=(0, 0, Z2)).moveTo(r0, -49.0).lineTo(r1, -49.0).lineTo(r1, yf).lineTo(r0 + rs, yf)
         .threePointArc((r0 + rs * q, yf + rs * q), (r0, yf + rs)).close())
    ring = w.revolve(360.0, (0, 0, 0), (0, 1, 0)).val()
    return bop_common(ring, wedge_xz(0.0, Z2, REC['a'][0], REC['a'][1], 200.0, -60.0, -40.0), 'spring-post recess limited to the head angles')
def junction_blend(a, b, radii, what):
    """concave blend between solids a and b on their junction edges only (edges of a U b lying on both a's and b's surfaces); kept only if valid and growing"""
    try:
        u = a.fuse(b); u2 = u.clean(); u = u2 if ok(u2) else u
        fa = cq.Compound.makeCompound(a.Faces()); fb = cq.Compound.makeCompound(b.Faces()); sel = []
        for e in u.Edges():
            p = cq.Vertex.makeVertex(*e.positionAt(0.5).toTuple())
            if p.distance(fa) < 0.02 and p.distance(fb) < 0.02: sel.append(e)
        v0 = float(u.Volume())
    except Exception as e:
        note('BLEND FALLBACK %s: %s -> crease left sharp' % (what, str(e)[:60])); return fuse(a, b, what)
    if not sel: note('BLEND FALLBACK %s: no junction edge found -> crease left sharp' % what); return u
    for r in radii:
        try:
            o = u.fillet(r, sel)
            if not ok(o): continue
            dv = float(o.Volume()) - v0
            if dv < 0.0: note('BLEND REJECTED %s r %g: volume change %.0f mm3' % (what, r, dv)); continue
            if r != radii[0]: note('BLEND SMALLER %s: r %g instead of %g' % (what, r, radii[0]))
            print('BLEND ok %s r %g on %d junction edges, volume +%.0f mm3' % (what, r, len(sel), dv), flush=True); return o
        except Exception: pass
    note('BLEND FALLBACK %s (r %s, %d junction edges): crease left sharp' % (what, '/'.join('%g' % r for r in radii), len(sel))); return u
def build_e1():
    R, e, c, rc = S['rt'], S['redge'], S['rcove'], S['rcol']; z0, z1, zc = S['zt0'], S['zt1'], S['zcol']; q = math.sqrt(0.5)
    s = (cq.Workplane('XZ').moveTo(0.0, z0).lineTo(R, z0).lineTo(R, z1 - e).threePointArc((R - e + e * q, z1 - e + e * q), (R - e, z1))
         .threePointArc((R - e - c * q, z1 + c - c * q), (rc, z1 + c)).lineTo(rc, zc).lineTo(0.0, zc).close().revolve(360.0, (0, 0, 0), (0, 1, 0)).val())
    assert abs((R - e - c) - rc) < 1e-6, 'cove must end on the collar'
    s = bop_cut(s, box(-R - 5, R + 5, S['yslot'], S['y1out'][0], S['zslot'], zc + 5), 'slot for the upper arm through the collar')
    hw, yp = S['ped_in']; ys = S['yface'][0]
    ped = fil(box(-hw, hw, yp, ys, z1 - 6.0, Z2), lambda w: w.edges('|Z'), (10.0, 6.0), 'body-side pedestal corners')
    trim = box(-400.0, 400.0, -200.0, -40.0, -100.0, S['ztrim'])
    rcut = recess_cutter()
    if VAR == 'a':
        cx, cz = S['drum_c']; rd = S['rdrum']; y0, y1 = S['ydrum']
        a = cyl(2.0 * rd, (cx, y0, Z2 + cz), (cx, y1, Z2 + cz))
        a = fil(a, lambda w: w.faces('<Y').edges(), (S['rdrum_edge'], 15.0, 10.0), 'round drum, body-side edge')
        a = fil(a, lambda w: w.faces('>Y').edges(), (3.0, 2.0), 'round drum, arm-side edge')
        fp = face_plate(cyl(2.0 * rd, (cx, S['yface'][0] - 1.0, Z2 + cz), (cx, S['yface'][1] + 1.0, Z2 + cz)))
        if fp is not None: a = fuse(a, fp, 'raised arm-side face')
        a = bop_cut(a, trim, 'flat bottom of the drum (z %.1f)' % S['ztrim'])
        if rcut is not None: a = bop_cut(a, rcut, 'spring-post recess in the drum face')
        a = fuse(a, ped, 'shoulder body-side pedestal')
        s = fuse(s, a, 'shoulder body-side drum onto the turret')
        r, y0c, y1c = S['capin_a']; cap = fil(ycyl(r, 0.0, Z2, y0c, y1c), lambda w: w.faces('<Y').edges(), (1.5, 1.0), 'inboard hub cap disc edge')
        print('SHOULDER a: round drum r %.1f, centre x %.1f z %.1f (%.1f from the shoulder axis), y %.1f .. %.1f; top z %.1f, rear x %.1f, front x %.1f, bottom cut at z %.1f'
              % (rd, cx, Z2 + cz, math.hypot(cx, cz), y0, y1, Z2 + cz + rd, cx - rd, cx + rd, S['ztrim']), flush=True)
    else:
        eg = fairing(*S['yfair'])
        eg = fil(eg, lambda w: w.faces('<Y').edges(), (10.0, 6.0, 3.0), 'fairing, body-side edge')
        eg = fil(eg, lambda w: w.faces('>Y').edges(), (3.0, 2.0), 'fairing, arm-side edge')
        fp = face_plate(fairing(S['yface'][0] - 1.0, S['yface'][1] + 1.0))
        if fp is not None: eg = fuse(eg, fp, 'raised arm-side face')
        eg = bop_cut(eg, trim, 'flat bottom of the fairing (z %.1f)' % S['ztrim'])
        if rcut is not None: eg = bop_cut(eg, rcut, 'spring-post recess in the fairing face')
        eg = fuse(eg, ped, 'shoulder body-side pedestal')
        s = junction_blend(s, eg, (16.0, 12.0, 8.0, 5.0), 'fairing into the turret')
        r, y0c, y1c = S['capin_b']; cap = fil(ycyl(r, 0.0, Z2, y0c, y1c), lambda w: w.faces('<Y').edges(), (15.0, 12.0, 8.0), 'inboard hub cap (motor cap) end')
        rb = S['rb']
        print('SHOULDER b: fairing: front circle r %.1f, hump arc r %.1f over %g..%g deg, shoulders R %.1f, y %.1f .. %.1f; top z %.1f, rear x %.1f, bottom cut at z %.1f'
              % (S['rF'], rb, HUMP['ang'][0], HUMP['ang'][1], S['rcorn'], S['yfair'][0], S['yfair'][1], Z2 + (rb - S['rcorn']) * math.sin(math.radians(HUMP['ang'][0])) + S['rcorn'], -rb, S['ztrim']), flush=True)
    y0, y1 = S['y1out']; r = S['r1out']
    b = fuse(ycyl(r, 0.0, Z2, y0, y1), box(-r, r, y0, y1, z1 - 6.0, Z2), 'shoulder outer slice')
    b = fil(b, lambda w: w.faces('>Y').edges(), (10.0, 6.0, 3.0), 'shoulder outer slice end')
    s = fuse(s, b, 'shoulder outer slice onto the turret')
    ro, y0o, y1o = S['capout']; capo = fil(ycyl(ro, 0.0, Z2, y0o, y1o), lambda w: w.faces('>Y').edges(), (1.5, 1.0), 'outboard hub cap disc edge')
    PARTS['E1_turret_shoulder'] = (s, 1, 'revolved turret with cove and collar, body-side slice round the cable hump (variant %s: %s) with the spring-post recess, and the outer slice'
                                   % (VAR, 'one eccentric round drum' if VAR == 'a' else 'fairing'), 'dark')
    PARTS['E1_cap_inboard'] = (cap, 1, 'inboard shoulder hub cap disc (%s)' % ('flat disc on the drum face' if VAR == 'a' else 'motor cap'), 'light')
    PARTS['E1_cap_outboard'] = (capo, 1, 'outboard shoulder hub cap disc on the outer slice end', 'light')
def build_e2():
    y0, y1 = S['y2']
    s = hullprism([(0.0, Z2, S['r2s']), (X3, Z3, S['r2e'])], 'XZ', y0, y1)
    s = fil(s, lambda w: w.faces('<Y or >Y').edges(), (6.0, 4.0, 2.0), 'upper-arm bar edges')
    pad = hullprism([(S['pad2'][0], Z2, S['pad2'][1]), (X3, Z3, S['r2e'] - 2.0)], 'XZ', y1 - 1.0, S['y2pad'])
    pad = fil(pad, lambda w: w.faces('>Y').edges(), (1.8, 1.2, 0.8), 'upper-arm outer panel edge')
    s = fuse(s, pad, 'upper-arm outer panel')
    pin = hullprism([(200.0, Z2, 60.0), (X3, Z3, S['r2e'])], 'XZ', S['y2padin'], y0 + 1.0)
    pin = fil(pin, lambda w: w.faces('<Y').edges(), (1.8, 1.2, 0.8), 'upper-arm body-side panel edge')
    s = fuse(s, pin, 'upper-arm body-side panel')
    pn = hullprism([(0.0, Z2, S['r2s']), (S['x2pan'], Z2, S['r2s'])], 'XZ', S['y2pan'], y0 + 1.0)
    pn = fil(pn, lambda w: w.faces('<Y').edges(), (4.0, 2.5, 1.5), 'upper-arm thick body-side panel edge')
    pn = bop_cut(pn, ycyl(S['r2hole'], 0.0, Z2, S['y2pan'] - 1.0, y0 + 2.0), 'hole round the shoulder motor can in the thick panel')
    pn = bop_cut(pn, ycyl(S['rpb'], PBX, PBZ, S['y2pan'] - 1.0, y0 + 2.0), 'hole round the spring post head in the thick panel')
    s = fuse(s, pn, 'upper-arm thick body-side panel')
    PARTS['E2_upper_arm'] = (s, 2, 'upper arm: tapered bar between the shoulder drum and the elbow drum, thick body-side panel with a hole round the spring post head', 'dark')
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
        s = bop_cut(s, ring, 'slot for the keeper and cable arms through the forearm end')
    except Exception as e: note('BOOLEAN FALLBACK keeper slot cutter: %s -> slot not drawn' % str(e)[:80])
    PARTS['E3_forearm'] = (s, 3, 'forearm: tapering elbow ears, fat rear tube, slim neck through the wrist fork, slot y %g..%g r %g..%g for the keeper' % (ya, yb, ri, ro), 'dark')
def rswing(th):
    """radius about the wrist pitch axis the fork may come to at angle th (deg, from +x toward +z): the forearm end r 44.5 swung over the pitch range, + clearance"""
    rn, cl, q0, q1, _ = S['f_swing']; c_hi = 180.0 - q1; c_lo = 180.0 - q0 - 360.0
    if c_lo + 90.0 < th < c_hi - 90.0: return rn + cl
    d = (c_hi - th) if th >= c_hi - 90.0 else (th - c_lo)
    return max(rn + cl, (rn + cl) / math.sin(math.radians(d)))      # cl measured square to the forearm end's flank
def build_e4():
    cr, cb, nz = S['f_cr'], S['f_cb'], S['f_nose']; xf, rc, zu = S['f_xf'], S['f_rcc'], S['f_zu']; y0, y1 = S['f_y']; q = math.sqrt(0.5)
    tN, tR = tang(nz, cr); bR, bB = tang(cr, cb)
    w = (cq.Workplane('XZ', origin=(0, y0, 0)).moveTo(xf, cb[1]).lineTo(xf, zu - rc).threePointArc((xf + rc - rc * q, zu - rc + rc * q), (xf + rc, zu)).lineTo(nz[0], zu))
    w = arc_to(w, nz, (nz[0], zu), tN).lineTo(*tR); w = arc_to(w, cr, tR, bR).lineTo(*bB); w = arc_to(w, cb, bB, (xf, cb[1])).close()
    s = w.extrude(-(y1 - y0)).val()
    print('FORK side profile: rear circle r %.1f, front-bottom circle r %.1f at x %.1f z %.1f, cheek front x %.1f, concave R %.1f, deck underside z %.1f, nose r %.1f to x %.1f, top line %s -> %s; width y %g..%g'
          % (cr[2], cb[2], cb[0], cb[1], xf, rc, zu, nz[2], nz[0] + nz[2], tuple(round(v_, 2) for v_ in tN), tuple(round(v_, 2) for v_ in tR), y0, y1), flush=True)
    s = fil(s, lambda w_: w_.faces('<Y').edges(), S['f_side'][0], 'fork side edges, body side (one rounded block: cheek, bridge and deck)')
    s = fil(s, lambda w_: w_.faces('>Y').edges(), S['f_side'][1], 'fork side edges, outer side (one rounded block: cheek, bridge and deck)')
    span = S['f_swing'][4]; ths = [span - 2.5 * k for k in range(int(round(2 * span / 2.5)) + 1)]
    cp = [(X4 + rswing(t_) * math.cos(math.radians(t_)), Z4 + rswing(t_) * math.sin(math.radians(t_))) for t_ in ths]
    m0, m1 = S['f_ymid']
    try:
        mc = (cq.Workplane('XZ', origin=(0, m0, 0)).moveTo(*cp[0]).spline(cp[1:], includeCurrent=True).lineTo(X4 - 200.0, Z4 - 150.0).lineTo(X4 - 200.0, Z4 + 150.0).close()
              .extrude(-(m1 - m0)).val())
        s = bop_cut(s, mc, 'fork middle cut along the forearm end swing outline')
    except Exception as e:
        note('BOOLEAN FALLBACK fork middle cut (spline): %s -> straight cut at x %.1f' % (str(e)[:60], X4 + 46.2)); s = bop_cut(s, box(X4 - 200.0, X4 + 46.2, m0, m1, 150.0, 450.0), 'fork middle cut, straight')
    print('FORK middle cut y %g..%g along r(th): %s' % (m0, m1, ', '.join('%g:%.1f' % (t_, rswing(t_)) for t_ in (-60.0, -45.0, -30.0, 0.0, 30.0, 45.0, 60.0))), flush=True)
    (xa, xb), r = S['xcap4'], S['rcap4']; za, zb = S['zcap4']
    cap = fil(hullprism([(xa, 0.0, r), (xb, 0.0, r)], 'XY', za, zb), lambda w_: w_.faces('>Z').edges(), S['rcap4top'], 'fork cap over the yaw motor, top edge')
    s = fuse(s, cap, 'fork cap over the yaw motor')
    r0, r1, a0, a1, ly0, ly1 = S['skin4']
    s = fuse(s, sector_xz(X4, Z4, r0, r1, a0, a1, ly0, ly1), 'fork drum skin in the cable band')
    gk = KP['grow']; kp = hullprism([(x_, z_, gk) for x_, z_ in KP['hull']], 'XZ', KP['y'][0] - gk, KP['y'][1] + gk)
    s = bop_cut(s, kp, 'pocket round the wrist keeper rev A (+%g)' % gk)
    PARTS['E4_wrist_fork'] = (s, 4, 'wrist fork, one rounded block: cheeks, bridge and deck from one side profile, middle cut along the forearm end swing, cap over the yaw motor, drum skin, keeper pocket', 'dark')
def build_e5():
    z0, z1 = S['z5']; r = S['r5']
    s = hullprism([(X5, 0.0, r), (S['x5f'] - r, 0.0, r)], 'XY', z0, z1)
    s = fuse(s, box(S['x5f'] - r - 1.0, S['x5f'], -r, r, z0, z1), 'head front block')
    s = fil(s, lambda w: w.faces('<Z').edges(), (10.0, 6.0, 3.0), 'head underside edge')
    d = cyl(2 * S['r5d'], (S['x5d'], 0.0, ZR), (S['x5f'], 0.0, ZR))
    wt, zt, wb, zb, rr = S['ridge']; xr0 = S['x5d']
    def ridge(zc, zin, hw, what):
        pts = [(xr0 + rr, zc, rr), (xr0 + 20.0, zc, rr), (S['x5f'] - rr - 1.0, zin, rr), (xr0 + rr, zin, rr)]
        if zc > zin: pts = pts[::-1]
        return fil(hullprism(pts, 'XZ', -hw, hw), lambda w: w.faces('<Y or >Y').edges(), (4.0, 2.5), what)
    s = fuse(fuse(s, d, 'roll drum'), ridge(zt, ZR + 18.0, wt, 'top ridge edges'), 'ridge over the roll motor top plug keeper')
    s = fuse(s, ridge(zb, ZR - 18.0, wb, 'bottom ridge edges'), 'ridge over the roll motor bottom plug keeper')
    s = fuse(s, cyl(2 * S['lip5'][0], (X5, 0.0, z1 - 1.0), (X5, 0.0, S['lip5'][1])), 'lip ring inside the cap rim')
    PARTS['E5_wrist_head'] = (s, 5, 'wrist head, one body: cup round the yaw motor, roll drum, ridges over the two roll-motor plug keepers', 'black')
def build_e6():
    xa, xd = S['x6']; ra, rb = S['r6']
    s = (cq.Workplane('XZ').moveTo(xa, ZR).lineTo(xa, ZR + ra).lineTo(xd, ZR + rb).lineTo(xd, ZR).close().revolve(360.0, (0, ZR, 0), (1, ZR, 0)).val())
    s = fil(s, lambda w: w.faces('<X').edges(), (8.0, 6.0, 4.0), 'gripper collar rear edge')
    p0, p1, hw, ri, ro = S['pad6']
    for sg, nm in ((1.0, 'top'), (-1.0, 'bottom')):
        z_a, z_b = (ZR + ri, ZR + ro) if sg > 0 else (ZR - ro, ZR - ri)
        pd = fil(box(p0, p1, -hw, hw, z_a, z_b), lambda w: w.edges(), (3.0, 2.0, 1.0), 'collar pad over the gripper cable keeper, %s' % nm)
        s = fuse(s, pd, 'collar pad over the gripper cable keeper, %s' % nm)
    PARTS['E6_gripper_collar'] = (s, 6, 'gripper collar: cone over the two gripper brackets with pads over the two cable keepers, turns with the gripper', 'black')

def step(name, fn):
    t1 = time.time()
    try: fn(); print('BUILD ok', name, round(time.time() - t1, 1), 's', flush=True)
    except Exception:
        import traceback; traceback.print_exc(); print('BUILD FAILED', name, '(the other bodies are still built)', flush=True); NOTES.append('BUILD FAILED ' + name)
step('turret + shoulder + hub caps', build_e1); step('upper arm', build_e2); step('forearm', build_e3); step('wrist fork', build_e4); step('wrist head', build_e5); step('gripper collar', build_e6)

NBODY = 8
RES = dict(concept=CONCEPT, shoulder=VAR, arm=MD5, envelope=EMD5, script=SMD5, parts=[], screws=[], notes=NOTES, numbers=S, recess=REC, keeper_hull=KP, colours=COLOURS)
tot = 0.0; bycol = {k: 0.0 for k in COLOURS}
for nm, (s_, li, where, col) in PARTS.items():
    row = dict(name=nm, link=li, where=where, colour=col, hex=COLOURS[col][1])
    try:
        v = float(s_.Volume()); a = float(s_.Area()); bb = s_.BoundingBox(); ns = len(s_.Solids()); m = a * SKIN * PETG; tot += m; bycol[col] += m
        row.update(volume_mm3=round(v, 1), area_mm2=round(a, 1), skin_mass_g=round(m, 1), solids=ns, valid=bool(s_.isValid()),
                   box=[round(float(v_), 1) for v_ in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)])
        cq.exporters.export(W(s_), os.path.join(OUT, nm + '.step'))
        print('PART %-20s link %d  %-10s %s  skin %6.1f g (area %.0f cm2 x %.1f mm)  solids %d valid %s  box %s  | %s'
              % (nm, li, COLOURS[col][0], COLOURS[col][1], m, a / 100.0, SKIN, ns, row['valid'], row['box'], where), flush=True)
    except Exception as e:
        row['error'] = str(e)[:200]; print('PART %s EXPORT FAILED: %s' % (nm, str(e)[:200]), flush=True)
    RES['parts'].append(row)
print('CONCEPT ' + CONCEPT + ': %d bodies (incl. 2 light-grey hub cap discs) = 18 printed shells in the plan (turret/shoulder 4 + 2 caps, upper arm 2, forearm 4, fork 2, head 2, collar 2), about 31 screws planned; none of that is modelled' % NBODY, flush=True)
print('CONCEPT ' + CONCEPT + ': skin mass %.0f g PETG at %.1f mm (outer area of the solid bodies incl. their flat seam faces; ribs and bosses not counted)' % (tot, SKIN), flush=True)
print('CONCEPT ' + CONCEPT + ': skin mass by colour: ' + ', '.join('%s %s %.0f g' % (COLOURS[k][0], COLOURS[k][1], bycol[k]) for k in ('dark', 'black', 'light')), flush=True)
print('CONCEPT ' + CONCEPT + ': fallbacks / notes: %d' % len(NOTES), flush=True)
for n_ in NOTES: print('   ', n_, flush=True)
RES.update(part_count=len(PARTS), skin_mass_g=round(tot, 1), skin_mass_by_colour_g={COLOURS[k][0]: round(v_, 1) for k, v_ in bycol.items()})
json.dump(RES, open(os.path.join(OUT, 'concept74.json'), 'w'), indent=1, default=str)
nok = len([r for r in RES['parts'] if 'error' not in r])
print('CONCEPT74 %s done: %d of %d bodies exported to %s, %d s' % (CONCEPT, nok, len(PARTS), OUT, round(time.time() - t0)), flush=True)
sys.exit(0 if nok == len(PARTS) and nok == NBODY else 3)
