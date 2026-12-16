"""Audio LOOK mock-ups on the column_v2 crown (2026-11-29, audio agent request; NOT production: col.py / exports untouched).
Options: base (today), A vent field, B visor band, C micro-perf discs. Features are real cuts at true scale; no internal parts.
    <cqw venv>/bin/python audio_mockup.py [base A B C]  -> renders/audio_<opt>_<34|front|roof>.png"""
import os, sys, math
import numpy as np, cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import col, mesh as M, render as R

XF = col.CX1                                   # crown front face x 124 (wall 2.5 -> inner 121.5)
SPK = (-65.0, 1310.0); DUM_Y = 89.0            # live speaker centre (y, z); dummy mirrored about the camera recess centre y +12
MICS = [(-84.0, -67.0), (-84.0, -23.0), (-40.0, -67.0), (-40.0, -23.0)]

def xcut(y, z, r, depth):
    """cylinder along x, from the front face inward `depth` (plus 2 mm outside)."""
    return cq.Workplane('YZ', origin=(XF - depth, 0, 0)).center(y, z).circle(r).extrude(depth + 2.0)

def slots(yc, depth):
    w = None
    for k in range(6):
        y = yc - 15.0 + 6.0 * k
        s = cq.Workplane('YZ', origin=(XF - depth, 0, 0)).center(y, SPK[1]).slot2D(44.0, 2.5, 90).extrude(depth + 2.0)
        w = s if w is None else w.union(s)
    return w

def disc(yc, depth):
    pts = []; p = 1.8; rr = 28.0 - 0.5
    for j in range(-20, 21):
        zz = j * p * math.sqrt(3) / 2
        for i in range(-20, 21):
            yy = i * p + (p / 2 if j % 2 else 0.0)
            if yy * yy + zz * zz <= rr * rr: pts.append((yc + yy, SPK[1] + zz))
    w = cq.Workplane('YZ', origin=(XF - depth, 0, 0)).pushPoints(pts).circle(0.5).extrude(depth + 2.0)
    return w, len(pts)

def mic_ports():
    return cq.Workplane('XY', origin=(0, 0, col.CZ1 - 4.0)).pushPoints(MICS).circle(0.5).extrude(8.0)

def crown_variant(opt):
    c = col.crown(); extra = []
    if opt == 'A':
        c = c.cut(slots(SPK[0], 3.0)).cut(slots(DUM_Y, 1.0)).cut(mic_ports())
    elif opt == 'C':
        live, n1 = disc(SPK[0], 3.0); dum, n2 = disc(DUM_Y, 1.0); print('disc holes', n1, n2, flush=True)
        c = c.cut(live).cut(dum).cut(mic_ports())
    elif opt == 'B':
        band = cq.Workplane('YZ', origin=(XF - 1.0, 0, 0)).center(0, 1310.0).rect(260.0, 40.0).extrude(10.0).edges('|X').fillet(5.0)   # 1.0 deep (audio agent):
        c = c.cut(band)                                                                                                                   # 1.5 wall, 1.0 skin over ANT2
        fab = cq.Workplane('YZ', origin=(XF - 1.0, 0, 0)).center(0, 1310.0).rect(259.6, 39.6).extrude(1.0).edges('|X').fillet(4.8)      # 1 mm fabric flush with the face
        fab = fab.cut(col.box((XF - 10, XF + 10), (-26.0, 50.0), (1200, 1400)))          # stops at the camera recess (y -24..48)
        extra.append(('fabric', fab))
        g = cq.Workplane('XY', origin=(0, 0, col.CZ1 - 0.5)).center(-62.0, -45.0).rect(45.0, 45.0).extrude(2.0).edges('|Z').fillet(3.5)
        g = g.cut(cq.Workplane('XY', origin=(0, 0, col.CZ1 - 1.0)).center(-62.0, -45.0).rect(43.0, 43.0).extrude(3.0).edges('|Z').fillet(2.5))
        c = c.cut(g).cut(mic_ports())
    return c, extra

def run(opt):
    base = M.fixed()
    if opt == 'base':
        F = base
    else:
        c, extra = crown_variant(opt); P, T = M.tess(c)
        F = [dict(f, P=P, T=T) if f['name'].startswith('C2') else f for f in base]
        for nm, s in extra:
            P2, T2 = M.tess(s); F = F + [dict(name='AUDIO ' + nm, P=P2, T=T2, mat='window', lift=False)]
    M.fixed = lambda force=False, _F=F: _F
    HIGH = R.L.Z_MAX; sc = R.scene(HIGH)
    R.shoot(sc, f'audio_{opt}_34', (1.0, -0.75, 0.38), box=((-200, -260, 900), (260, 260, 1450)), size=(1300, 1500), zoom=1.1)
    R.shoot(sc, f'audio_{opt}_front', (1.0, -0.18, 0.12), box=((40, -165, 1240), (140, 165, 1385)), size=(1600, 900), zoom=1.05)
    R.shoot(sc, f'audio_{opt}_roof', (0.30, -0.12, 1.0), box=((-135, -160, 1335), (135, 160, 1440)), size=(1400, 1200), zoom=1.05)
    M.fixed = _orig

_orig = M.fixed
if __name__ == '__main__':
    for o in (sys.argv[1:] or ['base', 'A', 'B', 'C']): run(o)
