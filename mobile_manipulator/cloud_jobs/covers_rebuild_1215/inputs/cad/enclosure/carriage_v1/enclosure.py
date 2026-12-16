"""Carriage sleeve v1: CadQuery model. All parts in CARRIAGE coordinates (x, y robot; z = dz from the crossbar top); place with +bar_top.
Parts: T1, TC L/R, T2 L/R, B1 L/R (white 3 mm sheet / foam-TPU top), F, S L/R (white foam TPU band), K keel pod (white PETG), SB L/R (5052 .190).
Also: carriage proxy (lift params rev 5.1c), column wrap + tub (column_v1 NOTES, simplified), screw heads.
    <cqw venv>/bin/python enclosure.py      -> out/sleeve.step, out/parts.json"""
import os, json, math
import cadquery as cq
import geom as G

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
def prism_xy(pts, z0, z1):
    return cq.Workplane('XY').workplane(offset=z0).polyline(pts).close().extrude(z1 - z0)
def prism_xz(pts, y0, y1):
    """polygon in (x, z), extruded along +y from y0 to y1."""
    return cq.Workplane('XZ', origin=(0, y1, 0)).polyline(pts).close().extrude(y1 - y0)
def cyl(x, y, r, z0, z1):
    return cq.Workplane('XY').workplane(offset=z0).center(x, y).circle(r).extrude(z1 - z0)
def mirror(w): return w.mirror('XZ')

T = G.T; ZT, ZC, ZB = G.DZ_DECK_TOP, G.DZ_COLLAR_TOP, G.DZ_BOTTOM      # +23, -12, -58.88
LIP = ZB - 2.0                                                          # band bottom lip (2 mm) underside -60.88: >= 25 over the base deck screw heads at the bottom stop
YW, YC, YI = G.HY_WING, G.HY_COLLAR, G.IN_HY                            # 318, 175, 146
XF, XS, XR = G.FRONT_X, G.STEP_X, G.REAR_X                              # 390, 180, -100
JX, JY = G.J1X, G.J1Y

# ---------------------------------------------------------------- sleeve parts (left side; R = mirror)
def T1():
    w = box(XS + T, XF - T, -165, 165, ZT - T, ZT)
    return w.edges('|Z').fillet(4)
def TC():
    w = box(XS + T, XF - T, 165, YW - T, ZT - T, ZT)
    w = w.cut(cyl(JX, JY, G.HOLE_R, ZT - 5, ZT + 1))
    w = w.cut(box(G.JS['x'][0] - 3, G.JS['x'][1] + 3, G.JS['y'][0] - 3, G.JS['y'][1] + 3, ZT - 5, ZT + 1))
    w = w.cut(box(JX - 0.4, JX + 0.4, JY + G.HOLE_R - 1, YW, ZT - 5, ZT + 1))                 # slit (wraps round the motor)
    w = w.cut(box(204, 221, 172, 232, ZT - 5, ZT + 1).edges('|Z').fillet(6))                 # arm-wire gland: lead(s) from the trough up into the turret
    return w
def T2():
    pts = [(XR, YI), (XR, YC - T), (XS, YC - T), (XS, 0), (G.T2_REAR[1], 0), (G.T2_REAR[1], 128), (G.T2_REAR[0], 128), (G.T2_REAR[0], YI)]
    w = prism_xy(pts, ZC - T, ZC)
    for x, y, _ in G.SCREWS['T2']: w = w.cut(cyl(x, y, 2.9, ZC - 5, ZC + 1))
    return w
def B1():
    pts = [(XR + T, YI), (XR + T, YC - T), (XS + T, YC - T), (XS + T, YW - T), (XF - T, YW - T), (XF - T, G.KEEL_HY), (G.T2_REAR[0], G.KEEL_HY), (G.T2_REAR[0], YI)]
    w = prism_xy(pts, ZB, ZB + T)
    for bx in (279.0, 319.0):                                   # bar M8 SHCS heads under the seat plate pass through
        for by in (151.2, 178.7): w = w.cut(cyl(bx, by, 8.5, ZB - 1, ZB + T + 1))
    for x, y, _ in G.SCREWS['B1']: w = w.cut(cyl(x, y, 2.9, ZB - 1, ZB + T + 1))
    for x in (120.0, 240.0, 330.0): w = w.cut(box(x, x + 4, 140, 152, ZB - 1, ZB + T + 1))   # cable-tie slots
    return w
def F():
    w = box(XF - T, XF, -YW, YW, LIP, ZT + T)
    w = w.union(box(XF - 18, XF, -YW, YW, ZT, ZT + T)).union(box(XF - 18, XF, -YW, YW, LIP, ZB))
    w = w.cut(box(XF - 19, XF - T, -G.POD['hy'], G.POD['hy'], LIP - 1, ZB + 0.01))     # keel slot: the gussets pass down here; the pod's front wall closes it
    w = w.cut(box(XF - T - 1, XF + 1, -G.STEREO_WIN['hy'], G.STEREO_WIN['hy'], *G.STEREO_WIN['dz']).edges('|X').fillet(8))   # stereo-camera window
    return w
def S():
    parts = [box(XS + T, XF - T, YW - T, YW, LIP, ZT + T),                        # wing end wall
             box(XS, XS + T, YC, YW, LIP, ZT + T),                                  # wing rear wall
             box(XS, XS + T, 0, YC, ZC - T, ZT + T),                                # step riser (to y 0, meets S R)
             box(XR, XS + T, YC - T, YC, LIP, ZC + T),                              # collar side wall
             box(XR - T, XR, YI, YC, LIP, ZC + T),                                  # U-arm rear end
             box(XS, XS + 15, 0, YW, ZT, ZT + T),                                   # top lips (deck)
             box(XS + T, XF - T, YW - 15, YW, ZT, ZT + T),
             box(XS, XS + 15, YC, YW, LIP, ZB), box(XS + T, XF - T, YW - 15, YW, LIP, ZB),     # bottom lips (under B1)
             box(XR - T, XS + T, YC - 15, YC, ZC, ZC + T), box(XR - T, XS + T, YC - 15, YC, LIP, ZB)]
    w = parts[0]
    for p in parts[1:]: w = w.union(p)
    w = w.cut(box(G.BAR['x'][0] - 1.5, G.BAR['x'][1] + 1.5, YW - 5, YW + 1, -41.5, 1.5))            # bar-end window
    w = w.cut(box(G.JB['x'][0] - 1.5, G.JB['x'][1] + 1.5, YW - 5, YW + 1, G.JB['dz'][0] - 1.5, G.JB['dz'][1] + 1.5))   # JB edge window
    return w
def K():
    """keel pod: deep bin x 84..154 (to dz -216, holds the lower blind roller), step wall, floor at -131 forward of it; the ToF tray is the floor from x 176;
    slots |y| 113.5..131 let the flange / gusset roots out through the step and floor (they reach -210 until x 172.75, -125 from x 189)."""
    P_ = G.POD; d0, f0 = P_['dz_deep'], P_['dz_front']
    outer = [(P_['x0'], ZB), (P_['x0'], d0), (P_['deep_x1'], d0), (P_['deep_x1'], f0), (XF, f0), (XF, ZB)]
    inner = [(P_['x0'] - 1, ZB + 1), (P_['x0'] - 1, d0 + T), (P_['deep_x1'] - T, d0 + T), (P_['deep_x1'] - T, f0 + T), (XF - T, f0 + T), (XF - T, ZB + 1)]
    w = prism_xz(outer, -P_['hy'], P_['hy']).cut(prism_xz(inner, -G.KEEL_HY, G.KEEL_HY))
    w = w.cut(box(174.75, XF - T, -122, 122, f0 - 1, f0 + T + 1))                        # front zone: the ToF tray is the bottom; lips 122..131 stay
    for s in (1, -1):
        a0, a1 = sorted((s * 113.5, s * G.KEEL_HY))
        w = w.cut(box(P_['deep_x1'] - T - 1, 192.0, a0, a1, d0 - 1, f0 + T + 1))       # flange / gusset root slots
    for x, y, _ in G.SCREWS['K']:
        w = w.cut(cq.Workplane('XZ', origin=(0, P_['hy'] + 1, 0)).center(x, -100 if x < 200 else -90).circle(2.9).extrude(P_['hy'] * 2 + 2))
    return w
def SB():
    parts = [box(-95, 115, 162.6, 167.4, -51.05, -19.83),         # spine (vertical web beside the column wrap)
             box(110, 115, 132.2, 167.4, -51.05, -19.83),          # jog (clear of the wrap lips x 87 and the blind-roller brackets x 78..112)
             box(115, 170, 127.35, 132.2, -55.0, -20.0),           # mount leg on the gusset outer face
             box(-85, -65, 155, 172, -19.83, -15), box(112, 132, 155, 172, -19.83, -15),     # top tabs (T2)
             box(-85, -65, 155, 172, -55.88, -51.05)]              # bottom tab (B1 rear)
    w = parts[0]
    for p in parts[1:]: w = w.union(p)
    return w

def sleeve_parts():
    """(name, key, material, shape, explode vector) - key = render colour."""
    L = [('T1 bar-deck centre', 'sheet', 'acrylic', T1(), (0, 0, 220)),
         ('TC-L turret-base cover', 'tpu', 'TPU', TC(), (0, 60, 200)), ('TC-R turret-base cover', 'tpu', 'TPU', mirror(TC()), (0, -60, 200)),
         ('T2-L collar top', 'sheet', 'acrylic', T2(), (0, 40, 160)), ('T2-R collar top', 'sheet', 'acrylic', mirror(T2()), (0, -40, 160)),
         ('B1-L bottom', 'sheet', 'acrylic', B1(), (0, 40, -160)), ('B1-R bottom', 'sheet', 'acrylic', mirror(B1()), (0, -40, -160)),
         ('F front band', 'tpu', 'TPU', F(), (160, 0, 0)),
         ('S-L side band', 'tpu', 'TPU', S(), (0, 140, 0)), ('S-R side band', 'tpu', 'TPU', mirror(S()), (0, -140, 0)),
         ('K keel pod', 'pod', 'PETG', K(), (0, 0, -260)),
         ('SB-L sleeve bracket', 'alu', 'Al', SB(), (0, 90, -60)), ('SB-R sleeve bracket', 'alu', 'Al', mirror(SB()), (0, -90, -60))]
    return L

def screws():
    """flanged button heads (d10.4 x 2.75) at every sleeve screw, for the renders."""
    out = []
    for s in (1, -1):
        for x, y, _ in G.SCREWS['T2']: out.append(cyl(x, s * y, 5.2, ZC, ZC + 2.75))
        for x, y, _ in G.SCREWS['B1']: out.append(cyl(x, s * y, 5.2, ZB - 2.75 - (T if x > 300 or x < 0 else 0), ZB - (T if x > 300 or x < 0 else 0)))
        for x, y, _ in G.SCREWS['K']:
            zz = -100 if x < 200 else -90
            out.append(cq.Workplane('XZ', origin=(0, s * G.POD['hy'] + (2.75 if s > 0 else 0), 0)).center(x, zz).circle(5.2).extrude(2.75))
    return out

# ---------------------------------------------------------------- context (proxies)
def carriage():
    L_ = G.L; o = []
    o.append(box(68.0, 72.75, -121, 121, -210, -15))
    for s in (1, -1):
        y0, y1 = sorted((s * 116.25, s * 121.0)); o.append(box(72.75, 172.75, y0, y1, -210, -15))
        g0, g1 = sorted((s * G.GUS['y'][0], s * G.GUS['y'][1]))
        o.append(prism_xz(G.GUS_OUTLINE, g0, g1)); o.append(prism_xz(G.TAIL, g0, g1))
        a0, a1 = sorted((s * G.SEAT['y'][0], s * G.SEAT['y'][1])); o.append(box(214, 384, a0, a1, -46.35, -40))
        p0, p1 = sorted((s * 135.0, s * 193.0)); o.append(box(214, 384, p0, p1, -55.88, -46.35))
        j0, j1 = sorted((s * 148.0, s * 318.0)); o.append(box(G.JB['x'][0], G.JB['x'][1], j0, j1, 10, 16.35))
        o.append(cyl(JX, s * JY, 60, 16.35, 55.85)); o.append(cyl(JX, s * JY, 47, 3.15, 16.35))
        k0, k1 = sorted((s * G.JS['y'][0], s * G.JS['y'][1])); o.append(box(G.JS['x'][0], G.JS['x'][1], k0, k1, 16.4, 35.4))
        for bx in (279.0, 319.0):
            for by in (151.2, 178.7): o.append(cyl(bx, s * by, 6.5, -63.88, -55.88))
    o.append(box(259, 339, -318, 318, -40, 0)); o.append(box(175.75, 384, -118, 118, -130.4, -128))
    return o
def payload():
    """stereo camera placeholder (bracket on the bar front slot: lift / camera owner) + camera relay board (on the bar rear face, in the trough)."""
    st = G.STEREO; hz = st['board'][1] / 2
    cam = box(st['x'][0], st['x'][1], -st['board'][0] / 2, st['board'][0] / 2, st['dz_c'] - hz, st['dz_c'] + hz)
    for yl in (-st['base'] / 2, st['base'] / 2):
        cam = cam.union(cq.Workplane('YZ', origin=(st['x'][1], 0, 0)).center(yl, st['dz_c']).circle(st['lens_r']).extrude(st['lens_x'] - st['x'][1]))
    rel = box(G.RELAY['x'][0], G.RELAY['x'][1], -G.RELAY['hy'], G.RELAY['hy'], *G.RELAY['dz'])
    return [cam, rel]
def frustums():
    """stereo FoV placeholders (until cad/lift/out/fov_stereo_L/R.step exist): apex at each lens, axis forward 35 deg down, 90 x 70 deg, 1.5 m."""
    st = G.STEREO; t = math.radians(st['tilt']); ax = (math.cos(t), 0.0, -math.sin(t)); up = (math.sin(t), 0.0, math.cos(t))
    th, tv = math.tan(math.radians(st['fov'][0] / 2)), math.tan(math.radians(st['fov'][1] / 2)); L = st['reach'] * math.cos(math.radians(30))
    out = []
    for yl in (-st['base'] / 2, st['base'] / 2):
        o = cq.Vector(st['lens_x'], yl, st['dz_c'])
        def ring(d, e):
            pts = []
            for sh, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                pts.append(o + cq.Vector(*ax) * d + cq.Vector(0, 1, 0) * (sh * th * d + sh * e) + cq.Vector(*up) * (sv * tv * d + sv * e))
            return cq.Wire.makePolygon(pts, close=True)
        out.append(cq.Workplane().add(cq.Solid.makeLoft([ring(0.0, 0.05), ring(L, 0.0)])))
    return out
def rollers():
    """column_v1 blind rollers on the carriage (their NOTES: d32, x 78..112), placed where the sleeve leaves room: between the flanges (|y| <= 115),
    upper under T2 (dz -50..-18), lower inside the keel pod (dz -206..-170)."""
    return [cq.Workplane('XZ', origin=(0, 115, 0)).center(96, zc).circle(16).extrude(230) for zc in (-34.0, -188.0)]
def column(z_lo=250.0, z_hi=1252.0):
    x0, x1 = G.COL['x']; hy = G.COL['hy']
    w = box(x0, x1, -hy, hy, z_lo, z_hi).cut(box(x0 + 3, x1 + 1, -hy + 3, hy - 3, z_lo - 1, z_hi + 1))
    for s in (1, -1):
        a, b = sorted((s * G.COL['lip_hy'], s * (hy - 3))); w = w.union(box(x1 - 3, x1, a, b, z_lo, z_hi))
    crown = box(x0, x1, -hy, hy, z_hi + 23, 1345).edges('|Z').fillet(20).edges('>Z').fillet(8)
    glow = box(x0, x1, -hy, hy, z_hi, z_hi + 23).edges('|Z').fillet(20)
    return w, glow, crown
def tub():
    fl = G.TUB['floor']
    w = box(G.TUB['x0'] - 3, G.BASE_BAND_IN_X, -G.TUB['hy'] - 3, G.TUB['hy'] + 3, fl - 3, G.DECK_TOP - 3)
    return w.cut(box(G.TUB['x0'], G.BASE_BAND_IN_X + 1, -G.TUB['hy'], G.TUB['hy'], fl, G.DECK_TOP))

RHO = dict(TPU=0.70, PETG=0.75, acrylic=1.19, Al=2.68)   # g/cm3 (foamed TPU; PETG print 3 walls 25 %)
if __name__ == '__main__':
    os.makedirs(os.path.join(G.HERE, 'out'), exist_ok=True)
    asm = cq.Assembly(); info = []
    for name, key, mat, w, ex in sleeve_parts():
        sh = w.val(); bb = sh.BoundingBox(); vol = sh.Volume()
        info.append(dict(name=name, mat=mat, valid=sh.isValid(), vol_cm3=round(vol / 1000, 1), mass_kg=round(vol / 1e6 * RHO[mat], 3),
                         bbox=[round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)]))
        asm.add(w, name=name.split()[0])
        print(info[-1])
    asm.save(os.path.join(G.HERE, 'out', 'sleeve.step'))
    json.dump(info, open(os.path.join(G.HERE, 'out', 'parts.json'), 'w'), indent=1)
