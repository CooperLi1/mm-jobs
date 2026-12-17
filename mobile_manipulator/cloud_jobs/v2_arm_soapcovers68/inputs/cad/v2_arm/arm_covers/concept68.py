"""concept68.py: CONCEPT pictures of a much simpler, smoother arm cover set (2026-12-17). NOTHING here is gated: no clearance, cable or wall checks.
User on today's set (14 printed parts, 28 screws): "this cover geometry is too complicated and not smooth enough"; on the shoulder: "i really dont like how this looks".

  CONCEPT=A  "sleeves":     shoulder shell (2 halves) + upper-arm sleeve (2) + forearm sleeve (2) + wrist-head sleeve (2). Nothing on the wrist fork.
  CONCEPT=B  A + two plain round caps (one radius, R 40) on the OUTBOARD ends of the elbow axis and the wrist-pitch axis.
  CONCEPT=C  "long shells":  as A, but the forearm shell's top skin runs on over the open cable bay to 6 mm short of the wrist-pitch axis, with a full-round end.

Shapes (frame: x forward, y outboard, z up, mm, home pose; every part is drawn on its own link at home, like the other cover scripts):
  K1_in / K1_out  shoulder shell, link 1 (turns with the turret): ONE revolved shell about the turret axis: flat top z 232, R 40 shoulder, straight wall r 112, bottom edge
                  flared out to r 121 at z 54.2 (2.0 above the fixed tray lid's inner band; its raised outer band starts at r 123). ONE plain slot (y -46 .. 31.9, from z 88 up, R 18 bottom corners) where the upper arm
                  leaves and swings -10 .. 186 deg. Two flat inner faces close the two lobes toward the slot (round holes about the shoulder axis). Split y -7.05.
  K2_in / K2_out  upper-arm sleeve, link 2: rounded rectangle (R 12, wall 1.0) swept straight x 76 .. 215.8, ends square, the lower elbow-side corner cut by one
                  straight diagonal (the folded forearm's inboard wall comes there). Split y -7.05.
  K3_in / K3_out  forearm sleeve, link 3: rounded rectangle (R 14, wall 1.0) swept straight x 222 .. 464, ends square; the underside is one plain opening behind
                  x 359 (the forearm's dog-leg comes down there). C: top skin continues to x 503 as a round-ended bill over the cable bay. Split y 0.
  K5_L / K5_R     wrist-head sleeve, link 5: rounded rectangle (R 12, wall 0.8) x 627 .. 677, ends square. Split y 0.
  KD_elbow / KD_wrist (B only): low round caps R 40 with a soft rim on the outboard ends of the elbow axis (link 3) and the wrist-pitch axis (link 4).

Screws: only EXISTING M3 taps of the arm metal (TAPS.md T03..T14, the two inboard-cheek taps, N1, W1, W2 on the order since 12-16). The standoffs between skin
and metal are INSIDE and are NOT modelled (concept). The head's two halves clamp on each other (no tap in that bracket), as today's head does.

Build rules followed: boxes / extrusions / one revolve / fillets; every fillet and every boolean in try / except with a plain fallback and a printed line; the link
metal envelope + 1.5 is subtracted as simple boxes / cylinders (0.5 on the wrist head, where the fork web leaves no room for more).

Run (cloud, must sit in cad/v2_arm/arm_covers): CONCEPT=A python3 -u concept68.py   -> out/concept68/A/*.step + concept68.json
Never ran on this Mac (no CAD kernel): py_compile + a stub run only."""
import os, sys, json, math, time, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
CONCEPT = os.environ.get('CONCEPT', 'A').strip().upper()
if CONCEPT not in ('A', 'B', 'C'): print('CONCEPT must be A, B or C, got', CONCEPT); sys.exit(2)
OUT = os.path.join(HERE, 'out', 'concept68', CONCEPT); os.makedirs(OUT, exist_ok=True)
ARM = os.environ.get('ARM68') or os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'arm_v2b.py'))
os.environ['LIB'] = '1'; g = {'__file__': ARM, '__name__': 'arm_lib'}; t0 = time.time()
try: exec(compile(open(ARM).read(), ARM, 'exec'), g)
except SystemExit: pass
cq = g['cq']; P = g['P']; posed_one = g['posed_one']; box = g['box']; cyl = g['cyl']; prof = g['prof']
MD5 = hashlib.md5(open(ARM, 'rb').read()).hexdigest()[:8]; print('arm', MD5, round(time.time() - t0), 's', flush=True)
SMD5 = hashlib.md5(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:8]; print('script concept68.py md5', SMD5, 'CONCEPT', CONCEPT, flush=True)

# ---------------------------------------------------------------- numbers read from the arm model (fallbacks = arm_v2b.py bac90633)
def gv(k, d):
    v = g.get(k, d)
    try: return float(v)
    except Exception: return float(d)
Z2 = gv('Z2', 162.2); X3 = gv('X3', 264.0); Z3 = gv('Z3', 162.2); X4 = gv('X4', 509.0); Z4 = gv('Z4', 292.2)
WI0 = gv('wi0', -38.0); WO1 = gv('wo1', 23.9); HB = gv('HB', 44.07)            # upper-arm bar: wall outer faces, half height
FI0 = gv('fi0', -45.75); FO1 = gv('fo1', 45.65); HF = gv('HF', 44.0)           # forearm: wall outer faces, half height
WB1 = gv('wb1', 69.0)                                                           # fork outboard leg outer face
CI0 = gv('ci0', -82.55); CI1 = gv('ci1', -76.2); LP0 = gv('lp0', 26.9); CO0 = gv('co0', 33.25); CO1 = gv('co1', 39.6); ZB0 = gv('zb0', 68.57); ZB1 = gv('zb1', 74.92)
PETG = 1.27e-3                                                                  # g / mm3
NOTES = []
def note(s): NOTES.append(s); print('NOTE', s, flush=True)
def W(s): return cq.Workplane('XY').add(s)
def ok(s):
    try: return bool(s.isValid()) and float(s.Volume()) > 0.0
    except Exception: return False
def fil(s, pick, r, what):
    """fillet r on the edges pick(workplane) of s; plain edges if the kernel refuses"""
    try:
        o = pick(W(s)).fillet(r).val()
        if ok(o): return o
        raise ValueError('result not valid')
    except Exception as e:
        note('FILLET FALLBACK %s (r %g): %s -> edges left plain' % (what, r, str(e)[:80])); return s
def bop(a, b, kind, what):
    """a cut / fuse / intersect b; a unchanged if the kernel refuses"""
    try:
        o = getattr(a, kind)(b)
        if ok(o): return o
        raise ValueError('result not valid')
    except Exception as e:
        note('BOOLEAN FALLBACK %s (%s): %s -> step skipped' % (what, kind, str(e)[:80])); return a
def rbox(x0, x1, y0, y1, z0, z1, r, what):
    """rounded rectangle in y-z, swept straight along x"""
    return fil(box(x0, x1, y0, y1, z0, z1), lambda w: w.edges('|X'), r, what)
def ycyl(d, x, z, y0, y1): return cyl(d, (x, y0, z), (x, y1, z))
def halves(s, ys, what):
    lo = bop(s, box(-2000, 2000, -2000, ys, -2000, 2000), 'intersect', what + ' inboard half')
    hi = bop(s, box(-2000, 2000, ys, 2000, -2000, 2000), 'intersect', what + ' outboard half')
    return lo, hi

PARTS = {}      # name -> (solid, link, where in plain words)
SCREWS = []     # dict(part, tap, x, y, z (head seat on the skin), sg (outward sign along y, 0 = from below), link, draw)
YS = (WI0 + WO1) / 2.0     # -7.05: split plane of the shoulder shell and the upper-arm sleeve (middle of the upper arm)

# ================================================================ K1 shoulder shell (link 1): one revolve about the turret axis
RD, ZT, RT, T1 = 112.0, 232.0, 40.0, 1.0          # wall radius, flat top, shoulder radius, wall
ZF, RB, ZBOT = 84.0, 121.0, 54.2                  # flare starts here / bottom edge radius / bottom edge height (tray owner 12-17: the edge stays at 54.2 = 2.0 over the lid's inner band, top 52.2, r 94.5..123; the lid's outer band r >= 123 stands to 53.4, so the flare stops at r 121. A wider flare needs that band lowered)
RF = ((RB - RD) ** 2 + (ZF - ZBOT) ** 2) / (2.0 * (RB - RD))     # concave flare radius, tangent to the straight wall at ZF (53.8)
SLOT = (WI0 - 6.0 - 2.0, WO1 + 6.0 + 2.0, 88.0)   # y from / to (upper-arm sleeve faces -44.0 / 29.9 + 2.0), open from this z up (sleeve underside at the wall, shoulder at -10: z 91.6)
def dome(off, zlow):
    """solid of revolution: outer surface moved in by off; bottom at zlow"""
    rt, rf = RT - off, RF + off; cx, cz = RD - RT, ZT - RT; fx = RD + RF
    a1 = math.pi + math.asin(min(0.999, (ZF - zlow) / rf)); am = (math.pi + a1) / 2.0
    pe = (fx + rf * math.cos(a1), ZF + rf * math.sin(a1)); pm = (fx + rf * math.cos(am), ZF + rf * math.sin(am))
    w = (cq.Workplane('XZ').moveTo(0.0, ZT - off).lineTo(cx, ZT - off).threePointArc((cx + rt * math.cos(math.pi / 4), cz + rt * math.sin(math.pi / 4)), (RD - off, cz))
         .lineTo(RD - off, ZF).threePointArc(pm, pe).lineTo(0.0, pe[1]).close())
    return w.revolve(360.0, (0, 0, 0), (0, 1, 0)).val()
def build_shoulder():
    outer = dome(0.0, ZBOT); inner = dome(T1, ZBOT - 4.2)
    sh = bop(outer, inner, 'cut', 'shoulder shell hollow')
    slot = fil(box(-300, 300, SLOT[0], SLOT[1], SLOT[2], 400.0), lambda w: w.edges('|X'), 18.0, 'shoulder slot bottom corners')
    sh = bop(sh, slot, 'cut', 'shoulder slot')
    # two flat faces closing the lobes toward the slot; round holes about the shoulder axis (inboard: motor can r 60; outboard: cheek plate r 50 + base lip corners r 64.8)
    for ya, yb, rh, nm in ((SLOT[0] - T1, SLOT[0], 62.0, 'inboard'), (SLOT[1], SLOT[1] + T1, 68.0, 'outboard')):
        try:
            wl = box(-140, 140, ya, yb, SLOT[2], 300.0).intersect(outer).cut(ycyl(2 * rh, 0.0, Z2, ya - 1, yb + 1))
            if not ok(wl): raise ValueError('wall not valid')
            sh = bop(sh, wl, 'fuse', 'shoulder %s slot face' % nm)
        except Exception as e: note('BOOLEAN FALLBACK shoulder %s slot face: %s -> lobe left open toward the slot' % (nm, str(e)[:80]))
    # link-1 metal + 1.5, as boxes / cylinders: base plate, inboard cheek (R 66), motor can (d120, end d94), base lip, outboard cheek plate (R 50)
    for m_, nm in ((box(-67.5, 67.5, CI0 - 1.5, CO0 + 1.5, ZB0 - 1.5, ZB1 + 1.5), 'base plate'), (box(-67.5, 67.5, CI0 - 1.5, CI1 + 1.5, ZB0, Z2), 'inboard cheek'),
                   (ycyl(135.0, 0.0, Z2, CI0 - 1.5, CI1 + 1.5), 'inboard cheek round'), (ycyl(123.0, 0.0, Z2, CI1, WI0 + 1.0), 'shoulder motor can'),
                   (ycyl(97.0, 0.0, Z2, CI0 - 10.15, CI0), 'shoulder motor end'), (box(-51.5, 51.5, LP0 - 1.5, CO0 + 1.5, ZB0, 122.5), 'base lip'),
                   (box(-51.5, 51.5, CO0 - 1.5, CO1 + 1.5, ZB0 + 14.5, Z2), 'outboard cheek plate'), (ycyl(103.0, 0.0, Z2, CO0 - 1.5, CO1 + 1.5), 'outboard cheek round')):
        sh = bop(sh, m_, 'cut', 'shoulder metal ' + nm)
    # screws: inboard half on the two existing M3 taps of the inboard cheek (axis -y); outboard half on T03 + N1 in the outboard cheek plate (axis +y)
    taps = (('inboard cheek tap rear', -18.54, 105.14, -1), ('inboard cheek tap front', 18.54, 105.14, -1), ('T03', 41.0, 139.57, 1), ('N1', -41.0, 139.57, 1))
    for nm, x, z, sg in taps:
        ysk = sg * math.sqrt(RD * RD - x * x)
        sh = bop(sh, ycyl(3.4, x, z, min(ysk - 6 * sg, ysk + 6 * sg), max(ysk - 6 * sg, ysk + 6 * sg)), 'cut', 'shoulder screw hole ' + nm)
        SCREWS.append(dict(part='K1_in' if sg < 0 else 'K1_out', tap=nm, x=x, y=round(ysk, 2), z=z, sg=sg, link=1, draw=True))
    lo, hi = halves(sh, YS, 'shoulder shell')
    PARTS['K1_in'] = (lo, 1, 'shoulder shell, half toward the robot body'); PARTS['K1_out'] = (hi, 1, 'shoulder shell, outer half')

# ================================================================ K2 upper-arm sleeve (link 2)
U = dict(x0=76.0, x1=215.8, y0=WI0 - 6.0, y1=WO1 + 6.0, z0=Z2 - HB - 6.0, z1=Z2 + HB + 6.0, r=12.0, t=1.0)    # y -44.0 .. 29.9, z 112.13 .. 212.27 (6.0 all round: the inside edge round passes the metal box corner + 1.5 at 0.4)
def build_upperarm():
    o = rbox(U['x0'], U['x1'], U['y0'], U['y1'], U['z0'], U['z1'], U['r'], 'upper-arm sleeve outside')
    i = rbox(U['x0'] - 1, U['x1'] + 1, U['y0'] + U['t'], U['y1'] - U['t'], U['z0'] + U['t'], U['z1'] - U['t'], U['r'] - U['t'], 'upper-arm sleeve inside')
    s = bop(o, i, 'cut', 'upper-arm sleeve hollow')
    # ONE straight diagonal cut of the lower elbow-side corner: at full fold (-181.5) the forearm's inboard wall edge runs from (222, 175.3) to (191.8, 78.1); cut 3 behind it
    xc = lambda z: 218.86 - 0.3107 * (175.3 - z)
    s = bop(s, prof('XZ', [(xc(167.7), 167.7), (xc(100.0), 100.0), (240.0, 100.0), (240.0, 167.7)], -80.0, 80.0), 'cut', 'upper-arm sleeve diagonal end cut')
    s = bop(s, box(-60.0, X3 + 10.0, WI0 - 1.5, WO1 + 1.5, Z2 - HB - 1.5, Z2 + HB + 1.5), 'cut', 'upper-arm metal box')
    for nm, x, z, sg in (('T04', 166.9, 137.1, 1), ('T07', 211.93, 170.13, -1)):
        ysk = U['y1'] if sg > 0 else U['y0']
        s = bop(s, ycyl(3.4, x, z, min(ysk - 3 * sg, ysk + 3 * sg), max(ysk - 3 * sg, ysk + 3 * sg)), 'cut', 'upper-arm screw hole ' + nm)
        SCREWS.append(dict(part='K2_out' if sg > 0 else 'K2_in', tap=nm, x=x, y=ysk, z=z, sg=sg, link=2, draw=True))
    lo, hi = halves(s, YS, 'upper-arm sleeve')
    PARTS['K2_in'] = (lo, 2, 'upper-arm sleeve, half toward the robot body'); PARTS['K2_out'] = (hi, 2, 'upper-arm sleeve, outer half')

# ================================================================ K3 forearm sleeve (link 3); C: + bill over the cable bay
F = dict(x0=222.0, x1=464.0, y=53.0, z0=242.5, z1=342.0, r=14.0, t=1.0, xopen=359.0, zopen=250.0, xbill=X4 - 6.0, zbill=337.9)
def build_forearm(long_):
    xe = F['xbill'] if long_ else F['x1']
    o = rbox(F['x0'], xe, -F['y'], F['y'], F['z0'], F['z1'], F['r'], 'forearm sleeve outside')
    i = rbox(F['x0'] - 1, xe + 1, -F['y'] + F['t'], F['y'] - F['t'], F['z0'] + F['t'], F['z1'] - F['t'], F['r'] - F['t'], 'forearm sleeve inside')
    if long_:
        # past x 464 only the top skin goes on (the fork web sweeps the sides and the underside there); full-round end in plan, 6 short of the wrist-pitch axis
        o = bop(o, box(F['x1'], xe + 50, -200, 200, 0.0, F['zbill']), 'cut', 'forearm bill: nothing below the top skin')
        rc = F['y']; xc_ = xe - rc
        o = bop(o, box(100.0, F['x1'], -200, 200, 0, 500).fuse(cyl(2 * rc, (xc_, 0, 0), (xc_, 0, 500))), 'intersect', 'forearm bill round end')
        i = bop(i, box(100.0, F['x1'], -200, 200, 0, 500).fuse(cyl(2 * (rc - F['t']), (xc_, 0, 0), (xc_, 0, 500))), 'intersect', 'forearm bill round end, inside')
        try: bs = cq.selectors.BoxSelector((F['x1'] + 8, -F['y'], F['z1'] - 0.6), (xe + 1, F['y'], F['z1'] + 0.5))
        except Exception as e: bs = None; note('FILLET FALLBACK forearm bill rim: no box selector (%s)' % str(e)[:60])
        if bs is not None: o = fil(o, lambda w: w.edges(bs), 2.5, 'forearm bill rim')
    s = bop(o, i, 'cut', 'forearm sleeve hollow')
    s = bop(s, box(0.0, F['xopen'], -200, 200, 0.0, F['zopen']), 'cut', 'forearm underside opening behind x %g' % F['xopen'])     # ONE plain opening: the dog-leg comes down here
    for m_, nm in ((box(X3 - HF - 1.5, X4 + HF + 2.0, FI0 - 1.5, FO1 + 1.5, Z4 - HF - 1.5, Z4 + HF + 1.5), 'body'),
                   (box(X3 - HF - 1.5, X3 + 102.0, FI0 - 1.5, FI0 + 6.25, 100.0, Z4 - HF), 'inboard dog-leg wall'), (box(X3 - HF - 1.5, X3 + 102.0, FO1 - 6.25, FO1 + 1.5, 100.0, Z4 - HF), 'outboard dog-leg wall')):
        s = bop(s, m_, 'cut', 'forearm metal ' + nm)
    for nm, x, z, sg in (('T09', 227.0, 317.2, 1), ('T12', 236.0, 329.2, -1), ('T13', 338.0, 287.2, -1), ('T14', 440.0, 319.5, -1)):
        zc = F['z1'] - F['r']; dy = math.sqrt(max(0.0, F['r'] ** 2 - max(0.0, z - zc) ** 2)); ysk = sg * (F['y'] - F['r'] + dy)      # T12 sits 1.7 into the edge round
        s = bop(s, ycyl(3.4, x, z, min(ysk - 3 * sg, ysk + 3 * sg), max(ysk - 3 * sg, ysk + 3 * sg)), 'cut', 'forearm screw hole ' + nm)
        SCREWS.append(dict(part='K3_out' if sg > 0 else 'K3_in', tap=nm, x=x, y=round(ysk, 2), z=z, sg=sg, link=3, draw=True))
    lo, hi = halves(s, 0.0, 'forearm sleeve')
    wh = 'forearm shell with the top running on over the cable bay' if long_ else 'forearm sleeve'
    PARTS['K3_in'] = (lo, 3, wh + ', half toward the robot body'); PARTS['K3_out'] = (hi, 3, wh + ', outer half')

# ================================================================ K5 wrist-head sleeve (link 5)
H = dict(x0=627.0, x1=677.0, y=31.5, z0=244.0, z1=323.5, r=12.0, t=0.8)     # width set by the fork web: the head's side passes 2.15 in front of it at yaw +-90
def build_head():
    o = rbox(H['x0'], H['x1'], -H['y'], H['y'], H['z0'], H['z1'], H['r'], 'wrist-head sleeve outside')
    i = rbox(H['x0'] - 1, H['x1'] + 1, -H['y'] + H['t'], H['y'] - H['t'], H['z0'] + H['t'], H['z1'] - H['t'], H['r'] - H['t'], 'wrist-head sleeve inside')
    s = bop(o, i, 'cut', 'wrist-head sleeve hollow')
    zj6 = Z4 - gv('TSH5', 0.762)                                            # roll axis height (the link sits one shim lower than the arm plane)
    s = bop(s, box(H['x0'] - 2, H['x1'] + 2, -30.5, 30.5, 254.2, zj6), 'cut', 'wrist-head metal box (+0.5 only)')
    s = bop(s, cyl(61.0, (H['x0'] - 2, 0.0, zj6), (H['x1'] + 2, 0.0, zj6)), 'cut', 'wrist-head metal round (+0.5 only)')
    lo, hi = halves(s, 0.0, 'wrist-head sleeve')
    PARTS['K5_R'] = (lo, 5, 'wrist-head sleeve, half toward the robot body'); PARTS['K5_L'] = (hi, 5, 'wrist-head sleeve, outer half')
    for x in (640.0, 664.0):
        SCREWS.append(dict(part='K5_L + K5_R', tap='none: the two halves clamp on each other from below (screw + nut), as today', x=x, y=0.0, z=H['z0'], sg=0, link=5, draw=False))

# ================================================================ KD round caps (B): one radius, soft rim, on the outboard ends of the elbow and wrist-pitch axes
RDISC = 40.0
def disc(xa, za, y0, y1, rim, rpocket, ypocket, what):
    c = ycyl(2 * RDISC, xa, za, y0, y1)
    c = fil(c, lambda w: w.faces('>Y').edges(), rim, what + ' rim')
    return bop(c, ycyl(2 * rpocket, xa, za, y0 - 1.0, ypocket), 'cut', what + ' pocket over the screw heads')
def build_discs():
    e = disc(X3, Z3, FO1 + 0.1, 52.0, 5.0, 20.0, 50.95, 'elbow cap')
    e = bop(e, ycyl(3.4, 296.0, 149.2, 40.0, 60.0), 'cut', 'elbow cap screw hole T10')
    PARTS['KD_elbow'] = (e, 3, 'round cap on the outer end of the elbow axis'); SCREWS.append(dict(part='KD_elbow', tap='T10', x=296.0, y=52.0, z=149.2, sg=1, link=3, draw=True))
    w_ = disc(X4, Z4, WB1 + 0.1, 72.8, 3.0, 18.0, 72.0, 'wrist cap')
    for nm, x, z in (('W1', X4 + 22.0, Z4 + 18.8), ('W2', X4 + 22.0, Z4 - 23.2)):
        w_ = bop(w_, ycyl(3.4, x, z, 60.0, 80.0), 'cut', 'wrist cap screw hole ' + nm)
        SCREWS.append(dict(part='KD_wrist', tap=nm, x=x, y=72.8, z=z, sg=1, link=4, draw=True))
    PARTS['KD_wrist'] = (w_, 4, 'round cap on the outer end of the wrist-pitch axis')

def step(name, fn):
    t1 = time.time()
    try: fn(); print('BUILD ok', name, round(time.time() - t1, 1), 's', flush=True)
    except Exception:
        import traceback; traceback.print_exc(); print('BUILD FAILED', name, '(the other parts are still built)', flush=True); NOTES.append('BUILD FAILED ' + name)
step('shoulder shell', build_shoulder)
step('upper-arm sleeve', build_upperarm)
step('forearm ' + ('long shell' if CONCEPT == 'C' else 'sleeve'), lambda: build_forearm(CONCEPT == 'C'))
step('wrist-head sleeve', build_head)
if CONCEPT == 'B': step('round caps', build_discs)

# ---------------------------------------------------------------- export + numbers
RES = dict(concept=CONCEPT, arm=MD5, script=SMD5, parts=[], screws=SCREWS, notes=NOTES)
tot = 0.0
for nm, (s_, li, where) in PARTS.items():
    row = dict(name=nm, link=li, where=where)
    try:
        v = float(s_.Volume()); bb = s_.BoundingBox(); ns = len(s_.Solids())
        row.update(volume_mm3=round(v, 1), mass_g=round(v * PETG, 1), solids=ns, valid=bool(s_.isValid()),
                   box=[round(float(v_), 1) for v_ in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)])
        cq.exporters.export(W(s_), os.path.join(OUT, nm + '.step')); tot += v * PETG
        print('PART %-9s link %d  %6.1f g  solids %d valid %s  box %s  | %s' % (nm, li, v * PETG, ns, row['valid'], row['box'], where), flush=True)
    except Exception as e:
        row['error'] = str(e)[:200]; print('PART %s EXPORT FAILED: %s' % (nm, str(e)[:200]), flush=True)
    RES['parts'].append(row)
TODAY = dict(parts=14, screws=28, nuts=3, washers=10)     # COVER_BOM.md section 0: 25 screws + 3 nuts + 8 washers per arm, + strap-with-shield (2 screws, 2 washers) + wrist-top lid (1 screw)
nscr = len(SCREWS); ntap = len([s for s in SCREWS if s['sg'] != 0])
RES.update(part_count=len(PARTS), screw_count=nscr, screws_in_existing_taps=ntap, screws_clamping_two_halves=nscr - ntap, mass_g=round(tot, 1), today=TODAY)
print('CONCEPT %s: %d printed parts (today %d), %d screws (today %d): %d into existing taps of the arm metal, %d + nuts clamping the two head halves; no washers, no new taps'
      % (CONCEPT, len(PARTS), TODAY['parts'], nscr, TODAY['screws'], ntap, nscr - ntap), flush=True)
print('CONCEPT %s: taps used: %s' % (CONCEPT, ', '.join(s['tap'] for s in SCREWS if s['sg'] != 0)), flush=True)
print('CONCEPT %s: mass %.0f g PETG at 1.27 g/cc (skins only: the standoffs to the taps are inside and not modelled)' % (CONCEPT, tot), flush=True)
BARE = dict(
    A='BARE against today: MORE. Elbow: the whole dog-leg below the forearm body, both ends of the elbow axis and about 50 mm of upper arm in front of the sleeve '
      '(today: band, forearm cheeks and a boss over the axis end). Wrist: the fork, both ends of the pitch axis, the open cable bay on top of the forearm end (45 mm), the fork top, '
      'the yaw motor and the plate under it (today: two fork-leg covers with a strap over the top, a lid on the bay, a bowl under the yaw motor). Shoulder: LESS bare than today '
      '(one shell over hub, cheeks and base; bare only inside the slot the upper arm swings in).',
    B='BARE against today: as A, but the outer end of the elbow axis and the outer end of the wrist-pitch axis are closed by round caps (the body-side ends stay bare: '
      'no existing tap within one cap radius there).',
    C='BARE against today: as A, but the cable bay on top of the forearm end is under the same top skin (to 6 mm short of the pitch axis). The fork top itself, the fork legs and '
      'the yaw motor stay bare: a shell fixed to the forearm cannot follow the fork. NOTE: this top skin limits wrist pitch-up to about +70 deg (range is +85; park uses +85).')
print('CONCEPT %s: %s' % (CONCEPT, BARE[CONCEPT]), flush=True); RES['bare_vs_today'] = BARE[CONCEPT]
print('CONCEPT %s: fallbacks / notes: %d' % (CONCEPT, len(NOTES)), flush=True)
for n_ in NOTES: print('   ', n_, flush=True)
json.dump(RES, open(os.path.join(OUT, 'concept68.json'), 'w'), indent=1, default=str)
nok = len([r for r in RES['parts'] if 'error' not in r])
print('CONCEPT68 %s done: %d of %d parts exported to %s, %d s' % (CONCEPT, nok, len(PARTS), OUT, round(time.time() - t0)), flush=True)
sys.exit(0 if nok == len(PARTS) and nok > 0 and not any(n_.startswith('BUILD FAILED') for n_ in NOTES) else 3)
