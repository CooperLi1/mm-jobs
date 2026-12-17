"""renders/underside_from_below.png (straight up from below) and renders/underside_low34.png: carriage + sleeve + arms only (no base / column)."""
import os, sys, numpy as np, vtk
import g2 as G, scene2 as SC
sys.path.insert(0, os.path.join(G.ENC, 'a_soft_pebble')); import viz
import render2 as R2
from PIL import Image, ImageDraw, ImageFont
def shot(items, path, d, up, size=(1400, 1200), label=''):
    ren = vtk.vtkRenderer(); ren.SetBackground(*viz.BG); b = [np.inf * np.ones(3), -np.inf * np.ones(3)]
    for it in items:
        ren.AddActor(viz.actor(it['P'], it['T'], it['color'], 1.0)); b[0] = np.minimum(b[0], it['P'].min(0)); b[1] = np.maximum(b[1], it['P'].max(0))
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.AddRenderer(ren); w.SetSize(size[0] * 2, size[1] * 2)
    cam = ren.GetActiveCamera(); d = np.asarray(d, float); d /= np.linalg.norm(d); c = (b[0] + b[1]) / 2
    cam.SetFocalPoint(*c); cam.SetPosition(*(c + d * 5000)); cam.SetViewUp(*up); cam.SetViewAngle(16)
    ren.ResetCamera(b[0][0], b[1][0], b[0][1], b[1][1], b[0][2], b[1][2]); cam.Zoom(1.1); ren.ResetCameraClippingRange()
    kit = vtk.vtkLightKit(); kit.SetKeyLightAngle(-40, 20); kit.AddLightsToRenderer(ren); ren.UseSSAOOn(); ren.SetSSAORadius(60.0)
    w.Render(); f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.Update(); wr = vtk.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(f.GetOutputPort()); wr.Write()
    im = Image.open(path).resize(size, Image.LANCZOS); dr = ImageDraw.Draw(im)
    try: fnt = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 22)
    except Exception: fnt = None
    dr.text((20, 16), label, fill=(20, 20, 20), font=fnt); im.save(path); print(path, flush=True)
S = SC.sleeve('B'); bar = 0.0; it = []
LP, LT, LM, LB = SC.lift(); it.append(dict(P=LP - [0, 0, LB], T=LT[LM], color=R2.C['carriage']))
Pa, Ta = SC.arm('parked'); it.append(dict(P=Pa, T=Ta, color=R2.C['arms']))
for p in S['parts']:
    if p['name'].startswith('PL'): continue
    it.append(dict(P=p['P'], T=p['T'], color=R2.C[p['key']]))
for k, (P, T) in S['kit'].items(): it.append(dict(P=P, T=T, color=R2.C['cam'] if k == 'camera' else R2.C['alu']))
it = [dict(P=x['P'], T=x['T'][x['P'][x['T']][:, :, 2].min(1) < 60.0], color=x['color']) for x in it]     # cut the parked arms above the turret for a clean view
OUT = R2.OUT
shot(it, f'{OUT}/underside_from_below.png', (0, 0, -1), (1, 0, 0), label='Carriage sleeve v2 (hull B) straight from below: every grey carriage part is covered (white keel, wings, band); front = up')
shot(it, f'{OUT}/underside_low34.png', (0.9, -0.8, -0.45), (0, 0, 1), label='Low 3/4 from front-below: keel blends into the collar skirt, wings to the turret ends, ToF tray behind a closed floor')
