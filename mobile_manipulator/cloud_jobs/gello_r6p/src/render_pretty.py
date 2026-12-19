"""Smooth-shaded pictures of the leader arm (vtk, offscreen). python render_pretty.py <tag> [poses...] -> out/pretty_<tag>_<pose>_<view>.png"""
import os, sys
tag = sys.argv[1]; poses = sys.argv[2:] or ['ready', 'park']; sys.argv = sys.argv[:1]
import leader_arm as LA
import cadquery as cq
import vtkmodules.all as vtk
from vtkmodules.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
import numpy as np
def actor(sh, col):
    V, F = sh.tessellate(0.08, 0.12); V = np.array([[v.x, v.y, v.z] for v in V]); F = np.array(F)
    pd = vtk.vtkPolyData(); p = vtk.vtkPoints(); p.SetData(numpy_to_vtk(V, deep=True)); pd.SetPoints(p)
    ca = vtk.vtkCellArray(); ca.SetCells(len(F), numpy_to_vtkIdTypeArray(np.hstack([np.full((len(F), 1), 3), F]).astype(np.int64).ravel(), deep=True)); pd.SetPolys(ca)
    cl = vtk.vtkCleanPolyData(); cl.SetInputData(pd); cl.SetAbsoluteTolerance(1e-4); cl.ToleranceIsAbsoluteOn()
    n = vtk.vtkPolyDataNormals(); n.SetInputConnection(cl.GetOutputPort()); n.SetFeatureAngle(28); n.SplittingOn(); n.ConsistencyOn()
    m = vtk.vtkPolyDataMapper(); m.SetInputConnection(n.GetOutputPort()); m.ScalarVisibilityOff(); a = vtk.vtkActor(); a.SetMapper(m)
    q = a.GetProperty(); q.SetColor(*col); q.SetInterpolationToPhong(); q.SetAmbient(0.22); q.SetDiffuse(0.75); q.SetSpecular(0.18); q.SetSpecularPower(25); return a
BLACK, SILVER = (0x2B / 255, 0x2B / 255, 0x2D / 255), (0x9B / 255, 0x9E / 255, 0xA0 / 255)   # user 12-18: PLA Matte Charcoal 11101 / Ash Gray 11102
def colour(k, li):
    if 'nunchuk' in k: return (0.93, 0.93, 0.91)
    if 'board' in k: return (0.1, 0.45, 0.2)
    if 'magnet_cap' not in k and any(t in k for t in ('bolt', 'washer', 'nyloc', 'm3', 'm2', 'm5', 'bearing', 'nut', 'magnet', 'felt', 'setscrew')): return (0.72, 0.72, 0.75)
    if any(t in k for t in ('cover', 'magnet_cap', 'outer_spacer')): return SILVER       # encoder pods
    return BLACK                                                                          # links, handle, clamp, rest stand
def shot(acts, name, d, up=(0, 0, 1), zoom=1.45, size=(1800, 1300)):
    R = vtk.vtkRenderer(); R.SetBackground(1, 1, 1); [R.AddActor(a) for a in acts]
    lk = vtk.vtkLightKit(); lk.AddLightsToRenderer(R)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetSize(*size); w.SetMultiSamples(8); w.AddRenderer(R)
    c = R.GetActiveCamera(); c.SetFocalPoint(0, 0, 0); c.SetPosition(*d); c.SetViewUp(*up); c.SetViewAngle(18); R.ResetCamera(); c.Zoom(zoom); R.ResetCameraClippingRange(); w.Render()
    g = vtk.vtkWindowToImageFilter(); g.SetInput(w); g.ReadFrontBufferOff(); p = vtk.vtkPNGWriter(); p.SetFileName(os.path.join(LA.OUT, 'pretty_%s_%s.png' % (tag, name))); p.SetInputConnection(g.GetOutputPort()); p.Write()
for pose in poses:
    sys.argv = [sys.argv[0], pose]; placed = LA.main(); print(pose, LA.ROUND, flush=True)
    A = {k: actor(s, colour(k, li)) for k, (s, li) in placed.items() if 'washer' not in k}
    shot(A.values(), pose + '_iso', (1, -1.7, 0.75)); shot(A.values(), pose + '_back', (-1.1, 1.6, 0.8)); shot(A.values(), pose + '_side', (0, -1, 0))
    if pose == 'ready':
        for nm, t in (('base', (0, 1)), ('wrist', (3, 4, 5)), ('handle', (5, 6))):
            S = [A[k] for k, (s, li) in placed.items() if li in t and k in A and not (li == 3 and 'J4' not in k and 'beam' not in k)]
            shot(S, 'ready_' + nm, (1, -1.5, 0.7), zoom=1.3)
print('done')
