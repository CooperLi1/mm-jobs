"""2026-12-07 ledge agent: after the rotated-spacer notch fix, re-run the pairwise band vs spacer / ledge overlaps only (from out/ledge/parts.brep)."""
import os, sys, json
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT = os.path.join(HERE, 'out', 'ledge')
sol = cq.Shape.importBrep(os.path.join(OUT, 'parts.brep')).Solids(); names = json.load(open(os.path.join(OUT, 'parts.json')))
P = dict(zip(names, sol)); rows = []
ks = list(P)
for i, a in enumerate(ks):
    for b in ks[i + 1:]:
        A, B = P[a].BoundingBox(), P[b].BoundingBox()
        if A.xmax < B.xmin or B.xmax < A.xmin or A.ymax < B.ymin or B.ymax < A.ymin or A.zmax < B.zmin or B.zmax < A.zmin: continue
        v = P[a].intersect(P[b]).Volume()
        if v > 0.01: rows.append((a, b, round(v, 3)))
print('PAIRWISE', rows, flush=True)
json.dump(rows, open(os.path.join(OUT, 'notch_chk.json'), 'w'))
