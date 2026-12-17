"""2026-12-07 ledge agent: where does BR-L hit 'base' when slid +y (check: d 35 -> 309 mm3, d 60 / 110 free)? Clash bbox per step + per base solid."""
import os, sys, json
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ledge as L
P = L.load_parts(); ctx = [(n, s) for k, n, s in L.context() if k == 'HARD']
out = []
for kk in ('BR-L', 'BR-R'):
  br = P[kk]; sy = 1 if kk.endswith('L') else -1
  for d in (5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.0, 50.0, 60.0, 80.0, 110.0, 150.0):
    s_ = br.translate(cq.Vector(0, sy * d, 0))
    for i, (n, o) in enumerate(ctx):
        v = L.vol(s_, o)
        if v > 0.01:
            c = s_.intersect(o); b = c.BoundingBox(); ob = o.BoundingBox()
            out.append(dict(seg=kk, other=n[:40], d=d, i=i, vol=round(v, 2), clash=[round(q, 1) for q in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)],
                            obj=[round(q, 1) for q in (ob.xmin, ob.xmax, ob.ymin, ob.ymax, ob.zmin, ob.zmax)]))
            print(out[-1], flush=True)
json.dump(out, open(os.path.join(L.OUT, 'br_slide_probe.json'), 'w')); print('PROBE_DONE', flush=True)
