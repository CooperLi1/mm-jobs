import os, sys
import numpy as np, cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ci_r4 as M
A = M.A; sh = M.sh; C26 = os.path.join(HERE, '..', '..', 'covers26', 'out')
def bbl(s): b = sh(s).BoundingBox(); return [round(v, 2) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)]
def runs(S, x, z, y0, y1, st=0.05):
    ys = np.arange(y0, y1, st); ins = [S.isInside(cq.Vector(x, float(y), z), 0.001) for y in ys]; out = []; cur = None
    for y, i in zip(ys, ins):
        if i and cur is None: cur = y
        if not i and cur is not None: out.append((round(cur, 2), round(y, 2))); cur = None
    if cur is not None: out.append((round(cur, 2), round(ys[-1], 2)))
    return out
car = sh(M.carrier_r4c())
for x, z in [(0, 1300), (22, 1328), (0, 1285.2), (24, 1284), (40, 1331), (-30, 1300)]: print('carrier solid along y at', (x, z), runs(car, x, z, -152, -100))
for x, z in [(0, 1281), (20, 1281), (40, 1281)]: print('carrier along z? at x', x, 'y -120: z runs', [(a, b) for a, b in []])
for y in (-112, -115, -120, -130, -140):
    zs = np.arange(1272, 1290, 0.05); ins = [car.isInside(cq.Vector(20.0, y, float(z)), 0.001) for z in zs]
    first = next((round(float(z), 2) for z, i in zip(zs, ins) if i), None); print('cup bottom at x 20 y', y, 'first solid z', first)
crown = cq.importers.importStep(os.path.join(C26, 'crown.step')).val()
for x, z in M.LS1_PTS: print('crown solid along y at', (round(x, 2), round(z, 2)), runs(sh(crown), x, z, -175, -140))
rail = cq.importers.importStep(os.path.join(C26, 'led_rail_-Y.step')).val()
q = sh(rail).intersect(sh(M.box((-55, 65), (-160, -111.2), (1270, 1290)))); print('rail under cup bbox', bbl(q) if q.Volume() > 0 else None, round(q.Volume(), 1))
print('A.CUP', A.CUP); print('SG', M.R2.SG if hasattr(M.R2, 'SG') else None); print('SPK', A.SPK, 'Y_GF', A.Y_GF, 'Y_FB', A.Y_FB)
P, S = M.parts(); drv = sh(P['driver'])
print('LS1 model bbox', bbl(drv))
for y in (-146, -142, -138, -134, -130, -126, -122, -119, -118, -117):
    q = drv.intersect(sh(M.box((-60, 60), (y - 0.25, y + 0.25), (1250, 1380))))
    print('LS1 slice y', y, bbl(q) if q.Volume() > 0 else None)
for x, z in [(12.75, 1290.2), (-12.75, 1290.2), (18.0, 1294.2), (24, 1284), (46, 1284)]:
    print('carrier along y at', (x, z), runs(car, x, z, -152, -100))
    print('  LS1 along y at', (x, z), runs(drv, x, z, -152, -100))
print('rail full bbox', bbl(rail))

