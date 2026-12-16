"""Seam close-ups: one tile per joint between sleeve parts (sleeve + carriage + parked arms, grey column wrap behind).
    <cqw venv>/bin/python seams2.py before|after   -> renders/seams_<tag>.png"""
import os, sys, numpy as np, vtk
import g2 as G, scene2 as SC
sys.path.insert(0, os.path.join(G.ENC, 'a_soft_pebble')); import viz
import render2 as R2
from PIL import Image, ImageDraw, ImageFont
TAG = sys.argv[1] if len(sys.argv) > 1 else 'after'
if TAG == 'before':                                     # the pre-seam-pass geometry (sleeve2_before.py = sleeve2.py before the shadow-line pass)
    import importlib; sys.modules['sleeve2'] = importlib.import_module('sleeve2_before')
    S = SC.sleeve('Bb4', force=True)
else:
    S = SC.sleeve('B')
LP, LT, LM, LB = SC.lift(); Pa, Ta = SC.arm('parked')
items = [dict(P=LP - [0, 0, LB], T=LT[LM], color=R2.C['carriage']), dict(P=Pa, T=Ta, color=R2.C['arms'])]
for n, P, T in SC.column_fixed():
    if 'panel' in n or 'post' in n or 'wrap' in n: items.append(dict(P=P - [0, 0, G.B_LOW + 400], T=T, color=R2.C['grey']))
for p in S['parts']:
    if p['name'].startswith('PL'): continue
    items.append(dict(P=p['P'], T=p['T'], color=R2.C[p['key']]))
for k in ('mast', 'bracket', 'camera', 'hood', 'mask'):   # 2026-11-30 mast kit (bridge removed)
    P, T = S['kit'][k]; items.append(dict(P=P, T=T, color=R2.C['alu']))
SEAMS = [('collar side | rear piece (x -60)', (-60, 158, -20), (-0.2, 1, 0.25)), ('collar | band (x 139)', (139, 158, -20), (0.2, 1, 0.3)),
         ('collar chin strip | deck (x 139)', (139, 60, 20), (0.6, -0.2, 1)), ('deck | turret cap (|y| 140)', (260, 141, 20), (0.3, -0.3, 1)),
         ('cap rear | cap front (x 299)', (299, 285, 20), (0.5, 0.4, 1)), ('band L | band R (front, y 0)', (390, 0, -18), (1, 0.15, 0.2)),
         ('band | hull (z -56), front corner', (380, 260, -56), (1, 0.6, -0.4)), ('keel L | keel R (underside)', (300, 0, -134), (0.4, 0.2, -1)),
         ('keel | wing (underside)', (300, 162, -62), (0.3, 0.6, -1)), ('collar skirt | keel (x 117)', (117, 154, -150), (0.4, 1, -0.1)),
         ('blank plug / mast boot | deck', (232, 0, 20), (0.5, -0.4, 1)), ('deck front corner cap | band (x 383, y 316)', (380, 312, 20), (0.45, 0.35, 1))]
def tile(focus, d, label, size=(700, 560), R=70.0):
    ren = vtk.vtkRenderer(); ren.SetBackground(*viz.BG)
    for it in items: ren.AddActor(viz.actor(it['P'], it['T'], it['color'], 1.0))
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.AddRenderer(ren); w.SetSize(size[0] * 2, size[1] * 2)
    cam = ren.GetActiveCamera(); d = np.asarray(d, float); d /= np.linalg.norm(d); f = np.asarray(focus, float)
    cam.SetFocalPoint(*f); cam.SetPosition(*(f + d * 900)); up = (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0); cam.SetViewUp(*up)
    cam.SetViewAngle(2 * np.degrees(np.arctan(R / 900))); ren.ResetCameraClippingRange()
    kit = vtk.vtkLightKit(); kit.AddLightsToRenderer(ren); w.Render()
    flt = vtk.vtkWindowToImageFilter(); flt.SetInput(w); flt.Update()
    tmp = os.path.join(R2.OUT, '_seam.png'); wr = vtk.vtkPNGWriter(); wr.SetFileName(tmp); wr.SetInputConnection(flt.GetOutputPort()); wr.Write()
    im = Image.open(tmp).resize(size, Image.LANCZOS); dr = ImageDraw.Draw(im)
    try: fnt = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 20)
    except Exception: fnt = None
    dr.rectangle([0, 0, size[0], 30], fill=(255, 255, 255)); dr.text((8, 5), label, fill=(20, 20, 20), font=fnt); os.remove(tmp); return im
tiles = [tile(f, d, f'{TAG.upper()}: {lab}') for lab, f, d in SEAMS]
W, H = tiles[0].size; sheet = Image.new('RGB', (4 * W, 3 * H), (200, 200, 200))
for i, t in enumerate(tiles): sheet.paste(t, ((i % 4) * W, (i // 4) * H))
sheet.save(os.path.join(R2.OUT, f'seams_{TAG}.png')); print(os.path.join(R2.OUT, f'seams_{TAG}.png'))
