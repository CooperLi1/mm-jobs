"""Light-arm FEA driver (bolted method + linearised read-out; cad/review/fea/ADJUDICATION_BM.md method).
Each part: its own STEP, meshed alone (no bonded neighbours). Bolts = rigid spiders (washer / head annulus on every face of the stack the
screw clamps, + the tapped-hole wall where threaded). Supports = spiders fixed. Load = one rigid master (6 dof) tied to the load spiders;
optional second group pinned to the master (radial-only bushing etc.). Read-out per case:
  peak  = element max vM at >= EX mm from every spider / fixed facet;
  lin   = Pm and Pm+Pb through the thickness at that peak (line along the nearest boundary-facet normal, length t);
  margin = 193 / (Pm+Pb) (linearised, the adopted method), also 193 / peak.
usage: from fea_b import run; run(name, step, t, fixed=[...], tie=[...], pin=[...], cases={...}, h=2.0)"""
import os, sys, json, time
import numpy as np
FEA = '/Users/yl526/helpfulcad/mobile_manipulator/cad/review/fea'
sys.path.insert(0, FEA)
import fea_core as fc
from scipy.spatial import cKDTree
SY = 193.0
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'fea')

def vm6(s):
    return np.sqrt(0.5 * ((s[..., 0] - s[..., 1]) ** 2 + (s[..., 1] - s[..., 2]) ** 2 + (s[..., 2] - s[..., 0]) ** 2) + 3 * (s[..., 3] ** 2 + s[..., 4] ** 2 + s[..., 5] ** 2))

def run(name, step, t, fixed, tie, cases, pin=(), h=2.0, refine=(), EX=None, mat='5052-H32', tie2=()):
    """tie2 (2026-11-30): optional second, independent rigid load group (centre cases['_master2']); a case may then be (F, M, need, F2, M2)."""
    os.makedirs(OUT, exist_ok=True); t0 = time.time(); EX = EX if EX is not None else max(3.0, t)
    p, tt, vid, bbs = fc.mesh_step([step], h, refine=refine)
    M = fc.Model(p, tt, vid, [mat]); print(f'[{name}] {tt.shape[1]} tets, {p.shape[1]} nodes, mesh {time.time()-t0:.0f}s', flush=True)
    if os.environ.get('FEA_DRY'):                    # 2026-12-13 s17b: mesh-only dry run, print the dof count and stop (memory planning; CHOLMOD on 15 GB: ok at 1.70 M dof, OOM at 2.3 M)
        print(f'[{name}] DRY dofs {M.N} (h {h}, refine {list(refine)})', flush=True); return {}
    def facets(sp):
        c, a, R, tol = sp[:4]; rin = sp[4] if len(sp) > 4 else 0.0
        return M.patch(c, a, R, tol, rin=rin)
    nf = 0
    for sp in fixed:
        f = facets(sp); nf += len(f)
        if len(f): M.fix(f, name='fixed')
    print(f'  fixed facets {nf}', flush=True)
    fl = [facets(sp) for sp in tie]; print('  tie facets', [len(f) for f in fl], flush=True)
    g = M.tie([f for f in fl if len(f)], tie[0][0] if not isinstance(tie[0][0], str) else (0, 0, 0), name='master')
    M.rigid[g]['c'] = np.asarray(cases.pop('_master'), float)
    for pg in pin:   # (spiders, comps)
        pf = [facets(sp) for sp in pg[0]]; M.tie([f for f in pf if len(f)], M.rigid[g]['c'], name='pin', pin_to=g, pin_comps=pg[1])
    g2 = None
    if tie2:
        f2 = [facets(sp) for sp in tie2]; print('  tie2 facets', [len(f) for f in f2], flush=True)
        c2 = np.asarray(cases.pop('_master2'), float); g2 = M.tie([f for f in f2 if len(f)], c2, name='master2'); M.rigid[g2]['c'] = c2
    M.prepare(); U = []
    for k in range(6):
        F = np.zeros(3); Mo = np.zeros(3)
        if k < 3: F[k] = 1.0
        else: Mo[k - 3] = 1000.0
        U.append(M.set_q(M.solve_rhs(M.master_rhs(g, F, Mo), verbose=False)).copy())
    U = np.array(U).T
    U2 = None
    if g2 is not None:
        U2 = []
        for k in range(6):
            F = np.zeros(3); Mo = np.zeros(3)
            if k < 3: F[k] = 1.0
            else: Mo[k - 3] = 1000.0
            U2.append(M.set_q(M.solve_rhs(M.master_rhs(g2, F, Mo), verbose=False)).copy())
        U2 = np.array(U2).T
    cn = np.unique(np.concatenate([M.fixed_dofs] + [r['dofs'] for r in M.rigid])) // 3
    dc = cKDTree(M.X[:, 3 * np.unique(cn)].T).query(M.cent.T)[0]
    fc_cent = np.asarray(M.bc); fn = np.asarray(M.bn)
    ftree = cKDTree(fc_cent.T); etree = cKDTree(M.cent.T)
    def point_stress(x):
        _, cand = etree.query(x, k=40)
        for e in cand:
            v = M.p[:, M.t[:, e]]; J = np.c_[v[:, 1] - v[:, 0], v[:, 2] - v[:, 0], v[:, 3] - v[:, 0]]
            l = np.linalg.solve(J, x - v[:, 0]); L = np.r_[1 - l.sum(), l]
            if L.min() > -1e-6: return L @ M.vertex_stress(np.array([e]))[:, 0, :]
        return None
    def linearise(x):
        _, i = ftree.query(x); x0 = fc_cent[:, i]; n = fn[:, i]
        if point_stress(x0 + 0.3 * n) is None: n = -n
        s = np.linspace(0.02, t - 0.02, 15); S = []
        for si in s:
            v = point_stress(x0 + si * n)
            if v is None: return None
            S.append(v)
        S = np.array(S); sm = np.trapezoid(S, s, axis=0) / (s[-1] - s[0]); xi = s - s.mean()
        sb = np.trapezoid(S * xi[:, None], s, axis=0) * 6 / (s[-1] - s[0]) ** 2
        return dict(mem=float(vm6(sm)), mem_bend=float(max(vm6(sm + sb), vm6(sm - sb))))
    res = {}; envu = np.zeros(M.cent.shape[1])                 # lightening map: max over cases of vm * need / SY (element peak, not linearised)
    for cnm, cv in cases.items():
        F, Mm, need = cv[:3]
        w = np.r_[F, np.asarray(Mm) / 1000.0]; M.u = U @ w
        if len(cv) > 3: M.u = M.u + U2 @ np.r_[cv[3], np.asarray(cv[4]) / 1000.0]
        M.stress(); envu = np.maximum(envu, M.vm * need / SY)
        ok = dc > EX; order = np.argsort(-M.vm * ok)
        top = []                                     # 3 distinct hot spots (>= 10 mm apart)
        for i in order[:4000]:
            if not ok[i]: break
            c = M.cent[:, i]
            if all(np.linalg.norm(c - np.array(tp['at'])) > 10 for tp in top):
                lin = linearise(c); top.append(dict(peak=float(M.vm[i]), at=c.round(1).tolist(), lin=lin))
            if len(top) >= 3: break
        lin_gov = max((tp['lin']['mem_bend'] for tp in top if tp['lin']), default=float('nan'))
        r = dict(need=need, raw=float(M.vm.max()), hot=top, margin_lin=round(SY / lin_gov, 2) if lin_gov == lin_gov else None,
                 margin_peak=round(SY / top[0]['peak'], 2) if top else None, F=list(F), M_Nmm=list(Mm))
        # 2026-12-13 (V2 arm, main): no hot spot linearised -> not a FAIL but PEAK-ONLY <peak ratio> (V2 s17 B2: 'lin None' printed FAIL on every such case)
        r['verdict'] = ('PASS' if r['margin_lin'] >= need else 'FAIL') if r['margin_lin'] is not None else f"PEAK-ONLY {r['margin_peak']}"
        res[cnm] = r
        print(f'  {cnm:6s} need {need:4.2f} | lin {r["margin_lin"]}  peak {r["margin_peak"]}  {r["verdict"]} | ' +
              ' ; '.join(f'{tp["peak"]:.0f}@{tp["at"]} Pm+Pb {tp["lin"]["mem_bend"]:.0f}' if tp['lin'] else f'{tp["peak"]:.0f}@{tp["at"]}' for tp in top), flush=True)
    np.savez_compressed(os.path.join(OUT, f'{name}_env.npz'), cent=M.cent, u=envu, dc=dc)
    json.dump(dict(name=name, ntet=int(tt.shape[1]), h=h, EX=EX, cases=res, minutes=(time.time() - t0) / 60), open(os.path.join(OUT, f'{name}.json'), 'w'), indent=1)
    return res
