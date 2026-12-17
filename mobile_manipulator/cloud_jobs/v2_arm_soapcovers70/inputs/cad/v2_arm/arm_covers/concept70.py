"""concept70.py: CONCEPT E, a cobot-style FULL enclosure of the V2 arm (2026-12-17, job 70). PICTURES ONLY: solid white bodies, nothing hollowed, nothing gated
(no clearance sweep, no cable table, no wall or print check). User on concept D: "this is really ugly, not nearly covered enough".

One solid body per link (the printed shells would be these bodies' skins, split as out/concept70_notes.md says):
  E1  turret + shoulder, link 1: a low round base (r 115, flared to r 124 over the fixed tray) under a horizontal drum on the shoulder axis in THREE slices:
      body-side slice d144 x 57 (motor, cheek, plugs) and outer slice d112 x 21.5 (cheek plate, bearing) belong to E1; the middle slice is the upper arm's round end.
  E2  upper arm, link 2: ONE flat-sided round-ended bar, 62.5 wide, r 56 about the shoulder axis running tangentially to r 66 about the elbow axis.
      It is the MIDDLE slice of both drums (the metal has the upper arm between the yoke cheeks and between the forearm's two side plates).
  E3  forearm, link 3: two ears on the elbow axis (r 66, outside the bar's two faces) rising into ONE round-ended tube (r 50 about a point 28 behind the elbow axis, tapering to r 44.5
      about the wrist-pitch axis), plus a bearing cap on the body side of the elbow and a boss over the wrist-pitch motor neck. At the wrist it is the MIDDLE slice.
  E4  wrist fork, link 4: two round cheeks on the wrist-pitch axis (outside the forearm tube), the cross bridge in front, and a neck + round cap over the top of
      the yaw motor. Its bore passes the forearm's round end at r 46 (concentric seam, 1.5): the forearm metal there is r 44 and the fork plate r 46.
  E5  wrist head, link 5: a cup about the yaw axis round the yaw motor (r 31.5: the fork's cross plate is 33.65 from that axis) running forward into the
      roll drum (d63 about the roll axis) that ends flat at the roll seam in front of the gripper.
Seams: planes perpendicular to the joint axis, 2 wide (shoulder y -40..-38 and 24.5..26.5; elbow the same two planes; wrist pitch y -48.5..-46.5 and 61.5..62.5;
yaw: plane z 307..309; roll: plane x 680), plus the concentric r 44.5 / r 46 seam under the fork bridge.

Frame: x forward, y outboard, z up, mm, home pose; every body is drawn on its own link at home.
Run (cloud, must sit in cad/v2_arm/arm_covers): python3 -u concept70.py   -> out/concept70/E/*.step + concept70.json
Never ran on this Mac (no CAD kernel): py_compile + a stub run; the outline helper and the five bodies (as plain prisms, no rounds) were checked with numpy:
no body of one link inside another's at home, reach, park, each joint over its whole range, and 2034 poses the firmware allows."""
import os, sys, json, math, time, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); CONCEPT = 'E'
OUT = os.path.join(HERE, 'out', 'concept70', CONCEPT); os.makedirs(OUT, exist_ok=True)
ARM = os.environ.get('ARM70') or os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'arm_v2b.py'))
os.environ['LIB'] = '1'; g = {'__file__': ARM, '__name__': 'arm_lib'}; t0 = time.time()
try: exec(compile(open(ARM).read(), ARM, 'exec'), g)
except SystemExit: pass
cq = g['cq']; box = g['box']; cyl = g['cyl']
MD5 = hashlib.md5(open(ARM, 'rb').read()).hexdigest()[:8]; print('arm', MD5, round(time.time() - t0), 's', flush=True)
SMD5 = hashlib.md5(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:8]; print('script concept70.py md5', SMD5, 'CONCEPT', CONCEPT, flush=True)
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

# ---------------------------------------------------------------- the numbers of the concept (one place)
S = dict(
    y2=(-38.0, 24.5),                 # upper-arm bar faces (metal walls -38 / 23.9; forearm side plates at -41 / 40.9, yoke lip at 26.9)
    r2s=56.0, r2e=66.0,               # bar radius about the shoulder / elbow axis (elbow: the motor's front plug keeper reaches r 61.2)
    r1in=72.0, y1in=(-97.0, -40.0), y1ped=-89.0,  # shoulder drum, body-side slice (motor can r 60, cheek r 66 to y -82.55, motor end at y -91.2) and where its pedestal ends
    r1out=56.0, y1out=(26.5, 48.0),   # shoulder drum, outer slice (cheek plate r 50 to y 39.6)
    rt=115.0, rtb=124.0, zt0=54.2, ztf=64.0, zt1=78.0,   # turret base: wall radius, flared bottom radius at zt0 (2.0 over the tray lid's inner band), flare top, flat top (base plate top 74.92)
    y3=(-46.5, 51.5), r3r=50.0, x3r=X3 - 28.0, r3w=44.5,  # forearm tube: faces, rear radius about (x3r, Z4), radius about the wrist-pitch axis
    y3in=(-52.0, -40.0), y3out=(26.5, 51.5), xe2=X3 + 56.0, re2=49.0,   # elbow ears (slabs outside the bar) and the second upper circle of their outline
    ycap3=(-68.0, -52.0), rcap3=40.0,                    # bearing cap on the body side of the elbow (bearing block to y -57.75, shoulder screw head to -63)
    yboss3=(50.5, 61.5),                                 # boss over the wrist-pitch motor neck (to y 60.9), r3w
    y4in=(-74.0, -48.5), y4out=(62.5, 75.0), r4=47.0, x4f=X4 + 43.0, r4f=10.0, z4f=(253.0, 318.0),   # fork cheeks: slices, radius about the pitch axis, front corner circles
    xb4=(X4 + 46.2, X4 + 53.0), zb4=(243.0, 328.0),      # fork bridge over the cross plate (plate x 555 .. 561.35)
    rcap4=30.0, zcap4=(309.0, 334.0),                    # neck + cap over the yaw motor top / fork tab / plug keeper
    r5=31.5, z5=(251.0, 307.0), x5f=680.0, x5d=X5 + 31.5)  # head: yaw cup radius, heights, roll seam plane, start of the roll drum
PARTS = {}

def build_e1():
    s = (cq.Workplane('XZ').moveTo(0.0, S['zt0']).lineTo(S['rtb'], S['zt0']).lineTo(S['rt'], S['ztf']).lineTo(S['rt'], S['zt1']).lineTo(0.0, S['zt1']).close()
         .revolve(360.0, (0, 0, 0), (0, 1, 0)).val())
    s = fil(s, lambda w: w.faces('>Z').edges(), (8.0, 5.0), 'turret base top edge')
    y0, y1 = S['y1in']; r = S['r1in']
    a = fil(ycyl(r, 0.0, Z2, y0, y1), lambda w: w.faces('<Y').edges(), (18.0, 15.0, 10.0), 'shoulder body-side slice end')
    a = fuse(a, box(-r, r, S['y1ped'], y1, S['zt1'] - 8.0, Z2), 'shoulder body-side slice pedestal')
    y0, y1 = S['y1out']; r = S['r1out']
    b = fuse(ycyl(r, 0.0, Z2, y0, y1), box(-r, r, y0, y1, S['zt1'] - 8.0, Z2), 'shoulder outer slice')
    b = fil(b, lambda w: w.faces('>Y').edges(), (15.0, 10.0, 6.0), 'shoulder outer slice end')
    s = fuse(fuse(s, a, 'shoulder body-side slice onto the base'), b, 'shoulder outer slice onto the base')
    PARTS['E1_turret_shoulder'] = (s, 1, 'turret base and the two outer slices of the shoulder drum')
def build_e2():
    y0, y1 = S['y2']
    s = hullprism([(0.0, Z2, S['r2s']), (X3, Z3, S['r2e'])], 'XZ', y0, y1)
    s = fil(s, lambda w: w.faces('<Y or >Y').edges(), (10.0, 6.0, 3.0), 'upper-arm bar edges')
    PARTS['E2_upper_arm'] = (s, 2, 'upper arm: one round-ended bar, the middle slice of the shoulder drum and of the elbow drum')
def build_e3():
    y0, y1 = S['y3']
    s = hullprism([(S['x3r'], Z4, S['r3r']), (X4, Z4, S['r3w'])], 'XZ', y0, y1)
    s = fil(s, lambda w: w.faces('<Y or >Y').edges(), (12.0, 8.0, 4.0), 'forearm tube edges')
    ear = [(X3, Z3, S['r2e']), (S['xe2'], Z4, S['re2']), (S['x3r'], Z4, S['r3r'])]
    ei = fil(hullprism(ear, 'XZ', *S['y3in']), lambda w: w.faces('<Y').edges(), (5.0, 3.0), 'elbow ear, body side, outer edge')
    eo = fil(hullprism(ear, 'XZ', *S['y3out']), lambda w: w.faces('>Y').edges(), (12.0, 8.0, 4.0), 'elbow ear, outer side, outer edge')
    cap = fil(ycyl(S['rcap3'], X3, Z3, *S['ycap3']), lambda w: w.faces('<Y').edges(), (12.0, 8.0), 'elbow bearing cap end')
    boss = fil(ycyl(S['r3w'], X4, Z4, *S['yboss3']), lambda w: w.faces('>Y').edges(), (6.0, 3.0), 'wrist-pitch motor boss end')
    for p_, nm in ((ei, 'elbow ear, body side'), (eo, 'elbow ear, outer side'), (cap, 'elbow bearing cap'), (boss, 'wrist-pitch motor boss')): s = fuse(s, p_, nm)
    PARTS['E3_forearm'] = (s, 3, 'forearm: two ears on the elbow axis rising into one tapered round-ended tube; the middle slice of the wrist-pitch drum')
def build_e4():
    ck = [(X4, Z4, S['r4']), (S['x4f'], S['z4f'][0], S['r4f']), (S['x4f'], S['z4f'][1], S['r4f'])]
    ci = fil(hullprism(ck, 'XZ', *S['y4in']), lambda w: w.faces('<Y').edges(), (12.0, 8.0, 4.0), 'fork cheek, body side, outer edge')
    co = fil(hullprism(ck, 'XZ', *S['y4out']), lambda w: w.faces('>Y').edges(), (8.0, 5.0, 3.0), 'fork cheek, outer side, outer edge')
    br = box(S['xb4'][0], S['xb4'][1], S['y4in'][0] + 4.0, S['y4out'][1] - 4.0, S['zb4'][0], S['zb4'][1])
    z0, z1 = S['zcap4']; r = S['rcap4']
    nk = fuse(cyl(2 * r, (X5, 0.0, z0), (X5, 0.0, z1)), box(S['xb4'][0], X5, -r, r, z0, z1), 'fork neck')
    nk = fil(nk, lambda w: w.faces('>Z').edges(), (12.0, 8.0, 4.0), 'yaw cap top edge')
    s = fuse(fuse(fuse(ci, br, 'fork bridge'), co, 'fork cheek, outer side'), nk, 'fork neck and yaw cap')
    PARTS['E4_wrist_fork'] = (s, 4, 'wrist fork: two cheeks on the wrist-pitch axis, the bridge in front, neck and cap over the yaw motor')
def build_e5():
    z0, z1 = S['z5']; r = S['r5']
    s = hullprism([(X5, 0.0, r), (S['x5f'] - r, 0.0, r)], 'XY', z0, z1)                      # stadium in plan: yaw cup running forward
    s = fuse(s, box(S['x5f'] - r - 1.0, S['x5f'], -r, r, z0, z1), 'head front block')         # square front end at the roll seam
    s = fil(s, lambda w: w.faces('<Z').edges(), (12.0, 8.0, 4.0), 'head underside edge')
    d = fil(cyl(2 * r, (S['x5d'], 0.0, ZR), (S['x5f'], 0.0, ZR)), lambda w: w.faces('<X').edges(), (4.0, 2.0), 'roll drum rear edge')
    s = fuse(s, d, 'roll drum')
    PARTS['E5_wrist_head'] = (s, 5, 'wrist head: cup round the yaw motor running forward into the roll drum')

def step(name, fn):
    t1 = time.time()
    try: fn(); print('BUILD ok', name, round(time.time() - t1, 1), 's', flush=True)
    except Exception:
        import traceback; traceback.print_exc(); print('BUILD FAILED', name, '(the other bodies are still built)', flush=True); NOTES.append('BUILD FAILED ' + name)
step('turret + shoulder', build_e1); step('upper arm', build_e2); step('forearm', build_e3); step('wrist fork', build_e4); step('wrist head', build_e5)

DRUMS = [('turret base', 2 * S['rt'], S['zt1'] - S['zt0']), ('shoulder drum (three slices)', 2 * S['r1in'], S['y1out'][1] - S['y1in'][0]),
         ('elbow drum (ear, bar end, ear) + bearing cap', 2 * S['r2e'], S['y3out'][1] - S['ycap3'][0]), ('wrist-pitch drum (cheek, forearm end, cheek)', 2 * S['r4'], S['y4out'][1] - S['y4in'][0]),
         ('yaw cup + cap', 2 * S['r5'], S['zcap4'][1] - S['z5'][0]), ('roll drum', 2 * S['r5'], S['x5f'] - S['x5d'])]
RES = dict(concept=CONCEPT, arm=MD5, script=SMD5, parts=[], screws=[], notes=NOTES, numbers=S, drums=[dict(name=n, diameter=d, length=l) for n, d, l in DRUMS])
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
print('CONCEPT E: 5 bodies = 14 printed shells in the plan (4 + 2 + 4 + 2 + 2; today 14 parts), about 25 screws planned (today 28), 0 new tapped holes planned; none of that is modelled', flush=True)
print('CONCEPT E: skin mass %.0f g PETG at %.1f mm (outer area of the solid bodies incl. their flat seam faces; ribs and bosses not counted)' % (tot, SKIN), flush=True)
print('CONCEPT E: fallbacks / notes: %d' % len(NOTES), flush=True)
for n_ in NOTES: print('   ', n_, flush=True)
RES.update(part_count=len(PARTS), skin_mass_g=round(tot, 1))
json.dump(RES, open(os.path.join(OUT, 'concept70.json'), 'w'), indent=1, default=str)
nok = len([r for r in RES['parts'] if 'error' not in r])
print('CONCEPT70 E done: %d of %d bodies exported to %s, %d s' % (nok, len(PARTS), OUT, round(time.time() - t0)), flush=True)
sys.exit(0 if nok == len(PARTS) and nok == 5 else 3)
