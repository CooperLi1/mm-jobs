"""Sightline check: can anyone see INTO the base from outside? Render-based ray test (VTK, flat colours, no lighting):
targets = every base-STEP triangle above the plate top and inside the band (the robot's inside), painted red; everything else (enclosure,
column, dock, sleeve, arms, lift, wheels, the rear-panel face with its inlet / dock contacts / breaker) painted black as blockers.
The STEP has the rear panel with EMPTY device holes: a thin proxy plate on its face and a plug in the e-stop hole stand in for the devices.
Cameras: 72 azimuths (every 5 deg) x heights 30 / 150 / 400 / 800 / 1200 / 1500 mm at 1.5 m from the base centre, looking at the base.
A view with any red pixel = a gap. Writes out/sightline.json and renders/sightline_hits_*.png (only if there are hits).
    <cqw venv>/bin/python sightline.py [res]"""
import os, sys, json, math
import numpy as np, vtk
from vtk.util.numpy_support import vtk_to_numpy
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out'); REN = os.path.join(HERE, 'renders')
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'a_soft_pebble'))
import viz, mesh as M, enc_params as EP

PLUG = 'plug' in sys.argv
def _box(x0, x1, y0, y1, z0, z1):
    import cadquery as cq
    v, t = cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0)).val().tessellate(0.3, 0.3)
    return (np.array([p.toTuple() for p in v]), np.array(t))
def polys():
    E = M.enc(); G = M.mech(); blk, tgt = [], []
    for e in E: blk.append((e['P'].astype(float), e['T']))
    for g in ('wheels', 'lift_fixed', 'lift_moving', 'arms', 'sleeve', 'column'):
        if g in G: blk.append(G[g])
    import cadquery as cq
    for w in (cq.Workplane('XY').box(0.6, 200, 130, centered=False).translate((-397.6, -100, 63.6)),        # rear-panel devices fill their holes (breaker,
              cq.Workplane('XY').box(2.6, 204, 0.3, centered=False).translate((-399.5, -102, EP.PT))):                        # plate ledge outside the panel face (outside)
        v, t = w.val().tessellate(0.3, 0.3); blk.append((np.array([p.toTuple() for p in v]), np.array(t)))
    if PLUG:                                                                   # 'plug': close the deliberate vents (to find any OTHER gap)
        for f_ in EP.VENT_FIELDS:
            y0, y1 = (317, 326) if f_['side'] > 0 else (-326, -317)
            blk.append(_box(f_['x'][0] - 1, f_['x'][1] + 1, y0, y1, f_['z'][0] - 1, f_['z'][1] + 1))
    P, T, S, B = M.mech_solids('base')
    panel = np.array([b[0] < -385 and b[2] > -102 and b[3] < 102 for b in B])          # rear panel + its items (meant to be seen / reached)
    c = P[T].mean(1); a, b = EP.A_IN - 1.0, EP.B_IN - 1.0; cc = a + b - (EP.E['diag_in'] - 1.0) * math.sqrt(2)
    inside = (np.abs(c[:, 0]) < a) & (np.abs(c[:, 1]) < b) & (np.abs(c[:, 0]) + np.abs(c[:, 1]) < a + b - cc)
    t = inside & (c[:, 2] > EP.PT - 0.2) & ~panel[S] & ~((c[:, 0] < -396.5) & (np.abs(c[:, 1]) < 102))   # the plate ledge outside the panel face is outside
    tgt.append((P, T[t])); blk.append((P, T[~t]))
    return blk, tgt

def scene(blk, tgt, res):
    ren = vtk.vtkRenderer(); ren.SetBackground(0, 0, 0)
    for (P, T), col in [(x, (0, 0, 0)) for x in blk] + [(x, (1, 0, 0)) for x in tgt]:
        if len(T) == 0: continue
        m = vtk.vtkPolyDataMapper(); m.SetInputData(viz._poly(P, T)); m.ScalarVisibilityOff()
        a = vtk.vtkActor(); a.SetMapper(m); a.GetProperty().SetColor(*col); a.GetProperty().LightingOff(); ren.AddActor(a)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.AddRenderer(ren); w.SetSize(res, res); w.SetMultiSamples(0)
    return ren, w

def main(res=1000):
    blk, tgt = polys(); ren, w = scene(blk, tgt, res); cam = ren.GetActiveCamera(); cam.SetViewAngle(42)
    hits = []; n = 0
    for az in range(0, 360, 5):
        for h in (30, 150, 400, 800, 1200, 1500):
            a = math.radians(az); pos = (1500 * math.cos(a), 1500 * math.sin(a), h); foc = (0, 0, 170)
            cam.SetPosition(*pos); cam.SetFocalPoint(*foc); cam.SetViewUp(0, 0, 1); ren.ResetCameraClippingRange(); w.Render()
            f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.ReadFrontBufferOff(); f.Update()
            im = vtk_to_numpy(f.GetOutput().GetPointData().GetScalars()).reshape(res, res, -1)
            red = int(((im[:, :, 0] > 128) & (im[:, :, 1] < 60)).sum()); n += 1
            if red:
                ys, xs = np.where((im[:, :, 0] > 128) & (im[:, :, 1] < 60)); k = len(xs) // 2
                pk = vtk.vtkWorldPointPicker(); pk.Pick(float(xs[k]), float(ys[k]), 0, ren); wp = [round(v, 0) for v in pk.GetPickPosition()]
                hits.append(dict(az=az, h=h, px=red, seen_at=wp))
                if red > 50 and len([x for x in hits if x['px'] > 50]) <= 8:
                    from PIL import Image
                    Image.fromarray(im[::-1, :, :3]).save(f'{REN}/sightline{"_plugged" if PLUG else ""}_hit_az{az}_h{h}.png')
    json.dump(dict(views=n, res=res, plugged_vents=PLUG, hits=hits), open(f'{OUT}/sightline{"_plugged" if PLUG else ""}.json', 'w'), indent=1)
    print('views', n, 'views with a gap:', len(hits)); [print(' ', x) for x in hits[:40]]
if __name__ == '__main__': main(int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 1000)
