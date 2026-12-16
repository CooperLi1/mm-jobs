"""Visible-gap / step audit of the sleeve covers (user 2026-12-01: "too much clearance between covers", "weird gaps", "curved meets flat").
Orthographic id + depth renders of the whole carriage (sleeve parts + lift carriage + parked arms + column) from 6 directions at 0.25 mm/px.
  SLOT  = a non-cover pixel (metal / background) that a 6 mm closing of the cover mask fills: a see-in slit between covers, < 6 mm wide.
  STEP  = two DIFFERENT cover parts adjacent in the image with a depth jump > 0.6 mm (a visible ledge at a joint).
Writes out/gap_map_<tag>.json (clusters: view, centre in robot coords, size, parts) + renders/gap_map_<tag>.png (slots red, steps blue).
   <cqw venv>/bin/python gap_map.py [tag]"""
import os, sys, json, numpy as np, vtk
from vtk.util.numpy_support import vtk_to_numpy
from scipy import ndimage
import g2 as G, scene2 as SC
from PIL import Image
TAG = sys.argv[1] if len(sys.argv) > 1 else 'now'
PX = 0.25
S = SC.sleeve('B')
LP, LT, LM, LB = SC.lift(); Pa, Ta = SC.arm('parked')
covers = [(p['name'].split()[0], p['P'], p['T']) for p in S['parts'] if not p['name'].startswith(('PL', 'GP', 'TP', 'SB', 'FB', 'G0', 'HC'))]
other = [('lift', LP - [0, 0, LB], LT[LM]), ('arms', Pa, Ta)]
for n, P, T in SC.column_fixed():
    other.append(('col', P - [0, 0, G.B_LOW + 400], T))
for k in ('mast', 'bracket', 'camera', 'hood', 'mask'):
    P, T = S['kit'][k]; other.append(('kit', P, T))
NC = len(covers)
def poly(P, T):
    from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
    P = np.ascontiguousarray(P, float); T = np.asarray(T, np.int64)
    keep = np.all((P[T].min(1) < [x1b + 20, y1b + 20, z1b + 20]) & (P[T].max(1) > [x0b - 20, -y1b - 20, z0b - 20]), axis=1); T = T[keep]   # crop to the sleeve box
    pts = vtk.vtkPoints(); pts.SetData(numpy_to_vtk(P, deep=True))
    cells = np.hstack([np.full((len(T), 1), 3, np.int64), T]).ravel()
    ca = vtk.vtkCellArray(); ca.SetCells(len(T), numpy_to_vtkIdTypeArray(cells, deep=True))
    pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(ca); return pd
x0b, x1b, y1b, z0b, z1b = G.CO['x0'] - 5, G.X_FRONT + 5, G.HY_END + 5, G.ZC_BOT - 5, G.ZT + 8
ACT = []
for i, (n, P, T) in enumerate(covers + other):
    m = vtk.vtkPolyDataMapper(); m.SetInputData(poly(np.asarray(P, float), np.asarray(T, np.int64))); m.ScalarVisibilityOff()
    a = vtk.vtkActor(); a.SetMapper(m); pr = a.GetProperty(); pr.LightingOff()
    cid = i + 1 if i < NC else 250                      # covers 1..NC, everything else 250
    pr.SetColor(cid / 255.0, 0, 0); ACT.append(a)
CXZ = (G.CO['x0'] - 5, G.X_FRONT + 5, -G.HY_END - 5, G.HY_END + 5, G.ZC_BOT - 5, G.ZT + 8)   # sleeve box
VIEWS = dict(top=((0, 0, 1), (1, 0, 0)), bottom=((0, 0, -1), (1, 0, 0)), left=((0, 1, 0), (0, 0, 1)), right=((0, -1, 0), (0, 0, 1)),
             front=((1, 0, 0), (0, 0, 1)), rear=((-1, 0, 0), (0, 0, 1)))
x0, x1, y0, y1, z0, z1 = CXZ; ctr = np.array([(x0 + x1) / 2, 0, (z0 + z1) / 2])
ext = dict(top=(x1 - x0, y1 - y0), bottom=(x1 - x0, y1 - y0), left=(x1 - x0, z1 - z0), right=(x1 - x0, z1 - z0), front=(y1 - y0, z1 - z0), rear=(y1 - y0, z1 - z0))
res = dict(); sheets = []
for v, (d, up) in VIEWS.items():
    W, H = int(ext[v][0] / PX), int(ext[v][1] / PX)
    ren = vtk.vtkRenderer(); ren.SetBackground(0, 0, 0)
    for a in ACT: ren.AddActor(a)
    win = vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.AddRenderer(ren); win.SetSize(W, H); win.SetMultiSamples(0)
    cam = ren.GetActiveCamera(); cam.ParallelProjectionOn(); d = np.array(d, float)
    cam.SetFocalPoint(*ctr); cam.SetPosition(*(ctr + d * 2000)); cam.SetViewUp(*up); cam.SetParallelScale(H * PX / 2); cam.SetClippingRange(1000, 3000)
    win.Render()
    f = vtk.vtkWindowToImageFilter(); f.SetInput(win); f.SetInputBufferTypeToRGB(); f.ReadFrontBufferOff(); f.Update()
    img = vtk_to_numpy(f.GetOutput().GetPointData().GetScalars()).reshape(H, W, 3)[::-1, :, 0].astype(int)
    fz = vtk.vtkWindowToImageFilter(); fz.SetInput(win); fz.SetInputBufferTypeToZBuffer(); fz.ReadFrontBufferOff(); fz.Update()
    zb = vtk_to_numpy(fz.GetOutput().GetPointData().GetScalars()).reshape(H, W)[::-1, :].astype(float)
    depth = 1000 + zb * 2000                                                    # parallel projection: linear in the clipping range
    cov = (img >= 1) & (img <= NC)
    k = int(round(6.0 / PX)); st = np.ones((k, k), bool)
    c8 = cov.astype(np.uint8); slot = (ndimage.minimum_filter(ndimage.maximum_filter(c8, size=k), size=k) > 0) & ~cov   # square closing, separable (fast)
    slot = ndimage.binary_opening(slot, structure=np.ones((3, 3), bool))        # drop 1-px rasterisation noise
    step = np.zeros_like(cov)
    for ax in (0, 1):
        a_ = img; b_ = np.roll(img, 1, axis=ax); da = np.abs(depth - np.roll(depth, 1, axis=ax))
        m = cov & ((b_ >= 1) & (b_ <= NC)) & (a_ != b_) & (da > 0.6) & (da < 30)
        step |= m
    step = ndimage.binary_dilation(step, iterations=2)
    # pixel -> robot coords (u right, w up in the image)
    right = np.cross(-d, np.array(up, float))
    def to_xyz(r, c):
        u = (c - W / 2) * PX; w = (H / 2 - r) * PX
        return ctr + right * u + np.array(up, float) * w
    out = []
    for kind, msk in (('SLOT', slot), ('STEP', step)):
        lab, n = ndimage.label(msk)
        for i, sl in enumerate(ndimage.find_objects(lab)):
            area = (lab[sl] == i + 1).sum() * PX * PX
            if area < (4.0 if kind == 'SLOT' else 6.0): continue
            r = (sl[0].start + sl[0].stop) / 2; c = (sl[1].start + sl[1].stop) / 2
            near = img[max(0, sl[0].start - 12):sl[0].stop + 12, max(0, sl[1].start - 12):sl[1].stop + 12]
            ids = sorted({covers[j - 1][0] for j in np.unique(near) if 1 <= j <= NC})
            out.append(dict(kind=kind, at=[round(float(t), 1) for t in to_xyz(r, c)], size=[round((sl[1].stop - sl[1].start) * PX, 1), round((sl[0].stop - sl[0].start) * PX, 1)],
                            area=round(float(area), 1), parts=ids))
    res[v] = sorted(out, key=lambda o: -o['area'])
    vis = np.full((H, W, 3), 235, np.uint8); vis[cov] = (200, 200, 200); vis[(img == 250)] = (120, 120, 120)
    edge = cov & (ndimage.grey_dilation(img, size=3) != ndimage.grey_erosion(img, size=3)); vis[edge] = (60, 60, 60)
    vis[slot] = (230, 0, 0); vis[step] = (0, 60, 230)
    im = Image.fromarray(vis); im.thumbnail((1400, 1400)); sheets.append((v, im))
    print(v, 'SLOT', sum(o['kind'] == 'SLOT' for o in out), 'STEP', sum(o['kind'] == 'STEP' for o in out))
    for o in res[v][:25]: print('  ', o)
json.dump(res, open(os.path.join(G.HERE, 'out', f'gap_map_{TAG}.json'), 'w'), indent=1)
Wt = max(im.size[0] for _, im in sheets); Ht = sum(im.size[1] + 10 for _, im in sheets)
sheet = Image.new('RGB', (Wt, Ht), (255, 255, 255)); yy = 0
from PIL import ImageDraw
for v, im in sheets:
    sheet.paste(im, (0, yy)); ImageDraw.Draw(sheet).text((5, yy + 3), f'{TAG}: {v} (red = slot < 6 mm, blue = step > 0.6 mm between covers)', fill=(0, 0, 0)); yy += im.size[1] + 10
sheet.save(os.path.join(G.HERE, 'renders', f'gap_map_{TAG}.png')); print('GAP_MAP_DONE', TAG)
