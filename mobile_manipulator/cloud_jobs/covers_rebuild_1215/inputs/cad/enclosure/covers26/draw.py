"""Pictures of the parts: the built solids from out/*.npz when they exist, else a 2 mm voxel contour of the parametric parts. usage: draw.py MODULE|all  -> renders/*.png"""
import os, sys, importlib, gc, numpy as np, vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
from prims import Ext
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, 'renders'); os.makedirs(OUT, exist_ok=True)
COL = {'white': (.93, .93, .92), 'light grey': (.72, .74, .77), 'black': (.10, .10, .11), 'TPU': (.28, .29, .31), 'charcoal': (.22, .23, .24), '5052': (.62, .66, .70)}
def color(m): return next((c for k, c in COL.items() if k in m), (.8, .8, .8))
def voxel(n, h=2.0):
    b = np.array(n.bb); o = b[::2] - 1.5 * h; N = np.ceil((b[1::2] - o) / h).astype(int) + 3; V = np.zeros(N[::-1], np.uint8)
    x, y = o[0] + h * np.arange(N[0]), o[1] + h * np.arange(N[1]); X, Y = np.meshgrid(x, y); Q = np.empty((X.size, 3)); Q[:, 0], Q[:, 1] = X.ravel(), Y.ravel()
    for k in range(N[2]): Q[:, 2] = o[2] + h * k; V[k] = n.inside(Q.copy()).reshape(X.shape)
    im = vtk.vtkImageData(); im.SetDimensions(*[int(v) for v in N]); im.SetSpacing(h, h, h); im.SetOrigin(*o); a = numpy_to_vtk(V.ravel() * 255, deep=True); im.GetPointData().SetScalars(a)
    f = vtk.vtkFlyingEdges3D(); f.SetInputData(im); f.SetValue(0, 127); s = vtk.vtkWindowedSincPolyDataFilter(); s.SetInputConnection(f.GetOutputPort()); s.SetNumberOfIterations(12); s.SetPassBand(0.12); s.Update(); return s.GetOutput()
def poly(P, T):
    d = vtk.vtkPolyData(); p = vtk.vtkPoints(); p.SetData(numpy_to_vtk(np.asarray(P, np.float32), deep=True)); d.SetPoints(p); c = vtk.vtkCellArray()
    c.SetCells(len(T), numpy_to_vtkIdTypeArray(np.c_[np.full(len(T), 3), T].astype(np.int64).ravel(), deep=True)); d.SetPolys(c); return d
def actor(d, c, pos=(0, 0, 0)):
    n = vtk.vtkPolyDataNormals(); n.SetInputData(d); n.SetFeatureAngle(40); m = vtk.vtkPolyDataMapper(); m.SetInputConnection(n.GetOutputPort()); m.ScalarVisibilityOff(); a = vtk.vtkActor(); a.SetMapper(m); a.SetPosition(*pos)
    q = a.GetProperty(); q.SetColor(*c); q.SetAmbient(.28); q.SetDiffuse(.75); q.SetSpecular(.08); return a
def shot(A, name, d, size=(1300, 1000), zoom=1.35):
    r = vtk.vtkRenderer(); r.SetBackground(1, 1, 1); [r.AddActor(a) for a in A]; w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetSize(*size); w.SetMultiSamples(4); w.AddRenderer(r)
    c = r.GetActiveCamera(); f = np.array(r.ComputeVisiblePropBounds()).reshape(3, 2).mean(1); c.SetFocalPoint(*f); c.SetPosition(*(f + 3000 * np.array(d) / np.linalg.norm(d))); c.SetViewUp(0, 0, 1); c.SetViewAngle(22); r.ResetCamera(); c.Zoom(min(zoom, 1.15)); r.ResetCameraClippingRange()
    k = vtk.vtkLightKit(); k.AddLightsToRenderer(r); w.Render(); g = vtk.vtkWindowToImageFilter(); g.SetInput(w); g.ReadFrontBufferOff(); g.Update(); o = vtk.vtkPNGWriter(); o.SetFileName(os.path.join(OUT, name)); o.SetInputConnection(g.GetOutputPort()); o.Write(); w.Finalize()
def items(mod, dz=0.0):
    R = {}
    for k, v in importlib.import_module(mod).parts().items():
        f = os.path.join(H, 'out', f'm_{mod}_{k}.npz')
        if os.path.exists(f): z = np.load(f); R[k] = [(poly(z['P'], z['T']), color(v['mat']), (0, 0, dz))]; continue
        L = [poly(*v['s'].mesh)] if isinstance(v['s'], Ext) else [voxel(v['s'])]
        if 'extra' in v: L.append(voxel(v['extra']))
        R[k] = [(d, color(v['mat']), (0, 0, dz)) for d in L]
    return R
if __name__ == '__main__':
    mods = ['base', 'column', 'carriage'] if sys.argv[1] == 'all' else [sys.argv[1]]; I = {}
    for m in mods: I.update(items(m, 784.45 if m == 'carriage' else 0.0))
    A = lambda ks: [actor(*i) for k in ks for i in I[k]]
    tag = sys.argv[1]; V = dict(front=(1, .7, .45), rear=(-1, -.75, .5), below=(.6, -.8, -.6))
    for n, d in V.items(): shot(A(I), f'{tag}_{n}.png', d)
    if tag != 'all':
        for k in I:
            shot(A([k]), f'part_{k}_a.png', (1, .7, .6), (700, 560), 1.2); shot(A([k]), f'part_{k}_b.png', (-.8, -.9, -.7), (700, 560), 1.2)
