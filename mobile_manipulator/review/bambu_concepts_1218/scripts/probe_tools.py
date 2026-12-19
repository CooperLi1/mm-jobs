import numpy as np, vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
def poly(V, F):
    pd = vtk.vtkPolyData(); pts = vtk.vtkPoints(); pts.SetData(numpy_to_vtk(V.astype(float), deep=True)); pd.SetPoints(pts)
    ca = vtk.vtkCellArray(); ca.SetCells(len(F), numpy_to_vtkIdTypeArray(np.hstack([np.full((len(F), 1), 3), F]).astype(np.int64).ravel(), deep=True)); pd.SetPolys(ca); return pd
def polys_of(items, groups): return [poly(V, F) for n, g, V, F, oc in items if g in groups]
