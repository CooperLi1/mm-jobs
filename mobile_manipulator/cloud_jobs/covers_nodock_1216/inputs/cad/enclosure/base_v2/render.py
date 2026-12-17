"""PNG renders (VTK offscreen), grey band / white deck on the real base, lift (bottom of travel) and parked-arm meshes.
    <cqw venv>/bin/python render.py [hero] [open] [exploded] [section] [plan]"""
import os, sys
import numpy as np, vtk
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'renders'); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'a_soft_pebble'))
import viz                                     # read-only reuse of the earlier helper (actor + light kit)
import mesh as M, enc_params as EPR
COL = dict(band=(215/255, 217/255, 220/255), deck=(238/255, 238/255, 235/255), dome=(238/255, 238/255, 235/255),   # user palette 2026-11-30 (cad/assembly/onshape_param/APPEARANCE.md)
           alu=(0.78, 0.79, 0.80), frame=(0.40, 0.41, 0.43), steel=(0.30, 0.30, 0.32), knob=(0.12, 0.12, 0.13), estop=(0.80, 0.20, 0.18),
           base=(0.36, 0.40, 0.46), wheels=(0.20, 0.21, 0.23), lift_fixed=(0.70, 0.71, 0.73), lift_moving=(0.60, 0.48, 0.40), arms=(0.22, 0.23, 0.25))

def shot(items, path, d, size=(1600, 1200), zoom=1.15, persp=True, fov=18, clip=None, focus=None, bounds=None, ground=True, labels=()):
    ren = vtk.vtkRenderer(); ren.SetBackground(*viz.BG); b = np.array([[np.inf] * 3, [-np.inf] * 3])
    for it in items:
        a = viz.actor(it['P'], it['T'], it['color'], it.get('opacity', 1.0))
        if clip is not None:
            pl = vtk.vtkPlane(); pl.SetOrigin(*clip[0]); pl.SetNormal(*clip[1]); a.GetMapper().AddClippingPlane(pl)
            a.GetProperty().BackfaceCullingOff(); bp = vtk.vtkProperty(); bp.SetColor(*[c * 0.45 for c in it['color']]); bp.SetAmbient(0.9); bp.SetDiffuse(0.1); a.SetBackfaceProperty(bp)
        ren.AddActor(a); b[0] = np.minimum(b[0], it['P'].min(0)); b[1] = np.maximum(b[1], it['P'].max(0))
    if bounds is not None: b = np.asarray(bounds, float)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.AddRenderer(ren); w.SetSize(size[0] * 2, size[1] * 2); w.SetMultiSamples(0)
    cam = ren.GetActiveCamera(); d = np.asarray(d, float); d /= np.linalg.norm(d); c = (b[0] + b[1]) / 2 if focus is None else np.asarray(focus, float)
    cam.SetFocalPoint(*c); cam.SetPosition(*(c + d * 5000)); cam.SetViewUp(0, 0, 1)
    if persp: cam.SetViewAngle(fov)
    else: cam.ParallelProjectionOn()
    ren.ResetCamera(b[0][0], b[1][0], b[0][1], b[1][1], b[0][2], b[1][2]); cam.Zoom(zoom); ren.ResetCameraClippingRange()
    ren.RemoveAllLights(); kit = vtk.vtkLightKit(); kit.SetKeyLightIntensity(0.92); kit.SetKeyLightWarmth(0.55); kit.SetFillLightWarmth(0.45)
    kit.SetKeyLightAngle(48, 28); kit.SetKeyToFillRatio(2.4); kit.AddLightsToRenderer(ren)
    if clip is None: ren.UseSSAOOn(); ren.SetSSAORadius(90.0); ren.SetSSAOBias(4.0); ren.SetSSAOKernelSize(128); ren.SSAOBlurOn()
    w.Render(); f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.ReadFrontBufferOff(); f.Update()
    wr = vtk.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(f.GetOutputPort()); wr.Write()
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(path).resize(size, Image.LANCZOS)
    if labels:
        dr = ImageDraw.Draw(im)
        try: fnt = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 22)
        except Exception: fnt = None
        for i, s in enumerate(labels): dr.text((24, 18 + 30 * i), s, fill=(20, 20, 20), font=fnt)
    im.save(path); print(path, flush=True)

def enc_items(E, explode=0.0, skip=(), opacity=None):
    o = []
    for e in E:
        if any(s in e['name'] for s in skip): continue
        P = e['P'].astype(float) + explode * np.asarray(e['ex'], float)
        o.append(dict(P=P, T=e['T'], color=COL[e['key']], **({'opacity': opacity} if opacity else {})))
    return o
def mech_items(G, groups=('base', 'wheels', 'lift_fixed', 'lift_moving', 'arms'), zmax=None):
    o = []
    for g in groups:
        P, T = G[g]
        if zmax is not None: T = T[P[T].max(axis=(1, 2)) < zmax] if False else T[P[T][:, :, 2].min(1) < zmax]
        o.append(dict(P=P, T=T, color=COL[g]))
    return o

def main(which):
    E = M.enc(); G = M.mech()
    LB = ['Base enclosure v2 (2026-11-29): foaming-TPU band, white deck, d1 battery dome, dock rev 1.2 shoes', 'real base 5.1h / lift 5.2n (bottom of travel) / parked-arm STEPs']
    if 'hero' in which:
        shot(enc_items(E) + mech_items(G), f'{OUT}/hero_front.png', (1.0, -0.8, 0.42), size=(1500, 1500), zoom=1.05, labels=LB)
        shot(enc_items(E) + mech_items(G), f'{OUT}/hero_rear.png', (-1.0, 0.7, 0.45), size=(1500, 1500), zoom=1.05, labels=LB[:1] + ['rear: lintel over the panel (breaker, inlet, dock contacts); battery dome flush with the deck edge; no e-stop on the base'])
        bb = [[-460, -360, 0], [460, 360, 420]]
        shot(enc_items(E) + mech_items(G, zmax=430), f'{OUT}/base_close.png', (1.0, -0.85, 0.55), size=(1600, 1150), zoom=1.2, bounds=bb, labels=['Base only (column / arms cut at z 430)'])
    if 'open' in which:
        bb = [[-460, -360, 0], [460, 360, 420]]
        shot(enc_items(E, skip=('TC1', 'DM', 'HW screw')) + mech_items(G, zmax=430), f'{OUT}/no_cover.png', (0.75, -0.9, 0.95), size=(1600, 1200), zoom=1.2, bounds=bb,
             labels=['Deck wings + battery dome off (M8 button heads out): band and tapped standoffs stay', 'wire space = between the band ribs and the modules'])
        shot(mech_items(G, zmax=430), f'{OUT}/no_enclosure.png', (1.0, -0.85, 0.55), size=(1600, 1150), zoom=1.2, bounds=bb, labels=['Without the enclosure (robot runs like this)'])
    if 'exploded' in which:
        bb = [[-560, -560, -120], [560, 560, 760]]
        shot(enc_items(E, explode=1.0, skip=('HW stud',)) + mech_items(G, ('base', 'wheels')), f'{OUT}/exploded.png', (1.0, -0.9, 0.6), size=(1600, 1500), zoom=1.1, bounds=bb,
             labels=['Exploded: dome up, wings out + up; band wraps round the plate edge', 'standoffs (M8 rod in tapped plate holes + coupling nut) stay on the plate; 12 x M8x20, one 5 mm key'])
    if 'section' in which:
        for x, nm in ((150.0, 'side'), (0.0, 'centre')):
            its = enc_items(E) + mech_items(G, zmax=440)
            bb = [[x - 5, 150, 0], [x + 5, 345, 330]]
            shot(its, f'{OUT}/section_x{int(x)}_{nm}.png', (1, 0, 0), size=(1100, 1500), zoom=1.0, persp=False, clip=((x, 0, 0), (-1, 0, 0)), bounds=bb, ground=False,
                 labels=[f'Section x = {x:.0f}, left side, looking rearward', 'band 3 mm, ribs hook the plate edge, ledge under the deck'])
        bb = [[300, -5, 0], [420, 5, 330]]
        shot(enc_items(E) + mech_items(G, zmax=440), f'{OUT}/section_y0_front.png', (0, -1, 0), size=(1100, 1500), zoom=1.0, persp=False, clip=((0, 0, 0), (0, 1, 0)), bounds=[[260, -5, 0], [420, 5, 330]],
             labels=[f"Section y = 0, front (well mouth): band dips to z {EPR.E['dip_z']:.0f}", 'under the tray / gussets at the bottom of travel'])
        r = 420 / np.sqrt(2) * 0 + 300
        shot(enc_items(E) + mech_items(G, zmax=440), f'{OUT}/section_diag.png', (1, -1, 0), size=(1100, 1500), zoom=1.0, persp=False, clip=((0, 0, 0), (-1, 1, 0)),
             bounds=[[230, 230, 0], [320, 320, 330]], labels=['Section on the front-left diagonal: Dualie wheel, band >= 25 from the tyre', 'wing tip rests on the band ledge'])
    if 'band' in which:
        B = [e for e in E if e['name'].startswith('BU1')]
        shot(enc_items(B), f'{OUT}/band_only.png', (1.0, -0.75, 0.55), size=(1600, 1150), zoom=1.15, labels=['Band alone (foaming TPU, grey): top rub lip at deck level + rub bead low down', 'front dip under the lift tray, rear gap for the panel'])
        shot(enc_items(B), f'{OUT}/band_corner_close.png', (1.0, -0.55, 0.35), size=(1400, 1200), zoom=1.0, bounds=[[250, -330, 20], [410, -150, 300]],
             labels=['Band close-up, front-right corner: lip 4.5 proud at the rim, bead lower down, plate hooks + tambour ribs inside'])
    if 'plan' in which:
        shot(enc_items(E) + mech_items(G, zmax=430), f'{OUT}/plan.png', (0.0001, 0, 1), size=(1600, 1300), zoom=1.15, persp=False, bounds=[[-430, -340, 0], [430, 340, 400]], labels=['Plan, front = right'])
if __name__ == '__main__': main(sys.argv[1:] or ['hero', 'open', 'exploded', 'section', 'plan', 'band'])
