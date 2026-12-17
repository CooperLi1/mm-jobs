"""2026-12-04 r7 render: injector r1.4 placed parts (electrical's positions) -> out/render_ib3_*.png. LIFT HIDDEN in the close views (V28)."""
import os, numpy as np
import g2 as G, scene2 as SC, render2 as R2, sleeve2 as S2
S = SC.sleeve('B'); C = R2.C; OUT = os.path.join(G.HERE, 'out'); LP, LT, LMOV, LBAR = SC.lift(); ZP = -108.4
def mesh(w, col): P, T = SC.tess(w, 0.1, 0.2); return dict(P=P, T=T, color=col)
def scene(keep, lift=False):
    o = [dict(P=LP - [0, 0, LBAR], T=LT[LMOV], color=C['carriage'])] if lift else []
    for p in S['parts']:
        if p['name'].split()[0] in keep: o.append(dict(P=p['P'], T=p['T'], color=C[p['key']]))
    o.append(mesh(S2.box(145, 290, -106, 78, -124, -120), (0.75, 0.75, 0.70)))                                     # shelf SH
    o.append(mesh(S2.box(236, 298, 12, 98, -110, ZP), (0.10, 0.45, 0.20)))                                         # board r1.4
    o.append(mesh(S2.box(249.9, 282.1, 84.0, 93.1, ZP, -93.4), (0.90, 0.45, 0.10)))                                # RECOM body
    for x_, y_ in ((252, 86), (280, 86), (252, 91), (280, 91)): o.append(mesh(S2.cyl(x_, y_, 0.5, -93.4, -83.4), (0.95, 0.80, 0.20)))   # 10 mm clear zone, corner posts
    o.append(mesh(S2.box(240.55, 247.95, 90.62, 96.38, ZP, ZP + 7.0), (0.92, 0.92, 0.88)))                         # J7 header
    o.append(mesh(S2.box(241.0, 247.5, 91.0, 96.0, ZP + 7.0, ZP + 9.8), (0.85, 0.85, 0.80)))                       # mated plug top
    o.append(mesh(S2.cyl(245.5, 93.5, 0.8, ZP + 9.8, ZP + 14.6).union(S2.cyl(243.0, 93.5, 0.8, ZP + 9.8, ZP + 14.6)), (0.85, 0.15, 0.15)))   # wires up to the bend start
    for x_, y_ in ((240.55, 90.62), (247.95, 90.62), (240.55, 96.38), (247.95, 96.38)): o.append(mesh(S2.cyl(x_, y_, 0.35, ZP + 9.8, ZP + 16.8), (0.20, 0.45, 0.90)))   # unplug stroke column
    o.append(mesh(S2.cyl(245.5, 82.5, 4.0, ZP, ZP + 12.0), (0.25, 0.25, 0.30)))                                    # C7 (height open: 12 drawn)
    o.append(mesh(S2.box(270.85, 277.15, 76.15, 83.85, ZP, ZP + 6.0), (0.25, 0.25, 0.30)))                         # C9
    return o
lab = 'Injector r1.4 as placed by electrical: green = board 62 x 86, orange = RECOM body (yellow posts = its 10 mm clear zone), white = J7 JST XH header + mated plug, red = J7 wires, blue posts = unplug stroke to 16.8 above the PCB, dark = C7 (12 high drawn, height open) / C9'
R2.shot(scene(('KR',)), f'{OUT}/render_ib3_close.png', (0.6, 1.0, 0.55), size=(1700, 1100), zoom=1.0, fov=16, bounds=[[225, 60, -126], [305, 105, -78]], ground=False, labels=[lab, 'close from the left-front above; LIFT and left keel half HIDDEN, grey slab = shelf SH'])
R2.shot(scene(('KR', 'KL'), lift=True), f'{OUT}/render_ib3_above.png', (0.001, 0.4, 1.0), size=(1700, 1100), zoom=1.0, fov=16, bounds=[[210, 40, -126], [320, 130, -40]], ground=False, labels=[lab, 'from above with the LIFT shown (deck, band, wings, collar hidden): what stands over J7 and the RECOM'])
