"""Light-arm J1 loads at the crossbar top from cad/arm_b/loads_b.py MASS, scaled to 8.4 / 8.9 / 9.5 kg per arm (lift agent 2026-11-30). Run from anywhere."""
import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "arm_b"))
import sys, numpy as np
sys.path.insert(0, '.')
import loads_b as L, pb
g = 9.81; H = pb.SHOULDER_DZ
distal = L.mass_beyond(-1.0)   # include x=0 items
print('distal (beyond J2 incl. x=0) %.3f kg, H %.1f, reach %.1f' % (distal, H, L.GRIP_X))
for TOTAL in (8.4, 8.9, 9.5):
    prox = 8.4 - distal if TOTAL == 8.4 else None
    # conservative: proximal (turret+J1+J2) fixed at 8.4 - distal? use arm-lead figure 3.06 kg for turret + J1/J2
    prox = 3.06
    k = (TOTAL - prox) / distal   # scale distal masses so the total = TOTAL
    pts = [(m * k, x) for m, x in L.points(-1.0)]
    def case(pose, pl, gf, F=None):
        P = pts + [(pl, L.GRIP_X)]
        gv = np.array([0, 0, -g*gf]) if pose == 'level' else np.array([-g*gf, 0, 0])
        zo = lambda x: pb.RISE if x > pb.L1 + 1e-6 else 0.0
        Fs = np.zeros(3); M = np.zeros(3)
        for m, x in P:
            f = m*gv; r = np.array([x, 0, zo(x)]); Fs += f; M += np.cross(r, f)
        if F:
            f = np.array([0, F[1], 0]); r = np.array([F[0], 0, zo(F[0])]); Fs += f; M += np.cross(r, f)
        # transform arm frame -> robot frame (J2 origin); level: same axes; overhead: arm x = robot z up
        if pose == 'overhead':
            R = np.array([[0,0,-1],[0,1,0],[1,0,0]])  # arm x -> robot z, arm z -> robot -x
            Fs = R @ Fs; M = R @ M
        # add proximal mass at J1 axis, move to the bar top (J2 is H above it)
        Fs = Fs + np.array([0, 0, -g*gf*prox])
        M = M + np.cross(np.array([0, 0, H]), Fs - np.array([0,0,-g*gf*prox]))
        down = -Fs[2]; tilt = np.hypot(M[0], M[1]) / 1e3; yaw = abs(M[2]) / 1e3
        return down, tilt, yaw
    print('\nTOTAL %.1f kg (distal x%.3f)' % (TOTAL, k))
    for name, a in [('reach+4kg', ('level', 4.0, 1.0)), ('crash 3g+4kg reach', ('level', 4.0, 3.0)),
                    ('CR 3g+2kg', ('level', 2.0, 3.0)), ('G2o 200N overhead', ('overhead', 2.0, 1.0, (L.GRIP_X, 200.0))),
                    ('G1l 100N level (knock)', ('level', 2.0, 1.0, (L.GRIP_X, 100.0)))]:
        d, t, y = case(*a); print('  %-24s down %6.1f N  tilt %6.1f N.m  yaw %5.1f N.m' % (name, d, t, y))
