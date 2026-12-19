"""rev6n: one handle with the hand envelope (translucent), before / after the C swap. argv: tag C_SIDE -> out/handle_<tag>_<view>.png"""
import os, sys
tag, side = sys.argv[1], int(sys.argv[2]); sys.argv = sys.argv[:1]
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import leader_arm as LA
LA.C_SIDE = side; LA.LAP_Y = tuple(side * y for y in LA.LAP_Y0)
import vtkmodules.all as vtk
from vtkmodules.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
import numpy as np
def actor(sh, col, op=1.0):
    V, F = sh.tessellate(0.1, 0.15); V = np.array([[v.x, v.y, v.z] for v in V]); F = np.array(F)
    pd = vtk.vtkPolyData(); p = vtk.vtkPoints(); p.SetData(numpy_to_vtk(V, deep=True)); pd.SetPoints(p)
    ca = vtk.vtkCellArray(); ca.SetCells(len(F), numpy_to_vtkIdTypeArray(np.hstack([np.full((len(F), 1), 3), F]).astype(np.int64).ravel(), deep=True)); pd.SetPolys(ca)
    n = vtk.vtkPolyDataNormals(); n.SetInputData(pd); n.SetFeatureAngle(28); n.SplittingOn()
    m = vtk.vtkPolyDataMapper(); m.SetInputConnection(n.GetOutputPort()); m.ScalarVisibilityOff(); a = vtk.vtkActor(); a.SetMapper(m)
    q = a.GetProperty(); q.SetColor(*col); q.SetOpacity(op); q.SetAmbient(0.25); q.SetDiffuse(0.75); return a
P = LA.handle_parts()
A = []
for k, v in P.items():
    if k == 'handle_hand_env': A.append(actor(v, (0.95, 0.72, 0.55), 0.35))
    elif 'nunchuk' in k: A.append(actor(v, (0.93, 0.93, 0.91)))
    elif k in ('handle_cbody', '_handle_frame'): A.append(actor(v, (0.16, 0.36, 0.85)))
    elif k == 'handle_clamp': A.append(actor(v, (0.95, 0.55, 0.12)))
    else: A.append(actor(v, (0.6, 0.6, 0.62)))
for nm, d, up in (('back', (-1.0, 0.0, 0.15), (0, 0, 1)), ('iso', (-0.7, 1.0, 0.5), (0, 0, 1)), ('top', (0.0, 0, 1), (1, 0, 0))):
    R = vtk.vtkRenderer(); R.SetBackground(1, 1, 1); [R.AddActor(a) for a in A]
    lk = vtk.vtkLightKit(); lk.AddLightsToRenderer(R)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetSize(1200, 1000); w.AddRenderer(R)
    c = R.GetActiveCamera(); c.SetFocalPoint(0, 0, 0); c.SetPosition(*d); c.SetViewUp(*up); R.ResetCamera(); c.Zoom(1.3); R.ResetCameraClippingRange(); w.Render()
    g = vtk.vtkWindowToImageFilter(); g.SetInput(w); pw = vtk.vtkPNGWriter(); pw.SetFileName(os.path.join(HERE, 'out', 'handle_%s_%s.png' % (tag, nm))); pw.SetInputConnection(g.GetOutputPort()); pw.Write()
print('ok', tag)
