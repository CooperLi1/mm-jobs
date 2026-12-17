"""carriage_concept_sketch.png: plan, side, front, band sections, removal order. Concept only (no CAD)."""
import os, json
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Polygon, Wedge
import geom as G
from draw import *

CHK = json.load(open(os.path.join(G.HERE, 'out', 'check.json')))
B = G.B_LOW
def z(dz, bar=B): return bar + dz

fig = plt.figure(figsize=(26, 17), dpi=110)
fig.text(0.5, 0.985, 'Carriage sleeve v1: concept sketch.  WHITE foaming-TPU band + WHITE top/bottom sheets, rides with the lift.  '
         'Everything goes on from outside; one screw (M5 x 12 flanged button head) into vendor-tapped threads; the robot runs without it.',
         ha='center', va='top', fontsize=13.5, weight='bold', color=INK)

# ======================================================================= A. PLAN
ax = fig.add_axes([0.01, 0.33, 0.47, 0.62]); ax.set_aspect('equal'); ax.axis('off')
ax.set_xlim(-440, 600); ax.set_ylim(-400, 420)
ax.set_title('A.  Plan, bottom of travel, arms parked (front = right).  Part split, screws, wire space', loc='left', fontsize=12, weight='bold')
# base deck + well (reference)
oc = [(402, 200), (282, 322), (-282, 322), (-402, 200), (-402, -200), (-282, -322), (282, -322), (402, -200)]
poly(ax, oc, fc='none', ec=GREY_D, lw=1, ls=(0, (6, 4)), zorder=1)
ax.text(-395, -350, 'base deck outline (base_v1, z 292), for reference', fontsize=7, color=GREY_D)
rect(ax, G.TUB['x0'], 399.5, -G.TUB['hy'], G.TUB['hy'], fc='#F6E3E1', ec=RED, lw=1.0, ls=(0, (4, 2)), zorder=1)
# column skin (assumed) + uprights
cw = [(G.COL['x'][1], G.COL['lip_hy']), (G.COL['x'][1], G.COL['hy']), (G.COL['x'][0], G.COL['hy']), (G.COL['x'][0], -G.COL['hy']), (G.COL['x'][1], -G.COL['hy']), (G.COL['x'][1], -G.COL['lip_hy']),
      (G.COL['x'][1] - 3, -G.COL['lip_hy']), (G.COL['x'][1] - 3, -G.COL['hy'] + 3), (G.COL['x'][0] + 3, -G.COL['hy'] + 3), (G.COL['x'][0] + 3, G.COL['hy'] - 3), (G.COL['x'][1] - 3, G.COL['hy'] - 3), (G.COL['x'][1] - 3, G.COL['lip_hy'])]
rect(ax, G.COL['x'][0], G.COL['x'][1], -G.COL['hy'], G.COL['hy'], fc=GREY, ec='none', zorder=3, alpha=0.55)
poly(ax, cw, fc=GREY_D, ec=INK, lw=0.8, zorder=3.5)
ax.plot([G.COL['blind_x']] * 2, [-127, 127], color='#6b5e3c', lw=1.5, zorder=13)
for s in (1, -1): rect(ax, -40, 40, s * 60, s * 100, fc=GREY_D, ec=INK, lw=0.5, zorder=4)
ax.text(-55, 0, 'COLUMN WRAP\n(grey acrylic U, column_v1)\nx -115..87, |y| <= 143\nfront lips to |y| 131,\nblinds at x 80', fontsize=7.5, ha='center', va='center', zorder=5, color=INK)
# carriage (dashed, under the sleeve)
car = dict(fc='none', ec=INK, lw=0.7, ls=(0, (3, 2)), zorder=12)
for s in (1, -1):
    rect(ax, G.GUS['tail_x0'], G.GUS['x1'], s * G.GUS['y'][0], s * G.GUS['y'][1], **car)
    rect(ax, G.SEAT['x'][0], G.SEAT['x'][1], s * G.SEAT['y'][0], s * G.SEAT['y'][1], **car)
    rect(ax, G.JB['x'][0], G.JB['x'][1], s * G.JB['y'][0], s * G.JB['y'][1], **car)
    ax.add_patch(Circle((G.J1X, s * G.J1Y), G.RS04['r'], **car))
    rect(ax, G.JS['x'][0], G.JS['x'][1], s * G.JS['y'][0], s * G.JS['y'][1], fc='none', ec=PURPLE, lw=0.8, zorder=12)
rect(ax, G.BAR['x'][0], G.BAR['x'][1], -G.BAR['hy'], G.BAR['hy'], **car)
rect(ax, G.PLATE['x'][0], G.PLATE['x'][1], -G.PLATE['hy'], G.PLATE['hy'], **car)
rect(ax, G.PAN['x'][0], G.PAN['x'][1], -118, 118, **car)
# wire space (under the tops)
rect(ax, G.STEP_X + 2, G.BAR['x'][0], -G.HY_WING + 4, G.HY_WING - 4, fc='#F7D774', ec='none', alpha=0.35, zorder=6)
for s in (1, -1): rect(ax, 78, G.STEP_X, s * G.KEEL_HY, s * (G.HY_COLLAR - 4), fc='#F7D774', ec='none', alpha=0.35, zorder=6)
# --- sleeve parts
hy, wy = G.HY_COLLAR, G.HY_WING
for s in (1, -1):
    t2 = [(G.REAR_X, s * G.IN_HY), (G.REAR_X, s * hy), (G.STEP_X, s * hy), (G.STEP_X, 0), (G.T2_REAR[1], 0), (G.T2_REAR[1], s * 128), (G.T2_REAR[0], s * 128), (G.T2_REAR[0], s * G.IN_HY)]
    poly(ax, t2, fc=WHITE, ec=INK, lw=1.1, zorder=8)
    tc = [(G.STEP_X, s * 165), (G.STEP_X, s * wy), (G.FRONT_X, s * wy), (G.FRONT_X, s * 165)]
    poly(ax, tc, fc=WHITE, ec=INK, lw=1.1, zorder=8, hatch='....')
    ax.add_patch(Circle((G.J1X, s * G.J1Y), G.HOLE_R, fc=GRAPH, ec=INK, lw=0.8, zorder=9))
    ax.plot([G.J1X + G.HOLE_R * 0.5, G.FRONT_X], [s * (G.J1Y + G.HOLE_R * 0.87), s * (G.J1Y + G.HOLE_R * 0.87)], color=RED, lw=1.2, zorder=10)  # slit
    rect(ax, G.JS['x'][0] - 3, G.JS['x'][1] + 3, s * (G.JS['y'][0] - 3), s * (G.JS['y'][1] + 3), fc=GRAPH, ec=INK, lw=0.5, zorder=9)
poly(ax, [(G.STEP_X, -165), (G.FRONT_X, -165), (G.FRONT_X, 165), (G.STEP_X, 165)], fc=WHITE, ec=INK, lw=1.1, zorder=8)
ax.plot([G.STEP_X, G.STEP_X], [-hy, hy], color=INK, lw=1.0, zorder=9)
# band strips: F (front) and S (sides); drawn as a thick white strip with dark edges
def band(path, lab=None):
    p = np.array(path); ax.plot(p[:, 0], p[:, 1], color=INK, lw=7.5, solid_capstyle='butt', zorder=14); ax.plot(p[:, 0], p[:, 1], color='white', lw=5.5, solid_capstyle='butt', zorder=15)
band([(G.FRONT_X - 1.5, -wy), (G.FRONT_X - 1.5, wy)])
for s in (1, -1):
    band([(G.FRONT_X - 12, s * (wy - 1.5)), (G.STEP_X + 1.5, s * (wy - 1.5)), (G.STEP_X + 1.5, s * (hy - 1.5)), (G.REAR_X + 1.5, s * (hy - 1.5)), (G.REAR_X + 1.5, s * (G.IN_HY + 1))])
    rect(ax, G.BAR['x'][0], G.BAR['x'][1], s * wy - 3, s * wy + 3 if s > 0 else s * wy - 3, fc=GRAPH, ec='none', zorder=16)
# B1 outline (bottom, dashed blue) + SB brackets (orange)
for s in (1, -1):
    b1 = [(G.REAR_X, s * G.IN_HY), (G.REAR_X, s * hy), (G.STEP_X, s * hy), (G.STEP_X, s * wy), (G.FRONT_X, s * wy), (G.FRONT_X, s * G.KEEL_HY), (G.T2_REAR[0], s * G.KEEL_HY), (G.T2_REAR[0], s * G.IN_HY)]
    poly(ax, b1, fc='none', ec=BLUE, lw=1.2, ls=(0, (5, 3)), zorder=17)
    sb = [(170, s * (G.GUS['y'][1] + 2.4)), (112, s * (G.GUS['y'][1] + 2.4)), (112, s * 165), (-95, s * 165)]
    p = np.array(sb); ax.plot(p[:, 0], p[:, 1], color=ORANGE, lw=3.2, zorder=18, solid_capstyle='round')
# keel pod K (magenta) under B1
pk = dict(fc='none', ec='#B0307A', lw=1.6, ls=(0, (2, 1.5)), zorder=17)
rect(ax, G.POD['x0'], G.POD['x1'], -G.POD['hy'], G.POD['hy'], **pk)
ax.plot([G.POD['deep_x1']] * 2, [-G.POD['hy'], G.POD['hy']], color='#B0307A', lw=0.8, ls=':', zorder=17)
# screws
for s in (1, -1):
    for x, y, _ in G.SCREWS['K']: screw(ax, x, s * (y + 1), 'side')
    for x, y, _ in G.SCREWS['fit_once']: screw(ax, x, s * (y + 2.4), 'once')
    for x, y, _ in G.SCREWS['T2']: screw(ax, x, s * y, 'top')
    for x, y, _ in G.SCREWS['B1']: screw(ax, x, s * y + (s * 9 if x < 0 else 0), 'bottom')
# parked arms silhouette (semi-transparent)
outline(ax, 'arm', 'top', GRAPH, lw=1.3, fill=GRAPH, falpha=0.10, keep=lambda Bb: Bb[:, 4] > 405, z=19)
ax.text(-20, 290, 'parked arm outline (above the sleeve)', fontsize=7, color=GRAPH, zorder=30)
# dims
dim(ax, (G.FRONT_X + 60, -wy), (G.FRONT_X + 60, wy), '636 = parked-arm width = bar\n(limit 646): adds 0', rot=90, off=(18, 0))
dim(ax, (0, hy), (0, G.PARK_INNER_Y), '30', off=(16, 0))
note(ax, '3 (<= 4): sleeve edge to the column wrap (and to the\nwrap lips / blind at the front), sliding, no finger entry', (-80, 145), (-430, 235), color=RED, fs=7.5)
dim(ax, (G.STEP_X, -372), (G.FRONT_X, -372), 'bar deck x 180..390', color=INK, off=(0, -12))
dim(ax, (G.REAR_X, -372), (G.STEP_X, -372), 'collar x -100..180 (|y| 175)', color=INK, off=(0, -12))
# labels
note(ax, 'T1  bar-deck centre (white 3 mm\nsheet), drops in between the arms', (300, 60), (425, 120))
note(ax, 'TC L/R  turret-base cover (white foam\nTPU), hole r 64 round the J1 RS04, one\nslit (red): spring open, wrap round motor', (370, 270), (425, 310))
note(ax, 'T2 L/R  collar top (white 3 mm sheet), split at y 0;\nU-arms hug the column sides; lifts straight up', (140, 80), (-30, 385), ha='center')
note(ax, 'F  front band (white foam TPU), 636 long', (G.FRONT_X, -60), (425, -60))
note(ax, 'S L/R  side band (white foam TPU):\nwing end, wing rear, step, collar\nside, round the U-arm rear end', (100, -173), (425, -205))
note(ax, 'bar end + JB edge bare, flush at |y| 318\n(no added width)', (299, -318), (425, -290))
note(ax, 'B1 L/R  bottom (white 3 mm sheet,\ndashed blue), slot |y| < 131 for the keel', (240, -G.KEEL_HY), (425, -150), color=BLUE)
note(ax, 'K  keel pod (white PETG print, magenta):\ncloses the keel (flange roots, gussets,\nToF pan) under B1; deep bin x 90..154\nto dz -216 dives into the CLOSED tub', (150, 134), (425, 205), color='#B0307A')
note(ax, 'SB L/R  sleeve bracket (orange): 5052 .190, laser + 3 bends,\nSCS-tapped M5; fitted ONCE to the gusset outer face', (-40, -165), (-430, -230), color=ORANGE)
note(ax, 'WIRE SPACE (yellow): trough x 180..259 behind the bar\n(arm leads from the bar-rear connectors), chin channels\n45 x 43 each side; cable-tie slots in B1 (laser, free)', (220, 200), (-430, 330), color='#9A7A00')
note(ax, 'J1 stop block (purple, fixed):\nnotch in TC, 3 mm round it', (254, -199), (425, -245), color=PURPLE)
note(ax, 'rear stays OPEN: the grey column back\nis whole (chain door, e-stop, LED)', (-100, 0), (-430, 30), color=INK)
note(ax, 'CLOSED WELL TUB (pink, column_v1 lower shell / base):\nwalls on the well edge |y| 161, x -125, floor <= z %.0f;\nnothing visible into the robot at any lift height' % G.TUB['floor'], (-125, -161), (-430, -175), color=RED, fs=7)
# legend
from matplotlib.lines import Line2D
h = [Line2D([], [], marker='o', ls='', mfc=GREEN, mec='white', ms=9, label='M5x12 from ABOVE into a tapped SB top tab (T2): 4'),
     Line2D([], [], marker='D', ls='', mfc=BLUE, mec='white', ms=8, label='M5x12 from BELOW into a tapped seat plate / SB bottom tab (B1, also clamps F/S lips): 6'),
     Line2D([], [], marker='>', ls='', mfc='#B0307A', mec='white', ms=9, label='M5x12 horizontal, from outside: pod K side -> SCS-tapped gusset: 4'),
     Line2D([], [], marker='s', ls='', mfc=INK, mec='white', ms=8, label='M5x12 fitted ONCE: SB -> SCS-tapped gusset (horizontal, from outside): 4'),
     Line2D([], [], color=INK, ls=(0, (3, 2)), lw=0.8, label='carriage parts under the sleeve (plate, gussets, seat plates, bar, JB, ToF pan)')]
fig.legend(handles=h, loc='upper left', bbox_to_anchor=(0.30, 0.175), fontsize=8, frameon=True, ncol=1)

# ======================================================================= B. SIDE
bx = fig.add_axes([0.525, 0.03, 0.20, 0.86]); bx.set_aspect('equal'); bx.axis('off')
bx.set_xlim(-300, 560); bx.set_ylim(-60, 1360)
bx.set_title('B.  Left side (elevation), bottom of travel solid,\ntop of travel dashed; well tub in section', loc='left', fontsize=12, weight='bold')
bx.plot([-430, 560], [0, 0], color=INK, lw=1.2)
for xx in np.arange(-430, 560, 14): bx.plot([xx, xx - 10], [0, -10], color=INK, lw=0.5)
rect(bx, -402, 402, 25.95, 292.95, fc=GREY, ec=INK, lw=0.8, zorder=2)
rect(bx, -402, 402, 288.95, 291.95, fc=WHITE, ec=INK, lw=0.6, zorder=3)
bx.text(-250, 300, 'BASE deck\nz 292', fontsize=7.5, ha='center', zorder=4)
for xw in (-338, 338): bx.add_patch(Wedge((xw, 105), 105, 180, 360, fc=GRAPH, ec='none', zorder=1))
# column skin + top
rect(bx, G.COL['x'][0], G.COL['x'][1], 250, 1252, fc=GREY, ec=INK, lw=0.8, zorder=2, alpha=0.95)
# closed well tub (column_v1 lower shell / base), in section
tub = [(G.TUB['x0'], 291.95), (G.TUB['x0'], G.TUB['floor'] - 3), (G.BASE_BAND_IN_X, G.TUB['floor'] - 3), (G.BASE_BAND_IN_X, G.BASE_DIP)]
pt = np.array(tub); bx.plot(pt[:, 0], pt[:, 1], color=RED, lw=2.2, zorder=4.5)
rect(bx, G.TUB['x0'] + 2, G.BASE_BAND_IN_X - 2, G.TUB['floor'] - 1, 291, fc='#F6E3E1', ec='none', zorder=2.2)
note(bx, 'closed well tub\n(column_v1 / base)\nfloor z <= %.0f' % G.TUB['floor'], (G.TUB['x0'], 200), (-295, 120), color=RED, fs=7)
silhouette(bx, 'lift', 'side', GREY_D, alpha=0.5, z=2.5, keep=lambda Bb: lift_fixed(Bb) & (Bb[:, 5] > 290))
poly(bx, [(G.COL['x'][0], 1252), (G.COL['x'][1], 1252), (G.COL['x'][1], 1345), (G.COL['x'][0], 1345)], fc=WHITE, ec=INK, lw=0.8, zorder=3)
rect(bx, G.COL['x'][0], G.COL['x'][1], 1252, 1275, fc='#FFF6C8', ec=INK, lw=0.5, zorder=3.2)
bx.text(-14, 1310, 'crown (column_v1), overhangs from z 1273', fontsize=6.5, ha='center', zorder=5)
rect(bx, 87, 118, 1285, 1315, fc=GRAPH, ec=INK, lw=0.5, zorder=4); bx.text(122, 1325, 'front camera', fontsize=6.5, va='top')
rect(bx, -150, -115, 1300, 1345, fc=RED, ec=INK, lw=0.5, zorder=4, alpha=0.8); bx.text(-210, 1320, 'rear e-stop\n|y| 40..100', fontsize=6.5, ha='center')
bx.text(-18, 700, 'COLUMN\n(grey,\ncolumn_v1)', fontsize=8, ha='center', rotation=90, va='center', zorder=5)
def carriage_side(bar, ls='-', a=1.0):
    kw = dict(fc='none', ec=INK, lw=0.7, ls=(0, (3, 2)), zorder=12, alpha=a)
    poly(bx, [(x, z(dzz, bar)) for x, dzz in G.GUS_OUTLINE], **kw); poly(bx, [(x, z(dzz, bar)) for x, dzz in G.TAIL], **kw)
    rect(bx, G.BAR['x'][0], G.BAR['x'][1], z(-40, bar), z(0, bar), **kw)
    rect(bx, G.SEAT['x'][0], G.SEAT['x'][1], z(G.SEAT['plate_dz'][0], bar), z(G.SEAT['tab_dz'][1], bar), **kw)
    rect(bx, G.JB['x'][0], G.JB['x'][1], z(10, bar), z(16.35, bar), **kw)
    rect(bx, G.J1X - 60, G.J1X + 60, z(16.35, bar), z(55.85, bar), **kw)
def sleeve_side(bar, ghost=False):
    kw = dict(fc='none' if ghost else WHITE, ec=INK if not ghost else BLUE, lw=1.2, ls=(0, (5, 3)) if ghost else '-', zorder=10 if not ghost else 13)
    pts = [(G.REAR_X, z(G.DZ_BOTTOM, bar)), (G.FRONT_X, z(G.DZ_BOTTOM, bar)), (G.FRONT_X, z(G.DZ_DECK_TOP, bar)), (G.STEP_X, z(G.DZ_DECK_TOP, bar)),
           (G.STEP_X, z(G.DZ_COLLAR_TOP, bar)), (G.REAR_X, z(G.DZ_COLLAR_TOP, bar))]
    poly(bx, pts, **kw)
    if not ghost:
        rect(bx, G.REAR_X, G.FRONT_X, z(G.DZ_BOTTOM, bar), z(G.DZ_BOTTOM + 3, bar), fc='#DCE6F3', ec=BLUE, lw=0.5, zorder=11)
        rect(bx, G.FRONT_X - 3, G.FRONT_X, z(G.DZ_BOTTOM, bar), z(G.DZ_DECK_TOP, bar), fc='#E2DDD4', ec=INK, lw=0.5, zorder=11)
def pod_side(bar, ghost=False):
    P_ = G.POD; pts = [(P_['x0'], z(G.DZ_BOTTOM, bar)), (P_['x0'], z(P_['dz_deep'], bar)), (P_['deep_x1'], z(P_['dz_deep'], bar)), (P_['knee_x'], z(P_['dz_front'], bar)),
                       (P_['x1'], z(P_['dz_front'], bar)), (P_['x1'], z(G.DZ_BOTTOM, bar))]
    poly(bx, pts, fc='none' if ghost else WHITE, ec='#B0307A', lw=1.3, ls=(0, (5, 3)) if ghost else '-', zorder=9.5)
pod_side(B); pod_side(G.B_HIGH, ghost=True)
sleeve_side(B); carriage_side(B)
silhouette(bx, 'arm', 'side', GRAPH, alpha=0.9, z=7, keep=lambda Bb: (Bb[:, 2] > -1) & (Bb[:, 4] > 405))
sleeve_side(G.B_HIGH, ghost=True); carriage_side(G.B_HIGH, a=0.45)
bx.text(G.FRONT_X + 6, z(-20), 'sleeve (white)', fontsize=7.5, va='center', color=INK)
bx.text(G.FRONT_X + 6, z(-20, G.B_HIGH), 'sleeve at the TOP\nof travel (bar 1184)', fontsize=7.5, va='center', color=BLUE)
# clearances
dim(bx, (G.REAR_X + 40, 291.95), (G.REAR_X + 40, z(G.DZ_BOTTOM)), '%.0f (%.0f at the\n-4.8 over-travel)' % (z(G.DZ_BOTTOM) - 291.95, z(G.DZ_BOTTOM) - 4.8 - 291.95), off=(-62, 0))
dim(bx, (250, z(G.DZ_DECK_TOP)), (250, z(G.PARK_LOW)), '%.0f to parked arm' % (G.PARK_LOW - G.DZ_DECK_TOP), off=(-62, 6))
dim(bx, (60, z(G.DZ_COLLAR_TOP, G.B_HIGH)), (60, 1273), '%.0f' % (1273 - z(G.DZ_COLLAR_TOP, G.B_HIGH)), off=(-20, 0))
note(bx, 'at the top of travel: collar top z %.0f, deck top z %.0f;\nthe wrap is flush to z 1252 and the crown\noverhangs start at z 1273 (>= 25 above)' % (z(G.DZ_COLLAR_TOP, G.B_HIGH), z(G.DZ_DECK_TOP, G.B_HIGH)),
     (60, z(G.DZ_COLLAR_TOP, G.B_HIGH)), (110, 1010), color=RED, fs=7)
dim(bx, (140, G.TUB['floor']), (140, z(G.POD['dz_deep'])), '%.0f (25 at the\n-4.8 over-travel)' % (z(G.POD['dz_deep']) - G.TUB['floor']), off=(70, -14))
note(bx, 'K keel pod (magenta) dives into the\nclosed tub at the bottom of travel', (120, z(-180)), (-295, 400), color='#B0307A', fs=7)
note(bx, 'pod front lowest z %.0f vs base band\ndip z 224, 9.5 apart in x: 26 diagonal' % (z(G.POD['dz_front']) - 4.8), (G.POD['x1'], z(G.POD['dz_front'])), (180, 40), color=RED, fs=7)
note(bx, 'deck +23 (4 under the turret, +27)\ncollar -12 | bottom -59 (dz from bar top)', (G.STEP_X, z(G.DZ_DECK_TOP)), (-295, 620), fs=7)
note(bx, 'U-arm rear end x -100\n(open rear)', (G.REAR_X, z(-35)), (-295, 520), fs=7)

# ======================================================================= C. FRONT
cx = fig.add_axes([0.02, 0.02, 0.27, 0.30]); cx.set_aspect('equal'); cx.axis('off')
cx.set_xlim(-420, 420); cx.set_ylim(-30, 1000)
cx.set_title('C.  Front (from +X), bottom of travel, parked', loc='left', fontsize=12, weight='bold')
cx.plot([-420, 420], [0, 0], color=INK, lw=1)
rect(cx, -322.5, 322.5, 25.95, 292.95, fc=GREY, ec=INK, lw=0.8, zorder=2); rect(cx, -322.5, 322.5, 288.95, 291.95, fc=WHITE, ec=INK, lw=0.6, zorder=3)
rect(cx, -G.COL['hy'], G.COL['hy'], 292, 1000, fc=GREY, ec=INK, lw=0.8, zorder=2)
rect(cx, -G.HY_COLLAR, G.HY_COLLAR, z(G.DZ_BOTTOM), z(G.DZ_COLLAR_TOP), fc=WHITE, ec=INK, lw=0.8, zorder=4)
rect(cx, -G.HY_WING, G.HY_WING, z(G.DZ_BOTTOM), z(G.DZ_DECK_TOP), fc=WHITE, ec=INK, lw=1.2, zorder=5)
rect(cx, -G.TUB['hy'] - 3, G.TUB['hy'] + 3, G.TUB['floor'] - 3, 291.95, fc='#F6E3E1', ec=RED, lw=1.6, zorder=3.2)
rect(cx, -G.POD['hy'], G.POD['hy'], z(G.POD['dz_deep']), z(G.DZ_BOTTOM), fc=WHITE, ec='#B0307A', lw=1.2, zorder=3.5)
cx.plot([-G.POD['hy'], G.POD['hy']], [z(G.POD['dz_front'])] * 2, color='#B0307A', lw=0.7, zorder=3.6)
for s in (1, -1):
    rect(cx, s * 318 - (6 if s > 0 else -6), s * 318, z(-40), z(0), fc=GRAPH, ec='none', zorder=6)
dim(cx, (G.POD['hy'], 200), (G.TUB['hy'], 200), '27', off=(0, 14))
dim(cx, (-60, G.TUB['floor']), (-60, z(G.POD['dz_deep'])), '30', off=(16, 0))
silhouette(cx, 'arm', 'front', GRAPH, alpha=0.95, z=7, keep=lambda Bb: Bb[:, 4] > 405)
dim(cx, (-318, z(G.DZ_DECK_TOP) + 25), (318, z(G.DZ_DECK_TOP) + 25), '636 (bar ends, parked arms); limit 646', off=(0, 0))
dim(cx, (-G.HY_COLLAR, z(G.DZ_BOTTOM) - 22), (G.HY_COLLAR, z(G.DZ_BOTTOM) - 22), 'collar 350', color=INK)
cx.text(0, z(-18), 'F band, 82 tall', fontsize=7.5, ha='center', va='center', zorder=8)
note(cx, 'keel pod K in the closed tub:\nsides 27 (>= 25), bottom 30', (120, z(-180)), (200, 110), fs=7, color='#B0307A')
note(cx, 'bar end bare, flush', (316, z(-20)), (330, 470), fs=7)

# ======================================================================= D. SECTIONS (local, 1:1 mm, enlarged)
def section_axes(rect_, title, xl, yl):
    a = fig.add_axes(rect_); a.set_aspect('equal'); a.axis('off'); a.set_xlim(*xl); a.set_ylim(*yl); a.set_title(title, loc='left', fontsize=10, weight='bold'); return a
# D1: front edge at y 165 (x along, dz up)
d1 = section_axes([0.73, 0.66, 0.26, 0.28], 'D1.  Band section, front edge (y 145, x 330..400)', (322, 418), (-75, 40))
rect(d1, 259, 339, -40, 0, fc=GRAPH, ec=INK, lw=0.6); d1.text(336, -20, 'bar', color='white', fontsize=7, ha='right', va='center')
rect(d1, 214, 384, -46.35, -40, fc=GREY_D, ec=INK, lw=0.5); rect(d1, 214, 384, -55.88, -46.35, fc='#9A9A9A', ec=INK, lw=0.5, hatch='////')
d1.text(352, -51, 'seat plate A36 .375 (SCS M5 tap)', fontsize=6.5, va='center')
d1.text(352, -43.2, 'seat tab (gusset)', fontsize=6.5, va='center')
rect(d1, 322, 387, 20, 23, fc=WHITE, ec=INK, lw=0.8); d1.text(326, 26.5, 'TC / T1 top +20..+23', fontsize=7)
rect(d1, 322, 390, -58.88, -55.88, fc='#DCE6F3', ec=BLUE, lw=0.8); d1.text(326, -62.5, 'B1 bottom -59..-56', fontsize=7, color=BLUE)
fpts = [(387, -66), (402, -66), (402, 31), (378, 31), (378, 23), (387, 23), (387, 20), (390, 20), (390, -55.88), (390, -58.88), (379, -58.88), (379, -62.9), (387, -62.9)]
fb = [(390, 28), (399, 28), (399, -62.9), (376, -62.9), (376, -65.9), (402, -65.9), (402, 31), (376, 31), (376, 23)]
poly(d1, [(376, 23), (387, 23), (387, 20), (390, 20), (390, 26), (399, 26), (399, -62.9), (376, -62.9), (376, -65.9), (402, -65.9), (402, 31), (376, 31)], fc='#E2DDD4', ec=INK, lw=0.8, hatch='..')
d1.text(404, -10, 'F band\nfoam TPU\n3 mm skin\n+ grip lips', fontsize=7, va='center')
d1.plot([379, 379], [-75, -46.35], color=BLUE, lw=2.4); d1.scatter([379], [-67.5], marker='D', s=50, c=BLUE, ec='white', zorder=9)
d1.text(370, -72, 'M5x12 from below: F under-lip + B1\ninto the seat plate', fontsize=6.5, color=BLUE, ha='right')
d1.text(300, 33, 'top edge slides into the band lip;\nband lip hooks under B1: no screw in foam alone', fontsize=6.5)
# D2: collar U-arm section at x -75 (y across, dz up)
d2 = section_axes([0.73, 0.38, 0.26, 0.26], 'D2.  Collar U-arm section (x -75, y 140..185)', (138, 200), (-75, 0))
rect(d2, 146, 153, -75, 0, fc=GREY, ec=INK, lw=0.7, hatch='\\\\'); d2.text(149.5, -37, 'column wrap (grey, fixed)', rotation=90, fontsize=7, ha='center', va='center')
rect(d2, 156, 175, -15, -12, fc=WHITE, ec=INK, lw=0.8); d2.text(166, -9.5, 'T2', fontsize=7, ha='center')
rect(d2, 156, 175, -58.88, -55.88, fc='#DCE6F3', ec=BLUE, lw=0.8); d2.text(162, -62, 'B1', fontsize=7, ha='center', color=BLUE)
rect(d2, 162.6, 167.4, -51.05, -19.83, fc=ORANGE, ec=INK, lw=0.5)
rect(d2, 160, 172, -19.83, -15, fc=ORANGE, ec=INK, lw=0.5); rect(d2, 160, 172, -55.88, -51.05, fc=ORANGE, ec=INK, lw=0.5)
d2.text(160, -35, 'SB spine\n5052 .190', fontsize=6.5, ha='right', va='center', color=ORANGE)
poly(d2, [(172, -12), (178, -12), (178, -61.9), (156, -61.9), (156, -58.88), (175, -58.88), (175, -15), (172, -15)], fc='#E2DDD4', ec=INK, lw=0.8, hatch='..')
d2.text(180, -36, 'S band\n(foam\nTPU)', fontsize=7, va='center')
d2.plot([166, 166], [-12, -24], color=GREEN, lw=2.2); d2.scatter([166], [-11], marker='o', s=40, c=GREEN, ec='white', zorder=9)
d2.plot([166, 166], [-68, -51.05], color=BLUE, lw=2.2); d2.scatter([166], [-66], marker='D', s=40, c=BLUE, ec='white', zorder=9)
dim(d2, (153, -30), (156, -30), '3', fs=7, off=(1.5, 3.5))
d2.text(139, -3, 'gap 3 (<= 4) along the whole stroke:\nsheet edges rounded, the wrap must\nbe flush (no screw heads, no steps)', fontsize=6.5, color=RED, va='top')
d2.text(186, -70, 'M5 from above (T2) / below (B1)\ninto SCS-tapped SB tabs', fontsize=6.5, ha='center')
# D3: turret base at J1 (section x 299, y 150..330)
d3 = section_axes([0.73, 0.215, 0.26, 0.15], 'D3.  Turret base at J1 (section x 299, left arm)', (150, 335), (-12, 78))
rect(d3, 150, 318, -40, 0, fc=GRAPH, ec=INK, lw=0.5); rect(d3, 148, 318, 10, 16.35, fc='#8C8C8C', ec=INK, lw=0.5); d3.text(312, 13, 'JB (arm)', fontsize=6, ha='right', va='center', color='white')
rect(d3, 238 - 60, 238 + 60, 16.35, 55.85, fc='#4A4E52', ec=INK, lw=0.5); d3.text(238, 40, 'J1 RS04 stator (fixed)', color='white', fontsize=7, ha='center')
poly(d3, [(238 - 73, 27), (238 + 73, 27), (238 + 73, 75), (238 - 73, 75)], fc='none', ec=INK, lw=0.8, ls=(0, (4, 2)))
d3.text(238, 66, 'turret: rotates (T2 flange r <= 73, underside +27)', fontsize=6.5, ha='center')
for a_, b_ in [(165, 238 - 64), (238 + 64, 318)]: rect(d3, a_, b_, 20, 23, fc=WHITE, ec=INK, lw=0.8, hatch='....')
rect(d3, 150, 165, 20, 23, fc=WHITE, ec=INK, lw=0.8)
dim(d3, (200, 23), (200, 27), '4', fs=7, off=(6, 0)); dim(d3, (298, 30), (302, 30), '4', fs=7, off=(0, 5))
d3.text(152, 70, 'TC (foam TPU) +20..+23, hole r 64:\n4 under the rotating turret (<= 4),\n4 round the fixed stator', fontsize=6.5, va='top', color=INK)
d3.text(152, 30, 'T1', fontsize=7)


# ======================================================================= E. TEXT
g = CHK['grid']; P = CHK['poses']
txt = ('E.  Remove (one 3 mm hex key, 14 screws; lift raised ~400 mm; arms parked):\n'
       ' 1  T2 L/R collar tops: 2 screws each from above, lift straight up\n'
       ' 2  K keel pod: 2 side screws each side (horizontal), drop it down\n'
       ' 3  B1 L/R bottoms: 3 screws each from below, drop down (frees band lips)\n'
       ' 4  F front band: peel forward off the T1/TC front edges\n'
       ' 5  T1 bar-deck centre: lift up between the arms\n'
       ' 6  TC L/R turret covers: open the slit, twist off round the J1 motor\n'
       ' 7  S L/R side bands: peel off sideways.   FIT: reverse.   SB brackets stay.\n\n'
       'Arms (capsule FK, kinematics.json; grid J1..J4 at 20/10/15/30 deg):\n'
       ' named poses, min clearance sleeve (bare carriage):  park %.0f (%.0f),\n'
       '   table_top %.0f (%.0f), floor_ahead %.0f (%.0f), floor_pick %.0f (%.0f)\n'
       ' %d of %d grid poses free of the bare carriage touch the sleeve\n'
       '   (%.1f %%, wrist folded down behind J1 at J1 150..170: already\n'
       '   <= 16 mm from the bare carriage); add the sleeve box to the\n'
       '   controller keep-out (out/check.json)\n\n'
       'Not foam everywhere: T1/T2/B1 are thin sheets, K is a PETG\n'
       'print (stiff hull), TC is foam TPU (flexes round the motor).'
       % (P['park']['sleeve'], P['park']['bare'], P['table_top']['sleeve'], P['table_top']['bare'], P['floor_ahead']['sleeve'], P['floor_ahead']['bare'],
          P['floor_pick']['sleeve'], P['floor_pick']['bare'], g['touch_sleeve_only'], g['free_of_bare_carriage'], g['pct_lost']))
fig.text(0.735, 0.20, txt, fontsize=8.3, va='top', family='monospace', color=INK)
fig.text(0.30, 0.30, 'Finger-trap table (moving sleeve vs fixed):\n'
         ' sleeve edges - wrap/lips/blind 3   (<= 4, sliding)\n'
         ' keel pod - tub walls / floor   27 / 25 (>= 25)\n'
         ' sleeve bottom - base deck      %.0f  (>= 25 incl. over-travel)\n'
         ' collar top - crown overhang    %.0f  (>= 25)\n'
         ' sleeve - e-stop                no overlap in plan\n'
         ' TC - rotating turret           4   (<= 4) *\n'
         ' collar - parked arm            30 / deck - arm %.0f\n'
         ' pod front - base band dip      26  (diagonal)\n'
         '* depends on the real turret underside (+27):\n'
         '  check on the built arm; else open TC to r 98.'
         % (z(G.DZ_BOTTOM) - 4.8 - 291.95, 1273 - z(G.DZ_COLLAR_TOP, G.B_HIGH), G.PARK_LOW - G.DZ_DECK_TOP),
         fontsize=8, va='top', family='monospace', color=INK, bbox=dict(fc='#FBF7F0', ec=GREY_D))
out = os.path.join(G.HERE, 'carriage_concept_sketch.png'); fig.savefig(out, dpi=110); print(out)
