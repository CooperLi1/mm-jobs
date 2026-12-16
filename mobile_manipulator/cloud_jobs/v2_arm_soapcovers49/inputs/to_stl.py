import sys, os, cadquery as cq
src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
for n in ('CV5_L', 'CV5_R', 'CV4_out', 'CV4_in', 'CV4_top'):
    p = os.path.join(src, n + '.step')
    if not os.path.exists(p): print(n, 'NO STEP', flush=True); continue
    s = cq.importers.importStep(p).val()
    bb = s.BoundingBox()
    cq.exporters.export(cq.Workplane(obj=s), os.path.join(dst, n + '.stl'), tolerance=0.01, angularTolerance=0.1)
    print(n, 'solids', len(s.Solids()), 'valid', s.isValid(), 'cm3', round(s.Volume() / 1000, 2),
          'bbox', [round(v, 1) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)], 'stl bytes', os.path.getsize(os.path.join(dst, n + '.stl')), flush=True)
