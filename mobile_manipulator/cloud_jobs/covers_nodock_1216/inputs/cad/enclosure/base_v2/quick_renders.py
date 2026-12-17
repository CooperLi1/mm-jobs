"""Enclosure-only renders of the final v2 model (white): whole set, front corner close-up, rear (lintel over the rear panel), band segments exploded."""
import numpy as np, render as R, mesh as M
E = M.enc(); W = (238/255, 238/255, 235/255); G = (215/255, 217/255, 220/255)                     # user palette 2026-11-30: white covers, light-grey band
def its(explode=0.0):
    o = []
    for e in E:
        if e['key'] == 'steel': continue
        c = G if e['key'] == 'band' else W if e['key'] in ('deck', 'dome') else ((0.80, 0.27, 0.22) if e['key'] == 'estop' else (0.62, 0.62, 0.60))
        o.append(dict(P=e['P'].astype(float) + explode * np.asarray(e['ex'], float), T=e['T'], color=c))
    return o
R.shot(its(), 'renders/v2_enclosure_only.png', (1.0, -0.72, 0.45), size=(1500, 1100), zoom=1.15, labels=['base v2: white covers + light-grey band (palette 2026-11-30), rolled top edge R26, flush deck + 2 mm shadow line'])
R.shot(its(), 'renders/v2_corner_close.png', (1.0, -0.6, 0.5), size=(1400, 1100), zoom=1.0, bounds=[[200, -330, 150], [410, -120, 300]], labels=['front-right corner: roll R26, top strip, shadow line, deck tucked inside the band (no overhang)'])
R.shot(its(), 'renders/v2_rear.png', (-1.0, 0.3, 0.35), size=(1400, 1100), zoom=1.1, labels=['rear: lintel laps the panel top, band-end returns, rear seam with shadow groove; d1 battery dome flush with the deck edge'])
R.shot(its(), 'renders/v2_dome.png', (-0.8, 0.9, 0.55), size=(1400, 1100), zoom=1.0, bounds=[[-410, -200, 200], [-120, 330, 530]], labels=['d1 battery dome: white PETG, R26 roll, 45 deg foot flare into the deck, 2 mm shadow line to the wings'])
R.shot(its(), 'renders/v2_vents.png', (0.15, -1.0, 0.25), size=(1600, 900), zoom=1.0, bounds=[[-360, -340, 20], [220, -300, 300]], labels=['right side: PS1 intake 27 slots (z 112-178), fan exhaust 8 slots (z 201-261); dock rev 1.2 window z 56.3-102.25 with the metal guide shoe (grey)'])
R.shot(its(), 'renders/v2_vents_L.png', (0.15, 1.0, 0.25), size=(1600, 900), zoom=1.0, bounds=[[-360, 300, 20], [220, 340, 300]], labels=['left side: DDR convection 13 + 5 slots (z 112-262), lift-drive field 8 slots, fan-L intake 10 slots (z 112-185); dock window + guide shoe'])
R.shot(its(1.0), 'renders/v2_exploded.png', (1.0, -0.9, 0.6), size=(1600, 1300), zoom=1.05, labels=['exploded: 6 band segments slide on sideways; wings + 2 joint backers + battery dome drop on; 10 x M8x20 (2 with a d24 washer)'])
R.shot(its(), 'renders/v2_seamlock.png', (0.3, -0.6, 0.7), size=(1300, 1000), zoom=1.0, bounds=[[110, 240, 240], [180, 330, 300]], labels=['L front side seam x 150: SL1 seam-lock nut block under the shelf (deck screw at (145, 278) clamps wing + both band shelves to it)'])
R.shot(its(), 'renders/v2_dip_mouth.png', (1.0, -0.55, 0.6), size=(1400, 1000), zoom=1.0, bounds=[[330, -215, 195], [415, 215, 300]], labels=['front dip (2026-11-30 rework): U opening R4, sides flush with the D1 wall, 10 mm cap frame R14 / rims R1.5, roll edge R1.5'])
R.shot(its(), 'renders/v2_dip_mouth_L.png', (0.7, 0.9, 0.8), size=(1300, 1000), zoom=1.0, bounds=[[350, 140, 200], [415, 215, 300]], labels=['dip mouth, left: mouth block closes the D1 corner, no fins / slivers'])
R.shot(its(), 'renders/v2_dome_seat.png', (0.5, 1.0, 0.9), size=(1300, 1000), zoom=1.0, bounds=[[-200, 120, 280], [-125, 200, 320]], labels=['dome joint seat: U slot open to the wing (head clamps toe + wing), toe r3 flush with the wing top, rims R1.2'])
R.shot(its(), 'renders/v2_selfplug_BFL.png', (1.0, 0.9, 0.25), size=(1400, 1000), zoom=1.0, bounds=[[260, 160, 120], [420, 340, 300]], labels=['2026-12-03 BF-L chamfer: self-plug inlet, 3 plain holes (socket d34.6 + 2 x d9.6), nothing else'])
