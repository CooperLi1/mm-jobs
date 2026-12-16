"""Overhead stereo hood: line of sight into the hood mouth (2026-11-30, coordinator: no view of the inside). Rays at 0..60 deg off the camera axis in
every direction, aimed over the hood mouth; first hit classified: OK = hood, mask, camera lens / holder (in front of the mask), black-oxide screw
heads; BAD = board / standoffs / bracket / usb / mast seen through a gap. Writes out/hood_los.json."""
import os, sys, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'column_v2'))
import sleeve2 as S, g2 as G
from shroud_check import raycast, tri_of
K = S.camera_kit(); c = G.CAM; B, u, n = S._cam_frame(); bc = c['bc']; so = c['standoff']; bt = c['board'][2]
names, tris = [], []
for k in ('hood', 'mask', 'camera', 'standoffs', 'bracket', 'usb', 'mast'):
    t = tri_of(K[k]); tris.append(t); names += [k] * len(t)
tris = np.concatenate(tris); names = np.array(names)
B = np.array([B.x, B.y, B.z]); u = np.array([u.x, u.y, u.z]); n = np.array([n.x, n.y, n.z]); yv = np.array([0.0, 1.0, 0.0])
hw, hh, hd = c['board'][0] / 2 + 6.0, c['board'][1] / 2 + 6.0, so + c['depth'] - 3.0
mouth = B + n * hd + u * bc
T = np.array([mouth + yv * a + u * b for a in np.linspace(-hw + 2, hw - 2, 21) for b in np.linspace(-hh + 2, hh - 2, 11)])
tot = {}; bad = []
for th in (0, 10, 20, 30, 40, 50, 60):
    for ph in ([0] if th == 0 else range(0, 360, 30)):
        a, b = math.radians(th), math.radians(ph)
        dout = n * math.cos(a) + math.sin(a) * (yv * math.cos(b) + u * math.sin(b))
        O = T + 150.0 * dout; D = np.tile(-dout, (len(T), 1)); t, i = raycast(O, D, tris, 300.0)
        for k in range(len(T)):
            if i[k] < 0: cl = 'through'
            else:
                nm = names[i[k]]; p = O[k] + t[k] * D[k]; w = (p - B) @ n
                if nm in ('hood', 'mask'): cl = 'ok_' + nm
                elif nm == 'camera' and (w > so + bt + 1.0 or (abs(abs((p - B) @ yv) - c['base'] / 2) <= 7.2 and abs((p - B) @ u - bc) <= 7.2)): cl = 'ok_lens_holder'   # holder seen through its 14 sq mask hole
                elif min(math.hypot((p - B) @ yv - sy * c['holes'][0] / 2, (p - B) @ u - bc - su * c['holes'][1] / 2) for sy in (-1, 1) for su in (-1, 1)) < 3.0: cl = 'ok_screw_head_black_oxide'   # M3 head over the mask hole (not modelled)
                elif nm == 'mast' and (abs((p - B) @ yv) > hw or abs((p - B) @ u - bc) > hh): cl = 'ok_outside_mast'   # 2026-12-01: the channel's forward flange tops block the ray OUTSIDE the hood footprint (grey exterior, nothing seen through the mouth)
                else: cl = 'BAD_' + nm; bad.append([round(float(v), 1) for v in p] + [th, ph])
            tot[cl] = tot.get(cl, 0) + 1
res = dict(totals=tot, bad=sum(v for k, v in tot.items() if k.startswith('BAD')), bad_points=bad[:40]); res['ok'] = res['bad'] == 0
json.dump(res, open(os.path.join(HERE, 'out', 'hood_los.json'), 'w'), indent=1)
print(tot); print('bad sample', bad[:10]); print('HOOD_LOS', 'PASS' if res['ok'] else 'FAIL')
