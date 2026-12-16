"""Second stress read-out (2026-12-11): at each hot spot the linearisation line always runs through the PLATE THICKNESS.
fea_b picks the nearest facet normal, so at a notch edge it sometimes runs in the plane of the sheet (0.83 vs 1.15 on mirrored corners). Axis-aligned plates only.
Prints one 'TT' line per load case, in case order; env NEEDS not used: compare with the needs of the line below it."""
import os, numpy as np, fea_core as fc
from scipy.spatial import cKDTree
T_ = float(os.environ.get('TTT', 6.35)); EX = max(3.0, T_); _st = fc.Model.stress
def vm6(s): return float(np.sqrt(0.5 * ((s[0] - s[1]) ** 2 + (s[1] - s[2]) ** 2 + (s[2] - s[0]) ** 2) + 3 * (s[3] ** 2 + s[4] ** 2 + s[5] ** 2)))
def stress(self):
    _st(self)
    if not hasattr(self, '_dc'):
        cn = np.unique(np.concatenate([self.fixed_dofs] + [r['dofs'] for r in self.rigid])) // 3
        self._dc = cKDTree(self.X[:, 3 * np.unique(cn)].T).query(self.cent.T)[0]; self._et = cKDTree(self.cent.T)
    def ps(x):
        for e in self._et.query(x, k=40)[1]:
            v = self.p[:, self.t[:, e]]; J = np.c_[v[:, 1] - v[:, 0], v[:, 2] - v[:, 0], v[:, 3] - v[:, 0]]; l = np.linalg.solve(J, x - v[:, 0]); L = np.r_[1 - l.sum(), l]
            if L.min() > -1e-6: return L @ self.vertex_stress(np.array([e]))[:, 0, :]
        return None
    ok = self._dc > EX; order = np.argsort(-self.vm * ok); out = []; seen = []
    for i in order[:20000]:
        c = self.cent[:, i]
        if not ok[i] or len(seen) >= 6: break
        if any(np.linalg.norm(c - s) < 2.5 for s in seen): continue
        seen.append(c); best = None
        for ax in range(3):
            e = np.eye(3)[ax]; o1, o2 = np.eye(3)[(ax + 1) % 3], np.eye(3)[(ax + 2) % 3]
            for of in [np.zeros(3)] + [0.45 * (np.cos(a_) * o1 + np.sin(a_) * o2) for a_ in np.arange(8) * np.pi / 4]:      # also 0.45 mm beside the spot: a line right at a curved edge leaves the faceted metal
                S = []
                for sg in (-1, 1):
                    for k in range(0 if sg > 0 else 1, 34):
                        v = ps(c + of + sg * 0.25 * k * e)
                        if v is None: break
                        S.append((sg * 0.25 * k, v))
                if len(S) < 8: continue
                S.sort(key=lambda q: q[0]); sp = S[-1][0] - S[0][0]
                if abs(sp - T_) > 0.6: continue
                s = np.array([q[0] for q in S]); A = np.array([q[1] for q in S]); sm = np.trapezoid(A, s, axis=0) / sp; xi = s - s.mean(); sb = np.trapezoid(A * xi[:, None], s, axis=0) * 6 / sp ** 2
                r = max(vm6(sm + sb), vm6(sm - sb))
                if best is None or r > best[1]: best = (0, r, 'xyz'[ax])
        if not best: print('  TT-MISS', c.round(1).tolist(), round(float(self.vm[i])))
        if best: out.append((round(best[1]), best[2], c.round(1).tolist()))
    out.sort(key=lambda q: -q[0]); print('  TT', round(193 / out[0][0], 2) if out else None, out[:3], flush=True)
fc.Model.stress = stress
