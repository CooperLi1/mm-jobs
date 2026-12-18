"""GELLO leader arm scoping calcs (2026-12-06). Run: cad/sim/.venv/bin/python cad/gello/calc/gello_calcs.py
Writes cad/gello/calc/gello_calcs.json. All inputs are estimates [E] unless noted.

1. Magnet field at the sensor vs air gap (diametric NdFeB disc, surface-charge model) -> usable gap window
   for the MT6701 (30..80 mT at the IC surface, datasheet Rev 0.1 sec. 5) and the AS5600 (30..90 mT).
2. Gravity torques on the leader at scale s (arm stretched horizontal = worst case) -> J3 counterweight,
   J2 spring, wrist friction needs, and the hand force to move the arm.
3. Friction-joint sizing: Belleville preload vs friction torque (mu 0.15 per LESSONS F44 for slip, 0.3 typical).
4. SSI read timing and loop latency budget.
5. Noise / error budget at the follower's tool point.
"""
import json, math, os
import numpy as np

OUT = {}
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------- 1. magnet field ----------------
def b_transverse_on_axis(D, T, z, Br=1.20, n_phi=360, n_h=60):
    """|B| in the sensor plane on the magnet axis, z mm above the top face of a diametric disc (D x T mm).
    Model: magnetisation M along x; surface charge sigma = M cos(phi) on the curved face only.
    B = Br/(4 pi) * integral cos(phi) (r - r') / |r - r'|^3 dA  (Tesla, with Br in T)."""
    R = D / 2.0
    phi = (np.arange(n_phi) + 0.5) * 2 * np.pi / n_phi
    h = (np.arange(n_h) + 0.5) * T / n_h - T          # face heights, top face at 0
    P, H = np.meshgrid(phi, h)
    xs, ys, zs = R * np.cos(P), R * np.sin(P), H
    dA = (2 * np.pi / n_phi) * R * (T / n_h)
    rx, ry, rz = -xs, -ys, z - zs
    r3 = (rx**2 + ry**2 + rz**2) ** 1.5
    w = np.cos(P) * dA / r3
    bx = Br / (4 * np.pi) * np.sum(w * rx)
    return abs(bx) * 1000.0                             # mT

mag = {}
for name, (D, T) in {'6x2.5': (6, 2.5), '8x2.5': (8, 2.5), '6x3': (6, 3)}.items():
    rows = []
    for g in np.arange(0.5, 4.01, 0.25):
        rows.append((round(float(g), 2), round(b_transverse_on_axis(D, T, g + 0.0), 1)))
    # die depth: the Hall array sits ~0.4 mm below the SOP-8 top surface; datasheet gap is magnet-to-IC-surface
    win = [g for g, b in rows if 30 <= b <= 80]
    mag[name] = dict(field_mT_vs_gap=rows, mt6701_window_mm=(min(win), max(win)) if win else None)
OUT['magnet'] = mag

# ---------------- 2. gravity ----------------
EXT_KG_M = 0.50          # 2020 extrusion, kg/m [E] (typical listings 0.45..0.55)
CART_KG = 0.095          # one joint cartridge: printed housing + flange + magnet carrier (~35 g PLA), 2 x 608 (24 g), M8x55 bolt + nut + washers (30 g), sensor board + cap (6 g) [E]
ADAPT_KG = 0.020         # printed adapter / clevis per link end [E]
HANDLE_KG = 0.090        # printed handle + trigger + its small sensor [E]
FOLLOWER = dict(SH=162.2, L1=264.0, L2=245.0, RISE=130.0, D45=86.0, L56=71.35)   # cad/arm_b/pb.py

def gravity(s):
    L1, L2, D45, L56 = (FOLLOWER[k] * s / 1000.0 for k in ('L1', 'L2', 'D45', 'L56'))
    # stretched horizontal from J2: masses (kg) at x (m)
    m = []
    m.append(('upper ext', EXT_KG_M * L1, L1 / 2)); m.append(('upper adapters', 2 * ADAPT_KG, L1 / 2))
    m.append(('J3 cartridge', CART_KG, L1))
    m.append(('fore ext', EXT_KG_M * L2, L1 + L2 / 2)); m.append(('fore adapters', 2 * ADAPT_KG, L1 + L2 / 2))
    m.append(('J4 cartridge', CART_KG, L1 + L2))
    m.append(('J5 cartridge', CART_KG, L1 + L2 + D45))
    m.append(('J6 cartridge', CART_KG, L1 + L2 + D45 + 0.5 * L56))
    m.append(('handle+trigger', HANDLE_KG, L1 + L2 + D45 + L56 + 0.03))
    g = 9.81
    t_j2 = sum(mm * x for _, mm, x in m) * g
    t_j3 = sum(mm * (x - L1) for n, mm, x in m if x > L1 + 1e-9) * g
    t_j4 = sum(mm * (x - L1 - L2) for n, mm, x in m if x > L1 + L2 + 1e-9) * g
    mass = sum(mm for _, mm, _ in m)
    tip = L1 + L2 + D45 + L56 + 0.03
    # J3 counterweight on a rear stub of length c behind J3, sized to balance the forearm group fully
    c = 0.08
    cw = t_j3 / g / c
    t_j2_cw = t_j2 + cw * g * (L1 - c)                 # counterweight hangs at L1 - c from J2
    return dict(scale=s, reach_m=round(tip, 3), moving_mass_kg=round(mass, 3),
                tau_J2_Nm=round(t_j2, 2), tau_J3_Nm=round(t_j3, 2), tau_J4_Nm=round(t_j4, 3),
                hand_force_J2_unbalanced_N=round(t_j2 / tip, 1),
                J3_counterweight_kg_at_80mm=round(cw, 3), tau_J2_with_J3_cw_Nm=round(t_j2_cw, 2))

OUT['gravity'] = {str(s): gravity(s) for s in (0.5, 0.6, 0.75, 1.0)}

# J2 balance spring: extension spring from a turret post to a lever on the upper arm. Classic zero-length
# approximation: k * a * b = m g l  (a = post height above J2, b = lever radius). Real Amazon springs have an
# initial length, so the balance is ~70-90 % across the range; the rest is joint friction.
def j2_spring(tau, a=0.06, b=0.04):
    k = tau / (a * b)                                   # N/m
    return dict(tau_Nm=tau, a_m=a, b_m=b, k_N_per_mm=round(k / 1000, 2))
OUT['j2_spring_s0.6'] = j2_spring(OUT['gravity']['0.6']['tau_J2_with_J3_cw_Nm'])

# ---------------- 3. friction joints ----------------
def friction(tau_hold, r_m=0.012, mu=0.3, sf=1.3):
    F = sf * tau_hold / (mu * r_m)
    return dict(tau_hold_Nm=tau_hold, mean_radius_m=r_m, mu=mu, preload_N=round(F), note='two friction faces halve it')
fr = {}
g06 = OUT['gravity']['0.6']
fr['J4_wrist_pitch'] = friction(g06['tau_J4_Nm'])
fr['J4_wrist_pitch_mu0.15'] = friction(g06['tau_J4_Nm'], mu=0.15)
fr['J2_residual_20pct'] = friction(0.2 * g06['tau_J2_with_J3_cw_Nm'], r_m=0.018)
fr['J3_residual_10pct'] = friction(0.1 * g06['tau_J3_Nm'] + 0.05, r_m=0.018)
# M8 DIN 6796 conical spring washer: flat load about 9-10 kN (steel, catalogue) [E]; at 25-35 % deflection ~ 1.5-3 kN.
# A PLA face under a 16 mm OD washer creeps above ~10 MPa: limit preload to ~ 10 MPa * contact area.
contact = math.pi / 4 * (0.024**2 - 0.0085**2)
fr['PLA_face_limit_N_at_10MPa_d24'] = round(10e6 * contact)
OUT['friction'] = fr

# ---------------- 4. SSI timing / latency ----------------
f_clk = 2e6; bits = 24                                  # MT6701 SSI frame 24 bit (14 angle + 4 status + 6 CRC); T_CLK min 64 ns
t_frame = bits / f_clk + 0.5e-6
OUT['ssi'] = dict(f_clk_Hz=f_clk, frame_us=round(t_frame * 1e6, 1),
                  all_7_parallel_us=round(t_frame * 1e6, 1),
                  all_7_sequential_us=round(7 * t_frame * 1e6, 1),
                  oversample_Hz=4000, avg_N=8, report_Hz=500,
                  latency_ms=dict(sample_avg=1.0, usb_fs_cdc=1.0, host_parse=0.5, total_local=2.5,
                                  note='remote teleop: the internet link (50-250 ms) dominates; local leader adds < 3 ms'))

# ---------------- 5. noise / error at the follower tool ----------------
R = 0.794   # follower reach from J2, m (pb.REACH)
def ee(deg): return round(math.radians(deg) * R * 1000, 2)
OUT['ee_error_mm_per_joint_deg_at_full_reach'] = {str(d): ee(d) for d in (0.02, 0.1, 0.2, 0.5, 1.0)}
lsb = {'MT6701 14b': 360 / 2**14, 'AS5600 12b': 360 / 2**12, 'AS5048 14b': 360 / 2**14, 'TLE5012 15b': 360 / 2**15,
       'pot 300deg on RP2040 ADC ENOB 8.7': 300 / 2**8.7}
OUT['lsb_deg'] = {k: round(v, 4) for k, v in lsb.items()}
# averaging N independent samples cuts white noise by sqrt(N)
OUT['noise_after_avg8_deg'] = {k: round(v / math.sqrt(8), 3) for k, v in
                               {'MT6701 SSI (est 0.03 rms raw)': 0.03, 'AS5600 I2C (0.043 rms fast filter, datasheet)': 0.043,
                                'pot+RP2040 ADC (est 0.35 rms raw)': 0.35}.items()}

with open(os.path.join(HERE, 'gello_calcs.json'), 'w') as f:
    json.dump(OUT, f, indent=1)
print(json.dumps(OUT, indent=1))
