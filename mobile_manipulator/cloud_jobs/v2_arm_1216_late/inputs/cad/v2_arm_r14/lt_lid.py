"""LT lid (2026-12-16, V2 arm session; asked by main for arm covers' shoulder rev 10): a fixed printed PETG lid over the rear / inboard
channel of the J1 loop tray LT, between the shoulder covers' turning base (r 92.5) and the tray rim (r 144.5).

Frame A (left arm, J1 axis = z, J1 at the origin; right arm = mirror in XZ), same as loops_v2b.py.
Facts it is drawn on (loops_v2b.py, ROT 102):
- the J1 loop: 3 leads + USB, d 6.2, stacked on edge on the tray floor, z 24.5..49.8; its fold sweeps theta ~148..254 over r 77..138,
  the moving end (drum tie) is on the drum LD at r <= 86.5, under the covers' base -> no slot is needed in the lid;
- tray rim, fold wall and radial wall tops: z 51.0; tray outline = rim outer face;
- arm covers rev 10 (local_5d0c9a18, 12-16): everything turning is at z >= 53.7 and r <= 118.8; 2 mm rule.
So the lid lies ON the rim (underside z 51.0 = 1.2 over the loop top; it also keeps the stacked leads down):
- inner band r 94.5..123: 1.2 thick, top z 52.2  -> needs the covers' bottom edge at z 54.2 (covers offered "one number");
- outer band r >= 123 (outside every turning cover part + 2): 2.4 thick, top z 53.4, stiffens the lid along the rim.
- from the radial wall (its top included) to theta 302 (where the tray's inner wall starts): one piece, inner arc 178.7 deg,
  so it slides in radially (along theta ~212) over the rim before the shoulder covers go on.
- 3 x M3 ISO 7380 x 10 from above into M3 self-thread pilots (d 2.8, as the drum LD) in 3 new d8 bosses on the LT floor,
  top z 51.0, all outside r 121 (heads on the 2.4 band, head top 55.05) and clear of the loop:
  B1 (r 132, theta 145) next to the radial wall, B2 (r 125, theta 262) past the fold sweep, B3 (r 125, theta 290) by the lead window.
Outputs: out/lt_lid/LTLID_{L,R}.step + .stl (top face down), LTBOSS_{L,R}.step (to fuse into LT: loops_v2b.py + Onshape LT), check.json, renders.
"""
import os, math, json, hashlib
import numpy as np, cadquery as cq
V = cq.Vector
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out', 'lt_lid'); os.makedirs(OUT, exist_ok=True)

W, WN, TW_, ROT = 142.0, 90.0, 2.5, 102.0
ZF1, ZW = 24.5, 51.0
LTX, LTY = 99.5, 96.5
LOOP_TOP = 49.8
R_IN, R_BAND = 94.5, 123.0
T_IN, T_OUT = 1.2, 2.4
TH_END = 302.0
BOSS = {'B1': (132.0, 145.0), 'B2': (125.0, 262.0), 'B3': (125.0, 290.0)}
BOSS_D, PILOT_D, PILOT_L, HOLE_D = 8.0, 2.8, 12.0, 3.4
COVERS_R, COVERS_Z = 118.8, 53.7
LTH = ((-23.5, -110.5), (-3.0, -128.0), (58.0, -108.0))       # tray M4 screws into the deck-guard bosses (heads on the floor)
WIN = (TS := 170.0 + ROT, None)
WINS = (TS + 8.5, TS + 27.5, 130.5, W + 0.1)                   # lead window in the floor (theta0, theta1, r0, r1)
pol = lambda r, t: (r * math.cos(math.radians(t)), r * math.sin(math.radians(t)))


def outline():                                                   # loops_v2b.py LT_RIM outline (rim outer face)
    f = cq.Face.makeFromWires(cq.Wire.makeCircle(W + TW_, V(0, 0, 0), V(0, 0, 1))).intersect(
        cq.Face.makeFromWires(cq.Wire.makePolygon([V(-160, -160, 0), V(LTX, -160, 0), V(LTX, LTY, 0), V(-160, LTY, 0)], close=True))).Faces()[0]
    for x, y, r in ((LTX, LTY, 30.0), (-107.6, LTY, 25.0), (LTX, -104.8, 25.0)):
        f = f.fillet2D(r, [min(f.Vertices(), key=lambda v: (v.X - x) ** 2 + (v.Y - y) ** 2)])
    return f


def plan():                                                      # lid plan face
    a, b = pol(WN + TW_ / 2, 20 + ROT), pol(W + TW_ / 2, 40 + ROT)       # radial wall centreline
    d = math.hypot(b[0] - a[0], b[1] - a[1]); u = ((b[0] - a[0]) / d, (b[1] - a[1]) / d); n = (-u[1], u[0])   # n points to lower theta
    off = TW_ / 2                                                  # far face of the radial wall
    p0 = (a[0] + n[0] * off - u[0] * 60, a[1] + n[1] * off - u[1] * 60); p1 = (b[0] + n[0] * off + u[0] * 60, b[1] + n[1] * off + u[1] * 60)
    far = [p1]
    for t in np.arange(150, TH_END + 0.01, 4.0): far.append(pol(400, t))
    far += [pol(400, TH_END), (0, 0)]
    poly = [V(*p0, 0), V(*p1, 0)] + [V(*q, 0) for q in far[1:]]
    half = cq.Face.makeFromWires(cq.Wire.makePolygon(poly, close=True))
    ring = cq.Face.makeFromWires(cq.Wire.makeCircle(400, V(0, 0, 0), V(0, 0, 1)), [cq.Wire.makeCircle(R_IN, V(0, 0, 0), V(0, 0, 1))])
    f = outline().intersect(half).intersect(ring)
    return max(f.Faces(), key=lambda x: x.Area())


def build():
    pf = plan()
    lid = cq.Solid.extrudeLinear(pf.translate(V(0, 0, ZW)), V(0, 0, T_IN))
    band = cq.Solid.extrudeLinear(pf.translate(V(0, 0, ZW)), V(0, 0, T_OUT)).cut(cq.Solid.makeCylinder(R_BAND, 20, V(0, 0, 40)))
    lid = lid.fuse(band).clean()
    for k, (r, t) in BOSS.items():
        x, y = pol(r, t); lid = lid.cut(cq.Solid.makeCylinder(HOLE_D / 2, 10, V(x, y, ZW - 1)))
    boss = None
    for k, (r, t) in BOSS.items():
        x, y = pol(r, t)
        b = cq.Solid.makeCylinder(BOSS_D / 2, ZW - ZF1 + 0.5, V(x, y, ZF1 - 0.5)).cut(cq.Solid.makeCylinder(PILOT_D / 2, PILOT_L, V(x, y, ZW - PILOT_L)))
        boss = b if boss is None else boss.fuse(b)
    return lid, boss


def check(lid, boss):
    d = np.load(os.path.join(HERE, 'diag', 'loops', 'J1.npz')); P = d['pts']
    def seg_d(p, A):
        a = A[:-1, :2]; b = A[1:, :2]; ab = b - a; t = np.clip(((p - a) * ab).sum(1) / (ab * ab).sum(1), 0, 1); c = a + ab * t[:, None]
        return float(np.hypot(*(p - c).T).min())
    r = {}
    bb = lid.BoundingBox(); r['lid_bbox'] = [round(v, 1) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)]
    r['lid_valid'], r['lid_solids'] = lid.isValid(), len(lid.Solids()); r['lid_grams_PETG'] = round(lid.Volume() * 1.27e-3, 1)
    r['lid_print_footprint_mm'] = [round(bb.xlen, 1), round(bb.ylen, 1)]
    r['lid_under_loop_top'] = round(ZW - LOOP_TOP, 2)
    inner = lid.intersect(cq.Solid.makeCylinder(COVERS_R + 2.2, 20, V(0, 0, 45)))
    r['lid_top_inside_r121'] = round(inner.BoundingBox().zmax, 2)
    r['covers_gap_now_at_53.7'] = round(COVERS_Z - r['lid_top_inside_r121'], 2)
    r['covers_gap_if_raised_to_54.2'] = round(54.2 - r['lid_top_inside_r121'], 2)
    r['lid_top_outside_r123'] = round(lid.BoundingBox().zmax, 2)
    ang = []
    for v in lid.Vertices():
        rr = math.hypot(v.X, v.Y)
        if abs(rr - R_IN) < 0.05: ang.append(math.degrees(math.atan2(v.Y, v.X)) % 360)
    r['inner_arc_deg'] = [round(min(ang), 1), round(max(ang), 1), round(max(ang) - min(ang), 1)] if ang else None
    r['boss'] = {}
    for k, (rr, t) in BOSS.items():
        p = np.array(pol(rr, t))
        r['boss'][k] = dict(r=rr, theta=t, to_lead_surface=round(min(seg_d(p, X) for X in P) - 3.1 - BOSS_D / 2, 1),
                            to_LTH_screw_head_edge=round(min(math.hypot(p[0] - x, p[1] - y) for x, y in LTH) - BOSS_D / 2 - 4.0, 1),
                            head_min_r=round(rr - 2.85, 2))
    t0, t1, r0, r1 = WINS
    for k, (rr, t) in BOSS.items():                                # radial gap boss -> lead window (same theta band)
        if t0 - 3 <= t <= t1 + 3: r['boss'][k]['to_window_r'] = round(r0 - (rr + BOSS_D / 2), 2)
    # loop leads as stacked tubes (4 x d6.2, z 27.6..46.2) vs the lid and the bosses: exact overlap on 3 poses
    lead = None
    ov = {}
    for i in (0, 4, 8):
        A = P[i]
        for zc in (27.6, 33.8, 40.0, 46.2):
            pts = [V(float(x), float(y), zc) for x, y, _ in A]
            w = cq.Wire.makePolygon(pts[::4] + [pts[-1]])
            tub = cq.Solid.sweep(cq.Face.makeFromWires(cq.Wire.makeCircle(3.1, pts[0], (pts[4] - pts[0]).normalized())), w, True, False, None, 'round')
            ov[f'q{int(d["q"][i])}_z{zc}'] = (round(tub.intersect(lid).Volume(), 3), round(tub.intersect(boss).Volume(), 3))
    r['lead_tube_overlap_lid_boss_mm3'] = ov
    return r


if __name__ == '__main__':
    lid, boss = build()
    res = check(lid, boss)
    for sd, m in (('L', lambda s: s), ('R', lambda s: s.mirror('XZ', V(0, 0, 0)))):
        cq.exporters.export(cq.Workplane().add(m(lid)), os.path.join(OUT, f'LTLID_{sd}.step'))
        cq.exporters.export(cq.Workplane().add(m(boss)), os.path.join(OUT, f'LTBOSS_{sd}.step'))
        cq.exporters.export(cq.Workplane().add(m(lid).rotate(V(0, 0, 0), V(1, 0, 0), 180)), os.path.join(OUT, f'LTLID_{sd}.stl'), tolerance=0.02, angularTolerance=0.1)   # top face on the bed
    for f in sorted(os.listdir(OUT)):
        if f.endswith(('.step', '.stl')): res[f + '_md5'] = hashlib.md5(open(os.path.join(OUT, f), 'rb').read()).hexdigest()[:8]
    json.dump(res, open(os.path.join(OUT, 'check.json'), 'w'), indent=1)
    print(json.dumps(res, indent=1))
