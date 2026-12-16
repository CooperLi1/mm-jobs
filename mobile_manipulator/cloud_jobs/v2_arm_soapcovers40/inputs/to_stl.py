import sys, os, cadquery as cq
src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
for n in [n_ for n_ in ('CV2_out', 'CV2_in', 'CV1_hub', 'CV1_front', 'CV1_rear', 'CV1_cheek', 'CV2_knuckle') if os.path.exists(os.path.join(src, n_ + '.step')) or print('MISSING', n_)]:
    s = cq.importers.importStep(os.path.join(src, n + '.step')).val()
    bb = s.BoundingBox()
    cq.exporters.export(cq.Workplane(obj=s), os.path.join(dst, n + '.stl'), tolerance=0.01, angularTolerance=0.1)
    print(n, 'solids', len(s.Solids()), 'valid', s.isValid(), 'cm3', round(s.Volume() / 1000, 2),
          'bbox', [round(v, 1) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)], 'stl bytes', os.path.getsize(os.path.join(dst, n + '.stl')), flush=True)
