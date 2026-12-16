"""r8 post-B mount: hand calculation of every margin (Astra r7 holds: finding 1 = PBTw joint closure, finding 2 = post-B neck fatigue).
Plain python, no CAD, no FEA. Prints every number used in RESULT.md.     usage: python3 mount_calc.py [> mount_calc.log]

Arm frame (mm), left arm, box frame of link 2: x along the upper arm, y outboard (B2u wall inner face y 19.15, outer face 23.90), z up.
Stack (outboard -> inboard): B2u wall 5052 .187 | PBT A36 .250 (y 12.80..19.15, M6 tap for post B) | PBS (y 6.45..12.80, post-B seat, M4 taps).
Post B: ISO 7379 d8 x 50 / M6 12.9 from inboard, shoulder seat on PBS at y 6.45, spring-1 eye plane y -13.5 (lever 19.95).

Concepts evaluated (RESULT.md ranks them):
  C0  as released r7: 1 x M4 PBTw (106, 138.2), PBS A36, post 6.5 N.m                                   -> Astra HOLD (reproduced here)
  C1a 2 x M4 12.9 SHCS + ISO 7089 washer at x 106 / 140.5 (symmetric about post B), plates to x 149        -> closure 1.0 < 1.5: not enough
  C1b 3 x M4 (89.5 / 106 / 140.5)                                                                           -> marginal
  C1s 4 x M4 at x 89.5 / 106 / 140.5 / 157 (symmetric about post B): plates to x 165.5 run into the AC1+USB cable where it leaves
      through the wall slot at x ~166 (cable_check.py: -0.9 mm) -> rejected
  C1  4 x M4 at x 73 / 89.5 / 106 / 140.5 (z 138.2), PBT = PBS outline x 64.5..149 (cable gap >= 10)             -> joint closure / slip / wall
  C2  PBS in 304 stainless .250 (VDI p_G 630, X5CrNi18-10 / 1.4301) with a d6.3 seat hole, post torque 7.5 N.m  -> post neck fatigue + seat pressure
  C2' PBS 4130 / AR500: no VDI p_G on file (4130) or SCS does not tap it (AR500)                             -> not used
  C3  shorter lever (extra tapped plate, seat at y 0.10) / B2c positive support                              -> evaluated, rejected
  RECOMMENDED = C1 + C2 (two order parts change shape: PBT, PBS; B2u / B2u_R get one more d4.5 hole; B2c unchanged)
"""
import math, os, sys, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('pj', os.path.join(HERE, '..', 'r6_postb', 'postb_joint.py'))
pj = importlib.util.module_from_spec(spec); spec.loader.exec_module(pj)   # r6 post-B model (Astra re-ran it in r7)
pr = print

# ============================================================== geometry (arm_v2b.py constants; checked against the order STEPs in make_mount.py)
Z2, TL = 162.2, 4.75
W_IN, W_OUT = 19.15, 19.15 + TL            # B2u wall inner / outer face
PBT_Y = (12.80, 19.15); PBS_Y = (6.45, 12.80)
SPW = -13.5                                # spring-1 plane
PBX, PBZ = 123.25, 137.70                  # post B
ZB_TAN = 129.23                            # top of the B2u bottom-bend inside radius (web inner face 122.88 + ri 6.35)
SLOT_Z = 144.2                             # B2u wall lightening slot bottom edge (x 90..187 straight, R18 ends centred x 90 / 187)
PBT_Z = (130.2, 155.9); PBS_Z = (129.5, 155.9)
ZS = 138.2                                 # M4 row (same z as the released PBTw hole)
LAYOUTS = {'C0 (1 x M4, released)': [106.0], 'C1a (2 x M4)': [106.0, 140.5], 'C1b (3 x M4)': [89.5, 106.0, 140.5],
           'C1s (4 x M4, symmetric)': [89.5, 106.0, 140.5, 157.0], 'C1 (4 x M4) RECOMMENDED': [73.0, 89.5, 106.0, 140.5]}
OUTLINE = {'C0 (1 x M4, released)': (92.0, 138.4), 'C1a (2 x M4)': (92.0, 149.0), 'C1b (3 x M4)': (81.0, 149.0), 'C1s (4 x M4, symmetric)': (81.0, 165.5), 'C1 (4 x M4) RECOMMENDED': (64.5, 149.0)}   # PBT = PBS x range (C0 PBS 97.5..138.4)
REC = 'C1 (4 x M4) RECOMMENDED'
DY = W_IN - SPW                            # 32.65: spring line to the B2u / PBT interface
DY2 = PBT_Y[0] - SPW                       # 26.30: spring line to the PBT / PBS interface
F_SPR = 377.4                              # design peak (T3 FEA), used at every pull angle (conservative)
ANG = (157.0, 180.0)                       # pull direction range over the loaded q2 range (model 158.3..179.0, padded 1 deg), every angle at the 377.4 N peak

# ============================================================== materials
E_ST, E_AL = 205000.0, 70000.0
MU = 0.15                                  # F44: dry, no threadlocker credit
PG = {'A36 / S235 (VDI A9)': 490.0, '304 / X5CrNi18-10 1.4301 (VDI A9)': 630.0, '5052-H32 (no VDI row; = Rm min 215, conservative)': 215.0}
PG_304 = 630.0 * 515.0 / 520.0             # VDI row is for Rm 520; ASTM A240 304 Rm min 515 -> scaled 624
PG_5052 = 215.0
SY_5052 = 160.0                            # 5052-H32 Rp0.2 min (ASTM B209); FEA allowable in arm_v2b is 193 typ. -> use min

# ============================================================== M4 screw joint (PBTw), VDI 2230 style, ESV (tapped in PBS)
d4, P4, d2_4, d3_4 = 4.0, 0.7, 3.545, 3.141
AN4 = math.pi / 4 * d4 ** 2; Ad3_4 = math.pi / 4 * d3_4 ** 2; As4 = 8.78
RP_SCR = {'10.9 ISO 7380 (r8, as released, bought)': 940.0, '12.9 ISO 4762 (alternative, needs a CV2 blister at x 140.5)': 1100.0}
W_T = 0.8                                  # ISO 7089 washer 4, 300 HV (OD 9, ID 4.3); sits 1.1 below the slot edge at z 138.2
LK4 = W_T + TL + 6.35                      # grip: washer + B2u + PBT = 11.90
L_SCR4 = 16.0; ENG4 = L_SCR4 - LK4         # 4.10 engaged in PBS (6.35 thick: tip 2.25 short of the inboard face)
DW4 = 7.6                                  # ISO 7380 M4 button head d_k 7.6 on the washer (OD 9)
DH4 = 4.5                                  # clearance hole in B2u / PBT
T4_NOM = 3.0; TQ_TOL = 0.06; K_LO, K_HI = 0.15, 0.25
FZ4 = 0.015                                # embedding: thread 3 + head/washer 3 + washer/B2u 3 + B2u/PBT 3 + PBT/PBS 3 um (VDI Rz 10..40: 3 / 3 / 2 per inner
                                           # interface; raised to 3 for the aluminium faces and laser edges) = 15 um (r7 used 11; Astra: not a proven worst case)
def tphi_esv(lk, dw, y=3.0): return 0.348 + 0.013 * math.log(lk / dw) + 0.193 * math.log(y)
def m4_stiff():
    dS = 0.5 * d4 / (E_ST * AN4) + LK4 / (E_ST * Ad3_4) + 0.5 * d4 / (E_ST * Ad3_4) + 0.33 * d4 / (E_ST * AN4)   # fully threaded M4 x 16
    tp = tphi_esv(LK4, DW4); w = 2.0
    def cone(t, e, dw):                    # one frustum layer of the VDI cone, start dia dw
        return 2 * math.log((dw + DH4) * (dw + w * t * tp - DH4) / ((dw - DH4) * (dw + w * t * tp + DH4))) / (w * e * math.pi * DH4 * tp)
    dP = 0.0; dw = DW4
    for t, e in ((W_T, E_ST), (TL, E_AL), (6.35, E_ST)):
        dP += cone(t, e, dw); dw += 2 * t * tp
    return dS, dP, tp
def m4_preload(T, K, tol): return T * 1e3 * (1 + tol) / (K * d4)
def m4_vm(F, muG=0.12):
    Mg = F * (0.16 * P4 + 0.58 * muG * d2_4); ds = (d2_4 + d3_4) / 2
    return math.sqrt((F / As4) ** 2 + 3 * (Mg / (math.pi * ds ** 3 / 16)) ** 2)
def strip_int(Rm, le, d=4.0, P=0.7):       # internal thread strip, A_SN ~ pi d le (0.5 + 0.577 (d_min - E_max)) ~ 0.75 pi d le
    return 0.6 * Rm * math.pi * d * le * 0.75

# ============================================================== interface closure: rigid plate on the cone patches only (conservative)
R_PATCH = 6.0                              # contact patch radius at the B2u / PBT face (VDI cone at depth 5.55: D 13.3 -> R 6.65; taken 6.0)
def patches(xs, zlo, zhi, xlo, xhi, h=0.1):
    pts = []                               # (x, z, dA, screw index): annulus R_PATCH / DH4 clipped to the wall flat band and the plate outline
    n = int(2 * R_PATCH / h)
    for i, xs_ in enumerate(xs):
        for a in range(n):
            for b in range(n):
                x = xs_ - R_PATCH + (a + 0.5) * h; z = ZS - R_PATCH + (b + 0.5) * h; r = math.hypot(x - xs_, z - ZS)
                if DH4 / 2 < r <= R_PATCH and zlo <= z <= zhi and xlo <= x <= xhi: pts.append((x, z, h * h, i))
    return pts
def closure(xs, Fres_each, xlo, xhi, zlo, zhi, dy, F=None):
    F = F_SPR if F is None else F
    pts = patches(xs, zlo, zhi, xlo, xhi)
    A = sum(p[2] for p in pts); xc = sum(p[0] * p[2] for p in pts) / A; zc = sum(p[1] * p[2] for p in pts) / A
    Ixx = sum((p[0] - xc) ** 2 * p[2] for p in pts); Izz = sum((p[1] - zc) ** 2 * p[2] for p in pts); Ixz = sum((p[0] - xc) * (p[1] - zc) * p[2] for p in pts)
    Ai = [sum(p[2] for p in pts if p[3] == i) for i in range(len(xs))]
    worst = dict(S=1e9)
    for ang in [ANG[0] + k * (ANG[1] - ANG[0]) / 27 for k in range(28)]:
        Fx, Fz = F * math.cos(math.radians(ang)), F * math.sin(math.radians(ang))
        Mx_, Mz_ = Fx * dy, Fz * dy           # tilt moments: about z (from Fx, pressure varies with x) and about x (from Fz, varies with z)
        det = Ixx * Izz - Ixz ** 2            # dp = a (x - xc) + b (z - zc), int dp (x-xc) dA = Mx_, int dp (z-zc) dA = Mz_
        a = (Mx_ * Izz - Mz_ * Ixz) / det; b = (Mz_ * Ixx - Mx_ * Ixz) / det
        for sgn in (1, -1):                   # either sign of the tilt (load reverses only to 0, but keep both)
            Smin = 1e9; Ci = [0.0] * len(xs)
            for x, z, dA, i in pts:
                p0 = Fres_each / Ai[i]; dp = sgn * (a * (x - xc) + b * (z - zc))
                if dp < 0: Smin = min(Smin, p0 / -dp)
                Ci[i] += (p0 + dp) * dA
            # slip: in-plane force + torque about the patch centroid, elastic bolt-group share, friction per patch = mu * its contact force
            Ty = (PBZ - zc) * Fx - (PBX - xc) * Fz
            r2 = sum((x_ - xc) ** 2 + (ZS - zc) ** 2 for x_ in xs) or 1e-9
            slip = 1e9
            for i, x_ in enumerate(xs):
                fx = Fx / len(xs) + Ty * (ZS - zc) / r2; fz = Fz / len(xs) - Ty * (x_ - xc) / r2   # r9: sign fixed (Astra r8 #4)
                slip = min(slip, MU * max(Ci[i], 0) / math.hypot(fx, fz))
            if Smin < worst['S'] or slip < worst.get('slip', 1e9):
                worst = dict(S=min(Smin, worst['S']), slip=min(slip, worst.get('slip', 1e9)), ang=ang, Ty=Ty, Ci=Ci, A=A, xc=xc, zc=zc)
    # kern (linear opening onset) eccentricities for information
    kx = Ixx / (A * max(abs(p[0] - xc) for p in pts)); kz = Izz / (A * max(abs(p[1] - zc) for p in pts))
    worst.update(kx=kx, kz=kz, Ai=Ai)
    return worst

# ============================================================== B2u wall: plate bending round each washer under the prying increment
def wall_ring_stress(W, a_out, r0=4.5, t=TL, nu=0.33):
    """Roark tab. 11.2 case 16-type estimate: circular plate radius a_out, ring/central load W on r0 (washer), edge fixed:
    sigma_r(max) ~ 3W / (2 pi t^2) * ((1 + nu) ln(a/r0) + 1).  Used as a comparative wall measure (old 1 screw vs new)."""
    return 3 * W / (2 * math.pi * t ** 2) * ((1 + nu) * math.log(a_out / r0) + 1)

def main():
    pr('=' * 110); pr('r8 POST-B MOUNT HAND CALC   (spring 1 design peak %.1f N, pull angle %.0f..%.0f deg in the box frame)' % (F_SPR, *ANG))
    rows = [r for r in pj.ROWS if r[2] > 0]
    pr('  model curve: peak %.1f N at q2 %d, direction %.1f..%.1f deg; slack q2 %d..%d -> load cycles 0 <-> peak (fatigue)' % (
        max(r[2] for r in rows), max(rows, key=lambda r: r[2])[0], min(r[3] for r in rows), max(r[3] for r in rows),
        min(r[0] for r in pj.ROWS if r[2] == 0), max(r[0] for r in pj.ROWS if r[2] == 0)))
    pr('  lever spring line -> PBS seat %.2f, -> PBT/PBS face %.2f, -> B2u/PBT face %.2f mm' % (PBS_Y[0] - SPW, DY2, DY))
    pr('  tilt moments at the B2u face at peak: |Fx| dy up to %.2f N.m, |Fz| dy up to %.2f N.m' % (F_SPR * DY / 1e3, F_SPR * math.sin(math.radians(180 - ANG[0])) * DY / 1e3))

    # ------------------------------------------------ 1. M4 joint preload
    dS, dP, tp = m4_stiff(); kS, kP = 1 / dS, 1 / dP; Phi = dP / (dS + dP); FZ = FZ4 / (dS + dP)
    pr('\n1. M4 x 16 joint (washer 0.8 + B2u 4.75 + PBT 6.35 = l_K %.2f, %.2f engaged in the PBS tap)' % (LK4, ENG4))
    pr('   k_S %.0f N/mm, k_P %.0f N/mm (VDI ESV cone, tan phi %.3f), Phi_K %.3f, Phi_n (n 0.5) %.3f' % (kS, kP, tp, Phi, 0.5 * Phi))
    pr('   embedding f_Z %.0f um -> F_Z %.0f N per screw' % (FZ4 * 1e3, FZ))
    F_max = m4_preload(T4_NOM, K_LO, TQ_TOL); F_min = m4_preload(T4_NOM, K_HI, -TQ_TOL); Fres = F_min - FZ
    pr('   T %.1f N.m +-%.0f %%, K %.2f..%.2f: F_V %.0f .. %.0f N; residual after embedding (min) F_res %.0f N per screw' % (T4_NOM, TQ_TOL * 100, K_LO, K_HI, F_min, F_max, Fres))
    vm = m4_vm(F_max)
    for k, rp in RP_SCR.items():
        pr('   assembly VM at F_V,max: %.0f MPa = %.0f %% of R_p0.2 %s %.0f' % (vm, 100 * vm / rp, k, rp))
    pr('   r8 keeps ISO 7380 M4 x 16 10.9 (bought; head 2.2 + washer 0.8 = 3.0 high: the CV2 skin is only 4.4 off the wall at x > 127) and LOWERS the torque to 3.0 N.m:')
    pr('   ISO 7380 reduced loadability (Astra r7: 829-879 MPa at 3.5 N.m) -> at 3.0 N.m +6 %% K 0.15 the VM is %.0f MPa = %.0f %% of 940 (r7: 88-94 %%)' % (vm, 100 * vm / 940))
    pr('   (ISO 4762 12.9 at 3.5 N.m would give F_res %.0f per screw, but its 4.8 mm head stack hits the CV2 skin at x 140.5)' % (m4_preload(3.5, K_HI, -TQ_TOL) - FZ))
    pr('   strip of the PBS tap (%.2f engaged): A36 Rm 400 %.0f N | 304 Rm 515 %.0f N  vs F_V,max %.0f -> %.2f / %.2f' % (
        ENG4, strip_int(400, ENG4), strip_int(515, ENG4), F_max, strip_int(400, ENG4) / F_max, strip_int(515, ENG4) / F_max))
    A_w = math.pi / 4 * (9.0 ** 2 - DH4 ** 2); A_h = math.pi / 4 * (DW4 ** 2 - 4.3 ** 2)
    pr('   washer (OD 9) on 5052: A %.1f mm2 -> %.0f MPa vs p_G 5052 %.0f (=Rm min) -> %.2f | head on the 300 HV washer: %.0f MPa (washer 300 HV p_G ~ 900+)' % (
        A_w, F_max / A_w, PG_5052, PG_5052 / (F_max / A_w), F_max / A_h))
    pr('   released single ISO 7380 without washer would be: head d7.6 on d4.5: %.0f MPa' % (F_max / (math.pi / 4 * (7.6 ** 2 - 4.5 ** 2))))

    # ------------------------------------------------ 2. joint closure and slip, B2u / PBT and PBT / PBS
    pr('\n2. JOINT CLOSURE (linear contact pressure on the VDI-cone patches only, R %.1f round each M4, clipped to the B2u flat band z %.2f..%.1f and the plate outline)' % (R_PATCH, PBT_Z[0], SLOT_Z))
    pr('   Criterion: S_sep = min over the patches of p0 / (tilt pressure) >= 1.5 (opening onset, not tipping);  slip = mu C_i / f_i >= 1.2 per screw (elastic bolt-group torque share)')
    pr('   Residual clamp per screw = %.0f N (min torque, K 0.25, -6 %%, f_Z 15 um). No credit for the plate area outside the cones, the post-B clamp or the bolt-force rise.' % Fres)
    pr('   %-24s %5s %8s %8s %7s %7s %7s %7s %8s %6s' % ('layout', 'n', 'A mm2', 'xc,zc', 'kern_x', 'kern_z', 'S_sep', 'slip', 'Ty N.mm', 'angle'))
    res = {}
    for name, xs in LAYOUTS.items():
        Fr = Fres if 'C0' not in name else m4_preload(2.8, K_HI, -TQ_TOL) - 0.011 / (dS + dP)   # C0: as released 2.8 N.m, r7 11 um
        xlo, xhi = OUTLINE[name]
        w = closure(xs, Fr, xlo, xhi, PBT_Z[0], SLOT_Z, DY); res[name] = w
        pr('   %-24s %5d %8.0f %4.1f,%5.1f %7.2f %7.2f %7.2f %7.2f %8.0f %6.1f   (F_res %.0f each)' % (name, len(xs), w['A'], w['xc'], w['zc'], w['kx'], w['kz'], w['S'], w['slip'], w['Ty'], w['ang'], Fr))
    pr('   PBT / PBS interface (lever %.2f, PBS outline x 64.5..149, z 129.5..155.9, no slot clipping):' % DY2)
    for name in (REC,):
        w = closure(LAYOUTS[name], Fres, *OUTLINE[name], PBS_Z[0], PBS_Z[1], DY2)
        pr('   %-24s S_sep %.2f slip %.2f (the post-B clamp, >= %.0f N, adds to this face only)' % (name, w['S'], w['slip'], 2200))
        res['C1 PBT/PBS'] = w
    pr('   Bolt force rise if the face stays closed: Phi_n F_A ~ %.3f x (M / pitch) -> < %.0f N per screw: fatigue of the M4 negligible' % (0.5 * Phi, 0.5 * Phi * F_SPR * DY / 34.5))

    # ------------------------------------------------ 3. B2u wall
    pr('\n3. B2u WALL (5052-H32 .187)')
    W_old = 1405.0                                         # r7 joint_closure: separating load on the ONE screw, both pivots
    W_new = F_SPR * DY / 67.5                              # C1: tilt couple Mz over the outer pitch 67.5 (73 .. 140.5), all on one washer (upper bound)
    W_new2 = F_SPR * DY / (2 * 7.0) / 4                    # Mx: couple over the 7 mm half-height of the band, shared by 4 screws
    for lab, W, a in (('C0 released (r7 FA 1405 N on one washer, a = 12)', W_old, 12.0), ('C1 Mz / outer pitch 67.5 + Mx / (14 x 4) on one washer, a = 16.5', W_new + W_new2, 16.5)):
        s = wall_ring_stress(W, a); pr('   %-52s W %5.0f N -> sigma ~ %5.0f MPa (5052 Rp0.2 min %.0f -> %.2f)' % (lab, W, s, SY_5052, SY_5052 / s))
    pr('   C1: joint closed (S_sep above) -> the tilt reaches the wall as a pressure change over 4 patches over 67.5 mm (x 73..140.5) (and the plate area between), not as one-washer prying.')
    pr('   Shear into the wall: %.0f N over 4 screws by friction (patch slip margin above); bearing in the d4.5 holes only if it slips: %.0f N / (4 x 4.75) = %.0f MPa (5052 bearing ~ 1.5 Rm 320)' % (F_SPR, F_SPR / 4, F_SPR / 4 / (4 * TL)))

    # ------------------------------------------------ 4. post B (r6 model, Astra r7 corner) on 304
    pr('\n4. POST B (ISO 7379 d8 x 50 / M6 12.9), r6 model (r6_postb/postb_joint.py), far support not engaged, shoulder edge break 0.1 (eff. OD 7.8)')
    pr('   Astra r7 corner reproduced on the released A36 PBS d6.4, 6.5 N.m:')
    for T, fz in ((6.5, 0.008), (6.5, 0.010), (6.5 * 0.94, 0.010)):
        r = pj.case(T=T, K=0.25, fZ=fz, dh=6.4, Do=7.8, gap=10)
        pr('     T %.2f K 0.25 f_Z %2.0f: F_res %5.0f neck S %.2f thread S_D %.2f slip %.2f' % (T, fz * 1e3, r['Fres'], r['SDn'], r['SDt'], r['slip']))
    pr('   Window sweep (fatigue corner: K 0.25, -6 % torque, f_Z 10, hole at +0.127, OD 7.8; pressure corner: K 0.15, +6 %, no embedding, hole +0.127, OD 7.8):')
    pr('     T N.m  hole | F_res  neck S  thread S_D  slip | F_V,max  p_seat  p_G A36 / 304 (624)  | neck VM %')
    win = []
    for dh in (6.4, 6.3):
        for T in (6.5, 7.0, 7.25, 7.5, 7.75, 8.0):
            r = pj.case(T=T * 0.94, K=0.25, fZ=0.010, dh=dh + 0.127, Do=7.8, gap=10)
            F = T * 1.06e3 / (0.15 * 6); p = F / pj.annulus(7.8, dh + 0.127)
            tau = pj.thread_torque(F) / (math.pi * 4.5 ** 3 / 16); vm = math.sqrt((F / pj.A_neck) ** 2 + 3 * tau ** 2)
            ok = r['SDn'] >= 1.5 and r['SDt'] >= 1.2 and p <= PG_304 and vm <= 0.9 * pj.RP_129
            win.append((dh, T, ok))
            pr('     %4.2f   %4.2f | %5.0f  %5.2f   %5.2f    %4.2f | %6.0f   %4.0f    %4.2f / %4.2f   | %3.0f   %s' % (
                T, dh, r['Fres'], r['SDn'], r['SDt'], r['slip'], F, p, 490 / p, PG_304 / p, 100 * vm / pj.RP_129, 'PASS (304)' if ok else ''))
    T_P, DH_P = 7.5, 6.3
    r = pj.case(T=T_P * 0.94, K=0.25, fZ=0.010, dh=DH_P + 0.127, Do=7.8, gap=10)
    rn = pj.case(T=T_P, K=0.20, fZ=0.008, dh=DH_P, Do=8.0, gap=10)
    F = T_P * 1.06e3 / (0.15 * 6)
    pr('   CHOSEN: 304 PBS, seat hole d%.1f, post B %.1f N.m (+-6 %%), medium threadlocker:' % (DH_P, T_P))
    pr('     worst fatigue corner: F_res %.0f N, neck S %.2f (need 1.5), thread S_D %.2f (need 1.2), contact at peak %.0f %%, shoulder slip %.2f' % (r['Fres'], r['SDn'], r['SDt'], 100 * r['seat']['contact'], r['slip']))
    pr('     nominal (K 0.20, f_Z 8, nominal hole, OD 8): F_res %.0f N, neck S %.2f, thread S_D %.2f, slip %.2f' % (rn['Fres'], rn['SDn'], rn['SDt'], rn['slip']))
    for lab, Do, dh in (('nominal hole, OD 8', 8.0, DH_P), ('hole +0.127, OD 8', 8.0, DH_P + 0.127), ('hole +0.127, OD 7.8 (worst)', 7.8, DH_P + 0.127)):
        p = F / pj.annulus(Do, dh); pr('     seat pressure at F_V,max %.0f N, %-28s %4.0f MPa -> p_G 304 %.0f / p = %.2f   (A36 490: %.2f)' % (F, lab, p, PG_304, PG_304 / p, 490 / p))
    pr('     M6 thread in the d6.3 seat hole: hole 6.173 min vs 6g major 5.974 max -> radial clearance >= %.3f (laser taper on .250 304 ~0.05 -> still clear)' % ((6.173 - 5.974) / 2))
    pr('     PBT M6 strip (A36, %.2f engaged) %.0f N vs F_V,max %.0f -> %.2f' % (pj.L_ENG, pj.strip_PBT(pj.L_ENG), F, pj.strip_PBT(pj.L_ENG) / F))
    tau = pj.thread_torque(F) / (math.pi * 4.5 ** 3 / 16); vm = math.sqrt((F / pj.A_neck) ** 2 + 3 * tau ** 2)
    pr('     neck static VM at assembly %.0f MPa = %.0f %% of 1080' % (vm, 100 * vm / 1080))
    pr('     shoulder slip stays < 1.2 (as accepted since r6, F44 deviation): the slip shear is inside the neck / thread bending used above.')

    # ------------------------------------------------ 5. C3 lever / far support (rejected, numbers)
    pr('\n5. C3 alternatives')
    a0 = pj.A_LEVER
    for a in (19.95, 13.6):
        pj.A_LEVER = a
        r = pj.case(T=6.5 * 0.94, K=0.25, fZ=0.010, dh=6.527, Do=7.8, gap=10)
        pr('   lever %.2f (A36 PBS 6.5 N.m, worst corner): neck S %.2f thread S_D %.2f slip %.2f  (13.6 = extra tapped .250 plate, seat at y 0.10, 0.9 from the coil envelope)' % (a, r['SDn'], r['SDt'], r['slip']))
    pj.A_LEVER = a0
    pr('   B2c positive support: r6 showed the seat share is 1.00 for g >= 0.10 while assembly position error alone is up to 0.30 radial; a bushing in')
    pr('   B2c needs either a reamed fit (machining, not allowed) or a printed sleeve (PETG creep under 190 N cyclic, no hand-calc basis) -> rejected.')

    # ------------------------------------------------ 6. edges / webs (layout numbers; the CAD gates in make_mount.py re-measure them on the STEPs)
    pr('\n6. EDGE / WEB / BEND RULES (C1 layout)')
    die, ri, k, t = 25.0, 6.35, 0.43, TL
    half_arc = math.pi / 2 * (ri + k * t) / 2
    for x in LAYOUTS[REC]:
        e = ZS - DH4 / 2 - ZB_TAN
        pr('   B2u d4.5 at (%.1f, %.1f): edge %.2f above the bend tangent = %.2f from the bend CL (FAIL < %.1f, WARN < %.1f; released PBTw identical);'
           ' web to the slot %.2f (>= 0.5 t %.3f)' % (x, ZS, e, e + half_arc, die / 2 + 0.5, die / 2 + 2.1, SLOT_Z - ZS - DH4 / 2, 0.5 * t))
    x0, x1 = OUTLINE[REC]
    xs = LAYOUTS[REC]
    pr('   PBS (304 .250) M4 pilot 3.41: end pilots to the ends x %.1f / %.1f = %.2f / %.2f (>= 1 t 6.35); to z 129.5 = %.2f; pilot-pilot web %.2f' % (x0, x1, xs[0] - 1.705 - x0, x1 - xs[-1] - 1.705, ZS - 1.705 - 129.5, min(b - a for a, b in zip(xs, xs[1:])) - 3.41))
    pr('   PBS seat hole d6.3 at (123.25, 137.7): web to the M4 pilots %.2f / %.2f (>= 1 t next to a tap)' % (140.5 - 1.705 - PBX - 3.15, PBX - 3.15 - 106 - 1.705))
    pr('   PBT d4.5: end holes to the ends %.2f / %.2f (>= 0.5 t 3.18); M6 pilot 5.16 to the d4.5 holes %.2f / %.2f (>= 1 t 6.35 next to the tap)' % (xs[0] - 2.25 - x0, x1 - xs[-1] - 2.25, 140.5 - 2.25 - PBX - 2.58, PBX - 2.58 - 106 - 2.25))
    for x in (73.0, 89.5): pr('   B2u d4.5 at x %.1f: web to the slot R18 end arc (centre 90, 162.2): %.2f (>= 2.375)' % (x, math.hypot(x - 90, ZS - 162.2) - 18 - 2.25))
    pr('   B2u d4.5 at x 140.5 to the cover tap T04 (166.9, 137.1) d2.6: web %.2f (>= 1 t 4.75)' % (math.hypot(166.9 - 140.5, 137.1 - ZS) - 2.25 - 1.3))
    pr('   PBT bottom z 130.2 = %.2f above the bend tangent (>= 0.5 + bend error 0.4)' % (130.2 - ZB_TAN))
    return res

def r9():
    """r9 additions (Astra r8 #3 #4 #5 #6 #7 #1 #2): corrected slip, closure sensitivities, M4 ultimate / strip, prop plate, post B by post_r9."""
    global R_PATCH
    import post_r9 as m
    pr('\n' + '=' * 110); pr('r9 ADDITIONS (Astra r8 disposition)')
    dS, dP, tp = m4_stiff(); FZ15 = FZ4 / (dS + dP); FZ17 = 0.017 / (dS + dP)
    F_min = m4_preload(T4_NOM, K_HI, -TQ_TOL); F_max = m4_preload(T4_NOM, K_LO, TQ_TOL)
    pr('\n7. M4 JOINT (Astra #6)')
    pr('   ISO 7380-1 10.9 M4 reduced minimum ultimate load 7.30 kN vs F_V,max %.0f N -> %.2f (Astra 1.38); assembly VM %.0f MPa = %.0f %% of 940' % (F_max, 7300 / F_max, m4_vm(F_max), 100 * m4_vm(F_max) / 940))
    for le, lab in ((4.10, 'r8 M4 x 16 nominal, full 4.10'), (4.10 - 0.35 - 0.8, 'r8 M4 x 16 at -0.35 length, 0.8 (1 P + chamfer) lost'),
                    (6.10 - 0.35 - 0.8, 'r9 M4 x 18 at -0.35 length, 0.8 lost')):
        Fs = 9840.0 * le / 4.10                                  # Astra: 6g/6H limits, 304 Rm 515, 4.10 mm -> 9.84 kN
        pr('   PBS 304 M4 strip, 6g/6H limits (Astra basis 9.84 kN at 4.10): %-52s le %.2f -> %.0f N / %.0f = %.2f' % (lab, le, Fs, F_max, Fs / F_max))
    pr('   r9: M4 x 18 (grip 11.90 -> tip 6.10 into the 6.35 PBS; +0.35 length tolerance -> 0.10 past the PBS inner face, 7 mm from the spring coil envelope y -0.8)')
    pr('\n8. CLOSURE / SLIP of the plate stack, corrected slip sign, sensitivities (Astra #3 #4)')
    xs = LAYOUTS[REC]; ol = OUTLINE[REC]
    for rp, fz, lab in ((6.0, FZ15, 'R 6.0, 15 um (r8 basis)'), (4.5, FZ15, 'R 4.5, 15 um'), (6.0, FZ17, 'R 6.0, 17 um'), (4.5, FZ17, 'R 4.5, 17 um')):
        R_PATCH = rp
        w = closure(xs, F_min - fz, *ol, PBT_Z[0], SLOT_Z, DY)
        pr('   no prop  %-24s F_res %4.0f  S_sep %.2f  slip %.2f' % (lab, F_min - fz, w['S'], w['slip']))
    # prop: the PBC reaction R (on B2c, y -31.74) removes R from the stack shear and R x 50.89 from its tilt moment
    for Rp in (38.0, 88.0):
        Feff = F_SPR - Rp; dyeff = (F_SPR * DY - Rp * (W_IN + 31.74)) / Feff
        for rp, fz, lab in ((6.0, FZ15, 'R 6.0, 15 um'), (4.5, FZ17, 'R 4.5, 17 um')):
            R_PATCH = rp
            w = closure(xs, F_min - fz, *ol, PBT_Z[0], SLOT_Z, dyeff, F=Feff)
            pr('   prop R %3.0f N (lever %.2f) %-16s S_sep %.2f  slip %.2f' % (Rp, dyeff, lab, w['S'], w['slip']))
    R_PATCH = 6.0
    pr('   (R 38 = smallest prop force over the post-B corners at g 0.06; R 88 = at g 0.03, hi-preload corner; post_r9.log)')

    pr('\n9. PROP PLATE PBC (304 .119) + 2 x ISO 7380-2 M5 x 8 10.9 (flange dc 10.5) from outside B2c (d6.5, +-0.75 adjust) into the PBC taps, 3.5 N.m')
    d5, P5, d3_5 = 5.0, 0.8, 4.019; AN5 = math.pi / 4 * d5 ** 2; A3_5 = math.pi / 4 * d3_5 ** 2; dc, dh, lk = 10.5, 6.5, TL
    Tp = 3.5; Fpmax = Tp * 1e3 * 1.06 / (0.15 * d5); Fpmin = Tp * 1e3 * 0.94 / (0.25 * d5)
    dSp = 0.5 * d5 / (E_ST * AN5) + lk / (E_ST * A3_5) + 0.5 * d5 / (E_ST * A3_5) + 0.33 * d5 / (E_ST * AN5)
    Dg = dc + 2 * lk * 0.6; dPp = 2 * math.log((dc + dh) * (Dg - dh) / ((dc - dh) * (Dg + dh))) / (2 * E_AL * math.pi * dh * 0.6)
    Af = math.pi / 4 * (dc ** 2 - dh ** 2); le = 3.02 - P5 - 0.1; Fs = 0.6 * 515 * math.pi * d5 * le * 0.75
    pr('   F_V %.0f .. %.0f N; flange on 5052 %.0f MPa (p_G 215 -> %.2f); PBC 304 M5 strip le %.2f (3.02 - 1 P - 0.1) %.0f N -> %.2f; 7380 ultimate 10.9 M5 (reduced) ~11.4 kN -> %.2f' % (
        Fpmin, Fpmax, Fpmax / Af, 215 / (Fpmax / Af), le, Fs, Fs / Fpmax, 11400 / Fpmax))
    for fz, lab in ((0.008, 'VDI table 5 Rz 10-40: thread 3 + flange 3 + 5052/304 2 = 8 um'), (0.009, '9 um sensitivity')):
        FZp = fz / (dSp + dPp); Fr = Fpmin - FZp
        pr('   %-62s F_Z %.0f -> F_res %.0f per screw; friction hold 2 x 0.15 x F_res = %.0f N vs prop force <= 160 N -> %.2f' % (lab, FZp, Fr, 0.3 * Fr, 0.3 * Fr / 160))
    pr('   (M4 / 2.0 N.m was checked first: hold 1.21 / 0.92 at 8 / 9 um -> rejected; ISO 7380-2 M5 head k 2.75 leaves 1.25 to the CV2_in skin at y -42.0)')
    pr('   bearing of the post shoulder on the PBC d8.2 hole: 160 N / (3.02 x 8) = %.1f MPa' % (160 / (3.02 * 8)))

    pr('\n10. POST B r9 (post_r9.py: joint + seat + friction + prop solved together; ISO 7379 min shoulder 7.951 - 2 x 0.15, min undercut 4.40,')
    pr('    seat hole PBS d6.3 at +0.127, b min 10.75 -> 4.40 engaged in PBT; prop PBC at y -31.74 (Lp 38.19), kp 40 kN/mm; T +-6 %%, K 0.15..0.25)')
    kf = m.kf_peterson()
    pr('   neck notch: D/d %.2f, r/d %.3f (ISO 7379 r2 min 0.53, d_g2 min 4.40): Peterson Kt tension %.2f / bending %.2f, q %.2f -> K_f %.2f / %.2f; used 2.2 (conservative)' % (kf['D_d'], kf['r_d'], kf['Kt_t'], kf['Kt_b'], kf['q'], kf['Kf_t'], kf['Kf_b']))
    J = m.Joint(a=19.95, lK=6.35, Do=7.951 - 0.30, Di=6.427, Rm_tap=515.0, eng=4.40 - 1.0)
    pr('   delta_S %.3g  delta_P %.3g mm/N, Phi_K %.3f; embedding 8 um (VDI table 5: thread 3 + shoulder 2.5-3 + PBS/PBT 2) -> %.0f N; 11 um -> %.0f N' % (J.dS, J.dP, J.dP / (J.dS + J.dP), 0.008 / (J.dS + J.dP), 0.011 / (J.dS + J.dP)))
    T = 5.9
    pr('   CHOSEN T %.1f N.m (+-6 %%):' % T)
    pr('   %-34s %6s %6s %5s %7s %7s %6s %6s %8s %6s %6s' % ('corner', 'F_V', 'F_res', 'R', 'neck S', 'thr S_D', 'slip', 'u um', 'contact', 'p MPa', 'VM %'))
    for g in (0.0, 0.03, 0.06, None):
        prop = None if g is None else dict(Lp=38.19, g=g)
        for lab, (K, fz, tool) in (('LO K0.25 -6%% fZ 11', (0.25, 0.011, -0.06)), ('LO K0.25 -6%% fZ 8', (0.25, 0.008, -0.06)), ('HI K0.15 +6%% fZ 0', (0.15, 0.0, 0.06))):
            c = J.case(T, K, fz, tool, prop=prop); r = c['r']
            pr('   %-34s %6.0f %6.0f %5.0f %7.2f %7.2f %6.2f %6.1f %8.2f %6.0f %6.0f %s' % (('prop g %.2f ' % g if g is not None else 'NO prop     ') + lab % (), c['FV'], c['Fres'], r.get('R', 0.0),
                c['SDn'], c['SDt'], r['slip'], 1e3 * r['u'], r['contact'], c['p_seat'], 100 * c['vm'] / 1080, r['mode']))
    F = T * 1.06e3 / (0.15 * 6); A = math.pi / 4 * ((7.951 - 0.3) ** 2 - 6.427 ** 2)
    pr('   seat at ISO min shoulder 7.951 - 2 x 0.15 on PBS d6.3+0.127: %.2f mm2 -> %.0f MPa; p_G 304 624 -> %.2f (Astra #2 needs >= 1.0; r9 >= 1.2)' % (A, F / A, PG_304 / (F / A)))
    for le, Rm, lab in ((4.40, 400.0, 'A36 (r8), Astra basis 4.40'), (3.40, 400.0, 'A36, 4.40 - 1 P tip'), (4.40, 515.0, '304 (r9 PBT), 4.40'), (3.40, 515.0, '304, 4.40 - 1 P tip')):
        pr('   PBT M6 strip %-30s %.0f N / F_V,max %.0f = %.2f' % (lab, m.strip(le, Rm), F, m.strip(le, Rm) / F))

if __name__ == '__main__':
    main()
    r9()
