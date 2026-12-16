import sys; sys.path.insert(0,'/Users/yl526/helpfulcad/mobile_manipulator/cad/enclosure/carriage_v2'); sys.path.insert(0,'/Users/yl526/helpfulcad/mobile_manipulator/cad/enclosure/carriage_v2/ledge')
import lead_plate as L, sleeve2 as S, g2 as G
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
col = S.h0_collar(); dx = L.BC_X - G.ARM_MODULE['g0']['xy'][0]; dy = L.BC_Y - G.ARM_MODULE['g0']['xy'][1]
c = col['a'].union(col['b']).intersect(S.box(0,500,0,200,-50,50)).translate((dx,dy,0))
bb = c.val().BoundingBox(); print('collar bbox', bb.xmin,bb.xmax,bb.ymin,bb.ymax,bb.zmin,bb.zmax, 'H0', L.H0)
for nm, w in zip(('a','b'), L.tower_halves()):
    d = BRepExtrema_DistShapeShape(w.val().wrapped, c.val().wrapped); d.Perform()
    p, q = d.PointOnShape1(1), d.PointOnShape2(1); print(nm, round(d.Value(),3), (round(p.X(),2),round(p.Y(),2),round(p.Z(),2)), (round(q.X(),2),round(q.Y(),2),round(q.Z(),2)))
