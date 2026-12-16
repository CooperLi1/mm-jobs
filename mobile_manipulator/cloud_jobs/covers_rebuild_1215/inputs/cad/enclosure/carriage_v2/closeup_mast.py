"""2026-12-04 close-ups of the TI mast opening (MB / PL deleted): renders -> out/render_mastslot_*.png (out/, because renders/ is not synced to the 2nd Mac).
    <cqw venv>/bin/python closeup_mast.py"""
import os, sys, numpy as np
import g2 as G, scene2 as SC, render2 as R2
S = SC.sleeve('B'); C = R2.C; OUT = os.path.join(G.HERE, 'out')
LP, LT, LMOV, LBAR = SC.lift()
KC = dict(mast=(0.80, 0.81, 0.83), bracket=(0.80, 0.81, 0.83), camera=C['cam'], hood=(0.10, 0.10, 0.11), mask=(0.10, 0.10, 0.11), standoffs=(0.6, 0.6, 0.6), usb=(0.85, 0.25, 0.10))
def scene(ti_up=0.0, module=True, md=True):
    o = [dict(P=LP - [0, 0, LBAR], T=LT[LMOV], color=C['carriage'])]
    for p in S['parts']:
        up = ti_up if p['name'].startswith('TI') else 0.0
        o.append(dict(P=p['P'] + [0, 0, up], T=p['T'], color=C[p['key']]))
    if md:
        for P, T in R2._module_md(): o.append(dict(P=P, T=T, color=C['tpu']))
    for k, (P, T) in S['kit'].items():
        if not module and k not in ('mast', 'usb'): continue
        o.append(dict(P=P, T=T, color=KC.get(k, C['alu'])))
    return o
W = sys.argv[1:]
bd = [[215, -80, -5], [330, 80, 110]]
if not W or 'front' in W: R2.shot(scene(), f'{OUT}/render_mastslot_front.png', (1.0, -0.55, 1.25), size=(1500, 1200), zoom=1.0, fov=16, bounds=bd, ground=False,
        labels=['TI mast opening 2026-12-04: channel outline + 2.0 all round, mouth open, no boot (MB deleted). View from front-above', 'orange = USB-C lead proxy (inside the channel above the web slot dz 60..78)'])
if not W or 'rear' in W: R2.shot(scene(), f'{OUT}/render_mastslot_rear.png', (-1.0, -0.45, 1.1), size=(1500, 1200), zoom=1.0, fov=16, bounds=bd, ground=False,
        labels=['Rear-above: the USB lead (orange) on the web REAR face through the 15 x 10.5 TI notch, then through the web slot into the channel'])
if not W or 'top' in W: R2.shot([o for o in scene(module=False) if o['P'][:, 2].min() < 60 or True], f'{OUT}/render_mastslot_top.png', (0.001, -0.001, 1.0), size=(1500, 1200), zoom=1.0, persp=False, bounds=[[225, -75, 0], [320, 75, 30]], ground=False,
        labels=['Top view: even 2.0 gap round the channel; rear notch for the lead; G0 grommet holes at (251, +-50)'])
if not W or 'ti_lift' in W: R2.shot(scene(ti_up=250.0, module=False), f'{OUT}/render_mastslot_ti_lift.png', (1.0, -0.8, 0.5), size=(1300, 1500), zoom=1.0, fov=16, bounds=[[120, -340, -80], [400, 340, 480]], ground=False,
        labels=['Service: stereo module off (2 x M4x8), 2 x M4x10 out, TI lifts straight up over the mast; lead + loop stay in the channel'])
if not W or 'wide' in W: R2.shot(scene(), f'{OUT}/render_mastslot_wide.png', (1.0, -0.9, 0.55), size=(1600, 1200), zoom=1.0, fov=16, bounds=[[-140, -340, -120], [420, 340, 520]], ground=False,
        labels=['Carriage sleeve + stereo mast, MB / PL deleted (carriage only, no column / base)'])
