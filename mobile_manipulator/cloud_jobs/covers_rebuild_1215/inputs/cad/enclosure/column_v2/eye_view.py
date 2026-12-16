"""Camera-eye views (user 2026-11-30: covers must not block the view): what each camera sees from its entrance pupil, rectilinear, rendered
wider than the image. Overlays: GREEN = nominal image (datasheet D bound -> H x V), ORANGE = + 5 deg margin each side. Anything of the
enclosure inside the orange frame is a fail. Scene: full robot (render.scene) at the given lift height + the stereo kit.
Writes renders/eye_<cam>_<bar>.png.   python eye_view.py [front rear stereo_L stereo_R] """
import os, sys, math
import numpy as np, vtk
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
CV2 = os.path.join(os.path.dirname(HERE), 'carriage_v2'); sys.path.insert(0, CV2)
import render as R, viz, col, cone_check as K
OUT = os.path.join(HERE, 'renders')
EXTRA = 8.0                                     # render half-angle beyond the margin frame

def kit_items(bar):
    import scene2 as SC
    out = []
    for k, (P, T) in SC.sleeve('B')['kit'].items():
        if k == 'camera': continue
        out.append(R.it(P + [0, 0, bar], T, 'black' if k in ('hood', 'mask', 'boot', 'usb') else 'panel_grey'))
    return out

def eye(items, a, xl, yl, zl, H, V, path, size_h=900):
    Hr, Vr = H / 2 + K.MARGIN_DEG + EXTRA, V / 2 + K.MARGIN_DEG + EXTRA
    w = int(round(size_h * math.tan(math.radians(Hr)) / math.tan(math.radians(Vr))))
    ren = vtk.vtkRenderer(); ren.SetBackground(*viz.BG)
    for it in items:
        P, T = it['P'], it['T']
        if len(T) == 0: continue
        c = P[T].mean(1); d = np.linalg.norm(P[T] - a, axis=2).max(1); h = (c - a) @ zl
        keep = ~((d < 35.0) & (h < 3.0))                                            # the camera's own lens / holder / board round the pupil
        if not keep.any(): continue
        ren.AddActor(viz.actor(P, T[keep], it['color'], it.get('opacity', 1.0), it.get('spec', 0.08), it.get('power', 20)))
    win = vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.AddRenderer(ren); win.SetSize(w * 2, size_h * 2)
    cam = ren.GetActiveCamera(); cam.SetPosition(*a); cam.SetFocalPoint(*(a + 100 * zl)); cam.SetViewUp(*yl); cam.SetViewAngle(2 * Vr)
    cam.SetClippingRange(0.5, 6000)
    ren.RemoveAllLights(); kit = vtk.vtkLightKit(); kit.SetKeyLightIntensity(0.92); kit.AddLightsToRenderer(ren)
    win.Render(); f = vtk.vtkWindowToImageFilter(); f.SetInput(win); f.ReadFrontBufferOff(); f.Update()
    wr = vtk.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(f.GetOutputPort()); wr.Write()
    im = Image.open(path).resize((w, size_h), Image.LANCZOS).convert('RGB'); dr = ImageDraw.Draw(im)
    for hh, vv, col_ in ((H / 2, V / 2, (40, 170, 60)), (H / 2 + K.MARGIN_DEG, V / 2 + K.MARGIN_DEG, (235, 130, 20))):
        px = w / 2 * math.tan(math.radians(hh)) / math.tan(math.radians(Hr)); py = size_h / 2 * math.tan(math.radians(vv)) / math.tan(math.radians(Vr))
        dr.rectangle([w / 2 - px, size_h / 2 - py, w / 2 + px, size_h / 2 + py], outline=col_, width=3)
    dr.text((10, 10), os.path.basename(path)[:-4] + f'  H {H:.0f} x V {V:.0f} deg (green) / +5 deg (orange)', fill=(20, 20, 20))
    im.save(path); return path

if __name__ == '__main__':
    jobs = sys.argv[1:] or ['front', 'rear', 'stereo_L', 'stereo_R']
    for job in jobs:
        bars = [786.1, 1192.4] if job in ('front', 'rear') else [786.1]
        for bar in bars:
            items = R.scene(bar) + kit_items(bar)
            if job in ('front', 'rear'):
                a, xl, yl, zl = K.lift_pupil('top' if job == 'front' else 'rear'); c = K.CAMS[job]
            else:
                a, xl, yl, zl = K.stereo_pupils()[job]; a = a + [0, 0, bar]; c = K.CAMS['stereo']
            p = eye(items, a, xl, yl, zl, c['H'], c['V'], os.path.join(OUT, f'eye_{job}_{bar:.0f}.png')); print(p, flush=True)
