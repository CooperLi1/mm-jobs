"""2026-12-13 A11 over-top, 3 cables (J4a J5 lead 170 + J4b J6 lead + J4u USB) solved together with rod_n.solven.
Run: QMAX=85 python ../../v2_arm_r14/diag/a11z_tri_j4.py La Lb Lu [save]  (W fixed 14)
From a11y: (coordinator: USB alone over the B4 web top, firmware q4 <= QMAX 85 / 80): J4b (J6 lead, r14) + J4u (USB) solved together; the USB link-4 end is a new tie lug T4u on the KP_J5 keeper -y side (548, -30, 330), then static over the web top to C4b.
Run: QMAX=85 python ../../v2_arm_r14/diag/a11y_pair_j4.py Lb Lu W [save]
Old note: A11 opt2: J4b (J6 lead, 6.2, r14 ends: Y->J6 tie -> B4 web tie) + J4u (wrist USB AU1, 6.2, its own loop) solved together. The USB is tied
beside the J6 lead at the Y->J6 tie (394, -21.4, 322), leaves the forearm through the B3c lid slot LDS (centre y -21.0, w 14: Codex wave-2 A07) behind/beside
the J6 lead, then runs OUTSIDE the B3 inboard wall and the B4 inboard leg (over the J4 bearing BRG4) to the new clip C4 on the leg outer face (532, -61.2, 318).
Run from cad/v2_arm_r5/diag: python ../../v2_arm_r14/diag/a11o_pair_j4.py Lb Lu W [save_dir]"""
import sys as _s, os as _o; _s.path.insert(0, _o.getcwd())
import sys, os, numpy as np
L4a, La, Lb = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]); W = 14.0; SAVE = sys.argv[4] if len(sys.argv) > 4 else None
INF = 2.0   # solver diameters +2: its 0.5 contact target becomes 1.5 (cloud check wants >= 1.0); saved with the true d
_a = sys.argv; sys.argv = ["x", "445", "-24"]; exec(open("j5_r9.py").read().split("\nif __name__")[0]); sys.argv = _a
YI = -28.0; YC = YI + W / 2; XS = 452.0; Z0, Z1 = 248.2, 252.95; DB = 12.4
LID = [(306, XS, -45.75, 40.9, Z0, Z1), (XS, 505, -45.75, YI, Z0, Z1), (XS, 505, YI + W, 40.9, Z0, Z1)]
B3r = LID + [(240, 469, -41, 46, 331.5, 336.3), ((X4, 31.4, Z4), Y, 38., 31.2), (220, 553, -45.75, -41, 248, 336), (220, 553, 40.9, 45.65, 248, 336),
             (300, 467, -41, -36.0, 308, 336.3), (306, 467, 36.15, 40.9, 248, 276), (504, 514, -41, -29.5, 287, 297.5), (502, 516, -74, -41, 286, 298)]   # + h_SS4 (head y -74)   # + SS4 thread tip (cable_fast spot 515,-33,294)
B4k = B4 + [(479, 561.4, -55.11, -48.76, 247, 324), ((509, -61, 292.2), (0, 1, 0), 25., 6.), ((509, -68.5, 292.2), (0, 1, 0), 21.5, 1.5), (537, 591.5, -23, 6, 310, 327), (610.5, 625.5, -2, 17, 310, 328)]
from rod_pair import solve2
if os.environ.get('LIDBAY') == '1': B3r = B3r + [(468.1, 487.5, -41, 6.0, 333.1, 337.0)]   # 2026-12-16 late option A: covers' closed bay flat x 469.6..486, underside 334.6; box bottom = underside - 1.5 so the solver's 1.5 contact gives covers' 3.0
QMAX = float(os.environ.get('QMAX', 85)); Q = sorted({q for q in [-90, -80, -70, -60, -50, -40, -30, -15, 0, 15, 30, 45, 60, 75, 80, 85] if q <= QMAX} | {QMAX})
H14 = '../../v2_arm_r14/diag/loops_before_a11/'
za, zb = np.load(H14 + 'J4a.npz'), np.load(H14 + 'J4b.npz'); i0 = int(np.argmin(np.abs(za['q'])))
_E = os.environ.get; TU = tuple(map(float, _E('TU', '548,-30,330').split(',')))   # r2 levers: T4u position, J4b start y / tangent, USB start y
C1 = (tuple(map(float, _E('J4BS', '394,%s,322' % _E('J4BY', -15)).split(','))), dirv(float(_E('J4BH', -40))), (545, YT, 258), dirv(-60), La, 6.2 + INF)
C2 = ((X4 - 115, float(_E('UY', -21.4)), 322), dirv(-40), TU, (dirv(float(_E('TUH'))) if _E('TUH') else (1., 0., 0.)), Lb, 6.2 + INF)   # 2026-12-16 TUH: USB end tangent (deg, as J4b's -60) for the web-rear re-tie study; default unchanged
_P = np.array([(X4 - 115, -21.4, 322), (430, -27, 316), (465, -30, 322), (500, -30, 327), (530, -30, 330), (548.0, -30.0, 330.0)])
_s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_P, axis=0), axis=1))]; _t = np.linspace(0, _s[-1], 44); IU = np.stack([np.interp(_t, _s, _P[:, j]) for j in range(3)], 1); print('USB init length', round(_s[-1]))
sys.path.insert(0, '../../v2_arm_r14/diag'); from rod_n import solven
C0 = ((X4 - 115, -1, 322), dirv(-40), (523.9, -19, 313.8), (.966, .259, 0), L4a, 6.2 + INF)
IU0 = np.load(os.environ['USBINIT'])['pts'][list(np.load(os.environ['USBINIT'])['q']).index(0.0)] if os.environ.get('USBINIT') else IU
rows, sh = solven([C0, C1, C2], AX[4], Q, B3r, B4k, N=44, freeb=tuple(int(k) for k in _E('FREEB', '').split(',') if k), init=[za['pts'][i0], zb['pts'][list(zb['q']).index(0.0)], IU0])
print('TRI J4 overtop q4<=%g' % QMAX, L4a, La, Lb, 'minR', [min(r[1][i][0] for r in rows) for i in range(3)], 'clr', [min(r[1][i][1] for r in rows) for i in range(3)],
      'mutual', min(r[2] for r in rows), 'stretch', max(max(c[2] for c in r[1]) for r in rows), flush=True)
if SAVE:
    k = sorted(sh)
    for j, nm in ((0, 'J4a'), (1, 'J4b'), (2, 'J4u')): np.savez(os.path.join(SAVE, nm + '.npz'), joint=4, d=6.2, q=np.array(k, float), pts=np.array([sh[q][j] for q in k]), minR=0)
    print('saved', SAVE)
