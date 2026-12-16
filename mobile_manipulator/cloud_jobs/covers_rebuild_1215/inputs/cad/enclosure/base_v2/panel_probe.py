"""2026-12-07 ledge agent: shape of side panel L/R, board-case sub-plate near the C3 spacer sites (section edges at a few z)."""
import os, sys, json
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ledge as L
ctx = [(n, s) for k, n, s in L.context() if k == 'HARD' and ('side_panel' in n or 'sub-plate' in n or 'hold-down_post' in n)]
for (sx, sy) in ((165, 200), (0, 200), (110, 165), (-165, 166)):
    for z in (60.0, 100.0, 200.0, 280.0):
        win = cq.Solid.makeBox(40, 40, 0.2, cq.Vector(sx - 20, sy - 20, z - 0.1))
        for n, s in ctx:
            c = s.intersect(win)
            if c.Volume() > 1e-3:
                b = c.BoundingBox(); print((sx, sy), z, n[:40], [round(q, 2) for q in (b.xmin, b.xmax, b.ymin, b.ymax)], len(c.Solids()),
                                         [[round(q, 1) for q in (so.BoundingBox().xmin, so.BoundingBox().xmax, so.BoundingBox().ymin, so.BoundingBox().ymax)] for so in c.Solids()], flush=True)
print('PANEL_DONE')
