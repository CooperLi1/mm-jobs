"""2026-12-07 ledge agent: what BR-L material sits inboard of the rear wall near y 100 (the bit that hits the rear wheel bracket on the +y slide)?"""
import os, sys, cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
br = cq.importers.importStep(os.path.join(HERE, 'out', 'ledge', 'BR_L_band_rear_corner.step')).val()
for y0, y1 in ((60, 95), (95, 110), (110, 140)):
    for z0, z1 in ((25, 60), (60, 130), (130, 260)):
        c = br.intersect(cq.Solid.makeBox(9.5, y1 - y0, z1 - z0, cq.Vector(-399.5, y0, z0)))
        v = c.Volume()
        if v > 0.01: b = c.BoundingBox(); print(y0, y1, z0, z1, round(v, 1), [round(q, 2) for q in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)], flush=True)
print('RIB_DONE')
