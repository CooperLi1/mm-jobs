"""2026-12-04 EC1: ONE printed electronics carrier for the carriage (user: "one big 3D printed part mounted, and then mount all the electronics on").
Robot frame x, y; z = dz above the crossbar top. Board positions = electrical/carriage/carriage_fit.py (TB, PI, IB r1.4, HB) UNCHANGED, so every cable
route and plug zone checked there still applies. Replaces: slot back plate BP + shelf SH + rib + Pi adapter plate AP (electrical's printed set),
4 brass M3 x 10 top-board standoffs, 4 lift M3 x 10 standoffs on the -Y gusset. Fixing: the EXISTING gusset holes only (4 on -Y, the upper 2 of 4 on +Y),
M3 from OUTSIDE the gussets, self-threading into printed bosses (pilot 2.8). No new holes in the lift."""
import os, math, cadquery as cq
import sleeve2 as S
HERE = os.path.dirname(os.path.abspath(__file__))
GUS = 121.0                                   # gusset inner faces |y|
ZF = (-124.0, -120.0)                         # floor (same plane as the old shelf SH)
X = (145.0, 300.0); KEEP_Y = 104.5            # x < 165: |y| <= 104.5 (lift gusset nut keeper bars x 148..163, |y| 105.75..116.25)
BP = dict(y=(-111.0, -106.0), x=(165.0, 290.0), top=-56.0, tab=(165.0, 248.5, -34.0), holes=[(180.0, -68.0), (240.0, -68.0), (180.0, -116.0), (240.0, -116.0)], gap=0.2)   # -Y wall; bosses to y -120.8
TB = dict(x0=176.0, dz0=-64.0, w=84.0, h=56.0, so=10.0, holes_b=[(4.0, 4.0), (80.0, 14.0), (4.0, 52.0), (80.0, 52.0)])   # top board: x / dz as before, moved 4.5 mm inboard (back face y 106.5, was 111)
# so that a 4 mm wall fits between its 4 brass M3 x 10 F-F standoffs and the gusset. The standoff axes ARE the 4 existing gusset holes:
#  - lower 2 standoffs: fixed to the wall on the bench by M3 x 6 from the wall's back (heads sunk);
#  - upper 2 standoffs: M3 x 14 from OUTSIDE the gusset through gusset 6.35 + gap 0.5 + wall 4.0 into the standoff (3.15 in; board screw 4.4; tips 2.45 apart).
GUS_HOLES_PY = [(180.0, -68.0), (256.0, -78.0), (180.0, -116.0), (256.0, -116.0)]; GUS_USED_PY = (0, 1)
WY = dict(y=(116.5, 120.5), x=(175.3, 266.0), top=-58.0, win=(190.0, 246.0, -108.0, -76.0), cbore=(6.2, 2.0))   # +Y wall, x >= 175.3: the carriage flange (y 116.25..121) ends at x 174.75
TB['yb'] = WY['y'][0] - TB['so']; TB['holes'] = [(TB['x0'] + bx, TB['dz0'] - by) for bx, by in TB['holes_b']]
BOSS_D, PILOT3, CL3 = 8.0, 2.8, 3.2
PI = dict(x0=170.0, y0=-90.0, pad=3.0, pad_d=9.0, hole=2.7, cbore=(5.6, 3.0), holes=[(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)])       # brass M2.5 x 6 F-F on the pads; PCB underside -111
IB = dict(x0=236.0, y0=12.0, holes=[(273.0, 14.6), (261.0, 14.6), (292.0, 73.0), (242.0, 73.0)])                                              # brass M3 x 10 F-F; PCB -110..-108.4
# 2026-12-04 (USER, MP1584 module architecture): U6223 + its clamp, the RECOM and its keep-outs are GONE. NEW: regulator plate 80 x 50 x 1.6 (PS-PI + PS-CAM6),
# 4 x d3.2 holes 4 mm from the corners, both faces free, no PETG within 13 mm of either face -> VERTICAL on the -Y wall on brass M3 x 15 F-F (wall face y -106,
# plate back y -91), component face toward the bay (+y): trim pots reached from the bay side with the carrier on the bench.
RP = dict(x=(168.0, 248.0), dz=(-86.0, -36.0), so=15.0, t=1.6, parts=13.8, plug=24.8)
RP['holes'] = [(RP['x'][0] + 4.0, RP['dz'][1] - 4.0), (RP['x'][1] - 4.0, RP['dz'][1] - 4.0), (RP['x'][0] + 4.0, RP['dz'][0] + 4.0), (RP['x'][1] - 4.0, RP['dz'][0] + 4.0)]
LEGS = [(254.0, 266.0, 99.0, 116.5)]      # floor legs that carry the +Y wall; between them the floor is OPEN (MKDS J6 / J7 wires enter the top board from below)
LEG_TOP = -121.5
PADF = (226.0, 300.0, 78.0, 100.0)                                       # solid floor under the injector's RECOM strip (10 mm under the board): takes the r1.5 5th standoff (position to come)
WIN = [(182.0, 223.0, -80.0, -44.0), (176.0, 230.0, -24.0, 6.0), (176.0, 230.0, 20.0, 70.0), (248.0, 286.0, 24.0, 64.0), (266.0, 294.0, -88.0, -32.0), (240.0, 292.0, -22.0, 6.0), (152.0, 168.0, 44.0, 70.0)]
WAGO = dict(inner=(19.0, 19.4), wall=1.6, h=6.0, low=2.5, at={'WG16 (221-412, size OPEN: 221-413 pocket)': (149.6, -27.6), 'WG17 221-413': (149.6, -5.0), 'WG14 221-413 (position for electrical to confirm)': (149.6, 17.6)})   # inner corner (x, y); wires leave +x
RIB = dict(x=(145.0, 148.0), y=(-104.5, 78.0), h_bp=40.0, h=15.0)
POST = dict(x=(284.0, 290.0), y=(-24.0, -16.0), top=-97.5, slot=(-22.0, -18.0, -103.0, -101.2))
SPARE = [(200.0, 13.0), (220.0, 13.0)]   # 2 spare M3 self-thread bosses (d8 x 4 on the floor, pilot 2.8 through 8 mm) for a later hub cradle (main, EC2)
PLATE_STEP = os.path.join(HERE, '..', '..', '..', 'electrical', 'kicad', 'mp1584_plate', 'out', 'mp1584_plate.step')
def plate():
    """electrical's MP1584 plate STEP placed on the -Y wall standoffs: robot x = 248 - px, y = -91 + pz, dz = -86 + py (J2 screw terminal at the -x end, wire exit -x toward the Pi USB-C)"""
    s = cq.importers.importStep(PLATE_STEP).val()        # STEP: PCB x 0..80, y -50..0, z 0..1.6 (tails to -4.5, parts +z)
    s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 180).rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -90)   # -> (-px, pz, py)
    return cq.Workplane().add(s.translate(cq.Vector(RP['x'][1], BP['y'][1] + RP['so'], RP['dz'][1])))
RHO = 1.27e-3
def ycyl(x, z, d, y0, y1): return cq.Workplane('XZ', origin=(x, y0, z)).circle(d / 2.0).extrude(-(y1 - y0))
def yprism(pts_xz, y0, y1): return cq.Workplane('XZ', origin=(0, y0, 0)).polyline(pts_xz).close().extrude(-(y1 - y0))
def xprism(pts_yz, x0, x1): return cq.Workplane('YZ', origin=(x0, 0, 0)).polyline(pts_yz).close().extrude(x1 - x0)
def carrier():
    z0, z1 = ZF; b = S.box
    f = b(165.0, X[1], BP['y'][1], 78.0, z0, z1).union(b(X[0], 165.0, -KEEP_Y, 78.0, z0, z1)).union(b(*PADF, z0, z1))
    for l in LEGS: f = f.union(b(*l, z0, z1))
    for x0, x1, y0, y1 in WIN: f = f.cut(b(x0, x1, y0, y1, z0 - 1, z1 + 1).edges('|Z').fillet(4.0))
    # -Y wall + bosses to the gusset
    f = f.union(b(BP['x'][0], BP['x'][1], BP['y'][0], BP['y'][1], z0, BP['top'])).union(b(BP['tab'][0], BP['tab'][1], BP['y'][0], BP['y'][1], z0, BP['tab'][2]))
    f = f.cut(b(190.0, 226.0, BP['y'][0] - 1, BP['y'][1] + 1, -76.0, -46.0).edges('|Y').fillet(5.0))   # window behind the regulator plate (air to its back face)
    yg = -GUS + BP['gap']
    for x, z in BP['holes']:
        f = f.union(ycyl(x, z, BOSS_D, yg, BP['y'][0]))
        if z < -100: f = f.union(b(x - BOSS_D / 2, x + BOSS_D / 2, yg, BP['y'][0], z0, z))                     # foot down to the bed
        else: f = f.union(xprism([(BP['y'][0], z - 4.0 - (BP['y'][0] - yg)), (BP['y'][0], z), (yg, z), (yg, z - 4.0)], x - 1.5, x + 1.5))   # 45 deg web under the boss
    # rib (as the old slot rib, carried on to y 104) + its ties to both walls
    r = RIB; f = f.union(xprism([(r['y'][0], z1), (r['y'][1], z1), (r['y'][1], z1 + r['h']), (r['y'][0], z1 + r['h_bp'])], r['x'][0], r['x'][1]))
    f = f.union(b(r['x'][1], BP['x'][0] + 1.0, -KEEP_Y, -KEEP_Y + 3.0, z1, z1 + r['h_bp']))                    # rib -> -Y wall
    # +Y wall on its 2 floor legs; brass standoffs for the top board screwed from the wall's back (heads sunk); 2 bosses on the existing gusset holes
    w = b(WY['x'][0], WY['x'][1], WY['y'][0], WY['y'][1], z0, WY['top'])
    wx0, wx1, wz0, wz1 = WY['win']; w = w.cut(b(wx0, wx1, WY['y'][0] - 1, WY['y'][1] + 1, wz0, wz1).edges('|Y').fillet(5.0)); f = f.union(w)
    lx0, lx1 = LEGS[0][0], LEGS[0][1]; f = f.union(xprism([(WY['y'][0] + 0.5, z1 - 0.5), (WY['y'][0] + 0.5, z1 + 22.0), (WY['y'][0] - 14.0, z1 - 0.5)], lx1 - 3.0, lx1))   # wall buttress, in front of the board (x > 260)
    f = f.cut(b(lx0 - 1, 260.5, LEGS[0][2] + 4.0, WY['y'][0], LEG_TOP, z1 + 1))                                # leg lowered under the top board's lower edge (dz -120)
    # WAGO pockets (loose, open top; low wall on the wire side +x)
    for (px, py) in WAGO['at'].values():
        ix, iy = WAGO['inner']; t = WAGO['wall']; k = b(px - t, px + ix + t, py - t, py + iy + t, z1, z1 + WAGO['h']).cut(b(px, px + ix, py, py + iy, z1, z1 + WAGO['h'] + 1)).cut(b(px + ix - 0.1, px + ix + t + 1, py, py + iy, z1 + WAGO['low'], z1 + WAGO['h'] + 1))
        f = f.union(b(px - t, px + ix + t, py - t, py + iy + t, z0, z1)).union(k)
    # Pi pads, tie post
    for hx, hy in PI['holes']: f = f.union(S.cyl(PI['x0'] + hx, PI['y0'] + hy, PI['pad_d'] / 2, z1, z1 + PI['pad']))
    p = POST; f = f.union(b(p['x'][0], p['x'][1], p['y'][0], p['y'][1], z1, p['top']).cut(b(p['x'][0] - 1, p['x'][1] + 1, *p['slot'])))
    # holes
    for x, z in BP['holes']: f = f.cut(ycyl(x, z, PILOT3, -GUS - 1, BP['y'][1] + 1))
    for i, (x, z) in enumerate(TB['holes']):
        f = f.cut(ycyl(x, z, CL3, WY['y'][0] - 1, GUS + 1))
        if i not in GUS_USED_PY: f = f.cut(ycyl(x, z, WY['cbore'][0], WY['y'][1] - WY['cbore'][1], GUS + 1))
    for hx, hy in PI['holes']:
        x, y = PI['x0'] + hx, PI['y0'] + hy; f = f.cut(S.cyl(x, y, PI['hole'] / 2, z0 - 1, z1 + PI['pad'] + 1)).cut(S.cyl(x, y, PI['cbore'][0] / 2, z0 - 1, z0 + PI['cbore'][1]))
    for x, y in IB['holes']: f = f.cut(S.cyl(x, y, CL3 / 2, z0 - 1, z1 + 1))
    for x, y in SPARE: f = f.union(S.cyl(x, y, 4.0, z1, z1 + 4.0)).cut(S.cyl(x, y, PILOT3 / 2, z0 - 1, z1 + 5.0))
    for x, z in RP['holes']: f = f.cut(ycyl(x, z, CL3, BP['y'][0] - 1, BP['y'][1] + 1))
    return f
def proxies():
    """boards as boxes (render + insertion sweep): name -> (x0, x1, y0, y1, z0, z1)"""
    return {'top board 84 x 56, parts 18 high, on 4 brass M3 x 10 (plugs fitted in place)': (TB['x0'], TB['x0'] + 84.0, TB['yb'] - 1.6 - 18.0, TB['yb'], -120.0, -64.0), 'Pi 5 + Active Cooler': (170.0, 258.0, -90.0, -34.0, -111.0, -93.5),
            'injector (r1.4a outline 62 x 86 kept; r1.5 may shrink)': (236.0, 298.0, 12.0, 98.0, -110.0, -100.0), 'regulator plate 80 x 50 (2 x MP1584 modules), parts 11 high, on 4 brass M3 x 15': (RP['x'][0], RP['x'][1], BP['y'][1] + RP['so'], BP['y'][1] + RP['so'] + RP['t'] + RP['parts'], RP['dz'][0], RP['dz'][1])}
def standoffs():
    o = [ycyl(x, z, 5.5, TB['yb'], WY['y'][0]) for x, z in TB['holes']] + [ycyl(x, z, 5.5, BP['y'][1], BP['y'][1] + RP['so']) for x, z in RP['holes']] + [S.cyl(x, y, 2.75, ZF[1], -110.0) for x, y in IB['holes']]
    return o + [S.cyl(PI['x0'] + hx, PI['y0'] + hy, 2.5, ZF[1] + PI['pad'], -111.0) for hx, hy in PI['holes']]
RELAY_BOX = (169.9, 250.1, -121.1, -90.9, -122.1, -61.9)   # lift STEP body 'RELAY' = the lift's placeholder for this electronics set on the -Y gusset (not a real part)
OLD_AX = [(x, z, -1) for x, z in BP['holes']] + [(x, z, 1) for x, z in GUS_HOLES_PY]        # the 8 existing gusset hole axes (old standoffs / screws: removed)
GUS_SCREWS = [(x, z, -1) for x, z in BP['holes']] + [(GUS_HOLES_PY[i][0], GUS_HOLES_PY[i][1], 1) for i in GUS_USED_PY]
if __name__ == '__main__':
    c = carrier(); out = os.path.join(HERE, 'out')
    for nm, w in (('EC1_carrier', c), ('EC1_mp1584_plate_placed', plate())):
        v = w.val(); bb = v.BoundingBox(); cq.exporters.export(w, os.path.join(out, nm + '.step'))
        print(nm, 'valid', v.isValid(), 'solids', len(w.solids().vals()), 'vol cm3 %.1f' % (v.Volume() / 1000), 'mass g %.0f' % (v.Volume() * RHO), 'bbox x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax))
    wa = sum((x1 - x0) * (y1 - y0) for x0, x1, y0, y1 in WIN); print('floor windows cm2 %.0f' % (wa / 100))
