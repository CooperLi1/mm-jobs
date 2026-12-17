"""Bed fit of every PRINTED base_v2 piece on the Bambu H2S (340 x 320 x 340): band segments print upright (as installed), the dome prints
roof-down (height = its z extent). For each piece: best in-plane rotation (0.25 deg steps) and the margins. -> out/bedfit.json"""
import os, json, math
import numpy as np
import mesh as M, enc_params as EP
HERE = os.path.dirname(os.path.abspath(__file__))
def fit(P):
    W, H, Z = EP.PRINTER['bed']; xy = P[:, :2] - P[:, :2].mean(0); hz = float(np.ptp(P[:, 2])); best = None
    from scipy.spatial import ConvexHull
    h = xy[ConvexHull(xy).vertices]
    for a in np.arange(0, 180, 0.25):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); q = h @ np.array([[c, -s], [s, c]]).T
        dx, dy = np.ptp(q[:, 0]), np.ptp(q[:, 1]); m = min(W - dx, H - dy)
        if best is None or m > best[0]: best = (m, a, dx, dy)
    return dict(height=round(hz, 1), height_margin=round(Z - hz, 1), best_rot_deg=best[1], footprint=[round(best[2], 1), round(best[3], 1)],
                plan_margin=round(best[0], 1), fits=bool(best[0] >= 0 and hz <= Z))
if __name__ == '__main__':
    res = {e['name']: fit(e['P'].astype(float)) for e in M.enc() if e['mat'] in ('TPU', 'PETG')}
    json.dump(dict(printer=EP.PRINTER, pieces=res), open(os.path.join(HERE, 'out', 'bedfit.json'), 'w'), indent=1)
    for k, v in res.items(): print('%-34s %s' % (k, v))
