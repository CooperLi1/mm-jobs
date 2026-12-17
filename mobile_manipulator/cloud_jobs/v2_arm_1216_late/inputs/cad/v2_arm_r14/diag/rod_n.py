"""2026-12-13 A11 over-top: rod_pair.solve2 generalised to n cables over the same joint (all pairs get the cable-to-cable penalty).
Same model as rod_pair (rod3d energy, clamped ends, penalty contact vs boxes / cylinders on either link). Lives in v2_arm_r14/diag so the
shared rod3d / rod_pair stay untouched. Run scripts from cad/v2_arm_r5/diag with this folder on sys.path."""
import numpy as np
from scipy.optimize import minimize
from scipy.spatial import cKDTree
from rod3d import Rm, clr, KC, MAXIT
def solven(Cl, ax, qs, obsA=(), obsB=(), N=44, init=None, freeb=()):
    """freeb: indices of cables whose link-B end is a loose tie (end point fixed, tangent free: the node next to it is free)."""
    """Cl = [(pa, ta, pb, tb, L, d), ...]; returns rows (q, [(minR, clr, stretch)...], min mutual gap) and shapes {q: [x...]}."""
    c, a = np.asarray(ax[0], float), np.asarray(ax[1], float); Cs = []; m = len(Cl); n = N - 4
    for pa, ta, pb, tb, L, d in Cl:
        pa, ta, pb, tb = [np.asarray(v, float) for v in (pa, ta, pb, tb)]; Cs.append((pa, ta / np.linalg.norm(ta), pb, tb / np.linalg.norm(tb), L, d, L / (N - 1)))
    def fixes(q):
        R = Rm(a, q); out = []
        for pa, ta, pb, tb, L, d, h in Cs: P, T = R @ (pb - c) + c, R @ tb; out.append(np.array([pa, pa + h * ta, P - h * T, P]))
        return out, R
    def run(q, X0):
        F, R = fixes(q)
        nf = [n + (1 if i in freeb else 0) for i in range(m)]; off = np.r_[0, np.cumsum(nf)] * 3
        def full(z): return [np.vstack([F[i][:2], z[off[i]:off[i + 1]].reshape(-1, 3), F[i][3 if i in freeb else 2:]]) for i in range(m)]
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
                Gs.append(G)
            for i in range(m):
                for j in range(i + 1, m):
                    dm = (Cs[i][5] + Cs[j][5]) / 2 + 0.5; D = xs[i][:, None, :] - xs[j][None, :, :]; r = np.linalg.norm(D, axis=2); pen = np.minimum(r - dm, 0)
                    pen[:2, :] = 0; pen[-2:, :] = 0; pen[:, :2] = 0; pen[:, -2:] = 0
                    e += .5 * kc * (pen ** 2).sum(); W = (kc * pen / np.maximum(r, 1e-9))[:, :, None] * D; Gs[i] += W.sum(1); Gs[j] -= W.sum(0)
            return e, np.concatenate([G[2:(-1 if i in freeb else -2)].ravel() for i, G in enumerate(Gs)])
        z = np.concatenate([X[2:(-1 if i in freeb else -2)].ravel() for i, X in enumerate(X0)])
        for kc in KC: z = minimize(E, z, args=(kc,), jac=True, method='L-BFGS-B', options=dict(maxiter=MAXIT, maxcor=30, ftol=1e-12, gtol=1e-5)).x
        xs = full(z); res = []
        for i, x in enumerate(xs):
            h, d = Cs[i][6], Cs[i][5]; s = x[1:] - x[:-1]; l = np.linalg.norm(s, axis=1); u = s / l[:, None]; th = np.arccos(np.clip((u[1:] * u[:-1]).sum(1), -1, 1)); rad = h / np.maximum(th, 1e-6)
            rad = 1 / np.convolve(1 / rad, np.ones(3) / 3, 'same'); cl = 1e9
            for O, Rr in ((obsA, None), (obsB, R)):
                if O: cl = min(cl, (clr(x if Rr is None else (x - c) @ Rr + c, O)[0][3:-3] - d / 2).min())
            res.append((round(float(rad[1:-1].min()), 1), round(float(cl), 1), round(float(l.sum() / Cs[i][4]), 3)))
        dn = lambda x: np.vstack([x[k] + (x[k + 1] - x[k]) * t for k in range(len(x) - 1) for t in np.linspace(0, 1, 6)[:-1, None]])
        mg = min(cKDTree(dn(xs[j][2:-2])).query(dn(xs[i][2:-2]))[0].min() - (Cs[i][5] + Cs[j][5]) / 2 for i in range(m) for j in range(i + 1, m))
        return xs, res, round(float(mg), 2)
    qs = sorted(qs); k0 = int(np.argmin(np.abs(np.array(qs)))); rows = []; shapes = {}
    def rs(I):
        I = np.asarray(I, float); cum = np.r_[0, np.cumsum(np.linalg.norm(np.diff(I, axis=0), axis=1))]; tt = np.linspace(0, cum[-1], N); return np.stack([np.interp(tt, cum, I[:, i]) for i in range(3)], 1)
    init = [rs(I) for I in init]
    for seq in (range(k0, len(qs)), range(k0, -1, -1)):
        X = init
        for k in seq:
            if qs[k] in shapes and k == k0: X = shapes[qs[k]]; continue
            X, res, mg = run(qs[k], X); shapes[qs[k]] = X; rows.append((qs[k], res, mg)); print(rows[-1], flush=True)
    return sorted(rows, key=lambda r: r[0]), shapes
