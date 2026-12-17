"""Arm sweep vs the v2 envelope (sleeve + stereo mast/head), same capsule FK grid as carriage_v1/check.py, compared with the bare carriage.
Also the overhead pose (q2 90) and the named poses. Writes out/sweep2.json."""
import os, sys, json, itertools, importlib.util
import numpy as np
import g2 as G
d1 = os.path.join(G.ENC, 'carriage_v1'); sys.path.insert(0, d1)
sp = importlib.util.spec_from_file_location('chk1', os.path.join(d1, 'check.py')); C1 = importlib.util.module_from_spec(sp); sp.loader.exec_module(C1)
col = (G.COL['x0'], G.COL['x1'], -G.COL['hy'], G.COL['hy'], -1e4, 1e4)
SLEEVE = [(G.COLLAR_X1, G.X_FRONT, -G.HY_END, G.HY_END, G.ZW, G.ZT), (G.CU['x0'], G.COLLAR_X1, -G.CU['hy'], G.CU['hy'], G.ZC_BOT, G.ZT),
          (90.0, G.X_FRONT, -G.KEEL_HY, G.KEEL_HY, G.ZC_BOT, G.ZSEAM),
          (G.J1X - 80, G.J1X + 80, G.J1Y - 80, G.J1Y + 80, G.ZT, G.ZTC), (G.J1X - 80, G.J1X + 80, -G.J1Y - 80, -G.J1Y + 80, G.ZT, G.ZTC), col]
MAST = [(G.MAST['x'][0], G.MAST['x'][1], -G.MAST['hy'], G.MAST['hy'], G.ZT, G.MAST['z'][1]), (G.MAST['x'][0], 290.0, -40.0, 40.0, 410.0, 480.0)]
if __name__ == '__main__':
    B0 = C1.boxes('bare'); S1 = SLEEVE; S2 = SLEEVE + MAST
    res = dict(poses={})
    for name, q in list(G.G1.POSES.items()) + [('overhead_q2_90', [0, 90, 0, 0, 0, 0]), ('overhead_inboard', [-60, 90, 0, 0, 0, 0])]:
        res['poses'][name] = dict(bare=round(C1.arm_clear(q, B0), 1), sleeve=round(C1.arm_clear(q, S1), 1), sleeve_mast=round(C1.arm_clear(q, S2), 1),
                                  mast_only=round(C1.arm_clear(q, MAST), 1))
    n = fb = l1 = l2 = 0; worst = []
    for q1, q2, q3, q4 in itertools.product(range(-90, 171, 20), range(-25, 186, 10), range(-180, 6, 15), range(-100, 91, 30)):
        q = (q1, q2, q3, q4, 0, 0); n += 1
        if C1.arm_clear(q, B0) <= 0: continue
        fb += 1
        if C1.arm_clear(q, S1) <= 0: l1 += 1
        dm = C1.arm_clear(q, MAST)
        if dm <= 0: l2 += 1; worst.append((round(dm, 1), q))
    worst.sort()
    res['grid'] = dict(poses=n, free_of_bare=fb, touch_sleeve=l1, touch_mast=l2, pct_sleeve=round(100 * l1 / fb, 2), pct_mast=round(100 * l2 / fb, 2), worst_mast=worst[:10])
    json.dump(res, open(os.path.join(G.HERE, 'out', 'sweep2.json'), 'w'), indent=1); print(json.dumps(res, indent=1)[:3000])
