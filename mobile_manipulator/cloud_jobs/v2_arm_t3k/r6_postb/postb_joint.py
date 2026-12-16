"""Post B joint hand calc (V2 arm, r6 triage, Astra arm_review_1215_r6 finding 5 bullet 1).
Plain python, no CAD. Reads the frozen geometry constants from ../../../arm_v2b.py by regex (falls back to the values below).

Joint: ISO 7379 d8 x 50 / M6 12.9 shoulder screw, in from inboard through the B2c d8.2 hole (far support, radial play),
through the spring-1 eye, d8 shoulder seats on PBS (A36 .250, d6.6 hole), M6 threads into PBT (A36 .250, tapped).
Torque 4.0 N.m, medium threadlocker.

Model
 1. spring force F(q2): same formula as arm_v2b.spring_check (81046CS: k 8.756, Fi 120.1, Le 119).
 2. bolted joint at the seat (VDI 2230-style, tapped-thread joint ESV): bolt / member compliance, embedding f_Z, residual preload.
 3. seat = rigid shoulder on a Winkler bed over the d8 / d6.6 annulus (bed stiffness from the VDI member stiffness),
    bolt in tension (k_S) and in bending (beam from the seat to the PBT thread), solved for partial contact (no tension in the contact).
 4. post = d8 beam, cantilever from that nonlinear seat; far support = B2c hole with radial gap g (engages when the deflection reaches g).
 5. section checks at the M6 neck (seat plane) and the first engaged thread (PBT face): static (12.9 yield), fatigue (VDI sigma_ASV),
    seat bearing (VDI p_G S235 = 490, A36 yield 250), transverse slip at the shoulder (VDI: F_KR >= F_Q / mu).
usage: python3 postb_joint.py
"""
import math, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'arm_v2b.py'))

# ------------------------------------------------------------------ geometry from the model
def _grab():
    g = dict(PBX=123.25, PBZoff=-24.5, W_J3SH=19.15, T250S=6.35, PB_SP=6.35, PB_L=50.0, SPW=-13.5, W_J2OUT=-38.0, TL=4.75,
             PA_R=22.75, PA_AL=110.0, B2c_hole=8.2, PBS_hole=6.6, src='fallback')
    try:
        s = open(SRC).read()
        def f(pat):
            m = re.search(pat, s); return float(m.group(1)) if m else None
        v = dict(PBX=f(r'PBX, PBZ = ([\d.]+), Z2 - '), PBZoff=-f(r'PBX, PBZ = [\d.]+, Z2 - ([\d.]+)'),
                 W_J3SH=f(r'W_J2OUT, W_J3SH, W_J3OUT = [-\d.]+, ([\d.]+)'), PB_SP=f(r'^PB_SP = ([\d.]+)'.replace('^', '\n')),
                 PB_L=f(r'PA_L, PB_L, PA_SP = [\d.]+, ([\d.]+)'), SPW=f(r'SPW = ([-\d.]+);'), W_J2OUT=f(r'W_J2OUT, W_J3SH, W_J3OUT = ([-\d.]+)'),
                 TL=f(r"TL = float\(os.environ.get\('TL', ([\d.]+)\)\)"), PA_R=f(r'PA_R, PA_AL = ([\d.]+), '), PA_AL=f(r'PA_R, PA_AL = [\d.]+, ([\d.]+)'),
                 B2c_hole=f(r'holes_y\(B2c, \[\(PBX, PBZ\)\], ([\d.]+)'), PBS_hole=f(r'holes_y\(PBS, \[\(PBX, PBZ\)\], ([\d.]+)'),
                 T250S=f(r'T063 = [\d.]+; T250S = ([\d.]+)'))
        if all(x is not None for x in v.values()): g.update(v); g['src'] = SRC
    except OSError:
        pass
    return g

GEO = _grab()
wo0 = GEO['W_J3SH']; brp0 = wo0 - GEO['T250S']          # PBT = brp0 .. wo0 (12.80 .. 19.15)
seat = brp0 - GEO['PB_SP']                               # shoulder seat = PBS inner face (6.45)
wi0, wi1 = GEO['W_J2OUT'], GEO['W_J2OUT'] + GEO['TL']    # B2c wall -38.00 .. -33.25
head = seat - GEO['PB_L']                                # head under-face
A_LEVER = seat - GEO['SPW']                              # spring line to the seat
B_OUT, B_IN = seat - wi0, seat - wi1                     # seat to the B2c outer / inner face
T_PBS = GEO['PB_SP']; T_PBT = GEO['T250S']

# ------------------------------------------------------------------ spring 1 (copy of arm_v2b.spring_check)
def spring_rows():
    k, Fi, Le = 8.756, 120.1, 119.0
    rows = []
    for q in range(-15, 191, 1):
        d = math.radians(GEO['PA_AL'] - q); ax, az = GEO['PA_R'] * math.cos(d), GEO['PA_R'] * math.sin(d)
        bx, bz = GEO['PBX'], GEO['PBZoff']
        L = math.hypot(bx - ax, bz - az); x = L - Le
        F = Fi + k * x if x > 0 else 0.0
        rows.append((q, L, F, math.degrees(math.atan2(az - bz, ax - bx))))
    return rows

# ------------------------------------------------------------------ materials, screw (ISO 7379 d8 / M6, 12.9)
E_S, E_P = 205000.0, 200000.0
RP_129 = 1080.0                        # ISO 898-1 12.9 R_p0.2 min
d, P_ = 6.0, 1.0
d2 = 5.350; d3 = 4.773                 # ISO 724 M6: pitch dia, minor dia (external)
A_N = math.pi / 4 * d ** 2; A_d3 = math.pi / 4 * d3 ** 2; A_s = math.pi / 4 * ((d2 + d3) / 2) ** 2
D_NECK, L_NECK = 4.5, 2.5              # ISO 7379 d8: undercut / neck d3 ~4.5 x g ~2.5 next to the shoulder (assumption, catalogue dims)
A_neck = math.pi / 4 * D_NECK ** 2
I_neck = math.pi * D_NECK ** 4 / 64; I_d3 = math.pi * d3 ** 4 / 64
W_neck = math.pi * D_NECK ** 3 / 32; W_d3 = math.pi * d3 ** 3 / 32
THREAD_LEN = 11.0                      # ISO 7379 d8: b = 11 (HW-SHLDR1)
L_ENG = THREAD_LEN - T_PBS             # engaged in PBT (tip 1.70 inside the PBT outer face)
D_SH = 8.0; I_SH = math.pi * D_SH ** 4 / 64; EI_SH = E_S * I_SH
SIG_ASV = 0.85 * (150.0 / d + 45.0)    # VDI 2230 rolled before heat treatment (SV), N_D = 2e6
SIG_AZ_1e6 = SIG_ASV * (2e6 / 1e6) ** (1 / 3)   # VDI finite life at 1e6
SD_REQ = 1.2
# neck (ISO 7379 undercut next to the shoulder): not a thread, own allowable (assumption): Rm 1220, sigma_bW 0.45 Rm, surface 0.9, size 0.95,
# K_f 2.2 (undercut root radius ~0.4-0.6, unknown per maker), Goodman mean-stress, required S >= 1.5 (notch factor not known)
RM_129 = 1220.0; KF_NECK = 2.2; S_NECK = 1.5
def sig_A_neck(sig_m): return 0.45 * RM_129 * 0.9 * 0.95 / KF_NECK * max(0.0, 1 - sig_m / RM_129)
P_G = 490.0; SY_A36 = 250.0            # VDI 2230 table A9 S235JR p_G; A36 yield min
MU_T = 0.15                            # interface friction shoulder / PBS (steel / mill-scale A36, dry; LESSONS F44: 0.15, no Loctite credit)
SLIP_REQ = 1.2

def annulus(Do, Di): return math.pi / 4 * (Do ** 2 - Di ** 2)

# ------------------------------------------------------------------ VDI compliances
def vdi(dh_pbs, dW=D_SH):
    lK = T_PBS
    dS = (0.4 * d / (E_S * A_N)                        # head (here: the shoulder) part
          + L_NECK / (E_S * A_neck)                    # neck
          + (lK - L_NECK) / (E_S * A_d3)               # free loaded thread inside PBS
          + 0.5 * d / (E_S * A_d3)                     # engaged thread
          + 0.33 * d / (E_P * A_N))                    # tapped part (ESV)
    bL = lK / dW; y = 3.0                              # D_A' / d_W >= 3 (PBS is 41 x 26 around the hole)
    tphi = 0.348 + 0.013 * math.log(bL) + 0.193 * math.log(y)
    w = 2.0                                            # ESV
    Dg = dW + w * lK * tphi
    dP = 2 * math.log((dW + dh_pbs) * (Dg - dh_pbs) / ((dW - dh_pbs) * (Dg + dh_pbs))) / (w * E_P * math.pi * dh_pbs * tphi)
    # bolt bending beam, seat (x=0) to an effective clamp 0.33 d inside PBT: flexibility integrals
    Lb = lK + 0.33 * d
    n = 400; fvv = fvm = fmm = 0.0
    for i in range(n):
        x = (i + 0.5) * Lb / n; I = I_neck if x < L_NECK else I_d3; dx = Lb / n
        fvv += x * x / (E_S * I) * dx; fvm += x / (E_S * I) * dx; fmm += 1 / (E_S * I) * dx
    k_Sb = 1.0 / (fmm - fvm ** 2 / fvv)                # end rotation, no lateral translation (stick)
    return dict(dS=dS, dP=dP, kS=1 / dS, kP=1 / dP, tphi=tphi, Lb=Lb, fvv=fvv, fvm=fvm, fmm=fmm, k_Sb=k_Sb, PhiK=dP / (dS + dP))

# ------------------------------------------------------------------ seat: rigid shoulder on a Winkler annulus + bolt
class Seat:
    def __init__(self, F_res, dh_pbs, Do=D_SH, kSb_scale=1.0, kw_scale=1.0, nr=12, nt=72):
        self.v = vdi(dh_pbs, Do); self.F0 = F_res; self.kS = self.v['kS']; self.kSb = self.v['k_Sb'] * kSb_scale
        self.A = annulus(Do, dh_pbs); self.kw = self.v['kP'] / self.A * kw_scale
        ri, ro = dh_pbs / 2, Do / 2; self.ro = ro
        self.pts = []                                   # strips across the load direction: chord width of the annulus x dx
        nx = 160
        for i in range(nx):
            x = -ro + (i + 0.5) * 2 * ro / nx; w = 2 * math.sqrt(max(ro * ro - x * x, 0.0)) - (2 * math.sqrt(ri * ri - x * x) if abs(x) < ri else 0.0)
            self.pts.append((x, w * 2 * ro / nx))
        self.A = sum(p[1] for p in self.pts); self.kw = self.v['kP'] / self.A * kw_scale
        self.u0 = F_res / (self.kw * self.A)
    def contact(self, u, th):
        C = Mc = 0.0; pmax = 0.0; Ain = 0.0
        for x, dA in self.pts:
            c = u + th * x
            if c > 0: p = self.kw * c; C += p * dA; Mc += p * x * dA; pmax = max(pmax, p); Ain += dA
        return C, Mc, pmax, Ain
    def at_theta(self, th):
        lo, hi = -1.0, 1.0                              # solve contact force = bolt force for u
        for _ in range(50):
            u = (lo + hi) / 2; C = self.contact(u, th)[0]; FS = self.F0 + self.kS * (self.u0 - u)
            if C > FS: hi = u
            else: lo = u
        C, Mc, pmax, Ain = self.contact(u, th); FS = self.F0 + self.kS * (self.u0 - u)
        return dict(th=th, u=u, FS=FS, Mc=Mc, Mb=self.kSb * th, M=Mc + self.kSb * th, pmax=pmax, contact=Ain / self.A)
    def at_moment(self, M):
        if M <= 0: return self.at_theta(0.0)
        lo, hi = 0.0, 0.05
        for _ in range(45):
            th = (lo + hi) / 2
            if self.at_theta(th)['M'] > M: hi = th
            else: lo = th
        return self.at_theta((lo + hi) / 2)
    def M_open(self):                                   # first lift-off at the annulus edge
        lo, hi = 0.0, 0.05
        for _ in range(45):
            th = (lo + hi) / 2; r = self.at_theta(th)
            if r['contact'] < 0.999: hi = th
            else: lo = th
        return self.at_theta(lo)['M']

# ------------------------------------------------------------------ post beam with the far support
def post(seatobj, Pf, a=None, b=None, gap=1.0):
    a = A_LEVER if a is None else a; b = B_OUT if b is None else b
    def defl(R):
        M = Pf * a - R * b; s = seatobj.at_moment(M)
        return s['th'] * b + Pf * a * a * (3 * b - a) / (6 * EI_SH) - R * b ** 3 / (3 * EI_SH), s
    d0, s0 = defl(0.0)
    if d0 <= gap: return dict(R=0.0, Mseat=Pf * a, seat=s0, d_b=d0, share=1.0)
    lo, hi = 0.0, Pf * a / b
    for _ in range(45):
        R = (lo + hi) / 2; dd, s = defl(R)
        if dd > gap: lo = R
        else: hi = R
    R = (lo + hi) / 2; dd, s = defl(R)
    return dict(R=R, Mseat=Pf * a - R * b, seat=s, d_b=dd, share=(Pf * a - R * b) / (Pf * a))

# ------------------------------------------------------------------ bolt section stresses
def sections(seatobj, sres, V_seat, mu=MU_T):
    """neck (x=0) and first engaged thread (x = PBS thickness). Rotation part (stick) + the shear the friction cannot carry."""
    v = seatobj.v; FS = sres['FS']; th = sres['th']
    M0r = seatobj.kSb * th; V0r = -v['fvm'] / v['fvv'] * M0r          # rotation, no lateral translation
    Vb = max(0.0, V_seat - mu * FS)                                    # slip: bolt carries the rest of the transverse load
    M0s = -v['fvm'] / v['fmm'] * Vb                                    # guided (no end rotation) shear bending
    out = {}
    for name, x, A, W in (('neck', 0.0, A_neck, W_neck), ('thread', T_PBS, A_d3, W_d3)):
        Mr = M0r + V0r * x; Ms = M0s + Vb * x
        Mb = abs(Mr) + abs(Ms)                                         # worst-sign sum
        out[name] = dict(sig_ax=FS / A, sig_b=Mb / W, sig=FS / A + Mb / W, Mb=Mb, Vb=Vb)
    return out

def thread_torque(F, muG=0.12): return F * (0.16 * P_ + 0.58 * muG * d2)   # VDI thread torque, N.mm

def strip_PBT(le, Rm=400.0):           # internal thread strip, A36 (Rm 400 min), at d_min / E_max of M6-6H/6g
    dmin, Emax = 5.794, 5.500
    return 0.6 * Rm * math.pi * le * dmin * (0.5 + 0.57735 * (dmin - Emax))

# ------------------------------------------------------------------ one full case
def case(T=4.0, K=0.20, fZ=0.008, dh=6.6, Do=D_SH, gap=1.0, Pf=None, kSb_scale=1.0, kw_scale=1.0, quiet=True):
    Pf = PMAX if Pf is None else Pf
    v = vdi(dh, Do); FV = T * 1e3 / (K * d); FZ = fZ / (v['dS'] + v['dP']); Fres = max(FV - FZ, 0.0)
    S = Seat(Fres, dh, Do, kSb_scale, kw_scale)
    pk = post(S, Pf, gap=gap); s = pk['seat']
    V_seat = Pf - pk['R']
    sec1 = sections(S, s, V_seat); s0 = S.at_moment(0.0); sec0 = sections(S, s0, 0.0)
    amp = {k: (sec1[k]['sig'] - sec0[k]['sig']) / 2 for k in sec1}
    mean = {k: (sec1[k]['sig'] + sec0[k]['sig']) / 2 for k in sec1}
    SDt = SIG_ASV / max(amp['thread'], 1e-9); SDn = sig_A_neck(mean['neck']) / max(amp['neck'], 1e-9)
    return dict(T=T, K=K, fZ=fZ, dh=dh, FV=FV, FZ=FZ, Fres=Fres, Mopen=S.M_open(), post=pk, seat=s, sec=sec1, amp=amp, mean=mean, SDt=SDt, SDn=SDn,
                slip=MU_T * s['FS'] / V_seat if V_seat > 0 else 99, p_avg_asm=FV / annulus(Do, dh), p_edge=s['pmax'], v=v)

ROWS = spring_rows(); P_MODEL = max(r[2] for r in ROWS)
PMAX = 377.4                           # design peak used by the T3 FEA (coordinator 12-15): model curve max scaled up for spring tolerance

def main():
    pr = print
    pr('=' * 100); pr('POST B JOINT  (ISO 7379 d8 x %.0f / M6 12.9, seat on PBS A36 .250 d%.1f, M6 in PBT A36 .250)' % (GEO['PB_L'], GEO['PBS_hole']))
    pr('geometry source:', GEO['src'])
    pr('  PBT %.2f..%.2f  PBS %.2f..%.2f  seat y %.2f  head under-face y %.2f  B2c %.2f..%.2f  spring plane y %.2f' % (brp0, wo0, seat, brp0, seat, head, wi0, wi1, GEO['SPW']))
    pr('  lever seat -> spring line a = %.2f mm (brief: 19.95)   seat -> B2c inner / outer face %.2f / %.2f   head gap to B2c %.2f' % (A_LEVER, B_IN, B_OUT, wi0 - head))
    pr('  M6 engaged in PBT %.2f mm = %.2f D (thread b %.0f - PBS %.2f); strip (A36 Rm 400) %.0f N' % (L_ENG, L_ENG / d, THREAD_LEN, T_PBS, strip_PBT(L_ENG)))
    loaded = [r for r in ROWS if r[2] > 0]; slack = [r[0] for r in ROWS if r[2] == 0]
    pr('\nSPRING 1: model curve peak %.1f N (design peak used here %.1f N, as the T3 FEA) at q2 %d deg; slack q2 %d..%d deg; pull direction over the loaded range %.0f..%.0f deg (box frame)' % (
        P_MODEL, PMAX, max(ROWS, key=lambda r: r[2])[0], min(slack), max(slack), min(r[3] for r in loaded), max(r[3] for r in loaded)))
    pr('  -> load cycle 0 <-> %.1f N each pass through the slack band; seat moment peak %.3f N.m' % (PMAX, PMAX * A_LEVER / 1e3))
    for q in (-15, 0, 20, 40, 50, 52, 181, 185, 190):
        r = [x for x in ROWS if x[0] == q][0]; pr('   q2 %4d  L %.1f  F %.1f N' % (q, r[1], r[2]))

    v = vdi(6.6)
    pr('\nBOLTED SEAT (VDI 2230 style, ESV, l_K = PBS %.2f)' % T_PBS)
    pr('  delta_S %.3g mm/N (k_S %.0f N/mm), delta_P %.3g mm/N (k_P %.0f N/mm), Phi_K %.3f, cone tan(phi) %.3f' % (v['dS'], v['kS'], v['dP'], v['kP'], v['PhiK'], v['tphi']))
    pr('  bolt bending stiffness seat->PBT (stick) %.3g N.mm/rad; Winkler annulus rotation stiffness %.3g N.mm/rad' % (v['k_Sb'], v['kP'] / annulus(8, 6.6) * math.pi / 64 * (8 ** 4 - 6.6 ** 4)))
    pr('  embedding f_Z: VDI table 5, Rz 10-40: thread 3 + shoulder 3 + PBS/PBT 2 = 8 um (range 5..10)')
    for fz in (0.005, 0.008, 0.010): pr('    f_Z %2.0f um -> F_Z %.0f N' % (fz * 1e3, fz / (v['dS'] + v['dP'])))
    pr('  preload at 4.0 N.m: K 0.15 %.0f / K 0.20 %.0f / K 0.25 %.0f N' % tuple(4.0e3 / (k * d) for k in (0.15, 0.2, 0.25)))
    pr('  transverse slip needs F_res >= %.1f x %.0f / %.2f = %.0f N at the shoulder' % (SLIP_REQ, PMAX, MU_T, SLIP_REQ * PMAX / MU_T))

    pr('\nFAR SUPPORT: B2c hole d%.1f +-0.127 (SCS) = %.3f..%.3f; shank ISO 7379 f9 7.951..7.987 (brief h8 7.978..8.000) -> radial play %.3f..%.3f (nominal %.3f)' % (
        GEO['B2c_hole'], GEO['B2c_hole'] - 0.127, GEO['B2c_hole'] + 0.127, (GEO['B2c_hole'] - 0.127 - 8.0) / 2, (GEO['B2c_hole'] + 0.127 - 7.951) / 2, (GEO['B2c_hole'] - 7.969) / 2))
    pr('  position B2c hole vs PBT tap after assembly: assumed e <= 0.30 radial (3 laser parts +-0.127 + PBT/PBS on ONE M4 in d4.5 + M3 seam float)')
    pr('  -> effective gap in the pull direction g = play - e_par: -0.26 .. +0.49 (g <= 0: post bears / is pre-bent at assembly)')
    pr('  moment share of the seat at peak load (T 4.0, f_Z 8 um), contact at the B2c outer face b = %.2f (inner face %.2f in brackets):' % (B_OUT, B_IN))
    pr('     gap mm |  K 0.20 seat share  M_seat N.m  R_B2c N |  K 0.25 share  M_seat |  K 0.15 share  M_seat')
    for g in (0.0, 0.02, 0.04, 0.06, 0.08, 0.10, 0.15, 0.20, 0.30, 0.49):
        cs = [case(K=k, gap=g) for k in (0.20, 0.25, 0.15)]
        ci = case(K=0.20, gap=g); pin = post(Seat(ci['Fres'], 6.6), PMAX, b=B_IN, gap=g)
        pr('     %5.2f  |   %5.2f (%4.2f)   %6.3f     %6.1f  |   %5.2f   %6.3f  |   %5.2f   %6.3f' % (
            g, cs[0]['post']['share'], pin['share'], cs[0]['post']['Mseat'] / 1e3, cs[0]['post']['R'], cs[1]['post']['share'], cs[1]['post']['Mseat'] / 1e3, cs[2]['post']['share'], cs[2]['post']['Mseat'] / 1e3))
    c = case(gap=10)
    pr('  deflection at the B2c face with the seat taking everything (K 0.20, f_Z 8): %.3f mm -> the support only helps for g < that' % c['post']['d_b'])

    pr('\nWORST CASE = far support not engaged (g >= ~0.1, most of the tolerance band). Seat moment %.3f N.m' % (PMAX * A_LEVER / 1e3))
    hdr = '  %-34s %7s %7s %7s %7s %6s %7s %7s %7s %7s %7s %7s %6s'
    pr(hdr % ('case', 'F_V', 'F_res', 'M_open', 'contact', 'F_S', 'p_asm', 'p_edge', 'sigN', 'sigT', 'ampN', 'ampT', 'slip'))
    WC = []
    for lab, kw in (('as spec, no embedding, K 0.20', dict(fZ=0.0)), ('as spec, K 0.20, f_Z 5', dict(fZ=0.005)), ('as spec, K 0.20, f_Z 8  (NOMINAL)', dict()),
                    ('as spec, K 0.25, f_Z 8', dict(K=0.25)), ('as spec, K 0.15, f_Z 8', dict(K=0.15)), ('as spec, K 0.25, f_Z 10', dict(K=0.25, fZ=0.010)),
                    ('as spec, K 0.20, f_Z 8, PBS hole 6.727', dict(dh=6.727)), ('nominal, bolt bending x0.5', dict(kSb_scale=0.5)), ('nominal, Winkler bed x0.5', dict(kw_scale=0.5)), ('nominal, Winkler bed x2 (VDI cone)', dict(kw_scale=2.0)), ('model peak 329.9 N, nominal', dict(Pf=329.9))):
        r = case(gap=10, **kw); WC.append((lab, r))
        pr('  %-34s %7.0f %7.0f %7.2f %7.2f %6.0f %7.0f %7.0f %7.0f %7.0f %7.1f %7.1f %6.2f' % (
            lab, r['FV'], r['Fres'], r['Mopen'] / 1e3, r['seat']['contact'], r['seat']['FS'], r['p_avg_asm'], r['p_edge'],
            r['sec']['neck']['sig'], r['sec']['thread']['sig'], r['amp']['neck'], r['amp']['thread'], r['slip']))
    pr('  (F in N, M_open N.m = first lift-off of the annulus edge incl. bolt bending, contact = fraction of the annulus still in contact at peak,')
    pr('   p_asm = average shoulder pressure at assembly, p_edge = Winkler peak at load, sigN / sigT = max stress at peak load at neck / first thread,')
    pr('   ampN / ampT = stress amplitude for 0 <-> %.0f N, slip = mu F_S / V (needs >= %.1f))' % (PMAX, SLIP_REQ))
    nom = WC[2][1]
    pr('\n  NOMINAL detail: F_V %.0f, F_Z %.0f, F_res %.0f N; at peak F_S %.0f N, seat rotation %.2e rad, bolt shear (friction short) %.0f N' % (
        nom['FV'], nom['FZ'], nom['Fres'], nom['seat']['FS'], nom['seat']['th'], nom['sec']['neck']['Vb']))
    pr('    neck: ax %.0f + bend %.0f MPa  | thread: ax %.0f + bend %.0f MPa' % (nom['sec']['neck']['sig_ax'], nom['sec']['neck']['sig_b'], nom['sec']['thread']['sig_ax'], nom['sec']['thread']['sig_b']))
    pr('    Astra-style linear annulus opening (shoulder alone, no embedding, K 0.2): F W / A = %.2f N.m' % (4e3 / 1.2 * (math.pi * (8 ** 4 - 6.6 ** 4) / (32 * 8)) / annulus(8, 6.6) / 1e3))

    # static
    pr('\nSTATIC (max preload K 0.15, no embedding, peak load, torsion k_tau 0.5 in service / 1.0 at assembly, mu_G 0.12)')
    r = case(K=0.15, fZ=0.0, gap=10)
    tq = thread_torque(r['FV']); tau = tq / (math.pi * D_NECK ** 3 / 16)
    sa = r['FV'] / A_neck; vm_asm = math.sqrt(sa ** 2 + 3 * tau ** 2)
    sn = r['sec']['neck']['sig']; vm_srv = math.sqrt(sn ** 2 + 3 * (0.5 * tau) ** 2)
    pr('  neck d%.1f: assembly sig %.0f tau %.0f -> VM %.0f MPa (%.0f %% of R_p0.2 1080)' % (D_NECK, sa, tau, vm_asm, 100 * vm_asm / RP_129))
    pr('  neck in service at peak: sig %.0f + 0.5 tau -> VM %.0f MPa (%.0f %%)  | first thread sig %.0f MPa' % (sn, vm_srv, 100 * vm_srv / RP_129, r['sec']['thread']['sig']))
    pr('  PBT strip %.0f N vs F_S max %.0f -> %.1f' % (strip_PBT(L_ENG), r['seat']['FS'], strip_PBT(L_ENG) / r['seat']['FS']))
    pr('  shoulder bearing at assembly: d8/d6.6 %.1f mm2 -> %.0f MPa; hole at +0.127 (6.727) %.1f mm2 -> %.0f; + 0.1 shoulder edge break (7.8) %.1f mm2 -> %.0f   (p_G 490, A36 Sy 250)' % (
        annulus(8, 6.6), r['FV'] / annulus(8, 6.6), annulus(8, 6.727), r['FV'] / annulus(8, 6.727), annulus(7.8, 6.727), r['FV'] / annulus(7.8, 6.727)))

    pr('\nFATIGUE allowables: VDI sigma_ASV (SV, rolled before HT) d6 = %.1f MPa at 2e6; finite life 1e6 = %.1f MPa; required S_D >= %.1f -> amplitude <= %.1f MPa (endurance basis)' % (
        SIG_ASV, SIG_AZ_1e6, SD_REQ, SIG_ASV / SD_REQ))
    pr('  neck (undercut, not a thread): 0.45 Rm x 0.9 x 0.95 / K_f %.1f, Goodman on the mean; required S >= %.1f' % (KF_NECK, S_NECK))
    for lab, r in WC:
        ok = r['SDt'] >= SD_REQ and r['SDn'] >= S_NECK and r['slip'] >= SLIP_REQ
        pr('  %-38s thread amp %5.1f S_D %4.2f (1e6 %4.2f) | neck amp %5.1f mean %4.0f allow %4.0f S %4.2f | slip %4.2f -> %s' % (lab, r['amp']['thread'], r['SDt'], SIG_AZ_1e6 / max(r['amp']['thread'], 1e-9),
            r['amp']['neck'], r['mean']['neck'], sig_A_neck(r['mean']['neck']), r['SDn'], r['slip'], 'OK' if ok else 'FAIL'))

    # fixes
    pr('\nFIX SWEEP (far support not engaged). Pass = slip >= 1.2 and fatigue (governing thread / neck, scaled to 1.2) >= 1.2 at K 0.25 and 0.20 + f_Z 8, bearing p_asm <= 490 at K 0.15 (no embedding)')
    pr('   T N.m  PBS hole | K0.25 fZ8: F_res  slip  S_D  | K0.20 fZ8: F_res  slip  S_D  | K0.15: p_asm(nom hole)  p_asm(hole+0.127)  neck VM%%  | verdict')
    for dh in (6.6, 6.4):
        for T in (4.0, 5.0, 6.0, 6.5, 7.0, 7.5, 8.0):
            lo = case(T=T, K=0.25, dh=dh, gap=10); mid = case(T=T, K=0.20, dh=dh, gap=10); hi = case(T=T, K=0.15, fZ=0.0, dh=dh, gap=10)
            sd = lambda r: min(r['SDt'] / SD_REQ, r['SDn'] / S_NECK) * SD_REQ   # governing of thread / neck, scaled to the 1.2 target
            p_tol = hi['FV'] / annulus(8, dh + 0.127)
            tq = thread_torque(hi['FV']); tau = tq / (math.pi * D_NECK ** 3 / 16); vm = math.sqrt((hi['FV'] / A_neck) ** 2 + 3 * tau ** 2)
            ok = lo['slip'] >= SLIP_REQ and sd(lo) >= SD_REQ and sd(mid) >= SD_REQ and p_tol <= P_G and vm <= 0.9 * RP_129
            pr('   %4.1f    %4.1f   |   %6.0f  %4.2f  %4.2f  |   %6.0f  %4.2f  %4.2f  |        %4.0f              %4.0f           %3.0f    | %s' % (
                T, dh, lo['Fres'], lo['slip'], sd(lo), mid['Fres'], mid['slip'], sd(mid), hi['p_avg_asm'], p_tol, 100 * vm / RP_129, 'PASS' if ok else 'fail'))
    pr('\nRECOMMENDED WINDOW: shoulder bearing at max preload (K 0.15, T / (0.15 d)) incl. SCS hole +0.127 and a 0.1 shoulder edge break (eff. OD 7.8)')
    for T in (6.0, 6.5):
        for dh in (6.6, 6.4):
            F = T * 1e3 / (0.15 * d)
            pr('   T %.1f  PBS d%.1f: F_V,max %.0f N -> p nominal %.0f | hole +0.127 %.0f | + edge break %.0f MPa  (p_G 490)' % (
                T, dh, F, F / annulus(8, dh), F / annulus(8, dh + 0.127), F / annulus(7.8, dh + 0.127)))
    for T in (6.0, 6.5):
        r = case(T=T, K=0.25, dh=6.4, Do=7.8, gap=10)
        pr('   T %.1f  PBS d6.4, OD 7.8, K 0.25 f_Z 8: F_res %.0f, thread S_D %.2f, neck S %.2f, slip %.2f' % (T, r['Fres'], r['SDt'], r['SDn'], r['slip']))
    # far support d8.1
    pr('\nB2c hole d8.1 option: hole 7.973..8.227 vs shank f9 max 7.987 / h8 max 8.000 -> interference up to %.3f mm (f9) / %.3f (h8): REJECT' % (7.987 - 7.973, 8.000 - 7.973))
    pr('  and the support only takes load for g < %.3f mm, while hole position alone (e up to 0.30) is larger than that' % case(gap=10)['post']['d_b'])

if __name__ == '__main__':
    main()
