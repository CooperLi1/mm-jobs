"""Whole-robot colour choices, same camera / lights / framing as the inspiration (layout_g2 render_concepts.py HERO_CAM, HERO_FIX, 1200 x 1500,
zoom 1.22, fov 17): base all white vs all grey x carriage sleeve white vs grey; column grey; arms white links with dark motors.
    <cqw venv>/bin/python colours.py   -> renders/colour_<base>_<sleeve>.png + renders/colour_sheet.png (with the inspiration)"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ENC = os.path.dirname(HERE); OUT = os.path.join(HERE, 'renders')
sys.path.insert(0, os.path.join(ENC, 'a_soft_pebble'))
import viz, mesh as M
SP = dict(white=(0.945, 0.93, 0.90), grey=(0.66, 0.665, 0.66), column=(0.74, 0.735, 0.72), joint=(0.20, 0.205, 0.22), wheel=(0.14, 0.145, 0.15),
          metal=(0.70, 0.70, 0.69), dark=(0.11, 0.12, 0.13))
CAM = (1.0, -0.72, 0.36); FIX = np.array([[-430, -430, -30], [470, 430, 1420], [-430, -430, -29.99]], float)
INSP = os.path.join(ENC, 'layout_g2', 'renders', 'lantern_sleeve_parked.png')

def arm_items():
    """white links, dark motors: a solid is a 'motor' (or small dark hardware / gripper) when it is round (two equal bbox sides >= 50) or small."""
    P, T, S, B = M.mech_solids('arms'); d = np.sort(B[:, 1::2] - B[:, 0::2], axis=1)[:, ::-1]
    motor = ((d[:, 0] - d[:, 1] < 0.12 * d[:, 0]) & (d[:, 1] > 50)) | (d[:, 0] < 45)
    m = motor[S]
    return [dict(P=P, T=T[m], color=SP['joint'], spec=0.25, power=30), dict(P=P, T=T[~m], color=SP['white'])]

def items(base, sleeve):
    E = M.enc(); G = M.mech(); o = []
    cb = SP[base]; cs = SP[sleeve]
    for e in E:
        c = cb if e['key'] in ('band', 'deck', 'dome') else (tuple(v * 0.8 for v in cb) if e['key'] == 'knob' else ((0.80, 0.27, 0.22) if e['key'] == 'estop' else SP['metal']))
        o.append(dict(P=e['P'].astype(float), T=e['T'], color=c))
    for g, c in (('wheels', SP['wheel']), ('base', SP['metal']), ('lift_fixed', SP['metal']), ('lift_moving', SP['grey']), ('column', SP['column']), ('sleeve', cs)):
        if g not in G: continue
        P, T = G[g]
        if g in ('base', 'lift_fixed'):                     # hidden inside the enclosure: keep only what can show (rear panel face; lift above the deck)
            cz = P[T].mean(1); T = T[(cz[:, 0] < -385) & (cz[:, 2] > 45)] if g == 'base' else T[cz[:, 2] > 280]
        o.append(dict(P=P, T=T, color=c))
    return o + arm_items()

def main():
    from PIL import Image, ImageDraw, ImageFont
    names = []
    for b in ('white', 'grey'):
        for s in ('white', 'grey'):
            p = f'{OUT}/colour_base-{b}_sleeve-{s}.png'
            viz.shot(items(b, s) + [dict(P=FIX, T=np.array([[0, 1, 2]]), color=viz.BG, opacity=0.0)], p, CAM, (0, 0, 1), True, size=(1200, 1500), ss=2, ground=True, zoom=1.22, fov=17)
            names.append((p, f'base {b}, sleeve {s}')); print(p, flush=True)
    try: fnt = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 30)
    except Exception: fnt = None
    tiles = [(INSP, 'inspiration: C "moving sleeve" (layout_g2)')] + names
    w, h = 600, 750; sheet = Image.new('RGB', (w * len(tiles), h + 60), (255, 255, 255)); dr = ImageDraw.Draw(sheet)
    for i, (p, lab) in enumerate(tiles):
        sheet.paste(Image.open(p).convert('RGB').resize((w, h), Image.LANCZOS), (i * w, 60)); dr.text((i * w + 14, 14), lab, fill=(20, 20, 20), font=fnt)
    sheet.save(f'{OUT}/colour_sheet.png'); print(f'{OUT}/colour_sheet.png')
if __name__ == '__main__': main()
