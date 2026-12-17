"""Shared VTK helpers for the 12-17 visual review (read-only: builds no CAD, writes only PNG/JSON/logs)."""
import os, numpy as np, vtk

def poly_from_shape(shape, tol=0.1, ang=0.2):
    vs, ts = shape.tessellate(tol, ang)
    return poly_from_arrays(np.array([(v.x, v.y, v.z) for v in vs], float), np.array(ts, np.int64).reshape(-1, 3))

def poly_from_arrays(P, T):
    pts = vtk.vtkPoints()
    from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
    pts.SetData(numpy_to_vtk(np.ascontiguousarray(P, dtype=np.float64), deep=True))
    T = np.ascontiguousarray(T, dtype=np.int64)
    cells = vtk.vtkCellArray()
    if len(T):
        conn = np.hstack([np.full((len(T), 1), 3, np.int64), T]).ravel()
        cells.SetCells(len(T), numpy_to_vtkIdTypeArray(conn, deep=True))
    pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells); return pd

def edges_poly(shape, defl=0.05):
    """BRep edges as polylines (true topology: shows slivers, reliefs, notches)."""
    pts = vtk.vtkPoints(); lines = vtk.vtkCellArray()
    for e in shape.Edges():
        try:
            L = e.Length(); n = 2 if e.geomType() == 'LINE' else max(6, min(200, int(L / 0.3)))
            ps = [e.positionAt(t) for t in np.linspace(0, 1, n)]
        except Exception:
            continue
        ids = []
        for p in ps: ids.append(pts.InsertNextPoint(p.x, p.y, p.z))
        pl = vtk.vtkPolyLine(); pl.GetPointIds().SetNumberOfIds(len(ids))
        for i, k in enumerate(ids): pl.GetPointIds().SetId(i, k)
        lines.InsertNextCell(pl)
    pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetLines(lines); return pd

def transform(pd, M):
    t = vtk.vtkTransform(); m = vtk.vtkMatrix4x4()
    for i in range(4):
        for j in range(4): m.SetElement(i, j, float(M[i, j]))
    t.SetMatrix(m); f = vtk.vtkTransformPolyDataFilter(); f.SetTransform(t); f.SetInputData(pd); f.Update()
    out = vtk.vtkPolyData(); out.DeepCopy(f.GetOutput()); return out

class Scene:
    def __init__(self, size=(1600, 1200), feature_edges=False):
        self.ren = vtk.vtkRenderer(); self.ren.SetBackground(1, 1, 1); self.size = size; self.bnds = []
        self.w = vtk.vtkRenderWindow(); self.w.SetOffScreenRendering(1); self.w.SetSize(*size); self.w.AddRenderer(self.ren)
        self.fe = feature_edges
    def add(self, pd, col, opacity=1.0, edges=None, edge_col=(0.05, 0.05, 0.05), lw=1.4, feature=None):
        if pd is None or pd.GetNumberOfPoints() == 0: return
        nrm = vtk.vtkPolyDataNormals(); nrm.SetInputData(pd); nrm.SetFeatureAngle(35.0); nrm.SplittingOn(); nrm.ConsistencyOn()
        mp = vtk.vtkPolyDataMapper(); mp.SetInputConnection(nrm.GetOutputPort()); mp.ScalarVisibilityOff()
        mp.SetResolveCoincidentTopologyToPolygonOffset()
        ac = vtk.vtkActor(); ac.SetMapper(mp); self.last = [ac]; pr = ac.GetProperty(); pr.SetColor(*col); pr.SetAmbient(0.3); pr.SetDiffuse(0.7); pr.SetSpecular(0.05); pr.SetOpacity(opacity)
        self.ren.AddActor(ac); self.bnds.append(pd.GetBounds())
        if edges is not None: self.add_lines(edges, edge_col, lw)
        if (self.fe if feature is None else feature):
            fe = vtk.vtkFeatureEdges(); fe.SetInputData(pd); fe.SetFeatureAngle(35.0); fe.BoundaryEdgesOn(); fe.FeatureEdgesOn(); fe.ManifoldEdgesOff(); fe.NonManifoldEdgesOff(); fe.Update()
            self.add_lines(fe.GetOutput(), (0.15, 0.15, 0.17), 1.0)
        return list(self.last)
    def add_lines(self, pd, col, lw):
        m = vtk.vtkPolyDataMapper(); m.SetInputData(pd); m.ScalarVisibilityOff()
        a = vtk.vtkActor(); a.SetMapper(m); a.GetProperty().SetColor(*col); a.GetProperty().SetLineWidth(lw); a.GetProperty().SetAmbient(1); a.GetProperty().SetDiffuse(0)
        self.ren.AddActor(a); getattr(self, 'last', []).append(a)
    def shot(self, d, path, focal=None, scale=None, up=None, bounds=None, margin=1.08, label=None):
        d = np.asarray(d, float); d = d / np.linalg.norm(d)
        if up is None: up = (0, 0, 1) if abs(d[2]) < 0.95 else (1, 0, 0)
        if focal is None or scale is None:
            b = np.array(bounds if bounds is not None else self.ren.ComputeVisiblePropBounds())
            if b.ndim == 1: b = b[None]
            lo = np.array([b[:, 0].min(), b[:, 2].min(), b[:, 4].min()]); hi = np.array([b[:, 1].max(), b[:, 3].max(), b[:, 5].max()])
            u = np.asarray(up, float); rt = np.cross(u, d); rt /= np.linalg.norm(rt); u2 = np.cross(d, rt)
            C = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]) - (lo + hi) / 2
            if focal is None: focal = (lo + hi) / 2
            if scale is None: scale = max(np.abs(C @ u2).max(), np.abs(C @ rt).max() * self.size[1] / self.size[0]) * margin
        cam = self.ren.GetActiveCamera(); cam.ParallelProjectionOn(); f = np.asarray(focal, float)
        cam.SetFocalPoint(*f); cam.SetPosition(*(f + 5000.0 * d)); cam.SetViewUp(*up); cam.SetParallelScale(float(scale)); self.ren.ResetCameraClippingRange()
        self.ren.RemoveAllLights(); lt = vtk.vtkLight(); lt.SetLightTypeToCameraLight(); lt.SetPosition(0.3, 0.6, 1.0); self.ren.AddLight(lt)
        lt2 = vtk.vtkLight(); lt2.SetLightTypeToCameraLight(); lt2.SetPosition(-0.5, -0.3, 0.6); lt2.SetIntensity(0.35); self.ren.AddLight(lt2)
        txt = None
        if label:
            txt = vtk.vtkTextActor(); txt.SetInput(label); txt.GetTextProperty().SetFontSize(22); txt.GetTextProperty().SetColor(0.1, 0.1, 0.4); txt.SetPosition(10, 10); self.ren.AddActor2D(txt)
        self.w.Render(); wi = vtk.vtkWindowToImageFilter(); wi.SetInput(self.w); wi.ReadFrontBufferOff(); wi.Update()
        wr = vtk.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(wi.GetOutputPort()); wr.Write()
        if txt is not None: self.ren.RemoveActor2D(txt)
        print('wrote', path, flush=True)

def sheets(paths, out_prefix, cols=3, rows=2, tile=(800, 600)):
    """contact sheets of the given PNGs, each tile labelled with its file name"""
    from PIL import Image, ImageDraw
    n = cols * rows; outs = []
    for k in range(0, len(paths), n):
        sh = Image.new('RGB', (cols * tile[0], rows * tile[1]), 'white'); dr = ImageDraw.Draw(sh)
        for i, p in enumerate(paths[k:k + n]):
            try: im = Image.open(p).convert('RGB')
            except Exception: continue
            im.thumbnail(tile); x, y = (i % cols) * tile[0], (i // cols) * tile[1]; sh.paste(im, (x, y))
            dr.rectangle([x, y, x + tile[0] - 1, y + tile[1] - 1], outline=(180, 180, 180)); dr.text((x + 6, y + 4), os.path.basename(p), fill=(200, 0, 0))
        o = '%s_%02d.png' % (out_prefix, k // n + 1); sh.save(o); outs.append(o)
    return outs
