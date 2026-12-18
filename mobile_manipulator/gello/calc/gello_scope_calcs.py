"""GELLO leader scope calcs, two sizes (short s=0.6, long s=1.0), all-printed links. 2026-12-06.
Run: python3 cad/gello/calc/gello_scope_calcs.py  -> gello_scope_calcs.json
Follower kinematics from cad/arm_b/pb.py (frozen): J2 162.2 above J1 base, L1 264, RISE 130, L2 245, D45 86, L56 71.35,
grip point 127.9 beyond... (we use the handle at the gripper face + 40 mm). All masses [E].
Gravity worst case = arm stretched horizontal (q2 = 90 from vertical, forearm level).
"""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
F = dict(SH=162.2, L1=264.0, RISE=130.0, L2=245.0, D45=86.0, L56=71.35)
G = 9.81
LINK_KG_M = 0.23      # printed PLA box 24x24, 1.6 mm walls + 15 % infill [E]
JOINT_KG = 0.065      # joint module: housing + cap + rotor ~30 g PLA, 2 x 608 (2 x 12 g) [E]; 1 x 608 -> 0.053
JOINT1_KG = 0.053
HANDLE_KG = 0.060     # handle + trigger + its encoder [E]
OUT = {}

def arm(s, bearings_per_joint=2):
    jk = JOINT_KG if bearings_per_joint == 2 else JOINT1_KG
    L1, L2, D45, L56, RISE = (F[k] * s / 1000 for k in ('L1', 'L2', 'D45', 'L56', 'RISE'))
    fore = math.hypot(L2, RISE)          # forearm printed as one cranked link
    m = [('upper link', LINK_KG_M * L1, L1 / 2), ('J3 module', jk, L1),
         ('forearm link', LINK_KG_M * (L2 + RISE), L1 + L2 / 2), ('J4 module', jk, L1 + L2),
         ('J5 module', jk, L1 + L2 + D45), ('J6 module', jk, L1 + L2 + D45 + L56 / 2),
         ('handle+trigger', HANDLE_KG, L1 + L2 + D45 + L56 + 0.04)]
    t2 = sum(mm * x for _, mm, x in m) * G
    t3 = sum(mm * (x - L1) for _, mm, x in m if x > L1 + 1e-9) * G
    t4 = sum(mm * (x - L1 - L2) for _, mm, x in m if x > L1 + L2 + 1e-9) * G
    tip = L1 + L2 + D45 + L56 + 0.04
    moving = sum(mm for _, mm, _ in m)
    # J2 spring (zero-length approx, k a b = tau). a = anchor height above J2, b = lever on the upper arm.
    a, b = 0.05 * s / 0.6, 0.035 * s / 0.6
    k = t2 / (a * b) / 1000                              # N/mm
    # wrist + elbow held by friction: preload for a PLA/PTFE face at mean r 9 mm, mu 0.2, SF 1.3
    def preload(t, r=0.009, mu=0.2):
        return round(1.3 * t / (mu * r))
    return dict(scale=s, L1_mm=round(L1 * 1000), forearm_mm=round(fore * 1000), D45_mm=round(D45 * 1000),
                reach_from_J2_mm=round(tip * 1000), pair_spacing_mm=round(476 * s), moving_mass_kg=round(moving, 3),
                tau_J2_Nm=round(t2, 2), tau_J3_Nm=round(t3, 2), tau_J4_Nm=round(t4, 3),
                hand_force_to_hold_unbalanced_N=round(t2 / tip, 1),
                J2_spring_k_N_per_mm=round(k, 2), J2_spring_a_b_mm=(round(a * 1000), round(b * 1000)),
                J3_preload_N_full_friction=preload(t3), J3_preload_N_rubberband_70pct=preload(0.3 * t3),
                J4_preload_N=preload(t4), J5_J6_note='J5 yaw / J6 roll carry ~no gravity moment in the neutral pose; light drag only')

OUT['short_s0.6'] = arm(0.6)
OUT['long_s1.0'] = arm(1.0)
OUT['short_s0.6_one_bearing'] = arm(0.6, 1)

# 608 bending check: one vs two bearings. Hand load 10 N at the tip, lever from the joint.
# Two 608 spaced 12 mm apart: couple = M / 0.012. 608 C0 = 1.37 kN (catalogue SKF 608 C0 1.37 kN) -> trivial load either way.
# The real issue with ONE 608 is tilt play: 608 radial play C0 ~ 5-20 um, axial 50-100 um -> tilt ~ axial play / (r_ball ~ 7.5 mm)
tilt_one_deg = math.degrees(0.08 / 7.5)
tilt_two_deg = math.degrees(0.015 * 2 / 19)           # radial play over 19 mm (7 + 12 spacer) span
OUT['bearing_tilt'] = dict(one_608_tilt_deg=round(tilt_one_deg, 2), two_608_tilt_deg=round(tilt_two_deg, 3),
                           note='tilt of the next link about an axis normal to the joint. One 608 ~0.6 deg slop -> at 300 mm lever ~3 mm wobble felt in the hand, NOT seen by the encoder (encoder reads rotation only, but magnet decentres ~0.08 mm -> AS5600/MT6701 error < 0.1 deg). Two 608 with a preload spacer: negligible.')

# encoder error at follower tool point per 0.1 deg per joint
R = 0.794
OUT['tool_mm_per_0p1deg'] = round(math.radians(0.1) * R * 1000, 2)

# sample-rate budgets
OUT['rate'] = dict(
    AS5600_mux_I2C_400k='per read: mux select 2 B + angle 1 B reg + 2 B data ~ 6 bytes x 9 bit + start/stop ~ 60 bit = 150 us -> 7 ch 1.05 ms -> ~950 Hz/arm max; ~500 Hz real',
    MT6701_SSI_parallel_PIO='shared CLK+CSN, one DO per sensor, 24-bit frame at 2 MHz = 12.5 us for all 7 at once -> > 10 kHz',
    MT6701_I2C_fixed_addr='same as AS5600 (needs mux unless address programmed)')
with open(os.path.join(HERE, 'gello_scope_calcs.json'), 'w') as f:
    json.dump(OUT, f, indent=1)
print(json.dumps(OUT, indent=1))
