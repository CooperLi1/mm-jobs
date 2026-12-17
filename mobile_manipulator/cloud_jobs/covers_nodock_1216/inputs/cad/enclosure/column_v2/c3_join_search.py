"""2026-12-03: find C3a/C3b join-screw positions (M3 along y) clear of the lift's REAL e-stop parts.
The v37/v38 join at (-108, 1271) runs through lift:estop_rear_body (hole audit C1) with the head in estop_bracket (C5).
Per candidate (x, z): (1) shaft + nut zone y 60..90, r 5.2 (nut af 5.5 + ~2 wall, head d5.7 + ~2.4): >= 99 % inside the cut C3;
(2) full tool line y y0-1 .. y1+30, r 3.6 (key + head path from +y, nut path from -y): 0 common volume with the lift e-stop solids.
-> out/c3_join_search.json, prints the best candidates (largest distance to the lift parts)."""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cadquery as cq, numpy as np, col
t0 = time.time()
C3 = col.bezel().val(); LE = col._lift_estop(); LS = [v for v in LE.values()]
bb = C3.BoundingBox(); y0, y1 = col.ESTOP_HOLE['y'][0] + 2, col.ESTOP_HOLE['y'][1] - 2
print('C3 bbox x', round(bb.xmin, 1), round(bb.xmax, 1), 'z', round(bb.zmin, 1), round(bb.zmax, 1), 'y', y0, y1, round(time.time() - t0), 's', flush=True)
def cyl(x, z, r, ya, yb): return cq.Solid.makeCylinder(r, yb - ya, cq.Vector(x, ya, z), cq.Vector(0, 1, 0))
def dist_lift(x, z):
    e = cq.Edge.makeLine(cq.Vector(x, y0 - 1, z), cq.Vector(x, y1 + 30, z)); return min(e.distance(s) for s in LS)
res = []
for x in np.arange(bb.xmin + 6, bb.xmax - 5.9, 3.0):
    for z in np.arange(bb.zmin + 6, bb.zmax - 5.9, 3.0):
        x, z = float(x), float(z); c = cyl(x, z, 5.2, 60.0, 90.0)
        try: fin = c.intersect(C3).Volume() / c.Volume()
        except Exception: continue
        if fin < 0.99: continue
        if any(cyl(x, z, 3.6, y0 - 1, y1 + 30).intersect(s).Volume() > 1e-3 for s in LS): continue
        res.append(dict(x=round(x, 1), z=round(z, 1), inside=round(fin, 4), d_lift=round(dist_lift(x, z), 2)))
res.sort(key=lambda r: -r['d_lift'])
json.dump(dict(run=time.strftime('%Y-%m-%d %H:%M:%S'), old=[list(j) for j in col.C3['join']], ok=res), open(os.path.join(HERE, 'out', 'c3_join_search.json'), 'w'), indent=1)
for j in col.C3['join']: print('OLD', j, 'd_lift', round(dist_lift(*j), 2))
print('OK candidates', len(res)); [print(r) for r in res[:25]]
print('C3_JOIN_SEARCH_DONE', round(time.time() - t0), 's')
