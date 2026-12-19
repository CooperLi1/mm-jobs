"""Close-up renders of the hub tray (hub_tray.py): with the boards + hardware, and the bare tray."""
import os, sys, numpy as np
import cadquery as cq
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_tray as HT
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
p = HT.parts()
bar = HT.wbox(-125, -105, -80, 80, -34, -14)
def col(k):
    if k == 'hub_tray': return (0.30, 0.30, 0.32)      # PLA Matte Charcoal #2B2B2D, lifted a little so the edges read
    if k == 'hub_board': return (0.1, 0.5, 0.2)
    if k.startswith('nk_'): return (0.15, 0.3, 0.75)
    if k == 'bar': return (0.55, 0.55, 0.6)
    if k.startswith('keep'): return (0.9, 0.1, 0.1)
    return (0.8, 0.8, 0.82)
def render(items, name, views, title):
    meshes = []
    for k, s in items.items():
        vs, fs = s.tessellate(0.15, 0.3); V = np.array([[v.x, v.y, v.z] for v in vs])
        if len(fs): meshes.append((V, fs, col(k), 0.25 if k.startswith('keep') else 1.0))
    allv = np.vstack([m[0] for m in meshes]); lo, hi = allv.min(0), allv.max(0); c = (lo + hi) / 2; r = (hi - lo).max() / 2 * 0.62
    for vn, el, az in views:
        fig = plt.figure(figsize=(11, 8), dpi=130); ax = fig.add_subplot(111, projection='3d')
        Ld = np.array([0.4, -0.5, 0.75]); Ld /= np.linalg.norm(Ld)
        for V, F, cc, a in meshes:
            T = np.array([V[list(f)] for f in F]); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
            nn = np.linalg.norm(n, axis=1, keepdims=True); nn[nn == 0] = 1
            fc = np.clip(np.outer(0.35 + 0.65 * np.abs((n / nn) @ Ld), cc), 0, 1)
            ax.add_collection3d(Poly3DCollection(T, facecolors=fc, edgecolors=fc, linewidths=0.05, shade=False, alpha=a))
        ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
        ax.set_box_aspect((1, 1, 1)); ax.view_init(el, az); ax.set_axis_off(); ax.set_title(title + '  ' + vn, fontsize=9)
        fn = os.path.join(OUT, 'hub_tray_%s_%s.png' % (name, vn)); fig.savefig(fn, bbox_inches='tight'); plt.close(fig); print(fn)
full = dict(p)
render(full, 'full', (('iso', 35, -130), ('back', 20, 180), ('top', 90, -90)), 'hub tray (cross bar not drawn): hub r2c.2 (green), tray (black PLA), Nunchuk breakouts (blue), M3/M5/M2 (grey); +x = forward')
bare = {'hub_tray': p['hub_tray']}
for k, v in HT.keepouts().items(): bare['keep_' + k] = v
render(bare, 'bare', (('iso', 40, -130), ('top', 90, -90)), 'bare tray + keep-outs (red, translucent): USB-C, Qwiic J3-J6, antenna')
