"""2nd Mac: what stands in the view volume of the two top cameras (column_v2 cam_keepout: lens cone + margins): every built cover, by boolean volume."""
import os, sys, cadquery as cq
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import column as C
K = C._col(); bad = 0
for w in ('top', 'rear'):
    k = K.cam_keepout(w).val()
    for f in sorted(os.listdir(os.path.join(H, 'out'))):
            if f.startswith(('x_', 'collar', 'shell', 'lid')) or not f.endswith('.step'): continue
            s = cq.importers.importStep(os.path.join(H, 'out', f)).val(); i = s.intersect(k); v = i.Volume()
            if v > 1.0: b = i.BoundingBox(); bad += 1; print(w, f, 'volume in view', round(v, 1), [round(t, 1) for t in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)], flush=True)
print('view: covers in a camera view', bad)
