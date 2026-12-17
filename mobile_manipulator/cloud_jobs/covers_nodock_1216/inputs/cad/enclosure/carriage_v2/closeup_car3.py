"""2026-12-04 EC1 renders -> out/render_car3_*.png (concept: carrier alone, loaded, in the carriage from below / front)."""
import os, numpy as np
import g2 as G, scene2 as SC, render2 as R2, sleeve2 as S2, carrier3 as C1
C = R2.C; OUT = os.path.join(G.HERE, 'out'); LP, LT, LMOV, LBAR = SC.lift()
def mesh(w, col): P, T = SC.tess(w, 0.1, 0.2); return dict(P=P, T=T, color=col)
car = mesh(C1.carrier(), (0.93, 0.93, 0.90))
COL = [(0.10, 0.45, 0.20), (0.10, 0.55, 0.30), (0.10, 0.35, 0.65), (0.20, 0.20, 0.60), (0.80, 0.30, 0.60), (0.95, 0.55, 0.10), (0.95, 0.75, 0.10)]
def boards():
    o = [mesh(S2.box(*b), COL[i % len(COL)]) for i, (k, b) in enumerate(C1.proxies().items()) if 'regulator' not in k] + [mesh(C1.plate(), (0.15, 0.20, 0.60))]
    o += [mesh(w, (0.80, 0.68, 0.25)) for w in C1.standoffs()]
    return o
def lift(): return [dict(P=LP - [0, 0, LBAR], T=LT[LMOV], color=C['carriage'])]
lab = 'EC1 one-piece electronics carrier (PETG): floor with windows, -Y wall (regulator plate), +Y wall (top board on brass standoffs), Pi pads, injector holes, tie post'
R2.shot([car], f'{OUT}/render_car3_alone.png', (0.55, -0.75, 0.6), size=(1700, 1100), zoom=1.0, fov=18, bounds=[[140, -125, -128], [305, 125, -50]], ground=False, labels=[lab, 'carrier alone, from the front-right above (+x to the right-front)'])
R2.shot([car], f'{OUT}/render_car3_alone2.png', (-0.5, 0.8, 0.55), size=(1700, 1100), zoom=1.0, fov=18, bounds=[[140, -125, -128], [305, 125, -50]], ground=False, labels=[lab, 'carrier alone, from the rear-left above: +Y wall (top board standoff holes + 2 gusset bosses) in front'])
R2.shot([car] + boards(), f'{OUT}/render_car3_loaded.png', (0.55, -0.75, 0.6), size=(1700, 1100), zoom=1.0, fov=18, bounds=[[140, -125, -140], [305, 125, -40]], ground=False,
        labels=['EC1 loaded on the bench: green = top board + Pi 5, blue = injector, dark blue = MP1584 plate (electrical STEP) on the -Y wall', 'brass = bought F-F standoffs (top board M3 x 10, injector M3 x 10, Pi M2.5 x 6); 2 open WAGO pockets on the floor'])
R2.shot(lift() + [car] + boards(), f'{OUT}/render_car3_below.png', (0.35, -0.45, -0.85), size=(1700, 1100), zoom=1.0, fov=20, bounds=[[110, -150, -140], [320, 150, -20]], ground=False,
        labels=['EC1 in the carriage, from below-front-right; keel halves, wings and bands HIDDEN (service state)', 'the carrier goes straight up between the gussets; 6 x M3 from outside the gussets'])
R2.shot(lift() + [car] + boards(), f'{OUT}/render_car3_side.png', (0.05, -1.0, 0.12), size=(1700, 1100), zoom=1.0, fov=20, bounds=[[110, -150, -140], [320, 150, 10]], ground=False,
        labels=['EC1 in the carriage, from the -Y side (covers hidden): the -Y gusset is in front, its 4 fixing holes carry the carrier bosses'])
