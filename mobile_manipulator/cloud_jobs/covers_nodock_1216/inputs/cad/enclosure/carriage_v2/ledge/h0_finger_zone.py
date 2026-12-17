"""2026-12-06 (main / electrical request, run here because electrical's local swap is full): h0_r19.py's above-TI tube clearance check
(module STEPs, frame A -> robot x = 299 + xA, y = 238 + yA, same step_pts sampling as h0_r19.py) for the H0 lead on the lead-plate r2b riser.
Path = electrical h0_leadplate.py run() best 2-corner polyline from the riser (253, 47) to the AT06 plug rear (259, 76.6, 39.5), rounded with exact arcs.
Validation: the h0_r19 baseline path (waypoints + R 19.3 from h0_r19.json) with h0_r19's diameters must reproduce its logged AT_finger_zone 17.28.
    python ledge/h0_finger_zone.py  -> ledge/out/h0_finger_zone.json"""
import os, sys, json, math, io, contextlib
import numpy as np, cadquery as cq
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
ARM = os.path.join(ROOT, 'cad', 'arm_b'); CALC = os.path.join(ROOT, 'electrical', 'carriage', 'calc')
PLUG_REAR = np.array([259.0, 76.6, 39.5]); Z_TI1 = 20.5
src = open(os.path.join(CALC, 'h0_leadplate.py')).read(); src = src[:src.index("run(252.5,50.0,'baseline")]
ns = {}; exec(src, ns); run = ns['run']

def rounded(W, R, step=0.25):
    W = [np.array(w, float) for w in W]; out = [W[0]]
    for i in range(1, len(W) - 1):
        a = W[i] - W[i - 1]; b = W[i + 1] - W[i]; a /= np.linalg.norm(a); b /= np.linalg.norm(b)
        th = math.acos(max(-1.0, min(1.0, float(a @ b))))
        if th < 1e-6: out.append(W[i]); continue
        t = R * math.tan(th / 2); p0 = W[i] - a * t; p1 = W[i] + b * t
        bis = (b - a) / np.linalg.norm(b - a); c = W[i] + bis * (R / math.cos(th / 2))
        v0 = p0 - c; v1 = p1 - c; n = max(4, int(R * th / step))
        for s in np.linspace(0, 1, n):   # slerp on the arc
            out.append(c + (math.sin((1 - s) * th) * v0 + math.sin(s * th) * v1) / math.sin(th))
    out.append(W[-1]); return np.array(out)

def dense(rp, st=0.5):
    o = []
    for a, b in zip(rp[:-1], rp[1:]):
        n = max(2, int(np.linalg.norm(b - a) / st)); o.append(a + (b - a) * np.linspace(0, 1, n)[:, None])
    return np.vstack(o)

def step_pts(f):   # copied from h0_r19.py
    s = cq.importers.importStep(f).val(); P = []
    for sol in s.Solids():
        v, t = sol.tessellate(0.3, 0.3); V = np.array([p.toTuple() for p in v])
        if not t: continue
        T = np.array(t); a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
        A = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1); n = int(A.sum() / 0.5 ** 2) + 1
        rng = np.random.default_rng(0); i = rng.choice(len(T), n, p=A / A.sum()); u, w = rng.random(n), rng.random(n); f_ = u + w > 1; u[f_], w[f_] = 1 - u[f_], 1 - w[f_]
        P.append(np.vstack([V, a[i] + u[:, None] * (b[i] - a[i]) + w[:, None] * (c[i] - a[i])]))
    P = np.vstack(P); return np.c_[299.0 + P[:, 0], 238.0 + P[:, 1], P[:, 2]]

PARTS = ('AT06_plug', 'AT04_receptacle', 'CB1', 'MD', 'JBP', 'F_AT_M4x16', 'ABR', 'AT_finger_zone', 'F_CB1_M6x16', 'F_ear_M8x25')
MP = {k: step_pts(os.path.join(ARM, 'out', 'module_%s.step' % k)) for k in PARTS if os.path.exists(os.path.join(ARM, 'out', 'module_%s.step' % k))}
TR = {k: cKDTree(P[P[:, 1] >= PLUG_REAR[1] - 0.2] if k == 'AT06_plug' else P) for k, P in MP.items()}

def clear(W, R, dfun):
    rp = rounded(W, R); CL = dense(rp); CL = CL[CL[:, 2] >= Z_TI1]; D = dfun(CL); inner = np.linalg.norm(CL - PLUG_REAR, axis=1) > 3.0
    out = {}
    for k, t in TR.items():
        m = inner if k == 'AT06_plug' else np.ones(len(CL), bool); d, _ = t.query(CL[m]); out[k] = round(float((d - D[m] / 2).min()), 2)
    st = float(PLUG_REAR[1] - rp[-2][1]); return out, round(st, 2), rp

res = {}
bw = [[252.5, 50.0, 0.0], [252.5, 50.0, 29.0], [259.0, 62.5, 39.5], [259.0, 76.6, 39.5]]
c0, st0, _ = clear(bw, 19.3, lambda P: np.where(P[:, 2] <= 35.0, 9.44, 7.05))
res['validation_h0_r19_baseline'] = dict(waypoints=bw, R=19.3, D='9.44 to z 35, 7.05 above (h0_r19)', clearance=c0, logged_AT_finger_zone=17.28, straight=st0)
with contextlib.redirect_stdout(io.StringIO()): best = run(253.0, 47.0, 'r2b')
R, kz, yk, st, th = best
W = [[253.0, 47.0, 0.0], [253.0, 47.0, float(kz)], [259.0, float(yk), 39.5], list(PLUG_REAR)]
for lbl, D in (('H0 sleeved C12 max 7.95 whole path (conservative, U0 gone)', 7.95), ('H0 unsleeved C12 max 7.05 (h0_r19 above-split value)', 7.05)):
    c, s_, rp = clear(W, float(R), lambda P, D=D: np.full(len(P), D))
    res[lbl] = dict(clearance=c, straight_behind_plug=s_)
res['path_r2b'] = dict(riser=[253.0, 47.0], R=round(float(R), 2), K1_z=float(kz), K2_y=float(yk), corner_angles=th, waypoints=W, straight_h0_leadplate=round(float(st), 2))
json.dump(res, open(os.path.join(HERE, 'out', 'h0_finger_zone.json'), 'w'), indent=1)
print(json.dumps(res, indent=1)); print('H0 FINGER DONE')
