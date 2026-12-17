"""2026-12-12 r14: two cable loops over the SAME joint solved together (Astra: J4a/J4b and J3/AB2 overlapped when solved alone).
Same model as rod3d.solve (inextensible rod, clamped ends, bending energy, penalty contact vs boxes / cylinders on either link) plus a
cable-to-cable penalty: node-to-node distance >= (d1 + d2) / 2 + 0.5, nodes every ~4.5 mm, checked densified after."""
import numpy as np
from scipy.optimize import minimize
from scipy.spatial import cKDTree
from rod3d import Rm, clr, KC, MAXIT
def solve2(C1, C2, ax, qs, obsA=(), obsB=(), N=44, verbose=False, init=None, planes=(None, None)):
    """Ci = (pa, ta, pb, tb, L, d); returns rows (q, minR1, minR2, clr1, clr2, mutual gap) and shapes {q: (x1, x2)}."""
    c, a = np.asarray(ax[0], float), np.asarray(ax[1], float); Cs = []
    for pa, ta, pb, tb, L, d in (C1, C2):
        pa, ta, pb, tb = [np.asarray(v, float) for v in (pa, ta, pb, tb)]; Cs.append((pa, ta / np.linalg.norm(ta), pb, tb / np.linalg.norm(tb), L, d, L / (N - 1)))
    dm = (Cs[0][5] + Cs[1][5]) / 2 + 0.5
    def fixes(q):
        R = Rm(a, q); out = []
        for pa, ta, pb, tb, L, d, h in Cs: P, T = R @ (pb - c) + c, R @ tb; out.append(np.array([pa, pa + h * ta, P - h * T, P]))
        return out, R
    def run(q, X0):
        F, R = fixes(q); n = N - 4
        def full(z): return [np.vstack([F[i][:2], z[i * n * 3:(i + 1) * n * 3].reshape(-1, 3), F[i][2:]]) for i in range(2)]
        def E(z, kc):
            xs = full(z); e = 0.; Gs = []
            for i, x in enumerate(xs):
                h, d = Cs[i][6], Cs[i][5]; G = np.zeros_like(x)
                b = x[:-2] - 2 * x[1:-1] + x[2:]; kb = 1.0 / h ** 3 * 400; e += .5 * kb * (b ** 2).sum(); G[:-2] += kb * b; G[1:-1] -= 2 * kb * b; G[2:] += kb * b
                s = x[1:] - x[:-1]; l = np.linalg.norm(s, axis=1); ks = 60.0; e += .5 * ks * ((l - h) ** 2).sum(); f = (ks * (l - h) / l)[:, None] * s; G[1:] += f; G[:-1] -= f
                for O, Rr in ((obsA, None), (obsB, R)):
                    if not O: continue
                    y = x if Rr is None else (x - c) @ Rr + c
                    dd, g = clr(y, O); pen = np.minimum(dd - d / 2 - .5, 0); pen[:2] = 0; pen[-2:] = 0; e += .5 * kc * (pen ** 2).sum(); gg = (kc * pen)[:, None] * g; G += gg if Rr is None else gg @ Rr.T
                if planes[i] is not None: e += .5 * 50 * ((x[:, 1] - planes[i]) ** 2).sum(); G[:, 1] += 50 * (x[:, 1] - planes[i])
                Gs.append(G)
            x1, x2 = xs; D = x1[:, None, :] - x2[None, :, :]; r = np.linalg.norm(D, axis=2); pen = np.minimum(r - dm, 0)
            pen[:2, :] = 0; pen[-2:, :] = 0; pen[:, :2] = 0; pen[:, -2:] = 0
            e += .5 * kc * (pen ** 2).sum(); W = (kc * pen / np.maximum(r, 1e-9))[:, :, None] * D; Gs[0] += W.sum(1); Gs[1] -= W.sum(0)
            return e, np.concatenate([Gs[0][2:-2].ravel(), Gs[1][2:-2].ravel()])
        z = np.concatenate([X0[0][2:-2].ravel(), X0[1][2:-2].ravel()])
        for kc in KC: z = minimize(E, z, args=(kc,), jac=True, method='L-BFGS-B', options=dict(maxiter=MAXIT, maxcor=30, ftol=1e-12, gtol=1e-5)).x
        xs = full(z); res = []
        for i, x in enumerate(xs):
            h, d = Cs[i][6], Cs[i][5]; s = x[1:] - x[:-1]; l = np.linalg.norm(s, axis=1); u = s / l[:, None]; th = np.arccos(np.clip((u[1:] * u[:-1]).sum(1), -1, 1)); rad = h / np.maximum(th, 1e-6)
            rad = 1 / np.convolve(1 / rad, np.ones(3) / 3, 'same'); cl = 1e9
            for O, Rr in ((obsA, None), (obsB, R)):
                if O: cl = min(cl, (clr(x if Rr is None else (x - c) @ Rr + c, O)[0][3:-3] - d / 2).min())
            res.append((round(float(rad[1:-1].min()), 1), round(float(cl), 1), round(float(l.sum() / Cs[i][4]), 3)))
        dn = lambda x: np.vstack([x[k] + (x[k + 1] - x[k]) * t for k in range(len(x) - 1) for t in np.linspace(0, 1, 6)[:-1, None]])
        mg = cKDTree(dn(xs[1][2:-2])).query(dn(xs[0][2:-2]))[0].min() - (Cs[0][5] + Cs[1][5]) / 2
        return xs, res, round(float(mg), 2)
    qs = sorted(qs); k0 = int(np.argmin(np.abs(np.array(qs)))); rows = []; shapes = {}
    t = np.linspace(0, 1, N)[:, None]; init = [pa * (1 - t) + pb * t + (4 * t * (1 - t)) * (ta - tb) * L * .15 for pa, ta, pb, tb, L, d, h in Cs]
    if init is not None:
        def rs(I):
            I = np.asarray(I, float); cum = np.r_[0, np.cumsum(np.linalg.norm(np.diff(I, axis=0), axis=1))]; tt = np.linspace(0, cum[-1], N); return np.stack([np.interp(tt, cum, I[:, i]) for i in range(3)], 1)
        init = [rs(I) for I in init]
    for seq in (range(k0, len(qs)), range(k0, -1, -1)):
        X = init
        for k in seq:
            if qs[k] in shapes and k == k0: X = shapes[qs[k]]; continue
            X, res, mg = run(qs[k], X); shapes[qs[k]] = X; rows.append((qs[k], res[0], res[1], mg))
            if verbose: print(rows[-1], flush=True)
    return sorted(rows), shapes
