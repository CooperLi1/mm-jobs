"""J5 loop with the rear strand led FORWARD under the web edge, so it stays outside the forearm lid with J4 at -90. 2026-12-11"""
import sys; exec(open('j4_r9.py').read().split("if __name__")[0]); import numpy as np, itertools
zs = Z4 - (X4 - NX)                                    # slot end seen from B4 at q4 -90
O4 = [(555, 561.4, -56, 67, 247, 306), ((X5, 0, 289), (0, 0, 1), 28.5, 27.), (549.0, 553.5, -60, 60, 60, zs)]
O5 = [((X5, 0, 258.6), (0, 0, 1), 30., 2.4), (595, 631.3, -30, 30, 256.3, 261), (626.5, 631.3, -30, 30, 256.3, 322), ((655.8, 0, Z4), (1, 0, 0), 28.5, 24.5)]
def lid(s, q4s=(-90, -85, -80, -70, -60, -45), w=7.0):
    g = (99, None)
    for q5, x in s.items():
        for q4 in q4s:
            R = Rm((0, -1, 0), q4); c = np.array([X4, 0, Z4]); y = (x - c) @ R.T + c; f = np.linspace(0, 1, 5)[:, None]; y = np.vstack([a * (1 - f) + b * f for a, b in zip(y[:-1], y[1:])])
            for p in y[(y[:, 2] > 245.2) & (y[:, 2] < 254.4) & (y[:, 0] < 508) & (y[:, 0] > 300)]:
                v = (min(w - abs(p[1] - YT), p[0] - NX) - 3.1) if p[0] > NX else -9
                if v < g[0]: g = (round(float(v), 1), (q4, int(q5)), p.round(0).tolist())
    return g
if __name__ == '__main__':
    for (x0, z0, h), L in itertools.product(((547, 254, -70), (547, 254, -55), (549, 250, -45)), (210, 230)):
        r, s = solve((x0, YT, z0), dirv(h), (640.2, 0, 218.2), (0, 0, 1), L, ((X5, 0, 0), (0, 0, 1)), [-90, -60, -30, 0, 30, 60, 90], O4, O5, d=6.2, N=40); print('J5', NX, YT, (x0, z0, h), L, {k: tuple(map(float, v)) for k, v in worst(r).items()}, 'lid', lid(s), flush=True)
    for (x1, z1, h) in ((546, 258, -70), (546, 258, -55)):
        for L in (200, 210):
            r, s = solve((X4 - 115, -15, 322), dirv(-40), (x1, YT, z1), dirv(h), L, AX[4], [-90, -80, -70, -60, -45, -30, 0, 30, 60, 92], B3, B4, d=6.2, N=40); print('J4b', (x1, z1, h), L, {k: tuple(map(float, v)) for k, v in worst(r).items()}, 'lid', lidgap(s), flush=True)
