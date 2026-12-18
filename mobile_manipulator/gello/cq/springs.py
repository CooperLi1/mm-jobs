"""Gravity-balance springs for the leader's pitch joints J2 / J3 / J4 (pure python, no CAD; runs on this Mac).
Input: out/mass_props_<tag>.json (mass_props.py on the 2nd Mac: per-link mass + centre of mass at q = 0, world frame).
Planar model in x-z: J2, J3, J4 turn about -y (positive q lifts +x). J1 / J5 / J6 at 0 (J5 / J6 move the handle sideways only).
Holding torque the joint needs (N.m, + = lifts the distal side): tau_g(q) = g * sum m_i (x_i - x_Oj) over the links beyond j.

Each spring is an ideal ZERO-LENGTH spring (cord-routed so the spring force is k * |AB|; see SCOPE 18.8), end A on the parent
link at (a, alpha) from the joint, end B on the child at (b, beta). Its torque on the joint is k a b sin(q_rel + beta - alpha) -> one
amplitude and one phase per joint; the joint torques decouple (a spring between links j-1 and j only acts on joint j).
For J3 / J4 two anchor frames are compared:
  rel  - end A on the parent link itself (simple: post on the upper arm / forearm). Balances only q_rel, so the residual moves
         with the proximal joints.
  grd  - end A on a plate kept LEVEL by a 1:1 GT2 belt from a pulley fixed to the turret (parallelogram): torque ~ sin(absolute
         link angle), the textbook exact balance for one link.
Fit: least max |residual| over the teleop envelope (grid). Residual must be held by the J2-J4 brake shoes (or the operator)."""
import json, math, os, itertools, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TAG = sys.argv[1] if len(sys.argv) > 1 else 's10'
D = json.load(open(os.path.join(HERE, 'out', 'mass_props_%s.json' % TAG)))
G = 9.81e-3                                                  # N per g
L = {v['index']: (v['mass_g'], v['com']) for v in D['links'].values()}
O = {j: D['joints'][j]['O'] for j in ('J2', 'J3', 'J4')}
IDX = {'J2': 2, 'J3': 3, 'J4': 4}

def rot(p, o, q):                                            # rotate (x, z) of p about o by q deg about -y (positive lifts +x)
    c, s = math.cos(math.radians(q)), math.sin(math.radians(q))
    dx, dz = p[0] - o[0], p[2] - o[2]
    return [o[0] + dx * c - dz * s, p[1], o[2] + dx * s + dz * c]

def fk(p, i, q):                                             # point p of link i (q = 0 frame) -> world at q
    for j in ('J4', 'J3', 'J2'):
        if IDX[j] <= i:
            p = rot(p, O[j], q.get(j, 0.0))
    return p

def tau_g(q):
    """holding torque at J2 / J3 / J4 in N.m (+ = joint must push its distal side up)."""
    com = {i: fk(c, i, q) for i, (m, c) in L.items() if i >= 2}
    out = {}
    for j in ('J2', 'J3', 'J4'):
        o = fk(O[j], IDX[j] - 1, q)
        out[j] = sum(L[i][0] * G * (com[i][0] - o[0]) for i in com if i >= IDX[j]) / 1000.0
    return out

def absang(j, q):                                            # absolute pitch of the child link of joint j
    return sum(q.get(k, 0.0) for k in ('J2', 'J3', 'J4') if IDX[k] <= IDX[j])

# teleop envelope: inside the limits, J3 + J4 >= -190 (self-contact, SCOPE 18.6)
LIM = {j: D['joints'][j]['lim'] for j in ('J2', 'J3', 'J4')}
def frange(a, b, st): return [a + st * i for i in range(int((b - a) / st) + 1)]
ENV = [dict(J2=a, J3=b, J4=c) for a in frange(-8, 183, 7.5) for b in frange(-179.5, -8, 7.5) for c in frange(-98, 88, 8)
       if b + c >= -190]
WORK = [q for q in ENV if 0 <= q['J2'] <= 120 and -160 <= q['J3'] <= -20]   # where the operator actually works

def fit(samples):
    """samples: list of (angle deg, torque). Best A sin(angle + phi) by brute force over phi, least max residual."""
    best = None
    for phi in range(-180, 180, 1):
        s = [(math.sin(math.radians(x + phi)), t) for x, t in samples]
        num = sum(a * t for a, t in s); den = sum(a * a for a, t in s) or 1
        A0 = num / den
        for A in [A0 * f for f in (0.8, 0.85, 0.9, 0.95, 1.0, 1.05, 1.1)]:
            r = max(abs(t - A * a) for a, t in s)
            if best is None or r < best[0]:
                best = (r, A, phi)
    return best

if __name__ == '__main__':
    tg = {i: tau_g(q) for i, q in enumerate(ENV)}
    rep = {}
    for nm, S in (('envelope', ENV), ('work', WORK)):
        idx = [ENV.index(q) for q in S] if nm == 'work' else range(len(ENV))
        r = {}
        for j in ('J2', 'J3', 'J4'):
            peak = max(abs(tg[i][j]) for i in idx)
            res = dict(peak_Nm=round(peak, 2))
            for mode in (('rel', 'grd') if j != 'J2' else ('grd',)):
                ang = (lambda q: q[j]) if mode == 'rel' else (lambda q: absang(j, q))
                b = fit([(ang(ENV[i]), tg[i][j]) for i in idx])
                res[mode] = dict(kab_Nm=round(b[1], 2), phase_deg=b[2], max_residual_Nm=round(b[0], 2))
            r[j] = res
        rep[nm] = r
        print(nm, len(S), 'poses'); [print(' ', j, v) for j, v in r.items()]
    rep['mass_g'] = {k: v['mass_g'] for k, v in D['links'].items()}
    json.dump(rep, open(os.path.join(HERE, 'out', 'springs_%s.json' % TAG), 'w'), indent=1)
