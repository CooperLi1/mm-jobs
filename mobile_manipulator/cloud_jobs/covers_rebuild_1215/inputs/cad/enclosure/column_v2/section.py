"""Sections through the well closure at the lift BOTTOM stop and TOP stop (y = 0 centre plane and y = 124 gusset plane).
Real meshes (lift / base / base enclosure) are sliced; enclosure parts and the sleeve proxy are cut from col.py.  -> renders/well_sections.png"""
import os, sys
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import col, mesh as M
L = col.L; Mm = M.mech()
def slice_mesh(P, T, y0):
    a = P[T]; s = a[:, :, 1] - y0; m = (s.min(1) < 0) & (s.max(1) > 0); a, s = a[m], s[m]; segs = []
    for tri, sv in zip(a, s):
        pts = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            if (sv[i] < 0) != (sv[j] < 0):
                t = sv[i] / (sv[i] - sv[j]); q = tri[i] + t * (tri[j] - tri[i]); pts.append((q[0], q[2]))
        if len(pts) == 2: segs.append(pts)
    return segs
def draw(ax, P, T, y0, c, lw=0.8):
    sg = slice_mesh(P, T, y0)
    if sg: ax.add_collection(LineCollection(sg, colors=c, linewidths=lw))
COL = {'acrylic_grey': '#6d7072', 'petg_white': '#b9b3a6', 'petg_grey': '#7f8486', 'petg_grey_dark': '#2f3436', 'alu': '#4e79a7', 'blind': '#8a7f63', 'led': '#f2c14e'}
F = [f for f in M.fixed() if f['mat'] not in ('glow',) and not f['lift']]
def panel(ax, bar, y0, zl, title):
    dz = bar - Mm['bar0']
    P, T = Mm['lift_fixed']; draw(ax, P, T, y0, '#bbbbbb', 0.5)
    P, T = Mm['lift_moving']; draw(ax, P + [0, 0, dz], T, y0, '#e07a87', 0.6)
    P, T = Mm['base']; draw(ax, P, T, y0, '#cccccc', 0.4); P, T = Mm['wheels']; draw(ax, P, T, y0, '#999999', 0.4)
    for n, k, P, T in Mm['base_enc']:
        if not n.startswith('HW'): draw(ax, P, T, y0, '#c9b37e' if k == 'band' else '#d9c9a0', 1.2)
    for f in F: draw(ax, f['P'], f['T'], y0, COL.get(f['mat'], 'k'), 1.6)
    for m in M.moving(bar): draw(ax, m['P'], m['T'], y0, COL.get(m['mat'], 'r'), 1.6)
    P, T = M.sleeve_v2(bar); draw(ax, P, T, y0, '#d1495b', 1.4)
    ax.axhline(col.DECK_TOP, color='#999', lw=0.5, ls=':'); ax.set_aspect('equal'); ax.set_xlim(-200, 460); ax.set_ylim(*zl); ax.grid(alpha=0.15)
    ax.set_title(title, fontsize=11, fontweight='bold', loc='left')
lo, hi = L.Z_MIN - col.OVERTRAVEL_LO, L.Z_MAX + col.OVERTRAVEL_HI
fig, axs = plt.subplots(1, 4, figsize=(30, 13), gridspec_kw=dict(width_ratios=[1, 1, 1, 1]))
panel(axs[0], lo, 0.0, (0, 1400), f'A. y = 0, lift on the BOTTOM stop (bar {lo:.0f})')
panel(axs[1], hi, 0.0, (0, 1400), f'B. y = 0, lift on the TOP stop (bar {hi:.0f})')
panel(axs[2], lo, 124.0, (0, 650), 'C. y = 124 (gusset plane), BOTTOM stop')
panel(axs[3], hi, 124.0, (0, 650), 'D. y = 124 (gusset plane), TOP stop')
for ax in axs[2:]:
    ax.text(-190, 610, 'dark = WELL DOCK (D1, grey PETG): closed liner under the deck well.\nThe carriage + white sleeve pod (red) drop into it at the bottom stop;\nwith the lift up the well shows only the dock floor, the wrap and the blind.', fontsize=9)
axs[0].text(-190, 1360, 'grey = 2 mm acrylic wrap, beige = crown, brown = blinds, blue = rollers / brackets,\npink = lift carriage (moving), red = sleeve proxy (carriage_v2 g2.py: tall collar 3 mm off the wrap, keel A), dark = well dock', fontsize=9)
fig.suptitle('Column v2: well closure sections (real lift 23:58 / base meshes sliced; sleeve = carriage_v2 proxy)', fontsize=15, fontweight='bold')
plt.tight_layout(); p = os.path.join(HERE, 'renders', 'well_sections.png'); fig.savefig(p, dpi=90); print(p)
