"""Handle close-up (rev3, H frame): Nunchuk clone envelope (white) in the D-guard (+ clamp, screws), iso + below + side,
and a half section at y = 0 through the cup. -> out/handle_<tag>_*.png"""
import os, sys
sys.argv = sys.argv[:1]
import leader_arm as LA
import cadquery as cq
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

P = LA.handle_parts()
P['handle_frame'] = P.pop('_handle_frame'); P.pop('handle_hand_env', None)   # check-only keep-out
hub = LA.hub_disc(LA.info['J6']['a0']) if 'J6' in LA.info and 'a0' in LA.info['J6'] else None
def col(k):
    if 'nunchuk' in k: return (0.92, 0.92, 0.9)
    if any(t in k for t in ('m3x', 'nut')): return (0.75, 0.75, 0.78)
    if 'clamp' in k: return (0.15, 0.35, 0.85)
    return (0.2, 0.2, 0.23)

def draw(shapes, fname, views, title):
    meshes = []
    for k, s in shapes.items():
        vs, fs = s.tessellate(0.2, 0.3)
        if not fs: continue
        meshes.append((np.array([[v.x, v.y, v.z] for v in vs]), fs, col(k)))
    allv = np.vstack([m[0] for m in meshes]); lo, hi = allv.min(0), allv.max(0); c = (lo + hi) / 2; r = (hi - lo).max() / 2 * 0.75
    for name, el, az in views:
        fig = plt.figure(figsize=(11, 8), dpi=130); ax = fig.add_subplot(111, projection='3d')
        L = np.array([0.4, -0.5, 0.75]); L /= np.linalg.norm(L)
        for V, F, cc in meshes:
            T = np.array([V[list(f)] for f in F])
            n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); nn = np.linalg.norm(n, axis=1, keepdims=True); nn[nn == 0] = 1
            fc = np.clip(np.outer(0.35 + 0.65 * np.abs((n / nn) @ L), cc), 0, 1)
            ax.add_collection3d(Poly3DCollection(T, facecolors=fc, edgecolors='none', shade=False))
        ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
        ax.set_box_aspect((1, 1, 1)); ax.view_init(el, az); ax.set_axis_off(); ax.set_title(title + '  ' + name, fontsize=9)
        fig.savefig(os.path.join(LA.OUT, 'handle_%s_%s_%s.png' % (LA.TAG, fname, name)), bbox_inches='tight'); plt.close(fig)

draw(P, 'whole', (('iso', 20, -55), ('side', 0, -90), ('rear', 15, -160)),
     'leader handle rev3: Nunchuk clone envelope from the scan (white) in the D-guard (grey, fused to the J6 hub), clamp (blue)')
keep = cq.Workplane().box(400, 60, 300).translate((0, -30, -100)).val()
sec = {}
for k, s in P.items():
    try:
        c = s.intersect(keep)
    except Exception:
        continue
    if c.Volume() > 0.01: sec[k] = c
draw(sec, 'section', (('section', 0, 90),), 'leader handle rev3, half section at y = 0 (y < 0 half, seen from +y: the cut face)')
cupbox = cq.Workplane().box(110, 60, 90).translate((LA.XB + 20, -30, LA.ZB + 15)).val()     # the cup + pad + bar joint, close up
csec = {}
for k, s in P.items():
    try:
        c = s.intersect(cupbox)
    except Exception:
        continue
    if c.Volume() > 0.01: csec[k] = c
draw(csec, 'cup', (('section', 0, 90), ('iso', 20, 60)), 'cup / pad / bottom bar joint, cut at y = 0 (seen from +y)')
print('done')
