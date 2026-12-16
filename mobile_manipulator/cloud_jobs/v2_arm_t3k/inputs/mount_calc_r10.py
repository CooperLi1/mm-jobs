"""r10 hand checks (2026-12-15) for the post-B prop plate, Astra r9 #1/#2/#3/#7/#8 disposition. Plain python3.
usage: python3 mount_calc_r10.py > mount_calc_r10.log
Geometry from make_r10.py: PBC 304 .125 (3.175), 2 x ISO 7380-2 M5 x 10 10.9 at (110, 132) / (132.4, 132) from outside B2c (d6.4),
post B at (123.25, 137.7), prop direction on PBC 168.5 deg (the post pushes PBC towards -x, slightly +z)."""
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import post_r9 as m

E_ST, E_AL = 205000.0, 70000.0
def pr(*a): print(*a, flush=True)

# ------------------------------------------------------------------ 1. M5 joint, strip (Astra #2 basis)
d5, P5, d3_5 = 5.0, 0.8, 4.019; AN5 = math.pi / 4 * d5 ** 2; A3_5 = math.pi / 4 * d3_5 ** 2
TW, TP, dh = 4.75, 3.175, 6.4
dc_min = 9.99                                           # ISO 7380-2 M5 minimum bearing diameter (Astra r9 #11)
CAP_PER_MM = 1.5 * 4947.0 / 2.402                       # Astra r9 #2: 6g/6H limits, 304 -> 2.402 mm needed for 1.5 at 4.947 kN = 3089 N/mm
le = TP - 0.40                                          # tip passes PBC by >= 2 P (M5 x 10 at -0.3: 10 - 0.3 - 4.75 - 3.175 = 1.78 >= 1.6), only the tap entry chamfer lost
pr('1. M5 PROP SCREWS (ISO 7380-2 M5 x 10 10.9, PBC 304 .125 taps, B2c d6.4)')
pr('   engagement: full PBC thickness %.3f - 0.40 tap entry = %.3f mm (tip protrudes 2.08 nominal, 1.78 at -0.3 length >= 2 P 1.6)' % (TP, le))
dS = 0.5 * d5 / (E_ST * AN5) + (TW) / (E_ST * AN5) + 0.5 * d5 / (E_ST * A3_5) + 0.33 * d5 / (E_ST * AN5)   # shank in B2c is unthreaded? ISO 7380-2 is fully threaded -> use d3
dS = 0.5 * d5 / (E_ST * AN5) + TW / (E_ST * A3_5) + 0.5 * d5 / (E_ST * A3_5) + 0.33 * d5 / (E_ST * AN5)
Dg = 10.5 + 2 * TW * 0.6; dP = 2 * math.log((10.5 + dh) * (Dg - dh) / ((10.5 - dh) * (Dg + dh))) / (2 * E_AL * math.pi * dh * 0.6)
c_um = 1e-3 / (dS + dP)
res = {}
for T in (3.5, 4.0):
    Fmax = T * 1e3 * 1.06 / (0.15 * d5); Fmin = T * 1e3 * 0.94 / (0.25 * d5)
    pb = Fmax / (math.pi / 4 * (dc_min ** 2 - dh ** 2))
    for fz in (0.008, 0.009):
        Fr = Fmin - fz * 1e3 * c_um
        res[(T, fz)] = Fr
        pr('   T %.1f N.m: F_V %.0f..%.0f N; embedding %.0f um x %.0f N/um -> F_res %.0f; strip %.0f N / %.0f = %.2f (need 1.5); head on 5052 min bearing d%.2f on d%.1f: %.0f MPa (p_G 215 -> %.2f); 10.9 reduced ultimate 11.4 kN -> %.2f' % (
            T, Fmin, Fmax, fz * 1e3, c_um, Fr, CAP_PER_MM * le, Fmax, CAP_PER_MM * le / Fmax, dc_min, dh, pb, 215 / pb, 11400 / Fmax))
T5 = 4.0
pr('   CHOSEN 4.0 N.m (3.5 N.m kept the friction hold below 1.2, see 2)')

# ------------------------------------------------------------------ 2. friction hold with the eccentric moment (Astra #3), elastic group sharing
S = [(110.0, 132.0), (132.4, 132.0)]; PB = (123.25, 137.7); ang = math.radians(168.5)
cx = sum(p[0] for p in S) / 2; cz = sum(p[1] for p in S) / 2
u = (math.cos(ang), math.sin(ang)); rx, rz = PB[0] - cx, PB[1] - cz
pr('\n2. PBC FRICTION HOLD, eccentric (Astra r9 #3): group centroid (%.2f, %.2f), prop point (%.2f, %.2f), lever to the prop line %.2f mm' % (cx, cz, *PB, abs(rx * u[1] - rz * u[0])))
J2 = sum((p[0] - cx) ** 2 + (p[1] - cz) ** 2 for p in S)
for R in (160.0, 180.0):
    Fx, Fz = R * u[0], R * u[1]; Mt = rx * Fz - rz * Fx
    worst = 0.0
    for p in S:
        dx, dz = p[0] - cx, p[1] - cz
        fx = Fx / 2 - Mt * dz / J2; fz_ = Fz / 2 + Mt * dx / J2
        worst = max(worst, math.hypot(fx, fz_))
    for (T, fz), Fr in sorted(res.items()):
        if T != T5: continue
        pr('   R %3.0f N: torque %.0f N.mm, worst screw %.1f N; hold mu 0.15 x F_res %.0f (%.0f um) = %.0f N -> %.2f (need 1.2)' % (R, Mt, worst, Fr, fz * 1e3, 0.15 * Fr, 0.15 * Fr / worst))
pr('   (R 180 covers the largest prop force in section 3 incl. a pre-loaded contact g -0.02: 174 N; check uses Astra r9 elastic group sharing method;')
pr('    Astra r9 got 117.4 N at R 160 for the r9 layout (lever 8.45 x 2.25 offset); r10 moved the screws up 2.75 / in to cut the lever)')

# ------------------------------------------------------------------ 3. post B with the prop: gap after assembly verified <= 0.02 by feeler; kp swept (Astra #7)
pr('\n3. POST B (post_r9.py model, T 5.9 N.m +-6 %, K 0.15..0.25), prop Lp 38.19: design gap g <= 0.02 (0.02 mm feeler must NOT enter at the contact after all')
pr('   torques; redo push if it does), kp swept 5..40 kN/mm (FEA T3K extracts it). Need: neck S >= 1.5, thread S_D >= 1.5, seat VM <= 90 % Rp.')
J = m.Joint(a=19.95, lK=6.35, Do=7.951 - 0.30, Di=6.427, Rm_tap=515.0, eng=4.40 - 1.0)
pr('   %-6s %-5s %-24s %5s %7s %7s %6s %6s %s' % ('kp', 'g', 'corner', 'R', 'neck S', 'thr S_D', 'slip', 'u um', 'mode'))
worst = {}
for kp in (40000.0, 20000.0, 10000.0, 5000.0):
    for g in (0.0, 0.02, 0.03, 0.05):
        for lab, (K, fz, tool) in (('LO K0.25 -6% fZ 11', (0.25, 0.011, -0.06)), ('LO K0.25 -6% fZ 8', (0.25, 0.008, -0.06)), ('HI K0.15 +6% fZ 0', (0.15, 0.0, 0.06))):
            c = J.case(5.9, K, fz, tool, prop=dict(Lp=38.19, g=g, kp=kp)); r = c['r']
            pr('   %-6.0f %-5.2f %-24s %5.0f %7.2f %7.2f %6.2f %6.1f %s' % (kp, g, lab, r.get('R', 0.0), c['SDn'], c['SDt'], r['slip'], 1e3 * r['u'], r['mode']))
            if g <= 0.02: worst[(kp, lab)] = min(c['SDn'], c['SDt'])
pr('   worst of neck / thread over g <= 0.02 per kp: ' + ', '.join('kp %.0f %.2f' % (kp, min(v for (k, l), v in worst.items() if k == kp)) for kp in (40000.0, 20000.0, 10000.0, 5000.0)))

# ------------------------------------------------------------------ 4. full load cycle extrema (Astra #8: endpoint-only misses intermediate extrema)
pr('\n4. LOAD SWEEP 0 -> 377.4 N (monotonic, 20 steps), kp 10 kN/mm, g 0.02: stress extrema along the path vs the endpoints')
for lab, (K, fz, tool) in (('LO fZ 11', (0.25, 0.011, -0.06)), ('HI', (0.15, 0.0, 0.06))):
    FV = 5.9 * (1 + tool) * 1e3 / (K * 6.0); Fres = FV - fz / (J.dS + J.dP)
    sn, st = [], []
    for i in range(0, 21):
        P = 377.4 * i / 20
        r = J.solve_prop(Fres, Lp=38.19, g=0.02, kp=10000.0, P=P) if P > 0 else J.solve(Fres, 0.0)
        sn.append(r['sn']); st.append(r['st'])
    pr('   %-9s neck sigma min %.1f max %.1f (endpoints %.1f / %.1f); thread sigma min %.1f max %.1f (endpoints %.1f / %.1f) -> %s' % (
        lab, min(sn), max(sn), sn[0], sn[-1], min(st), max(st), st[0], st[-1], 'endpoints govern' if abs(max(sn) - sn[-1]) < 0.5 and abs(max(st) - st[-1]) < 0.5 else 'INTERMEDIATE EXTREMUM'))

# ------------------------------------------------------------------ 5. fretting at the seat (Astra #8), knock-down on the neck
pr('\n5. FRETTING: LO-corner seat micro-slip (Astra r9: stabilised travel ~2.9 um at g 0.03, reverse slip on unload). Fretting fatigue knock-down 0.5 on the')
pr('   neck endurance (the neck undercut is next to the slipping seat); the thread is 6 mm away in PBT and is not knocked down.')
for kp in (40000.0, 10000.0, 5000.0):
    c = J.case(5.9, 0.25, 0.011, -0.06, prop=dict(Lp=38.19, g=0.02, kp=kp))
    pr('   kp %5.0f g 0.02 LO fZ 11: neck S %.2f -> with fretting 0.5: %.2f (need 1.5)' % (kp, c['SDn'], 0.5 * c['SDn']))
pr('   Prop line contact (Astra r9 Hertz ~119 MPa at 160 N on the laser bore) is far below 304 / alloy steel fretting thresholds; inspect bore + shoulder at service.')
