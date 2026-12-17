"""FEA of the all-Damiao turret parts (YK, JB, J2B, J2S) with fea_b.run (bolted spiders, linearised read-out).
Loads: loads_b point-mass chain, wrench at J2 (what the arm applies to the turret), arm frame -> frame A:
  level:    A = arm (x fwd, y = w, z up);   overhead: arm x -> A z, arm z -> A -x (arm straight up).
Cases: S4, CR' (J2 in-plane moment capped at FW J2 + spring), G1o/G1l/G2o/E1o/E1l with the lateral force + and - (outboard / inboard),
PK2+- (J2 80 + 8.5 spring, x1.5), PKA2+- (120 + 8.5, x1.0), PK1 (J1 40 firmware, x1.5), PKA1 (J1 97 absolute, x1.0), each J1 case with the
level 2 kg gravity wrench. Per part:
  YK : master J2; tie = J10010L rear-face M4 spiders (inboard cheek); J2B feet spiders pinned (translation) to the master; fixed = the
       base underside on the d38 spacer YSP (clamped) + the 6 x M4 PCD 25 head spiders (the 6248P output is the d38 centre boss).
  JB : master = J1 output centre; tie = 6248P shoulder contact annulus (r 31..38, plate underside) + 8 M4 head spiders; fixed = 4 x M6 to the JBP (rev M; was 4 x M8 to the bar).
       Load = J2 wrench moved to the J1 output + the turret weight (x gravity factor) + the J1 yaw torque (PK cases).
  J2B: master = 61808 centre (w 32.21); tie = J2S contact disc + 3 M4 head spiders; fixed = 4 foot PEM spiders. Load (CONSERVATIVE) =
       the whole J2 moment about x and z as a couple between the J10010L output bearing (w -43, no moment capacity) and the 61808
       (span 76), + the whole lateral force, + the 8.5 N.m balancer torque.
  J2S: master = 61808 centre; tie = the bearing seat (OD, w 28.71..35.71); fixed = the face on J2B. Same load as J2B. 6061 (margin vs 193
       reported; 6061-T6 yield 276).
usage: fea_turret.py loads | YK | JB | J2B | J2S"""
import sys, os, math, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pb, loads_b as LB
g = 9.81
ZJ2 = pb.SHOULDER_DZ
J2 = np.array([0.0, 0.0, ZJ2]); O1 = np.array([0.0, 0.0, pb.J1_OUT_Z])
W_B, W_A = 32.21, -43.0                           # 61808 centre (w) / J10010L output bearing (assumed) for the J2B couple
SPRING = pb.SPRING_J2 * 1e3
def _arm_wrench(pose, pl, gf, lat_x, lat_f):
    pts = LB.points(0.0) + [(pl, LB.GRIP_X)]
    gv = np.array([0, 0, -g * gf]) if pose == 'level' else np.array([-g * gf, 0, 0])
    F = np.zeros(3); M = np.zeros(3)
    zo = lambda x: pb.RISE if x > pb.L1 + 1e-6 else 0.0   # REVIEW minor 8: forearm dogleg offset (torsion from lateral loads, overhead pitch)
    for m, x in pts:
        f = m * gv; F += f; M += np.cross([x, 0, zo(x)], f)
    if lat_f:
        f = np.array([0, lat_f, 0]); F += f; M += np.cross([lat_x, 0, zo(lat_x)], f)
    return F, M                                # N, N.mm (NB loads_b.wrench returns M x 1000 too large: x in mm AND * 1000)
def to_A(v, pose):
    v = np.asarray(v, float)
    return v.copy() if pose == 'level' else np.array([-v[2], v[1], v[0]])
def j2_cases():
    C = {}
    def add(n, pose, pl, gf, lat_x, lat_f, need, my=None, mz=0.0):
        F, M = _arm_wrench(pose, pl, gf, lat_x, lat_f)
        if my is not None: M[1] = my
        M[2] += mz
        C[n] = (to_A(F, pose), to_A(M, pose), need, pose, gf)
    add('S4', 'level', 4.0, 1.0, 0, 0, 2.0)
    F, M = _arm_wrench('level', 2.0, 3.0, 0, 0); cap = (pb.FW_LIMIT['J2'] + pb.SPRING_J2) * 1e3
    add("CR'", 'level', 2.0, 3.0, 0, 0, 1.2, my=math.copysign(min(abs(M[1]), cap), M[1]))
    for sg, sfx in ((1, '+'), (-1, '-')):
        add('G1o' + sfx, 'overhead', 2.0, 1.0, LB.GRIP_X, sg * 100.0, 1.5)
        add('G1l' + sfx, 'level', 2.0, 1.0, LB.GRIP_X, sg * 100.0, 1.5)
        add('G2o' + sfx, 'overhead', 2.0, 1.0, LB.GRIP_X, sg * 200.0, 1.0)
        add('E1o' + sfx, 'overhead', 2.0, 1.0, pb.L1, sg * 100.0, 1.5)
        add('E1l' + sfx, 'level', 2.0, 1.0, pb.L1, sg * 100.0, 1.5)
        add('PK2' + sfx, 'level', 2.0, 1.0, 0, 0, 1.5, my=sg * (pb.FW_LIMIT['J2'] + pb.SPRING_J2) * 1e3)
        add('PKA2' + sfx, 'level', 2.0, 1.0, 0, 0, 1.0, my=sg * (pb.DM['DMJ10010L']['peak'] + pb.SPRING_J2) * 1e3)
    add('PK1', 'level', 2.0, 1.0, 0, 0, 1.5, mz=pb.FW_LIMIT['J1'] * 1e3)
    add('PKA1', 'level', 2.0, 1.0, 0, 0, 1.0, mz=pb.DM['DM6248P']['peak'] * 1e3)
    return C
def turret_masses():
    try: m = json.load(open(os.path.join(HERE, 'out', 'turret.json')))
    except Exception: m = {}
    yk = m.get('YK', {}).get('mass_g', 570.0) / 1e3; jb_ = 0.0
    j2bs = (m.get('J2B', {}).get('mass_g', 60.0) + m.get('J2S', {}).get('mass_g', 41.0)) / 1e3
    return [(yk, (0.0, 0.0, 115.0)), (pb.DM['DMJ10010L']['mass'], (0.0, pb.J2_OUT_W - 18.85, ZJ2)), (j2bs, (0.0, 55.0, ZJ2)), (0.06, (0.0, 0.0, 110.0))]
def at_point(F, M, frm, to):
    return F, M + np.cross(np.asarray(frm) - np.asarray(to), F)
def yk_case(F, M, gf):
    """J2 wrench + the J10010L weight (carried by the inboard cheek) at the master J2."""
    W = np.array([0, 0, -g * gf * pb.DM['DMJ10010L']['mass']]); r = np.array([0, pb.J2_OUT_W - 18.85, ZJ2])
    return F + W, M + np.cross(r - J2, W)
def jb_case(F, M, gf):
    F1, M1 = at_point(F, M, J2, O1)              # N, N.mm about the J1 output centre
    for m, c in turret_masses():
        W = np.array([0, 0, -g * gf * m]); F1 = F1 + W; M1 = M1 + np.cross(np.asarray(c) - O1, W)
    return F1, M1
def stub_case(F, M):
    L = W_B - W_A
    fz = (M[0] - W_A * F[2]) / L; fx = -(M[2] + W_A * F[0]) / L
    return np.array([fx, F[1], fz]), np.array([0.0, SPRING, 0.0])
def table():
    rows = {}
    for n, (F, M, need, pose, gf) in j2_cases().items():
        Fo, Mo = jb_case(F, M, gf); Fs, _ = stub_case(F, M)
        rows[n] = dict(need=need, pose=pose, F_J2_N=F.round(1).tolist(), M_J2_Nm=(M / 1e3).round(1).tolist(),
                       J1_out_F_N=Fo.round(1).tolist(), J1_out_M_Nm=(Mo / 1e3).round(1).tolist(),
                       J1_tilt_Nm=round(float(math.hypot(Mo[0], Mo[1]) / 1e3), 1), J1_axial_N=round(float(Fo[2]), 1),
                       J1_yaw_Nm=round(float(Mo[2] / 1e3), 1), J1_tilt_x_need_Nm=round(float(math.hypot(Mo[0], Mo[1]) / 1e3 * need), 1),
                       stub_F_N=Fs.round(1).tolist())
    return rows
if __name__ == '__main__':
    part = sys.argv[1]
    if part == 'loads':
        t = table(); os.makedirs(os.path.join(HERE, 'out', 'fea'), exist_ok=True)
        json.dump(t, open(os.path.join(HERE, 'out', 'fea', 'turret_loads.json'), 'w'), indent=1)
        print(f'{"case":6s} need  F_J2 (A, N)              M_J2 (A, N.m)         | J1 tilt  x need  axial  yaw | stub F (N)')
        for n, r in t.items():
            print(f'{n:6s} {r["need"]:.1f}  {str(r["F_J2_N"]):24s} {str(r["M_J2_Nm"]):22s}| {r["J1_tilt_Nm"]:6.1f} {r["J1_tilt_x_need_Nm"]:6.1f} '
                  f'{r["J1_axial_N"]:7.1f} {r["J1_yaw_Nm"]:5.1f} | {r["stub_F_N"]}')
        sys.exit()
    import fea_b, turret as TU
    sys.path.insert(0, fea_b.FEA); import fea_core as fc
    _orig = fc.Model.patch
    def _patch(self, c, a, R, tol, rin=0.0, cosmin=0.9):                       # callable c = facet selector fn(bc, bn) -> mask
        if callable(c): return self.facets_where(c)
        return _orig(self, c, a, R, tol, rin, cosmin)
    fc.Model.patch = _patch
    _otie = fc.Model.tie
    def _tie(self, facets_list, c, *a, **k): return _otie(self, facets_list, (0.0, 0.0, 0.0) if callable(c) else c, *a, **k)
    fc.Model.tie = _tie
    C = j2_cases(); step = os.path.join(HERE, 'out', f'turret_{part}.step')
    if part == 'YK':
        t = TU.T7; z0 = TU.YK_Z0; CW = TU.CW
        tie = [((x, -CW - t / 2, ZJ2 + z), (0, 1, 0), 4.5, t / 2 + 0.2, 2.15) for x, z in TU.J10_ST]
        pin = [((x, CW + t / 2, z), (0, 1, 0), 4.5, t / 2 + 0.2, 2.1) for x, z in TU.J2B_HOLES]
        fixed = [((0, 0, z0), (0, 0, 1), 19.0, 0.3)] + [((x, y, z0 + t), (0, 0, 1), 4.5, 0.3, 2.15) for x, y in TU.J1_OUT]   # YSP contact (clamped by 6 x M4 12.9) + heads
        cases = {'_master': tuple(J2)}
        for n, (F, M, need, pose, gf) in C.items():
            F2, M2 = yk_case(F, M, gf); cases[n] = (F2, M2, need)
        fea_b.run('YK', step, t, fixed, tie, cases, pin=[(pin, (0, 1, 2))], h=float(os.environ.get('H', 2.5)))
    elif part in ('YKSTF', 'YKSTR'):
        # 2026-11-30 J2 hard-stop case (FROZEN HARD-STOP SIZING; hand calc 1.06). Front: box web on JS2F at q2 -11.3, 3.34 kN, lever 53.9;
        # rear: lid on JS2R at q2 +186.2, 3.67 kN, lever 49.1 (1.5 x 120 N.m peak = 180 N.m). Force normal to the struck skin; its
        # direction and contact x follow from the lever (front d = (-sin 11.3, 0, -cos 11.3) at x 44.86; rear d = (+sin 6.2, 0, -cos 6.2)
        # at x -44.4). The riser (CNC 6061 block) is taken rigid: group 1 = its footprint on the YK base top + the 4 M4 head spiders under
        # the base. Group 2 = the J10010L rear-face spiders on the inboard cheek carry the stator reaction (-M_y of the stop force about J2:
        # the motor drives the box into the stop). Fixed as in YK. A first riser-only run (no stator reaction, unphysical: the YSP ring
        # then takes the whole 180 N.m) gave 0.68 / 0.98: out/fea_YKSTF_riser_only.log.
        t = TU.T7; z0 = TU.YK_Z0; k = part[-1]; CW = TU.CW
        xb, xt, xo, zt = TU.JS2[k]; x0, x1 = sorted((xb, xo)); y0, y1 = TU.JS2_Y; zt_b = z0 + t
        def foot(bc, bn, x0=x0, x1=x1):
            return (np.abs(bc[2] - zt_b) < 0.2) & (bn[2] > 0.9) & (bc[0] > x0) & (bc[0] < x1) & (bc[1] > y0) & (bc[1] < y1)
        tie = [(foot, None, None, None)] + [((x, y, z0), (0, 0, 1), 4.5, 0.3, 2.3) for x, y in TU.JS2_HOLES if x0 < x < x1]
        tie2 = [((x, -CW - t / 2, ZJ2 + z), (0, 1, 0), 4.5, t / 2 + 0.2, 2.15) for x, z in TU.J10_ST]
        fixed = [((0, 0, z0), (0, 0, 1), 19.0, 0.3)] + [((x, y, z0 + t), (0, 0, 1), 4.5, 0.3, 2.15) for x, y in TU.J1_OUT]
        Fm, tilt, xc = (3340.0, 11.3, 44.86) if k == 'F' else (3670.0, 6.2, -44.4)
        sx = -1.0 if k == 'F' else 1.0
        F = np.array([sx * Fm * math.sin(math.radians(tilt)), 0.0, -Fm * math.cos(math.radians(tilt))])
        pc = np.array([xc, (y0 + y1) / 2, zt]); rel = pc - J2
        My = rel[2] * F[0] - rel[0] * F[2]                       # N.mm about +y through J2
        print(f'  stop force {F.round(0)} at {pc.round(2)}: M_y about J2 {My / 1e3:.1f} N.m (lever {abs(My) / Fm:.1f})', flush=True)
        cases = {'_master': tuple(pc), '_master2': (0.0, -CW - t / 2, ZJ2)}
        cases[f'ST{k}'] = (F, np.zeros(3), 1.0, np.zeros(3), np.array([0.0, -My, 0.0]))
        cases[f'ST{k}_riser_only'] = (F, np.zeros(3), 1.0, np.zeros(3), np.zeros(3))
        fea_b.run(part, os.path.join(HERE, 'out', 'turret_YK.step'), t, fixed, tie, cases, h=float(os.environ.get('H', 2.5)), tie2=tie2)
    elif part == 'JB':
        t = pb.T125; zb = pb.JB_P - t
        tie = [((0, 0, zb), (0, 0, 1), 38.0, 0.3, 31.0)] + [((x, y, pb.JB_P), (0, 0, 1), 4.5, 0.3, 2.15) for x, y in TU.J1_ST]
        fixed = [((x, y, TU.JB_FOOT_Z0 + t / 2), (0, 0, 1), 8.0, t / 2 + 0.2, 3.3) for x, y in TU.JB_M6]   # rev M 2026-12-02: 4 x M6 (ISO 7380 head + JBP seat) on the raised feet
        cases = {'_master': tuple(O1)}
        for n, (F, M, need, pose, gf) in C.items():
            F1, M1 = jb_case(F, M, gf); cases[n] = (F1, M1, need)
        fea_b.run('JB', step, t, fixed, tie, cases, h=float(os.environ.get('H', 2.0)))
    elif part in ('J2B', 'J2S'):
        cases = {'_master': (0.0, W_B, ZJ2)}
        for n, (F, M, need, pose, gf) in C.items():
            Fs, Ms = stub_case(F, M); cases[n] = (Fs, Ms, need)
        yf0 = TU.J2B_FACE_W
        if part == 'J2B':
            t = pb.T125; yf1 = yf0 + t
            tie = [((0, yf0, ZJ2), (0, 1, 0), 19.8, 0.3)]
            tie += [((13 * math.cos(math.radians(90 + 120 * k)), yf1, ZJ2 + 13 * math.sin(math.radians(90 + 120 * k))), (0, 1, 0), 4.0, 0.3, 2.1) for k in range(3)]
            fixed = [((x, TU.CW - t / 2, z), (0, 1, 0), 5.5, t / 2 + 0.2, 2.7) for x, z in TU.J2B_HOLES]
            fea_b.run('J2B', step, t, fixed, tie, cases, h=float(os.environ.get('H', 1.6)))
        else:
            def seat(bc, bn):
                r = np.hypot(bc[0], bc[2] - ZJ2); radial = np.abs(bn[0] * bc[0] + bn[2] * (bc[2] - ZJ2)) / np.maximum(r, 1e-9)
                return (np.abs(r - 20.0) < 0.3) & (bc[1] > 28.9) & (bc[1] < 35.6) & (radial > 0.9)
            tie = [(seat, None, None, None)]
            fixed = [((0, yf0, ZJ2), (0, 1, 0), 19.6, 0.3, 0.0)]
            fea_b.run('J2S', step, 6.0, fixed, tie, cases, h=float(os.environ.get('H', 1.5)), mat='6061-T6')
