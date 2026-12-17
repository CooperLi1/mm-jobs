"""2026-12-04 keel from below: gusset edge slots (g2.KEEL_SLOT), seat screw head blisters, seat plate window -> out/render_keel_*.png"""
import os, numpy as np
import g2 as G, scene2 as SC, render2 as R2
C = R2.C; OUT = os.path.join(G.HERE, 'out'); LP, LT, LMOV, LBAR = SC.lift(); S = SC.sleeve('B')
def scene():
    o = [dict(P=LP - [0, 0, LBAR], T=LT[LMOV], color=C['carriage'])]
    for p in S['parts']: o.append(dict(P=p['P'], T=p['T'], color=C[p['key']]))
    return o
lab = 'Keel from below: slots 8.35 wide for the lift gusset bottom edges (dz -150, 15.5 below the keel floor -134.5), x 222.5..384.5; head blisters on the 4 seat screw rows'
R2.shot(scene(), f'{OUT}/render_keel_below.png', (0.25, 0.0, -1.0), size=(1700, 1100), zoom=1.0, fov=18, bounds=[[110, -330, -230], [395, 330, -40]], ground=False, labels=[lab, 'straight from below (front = +x, toward the top of the picture side)'])
R2.shot(scene(), f'{OUT}/render_keel_low.png', (1.0, 0.6, -0.35), size=(1700, 1100), zoom=1.0, fov=16, bounds=[[250, -200, -150], [392, 200, 30]], ground=False, labels=[lab, 'front-left below'])
R2.shot(scene(), f'{OUT}/render_keel_slot.png', (0.5, 0.75, -0.6), size=(1700, 1100), zoom=1.0, fov=14, bounds=[[215, 100, -160], [392, 160, -120]], ground=False, labels=[lab, 'LEFT slot close'])
R2.shot(scene(), f'{OUT}/render_keel_wing.png', (-0.3, 0.5, -0.8), size=(1700, 1100), zoom=1.0, fov=16, bounds=[[195, 120, -75], [392, 325, -40]], ground=False, labels=[lab, 'LEFT wing underside from the rear-left below: 8 head blisters, seat plate window, cable exit'])
