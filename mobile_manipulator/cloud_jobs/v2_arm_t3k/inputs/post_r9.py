"""r9 post-B joint model (Astra r8 #1 #2 #5 #7): ISO 7379 d8 / M6 12.9 shoulder screw, seat + bolt + friction solved together.
Plain python3, no CAD.   usage: python3 post_r9.py [> post_r9.log]

Changes against r6 postb_joint.py (which r8 used):
 * #7  translation u, rotation phi and seat friction solved together. Stick (u = 0) is checked with the TRUE friction demand
       F_f = P + |V_bolt(phi)| (the stick rotation makes the bolt push the shoulder sideways); if F_f > mu F_S the joint slips and
       (u, phi) are solved with F_f = mu F_S; the bolt then carries the rest in shear + bending. Slip margin = mu F_S / F_f(stick).
 * #1  both preload extremes: LO = T -tool, K 0.25, f_Z max;  HI = T +tool, K 0.15, f_Z 0 (Goodman mean at its highest).
       ISO 7379 minimum undercut d_g2 4.40 (was 4.5), K_f from Peterson (r2 min 0.53) shown, the conservative 2.2 kept.
 * #2  seat at the ISO 7379 minimum shoulder 7.951 with the 0.15 edge break (effective OD 7.651) on the max hole / washer bore.
 * #5  thread engagement from ISO 7379 b min 10.75 (tip) / b max 11.25 (tip clearance), minus 1 P for the tip chamfer; strip at
       6g/6H limits (d_min 5.794, E_max 5.500), Rm of the tapped part.
"""
import math, os, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('pj', os.path.join(HERE, '..', 'r6_postb', 'postb_joint.py'))
pj = importlib.util.module_from_spec(_s); _s.loader.exec_module(pj)   # spring curve, Seat (Winkler annulus) re-used

E_S = 205000.0; d = 6.0; P_ = 1.0; d2 = 5.350; d3 = 4.773
A_N = math.pi / 4 * d ** 2; A_d3 = math.pi / 4 * d3 ** 2
RP, RM = 1080.0, 1220.0
P_LOAD = 377.4; MU = 0.15
SIG_ASV = 0.85 * (150.0 / d + 45.0)          # 59.5 MPa, VDI 2230 rolled before HT
ISO7379 = dict(ds=(7.951, 7.987), edge=0.15, b=(10.75, 11.25), dg2=(4.40, 4.68), g2=2.5, r2=0.53, dk=13.0, k=5.5)

def kf_peterson():
    D, dd, r = 8.0, ISO7379['dg2'][0], ISO7379['r2']
    # Peterson stepped round bar, D/d 1.82, r/d 0.12 (chart values, read conservatively): tension Kt 1.80, bending Kt 1.65
    a = 0.025 * (2070.0 / RM) ** 1.8; q = 1 / (1 + a / r)
    return dict(D_d=D / dd, r_d=r / dd, Kt_t=1.80, Kt_b=1.65, q=q, Kf_t=1 + q * 0.80, Kf_b=1 + q * 0.65)

class Joint:
    """lK = clamped thickness under the shoulder (washer and/or plate), Do/Di = seat annulus, a = lever seat -> spring line."""
    def __init__(s, a, lK, Do, Di, dg2=4.40, Ep=200000.0, Rm_tap=515.0, eng=5.0):
        s.a, s.lK, s.Do, s.Di, s.dg2, s.Ep, s.Rm_tap, s.eng = a, lK, Do, Di, dg2, Ep, Rm_tap, eng
        s.A_neck = math.pi / 4 * dg2 ** 2; s.W_neck = math.pi * dg2 ** 3 / 32; s.W_d3 = math.pi * d3 ** 3 / 32
        Ln = min(ISO7379['g2'], lK)
        s.dS = (0.4 * d / (E_S * A_N) + Ln / (E_S * s.A_neck) + (lK - Ln) / (E_S * A_d3) + 0.5 * d / (E_S * A_d3) + 0.33 * d / (s.Ep * A_N))
        tphi = 0.348 + 0.013 * math.log(lK / Do) + 0.193 * math.log(3.0); w = 2.0; Dg = Do + w * lK * tphi
        s.dP = 2 * math.log((Do + Di) * (Dg - Di) / ((Do - Di) * (Dg + Di))) / (w * s.Ep * math.pi * Di * tphi)
        Lb = lK + 0.33 * d; n = 400; fvv = fvm = fmm = 0.0
        for i in range(n):
            x = (i + 0.5) * Lb / n; I = math.pi * (dg2 if x < Ln else d3) ** 4 / 64; dx = Lb / n
            fvv += x * x / (E_S * I) * dx; fvm += x / (E_S * I) * dx; fmm += dx / (E_S * I)
        s.fvv, s.fvm, s.fmm = fvv, fvm, fmm; s.det = fvv * fmm - fvm ** 2
        s.Ln = Ln
    def bolt(s, u, ph):                                  # forces ON the bolt tip from the shoulder (V lateral, C couple)
        return (s.fmm * u - s.fvm * ph) / s.det, (-s.fvm * u + s.fvv * ph) / s.det
    def seat(s, Fres):
        S = pj.Seat.__new__(pj.Seat)                     # Winkler annulus with this joint's stiffness
        S.F0 = Fres; S.kS = 1 / s.dS; ri, ro = s.Di / 2, s.Do / 2; S.ro = ro; S.pts = []; nx = 80
        for i in range(nx):
            x = -ro + (i + 0.5) * 2 * ro / nx
            wdt = 2 * math.sqrt(max(ro * ro - x * x, 0.0)) - (2 * math.sqrt(ri * ri - x * x) if abs(x) < ri else 0.0)
            S.pts.append((x, wdt * 2 * ro / nx))
        S.A = sum(p[1] for p in S.pts); S.kw = (1 / s.dP) / S.A; S.u0 = Fres / (S.kw * S.A); S.kSb = 0.0
        return S
    def contact(s, S, ph):                               # axial equilibrium for a given seat rotation -> F_S, contact moment
        lo, hi = -1.0, 1.0
        for _ in range(42):
            u = (lo + hi) / 2; C = S.contact(u, ph)[0]; FS = S.F0 + S.kS * (S.u0 - u)
            if C > FS: hi = u
            else: lo = u
        C, Mc, pmax, Ain = S.contact(u, ph); return S.F0 + S.kS * (S.u0 - u), Mc, pmax, Ain / S.A
    def solve(s, Fres, P=P_LOAD, Ma=None):
        S = s.seat(Fres); Ma = P * s.a if Ma is None else Ma
        def stick(ph): FS, Mc, pm, cf = s.contact(S, ph); V, C = s.bolt(0.0, ph); return Mc + C - Ma, FS, Mc, V, C, pm, cf
        lo, hi = 0.0, 0.2
        for _ in range(42):
            ph = (lo + hi) / 2
            if stick(ph)[0] > 0: hi = ph
            else: lo = ph
        r, FS, Mc, V, C, pm, cf = stick((lo + hi) / 2); ph = (lo + hi) / 2
        Ff = P - V; slip = MU * FS / Ff; u = 0.0; mode = 'stick'
        if slip < 1.0:                                   # slipping: friction = mu F_S, solve u and phi together
            mode = 'SLIP'
            def res(ph):
                FS, Mc, pm, cf = s.contact(S, ph); Vt = P - MU * FS          # bolt shear needed
                u = (Vt * s.det + s.fvm * ph) / s.fmm; V, C = s.bolt(u, ph)
                return Mc + C - Ma, FS, Mc, V, C, pm, cf, u
            lo, hi = 0.0, 0.2
            for _ in range(42):
                ph = (lo + hi) / 2
                if res(ph)[0] > 0: hi = ph
                else: lo = ph
            r, FS, Mc, V, C, pm, cf, u = res((lo + hi) / 2); ph = (lo + hi) / 2
        mn = max(abs(C), abs(C + V * s.Ln)); mt = abs(C + V * s.lK)
        return dict(ph=ph, u=u, FS=FS, Mc=Mc, V=V, C=C, Ff=Ff, slip=slip, mode=mode, pmax=pm, contact=cf,
                    sn=FS / s.A_neck + mn / s.W_neck, st=FS / A_d3 + mt / s.W_d3, Fres=Fres)
    def solve_prop(s, Fres, Lp, g=0.0, kp=40000.0, P=P_LOAD):
        """second (prop) support at distance Lp from the seat on the far side of the spring line: gap g, stiffness kp N/mm."""
        EI = E_S * math.pi * 8.0 ** 4 / 64
        def w(R):
            r = s.solve(Fres, P - R, P * s.a - R * Lp)
            wb = P * s.a ** 2 * (3 * Lp - s.a) / (6 * EI) - R * Lp ** 3 / (3 * EI)
            return r['u'] + r['ph'] * Lp + wb, r
        w0, r0 = w(0.0)
        if w0 <= g: r0['R'] = 0.0; return r0
        lo, hi = 0.0, P * s.a / Lp
        for _ in range(40):
            R = (lo + hi) / 2; ww, r = w(R)
            if kp * (ww - g) > R: lo = R
            else: hi = R
        ww, r = w((lo + hi) / 2); r['R'] = (lo + hi) / 2; return r
    def case(s, T, K, fZ, tool, P=P_LOAD, kf=2.2, prop=None):
        FV = T * (1 + tool) * 1e3 / (K * d); FZ = fZ / (s.dS + s.dP); Fres = FV - FZ
        r1 = s.solve(Fres, P) if prop is None else s.solve_prop(Fres, P=P, **prop); n0 = Fres / s.A_neck; t0 = Fres / A_d3
        ampN = (r1['sn'] - n0) / 2; meanN = (r1['sn'] + n0) / 2; ampT = (r1['st'] - t0) / 2
        allowN = 0.45 * RM * 0.9 * 0.95 / kf * max(0.0, 1 - meanN / RM)
        Mg = FV * (0.16 * P_ + 0.58 * 0.12 * d2); tau = Mg / (math.pi * s.dg2 ** 3 / 16)
        vm = math.sqrt((FV / s.A_neck) ** 2 + 3 * tau ** 2)
        return dict(FV=FV, FZ=FZ, Fres=Fres, r=r1, SDn=allowN / max(ampN, 1e-9), SDt=SIG_ASV / max(ampT, 1e-9), ampN=ampN, meanN=meanN, ampT=ampT,
                    vm=vm, p_seat=FV / (math.pi / 4 * (s.Do ** 2 - s.Di ** 2)), strip=strip(s.eng, s.Rm_tap), PhiK=s.dP / (s.dS + s.dP))

def strip(le, Rm):
    dmin, Emax = 5.794, 5.500
    return 0.6 * Rm * math.pi * le * dmin * (0.5 + 0.57735 * (dmin - Emax))

def corners(J, T, tool, fZmax, Klo=0.15, Khi=0.25, kf=2.2, prop=None):
    lo = J.case(T, Khi, fZmax, -tool, kf=kf, prop=prop); hi = J.case(T, Klo, 0.0, +tool, kf=kf, prop=prop); nom = J.case(T, 0.20, fZmax * 0.7, 0.0, kf=kf, prop=prop)
    return lo, hi, nom
