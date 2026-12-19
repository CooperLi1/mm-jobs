"""Operator hand effort with no springs / J2 spring only (C) / J2 + J3 relative springs (B) over the teleop work envelope
(springs.py WORK grid, masses from out/mass_props_<tag>.json). Pure python.
The hand point (q = 0 frame): 22 behind the thumbstick axis, 100 below the tool line (SCOPE 18.1). The hand gives a planar
wrench (Fx, Fz, My). Each joint's unbalanced torque, tau_g - spring, must equal the wrench's torque about it, to within what the
J2-J4 brake shoes hold (SIG = 0.2 N.m). Effort is minimised with the moment weighted at a 100 mm lever. This avoids the singular
exact solve when J2 / J3 / J4 are nearly in line (stretched arm), which gave 70-300 N artefacts.
-> out/hand_force_<tag>.json"""
import math, json, os, sys
import springs as S
SIG, LEV, EPS = 0.2, 0.1, 0.02
H = [S.O['J4'][0] + 86.0 + 71.35 + 127.9 - 85.0 - 22.0, 0.0, S.O['J4'][2] - 100.0]
FITS = {'J2': (-2.68, -106), 'J3': (1.37, -177)}          # springs.py 'work' best fits (J2 turret-anchored, J3 relative)
def spring(j, q):
    A, ph = FITS[j]; return A * math.sin(math.radians((q['J2'] if j == 'J2' else q['J3']) + ph))
def solve3(M, b):
    d = lambda m: (m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1]) - m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0]) + m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0]))
    D = d(M); out = []
    for c in range(3):
        m = [list(r) for r in M]
        for r in range(3): m[r][c] = b[r]
        out.append(d(m) / D)
    return out
def effort(q, tau):
    h = S.fk(H, 6, q); A = []
    for j in ('J2', 'J3', 'J4'):
        o = S.fk(S.O[j], S.IDX[j] - 1, q); A.append([-(h[2] - o[2]) / 1000, (h[0] - o[0]) / 1000, 1.0])
    t = [tau[j] for j in ('J2', 'J3', 'J4')]
    W = [1.0, 1.0, 1 / LEV ** 2]                                    # effort weights: F in N, M at a 100 mm lever
    N = [[sum(A[r][a] * A[r][b] for r in range(3)) / SIG ** 2 + (EPS * W[a] if a == b else 0) for b in range(3)] for a in range(3)]
    rhs = [sum(A[r][a] * t[r] for r in range(3)) / SIG ** 2 for a in range(3)]
    w = solve3(N, rhs)
    res = max(abs(t[r] - sum(A[r][c] * w[c] for c in range(3))) for r in range(3))
    return math.hypot(w[0], w[1]), abs(w[2]), res
if __name__ == '__main__':
    out = {}
    for name, js in (('no_springs', ()), ('C_J2_spring', ('J2',)), ('B_J2_J3_springs', ('J2', 'J3'))):
        E = []
        for q in S.WORK:
            t = S.tau_g(q); t = {j: t[j] - (spring(j, q) if j in js else 0.0) for j in t}
            F, M, r = effort(q, t); E.append((F, M, r, q))
        E.sort(key=lambda e: e[0]); n = len(E)
        out[name] = dict(force_max_N=round(E[-1][0], 1), force_p90_N=round(E[int(0.9 * n)][0], 1), force_median_N=round(E[n // 2][0], 1),
                         moment_max_Nm=round(max(e[1] for e in E), 2), residual_max_Nm=round(max(e[2] for e in E), 2), worst_q=E[-1][3])
        print(name, out[name])
    json.dump(out, open(os.path.join(S.HERE, 'out', 'hand_force_%s.json' % S.TAG), 'w'), indent=1)
