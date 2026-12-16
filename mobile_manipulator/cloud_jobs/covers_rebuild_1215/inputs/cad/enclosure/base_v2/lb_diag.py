import os, sys, json, cadquery as cq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledge as L
P = L.load_parts(); ctx = L.context()
for k in ('LB-L', 'LB-R', 'LF', 'LS-L', 'LS-R'):
    a = P[k]
    for kind, n, s in ctx:
        v = L.vol(a, s)
        if v > 0.01:
            b = a.intersect(s).BoundingBox(); print(k, kind, n[:60], round(v, 1), [round(q, 1) for q in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)], flush=True)
    # dock shoe / screws near the bracket region: bbox of each
for kind, n, s in ctx:
    if 'dock' in n:
        b = s.BoundingBox()
        if b.xmin < -150 and b.xmax > -215: print('NEAR', n, [round(q, 1) for q in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)])
print('DIAG_DONE')
