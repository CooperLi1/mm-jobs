"""Front 3/4 hero renders in the SAME camera / framing / size as the layout_g2 inspiration (render_concepts.HERO_CAM / HERO_FIX, 1200 x 1500, zoom 1.22),
lift low and high, plus a side-by-side sheet with lantern_sleeve_parked.png.   <cqw venv>/bin/python render_hero.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ENC = os.path.dirname(HERE); sys.path.insert(0, HERE)
import render as R
sys.path.insert(0, os.path.join(ENC, 'layout_g2')); import render_concepts as RC
L = R.L; OUT = R.OUT
for nm, bar in (('hero_low', L.Z_MIN), ('hero_high', L.Z_MAX)):
    import numpy as np
    import numpy as np
    FIX = RC.HERO_FIX.copy()
    if nm == 'hero_high': FIX[1, 2] = 1800.0           # lift high: the parked arms rise above the inspiration frame -> same camera, frame grown to fit
    lo, hi = FIX.min(0), FIX.max(0) + [0, 0, 20]
    items = []
    for x in R.scene(bar):                       # crop to the inspiration's framing box (stray far vertices would re-frame the camera)
        P, T = R.crop(x['P'], x['T'], lo, hi, True)
        if len(T): items.append(dict(x, P=np.clip(P, lo, hi), T=T))
    RC.shoot(items, f'{OUT}/{nm}.png', RC.HERO_CAM, FIX, (1200, 1500), 1.22); print(nm, flush=True)
from PIL import Image, ImageDraw, ImageFont
F = lambda s: ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', s)
ims = [(os.path.join(ENC, 'layout_g2', 'renders', 'lantern_sleeve_parked.png'), 'Inspiration: layout_g2 C "Moving sleeve" (proxy)'),
       (f'{OUT}/hero_low.png', 'column_v2 on the real robot, lift LOW'), (f'{OUT}/hero_high.png', 'column_v2, lift HIGH (frame grown to fit the arms)')]
W, H, top = 900, 1125, 70; S = Image.new('RGB', (W * 3, H + top + 50), (255, 255, 255)); d = ImageDraw.Draw(S)
for i, (p, t) in enumerate(ims):
    S.paste(Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS), (i * W, top)); d.text((i * W + 20, 20), t, fill=(20, 20, 20), font=F(30))
d.text((20, H + top + 10), 'Same camera, lights, framing and scale. Grey 2 mm acrylic slab 294 x 195 (R36 / R17), white PETG crown overhanging +10 front/rear, +5 sides, glow band, carry handle on the lift cap.', fill=(80, 80, 80), font=F(22))
S.save(f'{OUT}/compare_inspiration.png'); print(f'{OUT}/compare_inspiration.png')
