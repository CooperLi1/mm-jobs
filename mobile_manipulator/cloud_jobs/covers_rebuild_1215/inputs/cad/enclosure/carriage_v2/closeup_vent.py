"""2026-12-04 renders of the high exhaust field in the band front wall -> out/render_vent_*.png"""
import os, sys, numpy as np
import g2 as G, scene2 as SC, render2 as R2, sleeve2 as S2
S = SC.sleeve('B'); C = R2.C; OUT = os.path.join(G.HERE, 'out')
LP, LT, LMOV, LBAR = SC.lift()
def scene(lift=True, keep=None, md=True):
    o = [dict(P=LP - [0, 0, LBAR], T=LT[LMOV], color=C['carriage'])] if lift else []
    for p in S['parts']:
        if keep and p['name'].split()[0] not in keep: continue
        o.append(dict(P=p['P'], T=p['T'], color=C[p['key']]))
    if md and not keep:
        for P, T in R2._module_md(): o.append(dict(P=P, T=T, color=C['tpu']))
    if not keep:
        for k, (P, T) in S['kit'].items(): o.append(dict(P=P, T=T, color=C['alu']))
    return o
lab = 'High exhaust field (packaging O7): 76 slots 3 x 27 in the band FRONT wall, |y| 3..114, dz -46..-19 and -16..+11, 61.6 cm2 free'
R2.shot(scene(), f'{OUT}/render_vent_front.png', (1.0, 0.001, 0.02), size=(1800, 900), zoom=1.0, persp=False, bounds=[[380, -335, -150], [392, 335, 40]], ground=False, labels=[lab, 'straight from the front (orthographic)'])
R2.shot(scene(), f'{OUT}/render_vent_34.png', (1.0, -0.8, 0.45), size=(1700, 1200), zoom=1.0, fov=16, bounds=[[100, -335, -240], [400, 335, 80]], ground=False, labels=[lab, 'front-right above: how it reads on the whole carriage'])
R2.shot(scene(), f'{OUT}/render_vent_close.png', (1.0, -0.5, 0.3), size=(1700, 1100), zoom=1.0, fov=16, bounds=[[330, -135, -75], [392, 135, 30]], ground=False, labels=[lab, 'close, front-right'])
R2.shot(scene(), f'{OUT}/render_vent_low.png', (1.0, 0.6, -0.35), size=(1700, 1100), zoom=1.0, fov=16, bounds=[[250, -200, -150], [392, 200, 30]], ground=False, labels=[lab, 'front-left BELOW (lift raised, seen from a seated position)'])
R2.shot(scene(lift=True, keep=('BL', 'BR', 'FBL', 'FBR', 'KL', 'KR', 'TP')), f'{OUT}/render_vent_inside.png', (-1.0, -0.35, 0.55), size=(1700, 1100), zoom=1.0, fov=16, bounds=[[300, -150, -70], [392, 150, 25]], ground=False,
        labels=[lab, 'from INSIDE looking forward (TI, wings, collar, kit hidden; lift carriage shown): what stands behind the field'])
