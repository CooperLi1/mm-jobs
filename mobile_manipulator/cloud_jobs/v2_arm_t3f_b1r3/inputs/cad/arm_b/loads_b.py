"""Light-arm load model (all-Damiao package, 2026-11-29). Straight-line point-mass chain along the arm, measured from J2 (x, mm).
ARM frame for the wrench: x along the arm from J2 toward the grip, y = w (outboard), z = up when the arm is LEVEL.
  level:    gravity along -z;  overhead: arm straight up, gravity along -x.
wrench(case, s): force F [N] and moment M [N.mm] that everything DISTAL of the cut at x = s applies to the proximal side, about (s, 0, 0).
Masses: estimates (study package B + actuator swaps). Each link builder REPLACES its link's entries in MASS with its real part masses
(edit MASS here, log it in RESUME.md). Approximations: RISE (130) offsets ignored (all points on one line); conservative for bending."""
import numpy as np
import pb
g = 9.81
# (kg, x from J2 mm)   link: 2 = upper arm (J2..J3), 3 = forearm (J3..J4), 4 = wrist (J4..J5), 5 = J5 output + W2, 6 = gripper
MASS = {
 2: [(0.500, 114.0), (pb.DM['DM6248P']['mass'], pb.L1), (0.079, 0.0), (0.2244, 216.3), (0.100, 120.0), (0.015, 121.0), (0.083, 60.0), (0.030, 130.0)],   # upper.py 2026-11-29 (REAL): UB+UL 0.500, J3 6248P, HD2+BS2+61808 0.079 @ J2, J3B .375 + 3 rings + BK3 0.2244 (lightening pass 2026-11-29: J3B 6061 .500 -> .375 + a .125 ring; was 0.259 @ 215), screws+PEMs 0.100, post B 0.015 (ALUMINIUM d10 standoff, lightening pass; was 18-8 0.044), half spring 81046CS 0.083, J3 harness 0.030
 3: [(1.3096, 352.0), (pb.DM['DM6248P']['mass'], pb.L1 + pb.L2), (0.137, 380.0)],           # REV 12e FROZEN 2026-12-01 (forearm owner, mass_forearm.py out/fx_rev12e = out/): OS 0.4672 + IS 0.3784 + HUB 0.1654 + JB4 0.1042 + CF 0.1368 + KD 0.0109 + JC3 0.0466 = 1.3096, CoM F3 x 88.0 (FEA R12g ran with 1.3095). Was REV 12c 1.2985 @ 351.6; REV 12c 2026-11-30 18:30 (forearm owner, mass_forearm.py on out/fx_rev12): OS .090 0.4669 + IS 0.3786 + HUB 0.1654 + JB4 0.1042 + CF 0.1367 + JC3 0.0466 = 1.2985, CoM F3 x 87.6 (R12c/R12d FEA ran with the rev 10 value 1.2533; +45 g at s ~350 vs ~4.5 kg beyond J3 = about 1 % on the gravity cases, 0 on G2 (lateral force)). Was REV 10 2026-11-30 14:40 (forearm owner): metal 1.2054 (OS .080 0.4175 + IS 0.3807 + HUB 0.1654 + JB4 0.1051 + CF 0.1367) + JC3 shallow D-drum PETG 0.0479 = 1.2533, CoM F3 x 86.8, screws/PEMs 0.097 + harness 0.040. Was LIGHTENING PASS 2026-11-29 (rev 7, STEP CoM): structure 1.0331 (OS 0.310 + IS 0.356 + HUB 0.166 + JB4 0.083 + CF 0.119; rev 6 was 1.140), screws/PEMs 0.087 (43 screws + 31 PEMs, counted) + harness 0.040. Was: forearm.py 2026-11-29 (REAL, rev 4): OS .063 0.331 + IS .090 0.387 + HUB 6061 .250 0.195 + JB4 0.083 + CF 0.099 (CoM F3 x ~88), J4 6248P, 42 screws + 33 PEMs + harness 0.15
 4: [(0.2424, 574.1), (pb.DM['DM4340P']['mass'], pb.L1 + pb.L2 + pb.D45), (0.0648, 598.0), (0.0282, 570.0), (0.060, 580.0)],   # J6 REV 2026-11-29: SP4 + W1P (bottom 33.6, J4-lead slot) + W1C + W1B 0.2409 @ F4 ~65, J5 4340P, C5 J5 cover 0.0645 @ F4 84, C4 outboard cover 0.0286 @ F4 60, screws/PEMs/harness/plugs 0.060
 5: [(0.1089, 616.0), (0.0256, 614.0), (0.0561, 682.0), (0.015, 640.0), (pb.DM['DM4310P']['mass'], 675.9), (0.020, 670.0)],   # J6 REV: W2 (tabs at F5 56.7, flange to z -36) + SP5 0.1191 @ F4 ~105, C2 tray 0.039, C6 J6 cover ~0.055 @ F4 166, screws 0.015, J6 DM-J4310 0.300 @ F4 168.4 (CoM ~ mid-can), J6 plugs + wrap cable 0.020
 6: [(0.703, 746.99)],                                                                     # gripper agent rev 1e (2026-11-29): ~0.68 kg incl. coupling plates A + B + camera, CoM G z 40.5 = F5 152.75 = F4 238.75 (s 747.75); final value due with its FROZEN
}
GRIP_X = pb.REACH
def points(s):
    return [(m, x) for k, L in MASS.items() for m, x in L if x > s]
def wrench(case, s, sign=1.0):
    """case: S4 | CR | G1o | G1l | G2o | E1o | E1l  (PK cases: the joint torque itself, see pk()); sign = -1: lateral force inboard (-w)"""
    pose, pl, gf, Fext = dict(S4=('level', 4.0, 1.0, None), CR=('level', 2.0, 3.0, None),
                              G1o=('overhead', 2.0, 1.0, (GRIP_X, 100.0)), G1l=('level', 2.0, 1.0, (GRIP_X, 100.0)),
                              G2o=('overhead', 2.0, 1.0, (GRIP_X, 200.0)), E1o=('overhead', 2.0, 1.0, (pb.L1, 100.0)),
                              E1l=('level', 2.0, 1.0, (pb.L1, 100.0)))[case]
    pts = points(s) + ([(pl, GRIP_X)] if GRIP_X > s else [])
    gv = np.array([0, 0, -g * gf]) if pose == 'level' else np.array([-g * gf, 0, 0])
    F = np.zeros(3); M = np.zeros(3)
    # REVIEW minor 8 (2026-11-30, turret/upper owner): (a) points beyond J3 sit RISE (130) above the J2-J3 line in the arm frame (forearm dogleg):
    # it adds the torsion about the arm axis from a lateral force (G1 / G2: 13 / 26 N.m) and the overhead-pose gravity pitch term;
    # (b) Fext AT the section (E1 at s = L1) is now included ('>=': force only, r = 0; it was silently dropped with '>').
    zo = lambda x: pb.RISE if x > pb.L1 + 1e-6 else 0.0
    zs = zo(s)
    for m, x in pts:
        f = m * gv; r = np.array([x - s, 0, zo(x) - zs]); F += f; M += np.cross(r, f)
    if Fext and Fext[0] >= s - 1e-6:
        f = np.array([0, sign * Fext[1], 0]); r = np.array([Fext[0] - s, 0, zo(Fext[0]) - zs]); F += f; M += np.cross(r, f)
    return F, M                    # N, N.mm (r in mm, f in N; wrist agent 2026-11-29: was M * 1000, i.e. 1000 x too large)
NEED = {'S4': 2.0, 'CR': 1.2, 'G1o': 1.5, 'G1l': 1.5, 'G2o': 1.0, 'E1o': 1.5, 'E1l': 1.5}
def pk(joint, absolute=False):
    """joint torque at the firmware limit (or the actuator's absolute peak), N.mm; joint axis: J2..J4 about y (pitch), J1/J5 about the yaw axis."""
    act = pb.DM[pb.JOINT_ACT[joint]]; return (act['peak'] if absolute else pb.FW_LIMIT[joint]) * 1000.0
def mass_beyond(s=0.0): return sum(m for m, x in points(s))
if __name__ == '__main__':
    print('mass beyond J2 %.2f kg' % mass_beyond(0.0))
    for c in NEED:
        F, M = wrench(c, 0.0); print(c, F.round(1), (M / 1e3).round(1), 'N.m at J2')
