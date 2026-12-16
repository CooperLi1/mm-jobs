"""2026-12-04 close-ups: G0 snap bushings (d22.225 hole, Heyco SB 875-10) + X10 / X11 joint boxes on the deck, the H0 collar under the deck, and the regulator clamshell in the mast channel.
Renders -> out/render_g0_*.png (out/, because renders/ is not synced to the 2nd Mac).   <cqw venv>/bin/python closeup_g0.py [deck deck_top collar reg reg_open]"""
import os, sys, numpy as np
import g2 as G, scene2 as SC, render2 as R2, sleeve2 as S2
S = SC.sleeve('B'); C = R2.C; OUT = os.path.join(G.HERE, 'out')
LP, LT, LMOV, LBAR = SC.lift()
BLK = (0.10, 0.10, 0.11)
KC = dict(mast=(0.80, 0.81, 0.83), bracket=(0.80, 0.81, 0.83), camera=C['cam'], hood=BLK, mask=BLK, standoffs=(0.6, 0.6, 0.6), usb=(0.85, 0.25, 0.10),
          regbase=(0.22, 0.22, 0.24), reglid=(0.30, 0.30, 0.33), reg=(0.10, 0.45, 0.20), regscrews=(0.75, 0.75, 0.78), psbase=(0.22, 0.22, 0.24), ps11=(0.10, 0.45, 0.20), psscrews=(0.75, 0.75, 0.78))
def mesh(w, col): P, T = SC.tess(w, 0.1, 0.2); return dict(P=P, T=T, color=col)
def extras():
    o = []
    for s_ in (1, -1):
        o.append(mesh(S2.box(186.0, 205.0, *sorted((s_ * 88.0, s_ * 120.0)), 20.5, 29.5), (0.92, 0.80, 0.25)))            # X10 / X11 mated JST-SM joint envelope (electrical r19c)
        o.append(mesh(S2.cyl(251.0 + G.ARM_MODULE['collar']['off_x'], s_ * 50.0, G.ARM_MODULE['collar']['sleeve']['nom'] / 2, -8.0, 39.5), (0.85, 0.25, 0.10)))
        o.append(mesh(S2.cyl(251.0 + G.ARM_MODULE['collar']['off_x'], s_ * 50.0, G.ARM_MODULE['collar']['rib_d'] / 2 - 0.05, G.ARM_MODULE['collar']['z'][0] - 2.0, G.ARM_MODULE['collar']['z'][0] - 2.0 + G.ARM_MODULE['collar']['grip']['length']), (0.15, 0.35, 0.80)))   # grip sleeve (blue), lower end flush with the collar bottom                                    # H0 + U0 riser d10.3 through the grommet
        o.append(mesh(S2.cyl(246.0, s_ * 50.0, 1.75, 2.0, 30.0), (0.95, 0.75, 0.15)))                                   # H0 d8.3 above the U0 split
    return o
def scene(module=True, md=True, lid_dx=0.0, leads=True, hide=()):
    o = [dict(P=LP - [0, 0, LBAR], T=LT[LMOV], color=C['carriage'])]
    for p in S['parts']:
        if p['name'].split()[0] in hide: continue
        o.append(dict(P=p['P'], T=p['T'], color=C[p['key']]))
    if md:
        for P, T in R2._module_md(): o.append(dict(P=P, T=T, color=C['tpu']))
    for k, (P, T) in S['kit'].items():
        if not module and k in ('bracket', 'camera', 'hood', 'mask', 'standoffs'): continue
        dx = lid_dx if k in ('reglid', 'regscrews') else 0.0
        o.append(dict(P=P + [dx, 0, 0], T=T, color=KC.get(k, C['alu'])))
    if leads: o += extras()
    return o
W = sys.argv[1:]
if not W or 'deck' in W: R2.shot(scene(), f'{OUT}/render_g0_deck.png', (-0.55, -1.0, 1.15), size=(1700, 1200), zoom=1.0, fov=16, bounds=[[175, -130, 5], [305, 130, 60]], ground=False,
        labels=['G0 2026-12-04: d22.2 holes at (251, +-50), black Heyco SB 875-10 snap bushings fitted from BELOW (finger ring above the deck, head under it); orange = sleeved H0, yellow rod = U0 data cable; yellow = X10 / X11 joint boxes on TI', 'web hole -> mast opening 7.3; view from rear-right above'])
if not W or 'deck_top' in W: R2.shot(scene(module=False), f'{OUT}/render_g0_deck_top.png', (0.001, -0.001, 1.0), size=(1700, 1300), zoom=1.0, persp=False, bounds=[[170, -150, 0], [320, 150, 35]], ground=False,
        labels=['Top view (stereo module off): G0 bushings, mast opening + 2.0, MD notches, X10 / X11 boxes (yellow, x 186-205, |y| 88-120)'])
if not W or 'reg' in W: R2.shot(scene(leads=False), f'{OUT}/render_g0_reg.png', (1.0, -0.55, 0.35), size=(1300, 1500), zoom=1.0, fov=16, bounds=[[250, -40, 310], [300, 40, 470]], ground=False,
        labels=['Regulator clamshell inside the mast channel at the spare hole pair (y +-16, dz 360): base + lid, 2 x M2x8; orange = USB-C lead (cut, both ends in)', 'tie tongues above / below; wings on the web holes (mount tie not drawn)'])
if not W or 'reg_open' in W: R2.shot(scene(leads=False, lid_dx=22.0, module=False), f'{OUT}/render_g0_reg_open.png', (1.0, -0.75, 0.45), size=(1500, 1300), zoom=1.0, fov=16, bounds=[[255, -32, 322], [300, 32, 398]], ground=False,
        labels=['Clamshell open (lid + 2 screws moved 22 mm forward): green = Pololu S9V11F5 7.62 x 11.43 x 4.17 in its recess, wire bay beside it, cable U-slots, vent slots in the lid'])
if not W or 'collar' in W:
    keep = ('TI', 'G0', 'HCa', 'HCb', 'HCs')
    o = [q for q in scene(md=False, hide=tuple(p['name'].split()[0] for p in S['parts'] if p['name'].split()[0] not in keep))]
    o = o[1:]                                                             # lift carriage off: it hides the collar from below
    R2.shot(o, f'{OUT}/render_g0_collar.png', (-0.9, -1.0, -0.35), size=(1600, 1200), zoom=1.0, fov=16, bounds=[[228, -78, 0], [282, -22, 30]], ground=False,
        labels=['Under the deck (covers + lift hidden, view from rear-right BELOW): bushing head under TI, split H0 collar under it (grips the 20 mm GRIP SLEEVE (blue, dz 8..28, set by the harness gauge) on the H0 (orange); U0 data cable = yellow, loose in the pocket)', 'lift carriage hidden'])
if 'wide' in W: R2.shot(scene(), f'{OUT}/render_g0_wide.png', (1.0, -0.9, 0.55), size=(1600, 1200), zoom=1.0, fov=16, bounds=[[-140, -340, -120], [420, 340, 520]], ground=False,
        labels=['Carriage sleeve + stereo mast: G0 grommets + regulator clamshell (carriage only)'])
if not W or 'ps11' in W: R2.shot(scene(leads=False), f'{OUT}/render_g0_ps11.png', (1.0, -0.7, 0.3), size=(1400, 1300), zoom=1.0, fov=16, bounds=[[255, -34, 50], [295, 34, 150]], ground=False,
        labels=['PS11 carrier (Pololu D36V28F5, green) in the mast channel at the spare hole pair (y +-16, dz 120): plate + 2 posts (board 10 off the plate) + 2 side rails; no roof, both ends open', 'orange = stereo lead: R 18 S-bend through the web slot, jog to y -5, passes beside the carrier'])
