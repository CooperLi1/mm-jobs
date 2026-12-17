"""2026-12-04 wrist cable exit renders -> out/render_exit3_*.png."""
import os, numpy as np
import g2 as G, scene2 as SC, render2 as R2, sleeve2 as S2, carrier3 as C1, wrist_exit2 as WX
C = R2.C; OUT = os.path.join(G.HERE, 'out'); LP, LT, LMOV, LBAR = SC.lift(); S = SC.sleeve('B'); RED = (0.85, 0.20, 0.10); E = G.WRIST_EXIT
def mesh(w, col, tol=0.1): P, T = SC.tess(w, tol, 0.2); return dict(P=P, T=T, color=col)
def cables():
    o = []
    for k, v in WX.paths().items():
        try: o.append(mesh(S2._lead(v['items'], E['d'] / 2), RED))
        except Exception as ex:
            print('sweep failed', k, ex); p = v['pts'][::6]
            for a, b in zip(p[:-1], p[1:]): o.append(mesh(S2._rod(a, b, E['d'] / 2), RED, 0.3))
    return o
def scene(hide=(), md=True, boards=True):
    o = [dict(P=LP - [0, 0, LBAR], T=LT[LMOV], color=C['carriage'])]
    for p in S['parts']:
        if p['name'].split()[0] not in hide: o.append(dict(P=p['P'], T=p['T'], color=C[p['key']]))
    if md:
        for P, T in R2._module_md(): o.append(dict(P=P, T=T, color=C['tpu']))
    z = np.load(os.path.join(G.HERE, 'cache', 'arm_b_base.npz')); o.append(dict(P=z['P'].astype(float), T=z['T'].astype(np.int64), color=(0.55, 0.56, 0.58)))
    if boards:
        o.append(mesh(C1.carrier(), (0.93, 0.93, 0.90)))
        for i, (k, b) in enumerate(C1.proxies().items()): o.append(mesh(S2.box(*b), (0.10, 0.45, 0.20) if i != 2 else (0.10, 0.35, 0.65)))
    return o + CB
CB = cables()
lab = 'Wrist USB cable exits (red = igus CFBUS.065 bare jacket d 5.5): band wing rear wall at y +-262, U notch 6.5 wide closed from below by a wing tongue; loop R 30 up onto the deck'
R2.shot(scene(), f'{OUT}/render_exit3_rear.png', (-0.75, 0.50, 0.42), size=(1700, 1100), zoom=1.0, fov=18, bounds=[[150, 170, -70], [300, 330, 60]], ground=False, labels=[lab, 'LEFT exit from the rear-left outside, all covers on'])
R2.shot(scene(), f'{OUT}/render_exit3_close.png', (-0.90, 0.10, 0.20), size=(1700, 1100), zoom=1.0, fov=12, bounds=[[185, 225, -62], [215, 290, -15]], ground=False, labels=[lab, 'LEFT exit close: notch top r 3.25 round the jacket, wing tongue under it; left of it the seat plate end in its relief window'])
R2.shot(scene(hide=('BL', 'BR', 'TI'), md=False), f'{OUT}/render_exit3_inside.png', (-0.45, 0.60, 0.65), size=(1700, 1100), zoom=1.0, fov=18, bounds=[[190, 110, -70], [270, 295, 0]], ground=False,
        labels=[lab, 'LEFT, band + TI + module deck hidden: over the gusset and seat plate (dz -40), R 28 turn, tie saddle on the wing (slot pair for one PLT1M-C), tongue'])
R2.shot(scene(hide=('BL', 'BR', 'TI', 'G0', 'HCa', 'HCb', 'HCs', 'TP'), md=False), f'{OUT}/render_exit3_top.png', (0.0, -0.02, 1.0), size=(1700, 1100), zoom=1.0, fov=18, bounds=[[160, -285, -110], [310, 285, 30]], ground=False,
        labels=[lab, 'from ABOVE, bands + TI + decks hidden (+x up): both routes from the injector tie slots; R crosses the bay over the Pi and the regulator plate'])
R2.shot(scene(hide=('BL', 'BR', 'TI', 'KL', 'KR', 'WL', 'WR'), md=False), f'{OUT}/render_exit3_bay.png', (-0.80, -0.25, 0.55), size=(1700, 1100), zoom=1.0, fov=20, bounds=[[160, -140, -125], [270, 140, -20]], ground=False,
        labels=[lab, 'bay from the rear-right above (covers hidden): risers at x 193, level run at dz -36.75; R climbs to dz -30.75 over the -Y wall tab'])
