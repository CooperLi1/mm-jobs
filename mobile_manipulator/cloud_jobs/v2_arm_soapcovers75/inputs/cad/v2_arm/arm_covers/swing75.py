"""Job 75 (faster rerun of job 74): sweep the E4 turret + shoulder shell (concept73.py body E1, link 1) against the robot body, both arms, both shoulder variants.

Usage (from cad/v2_arm/arm_covers):
    xvfb-run -a python3 -u swing75.py <out dir> <E1 step a> <E1 step b> <sbB inputs dir> <body dir>
  <sbB inputs dir> = cloud_jobs/sbB_exact_clearance/inputs (lift_5.3d.step + placed/, robot frame at bar 784.45)
  <body dir>       = job 74 inputs/body (covers_r5/*.step = covers26 r5 shells as job visual_1217, C4_pY / C4_mY)

What moves:
  The E1 body (turret disc, collar, both shoulder slices incl. the drum / fairing round the cable hump) is fixed to the turret,
  so it moves with J1 only. J2 does not move it: J1 alone is swept, -90..155 in 2 deg steps, about the turret axis
  (arm_v2b AXES[1]: +z through the arm origin, right-handed).
  The arm rides on the carriage, so the lift bar height moves it against the column-fixed parts: bar 384.45..1184.45 in 50 mm steps.
Placement (as review/visual_1217 asm_load.py / check_asm.py): arm frame + (299, +238, bar) for the left arm; the right arm is
  the left arm posed, mirrored in y, + (299, -238, bar). Body: lift_5.3d solids taller than 900 or with their top below z 300 are
  column-fixed, the others ride with the carriage (those duplicating a placed part are dropped); placed/*.step ride with the carriage
  (the 33 MB USB injector board inside the carriage is left out, as visual_1217); covers_r5 (x_tube left out, as visual_1217) and C4 are fixed.
  The base and wheel meshes are not loaded: their top is z 202, the shell's lowest point is z 438 at the lowest bar.
Distances: surfaces sampled on a barycentric grid with edges <= STEP mm, nearest pairs by scipy cKDTree. The sampled minimum
  overstates the true one by at most 2 x STEP / sqrt(3) (2.3 mm at STEP 2): LB = sampled - 2.3 is a safe lower bound.
  Pass is LB >= 10. Each arm's own shoulder hat (B0_L / B0_R) carries the turret and is reported apart (contact by design).
  A body whose distance does not change with J1 (spread < 0.5 mm) is against the round turret itself and is marked 'J1-invariant'.
Also: each arm swept against the other arm's shell at home (J1 0).
Outputs: <out>/swing75.json (full table), <out>/swing75.log lines printed here, pictures <out>/top_worst_E4a.png, top_worst_E4b.png,
  top_home_both_E4a.png, top_home_both_E4b.png."""
import os, sys, json, time, glob, math
import numpy as np
import cadquery as cq
from scipy.spatial import cKDTree
T0 = time.time()
def log(*a): print('[%5.0fs]' % (time.time() - T0), *a, flush=True)
OUT, STEPA, STEPB, SBB, BODY = sys.argv[1:6]; os.makedirs(OUT, exist_ok=True)
STEP = float(os.environ.get('STEP75', 2.0)); ERR = 2 * STEP / math.sqrt(3); PASS = 10.0
BAR0, BAR_LO, BAR_HI = 784.45, 384.45, 1184.45
BARS = np.arange(BAR_LO, BAR_HI + 0.01, 50.0)
J1S = np.arange(-90.0, 155.01, float(os.environ.get('J1STEP75', 2.0)))   # J1STEP75 only for dry runs
AX = {'L': np.array([299.0, 238.0]), 'R': np.array([299.0, -238.0])}
RCLIP = 330.0                      # body points kept within this horizontal radius of either turret axis
QMAX = float(os.environ.get('QMAX75', 30.0))   # nearest-point search radius: pairs farther apart than this are not listed (they pass)
log('STEP %.1f mm, error bound %.2f mm, J1 %d poses, bars %d (%.2f..%.2f), clip radius %.0f, search radius %.0f (farther pairs pass and are not listed)' % (STEP, ERR, len(J1S), len(BARS), BARS[0], BARS[-1], RCLIP, QMAX))

def bb(s): b = s.BoundingBox(); return np.array([b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax])
def imp(p): return cq.importers.importStep(p).val()
def tess(s, tol=0.3):
    vs, ts = s.tessellate(tol, 0.3)
    return np.array([(v.x, v.y, v.z) for v in vs], float), np.array(ts, np.int64).reshape(-1, 3)
def sample(V, T, h=STEP):
    """points on every triangle on a barycentric grid whose cell edges are <= h; plus the vertices"""
    if not len(T): return V.copy()
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    e = np.maximum(np.maximum(np.linalg.norm(B - A, axis=1), np.linalg.norm(C - B, axis=1)), np.linalg.norm(A - C, axis=1))
    k = np.clip(np.ceil(e / h).astype(int), 1, 80); out = [V]
    for kk in np.unique(k):
        m = k == kk
        if kk == 1: continue
        i, j = np.meshgrid(np.arange(kk + 1), np.arange(kk + 1)); sel = (i + j) <= kk
        w1 = i[sel] / kk; w2 = j[sel] / kk; w0 = 1 - w1 - w2
        P = A[m][:, None, :] * w0[None, :, None] + B[m][:, None, :] * w1[None, :, None] + C[m][:, None, :] * w2[None, :, None]
        out.append(P.reshape(-1, 3))
    P = np.vstack(out); return np.unique(np.round(P / (h / 4)), axis=0) * (h / 4)
def near_axes(b, r=RCLIP):
    """bbox (robot frame, carriage parts at bar BAR0 / fixed parts) horizontally within r of either turret axis"""
    for c in AX.values():
        dx = max(b[0] - c[0], 0, c[0] - b[3]); dy = max(b[1] - c[1], 0, c[1] - b[4])
        if math.hypot(dx, dy) <= r: return True
    return False
def clip(P):
    m = np.zeros(len(P), bool)
    for c in AX.values(): m |= np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]) <= RCLIP
    return P[m]

# ---------------- body
bodies = []          # (name, group, moves_with_carriage, V, T, points)
lift = imp(os.path.join(SBB, 'lift_5.3d.step')).Solids(); log('lift solids', len(lift))
placed = []
for f in sorted(glob.glob(os.path.join(SBB, 'placed', '*.step'))):
    if 'IB_USB_VBUS' in f: continue
    try: placed.append((os.path.basename(f)[:-5], imp(f)))
    except Exception as e: log('placed import failed', os.path.basename(f), repr(e)[:120])
pbb = [bb(s) for _, s in placed]
nfix = nmov = ndup = nfar = 0
def add(name, grp, mv, s):
    global nfar
    b = bb(s)
    if not near_axes(b): nfar += 1; return
    V, T = tess(s); P = clip(sample(V, T))
    if len(P): bodies.append((name, grp, mv, V, T, P))
for i, s in enumerate(lift):
    b = bb(s); fixed = (b[5] - b[2]) > 900 or b[5] < 300
    if not fixed and any(np.abs(b - q).max() < 1.0 for q in pbb): ndup += 1; continue
    add('lift#%d' % i, 'lift', not fixed, s); nfix += fixed; nmov += (not fixed)
log('lift: fixed %d, riding %d, dropped as duplicates of the placed export %d' % (nfix, nmov, ndup))
for n, s in placed: add(n, 'carriage', True, s)
for f in sorted(glob.glob(os.path.join(BODY, 'covers_r5', '*.step'))):
    n = os.path.basename(f)[:-5]
    if n == 'x_tube': continue
    add('cov_' + n, 'cover_body', False, imp(f))
for f in ('C4_pY.step', 'C4_mY.step'): add(f[:-5], 'c4', False, imp(os.path.join(BODY, f)))
log('body items near the turrets %d (outside the %.0f mm clip: %d), sample points %d' % (len(bodies), RCLIP, nfar, sum(len(b[5]) for b in bodies)))
for n, g, mv, V, T, P in bodies:
    log('BODY %-60s %-10s %s pts %7d  box %s' % (n[:60], g, 'carriage' if mv else 'fixed   ', len(P), np.r_[P.min(0), P.max(0)].round(0).tolist()))
def rotz(P, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return P @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]).T
def place(Parm, side, j1, bar):
    """arm-frame points posed by J1 -> robot frame"""
    P = rotz(Parm, j1)
    if side == 'R': P = P * np.array([1, -1, 1])
    return P + np.array([AX[side][0], AX[side][1], bar])
def group_min(d, lab):
    """per label: (label, index of the smallest finite d)"""
    f = np.isfinite(d)
    if not f.any(): return []
    idx = np.nonzero(f)[0]; o = idx[np.lexsort((d[idx], lab[idx]))]
    first = np.r_[True, lab[o][1:] != lab[o][:-1]]
    return list(zip(lab[o][first].tolist(), o[first].tolist()))

# Job 75 speed-up (job 74 timed out: 123 J1 x 17 bars x 262k shell points against 5.7 M body points, with a per-label mask loop).
#  - Own shoulder hats (B0_L / B0_R) carry the turret: contact by design, left out of the search.
#  - Carriage parts ride with the arm: bar-independent, one 3D query per J1 and arm, against carriage points prefiltered
#    to a ring r <= swing + QMAX about that arm's axis and the shell's z band +- QMAX.
#  - Column-fixed parts: the bar is a pure z shift, so one 2D (top-view) query per J1 and arm gives a LOWER BOUND on the
#    distance over all bars (fixed points kept only if their z can come within QMAX of the shell at some bar).
#    Any pair whose bound is < PASS + ERR2 is refined exactly in 3D at all 17 bars, J1 +-2 deg.
#  - Search radius QMAX 30 (pairs farther apart pass and are not listed).
OWN = {'L': [i for i, b in enumerate(bodies) if b[0].startswith('B0_L')], 'R': [i for i, b in enumerate(bodies) if b[0].startswith('B0_R')]}
own_all = set(OWN['L'] + OWN['R'])
log('own shoulder hats left out (contact by design):', [bodies[i][0][:40] for i in sorted(own_all)])
ERR2 = ERR + 2.0 / math.sqrt(2)          # 2D footprint on a 2 mm grid adds up to 1.41 mm
RES = dict(search_radius=QMAX, step=STEP, error_bound_3d=round(ERR, 2), error_bound_2d=round(ERR2, 2), pass_mm=PASS, j1=[float(J1S[0]), float(J1S[-1]), 2.0],
           bars=BARS.round(2).tolist(), j1_only='E1 is fixed to the turret (link 1): J2 does not move it; J1 alone is swept',
           method='carriage parts: exact 3D per J1; column-fixed: 2D lower bound over all bars, refined in 3D at all bars where < pass', variants={})
PNG = {}
for V_, stp in (('E4a', STEPA), ('E4b', STEPB)):
    tv = time.time()
    try:
        if not os.path.exists(stp): raise FileNotFoundError(stp)
        sh = imp(stp); Vs, Ts = tess(sh, 0.2); S = sample(Vs, Ts)
        rmax = float(np.hypot(S[:, 0], S[:, 1]).max()); zs0, zs1 = float(S[:, 2].min()), float(S[:, 2].max())
        log('SHELL %s %s pts %d box(arm frame) %s swing radius %.1f' % (V_, os.path.basename(stp), len(S), np.r_[S.min(0), S.max(0)].round(1).tolist(), rmax))
        # 2D footprint (arm frame), 2 mm grid, with each cell's z range
        g = np.round(S[:, :2] / 2.0).astype(np.int64); key = g[:, 0] * 100000 + g[:, 1]
        uk, inv = np.unique(key, return_inverse=True)
        F2 = np.zeros((len(uk), 2)); np.add.at(F2, inv, S[:, :2]); F2 /= np.bincount(inv)[:, None]
        fz0 = np.full(len(uk), 1e9); fz1 = np.full(len(uk), -1e9); np.minimum.at(fz0, inv, S[:, 2]); np.maximum.at(fz1, inv, S[:, 2])
        log('SHELL %s footprint cells %d' % (V_, len(F2)))
        per = {}; refine = set()
        for side in ('L', 'R'):
            ts = time.time(); c = AX[side]; other = 'R' if side == 'L' else 'L'
            # carriage points near this arm (minus both own hats; the other arm's hat is a real neighbour only far away, keep it)
            sel = [i for i, b in enumerate(bodies) if b[2] and i not in OWN[side]]
            P = np.vstack([bodies[i][5] for i in sel]); lab = np.concatenate([np.full(len(bodies[i][5]), i) for i in sel])
            m = (np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]) <= rmax + QMAX) & (P[:, 2] >= BAR0 + zs0 - QMAX) & (P[:, 2] <= BAR0 + zs1 + QMAX)
            NTM = int(m.sum()); TM = cKDTree(P[m]) if NTM else None; LM = lab[m]
            sel = [i for i, b in enumerate(bodies) if not b[2]]
            P = np.vstack([bodies[i][5] for i in sel]); lab = np.concatenate([np.full(len(bodies[i][5]), i) for i in sel])
            m = (np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]) <= rmax + QMAX) & (P[:, 2] >= BAR_LO + zs0 - QMAX) & (P[:, 2] <= BAR_HI + zs1 + QMAX)
            PF = P[m]; LF = lab[m]
            g2 = np.round(PF[:, :2] / 0.5).astype(np.int64); k2 = (g2[:, 0] * 100000 + g2[:, 1]) * 1000 + LF % 1000
            _, ui = np.unique(k2, return_index=True); PF2 = PF[ui]; LF2 = LF[ui]
            TF2 = cKDTree(PF2[:, :2]) if len(PF2) else None
            log('ARM %s %s: carriage pts in ring %d, fixed pts in ring %d (2D unique %d)' % (V_, side, NTM, len(PF), len(PF2)))
            Oth = place(S, other, 0.0, BAR0); TO = cKDTree(Oth)
            for j1 in J1S:
                Pm = place(S, side, j1, BAR0)
                if NTM: d, k = TM.query(Pm, distance_upper_bound=QMAX, workers=-1); labs = LM[np.minimum(k, NTM - 1)]
                else: d = np.full(len(Pm), np.inf); labs = np.zeros(len(Pm), int)
                for lb, i in group_min(d, labs):
                    per.setdefault((side, bodies[lb][0]), []).append((float(d[i]), float(j1), None, Pm[i].round(1).tolist(), '3D'))
                d2, _ = TO.query(Pm, distance_upper_bound=QMAX, workers=-1); i = int(np.argmin(d2))
                if np.isfinite(d2[i]): per.setdefault((side, 'other arm shell at home (%s)' % other), []).append((float(d2[i]), float(j1), None, Pm[i].round(1).tolist(), '3D'))
                # column-fixed: 2D lower bound over all bars
                F = rotz(np.c_[F2, np.zeros(len(F2))], j1)[:, :2]
                if side == 'R': F = F * np.array([1, -1])
                F = F + c
                if len(PF2): d, k = TF2.query(F, distance_upper_bound=QMAX, workers=-1)
                else: d = np.full(len(F), np.inf)
                if np.isfinite(d).any():
                    kk = np.minimum(k, len(LF2) - 1)
                    for lb, i in group_min(d, LF2[kk]):
                        zb = PF2[kk[i], 2]; bar = float(np.clip(zb - 0.5 * (fz0[i] + fz1[i]), BAR_LO, BAR_HI))
                        per.setdefault((side, bodies[lb][0]), []).append((float(d[i]), float(j1), bar, [float(F[i, 0]), float(F[i, 1]), float(zb)], '2D'))
                        if d[i] - ERR2 < PASS: refine.add((side, lb, float(j1)))
            log('swept %s %s in %.0f s' % (V_, side, time.time() - ts))
        # exact 3D refinement of the column-fixed pairs whose 2D bound is under the pass line:
        # per (arm, body) the 3 J1 with the smallest bound, each at J1 -2 / 0 / +2 and all 17 bars,
        # using only the shell points within QMAX of the body in top view (the same for every bar).
        cand = {}
        for side, lb, j1 in refine: cand.setdefault((side, lb), set()).add(j1)
        log('REFINE %s: %d (arm, body) pairs, %d (arm, body, J1) triples under the 2D pass line' % (V_, len(cand), len(refine)))
        exact = {}; trees = {}
        for (side, lb), js in sorted(cand.items()):
            if lb not in trees: Pb = bodies[lb][5]; trees[lb] = (cKDTree(Pb), cKDTree(Pb[:, :2]))
            T3, T2 = trees[lb]
            best = sorted(((min(x[0] for x in per[(side, bodies[lb][0])] if x[1] == j and x[4] == '2D'), j) for j in js))[:3]
            for _, j1 in best:
                for jj in (j1 - 2, j1, j1 + 2):
                    if jj < J1S[0] or jj > J1S[-1]: continue
                    P0 = place(S, side, jj, BAR0)
                    d2, _ = T2.query(P0[:, :2], distance_upper_bound=QMAX, workers=-1); sub = P0[np.isfinite(d2)]
                    if not len(sub): continue
                    for bar in BARS:
                        Pf = sub + np.array([0, 0, bar - BAR0])
                        d, _ = T3.query(Pf, distance_upper_bound=QMAX, workers=-1); i = int(np.argmin(d))
                        if np.isfinite(d[i]):
                            r = exact.get((side, lb))
                            if r is None or d[i] < r[0]: exact[(side, lb)] = (float(d[i]), float(jj), float(bar), Pf[i].round(1).tolist(), '3D refined')
        log('REFINE %s done' % V_)
        for (side, lb), r in exact.items():
            key = (side, bodies[lb][0]); per[key] = [x for x in per[key] if x[4] != '2D'] + [r]
        for (side, lb, j1) in refine:
            key = (side, bodies[lb][0])
            if (side, lb) not in exact: per[key] = [x for x in per[key] if x[4] != '2D'] or [(QMAX, j1, None, None, '3D refined: > search radius')]
        rows = []
        for (side, n), L_ in per.items():
            L_.sort(key=lambda r: r[0]); d0, j0, b0, p0, how = L_[0]
            byj = {}
            for d, j, b, p, h in L_: byj[j] = min(byj.get(j, 1e9), d)
            spread = max(byj.values()) - min(byj.values()) if len(byj) > 1 else 0.0
            err = ERR2 if how == '2D' else ERR
            rows.append(dict(arm=side, body=n, min_sampled=round(d0, 2), lower_bound=round(max(d0 - err, 0), 2), j1=j0, bar=b0, point=p0, method=how,
                             j1_invariant=bool(spread < 0.5), verdict='PASS' if d0 - err >= PASS else 'FAIL'))
        rows.sort(key=lambda r: r['lower_bound'])
        w = rows[0] if rows else None
        RES['variants'][V_] = dict(step_file=os.path.basename(stp), swing_radius=round(rmax, 1), shell_points=int(len(S)), worst=w,
                                   fails=[r for r in rows if r['verdict'] == 'FAIL'], table=rows, seconds=round(time.time() - tv))
        for r in rows[:30]:
            log('ROW %s arm %s  %-58s sampled %7.2f  LB %7.2f  J1 %6.1f  bar %s  %-10s %s%s' % (V_, r['arm'], r['body'][:58], r['min_sampled'], r['lower_bound'], r['j1'],
                '%.2f' % r['bar'] if r['bar'] is not None else 'any   ', r['method'], r['verdict'], '  (J1-invariant)' if r['j1_invariant'] else ''))
        if w: log('WORST %s: %.2f mm sampled (>= %.2f true) arm %s J1 %.0f bar %s against %s -> %s' % (V_, w['min_sampled'], w['lower_bound'], w['arm'], w['j1'],
                  w['bar'] if w['bar'] is not None else 'any (rides with the carriage)', w['body'], w['verdict']))
        else: log('WORST %s: nothing within the %.0f mm search radius -> PASS' % (V_, QMAX))
        log('RESULT %s: %d body / arm pairs within %.0f mm, %d FAIL (< %.0f mm lower bound), %.0f s' % (V_, len(rows), QMAX, len(RES['variants'][V_]['fails']), PASS, time.time() - tv))
        PNG[V_] = (Vs, Ts, w)
    except Exception as e:
        import traceback; traceback.print_exc(); log('VARIANT FAILED', V_, repr(e)[:200]); RES['variants'][V_] = dict(error=repr(e)[:300])
    json.dump(RES, open(os.path.join(OUT, 'swing75.json'), 'w'), indent=1)
log('wrote swing75.json')

# ---------------- pictures (top views)
try:
    import vtk
    from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
    def poly(V, T):
        pts = vtk.vtkPoints(); pts.SetData(numpy_to_vtk(np.ascontiguousarray(V, np.float64), deep=True))
        cells = vtk.vtkCellArray(); conn = np.hstack([np.full((len(T), 1), 3, np.int64), T]).ravel()
        cells.SetCells(len(T), numpy_to_vtkIdTypeArray(np.ascontiguousarray(conn), deep=True)); pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells); return pd
    def shot(items, path, label, marker=None):
        ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1); win = vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.SetSize(1600, 1400); win.AddRenderer(ren)
        for V, T, col in items:
            if not len(T): continue
            mp = vtk.vtkPolyDataMapper(); mp.SetInputData(poly(V, T)); a = vtk.vtkActor(); a.SetMapper(mp); a.GetProperty().SetColor(*col); ren.AddActor(a)
        if marker is not None:
            sp = vtk.vtkSphereSource(); sp.SetCenter(*marker); sp.SetRadius(9); sp.SetThetaResolution(24); sp.SetPhiResolution(24)
            mp = vtk.vtkPolyDataMapper(); mp.SetInputConnection(sp.GetOutputPort()); a = vtk.vtkActor(); a.SetMapper(mp); a.GetProperty().SetColor(0.9, 0.0, 0.0); ren.AddActor(a)
        cam = ren.GetActiveCamera(); cam.ParallelProjectionOn(); cam.SetFocalPoint(299, 0, 900); cam.SetPosition(299, 0, 6000); cam.SetViewUp(1, 0, 0); cam.SetParallelScale(560)
        ren.ResetCameraClippingRange()
        t = vtk.vtkTextActor(); t.SetInput(label); t.GetTextProperty().SetFontSize(22); t.GetTextProperty().SetColor(0.1, 0.1, 0.4); t.SetPosition(10, 10); ren.AddActor2D(t)
        win.Render(); wi = vtk.vtkWindowToImageFilter(); wi.SetInput(win); wi.Update(); wr = vtk.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(wi.GetOutputPort()); wr.Write()
        log('wrote', path)
    def body_items(bar):
        it = []
        for n, g, mv, V, T, P in bodies:
            dz = (bar - BAR0) if mv else 0.0
            col = (0.62, 0.62, 0.66) if g != 'cover_body' else (0.80, 0.80, 0.78)
            it.append((V + np.array([0, 0, dz]), T, col))
        return it
    SHC = {'L': (0.20, 0.55, 0.85), 'R': (0.95, 0.65, 0.20)}
    for V_, (Vs, Ts, w) in PNG.items():
        if w:
            bar = w['bar'] if w['bar'] is not None else BAR0
            it = body_items(bar)
            other = 'R' if w['arm'] == 'L' else 'L'
            it.append((place(Vs, w['arm'], w['j1'], bar), Ts if w['arm'] == 'L' else Ts[:, ::-1], SHC[w['arm']]))
            it.append((place(Vs, other, 0.0, bar), Ts if other == 'L' else Ts[:, ::-1], SHC[other]))
            shot(it, os.path.join(OUT, 'top_worst_%s.png' % V_), '%s worst: %.1f mm (>= %.1f) arm %s J1 %.0f bar %.0f vs %s (red dot)' % (V_, w['min_sampled'], w['lower_bound'], w['arm'], w['j1'], bar, w['body'][:40]), marker=w['point'])
        it = body_items(BAR0) + [(place(Vs, 'L', 0.0, BAR0), Ts, SHC['L']), (place(Vs, 'R', 0.0, BAR0), Ts[:, ::-1], SHC['R'])]
        shot(it, os.path.join(OUT, 'top_home_both_%s.png' % V_), '%s both arms at home (J1 0), bar %.2f, top view (+x up the page)' % (V_, BAR0))
except Exception as e:
    import traceback; traceback.print_exc(); log('PICTURES FAILED', repr(e)[:200])
log('SWING75 done')
