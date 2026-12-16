"""J1 / wrist USB leads vs the carriage covers (Codex V07 12-13). Lead paths are read from electrical's scripts: lead_check_se2.py (L1..L3, R1..R3 to the J1 entry)
and window_check_aa2_usb.py case NEW, tail 27 (USB, AA2). Each lead is sampled at its full diameter near the skirt (|y| > 120) against every carriage part and both curtains.
A lead may touch only a curtain, and only where one of carriage.SLITS lies within its radius at the |y| 137..140.5 crossing. Anything else counts as touching a cover.
Run: $CQ_PY leads.py > out/leads.log   (last line: 'leads touching a cover: N')"""
import os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); E = os.path.abspath(os.path.join(H, '..', '..', '..', 'electrical', 'carriage'))
os.chdir(E); sys.path.insert(0, E)
import window_check_aa2_usb as W, splitter_bracket_b as S, lead_check_se2 as N
I, _ = W.items('NEW', 27); _, m = S.geometry(4); J = N.w(m)
leads = {**{k: v for k, v in I.items() if k.startswith(('USB', 'AA2'))}, **{k: v for k, v in J.items() if k[:2] in ('L1', 'L2', 'L3', 'R1', 'R2', 'R3')}}
os.chdir(H); sys.path.insert(0, H); import carriage as K
P = {k: v['s'] for k, v in K.parts().items()}; P['curtain_R'] = K.lead_curtain(-1)
CURT = ('curtain', 'curtain_R')
def dense(p, h=0.5):
    o = []
    for a, b in zip(p[:-1], p[1:]): n = max(1, int(np.linalg.norm(b - a) / h)); o.append(a + (b - a) * np.arange(n)[:, None] / n)
    return np.vstack(o + [p[-1:]])
bad = 0
for k, (_, p, r) in sorted(leads.items()):
    c = dense(np.asarray(p, float)); c = c[np.abs(c[:, 1]) > 120]
    if not len(c): print(f'{k:14s} not near the skirt: OK'); continue
    t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
    u = np.cross(t, [0, 0, 1]); u[np.linalg.norm(u, axis=1) < .1] = [1, 0, 0]; u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(t, u)
    Q = np.vstack([c + rr * (np.cos(a) * u + np.sin(a) * v) for rr in (0.0, r * 0.5, r) for a in np.radians(np.arange(0, 360, 20))])
    hits = {}
    for n, s in P.items():
        h = s.inside(Q.copy())
        if h.any(): hits[n] = (int(h.sum()), np.round(Q[h].min(0), 1).tolist(), np.round(Q[h].max(0), 1).tolist())
    band = c[(np.abs(c[:, 1]) >= 137) & (np.abs(c[:, 1]) <= 140.5)]
    x0, x1 = (band[:, 0].min(), band[:, 0].max()) if len(band) else (None, None)
    slit = len(band) and any(x0 - r <= sx <= x1 + r and x0 - 1.0 <= sx <= x1 + 1.0 for sx in K.SLITS)
    wrong = {n: h for n, h in hits.items() if n not in CURT or not slit}
    bad += bool(wrong)
    where = f'x {x0:.1f}-{x1:.1f} z {band[:, 2].mean():.1f}' if len(band) else 'no crossing'
    print(f'{k:14s} d {2 * r:.1f} at |y| 137..140.5: {where}; ' + (f'TOUCHES {wrong}' if wrong else ('own slit only' if hits else 'clear')))
print('leads touching a cover:', bad)
