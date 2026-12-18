"""Read-only dimensional audit of the KiCad assembly, using Open Cascade."""
from math import hypot, isclose

from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer

reader = STEPControl_Reader()
assert reader.ReadFile('joint_chain.step') == IFSelect_RetDone
assert reader.TransferRoots()
solids = TopExp_Explorer(reader.OneShape(), TopAbs_SOLID)
bounds = []
while solids.More():
    shape = solids.Current()
    assert BRepCheck_Analyzer(shape).IsValid()
    box = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape, box)
    bounds.append(tuple(round(t, 4) for t in box.Get()))
    solids.Next()
assert len(bounds) == 14
board, = [b for b in bounds if b[3] - b[0] > 30]
assert board[:2] == (-15.5, -11.5) and board[3:5] == (15.5, 11.5)
print('STEP, 14 valid solids. Substrate bounds', board)
bounds.remove(board)
front = min(b[2] for b in bounds)
assert front >= board[5]
print('Component seating plane', front)
headers = [b for b in bounds if b[0] < -15 or b[3] > 15]
assert len(headers) == 2
for b, sign in zip(sorted(headers), (-1, 1)):
    x0, y0, z0, x1, y1, z1 = b
    assert (x0, x1) == tuple(sorted((sign*10.55, sign*15.5)))
    assert (y0, y1) == (-3, 3) and isclose(z1-front, 2.96, abs_tol=0.001)
    print('Header', b)
gaps = [hypot(max(0, x0-x, x-x1), max(0, y0-y, y-y1)) - 2.25
        for x0, y0, _, x1, y1, _ in bounds for x, y in [(-13.5, -8.5), (13.5, -8.5)]]
assert min(gaps) > 0
print(f'Minimum part box to screw head gap {min(gaps):.3f} mm')
u1, = [b for b in bounds if b[0] < 0 < b[3] and b[1] < 0 < b[4]]
assert isclose((u1[0]+u1[3])/2, 0.12) and isclose((u1[1]+u1[4])/2, 0.4)
print('Generic U1 model bounds', u1)
