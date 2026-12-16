"""2026-12-06 one-off probe: what of the dome stands over the dome-rear nut slot (nut drop path)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq, band_screw as B
d = cq.importers.importStep(os.path.join(B.OUT, B.FILES['DM-L'])).val()
(sx0, sx1) = B.DR['slot_x']; y = B.DR['y']; w = B.DR['slot_w']
for z0, z1 in ((266.55, 270), (270, 280), (280, 300), (300, 320), (320, 400)):
    for xa, xb in ((sx0, sx1), (sx0 - 3, sx1 + 3)):
        b = B.box(xa, xb, y - w / 2, y + w / 2, z0, z1).val(); r = b.intersect(d)
        bb = r.BoundingBox() if r.Volume() > 1e-6 else None
        print(z0, z1, round(xa, 2), round(xb, 2), round(r.Volume(), 2), bb and [round(v, 2) for v in (bb.xmin, bb.xmax, bb.zmin, bb.zmax)])
# x of the dome inner wall face at y 130 for z 266 .. 400
for z in (268, 275, 285, 300, 330, 400, 480):
    xs = [x / 10 for x in range(-4040, -3700) if d.isInside(cq.Vector(x / 10, y, z))]
    print('z', z, 'solid x', (min(xs), max(xs)) if xs else None)
