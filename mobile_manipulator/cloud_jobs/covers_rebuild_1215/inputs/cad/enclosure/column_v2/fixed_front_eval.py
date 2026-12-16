"""Coordinator's alternative: FIXED 2 mm front panel with two narrow brush-lined slots for the gussets. Plan section through the carriage
(real lift STEP 23:58 sliced at z = bar - 100 and bar - 30, lift mid) + the numbers.  -> renders/fixed_front_eval.png"""
import os, sys
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Rectangle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import col, mesh as M
L = col.L; Mm = M.mech(); bar = (L.Z_MIN + L.Z_MAX) / 2
def slice_z(P, T, z0):
    a = P[T]; s = a[:, :, 2] - z0; m = (s.min(1) < 0) & (s.max(1) > 0); out = []
    for tri, sv in zip(a[m], s[m]):
        pts = [tri[i] + sv[i] / (sv[i] - sv[j]) * (tri[j] - tri[i]) for i, j in ((0, 1), (1, 2), (2, 0)) if (sv[i] < 0) != (sv[j] < 0)]
        if len(pts) == 2: out.append([(pts[0][0], pts[0][1]), (pts[1][0], pts[1][1])])
    return out
fig, axs = plt.subplots(1, 2, figsize=(22, 10))
for ax, dz in zip(axs, (-100.0, -30.0)):
    z = bar + dz
    P, T = Mm['lift_moving']; ax.add_collection(LineCollection(slice_z(P + [0, 0, bar - Mm['bar0']], T, z), colors='#d1495b', linewidths=0.8))
    P, T = Mm['lift_fixed']; ax.add_collection(LineCollection(slice_z(P, T, z), colors='#888', linewidths=0.6))
    W = [f for f in M.fixed() if f['name'].startswith('C1')][0]; ax.add_collection(LineCollection(slice_z(W['P'], W['T'], z), colors='k', linewidths=1.5))
    for sg in (1, -1):    # hypothetical front panel 84..87 with slots |y| 113.25..130.35
        ax.add_patch(Rectangle((84, -113.25), 3, 226.5, fc='#9fb7d0', ec='#3b6ea5', alpha=0.7))
        ax.add_patch(Rectangle((84, sg * 113.25 if sg > 0 else -130.35), 3, 17.1, fc='#f2c14e', ec='#9a6b00', alpha=0.8))
    ax.axvline(90, color='#d1495b', ls=':', lw=1); ax.text(91, -150, 'carriage_v2 collar\n(moving, 3 mm outside)', color='#d1495b', fontsize=9)
    ax.set_xlim(20, 140); ax.set_ylim(-160, 160); ax.set_aspect('equal'); ax.grid(alpha=0.2)
    ax.set_title(f'plan at z = bar {dz:+.0f} (lift mid): red = carriage (moving), grey = fixed lift, black = wrap', fontsize=11, loc='left')
    ax.text(22, 140, 'blue = hypothetical fixed front 84..87 (2-3 mm), yellow = brush-lined slots |y| 113.25..130.35 (17.1 wide)\n'
            'only the flange + gusset stack (|y| 116.25..127.35) crosses x 82..88; block-screw heads reach x 79 (|y| <= 96.5),\n'
            'gusset nylocs x 95..108 (|y| 107..116)', fontsize=8.5)
fig.suptitle('Fixed front with two slots: the geometry passes (slots 17.1 wide, 3 mm to the gussets), the PANEL does not:\n'
             'the 226 x 958 centre strip has no support between the crown and the shoe (the moving carriage web is 7-10 mm behind it, the moving sleeve 3 mm in front)\n'
             'push 50 N mid-height:  2 mm acrylic 1900 mm (fails) | 3 mm acrylic 570 | 3 mm Al 26 | 5 mm Al 5.6 (2.9 kg; gap to the screw heads 3)  -> contact with the moving carriage',
             fontsize=12, fontweight='bold')
plt.tight_layout(); p = os.path.join(HERE, 'renders', 'fixed_front_eval.png'); fig.savefig(p, dpi=85); print(p)
