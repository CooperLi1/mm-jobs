"""2026-12-08 final-check agent: where does BR-R hit the BAT+/BAT- routed wires on its -y removal slide (slides.json)? -> out/ledge/br_wire_probe.json"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cadquery as cq
import ledge as L, harness_ctx as HC
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
P = L.load_parts(); br = P['BR-R']
W = [(n, s) for k, n, s in HC.routed() if 'BAT+' in n or 'BAT-' in n]
res = []
for n, s in W:
    b = s.BoundingBox(); d = BRepExtrema_DistShapeShape(br.wrapped, s.wrapped); d.Perform()
    row = dict(wire=n, bbox=[round(v, 1) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)], static_gap=round(d.Value(), 2), hits=[])
    for t in (10.0, 20.0, 35.0, 60.0, 110.0):
        m = br.translate(cq.Vector(0, -t, 0))
        try: q = m.intersect(s)
        except Exception: continue
        if q.Volume() > 0.01:
            qb = q.BoundingBox(); row['hits'].append(dict(d=t, vol=round(q.Volume(), 2), bbox_moved=[round(v, 1) for v in (qb.xmin, qb.xmax, qb.ymin, qb.ymax, qb.zmin, qb.zmax)],
                                                    bbox_on_BR_at_rest=[round(v, 1) for v in (qb.xmin, qb.xmax, qb.ymin + t, qb.ymax + t, qb.zmin, qb.zmax)]))
    res.append(row); print(row, flush=True)
bb = br.BoundingBox(); print('BR-R bbox', [round(v, 1) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)])
json.dump(res, open(os.path.join(L.OUT, 'br_wire_probe.json'), 'w'), indent=1); print('PROBE_DONE', flush=True)
