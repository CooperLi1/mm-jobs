"""2026-12-04 render: injector board r1.4 envelope in the keel -> out/render_ib_*.png"""
import os, numpy as np
import g2 as G, scene2 as SC, render2 as R2, sleeve2 as S2
S = SC.sleeve('B'); C = R2.C; OUT = os.path.join(G.HERE, 'out'); LP, LT, LMOV, LBAR = SC.lift()
def mesh(w, col): P, T = SC.tess(w, 0.1, 0.2); return dict(P=P, T=T, color=col)
def scene(hide, lift=False):
    o = [dict(P=LP - [0, 0, LBAR], T=LT[LMOV], color=C['carriage'])] if lift else []
    for p in S['parts']:
        if p['name'].split()[0] in hide: continue
        o.append(dict(P=p['P'], T=p['T'], color=C[p['key']]))
    o.append(mesh(S2.box(236, 298, 12, 78, -110, -108.4), (0.10, 0.45, 0.20)))                # r1.3 outline
    o.append(mesh(S2.box(236, 298, 78, 98, -110, -108.4), (0.20, 0.75, 0.30)))                # + 20 in +y (r1.4)
    o.append(mesh(S2.box(240, 294, 80, 96, -108.4, -93.4), (0.90, 0.45, 0.10)))               # 15 mm tall body zone on the new strip (position not given: shown on the strip)
    o.append(mesh(S2.box(145, 290, -106, 78, -124, -120), (0.75, 0.75, 0.70)))                # shelf SH
    return o
lab = 'Injector board r1.4 envelope: dark green = r1.3 outline (x 236-298, y 12-78), light green = +20 mm in +y, orange = 15 mm tall body zone (RECOM position not given), grey slab = shelf SH'
H = ('TI', 'BL', 'WL', 'KL', 'CL', 'CB', 'G0', 'HCa', 'HCb', 'HCs', 'TP', 'GP', 'SBL', 'FBL')
R2.shot(scene(H), f'{OUT}/render_ib2_side.png', (0.35, 1.0, 0.45), size=(1700, 1100), zoom=1.0, fov=16, bounds=[[130, -160, -230], [400, 110, -50]], ground=False,
        labels=[lab, 'from the left (+y) above: LIFT HIDDEN, left keel / wing / band / collar and TI hidden; right keel half shown'])
R2.shot(scene(H + ('BR', 'WR', 'CR', 'SBR', 'FBR')), f'{OUT}/render_ib2_front.png', (1.0, 0.45, 0.5), size=(1700, 1100), zoom=1.0, fov=16, bounds=[[130, -160, -230], [400, 110, -50]], ground=False,
        labels=[lab, 'from front-left above: LIFT HIDDEN, only the right keel half shown'])
