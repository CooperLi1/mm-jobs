"""free radius per site and zone from the stud axis to every HARD neighbour (covers seated on the top excluded): bottom nut zone PT .. PT+13,
mid PT+13 .. top-13, top nut zone top-13 .. top. Reads out/spacer_nb[_light].brep + json. -> out/spacer_free[_light].json"""
import os, sys, json, cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
import enclosure as EN, spacers as SP
tag = sys.argv[1] if len(sys.argv) > 1 else ''
HERE = os.path.dirname(os.path.abspath(__file__))
nb = cq.Shape.importBrep(os.path.join(HERE, 'out', f'spacer_nb{tag}.brep')).Solids(); nm = json.load(open(os.path.join(HERE, 'out', f'spacer_nb{tag}.json')))
out = []
for x, y, r, _ in EN.STUDS:
    if 'seamlock' in r: continue
    zt = EN.stud_top(r, x); row = dict(xy=(x, y), role=r, top=zt)
    for zn, (a, b) in dict(bottom=(SP.PT + 0.5, SP.PT + 13), mid=(SP.PT + 13, zt - 13), top=(zt - 13, zt - 0.5)).items():
        e = cq.Edge.makeLine(cq.Vector(x, y, a), cq.Vector(x, y, b)); best = (99.0, None, None)
        for (k, n), s in zip(nm, nb):
            if k != 'HARD' or n.startswith(('TC1', 'HW ')): continue
            bb = s.BoundingBox()
            if bb.xmax < x - 30 or bb.xmin > x + 30 or bb.ymax < y - 30 or bb.ymin > y + 30 or bb.zmax < a or bb.zmin > b: continue
            d = BRepExtrema_DistShapeShape(e.wrapped, s.wrapped)
            if d.IsDone() and d.Value() < best[0]:
                p = d.PointOnShape2(1); best = (round(d.Value(), 2), n, (round(p.X(), 1), round(p.Y(), 1), round(p.Z(), 1)))
        row[zn] = dict(r=best[0], by=best[1], at=best[2], max_d_at_0p5=round(2 * (best[0] - 0.5), 1))
    out.append(row); print(row, flush=True)
json.dump(out, open(os.path.join(HERE, 'out', f'spacer_free{tag}.json'), 'w'), indent=1)
