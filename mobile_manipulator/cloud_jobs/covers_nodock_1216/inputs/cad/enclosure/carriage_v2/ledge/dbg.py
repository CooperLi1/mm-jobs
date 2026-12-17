import os, sys, numpy as np
sys.argv = ['x', 'dbg']; os.environ['WHAT'] = 'none'
exec(open('ledge/look1.py').read())
import vtk
from vtk.util.numpy_support import vtk_to_numpy
Tm = LT[LMOV]; Sm = LS[LMOV]; print('moving tris', len(Tm), 'bodies', len(np.unique(Sm)), 'LS len', len(LS), 'LT', len(LT))
import vtk.util.numpy_support
ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1)
for bi in np.unique(Sm)[:400]:
    q = int(bi) + 1; ren.AddActor(id_actor(LP, Tm[Sm == bi], ((q % 256) / 255.0, (q // 256) / 255.0, 0.0)))
w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.AddRenderer(ren); w.SetSize(400, 400); w.SetMultiSamples(0)
cam = ren.GetActiveCamera(); cam.ParallelProjectionOn(); c = np.array([250.0, 0.0, -90.0]); d = np.array([0.3, 0.5, -0.8]); d /= np.linalg.norm(d)
cam.SetFocalPoint(*c); cam.SetPosition(*(c + d * 3000)); cam.SetViewUp(0, 0, 1); cam.SetParallelScale(360.0); ren.ResetCameraClippingRange()
w.Render(); f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.SetInputBufferTypeToRGB(); f.ReadFrontBufferOff(); f.Update()
im = vtk_to_numpy(f.GetOutput().GetPointData().GetScalars()); print(f.GetOutput().GetDimensions(), im.shape, np.unique(im, axis=0)[:10], len(np.unique(im, axis=0)))
print('LP range', LP.min(0), LP.max(0))
