"""2026-12-06 printed standoff spacers (enc_params.SPACER): one PETG spacer per base stud site, M8 set screw threadlocked in the plate tap,
DIN 985 M8 lock nut slid into a side slot at each end. Geometry in the robot frame (spacer bottom on the plate top PT, top at the cover seat).
spacer(x, y, zt, ang)   printed part (slots open towards +x rotated by ang deg about z)
envelope(x, y, zt, d)   d22 cylinder PT .. zt (the final angle is set by the thread, so this is the clearance body)
nuts(x, y, zt, ang)     the 2 lock nuts as installed (top nut pulled up to the cap, bottom nut on the slot floor)
setscrew(x, y)          M8 x 25 set screw, bottom flush with the plate underside
old_stud(x, y, zt)      the replaced M8 rod + M8 x 30 coupling nut (for the before / after check)"""
import math, json, os, cadquery as cq
import enc_params as EP
S = EP.SPACER; PT, PB = EP.PT, EP.PB

def _cyl(z0, z1, d, x=0.0, y=0.0): return cq.Workplane('XY', origin=(x, y, z0)).circle(d / 2).extrude(z1 - z0)
def _hex(z0, z1, af): return cq.Workplane('XY', origin=(0, 0, z0)).polygon(6, af / math.cos(math.pi / 6)).extrude(z1 - z0)   # corners on +-x
def _box(x0, x1, y0, y1, z0, z1): return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))

def length(zt): return zt - PT

def neck_d(x, y):
    return S['neck_tight'] if any(abs(x - a) < 0.1 and abs(y - b) < 0.1 for a, b in S.get('tight', ())) else S['neck']

def _sq(z0, z1, a=None, x=0.0, y=0.0):
    a = S['square'] if a is None else a
    return cq.Workplane('XY', origin=(x, y, z0)).rect(a, a).extrude(z1 - z0).edges('|Z').fillet(S.get('sq_r', 1.5))

def spacer_local_sq(L):
    """REV C (2026-12-07, user: "square columns with slots at the bottom for nuts"): 18 x 18 square column (R1.5 edges), d17 x 5.5 round foot spigot
    (passes the d18 holes of the electrical plates), d8.5 bores 25 deep from the bottom / 20 from the top, bottom nut slot and top drop pocket as rev B2,
    both open towards +x (hex corners on +-x, flats on the +-y walls: side walls 2.35, back wall 1.32)."""
    hw = S['slot_w'] / 2; big = S['square']; ft = S['foot']
    if S.get('c3'): b = _sq(ft['h'], L)                                              # C3: full-height square column
    # C2: square nut blocks at the ends only, round neck between (a full-height square hits wire routes at 7 sites)
    else: b = _sq(ft['h'], S['block_bot']).union(_sq(L - S['block'], L)).union(_cyl(S['block_bot'] - 0.01, L - S['block'] + 0.01, S['neck']))
    b = b.union(_cyl(0, ft['h'] + 0.01, ft['d']))
    b = b.cut(_cyl(-1, S['bore_bot'], S['bore'])).cut(_cyl(L - S['bore_depth'], L + 1, S['bore']))
    z0 = S['floor']; z1 = z0 + S['slot_h']
    b = b.cut(_hex(z0, z1, S['slot_w'])).cut(_box(0, big, -hw, hw, z0, z1))
    zc = L - S['cap']; zp = zc - S['slot_h'] - S['drop']; zch = zc - S['slot_h']
    b = b.cut(_hex(zp, zc, S['slot_w'])).cut(_box(0, big, -hw, hw, zch, zc))
    return b

def spacer_local(L, neck=None):
    """spacer with its axis on z, bottom at z 0; slots open through the round side towards +x, wrench flats at +-y (rev B)."""
    hf = S['af'] / 2; hw = S['slot_w'] / 2; big = S['d']; bl = S['block']; neck = S['neck'] if neck is None else neck
    blk = lambda z0, z1: _cyl(z0, z1, S['d']).intersect(_box(-big, big, -hf, hf, z0 - 1, z1 + 1))
    bb_ = S.get('block_bot', bl); ft = S.get('foot')
    b = blk(ft['h'] if ft else 0, bb_).union(blk(L - bl, L)).union(_cyl(bb_ - 0.01, L - bl + 0.01, neck))
    if ft: b = b.union(_cyl(0, ft['h'] + 0.01, ft['d']))                            # rev B2 foot through the d18 holes of the electrical plates
    b = b.cut(_cyl(-1, S.get('bore_bot', S['bore_depth']), S['bore'])).cut(_cyl(L - S['bore_depth'], L + 1, S['bore']))
    z0 = S['floor']; z1 = z0 + S['slot_h']                                          # bottom slot: plain (the nut is on the screw before anything moves)
    b = b.cut(_hex(z0, z1, S['slot_w'])).cut(_box(0, big, -hw, hw, z0, z1))
    zc = L - S['cap']; zp = zc - S['slot_h'] - S['drop']; zch = zc - S['slot_h']     # top slot: pocket 1.0 deeper than its entry channel
    b = b.cut(_hex(zp, zc, S['slot_w'])).cut(_box(0, big, -hw, hw, zch, zc))
    return b

def _place(w, x, y, ang, z=PT):
    return w.rotate((0, 0, 0), (0, 0, 1), ang).translate((x, y, z))

_C3 = None
def c3_site(x, y):
    """rev C3 per-site data from spacer_c3.py (angle, relief boxes), or {}."""
    global _C3
    if not S.get('c3'): return {}
    if _C3 is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'ledge', 'spacer_c3.json')
        _C3 = json.load(open(p))['sites'] if os.path.exists(p) else {}
    return _C3.get('%.0f,%.0f' % (x, y), {})

def site_ang(x, y):
    if S.get('c3'): return c3_site(x, y).get('ang', 0.0)
    return next((a for (sx, sy), a in S.get('ang', {}).items() if abs(sx - x) < 0.1 and abs(sy - y) < 0.1), 0.0) if S.get('rev') == 'C' else 0.0

def half_extent(ang):
    """x / y half-extent of the rotated rounded square."""
    a = math.radians(ang); h = S['square'] / 2; r = S.get('sq_r', 1.5)
    return (h - r) * (abs(math.cos(a)) + abs(math.sin(a))) + r

def _relief(w, x, y):
    """cut the site's wire reliefs, minus the protected core (nut zones r 11.68 = hex corner 7.68 + 4; elsewhere d13 round the d8.5 bore)."""
    d = c3_site(x, y)
    for bx in d.get('reliefs', []):
        r = _box(*bx)
        for z0, z1, rad in d.get('core', []): r = r.cut(_cyl(z0, z1, 2 * rad, x, y))
        w = w.cut(r)
    for bx in d.get('hard_reliefs', []):                                  # fixed plates / posts / screw heads: cut fully (nut wall reported in spacer_c3.json)
        r = _box(*bx).cut(_cyl(bx[4] - 1, bx[5] + 1, 8.5 + 2 * 1.0, x, y))   # never into the d8.5 bore + 1 mm
        w = w.cut(r)
    for cx, cz, rad, y0, y1 in d.get('cyl_reliefs', []):                    # tool-access cylinders along +y (2026-12-07: CSB J45 lug socket at (-145, 278))
        w = w.cut(cq.Workplane(obj=cq.Solid.makeCylinder(rad, y1 - y0, cq.Vector(cx, y0, cz), cq.Vector(0, 1, 0))))
    return w

def spacer(x, y, zt, ang=None):
    ang = site_ang(x, y) if ang is None else ang
    if S.get('rev') == 'C': return _relief(_place(spacer_local_sq(length(zt)), x, y, ang), x, y)
    return _place(spacer_local(length(zt), neck_d(x, y)), x, y, ang)
def envelope(x, y, zt, d=None, z0=None, z1=None):
    """the swept body (any angle): d19 blocks + neck cylinder, clipped to z0 .. z1. d given: plain cylinder."""
    z0 = PT if z0 is None else z0; z1 = zt if z1 is None else z1
    if d is not None: return _cyl(z0, z1, d, x, y)
    if S.get('rev') == 'C':                                                       # rev C: square, faces on the robot axes (backed off to square)
        ft = S['foot']
        if S.get('c3'):
            e = _relief(_place(_sq(ft['h'], zt - PT).union(_cyl(0, ft['h'] + 0.01, ft['d'])), x, y, site_ang(x, y)), x, y)
            return e.intersect(_cyl(z0, z1, 80, x, y))
        e = _sq(ft['h'], S['block_bot']).union(_sq(zt - PT - S['block'], zt - PT)).union(_cyl(S['block_bot'] - 0.01, zt - PT - S['block'] + 0.01, S['neck']))
        e = _place(e.union(_cyl(0, ft['h'] + 0.01, ft['d'])), x, y, site_ang(x, y))
        return e.intersect(_cyl(z0, z1, 80, x, y))
    bl = S['block']; bb_ = S.get('block_bot', bl); ft = S.get('foot') or dict(d=S['d'], h=0.0)
    e = _cyl(PT + ft['h'], PT + bb_, S['d'], x, y).union(_cyl(zt - bl, zt, S['d'], x, y)).union(_cyl(PT + bb_ - 0.01, zt - bl + 0.01, neck_d(x, y), x, y))
    if ft['h'] > 0: e = e.union(_cyl(PT, PT + ft['h'] + 0.01, ft['d'], x, y))
    return e.intersect(_cyl(z0, z1, 60, x, y))

def nuts(x, y, zt, ang=None):
    ang = site_ang(x, y) if ang is None else ang
    L = length(zt); af = S['nut_af']; h = S['nut_h']
    n = _hex(S['floor'], S['floor'] + h, af).union(_hex(L - S['cap'] - h, L - S['cap'], af)).cut(_cyl(-1, L + 1, 6.8))
    return _place(n, x, y, ang)

def setscrew(x, y):
    L = S['setscrew']['L']; return _cyl(PB, PB + L, 8.0, x, y)

def old_stud(x, y, zt, below=18.0):
    return _cyl(PB + 1.0, zt - below, 8.0, x, y).union(_cyl(zt - 30, zt, 14.4, x, y))

def summary(sites):
    """sites: [(x, y, zt)] -> rows with length / print size / mass estimate (PETG, 3 walls + 25 % infill as EP.RHO)."""
    rows = []
    for x, y, zt in sites:
        L = length(zt)
        v = (spacer_local_sq(L) if S.get('rev') == 'C' else spacer_local(L, neck_d(x, y))).val().Volume(); rows.append(dict(xy=(x, y), neck=neck_d(x, y), top=round(zt, 2), L=round(L, 2), vol_cm3=round(v / 1000, 1), mass_g=round(v / 1000 * EP.RHO['PETG'], 0)))
    return rows
