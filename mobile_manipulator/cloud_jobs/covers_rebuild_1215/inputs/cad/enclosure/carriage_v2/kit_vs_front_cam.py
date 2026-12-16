"""How much of the FRONT column camera's image (lift 'top' camera, 110 x 85, lens (106.5, 0, 1300), 40 deg down) the overhead stereo kit hides,
at every lift height. Rays from the lift apex over a 45 x 35 grid of the image; first hit vs the kit meshes (carriage coords + bar top).
Writes out/kit_vs_front_cam.json."""
import os, sys, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'column_v2'))
import sleeve2 as S, g2 as G, col
from shroud_check import raycast, tri_of
K = S.camera_kit()
parts = {k: tri_of(K[k]) for k in ('mast', 'bracket', 'camera', 'hood', 'mask', 'standoffs')}   # 2026-12-01: kit boot removed (flush TPU MB is a sleeve part)
(o, xl, yl, zl), _ = col.lift_cam('top'); v = col.L.VCAM_BOARD; c = col.L.CAMS['top']
apex = o + (v['t'] + v['holder'][2] + v['lens'][1] + 0.5) * zl
th, tv = (math.tan(math.radians(a / 2)) for a in c['fov'])
U, V = np.meshgrid(np.linspace(-1, 1, 45), np.linspace(-1, 1, 35))
D = np.array([zl + uu * th * xl + vv * tv * yl for uu, vv in zip(U.ravel(), V.ravel())]); D /= np.linalg.norm(D, axis=1)[:, None]
O = np.tile(apex, (len(D), 1))
res = {}
for bar in np.arange(384.45, 1184.5, 80.0):
    tris = np.concatenate([t + [0, 0, bar] for t in parts.values()])
    t, i = raycast(O, D, tris, 3000.0)
    frac = float(np.isfinite(t).mean()); res[f'{bar:.0f}'] = round(100 * frac, 1)
    print(f'bar top z {bar:7.1f}: kit covers {100 * frac:5.1f} % of the front image', flush=True)
res['max_pct'] = max(v_ for k, v_ in res.items())
json.dump(res, open(os.path.join(HERE, 'out', 'kit_vs_front_cam.json'), 'w'), indent=1)
print('KIT_FRONT_CAM max', res['max_pct'])
