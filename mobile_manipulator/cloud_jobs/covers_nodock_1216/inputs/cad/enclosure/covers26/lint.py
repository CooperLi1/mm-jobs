"""Checks the parametric definitions before they reach CadQuery: every polygon simple (no self crossing, no double points), every corner arc fits its edges, no reversed profile. No CadQuery."""
import importlib, numpy as np
from prims import *
def kids(n):
    if isinstance(n, Op): return [n.a, n.b]
    return [n.a] if isinstance(n, Mir) else []
def cross(a, b, c, d):
    f = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return f(a, b, c) * f(a, b, d) < -1e-9 and f(c, d, a) * f(c, d, b) < -1e-9
def lint(n):
    E = []
    if isinstance(n, Prism):
        p = np.array(n.p); k = len(p); L = np.linalg.norm(np.roll(p, -1, 0) - p, axis=1)
        if (L < 1e-6).any(): E.append('double point')
        if n.a[1] - n.a[0] < 1e-6: E.append('zero length')
        if any(cross(p[i], p[(i + 1) % k], p[j], p[(j + 1) % k]) for i in range(k) for j in range(i + 2, k) if (j + 1) % k != i): E.append('crosses itself')
        if min(n.r) < 0: E.append('negative radius')
        C = n.corners(); tan = [0 if c[1] is None else float(np.linalg.norm(c[0] - p[i])) for i, c in enumerate(C)]
        for i in range(k):
            if tan[i] + tan[(i + 1) % k] > L[i] + 1e-6: E.append(f'arcs do not fit edge {i}: {tan[i]:.2f} + {tan[(i + 1) % k]:.2f} > {L[i]:.2f}')
        if E: E = [f'{e}  ax {n.ax} pts {[(round(a, 2), round(b, 2)) for a, b in n.p][:6]} r {n.r[:6]}' for e in E]
    if isinstance(n, Oct):
        z = [f[1] for f in n.f]
        if any(b - a <= 1e-6 for a, b in zip(z, z[1:])): E.append(f'profile z not rising {n.f}')
    return E
if __name__ == '__main__':
    bad = 0
    for m in ('base', 'column', 'carriage'):
        for k, v in importlib.import_module(m).parts().items():
            st, c = [v['s']] + ([v['extra']] if 'extra' in v else []), 0; seen = set()
            while st:
                n = st.pop(); c += 1; st += kids(n)
                for e in lint(n):
                    if e not in seen: seen.add(e); bad += 1; print(f'{k}: {e}')
            print(f'{k}: {c} nodes')
    print('problems:', bad); raise SystemExit(bad > 0)
