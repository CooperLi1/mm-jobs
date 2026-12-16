"""2026-12-05 R1 / R3 close-ups (covers design owner): collar side CL with its 2 spine screws (R1, new x 75) on the SB spine, and the deck with TP deleted (R3).
-> out/render_r1r3_*.png.   <cqw venv>/bin/python closeup_r1r3.py"""
import os, numpy as np, cadquery as cq
import g2 as G, scene2 as SC, render2 as R2, sleeve2 as S2
S = SC.sleeve('B', force=True); C = R2.C; OUT = os.path.join(G.HERE, 'out')
LP, LT, LMOV, LBAR = SC.lift()
def mesh(w, col): P, T = SC.tess(w, 0.1, 0.2); return dict(P=P, T=T, color=col)
def screws():                                                              # +y side (CL / SBL): ISO 7380-2 M4x10, head on the band face y 159, tip at y 149
    o = []
    for x, z in G.SCREWS['collar_spine']:
        o.append(mesh(cq.Workplane().add(cq.Solid.makeCylinder(2.0, 10.0, cq.Vector(x, 149.0, z), cq.Vector(0, 1, 0))), (0.85, 0.2, 0.2)))
        o.append(mesh(cq.Workplane().add(cq.Solid.makeCylinder(3.8, 2.2, cq.Vector(x, 159.0, z), cq.Vector(0, 1, 0))), (0.85, 0.2, 0.2)))
    return o
def parts(names):
    return [dict(P=p['P'], T=p['T'], color=C[p['key']]) for p in S['parts'] if p['name'].split()[0] in names]
R2.shot(parts(('CL', 'SBL')) + screws(), f'{OUT}/render_r1r3_collar_out.png', (0.15, 1.0, 0.25), size=(1600, 1100), zoom=1.0, fov=16, bounds=[[-70, 140, -70], [150, 175, 25]], ground=False,
        labels=['R1: collar side CL (white) on the SB spine (grey), 2 x M4x10 (red) at x 20 and NEW x 75, dz -25'])
R2.shot(parts(('SBL',)) + screws() + [dict(P=LP - [0, 0, LBAR], T=LT[LMOV], color=C['carriage'])], f'{OUT}/render_r1r3_spine_in.png', (0.1, -1.0, 0.2), size=(1600, 1100), zoom=1.0, fov=16,
        bounds=[[-70, 120, -70], [150, 175, 25]], ground=False, labels=['R1: SB spine from inside (CL hidden): 2 screw tips (red) at x 20 / 75 through the spine taps'])
R2.shot(parts(('TI', 'BL', 'BR', 'SBL', 'SBR', 'FBL', 'FBR')) + [dict(P=LP - [0, 0, LBAR], T=LT[LMOV], color=C['carriage'])], f'{OUT}/render_r1r3_deck_low.png', (0.6, -0.5, -0.25), size=(1600, 1100), zoom=1.0, fov=18,
        bounds=[[150, -200, -45], [400, 200, 25]], ground=False, labels=['R3: TP pads deleted: TI (white acrylic) over the crossbar, view from below front'])
print('DONE', flush=True)
