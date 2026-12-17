"""J4 crossing re-solved with the lips, the .250 web and a slot in the lid end (y NY +-5.5, x NX..505) for the J6 lead. 2026-12-11"""
import sys; from rod_joints import *
NX, YT = float(sys.argv[1]), float(sys.argv[2]); q = [-100, -88, -76, -64, -52, -40, -16, 8, 32, 56, 80, 92]
LIPS = [(300, 467, -41, -37.8, 308, 336.3), (306, 467, 37.7, 41, 248, 276)]
B3 = [(306, NX, -44, 41, 248.1, 251.3), (NX, 505, -44, YT - 5.5, 248.1, 251.3), (NX, 505, YT + 5.5, 41, 248.1, 251.3), (240, 477, -41, 46, 331.5, 336.3), ((X4, 31.4, Z4), Y, 38., 31.2), (220, 553, -44.2, -41, 248, 336), (220, 553, 40.9, 45.6, 248, 336)] + LIPS
B4 = [(555, 561.4, -56, -20, 247, 324), (555, 561.4, 0, 67, 247, 324), (555, 561.4, -20, 0, 247, 306), ((X5, 0, 289.), (0, 0, 1), 28.5, 27.)]
def lidgap(s):                                        # both sides of the slot and its end, in the forearm frame
    m = (99, None)
    for k, x in s.items():
        z = (x[:, 2] > 246) & (x[:, 2] < 253.5) & (x[:, 0] < 508) & (x[:, 0] > 300)
        if z.any():
            for p in x[z]:
                g = min(5.5 - abs(p[1] - YT), p[0] - NX) - 3.1 if p[0] > NX else -9
                if g < m[0]: m = (round(float(g), 1), k)
    return m
if __name__ == '__main__':
    for L in (200, 215, 230, 245):
        r, s = solve((X4 - 115, -15, 322), dirv(-40), (545, YT, 262), (.2, 0, -1), L, AX[4], q, B3, B4, d=6.2, N=40); print('J4b', NX, YT, L, {k: tuple(map(float, v)) for k, v in worst(r).items()}, 'lid slot gap', lidgap(s), flush=True)
    for L in (160, 170, 180):
        r, s = solve((X4 - 115, -1, 322), dirv(-40), (523.9, -19, 313.8), (.966, .259, 0), L, AX[4], q, B3, B4, d=6.2, N=40); print('J4a', L, {k: tuple(map(float, v)) for k, v in worst(r).items()}, flush=True)
    import numpy as np
    O4 = [(555, 561.4, -56, 67, 247, 306), ((X5, 0, 289), (0, 0, 1), 28.5, 27.)]; O5 = [((X5, 0, 258.6), (0, 0, 1), 30., 2.4), (595, 631.3, -30, 30, 256.3, 261), (626.5, 631.3, -30, 30, 256.3, 322), ((655.8, 0, Z4), (1, 0, 0), 28.5, 24.5)]
    for L in (200, 210, 225):
        r, s = solve((551, YT, 250), (0, 0, -1), (640.2, 0, 218.2), (0, 0, 1), L, ((X5, 0, 0), (0, 0, 1)), [-90, -60, -30, 0, 30, 60, 90], O4, O5, d=6.2, N=40); a = lidx = 0
        g = (99, None)
        for q5, x in s.items():                        # the J5 loop against the lid with the wrist folded down
            for q4 in (-100, -90, -80, -70, -60):
                R = Rm((0, -1, 0), q4); y = (x - np.array([X4, 0, Z4])) @ R.T + np.array([X4, 0, Z4]); m = (y[:, 2] > 245) & (y[:, 2] < 254.5) & (y[:, 0] < 508)
                for p in y[m]:
                    v = (min(5.5 - abs(p[1] - YT), p[0] - NX) - 3.1) if p[0] > NX else -9
                    if v < g[0]: g = (round(float(v), 1), (q4, q5), p.round(0).tolist())
        print('J5', L, {k: tuple(map(float, v)) for k, v in worst(r).items()}, 'lid slot gap', g, flush=True)
