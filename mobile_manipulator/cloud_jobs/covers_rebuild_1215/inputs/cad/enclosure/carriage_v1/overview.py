"""architecture_overview.png: whole-robot enclosure architecture (base + column + carriage sleeve), parked and reaching, grey/white look."""
import os
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Wedge, FancyBboxPatch
import geom as G
from draw import *

LIGHT_EDGE = '#6E6F6D'
def z(dz, bar): return bar + dz
fig = plt.figure(figsize=(26, 15), dpi=110)
fig.patch.set_facecolor('#F4F3F0')
fig.text(0.5, 0.975, 'Enclosure architecture: base (grey band, white deck)  +  column (grey wrap, white crown)  +  carriage sleeve (white foam-TPU band, white sheets).  '
         '\nEvery part goes on from outside; one screw type: M5 x 12 flanged button head into vendor-tapped aluminium / steel.',
         ha='center', va='top', fontsize=11.5, weight='bold', color=INK, wrap=True)

def base(ax, view):
    hw = 402.5 if view == 'side' else 322.5
    for xw in ((-338, 338) if view == 'side' else (-258, 258)):
        ax.add_patch(Wedge((xw, 105), 105, 180, 360, fc=GRAPH, ec='none', zorder=1))
    if view == 'front': ax.add_patch(Wedge((0, 105), 105, 180, 360, fc=GRAPH, ec='none', zorder=1))
    ax.add_patch(FancyBboxPatch((-hw, 25.95), 2 * hw, 266.0, boxstyle='round,pad=0,rounding_size=22', fc=GREY, ec=LIGHT_EDGE, lw=1, zorder=2))
    ax.add_patch(FancyBboxPatch((-hw - 1, 286.95), 2 * hw + 2, 8, boxstyle='round,pad=0,rounding_size=3', fc=WHITE, ec=LIGHT_EDGE, lw=0.8, zorder=3))
    if view == 'side':
        ax.add_patch(FancyBboxPatch((-hw - 4, 36), 8, 28, boxstyle='round,pad=0,rounding_size=3', fc=GREY_D, ec='none', zorder=3))
def column(ax, view):
    x0, x1 = (G.COL['x'] if view == 'side' else (-G.COL['hy'], G.COL['hy']))
    rect(ax, x0, x1, 292, 1252, fc=GREY, ec=LIGHT_EDGE, lw=1, zorder=2)
    rect(ax, x0, x1, 1252, 1275, fc='#FFF4C2', ec=LIGHT_EDGE, lw=0.6, zorder=3)
    ax.add_patch(FancyBboxPatch((x0, 1275), x1 - x0, 70, boxstyle='round,pad=0,rounding_size=14', fc=WHITE, ec=LIGHT_EDGE, lw=1, zorder=3))
    if view == 'side':
        rect(ax, x1, x1 + 25, 1288, 1312, fc=GRAPH, ec='none', zorder=4); rect(ax, x0 - 25, x0, 1288, 1312, fc=GRAPH, ec='none', zorder=4)
        ax.add_patch(Circle((x0 - 18, 1335), 20, fc=RED, ec=INK, lw=0.5, zorder=4))
    else:
        rect(ax, -16, 16, 1288, 1312, fc=GRAPH, ec='none', zorder=4)
def sleeve(ax, bar, view):
    if view == 'side':
        P_ = G.POD
        poly(ax, [(P_['x0'], z(G.DZ_BOTTOM, bar)), (P_['x0'], z(P_['dz_deep'], bar)), (P_['deep_x1'], z(P_['dz_deep'], bar)), (P_['knee_x'], z(P_['dz_front'], bar)),
                  (P_['x1'], z(P_['dz_front'], bar)), (P_['x1'], z(G.DZ_BOTTOM, bar))], fc='#ECE8E1', ec=LIGHT_EDGE, lw=0.8, zorder=1.5 if bar < 500 else 8)
        poly(ax, [(G.REAR_X, z(G.DZ_BOTTOM, bar)), (G.FRONT_X, z(G.DZ_BOTTOM, bar)), (G.FRONT_X, z(G.DZ_DECK_TOP, bar)), (G.STEP_X, z(G.DZ_DECK_TOP, bar)),
                  (G.STEP_X, z(G.DZ_COLLAR_TOP, bar)), (G.REAR_X, z(G.DZ_COLLAR_TOP, bar))], fc=WHITE, ec=LIGHT_EDGE, lw=1.2, zorder=9)
    else:
        rect(ax, -G.POD['hy'], G.POD['hy'], z(G.POD['dz_front'], bar), z(G.DZ_BOTTOM, bar), fc='#ECE8E1', ec=LIGHT_EDGE, lw=0.8, zorder=1.5 if bar < 500 else 8)
        rect(ax, -G.HY_WING, G.HY_WING, z(G.DZ_BOTTOM, bar), z(G.DZ_DECK_TOP, bar), fc=WHITE, ec=LIGHT_EDGE, lw=1.2, zorder=9)
def panel(rect_, title, view, xl, bar, pose):
    ax = fig.add_axes(rect_); ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(*xl); ax.set_ylim(-40, 2250 if pose == 'reach' else 1400)
    ax.set_title(title, fontsize=12, weight='bold', loc='left')
    ax.plot(xl, [0, 0], color=INK, lw=1.2)
    base(ax, view); column(ax, view); sleeve(ax, bar, view)
    if pose == 'park':
        keep = (lambda Bb: (Bb[:, 4] > 405) & (Bb[:, 2] > -1)) if view == 'side' else (lambda Bb: Bb[:, 4] > 405)
        silhouette(ax, 'arm', view, GRAPH, z=10, keep=keep, dz=bar - G.B_LOW)
    else:
        for s in ((1,) if view == 'side' else (1, -1)):
            q = list(G.POSES[pose_q]); q = q if s > 0 else [-q[0], q[1], q[2], q[3], -q[4], -q[5]]
            if view == 'front':
                pts = G.fk(q, bar, s); p = [np.array([pp[1], pp[2]]) for pp in pts]
                for a, b, r, c in [(0, 1, 34, WHITE), (1, 2, 30, GRAPH), (2, 3, 34, WHITE), (3, 4, 30, GRAPH), (4, 5, 28, GRAPH), (5, 6, 22, GRAPH)]:
                    poly(ax, cap_path(p[a], p[b], r), fc=c, ec=INK, lw=0.5, zorder=11)
                poly(ax, cap_path(np.array([s * G.J1Y, bar + 20]), p[0], 40), fc=GRAPH, ec='none', zorder=10.5)
            else:
                arm_capsules(ax, q, bar, view='side', side=s, z=10)
    return ax

pose_q = 'table_top'
a1 = panel([0.01, 0.28, 0.25, 0.60], 'A.  Parked, lift low (side)', 'side', (-480, 640), G.B_LOW, 'park')
a2 = panel([0.24, 0.28, 0.22, 0.60], 'B.  Parked, lift low (front)', 'front', (-420, 420), G.B_LOW, 'park')
a3 = panel([0.44, 0.04, 0.27, 0.86], 'C.  Reaching (table_top pose), lift at the top of travel', 'side', (-480, 900), G.B_HIGH, 'reach')
for ax_ in (a1, a3):
    bar = G.B_LOW if ax_ is a1 else G.B_HIGH
    note(ax_, 'carriage SLEEVE\n(white foam TPU +\nwhite sheets), moves', (G.FRONT_X, z(-15, bar)), (440, z(150, bar)) if ax_ is a1 else (500, z(-250, bar)), fs=8)
    note(ax_, 'COLUMN (grey acrylic U)\n+ crown with glow band', (G.COL['x'][0], 900), (-470, 1000 if ax_ is a1 else 1700), fs=8)
    note(ax_, 'BASE: grey foam-TPU band,\nwhite deck', (-300, 200), (-470, 520 if ax_ is a1 else 600), fs=8)
note(a3, 'keel pod dives into the closed\nwell tub only at the bottom stop', (G.POD['x0'] + 40, z(-200, G.B_HIGH)), (450, 700), fs=8)

leg = (
 'PARTS (made)                          material / process                         screws (removal | fit-once)\n'
 'BASE (base_v1, updated)\n'
 '  band 1, wings 2, rear lid 1          grey foam TPU coil print; white 3 mm acrylic   16 | -\n'
 '  rear bay frame 1                     PETG print                                      2 | -\n'
 '  deck posts 14 (NEW, replace studs     5052 .190 laser+bend, SCS-tapped M5 tabs         - | 14 x M8x12 into the plate\n'
 '   + coupling nuts + captive nuts)      (plate: SCS-tap the 14 shell/stiffener holes M8)\n'
 'COLUMN (column_v1)\n'
 '  wrap U 1, crown 1, e-stop bezel 1    grey 3 mm cast acrylic bent; white PETG          2 | 2 pins\n'
 '  blinds 2 (rollers on the carriage)   PU fabric, spring rollers, Al hook bars          0 | -\n'
 '  brackets 4                           5052 .187, SCS-tapped M5                          - | lift-side bolts\n'
 'CARRIAGE SLEEVE (this, carriage_v1)\n'
 '  T1 deck, T2 L/R collar tops,         white 3 mm acrylic (laser)                       4 (T2) + 6 (B1)\n'
 '   B1 L/R bottoms\n'
 '  F front band, S L/R side bands       white foam TPU coil prints                       held by the sheets\n'
 '  TC L/R turret-base covers            white foam TPU (slit, flexes round J1 motor)      0\n'
 '  K keel pod                           white PETG print                                  4\n'
 '  SB L/R brackets                      5052 .190, SCS-tapped M5                           - | 4\n\n'
 'ONE screw: M5 x 12 ISO 7380-2 flanged button head (3 mm key), + M5 x 15 washer where it bears on foam TPU.\n'
 'Threads only in: SCS-tapped aluminium brackets/posts, seat plates (A36), gussets (6.35 5052). No nuts, no inserts.\n\n'
 'REMOVAL ORDER (whole robot, lift raised ~400):\n'
 ' 1 sleeve: T2 tops (4) > K pod (4) > B1 bottoms (6) > F band > T1 > TC > S bands\n'
 ' 2 column: unhook upper blind > crown (2) > wrap up off its pins, slide off rearward\n'
 ' 3 base:   rear lid (4) > wings (3+3) > band (6)          [bay frame (2) rarely]\n'
 'Each layer comes off without touching the others; the robot runs with any of them off.\n\n'
 'BASE UPDATE for the outside-screw rule: the 18 threaded-rod studs + M8 coupling nuts and the\n'
 '6 captive hex nuts in the bay frame are replaced by 14 bent aluminium posts (2 DXFs) bolted once\n'
 'into SCS-tapped plate holes; every cover screw goes into a tapped post tab (M5, 4.83 = 0.97 D).\n'
 'Same positions and removal counts as base_v1; the band front/rear tabs land on post tabs too.\n\n'
 'WELL: the column lower shell is a CLOSED TUB (walls on the well edge, floor <= z 139): no view\n'
 'into the robot at any height; only the sleeve keel pod enters it (>= 25 all round).')
fig.text(0.70, 0.90, leg, fontsize=7.6, family='monospace', va='top', color=INK,
         bbox=dict(fc='white', ec=GREY_D, pad=8))
from matplotlib.patches import Patch
fig.legend(handles=[Patch(fc=WHITE, ec=LIGHT_EDGE, label='white: deck, sleeve, crown (#F1EDE6)'), Patch(fc=GREY, ec=LIGHT_EDGE, label='grey: base band, column (#A3A4A2)'),
                    Patch(fc=GRAPH, label='graphite: actuators, claws (arm covers later)'), Patch(fc='#FFF4C2', ec=LIGHT_EDGE, label='glow band (LED ring)')],
           loc='lower left', bbox_to_anchor=(0.02, 0.05), fontsize=10, frameon=False)
fig.text(0.02, 0.04, 'Geometry: lift params rev 5.1c, arm rev 7.1 (park from the arm STEP, reach by FK of kinematics.json), base_v1, column_v1 NOTES (23:16).\n'
         'Concept level: column crown / camera / e-stop heights follow column_v1 requests, not the lift yet.', fontsize=8.5, color=GREY_D)
out = os.path.join(G.HERE, 'architecture_overview.png'); fig.savefig(out, dpi=110, facecolor=fig.get_facecolor()); print(out)
