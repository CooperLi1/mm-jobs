"""Small VTK offscreen renderer for the concept: smooth shading, no B-rep edges, light kit + SSAO, plain warm-white backdrop.
(Own scene builder: the cqw.render VTK path needs the VTK 9 ImportLegacyFormat fix found by the claw agent - same call used here.)"""
import numpy as np, vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
from PIL import Image
BG = (0.875, 0.872, 0.865)

def _poly(P, T):
    pts = vtk.vtkPoints(); pts.SetData(numpy_to_vtk(np.ascontiguousarray(P, dtype=np.float64), deep=True))
    cells = vtk.vtkCellArray()
    ids = np.hstack([np.full((len(T), 1), 3), T]).astype(np.int64).ravel()
    cells.ImportLegacyFormat(numpy_to_vtkIdTypeArray(ids, deep=True))
    pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells); return pd

def actor(P, T, color, opacity=1.0, spec=0.08, power=20, smooth=True, feature=42.0, unlit=False):
    pd = _poly(P, T)
    if smooth:
        cl = vtk.vtkCleanPolyData(); cl.SetInputData(pd); cl.ToleranceIsAbsoluteOn(); cl.SetAbsoluteTolerance(0.02)
        nf = vtk.vtkPolyDataNormals(); nf.SetInputConnection(cl.GetOutputPort()); nf.SetFeatureAngle(feature); nf.SplittingOn(); nf.ConsistencyOff(); nf.AutoOrientNormalsOff()
        m = vtk.vtkPolyDataMapper(); m.SetInputConnection(nf.GetOutputPort())
    else:
        m = vtk.vtkPolyDataMapper(); m.SetInputData(pd)
    m.ScalarVisibilityOff()
    a = vtk.vtkActor(); a.SetMapper(m); p = a.GetProperty(); p.SetColor(*color); p.SetOpacity(opacity)
    p.SetAmbient(0.34); p.SetDiffuse(0.74); p.SetSpecular(spec); p.SetSpecularPower(power)
    if unlit: p.LightingOff()
    return a

def shot(items, path, d, up=(0, 0, 1), persp=True, size=(1300, 1300), ss=2, zoom=1.0, ghost=False, ground=True, focus=None, fov=20.0):
    """items: list of dict(P, T, color, opacity?, spec?, power?). d = direction from the scene towards the camera."""
    ren = vtk.vtkRenderer(); ren.SetBackground(*BG)
    b = np.array([[np.inf] * 3, [-np.inf] * 3])
    for it in items:
        ren.AddActor(actor(it['P'], it['T'], it['color'], it.get('opacity', 1.0), it.get('spec', 0.08), it.get('power', 20)))
        b[0] = np.minimum(b[0], it['P'].min(0)); b[1] = np.maximum(b[1], it['P'].max(0))
    if ground:      # no ground plane (it only makes a horizon): a soft unlit contact-shadow blob (black, per-vertex alpha) instead
        n, rings = 72, [(0.50, 0.30), (0.78, 0.27), (0.93, 0.20), (1.04, 0.12), (1.18, 0.05), (1.45, 0.0)]
        t = np.linspace(0, 2 * np.pi, n, endpoint=False); gp = [[0, 0, 0.4]]; ga_ = [0.40]
        for s, al in rings:
            gp += [[440 * s * np.cos(a), 350 * s * np.sin(a), 0.4] for a in t]; ga_ += [al] * n
        gt = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)]
        for r in range(len(rings) - 1):
            o0, o1 = 1 + r * n, 1 + (r + 1) * n
            for i in range(n): j = (i + 1) % n; gt += [[o0 + i, o1 + i, o1 + j], [o0 + i, o1 + j, o0 + j]]
        pd = _poly(np.array(gp, float), np.array(gt)); rgba = np.zeros((len(gp), 4), np.uint8); rgba[:, :3] = 40; rgba[:, 3] = (np.array(ga_) * 255).astype(np.uint8)
        arr = numpy_to_vtk(rgba, deep=True); arr.SetName('c'); pd.GetPointData().SetScalars(arr)
        gm = vtk.vtkPolyDataMapper(); gm.SetInputData(pd); gm.SetColorModeToDirectScalars(); gm.ScalarVisibilityOn()
        ga = vtk.vtkActor(); ga.SetMapper(gm); ga.GetProperty().LightingOff(); ga.ForceTranslucentOn(); ren.AddActor(ga)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.AddRenderer(ren); w.SetSize(size[0] * ss, size[1] * ss)
    cam = ren.GetActiveCamera(); d = np.asarray(d, float); d /= np.linalg.norm(d)
    c = (b[0] + b[1]) / 2 if focus is None else np.asarray(focus, float)
    cam.SetFocalPoint(*c); cam.SetPosition(*(c + d * 5000)); cam.SetViewUp(*up)
    if persp: cam.SetViewAngle(fov)
    else: cam.ParallelProjectionOn()
    ren.ResetCamera(b[0][0], b[1][0], b[0][1], b[1][1], b[0][2], b[1][2]); cam.Zoom(zoom); 
    if focus is not None: pass
    ren.ResetCameraClippingRange()
    ren.RemoveAllLights(); kit = vtk.vtkLightKit(); kit.SetKeyLightIntensity(0.92); kit.SetKeyLightWarmth(0.55); kit.SetFillLightWarmth(0.45)
    kit.SetKeyLightAngle(48, 28); kit.SetKeyToFillRatio(2.4); kit.SetKeyToHeadRatio(5.0); kit.SetKeyToBackRatio(3.5); kit.AddLightsToRenderer(ren)
    if ghost:
        w.SetAlphaBitPlanes(1); w.SetMultiSamples(0); ren.SetUseDepthPeeling(1); ren.SetMaximumNumberOfPeels(12); ren.SetOcclusionRatio(0.0)
    else:
        w.SetMultiSamples(0); ren.UseSSAOOn(); ren.SetSSAORadius(90.0); ren.SetSSAOBias(4.0); ren.SetSSAOKernelSize(160); ren.SSAOBlurOn()
    w.Render()
    f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.ReadFrontBufferOff(); f.Update()
    wr = vtk.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(f.GetOutputPort()); wr.Write()
    if ss > 1: Image.open(path).resize(size, Image.LANCZOS).save(path)
    return path
