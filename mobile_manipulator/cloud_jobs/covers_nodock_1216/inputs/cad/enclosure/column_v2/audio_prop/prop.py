"""Audio proposal for the column_v2 crown (2026-12-04, audio agent). PROPOSAL ONLY: col.py and the released crown files are not touched.
Robot frame, mm (+X forward, +Y left, +Z up). Reads ref/*.brep (written by tools/ref_extract.py from col.py and the frozen lift 5.3d STEP)
and vendor/xvf3800_usb_reduced.brep (Seeed STEP, solids >= 2 mm).

Parts placed:
  MIC  : Seeed reSpeaker XVF3800 USB 4-Mic Array (SKU 101991441, dia 100 board), flat under the crown roof, centred under the handle,
         port side up, 4 x dia 1.5 roof ports at (+-33, +-33). Held by ONE printed tray (C-ring) with 4 x M3x16 up into roof bosses.
  SPK  : Visaton FRWS 5 4 ohm (art. 2209, 50 x 50 frame) behind a slot field in the -Y side wall, in ONE printed sealed cup,
         4 x M3x16 into wall bosses. The driver is clamped between the cup ledge and a foam gasket on the wall (no screws through it).
"""
import os, math
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, 'ref'); VEN = os.path.join(HERE, 'vendor')

# ------------------------------------------------------------------ crown numbers (from col.py section 1, read 2026-12-04)
CX0, CX1, CHY, CZ0, CZ1, T_CROWN = -118.0, 124.0, 152.0, 1252.0, 1360.0, 2.5
ROOF_IN = CZ1 - T_CROWN            # 1357.5 roof underside
WALL_IN = -(CHY - T_CROWN)         # -149.5 inner face of the -Y side wall
ANT1 = dict(x=(65.7, 101.2), y=(149.5, 150.0), z=(1319.7, 1329.3))     # FPC antenna pockets (col.WIFI)
ANT2 = dict(x=(121.5, 122.0), y=(61.7, 97.2), z=(1319.7, 1329.3))
BUTTON = dict(y=-55.0, z=1310.0, x0=CX0 + T_CROWN, body=60.0, bend=25.0, r=14.0, grow=2.0)   # possible soft-power pushbutton (main, 2026-12-04)

# ------------------------------------------------------------------ fastener: ONE type, already used in the crown (C2s ring ties)
SCR = dict(d=3.0, L=16.0, head_d=5.7, head_h=1.65, pilot=2.8, clear=3.4)   # M3x16 ISO 7380-1 button head, self-threading into PETG

# ------------------------------------------------------------------ speaker (Visaton FRWS 5, drawing frws5_tz.GIF 18.04.2012)
SPK = dict(x=0.0, z=1310.0, frame=50.0, flange_t=4.0, basket_d=45.0, basket_l=8.0, magnet_d=39.0, depth=25.5, hole_pitch=44.0, hole_d=3.5,
           gasket=(2.0, 1.5), gasket_id=46.0)                      # front foam gasket 2.0 -> 1.5 compressed
CUP = dict(hx=40.0, z=(1282.0, 1338.0), lip_gap=2.0, pocket=50.6, ledge=2.5, bore=46.5, wall=2.5, back_y=-114.5,
           ear_x=46.0, ear_dz=15.0, ear_t=4.0, ear_w=12.0, boss_l=12.0, boss_w=8.0)
GRILLE = dict(n=8, w=2.5, h=40.0, pitch=6.0, blind=1.0)           # look A: vertical slot field; +Y mirror is a blind 1 mm dummy
PERF = dict(d=1.5, pitch=2.6, r=22.5, blind=1.0)                   # look B: micro-perforated disc

# ------------------------------------------------------------------ mic board (Seeed XVF3800 USB array; numbers from the vendor STEP probe)
MIC = dict(cx=0.0, cy=0.0, gap=1.8, pcb_t=1.11, r=50.0, ports=((33.0, 33.0), (33.0, -33.0), (-33.0, 33.0), (-33.0, -33.0)),
           port_d=1.5, recess=(6.6, 0.5), gasket=(6.0, 3.0, 3.0))  # gasket ring OD / ID / free thickness (3.0 -> 2.3 in the 0.5 recess)
Z_COMP = ROOF_IN - MIC['gap'] - MIC['pcb_t']        # PCB component face (local z 0)   1354.59
Z_PORT = ROOF_IN - MIC['gap']                       # PCB port face                    1355.70
TRAY = dict(r_in=50.6, r_out=56.5, t=4.0, rim_r=52.6, rim_top=-0.2, pad_r=46.0, pad_t=3.0,
            pads=((12, 26), (60, 72), (117, 123), (151, 167), (212, 216), (302, 306), (331, 348)),    # LOCAL board azimuths free of parts (probe)
            open=(255, 300), buttons=((-9, 9), (171, 189)), btn_r=52.8,
            lug_ang=(65.0, -65.0, 130.0, -130.0), lug_r=63.0, lug_d=9.0, lug_z=(1342.0, 1349.0), leg_r=(53.5, 57.5), leg_w=9.0)
BOSS = dict(d=9.0, z0=1349.0)                       # roof bosses (part of the crown), pilot 2.8 x 9.0 deep from the tip (2.0 mm roof skin left)
USB = dict(x=(-81.0, -53.0), hy=6.2, z=(Z_COMP - 1.27 - 3.3, Z_COMP - 1.27 + 3.3))   # straight USB-C plug envelope, pointing rearward (-x)

def box(x, y, z): return cq.Workplane('XY').box(x[1] - x[0], y[1] - y[0], z[1] - z[0]).translate(((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2))
def cyl_z(x, y, r, z0, z1): return cq.Workplane('XY').workplane(offset=z0).center(x, y).circle(r).extrude(z1 - z0)
def cyl_y(x, z, r, y0, y1): return cq.Workplane('XZ', origin=(0, y0, 0)).center(x, z).circle(r).extrude(-(y1 - y0))   # XZ normal is -y
def cyl_x(y, z, r, x0, x1): return cq.Workplane('YZ', origin=(x0, 0, 0)).center(y, z).circle(r).extrude(x1 - x0)
def load(name): return cq.Workplane('XY').add(cq.Shape.importBrep(os.path.join(REF, name + '.brep')))
def wedge(a0, a1, z0, z1, cx=0.0, cy=0.0, R=200.0):
    """sector between CROWN angles a0..a1 (deg, < 180 span)."""
    n = max(2, int((a1 - a0) / 10) + 2); pts = [(cx, cy)] + [(cx + R * math.cos(math.radians(a0 + (a1 - a0) * k / (n - 1))), cy + R * math.sin(math.radians(a0 + (a1 - a0) * k / (n - 1)))) for k in range(n)]
    return cq.Workplane('XY').workplane(offset=z0).polyline(pts).close().extrude(z1 - z0)
def ann(r0, r1, z0, z1, cx=0.0, cy=0.0): return cyl_z(cx, cy, r1, z0, z1).cut(cyl_z(cx, cy, r0, z0 - 1, z1 + 1))
LOC2CROWN = -90.0                                   # board local azimuth -> crown azimuth (USB-C, local 270, points to crown 180 = rearward)

# ------------------------------------------------------------------ crown changes
def slot_field(sign, depth):
    """vertical slots in a side wall; sign -1 = -Y (live, through), +1 = +Y (dummy)."""
    g = GRILLE; w = None; y_out = sign * CHY
    for k in range(g['n']):
        x = SPK['x'] + (k - (g['n'] - 1) / 2) * g['pitch']
        s = cq.Workplane('XZ', origin=(0, 0, 0)).center(x, SPK['z']).slot2D(g['h'], g['w'], 90).extrude(depth + 2.0, both=False)   # spans y 0 .. -(depth + 2)
        s = s.translate((0, y_out + depth, 0)) if sign < 0 else s.translate((0, y_out + 2.0, 0))       # -Y: from 2 outside the skin to `depth` inside it; +Y: 2 outside .. depth inside
        w = s if w is None else w.union(s)
    return w
def perf_field(sign, depth):
    p = PERF; pts = []
    for j in range(-12, 13):
        zz = j * p['pitch'] * math.sqrt(3) / 2
        for i in range(-12, 13):
            xx = i * p['pitch'] + (p['pitch'] / 2 if j % 2 else 0.0)
            if xx * xx + zz * zz <= p['r'] ** 2: pts.append((SPK['x'] + xx, SPK['z'] + zz))
    y_out = sign * CHY
    w = cq.Workplane('XZ', origin=(0, 0, 0)).pushPoints(pts).circle(p['d'] / 2).extrude(depth + 2.0)
    return w.translate((0, y_out + (depth if sign < 0 else 2.0), 0)), len(pts)        # XZ extrudes toward -y
def wall_boss_pts(): return [(sx * CUP['ear_x'], SPK['z'] + sz * CUP['ear_dz']) for sx in (-1, 1) for sz in (-1, 1)]
def wall_bosses():
    """4 printed bosses on the -Y wall inner face, 45 deg underside (the crown prints upright), tip at WALL_IN + boss_l."""
    c = CUP; w = None; y0 = WALL_IN - 0.5; y1 = WALL_IN + c['boss_l']; h = c['boss_w'] / 2
    for x, z in wall_boss_pts():
        pts = [(y0, z + h), (y1, z + h), (y1, z - h), (y0, z - h - (y1 - y0))]
        b = cq.Workplane('YZ', origin=(x - h, 0, 0)).polyline(pts).close().extrude(2 * h)
        w = b if w is None else w.union(b)
    return w
def wall_pilots():
    c = CUP; w = None
    for x, z in wall_boss_pts():
        p = cyl_y(x, z, SCR['pilot'] / 2, WALL_IN, WALL_IN + c['boss_l'] + 1.0)     # pilot stops at the wall inner face: full 2.5 skin outside
        w = p if w is None else w.union(p)
    return w
def lug_pts():
    t = TRAY; return [(MIC['cx'] + t['lug_r'] * math.cos(math.radians(a)), MIC['cy'] + t['lug_r'] * math.sin(math.radians(a))) for a in t['lug_ang']]
def roof_bosses():
    w = None
    for x, y in lug_pts():
        b = cyl_z(x, y, BOSS['d'] / 2, BOSS['z0'], ROOF_IN + 0.5); w = b if w is None else w.union(b)
    return w
def roof_cuts():
    w = None
    for x, y in lug_pts():
        p = cyl_z(x, y, SCR['pilot'] / 2, BOSS['z0'] - 1.0, BOSS['z0'] + 9.0); w = p if w is None else w.union(p)
    for px, py in MIC['ports']:
        x, y = MIC['cx'] + px, MIC['cy'] + py
        w = w.union(cyl_z(x, y, MIC['port_d'] / 2, ROOF_IN - 1.0, CZ1 + 1.0)).union(cyl_z(x, y, MIC['recess'][0] / 2, ROOF_IN - 0.01, ROOF_IN + MIC['recess'][1]))
    return w
def crown_mod(look='A', base=None):
    c = base if base is not None else load('col_crown')
    c = c.union(wall_bosses()).union(roof_bosses()).cut(wall_pilots()).cut(roof_cuts())
    n = None
    if look == 'A':
        c = c.cut(slot_field(-1, T_CROWN + 0.5)).cut(slot_field(+1, GRILLE['blind']))
    else:
        live, n = perf_field(-1, T_CROWN + 0.5); dum, _ = perf_field(+1, PERF['blind'])
        c = c.cut(live).cut(dum)
    return c, n

# ------------------------------------------------------------------ speaker parts
Y_GF = WALL_IN + SPK['gasket'][1]                    # driver flange front face  -148.0
Y_FB = Y_GF + SPK['flange_t']                        # flange back face          -144.0
def spk_gasket():
    f = SPK['frame'] / 2
    return box((SPK['x'] - f, SPK['x'] + f), (WALL_IN, Y_GF), (SPK['z'] - f, SPK['z'] + f)).cut(cyl_y(SPK['x'], SPK['z'], SPK['gasket_id'] / 2, WALL_IN - 1, Y_GF + 1))
def driver():
    """FRWS 5 from the Visaton drawing (no vendor STEP exists): 50 x 50 x 4 frame, dia 45 basket, dia 39 magnet, 25.5 deep."""
    f = SPK['frame'] / 2; s = SPK
    fr = box((s['x'] - f, s['x'] + f), (Y_GF, Y_FB), (s['z'] - f, s['z'] + f)).edges('|Y').fillet(3.0)
    fr = fr.cut(cyl_y(s['x'], s['z'], 20.0, Y_GF - 1, Y_GF + 2.5))                                  # cone recess (visual)
    for sx in (-1, 1):
        for sz in (-1, 1): fr = fr.cut(cyl_y(s['x'] + sx * s['hole_pitch'] / 2, s['z'] + sz * s['hole_pitch'] / 2, s['hole_d'] / 2, Y_GF - 1, Y_FB + 1))
    bk = cyl_y(s['x'], s['z'], s['basket_d'] / 2, Y_FB, Y_FB + s['basket_l'])
    mg = cyl_y(s['x'], s['z'], s['magnet_d'] / 2, Y_FB + s['basket_l'], Y_GF + s['depth'])
    return fr.union(bk).union(mg)
def cup():
    c = CUP; s = SPK; yl = WALL_IN + c['lip_gap']; p = c['pocket'] / 2
    o = box((s['x'] - c['hx'], s['x'] + c['hx']), (yl, c['back_y']), c['z']).edges('|Y').fillet(3.0)
    o = o.cut(box((s['x'] - p, s['x'] + p), (yl - 1, Y_FB), (s['z'] - p, s['z'] + p)))                               # frame pocket (locates the driver)
    o = o.cut(cyl_y(s['x'], s['z'], c['bore'] / 2, Y_FB - 0.5, Y_FB + c['ledge'] + 0.5))                             # bore through the ledge
    cav = box((s['x'] - c['hx'] + c['wall'], s['x'] + c['hx'] - c['wall']), (Y_FB + c['ledge'], c['back_y'] - c['wall']), (c['z'][0] + c['wall'], c['z'][1] - c['wall'])).edges('|Y').fillet(1.5)
    o = o.cut(cav)
    yt = WALL_IN + c['boss_l']                                                                                        # boss tip plane = ear face
    for x, z in wall_boss_pts():
        sx = 1 if x > 0 else -1
        e = box(tuple(sorted((s['x'] + sx * (c['hx'] - 1.0), x + sx * c['ear_w'] / 2))), (yt, yt + c['ear_t']), (z - c['ear_w'] / 2, z + c['ear_w'] / 2))
        o = o.union(e).cut(cyl_y(x, z, SCR['clear'] / 2, yt - 1, yt + c['ear_t'] + 1))
    o = o.cut(cyl_y(s['x'] - c['hx'] + 10.0, c['z'][0] + 8.0, 1.5, c['back_y'] - c['wall'] - 1, c['back_y'] + 1))      # 2-wire exit, dia 3
    return o
def cup_net_volume():
    c = CUP; s = SPK
    gross = (2 * (c['hx'] - c['wall'])) * (c['z'][1] - c['z'][0] - 2 * c['wall']) * (c['back_y'] - c['wall'] - (Y_FB + c['ledge']))
    drv = math.pi / 4 * (s['basket_d'] ** 2 * max(0.0, s['basket_l'] - c['ledge']) + s['magnet_d'] ** 2 * (s['depth'] - s['flange_t'] - s['basket_l']))
    return gross / 1e6, drv / 1e6, (gross - drv) / 1e6        # litres

# ------------------------------------------------------------------ mic parts
def board():
    """vendor solids placed in the crown. Local board frame: centre (150, -80), component side z < 0, port side z = 1.11.
    The XIAO ESP32S3 module shown in the vendor STEP is not on SKU 101991441 and is dropped."""
    sh = cq.Shape.importBrep(os.path.join(VEN, 'xvf3800_usb_reduced.brep')); keep = []
    for s in sh.Solids():
        b = s.BoundingBox()
        if b.xmin > 139.0 and b.xmax < 161.0 and b.ymin > -54.0 and b.zmax <= 0.01 and b.ylen < 30: continue      # XIAO module + its header
        keep.append(s)
    c = cq.Compound.makeCompound(keep).translate(cq.Vector(-150.0, 80.0, 0.0)).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), LOC2CROWN)
    return c.translate(cq.Vector(MIC['cx'], MIC['cy'], Z_COMP)), len(keep)
def mic_gaskets():
    od, idd, _ = MIC['gasket']; w = None
    for px, py in MIC['ports']:
        g = ann(idd / 2, od / 2, Z_PORT, ROOF_IN + MIC['recess'][1], MIC['cx'] + px, MIC['cy'] + py); w = g if w is None else w.union(g)
    return w
def tray():
    t = TRAY; cx, cy = MIC['cx'], MIC['cy']; z1 = Z_COMP; z0 = z1 - t['t']; A = LOC2CROWN
    o = ann(t['r_in'], t['r_out'], z0, z1, cx, cy)
    o = o.union(ann(t['r_in'], t['rim_r'], z1 - 0.01, Z_PORT + t['rim_top'], cx, cy))                                   # locating rim round the PCB edge
    for a0, a1 in t['pads']:
        o = o.union(ann(t['pad_r'], t['r_in'] + 0.5, z1 - t['pad_t'], z1, cx, cy).intersect(wedge(a0 + A, a1 + A, z0 - 1, z1 + 1, cx, cy)))
    for a0, a1 in t['buttons']:
        o = o.cut(cyl_z(cx, cy, t['btn_r'], z0 - 1, Z_PORT + 5).intersect(wedge(a0 + A, a1 + A, z0 - 2, Z_PORT + 6, cx, cy)))
    o = o.cut(wedge(t['open'][0] + A, t['open'][1] + A, z0 - 2, Z_PORT + 6, cx, cy))                                   # open sector: USB-C + 3.5 mm jack
    zl0, zl1 = t['lug_z']
    for a, (x, y) in zip(t['lug_ang'], lug_pts()):
        leg = ann(t['leg_r'][0], t['leg_r'][1], zl0, z1, cx, cy).intersect(wedge(a - 5.0, a + 5.0, zl0 - 1, z1 + 1, cx, cy))
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); rm = (t['leg_r'][0] + t['lug_r']) / 2
        arm = cq.Workplane('XY').workplane(offset=zl0).rect(t['lug_r'] - t['leg_r'][0], t['leg_w']).extrude(zl1 - zl0).rotate((0, 0, 0), (0, 0, 1), a).translate((cx + rm * ca, cy + rm * sa, 0))
        lug = cyl_z(x, y, t['lug_d'] / 2, zl0, zl1)
        o = o.union(leg).union(arm).union(lug).cut(cyl_z(x, y, SCR['clear'] / 2, zl0 - 1, zl1 + 1))
    return o

# ------------------------------------------------------------------ screws, keep-outs
def screw(p, d):
    """M3x16 ISO 7380: p = underside-of-head point, d = unit direction of the shank."""
    w = cq.Workplane(cq.Plane(origin=p, xDir=(1, 0, 0) if abs(d[0]) < 0.9 else (0, 1, 0), normal=d))
    return w.circle(SCR['d'] / 2).extrude(SCR['L']).union(w.circle(SCR['head_d'] / 2).extrude(-SCR['head_h']))
def screws_mic(): return [screw((x, y, TRAY['lug_z'][0]), (0, 0, 1)) for x, y in lug_pts()]
def screws_spk(): return [screw((x, WALL_IN + CUP['boss_l'] + CUP['ear_t'], z), (0, -1, 0)) for x, z in wall_boss_pts()]
def usb_plug(): return box(USB['x'], (MIC['cy'] - USB['hy'], MIC['cy'] + USB['hy']), USB['z'])
def button_keepout():
    b = BUTTON; return cyl_x(b['y'], b['z'], b['r'] + b['grow'], b['x0'], b['x0'] + b['body'] + b['bend'] + b['grow'])
def ant_box(a): return box(a['x'], a['y'], a['z'])

def new_parts(look='A'):
    brd, nb = board()
    return dict(cup=cup(), tray=tray(), driver=driver(), spk_gasket=spk_gasket(), mic_gaskets=mic_gaskets(),
                board=cq.Workplane('XY').add(brd), usb_plug=usb_plug(), screws_mic=screws_mic(), screws_spk=screws_spk())

if __name__ == '__main__':
    print('Z_COMP', Z_COMP, 'Z_PORT', Z_PORT, 'cup volume gross / driver / net (L)', [round(v, 3) for v in cup_net_volume()])
    print('lugs', [(round(x, 1), round(y, 1)) for x, y in lug_pts()], 'wall bosses', wall_boss_pts())
    for k, f in (('cup', cup), ('tray', tray), ('driver', driver)):
        s = f().val(); b = s.BoundingBox()
        print(k, 'valid', s.isValid(), 'solids', len(s.Solids()), 'vol cm3', round(s.Volume() / 1e3, 1), 'bbox x %.1f %.1f y %.1f %.1f z %.1f %.1f' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))
