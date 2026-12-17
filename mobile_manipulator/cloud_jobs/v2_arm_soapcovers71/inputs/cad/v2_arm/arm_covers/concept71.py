"""concept71.py: CONCEPT E2 = concept E (concept70.py, job 70) with the eight fixes of the 12-17 review. PICTURES ONLY: solid white bodies, nothing hollowed, nothing gated.
Six solid bodies, one per link (E: five):
  E1  turret + shoulder, link 1: ONE revolved turret (disc r 120 with a rolled R14 edge, a concave R25 cove up into a round collar r 81), slotted for the upper arm;
      the shoulder drum's two outer slices grow out of it: body side d156 x 63 (motor, cheek, both plug keepers and the dummy plug's tail), outer side d124 x 22.
  E2  upper arm, link 2: tapered bar = hull of r 62 about the shoulder axis (the motor can is r 60: no dark ring any more) and r 66 about the elbow axis,
      faces 1 off the metal on the body side, 2.1 on the outer side, plus a 1.5 raised panel on the outer face over the wall's screw heads.
  E3  forearm, link 3: fat rear tube (r 52 to r 48, R12 edges) that steps down to a slim neck (r 44.5, R2.5 edges) inside the reach of the wrist fork;
      elbow ears now taper forward (hull of the elbow drum, the tube's rear and a point 96 in front of the elbow) instead of hanging down as a slab.
  E4  wrist fork, link 4: cheeks, bridge, a lip over the wide root of the fork's top tab, neck and a taller cap (to z 346) over the yaw motor.
  E5  wrist head, link 5: cup round the yaw motor, roll drum, and a hump over the roll motor's top plug and the metal tongue that holds its keeper.
  E6  gripper collar, link 6 (NEW, turns with the gripper): round bell d100 flaring to d138 over the two gripper brackets, from the roll seam to the gripper's base plate.
Frame: x forward, y outboard, z up, mm, home pose; every body is drawn on its own link at home.
Run (cloud, must sit in cad/v2_arm/arm_covers): python3 -u concept71.py   -> out/concept71/E2/*.step + concept71.json
Never ran on this Mac (no CAD kernel): py_compile + a stub run; the outline helper and the six bodies (as plain prisms, no rounds) were checked with numpy
(echk71.py numbers in out/concept71_notes.md)."""
import os, sys, json, math, time, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); CONCEPT = 'E2'
OUT = os.path.join(HERE, 'out', 'concept71', CONCEPT); os.makedirs(OUT, exist_ok=True)
ARM = os.environ.get('ARM71') or os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'arm_v2b.py'))
os.environ['LIB'] = '1'; g = {'__file__': ARM, '__name__': 'arm_lib'}; t0 = time.time()
try: exec(compile(open(ARM).read(), ARM, 'exec'), g)
except SystemExit: pass
cq = g['cq']; box = g['box']; cyl = g['cyl']; prof = g['prof']
MD5 = hashlib.md5(open(ARM, 'rb').read()).hexdigest()[:8]; print('arm', MD5, round(time.time() - t0), 's', flush=True)
SMD5 = hashlib.md5(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:8]; print('script concept71.py md5', SMD5, 'CONCEPT', CONCEPT, flush=True)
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

def rrect(x0, x1, y0, y1, z0, z1, r, what):
    """box with its four vertical edges rounded r (plain box if the kernel refuses)"""
    b_ = box(x0, x1, y0, y1, z0, z1)
    return fil(b_, lambda w: w.edges('|Z'), (r, r * 0.6), what)

# ---------------------------------------------------------------- the numbers of the concept (one place)
S = dict(
    y2=(-39.0, 26.0), y2pad=27.5,     # upper-arm bar faces (metal walls -38 / 23.9); raised panel on the outer face (wall screw heads reach 26.65)
    r2s=62.0, r2e=66.0,               # bar radius about the shoulder axis (motor can r 60) / the elbow axis
    r1in=78.0, y1in=(-104.0, -41.0), ped_in=(70.0, -86.0),   # shoulder drum, body-side slice (plug tail tip at r 71.1, y -87); its pedestal half width and far face
    r1out=62.0, y1out=(28.0, 50.0),   # shoulder drum, outer slice (cheek plate r 50 to y 39.6)
    rt=120.0, zt0=54.2, zt1=76.5, redge=14.0, rcove=25.0, rcol=81.0, zcol=104.0,   # turret: disc radius, bottom (0.8 over the tray lid), flat top (plate top 74.92), rolled edge, cove, collar
    y3=(-52.0, 53.0), r3r=52.0, x3r=X3 - 28.0, r3m=48.0, x3m=X4 - 100.0,          # forearm rear tube: faces, rear circle, front circle (its tip is 5 behind the fork cheeks)
    y3n=(-47.2, 51.5), r3w=44.5,                                                   # forearm neck inside the fork's reach (fork leg at -48.76, fork web passes at r 46)
    y3in=(-52.0, -40.5), y3out=(29.5, 53.0), xe2=X3 + 96.0,                        # elbow ears and the front circle of their outline (radius r3m)
    ycap3=(-68.0, -52.0), rcap3=40.0, yboss3=(51.5, 61.5),
    y4in=(-74.0, -48.5), y4out=(62.5, 75.0), r4=47.0, x4f=X4 + 39.0, r4f=14.0, z4f=(257.0, 314.0),
    xb4=(X4 + 46.2, X4 + 53.0), zb4=(243.0, 328.0),
    zlip=(317.0, 328.0),                                                           # lip over the wide root of the fork's top tab (tab z 317.7 .. 324.05)
    rcap4=30.0, zcap4=(309.0, 346.0),
    r5=31.5, z5=(249.0, 307.0), x5f=680.0, x5d=X5 + 31.5, r5d=30.5,                # head: cup radius, heights, roll seam plane, roll drum start and radius (motor can r 28.5)
    hump=(X5 + 31.5, X5 + 57.0, 18.0, 300.0, 346.0),                               # hump over the roll motor's top plug: x0, x1, half width, z0, z1 (metal tongue: y +-14 to z 341.4)
    x6=(681.5, 714.0, 724.0, 733.0), r6=(50.0, 69.0))                              # gripper collar: start, end of the straight part, end of the flare, end; radii (bracket legs r 47.6, flanges r 66.2)
PARTS = {}

def build_e1():
    R, e, c, rc = S['rt'], S['redge'], S['rcove'], S['rcol']; z0, z1, zc = S['zt0'], S['zt1'], S['zcol']; q = math.sqrt(0.5)
    s = (cq.Workplane('XZ').moveTo(0.0, z0).lineTo(R, z0).lineTo(R, z1 - e).threePointArc((R - e + e * q, z1 - e + e * q), (R - e, z1))
         .threePointArc((R - e - c * q, z1 + c - c * q), (rc, z1 + c)).lineTo(rc, zc).lineTo(0.0, zc).close().revolve(360.0, (0, 0, 0), (0, 1, 0)).val())
    assert abs((R - e - c) - rc) < 1e-6, 'cove must end on the collar'
    s = bop_cut(s, box(-R - 5, R + 5, S['y1in'][1], S['y1out'][0], z1, zc + 5), 'slot for the upper arm through the collar')
    y0, y1 = S['y1in']; r = S['r1in']; hw, yp = S['ped_in']
    a = fil(ycyl(r, 0.0, Z2, y0, y1), lambda w: w.faces('<Y').edges(), (18.0, 15.0, 10.0), 'shoulder body-side slice end')
    a = fuse(a, rrect(-hw, hw, yp, y1, z1 - 6.0, Z2, 10.0, 'body-side pedestal corners'), 'shoulder body-side pedestal')
    y0, y1 = S['y1out']; r = S['r1out']
    b = fuse(ycyl(r, 0.0, Z2, y0, y1), box(-r, r, y0, y1, z1 - 6.0, Z2), 'shoulder outer slice')
    b = fil(b, lambda w: w.faces('>Y').edges(), (10.0, 6.0, 3.0), 'shoulder outer slice end')
    s = fuse(fuse(s, a, 'shoulder body-side slice onto the turret'), b, 'shoulder outer slice onto the turret')
    PARTS['E1_turret_shoulder'] = (s, 1, 'revolved turret with a cove and collar, and the two outer slices of the shoulder drum')
def bop_cut(a, b, what):
    try:
        o = a.cut(b)
        if ok(o): return o
        raise ValueError('result not valid')
    except Exception as e:
        note('BOOLEAN FALLBACK %s: %s -> cut left out' % (what, str(e)[:80])); return a
def build_e2():
    y0, y1 = S['y2']
    s = hullprism([(0.0, Z2, S['r2s']), (X3, Z3, S['r2e'])], 'XZ', y0, y1)
    s = fil(s, lambda w: w.faces('<Y or >Y').edges(), (6.0, 4.0, 2.0), 'upper-arm bar edges')
    pad = hullprism([(150.0, Z2, 40.0), (X3, Z3, S['r2e'] - 2.0)], 'XZ', y1 - 1.0, S['y2pad'])
    pad = fil(pad, lambda w: w.faces('>Y').edges(), (1.2, 0.8), 'upper-arm raised panel edge')
    s = fuse(s, pad, 'upper-arm raised panel')
    PARTS['E2_upper_arm'] = (s, 2, 'upper arm: tapered bar between the shoulder drum and the elbow drum')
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
    PARTS['E3_forearm'] = (s, 3, 'forearm: tapering elbow ears, fat rear tube, slim neck through the wrist fork')
def build_e4():
    ck = [(X4, Z4, S['r4']), (S['x4f'], S['z4f'][0], S['r4f']), (S['x4f'], S['z4f'][1], S['r4f'])]
    ci = fil(hullprism(ck, 'XZ', *S['y4in']), lambda w: w.faces('<Y').edges(), (12.0, 8.0, 4.0), 'fork cheek, body side, outer edge')
    co = fil(hullprism(ck, 'XZ', *S['y4out']), lambda w: w.faces('>Y').edges(), (10.0, 6.0, 3.0), 'fork cheek, outer side, outer edge')
    xa, xb = S['xb4']; ya, yb = S['y4in'][0] + 4.0, S['y4out'][1] - 4.0
    br = box(xa, xb, ya, yb, S['zb4'][0], S['zb4'][1])
    lip = prof('XY', [(xa, -58.0), (X4 + 57.0, -58.0), (X4 + 66.0, -34.0), (X4 + 66.0, 34.0), (X4 + 57.0, 72.0), (xa, 72.0)], S['zlip'][0], S['zlip'][1])
    z0, z1 = S['zcap4']; r = S['rcap4']
    nk = fuse(cyl(2 * r, (X5, 0.0, z0), (X5, 0.0, z1)), box(xa, X5, -r, r, z0, z1), 'fork neck')
    nk = fil(nk, lambda w: w.faces('>Z').edges(), (10.0, 6.0, 3.0), 'yaw cap top edge')
    s = fuse(fuse(fuse(fuse(ci, br, 'fork bridge'), co, 'fork cheek, outer side'), lip, 'lip over the fork tab root'), nk, 'fork neck and yaw cap')
    PARTS['E4_wrist_fork'] = (s, 4, 'wrist fork: two cheeks, bridge, lip over the tab root, neck and tall cap over the yaw motor')
def build_e5():
    z0, z1 = S['z5']; r = S['r5']
    s = hullprism([(X5, 0.0, r), (S['x5f'] - r, 0.0, r)], 'XY', z0, z1)
    s = fuse(s, box(S['x5f'] - r - 1.0, S['x5f'], -r, r, z0, z1), 'head front block')
    s = fil(s, lambda w: w.faces('<Z').edges(), (10.0, 6.0, 3.0), 'head underside edge')
    d = cyl(2 * S['r5d'], (S['x5d'], 0.0, ZR), (S['x5f'], 0.0, ZR))
    hx0, hx1, hw, hz0, hz1 = S['hump']
    h = fil(box(hx0, hx1, -hw, hw, hz0, hz1), lambda w: w.edges('|Z').edges('>X'), (10.0, 6.0), 'hump front corners')
    h = fil(h, lambda w: w.faces('>Z').edges(), (5.0, 3.0), 'hump top edge')
    s = fuse(fuse(s, d, 'roll drum'), h, 'hump over the roll motor plug')
    PARTS['E5_wrist_head'] = (s, 5, 'wrist head: cup round the yaw motor, roll drum, hump over the roll motor plug')
def build_e6():
    xa, xb, xc, xd = S['x6']; ra, rb = S['r6']
    s = (cq.Workplane('XZ').moveTo(xa, ZR).lineTo(xa, ZR + ra).lineTo(xb, ZR + ra).lineTo(xc, ZR + rb).lineTo(xd, ZR + rb).lineTo(xd, ZR).close()
         .revolve(360.0, (0, ZR, 0), (1, ZR, 0)).val())
    s = fil(s, lambda w: w.faces('<X').edges(), (8.0, 5.0, 3.0), 'gripper collar rear edge')
    PARTS['E6_gripper_collar'] = (s, 6, 'gripper collar: round bell over the two gripper brackets, turns with the gripper')

def step(name, fn):
    t1 = time.time()
    try: fn(); print('BUILD ok', name, round(time.time() - t1, 1), 's', flush=True)
    except Exception:
        import traceback; traceback.print_exc(); print('BUILD FAILED', name, '(the other bodies are still built)', flush=True); NOTES.append('BUILD FAILED ' + name)
step('turret + shoulder', build_e1); step('upper arm', build_e2); step('forearm', build_e3); step('wrist fork', build_e4); step('wrist head', build_e5); step('gripper collar', build_e6)

DRUMS = [('turret disc', 2 * S['rt'], S['zt1'] - S['zt0']), ('turret collar', 2 * S['rcol'], S['zcol'] - S['zt1']), ('shoulder drum (three slices)', 2 * S['r1in'], S['y1out'][1] - S['y1in'][0]),
         ('elbow drum (ear, bar end, ear) + bearing cap', 2 * S['r2e'], S['y3out'][1] - S['ycap3'][0]), ('wrist-pitch drum (cheek, forearm neck, cheek)', 2 * S['r4'], S['y4out'][1] - S['y4in'][0]),
         ('yaw cup + cap', 2 * S['r5'], S['zcap4'][1] - S['z5'][0]), ('roll drum', 2 * S['r5d'], S['x5f'] - S['x5d']), ('gripper collar', 2 * S['r6'][0], S['x6'][3] - S['x6'][0])]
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
print('CONCEPT E2: 6 bodies = 16 printed shells in the plan (4 + 2 + 4 + 2 + 2 + 2; today 14 parts without a gripper collar), about 29 screws planned (today 28), 0 new tapped holes planned; none of that is modelled', flush=True)
print('CONCEPT E2: skin mass %.0f g PETG at %.1f mm (outer area of the solid bodies incl. their flat seam faces; ribs and bosses not counted)' % (tot, SKIN), flush=True)
print('CONCEPT E2: fallbacks / notes: %d' % len(NOTES), flush=True)
for n_ in NOTES: print('   ', n_, flush=True)
RES.update(part_count=len(PARTS), skin_mass_g=round(tot, 1))
json.dump(RES, open(os.path.join(OUT, 'concept71.json'), 'w'), indent=1, default=str)
nok = len([r for r in RES['parts'] if 'error' not in r])
print('CONCEPT71 E2 done: %d of %d bodies exported to %s, %d s' % (nok, len(PARTS), OUT, round(time.time() - t0)), flush=True)
sys.exit(0 if nok == len(PARTS) and nok == 6 else 3)
