"""Solid FEA core (2026-11-26): STEP -> gmsh tets -> quadratic tets (10-node P2 displacement on straight-sided tets; own numpy assembly, cross-checked against scikit-fem), linear static.

Boundary conditions (all on boundary facets, selected geometrically):
  patch(c, a, R, tol)  : facets whose normal is parallel to axis a, within radius R of the axis line through c and within tol of c along a
                          (a washer / spacer / bearing face; tol >= t/2 takes both faces of a plate = clamped through the thickness)
  fixed patches        : all 3 displacement components = 0 (a stiff, bolted support)
  rigid groups (RBE2)  : every DOF of the group follows one 6-dof master at point c: u = u_m + theta x (x - c).  The wrench (F, M about c) is
                          applied on the master. Used for an actuator / bearing body bolted to the part (body much stiffer than the plate).
Solved by condensation u = T q (SPD kept), pyamg smoothed aggregation + CG (rigid-body near-nullspace), direct solve for small models.
Units: mm, N, MPa."""
import math, os, time, json
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spla
import gmsh
def lame_parameters(E, nu):
    return E * nu / ((1 + nu) * (1 - 2 * nu)), E / (2 * (1 + nu))

MAT = {  # E MPa, nu, yield MPa
    '5052-H32': (70300.0, 0.33, 193.0), '6061-T6': (68900.0, 0.33, 276.0), 'A36': (200000.0, 0.26, 250.0),
    'PA12-CF': (4200.0, 0.38, 30.3), 'PETG': (2000.0, 0.40, 45.0), 'steel': (200000.0, 0.29, 640.0), 'test': (200000.0, 0.3, 250.0)}

# ------------------------------------------------------------------ meshing
def mesh_step(paths, h, hmin=None, curv=10, refine=(), out_msh=None, boxes=()):
    """paths: list of STEP files (or (path, transform) ...). All solids are fragmented together so touching faces share nodes (BONDED).
    refine: list of (point, radius, size) balls with a smaller mesh size. boxes: list of (xmin,ymin,zmin,xmax,ymax,zmax) to KEEP (crop: the
    part is intersected with the union of boxes; cut faces are free unless constrained). Returns p (3,N), t (4,M), vol_id (M,) (index of the
    solid each tet belongs to, in the order of the solids after fragmenting), and a list of solid bounding boxes."""
    gmsh.initialize(); gmsh.option.setNumber('General.Terminal', 0)
    gmsh.model.add('m'); ents = []; src_bb = []
    for k, pth in enumerate(paths):
        new = [e for e in gmsh.model.occ.importShapes(pth) if e[0] == 3]; ents += new
        gmsh.model.occ.synchronize()
        for e in new: src_bb.append((k, np.array(gmsh.model.getBoundingBox(3, e[1]))))
    if boxes:
        bx = [(3, gmsh.model.occ.addBox(b[0], b[1], b[2], b[3] - b[0], b[4] - b[1], b[5] - b[2])) for b in boxes]
        if len(bx) > 1:
            bu, _ = gmsh.model.occ.fuse(bx[:1], bx[1:]); bx = bu
        ents, _ = gmsh.model.occ.intersect(ents, bx, removeObject=True, removeTool=True)
        gmsh.model.occ.synchronize()
    if len(ents) > 1:
        ents, _ = gmsh.model.occ.fragment(ents, []); gmsh.model.occ.synchronize()
    vols = [t for d, t in gmsh.model.getEntities(3)]
    # material / source index of every final volume: the input solid whose bounding box contains its centre of mass (smallest such box)
    src = []
    for v in vols:
        cm = np.array(gmsh.model.occ.getCenterOfMass(3, v)); best = None
        for k, bb in src_bb:
            if np.all(cm >= bb[:3] - 0.05) and np.all(cm <= bb[3:] + 0.05):
                vol = np.prod(bb[3:] - bb[:3])
                if best is None or vol < best[0]: best = (vol, k)
        src.append(best[1] if best else 0)
    gmsh.option.setNumber('Mesh.MeshSizeMax', h); gmsh.option.setNumber('Mesh.MeshSizeMin', hmin or h / 4)
    gmsh.option.setNumber('Mesh.MeshSizeFromCurvature', curv); gmsh.option.setNumber('Mesh.Algorithm3D', 1)
    gmsh.option.setNumber('Mesh.Optimize', 1)
    if refine:
        fl = []
        for (pt, r, s) in refine:
            f = gmsh.model.mesh.field.add('Ball'); gmsh.model.mesh.field.setNumber(f, 'XCenter', pt[0]); gmsh.model.mesh.field.setNumber(f, 'YCenter', pt[1])
            gmsh.model.mesh.field.setNumber(f, 'ZCenter', pt[2]); gmsh.model.mesh.field.setNumber(f, 'Radius', r)
            gmsh.model.mesh.field.setNumber(f, 'VIn', s); gmsh.model.mesh.field.setNumber(f, 'VOut', h); gmsh.model.mesh.field.setNumber(f, 'Thickness', r)
            fl.append(f)
        fm = gmsh.model.mesh.field.add('Min'); gmsh.model.mesh.field.setNumbers(fm, 'FieldsList', fl); gmsh.model.mesh.field.setAsBackgroundMesh(fm)
    gmsh.model.mesh.generate(3)
    ntag, xyz, _ = gmsh.model.mesh.getNodes(); xyz = xyz.reshape(-1, 3)
    idx = -np.ones(int(ntag.max()) + 1, int); idx[ntag.astype(int)] = np.arange(len(ntag))
    T = []; V = []
    for k, v in enumerate(vols):
        et, etags, enodes = gmsh.model.mesh.getElements(3, v)
        for ty, en in zip(et, enodes):
            if ty == 4:
                tt = idx[en.astype(int)].reshape(-1, 4); T.append(tt); V.append(np.full(len(tt), src[k]))
    bbs = [gmsh.model.getBoundingBox(3, v) for v in vols]
    if out_msh: gmsh.write(out_msh)
    gmsh.finalize()
    t = np.vstack(T); vid = np.concatenate(V)
    used = np.unique(t); remap = -np.ones(len(xyz), int); remap[used] = np.arange(len(used))
    return xyz[used].T.copy(), remap[t].T.copy(), vid, bbs

# ------------------------------------------------------------------ model (own vectorised P2-tet assembly; checked against scikit-fem in validate.py)
EDGES = np.array([(0, 1), (1, 2), (0, 2), (0, 3), (1, 3), (2, 3)])
QL = np.array([[0.5854101966249685, 0.1381966011250105, 0.1381966011250105, 0.1381966011250105]]) # placeholder
def _quad4():
    a, b = 0.5854101966249685, 0.1381966011250105
    L = np.array([[a, b, b, b], [b, a, b, b], [b, b, a, b], [b, b, b, a]]); return L, np.full(4, 1.0 / 24.0)
def _grads(L, gL):
    """L: (4,) barycentrics; gL: (nel,4,3) grad of barycentrics -> (nel,10,3) grads of P2 shape functions."""
    g = np.empty((gL.shape[0], 10, 3))
    for i in range(4): g[:, i] = (4 * L[i] - 1) * gL[:, i]
    for k, (i, j) in enumerate(EDGES): g[:, 4 + k] = 4 * (L[j] * gL[:, i] + L[i] * gL[:, j])
    return g
class Model:
    def __init__(self, p, t, vid, mats):
        self.p = np.asarray(p, float); self.t = np.asarray(t, int); self.vid = np.asarray(vid, int)
        if isinstance(mats, str): mats = [mats] * (self.vid.max() + 1)
        self.mats = mats; nn = self.p.shape[1]; nel = self.t.shape[1]
        e = np.sort(self.t[EDGES.T].reshape(2, -1), axis=0)            # (2, 6*nel), edge k of element n at k*nel + n
        ue, inv = np.unique(e, axis=1, return_inverse=True); self.edges = ue; self.t2e = inv.reshape(6, nel)
        self.nodes10 = np.vstack([self.t, nn + self.t2e])              # (10, nel)
        self.nn = nn; self.N = 3 * (nn + ue.shape[1])
        X = np.hstack([self.p, 0.5 * (self.p[:, ue[0]] + self.p[:, ue[1]])]); self.X = np.repeat(X, 3, axis=1)
        # boundary facets
        F = np.sort(np.hstack([self.t[[0, 1, 2]], self.t[[0, 1, 3]], self.t[[0, 2, 3]], self.t[[1, 2, 3]]]), axis=0)
        uf, cnt = np.unique(F, axis=1, return_counts=True); bfac = uf[:, cnt == 1]; self.facets = bfac
        P = self.p[:, bfac]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0], axis=0); area = 0.5 * np.linalg.norm(n, axis=0)
        self.bf = np.arange(bfac.shape[1]); self.bn = n / (2 * area); self.bc = P.mean(1); self.barea = area
        # edge lookup for facet dofs
        self._ekey = {(int(a), int(b)): k for k, (a, b) in enumerate(ue.T)} if ue.shape[1] < 3_000_000 else None
        J = np.stack([self.p[:, self.t[k]] - self.p[:, self.t[0]] for k in (1, 2, 3)], axis=1).transpose(2, 0, 1)   # (nel,3,3) cols = edges
        self.detJ = np.linalg.det(J); Ji = np.linalg.inv(J)                      # rows of Ji = grad L1..L3
        gL = np.empty((nel, 4, 3)); gL[:, 1:] = Ji; gL[:, 0] = -Ji.sum(1); self.gL = gL
        self.fixed = []; self.rigid = []; self.f = np.zeros(self.N)
        self.cent = self.p[:, self.t].mean(1)
    # ---- selection
    def patch(self, c, a, R, tol, rin=0.0, cosmin=0.9):
        c = np.asarray(c, float); a = np.asarray(a, float); a = a / np.linalg.norm(a)
        d = self.bc - c[:, None]; ax = a @ d; perp = np.linalg.norm(d - np.outer(a, ax), axis=0)
        s = (np.abs(a @ self.bn) > cosmin) & (perp <= R) & (perp >= rin) & (np.abs(ax) <= tol)
        return self.bf[s]
    def facets_where(self, fn):
        return self.bf[fn(self.bc, self.bn)]
    def dofs(self, facets):
        F = self.facets[:, facets]; nod = np.unique(F)
        eds = np.unique(np.sort(np.hstack([F[[0, 1]], F[[1, 2]], F[[0, 2]]]), axis=0), axis=1)
        eid = np.array([self._ekey[(int(a), int(b))] for a, b in eds.T], int)
        n = np.concatenate([nod, self.nn + eid]); return (3 * n[:, None] + np.arange(3)).ravel()
    def fix(self, facets, comps=(0, 1, 2), name=''):
        d = self.dofs(facets); d = d[np.isin(d % 3, comps)]
        if len(d) == 0: raise RuntimeError(f'empty fixed patch {name}')
        self.fixed.append(dict(dofs=d, name=name))
    def tie(self, facets_list, c, F=(0, 0, 0), M=(0, 0, 0), name='', pin_to=None, pin_comps=(0, 1, 2)):
        """pin_to = index of another rigid group: this group's master point then translates with that group (ball joint at c: forces
        pass, moments do not; e.g. a self-aligning bearing on a rigid axle)."""
        d = np.unique(np.concatenate([self.dofs(f) for f in facets_list]))
        if len(d) == 0: raise RuntimeError(f'empty rigid group {name}')
        self.rigid.append(dict(dofs=d, c=np.asarray(c, float), F=np.asarray(F, float), M=np.asarray(M, float), name=name, pin_to=pin_to, pin_comps=tuple(pin_comps)))
        return len(self.rigid) - 1
    # ---- assembly / solve
    def stiffness(self, chunk=20000):
        nel = self.t.shape[1]; Lq, wq = _quad4(); rows = []; cols = []; vals = []
        lam = np.zeros(nel); mu = np.zeros(nel)
        for k in range(self.vid.max() + 1):
            E, nu, _ = MAT[self.mats[k]]; l_, m_ = lame_parameters(E, nu); lam[self.vid == k] = l_; mu[self.vid == k] = m_
        dof = (3 * self.nodes10.T[:, :, None] + np.arange(3)).reshape(nel, 30)
        I3 = np.eye(3)
        for a in range(0, nel, chunk):
            sl = slice(a, min(a + chunk, nel)); n = sl.stop - sl.start; Ke = np.zeros((n, 10, 3, 10, 3))
            for q in range(4):
                g = _grads(Lq[q], self.gL[sl]); w = (wq[q] * np.abs(self.detJ[sl]))
                gg = np.einsum('nak,nbk->nab', g, g)
                Ke += (w * lam[sl])[:, None, None, None, None] * np.einsum('nai,nbj->naibj', g, g)
                Ke += (w * mu[sl])[:, None, None, None, None] * (np.einsum('naj,nbi->naibj', g, g) + gg[:, :, None, :, None] * I3[None, None, :, None, :])
            d = dof[sl]
            Kc = sp.csr_matrix((Ke.reshape(n, 900).ravel(), (np.repeat(d, 30, axis=1).ravel(), np.tile(d, (1, 30)).ravel())), shape=(self.N, self.N))
            del Ke; Kc.sum_duplicates(); vals.append(Kc)
            if len(vals) > 1: vals = [vals[0] + vals[1]]
        return vals[0]
    def prepare(self, K=None, verbose=True):
        t0 = time.time(); K = self.stiffness() if K is None else K
        N = self.N; fixed = np.unique(np.concatenate([f['dofs'] for f in self.fixed])) if self.fixed else np.zeros(0, int)
        isfix = np.zeros(N, bool); isfix[fixed] = True
        owner = -np.ones(N, int)
        for g, r in enumerate(self.rigid):
            dd = r['dofs'][~isfix[r['dofs']]]
            if np.any(owner[dd] >= 0): raise RuntimeError('a DOF belongs to two rigid groups')
            owner[dd] = g
        free = np.nonzero((owner < 0) & ~isfix)[0]
        nf = len(free); ng = len(self.rigid); nr = nf + 6 * ng
        rows = [free]; cols = [np.arange(nf)]; vals = [np.ones(nf)]
        for g, r in enumerate(self.rigid):
            dd = np.nonzero(owner == g)[0]; comp = dd % 3; x = self.X[:, dd] - r['c'][:, None]; base = nf + 6 * g
            rows.append(dd); cols.append(base + comp); vals.append(np.ones(len(dd)))
            for ci, terms in ((0, ((1, 2, 1.0), (2, 1, -1.0))), (1, ((2, 0, 1.0), (0, 2, -1.0))), (2, ((0, 1, 1.0), (1, 0, -1.0)))):
                s_ = comp == ci
                for th, xc, sg in terms:
                    rows.append(dd[s_]); cols.append(np.full(s_.sum(), base + 3 + th)); vals.append(sg * x[xc, s_])
        T = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(N, nr))
        # pinned groups: translation vars expressed through the parent's 6 vars
        C = sp.identity(nr, format='lil'); drop = []
        for g, r in enumerate(self.rigid):
            p = r.get('pin_to')
            if p is None: continue
            bg, bp = nf + 6 * g, nf + 6 * p; d = r['c'] - self.rigid[p]['c']
            for k in r.get('pin_comps', (0, 1, 2)):
                C[bg + k, bg + k] = 0.0; C[bg + k, bp + k] = 1.0
                w = np.zeros(3)
                for th in range(3):
                    e = np.zeros(3); e[th] = 1.0; v = np.cross(e, d)[k]
                    if v != 0: C[bg + k, bp + 3 + th] = v
                drop.append(bg + k)
        keep = np.setdiff1d(np.arange(nr), drop); C = C.tocsr()[:, keep]; self.C = C
        Kr = (C.T @ (T.T @ K @ T) @ C).tocsr(); del K; nr = len(keep)
        self.T, self.Kr, self.nf, self.ng, self.fixed_dofs = T, Kr, nf, ng, fixed
        if verbose: print(f'  dofs {N} reduced {nr} (rigid groups {ng}, fixed {len(fixed)}) assembled in {time.time()-t0:.1f}s', flush=True)
        t1 = time.time()
        self._chol = None
        try:
            import os as _os
            if _os.environ.get('FEA_ITER'): raise ImportError('FEA_ITER: iterative AMG-CG requested (low memory)')
            from sksparse.cholmod import cho_factor
            self._chol = cho_factor(Kr.tocsc()); self._ml = None; self._lu = None
        except ImportError:
            pass
        if self._chol is not None: pass
        elif nr < 25000:
            self._lu = spla.splu(Kr.tocsc()); self._ml = None
        else:
            import pyamg
            B = np.zeros((nf + 6 * ng, 6)); Xf = self.X[:, free]; cf = free % 3
            for k in range(3): B[:nf, k] = (cf == k)
            B[:nf, 3] = np.where(cf == 1, -Xf[2], np.where(cf == 2, Xf[1], 0)); B[:nf, 4] = np.where(cf == 0, Xf[2], np.where(cf == 2, -Xf[0], 0))
            B[:nf, 5] = np.where(cf == 0, -Xf[1], np.where(cf == 1, Xf[0], 0))
            for g, r in enumerate(self.rigid):
                b0 = nf + 6 * g; c = r['c']
                for k in range(3): B[b0 + k, k] = 1
                for k in range(3):
                    w = np.zeros(3); w[k] = 1; B[b0: b0 + 3, 3 + k] = np.cross(w, c); B[b0 + 3 + k, 3 + k] = 1
            B = B[keep]; sc = 1.0 / np.sqrt(np.abs(Kr.diagonal())); S = sp.diags(sc); A = (S @ Kr @ S).tocsr()
            self._sc = sc; self._ml = pyamg.smoothed_aggregation_solver(A, B=B / sc[:, None], strength=('symmetric', {'theta': 0.0}), max_coarse=3000)
        if verbose: print(f'  factorised / AMG set-up in {time.time()-t1:.1f}s', flush=True)
    def solve_rhs(self, fr, tol=1e-10, verbose=True):
        t1 = time.time()
        if self._chol is not None: q = self._chol.solve(fr)
        elif self._ml is None: q = self._lu.solve(fr)
        else:
            res = []; y = self._ml.solve(self._sc * fr, tol=tol, accel='cg', maxiter=3000, residuals=res); q = self._sc * y
            if verbose: print(f'  AMG-CG iterations {len(res)} rel.res {res[-1]/res[0]:.1e} in {time.time()-t1:.1f}s', flush=True)
        return q
    def master_rhs(self, g, F, M):
        fr = self.T.T @ self.f; b0 = self.nf + 6 * g; fr[b0: b0 + 3] += F; fr[b0 + 3: b0 + 6] += M; return self.C.T @ fr
    def set_q(self, q):
        v = self.C @ q; self.q = v; self.u = self.T @ v; self.master = [v[self.nf + 6 * g: self.nf + 6 * g + 6] for g in range(self.ng)]
        return self.u
    def solve(self, K=None, tol=1e-10, verbose=True):
        self.prepare(K, verbose); fr = self.T.T @ self.f
        for g, r in enumerate(self.rigid):
            b0 = self.nf + 6 * g; fr[b0: b0 + 3] += r['F']; fr[b0 + 3: b0 + 6] += r['M']
        return self.set_q(self.solve_rhs(self.C.T @ fr, tol, verbose))
    # ---- results
    def stress(self):
        """stress at the 4 vertices of every element (exact for the linear P2 strain field), von Mises element max."""
        nel = self.t.shape[1]; lam = np.zeros(nel); mu = np.zeros(nel)
        for k in range(self.vid.max() + 1):
            E, nu, _ = MAT[self.mats[k]]; l_, m_ = lame_parameters(E, nu); lam[self.vid == k] = l_; mu[self.vid == k] = m_
        dof = (3 * self.nodes10.T[:, :, None] + np.arange(3)).reshape(nel, 10, 3); ue = self.u[dof]           # (nel,10,3)
        vmax = np.zeros(nel); smax = np.zeros((nel, 3, 3)); self.vm_v = np.zeros((4, nel)); self.szz = np.full(nel, -1e9); self.tz = np.zeros(nel)
        for i in range(4):
            L = np.zeros(4); L[i] = 1.0; g = _grads(L, self.gL)
            G = np.einsum('nai,naj->nij', ue, g)                       # du_i/dx_j
            eps = 0.5 * (G + G.transpose(0, 2, 1)); tr = np.trace(eps, axis1=1, axis2=2)
            s = 2 * mu[:, None, None] * eps + (lam * tr)[:, None, None] * np.eye(3)
            vm = np.sqrt(0.5 * ((s[:, 0, 0] - s[:, 1, 1]) ** 2 + (s[:, 1, 1] - s[:, 2, 2]) ** 2 + (s[:, 2, 2] - s[:, 0, 0]) ** 2) + 3 * (s[:, 0, 1] ** 2 + s[:, 1, 2] ** 2 + s[:, 0, 2] ** 2))
            self.vm_v[i] = vm; up = vm > vmax; vmax[up] = vm[up]; smax[up] = s[up]
            self.szz = np.maximum(self.szz, s[:, 2, 2]); self.tz = np.maximum(self.tz, np.hypot(s[:, 0, 2], s[:, 1, 2]))
        self.vm = vmax; self.sig = smax
        return vmax
    def vertex_stress(self, els):
        """stress tensors (4, len(els), 6: xx yy zz xy yz xz) at the vertices of elements els for the current u."""
        lam = np.zeros(len(els)); mu = np.zeros(len(els))
        for k in range(self.vid.max() + 1):
            E, nu, _ = MAT[self.mats[k]]; l_, m_ = lame_parameters(E, nu); sel = self.vid[els] == k; lam[sel] = l_; mu[sel] = m_
        dof = (3 * self.nodes10[:, els].T[:, :, None] + np.arange(3)).reshape(len(els), 10, 3); ue = self.u[dof]; out = np.zeros((4, len(els), 6))
        for i in range(4):
            L = np.zeros(4); L[i] = 1.0; g = _grads(L, self.gL[els]); G = np.einsum('nai,naj->nij', ue, g)
            eps = 0.5 * (G + G.transpose(0, 2, 1)); tr = np.trace(eps, axis1=1, axis2=2)
            s = 2 * mu[:, None, None] * eps + (lam * tr)[:, None, None] * np.eye(3)
            out[i] = np.stack([s[:, 0, 0], s[:, 1, 1], s[:, 2, 2], s[:, 0, 1], s[:, 1, 2], s[:, 0, 2]], 1)
        return out
    def peak(self, exclude_r=0.0, mask=None, region=None):
        """peak element von Mises; exclude elements whose centroid is within exclude_r of any constrained / tied DOF location
        (patch-edge singularity); region(x) -> bool mask to restrict."""
        ok = np.ones(len(self.vm), bool) if mask is None else mask.copy()
        if region is not None: ok &= region(self.cent)
        if exclude_r > 0:
            from scipy.spatial import cKDTree
            cd = np.concatenate([self.fixed_dofs] + [r['dofs'] for r in self.rigid]) if (self.rigid or len(self.fixed_dofs)) else np.zeros(0, int)
            tree = cKDTree(self.X[:, np.unique(cd)].T); dmin, _ = tree.query(self.cent.T)
            ok &= dmin > exclude_r
        i = np.nonzero(ok)[0][np.argmax(self.vm[ok])]
        return float(self.vm[i]), self.cent[:, i], int(i)
    def disp_at(self, x):
        from scipy.spatial import cKDTree
        tree = cKDTree(self.X.T); _, i = tree.query(np.asarray(x, float)); base = i - i % 3
        return self.u[base: base + 3]
    def rigid_disp(self, g, x):
        """displacement of point x carried rigidly by master g (e.g. the grip through a rigid arm beyond the part)."""
        m = self.master[g]; return m[:3] + np.cross(m[3:], np.asarray(x, float) - self.rigid[g]['c'])
    def node_vm(self):
        v = np.zeros(self.nn); c = np.zeros(self.nn)
        for k in range(4): np.add.at(v, self.t[k], self.vm_v[k]); np.add.at(c, self.t[k], 1)
        return v / np.maximum(c, 1)

def plot(model, path, title, vmax=None, view=(25, -60), mark=None, scale=0.0):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    nv = model.node_vm(); F = model.facets
    P = model.p.copy()
    if scale:
        un = model.u[:3 * model.nn].reshape(-1, 3).T; P = P + scale * un
    tri = P[:, F].transpose(2, 1, 0); val = nv[F].mean(0)
    vmax = vmax or np.percentile(val, 99.5)
    fig = plt.figure(figsize=(9, 7)); ax = fig.add_subplot(111, projection='3d')
    cm = plt.get_cmap('jet'); col = cm(np.clip(val / vmax, 0, 1))
    pc = Poly3DCollection(tri, facecolors=col, edgecolors='none', linewidths=0); ax.add_collection3d(pc)
    lo = P.min(1); hi = P.max(1); c = (lo + hi) / 2; r = (hi - lo).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.view_init(*view); ax.set_xlabel('x'); ax.set_ylabel('y'); ax.set_zlabel('z')
    if mark is not None: ax.scatter(*[[v] for v in mark], color='k', s=60, marker='x')
    sm = plt.cm.ScalarMappable(cmap=cm, norm=plt.Normalize(0, vmax)); sm.set_array([])
    fig.colorbar(sm, ax=ax, shrink=0.6, label='von Mises (MPa, nodal average)'); ax.set_title(title, fontsize=9)
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)
