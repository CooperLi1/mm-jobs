"""Headless multi-view PNG renders for reviewers (no GUI): VTK offscreen (z-buffer + B-rep edges), PIL painter fallback.

    sheet = views(shape_or_parts, 'out/part', sections=[((0,0,0), 'Y')])   # -> out/part-sheet.png (+ one PNG per view)
Views: iso (from +X -Y +Z), front (from -Y, Z up), top (from +Z, Y up), right (from +X, Z up), bottom, back, plus section
views (part cut at a plane, looking at the cut face, cut faces in red). Each tile is labelled with the view and bbox size.
"""
import math, os, time
import numpy as np
import cadquery as cq
from .sel import vec

VIEWS = {'iso': ((1, -1, 1), (0, 0, 1)), 'front': ((0, -1, 0), (0, 0, 1)), 'top': ((0, 0, 1), (0, 1, 0)),
         'right': ((1, 0, 0), (0, 0, 1)), 'back': ((0, 1, 0), (0, 0, 1)), 'bottom': ((0, 0, -1), (0, 1, 0)),
         'left': ((-1, 0, 0), (0, 0, 1)), 'iso_back': ((-1, 1, 1), (0, 0, 1)),
         'iso_below': ((1, -1, -1), (0, 0, 1)), 'iso_back_below': ((-1, 1, -1), (0, 0, 1))}
PALETTE = [(0.82, 0.85, 0.92), (0.95, 0.75, 0.45), (0.55, 0.78, 0.55), (0.75, 0.6, 0.85), (0.5, 0.75, 0.9), (0.9, 0.55, 0.55)]
CUT = (0.85, 0.2, 0.2)

def _norm(v): v = np.asarray(v, float); return v / np.linalg.norm(v)

class _quiet_fd2:
    """Silence the C-level stderr while VTK opens its offscreen window: in a forked child on macOS, Cocoa prints one
    harmless 'NSXPCSharedListener ... Connection invalid' line there. Python exceptions still propagate."""
    def __enter__(self):
        import sys
        try: sys.stderr.flush(); self.saved = os.dup(2); self.null = os.open(os.devnull, os.O_WRONLY); os.dup2(self.null, 2)
        except OSError: self.saved = None
        return self
    def __exit__(self, *a):
        if self.saved is not None: os.dup2(self.saved, 2); os.close(self.saved); os.close(self.null)

ANG = 0.1      # angular deflection (rad) of the render mesh (was 0.3: curved faces showed as facets, 'gear teeth'); set
               # cqw.render.ANG = 0.05 for presentation renders (2026-11-07, mixer v6)

def _tris(shape, tol, plane=None):
    """(P (n,3), T (m,3), cut flag per triangle) for all faces; cut = face lies on the section plane."""
    from .checks import face_meshes
    Ps, Ts, cut, off = [], [], [], 0
    for f, P, T in face_meshes(shape, tol, ANG):
        Ps.append(P); Ts.append(T + off); off += len(P)
        oncut = plane is not None and f.geomType() == 'PLANE' and np.abs((P - plane[0]) @ plane[1]).max() < 1e-4
        cut += [oncut] * len(T)
    return np.concatenate(Ps), np.concatenate(Ts), np.array(cut)

def _edges(shape, tol):
    out = []
    for e in shape.Edges():
        n = 2 if e.geomType() == 'LINE' else max(8, min(96, int(e.Length() / max(tol * 20, 0.3))))
        try: out.append(np.array([p.toTuple() for p in e.positions(np.linspace(0, 1, n))]))
        except Exception: pass
    return out

def _cut(shape, origin, normal):
    """Keep the half with (p - origin).n <= 0."""
    # 2026-11-30 fix: centre the cutting box on the shape (projected onto the plane), not on the plane origin; before, a small
    # part far from the origin (e.g. a screw at x -32) fell outside the box and was drawn uncut on the removed side.
    bb = shape.BoundingBox(); n = _norm(normal); o = np.asarray(origin, float)
    bc = np.array([bb.center.x, bb.center.y, bb.center.z]); L = 4 * bb.DiagonalLength + 4 * abs(float(np.dot(bc - o, n))) + 1.0
    c = bc - n * float(np.dot(bc - o, n)) + n * L / 2
    box = cq.Solid.makeBox(L, L, L, cq.Vector(*(c - np.array([L / 2] * 3))))
    return shape.cut(box)

# ------------------------------------------------------------------ VTK backend
def _vtk_scene(items, size):
    import vtk
    from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1)
    for P, T, colors, E in items:
        pts = vtk.vtkPoints(); pts.SetData(numpy_to_vtk(P.astype(np.float64), deep=True))
        cells = vtk.vtkCellArray()
        T64 = np.ascontiguousarray(np.asarray(T, dtype=np.int64))
        try:    # VTK >= 9: SetData(offsets, connectivity); the old one-argument legacy form raises TypeError in VTK 9.6 (it silently sent every render to the PIL painter)
            cells.SetData(numpy_to_vtkIdTypeArray(np.arange(0, 3 * len(T64) + 1, 3, dtype=np.int64), deep=True), numpy_to_vtkIdTypeArray(T64.ravel(), deep=True))
        except TypeError:
            ids = np.hstack([np.full((len(T64), 1), 3), T64]).astype(np.int64).ravel(); cells.SetCells(len(T64), numpy_to_vtkIdTypeArray(ids, deep=True))
        pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells)
        col = numpy_to_vtk((np.asarray(colors) * 255).astype(np.uint8), deep=True); col.SetName('c'); pd.GetCellData().SetScalars(col)
        nf = vtk.vtkPolyDataNormals(); nf.SetInputData(pd); nf.ComputeCellNormalsOn(); nf.SplittingOn(); nf.SetFeatureAngle(30)
        m = vtk.vtkPolyDataMapper(); m.SetInputConnection(nf.GetOutputPort()); m.SetScalarModeToUseCellData()
        m.SetResolveCoincidentTopologyToPolygonOffset(); m.SetRelativeCoincidentTopologyPolygonOffsetParameters(1, 1)
        a = vtk.vtkActor(); a.SetMapper(m); a.GetProperty().SetAmbient(0.4); a.GetProperty().SetDiffuse(0.65); ren.AddActor(a)
        if E:
            lp = vtk.vtkPoints(); la = vtk.vtkCellArray(); k = 0
            allp = np.concatenate(E); lp.SetData(numpy_to_vtk(allp.astype(np.float64), deep=True))
            for e in E:
                la.InsertNextCell(len(e))
                for i in range(len(e)): la.InsertCellPoint(k + i)
                k += len(e)
            lpd = vtk.vtkPolyData(); lpd.SetPoints(lp); lpd.SetLines(la)
            lm = vtk.vtkPolyDataMapper(); lm.SetInputData(lpd)
            la_ = vtk.vtkActor(); la_.SetMapper(lm); la_.GetProperty().SetColor(0.1, 0.1, 0.12); la_.GetProperty().SetLineWidth(1.4)
            la_.GetProperty().LightingOff(); ren.AddActor(la_)
    with _quiet_fd2():
        w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.AddRenderer(ren); w.SetSize(*size); w.SetMultiSamples(4)
    return vtk, ren, w

def _vtk_shot(vtk, ren, w, d, up, path):
    cam = ren.GetActiveCamera(); cam.ParallelProjectionOn()
    cam.SetFocalPoint(0, 0, 0); cam.SetPosition(*_norm(d)); cam.SetViewUp(*up)
    ren.ResetCamera(); cam.Zoom(1.08); ren.ResetCameraClippingRange()
    light = vtk.vtkLight(); light.SetLightTypeToCameraLight(); light.SetPosition(0.3, 0.6, 1); ren.RemoveAllLights(); ren.AddLight(light)
    with _quiet_fd2(): w.Render()
    f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.ReadFrontBufferOff(); f.Update()
    wr = vtk.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(f.GetOutputPort()); wr.Write()

# ------------------------------------------------------------------ PIL painter fallback
def _pil_shot(items, d, up, size, path):
    from PIL import Image, ImageDraw
    c = _norm(d); upv = _norm(up); r = np.cross(upv, c); r = r / np.linalg.norm(r); u = np.cross(c, r)
    prims = []
    allP = np.concatenate([it[0] for it in items]); pr = np.c_[allP @ r, allP @ u]
    lo, hi = pr.min(0), pr.max(0); s = 0.9 * min(size[0] / max(hi[0] - lo[0], 1e-9), size[1] / max(hi[1] - lo[1], 1e-9))
    mid = (lo + hi) / 2; scr = lambda Q: np.c_[(Q @ r - mid[0]) * s + size[0] / 2, size[1] / 2 - (Q @ u - mid[1]) * s]
    span = float((allP @ c).max() - (allP @ c).min()) or 1
    for P, T, colors, E in items:
        tri = P[T]; n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-15
        vis = n @ c > 0; sh = 0.3 + 0.7 * np.clip(n @ _norm(c + 0.3 * upv), 0, 1)
        S = scr(tri.reshape(-1, 3)).reshape(-1, 3, 2); dep = (tri @ c).mean(1)
        for i in np.where(vis)[0]:
            prims.append((dep[i], 0, [tuple(x) for x in S[i]], tuple(int(255 * min(1, k * sh[i])) for k in colors[i])))
        for e in E:
            Se = scr(e); de = e @ c
            for j in range(len(e) - 1): prims.append(((de[j] + de[j + 1]) / 2 + 0.004 * span, 1, [tuple(Se[j]), tuple(Se[j + 1])], (25, 25, 30)))
    img = Image.new('RGB', size, 'white'); dr = ImageDraw.Draw(img)
    for _, kind, pts, col in sorted(prims, key=lambda p: p[0]):
        if kind == 0: dr.polygon(pts, fill=col)
        else: dr.line(pts, fill=col, width=1)
    img.save(path)

# ------------------------------------------------------------------ public
def views(parts, out, names=('iso', 'front', 'top', 'right'), sections=(), size=(640, 480), tol=0.05, backend='auto', title=None):
    """parts: shape or {name: shape} or {name: (shape, rgb)}. sections: [(origin, normal), ...].
    Writes <out>-<view>.png and a labelled contact sheet <out>-sheet.png; returns {'sheet': path, 'views': {...}, 'ms': ...}."""
    from PIL import Image, ImageDraw
    t0 = time.perf_counter()
    if not isinstance(parts, dict): parts = {'part': parts}
    parts = {k: (v if isinstance(v, tuple) else (v, PALETTE[i % len(PALETTE)])) for i, (k, v) in enumerate(parts.items())}
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    comp = cq.Compound.makeCompound([s for s, _ in parts.values()]); bb = comp.BoundingBox()
    def scene(plane=None):
        items = []
        for s, col in parts.values():
            if plane is not None:
                s = _cut(s, *plane)
                if not s.Faces(): continue
            P, T, cut = _tris(s, tol, plane and (np.asarray(plane[0], float), _norm(plane[1])))
            items.append((P, T, np.where(cut[:, None], CUT, col), _edges(s, tol)))
        return items
    jobs = [(n, VIEWS[n][0], VIEWS[n][1], None) for n in names]
    for i, (o, n) in enumerate(sections):
        nv = _norm(vec(n))
        upv = (0, 0, 1) if abs(nv[2]) < 0.9 else (0, 1, 0)
        jobs.append((f'section{i}', tuple(nv), upv, (tuple(o), tuple(nv))))
    paths, used = {}, None
    base = scene()
    vt = None
    for name, d, up, plane in jobs:
        items = base if plane is None else scene(plane)
        p = f'{out}-{name}.png'
        if backend in ('auto', 'vtk'):
            try:
                if plane is None:
                    if vt is None: vt = _vtk_scene(items, size)
                    _vtk_shot(*vt, d, up, p)
                else:
                    v2 = _vtk_scene(items, size); _vtk_shot(*v2, d, up, p)
                used = 'vtk'; paths[name] = p; continue
            except Exception as ex:
                if backend == 'vtk': raise
                print(f'cqw.render: VTK failed ({type(ex).__name__}: {ex}); falling back to the PIL painter (no z-buffer: draw-order artefacts possible)', flush=True)
                backend = 'pil'
        _pil_shot(items, d, up, size, p); used = 'pil'; paths[name] = p
    # contact sheet with labels
    cols = 3 if len(paths) > 4 else 2; rows = math.ceil(len(paths) / cols)
    sheet = Image.new('RGB', (cols * size[0], rows * size[1] + 28), 'white'); dr = ImageDraw.Draw(sheet)
    dr.text((8, 8), f'{title or os.path.basename(out)}   bbox {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm   '
                    f'X[{bb.xmin:.1f},{bb.xmax:.1f}] Y[{bb.ymin:.1f},{bb.ymax:.1f}] Z[{bb.zmin:.1f},{bb.zmax:.1f}]', fill=(0, 0, 0))
    for i, (name, p) in enumerate(paths.items()):
        x, y = (i % cols) * size[0], (i // cols) * size[1] + 28
        sheet.paste(Image.open(p), (x, y)); dr.rectangle([x, y, x + size[0] - 1, y + size[1] - 1], outline=(200, 200, 200))
        pl = dict((j[0], j[3]) for j in jobs)[name]
        lab = name if pl is None else f'{name}: cut at {tuple(round(float(c), 2) for c in pl[0])}, looking along {tuple(round(-float(c), 2) for c in pl[1])}'
        dr.text((x + 6, y + 4), lab, fill=(0, 0, 160))
    sp = f'{out}-sheet.png'; sheet.save(sp)
    return {'sheet': sp, 'views': paths, 'backend': used, 'ms': round((time.perf_counter() - t0) * 1000, 1)}
