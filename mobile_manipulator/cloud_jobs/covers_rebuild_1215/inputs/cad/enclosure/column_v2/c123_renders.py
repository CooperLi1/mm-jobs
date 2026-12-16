"""2026-12-05 covers tier 3: close-ups of the new column fixings (C1 ring -> wrap, C2 D2 -> D1 and D1 x-seam ties, C3 C8b Z) with the screw heads
and nuts drawn (black). Uses render.py's scene / shoot. -> renders/c123_*.png"""
import os, sys
import numpy as np, cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render as R, col, mesh as M

def cyl(p, d, r, h):
    return cq.Workplane('XY').add(cq.Solid.makeCylinder(r, h, cq.Vector(*p), cq.Vector(*d)))
def hexn(p, d, af, h):
    d = np.array(d, float); d /= np.linalg.norm(d)
    pl = cq.Plane(origin=tuple(p), xDir=(0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0), normal=tuple(d))
    return cq.Workplane(pl).polygon(6, af / np.cos(np.pi / 6)).extrude(h)

def hardware():
    out = []; HY, X1 = col.HY, col.X1
    Rr = col.WRAP_RING; sy0, sy1 = col.wrap_ring_slot_y()
    for sg in (1, -1):
        for x in Rr['x']:
            out.append(cyl((x, sg * (HY + 2.3), Rr['z']), (0, sg, 0), 2.85, 1.65)); out.append(cyl((x, sg * (HY + 2.3), Rr['z']), (0, -sg, 0), 1.5, Rr['L']))
            out.append(hexn((x, sg * (sy1 - 0.2), Rr['z']), (0, -sg, 0), 5.5, 4.0))
    T = col.D2_TIES
    for sg in (1, -1):
        for x in T['x']:
            p = (x, sg * (HY - T['off']), col.SHOE_Z + T['ear'][2]); out.append(cyl(p, (0, 0, 1), 4.5, 2.2)); out.append(cyl(p, (0, 0, -1), 2.0, T['L']))
            out.append(hexn((x, sg * (HY - T['off']), col.SHOE_Z), (0, 0, -1), 7.0, 5.0))
    T = col.D1_TIES; zl = col.FLOOR_Z - col.DOCK['t']
    for sg in (1, -1):
        for x, y in T['pts']:
            p = (x, sg * y, col.FLOOR_Z); out.append(cyl(p, (0, 0, 1), 4.5, 2.2)); out.append(cyl(p, (0, 0, -1), 2.0, T['L']))
            out.append(hexn((x, sg * y, zl), (0, 0, -1), 7.0, 5.0))
    Z = col.C8B_Z
    for sg in (1, -1):
        for z in Z['z']:
            p = (X1, sg * col.c8b_screw_y(), z); out.append(cyl(p, (1, 0, 0), 4.5, 2.2)); out.append(cyl(p, (-1, 0, 0), 2.0, Z['L']))
            out.append(hexn((X1 - col.PANEL['t'] - Z['t'], sg * col.c8b_screw_y(), z), (-1, 0, 0), 7.0, 5.0))
    return out

def scene2(bar, **kw):
    items = R.scene(bar, **kw)
    for h in hardware():
        P, T = M.tess(h, 0.05, 0.1); items.append(R.it(P, T, 'black'))
    return items

L = col.L; LOW, HIGH = L.Z_MIN, L.Z_MAX
JOBS = {
    'c123_ring_tab_out': lambda: R.shoot(scene2(HIGH), 'c123_ring_tab_out', (0.25, 1.0, 0.15), box=((-80, 100, 1180), (80, 175, 1290)), size=(1400, 900)),
    'c123_ring_boss_in': lambda: R.shoot(scene2(HIGH), 'c123_ring_boss_in', (0.15, -1.0, 0.35), box=((-70, 128, 1215), (60, 152, 1251.5)), size=(1400, 800)),
    'c123_d2_ear_in': lambda: R.shoot(scene2(LOW, sleeve=False), 'c123_d2_ear_in', (0.2, -1.0, 0.7), box=((-75, 125, 262), (-5, 156, 320)), size=(1200, 900)),
    'c123_d1_tie_top': lambda: R.shoot(scene2(HIGH, sleeve=False), 'c123_d1_tie_top', (0.35, 0.35, 1.0), box=((95, 105, 115), (175, 185, 160)), size=(1200, 1000)),
    'c123_d1_tie_under': lambda: R.shoot(scene2(HIGH, sleeve=False), 'c123_d1_tie_under', (0.35, 0.45, -1.0), box=((100, 110, 110), (165, 185, 132)), size=(1200, 1000)),
    'c123_c8_front_top': lambda: R.shoot(scene2(HIGH), 'c123_c8_front_top', (1.0, -0.45, 0.25), box=((60, -130, 1150), (160, 130, 1290)), size=(1400, 1000)),
    'c123_c8b_back_top': lambda: R.shoot(scene2(LOW, sleeve=False), 'c123_c8b_back_top', (-1.0, -0.5, 0.3), box=((80, -80, 1170), (116, 80, 1250)), size=(1400, 900)),
    'c123_c8_front_low': lambda: R.shoot(scene2(LOW), 'c123_c8_front_low', (1.0, -0.45, 0.35), box=((60, -130, 100), (200, 130, 330)), size=(1400, 1000)),
}
if __name__ == '__main__':
    for n in (sys.argv[1:] or list(JOBS)): JOBS[n]()
