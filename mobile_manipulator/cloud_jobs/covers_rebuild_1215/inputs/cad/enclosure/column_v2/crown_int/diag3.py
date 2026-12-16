import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ci_r2 as M, cadquery as cq
P, S = M.parts(); cr = M.crown_new().val()
for a, b in (('cup', cr), ('cup', 'driver')):
    A_ = M.sh(P[a]); B_ = M.sh(P[b]) if isinstance(b, str) else b
    i = A_.intersect(B_)
    for s in i.Solids(): c = s.Center(); bb = s.BoundingBox(); print(a, b if isinstance(b, str) else 'crown', round(s.Volume(), 3), (round(c.x, 2), round(c.y, 2), round(c.z, 2)), [round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)])
b = M.sh(P['driver']).BoundingBox(); print('driver bbox', [round(v, 2) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)])
print('crown inside -149.2 at z 1300 x 0:', cr.isInside(cq.Vector(30, -149.2, 1300), 1e-4), ' -148.5:', cr.isInside(cq.Vector(30, -148.5, 1300), 1e-4))
