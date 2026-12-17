# 2026-12-12: picture of one end-face label (A2 and L3) to check the text is readable and not mirrored.
import cadquery as cq, sliders as S
from cadquery import exporters
rows = S._rows(); lab = S.labels(rows)
for want in ('A2', 'L3'):
    for (rid, k), t in lab.items():
        if t != want: continue
        r = next(x for x in rows if x['id'] == rid)
        s, z0, z1, _ = S.slider_local(r, k, t); bb = s.BoundingBox()
        print(want, 'len', round(z1 - z0, 1), 'bbox', [round(v, 1) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)])
        for nm, d in (('zp', (0.35, -0.45, 1)), ('zm', (0.35, -0.45, -1))):
            exporters.export(cq.Workplane(obj=s), f'renders/endlabel_{want}_{nm}.svg', opt={'projectionDir': d, 'width': 700, 'height': 500, 'showAxes': False, 'showHidden': False})
