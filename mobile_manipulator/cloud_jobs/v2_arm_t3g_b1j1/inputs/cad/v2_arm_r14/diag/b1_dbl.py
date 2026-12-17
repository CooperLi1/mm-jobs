"""2026-12-13 B1 G2o fix (main: option (a), doubler). CadQuery python.
s17b B1 g: G2o+- TT3 0.90 / 0.87 (need 1.0, 159 MPa basis). The hot ring is r 22..27 at z 69.7..74.4: the base bends at the edge of the
J1 output boss (d38.3, the only support) and at the lip-notch corners next to it.
DBL = flat 5052-H32 .187 (4.75) plate on TOP of the yoke base:
  * D shape: disc R 40 about the J1 axis, cut straight at y <= YMAX (19.5: 0.45 short of the lip-notch end y 19.95; the flat base top ends
    at about y 20.5 where the real lip bend starts), outer corners R 3;
  * J1 output: 6 x d4.5 on PCD 25 + centre d9 (as the base). The 6 J1 screws become ISO 7380 M4 x 16 10.9 (stack 11.1: 4.9 engaged in the
    7-deep output thread, tip 2.1 short of the bottom; was M4 x 12 with 5.65);
  * outer ring: 5 x d4.5 on r 30 at 30 / 150 / 210 / 270 / 330 deg; ISO 7380 M4 x 10 10.9 into NEW M4 taps in the base (5.25 engaged in
    6.35, tip 1.1 short of the base underside, which has 1.75 to the J1 housing). This ring is what makes the stack act as one plate
    out to r 30 (without it the doubler only helps on the side that bends up into it).
Outputs (in OUTD, default out_seam): v2b_DBL.step (the part), fea_v2b_B1_fused_dbl.step (B1 fused + DBL bonded = the FEA model; bonded is
the upper bound of the stack, made real by the two screw rings), and a printout of mass, solids and the outer-hole positions.
usage: python diag/b1_dbl.py [T 4.75] [R 40] [YMAX 19.5]"""
import os, sys, json, math
import cadquery as cq
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
O = os.path.join(HERE, os.environ.get('OUTD', 'out_seam'))
T = float(sys.argv[1]) if len(sys.argv) > 1 else 4.75
R = float(sys.argv[2]) if len(sys.argv) > 2 else 40.0
YMAX = float(sys.argv[3]) if len(sys.argv) > 3 else 19.5
G = json.load(open(os.path.join(O, 'v2b_geom.json'))); zb1 = G['B1']['zb1']
V = cq.Vector
def cyl(d, x, y, z0, z1): return cq.Solid.makeCylinder(d / 2, z1 - z0, V(x, y, z0), V(0, 0, 1))
DBLA = [float(v) for v in os.environ.get('DBLA', '0,180,210,270,330').split(',')]   # 2026-12-14 review: 30/150 (y 15) sat 10.9 from the lip bend CL (SCS .250 asks ~20) -> 0/180
GAP = float(os.environ.get('GAP', 0.0))      # lower bound: DBL lifted GAP off the base, joined ONLY by d8 annular pads under each screw (no contact, no friction)
d = cq.Workplane('XY', origin=(0, 0, zb1 + GAP)).circle(R).extrude(T).val()
d = d.cut(cq.Solid.makeBox(2 * R + 2, R + 2, T + GAP + 2, V(-R - 1, YMAX, zb1 - 1)))
d = cq.Workplane().add(d).edges('|Z').fillet(3.0).val()                     # round the two corners where the cut meets the circle
d = d.cut(cyl(9.0, 0, 0, zb1 - 1, zb1 + GAP + T + 1))
if os.environ.get('DBLNOTCH', '0') == '1':      # OFF by default (T3F 12-17: notched copies broke the fuse / mesh; the plain D = the ordered DBL, as T3E). 2026-12-17 B1 relief r3 (user 'Redesign it'): notch the DBL flush with the 2 inner reliefs (x +-13.1..19.5, round end r 3.2 at y 17.5) so it never bridges them. FEA COPY ONLY (lower bound): the ordered DBL (lift_DBL_5052_187) is unchanged; set B1R3=0 for the plain D
    for xc in (16.3, -16.3):          # FLUSH with the base relief walls (x 13.1..19.5, round end d6.4 at y 17.5): a 0.5 ledge gave thin tets (T3F 12-17)
        d = d.cut(cq.Solid.makeBox(6.4, R + 2, T + GAP + 2, V(xc - 3.2, 17.5, zb1 - 1))).cut(cyl(6.4, xc, 17.5, zb1 - 1, zb1 + GAP + T + 1))
J1 = [(12.5 * math.cos(math.radians(60 * k)), 12.5 * math.sin(math.radians(60 * k))) for k in range(6)]
OUTR = [(30.0 * math.cos(math.radians(a)), 30.0 * math.sin(math.radians(a))) for a in DBLA]
if GAP > 0:
    for x, y in J1 + OUTR: d = d.fuse(cyl(8.0, x, y, zb1, zb1 + GAP + 0.01))   # screw-clamp pads only
for x, y in J1 + OUTR: d = d.cut(cyl(4.5, x, y, zb1 - 1, zb1 + GAP + T + 1))
vol = d.Volume(); print(f'DBL t {T} R {R} ymax {YMAX}: volume {vol:.0f} mm3, mass {vol * 2.68e-3:.1f} g (5052), bbox', [round(v, 2) for v in (d.BoundingBox().xmin, d.BoundingBox().xmax, d.BoundingBox().ymin, d.BoundingBox().ymax)])
print('outer M4 taps in the base (x, y):', [(round(x, 2), round(y, 2)) for x, y in OUTR], 'head edge max y', round(max(y for _, y in OUTR) + 3.8, 2), '<= ymax', YMAX)
if GAP == 0: cq.exporters.export(cq.Workplane().add(d), os.path.join(O, 'v2b_DBL_fea.step' if os.environ.get('DBLNOTCH', '0') == '1' else 'v2b_DBL.step'))
b = cq.importers.importStep(os.path.join(O, 'fea_v2b_B1_fused.step')).val()
for x, y in OUTR: b = b.cut(cyl(3.3, x, y, zb1 - 6.35 - 1, zb1 + 0.01))      # tap drill in the base (the FEA sees the hole; threads are not modelled)
ov = b.intersect(d).Volume(); print('DBL into B1 before fuse (must be ~0):', round(ov, 3), 'mm3')
f = b.fuse(d).clean(); sol = f.Solids(); print('fused solids', len(sol), 'volume', round(f.Volume()), 'valid', f.isValid())
FO = os.environ.get('FOUT', 'fea_v2b_B1_fused_dbl.step'); cq.exporters.export(cq.Workplane().add(f), os.path.join(O, FO))
print('wrote', os.path.join(O, 'v2b_DBL.step'), os.path.join(O, 'fea_v2b_B1_fused_dbl.step'))
