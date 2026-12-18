"""Job 74: sweep the E4 turret + shoulder shell (concept73.py body E1, link 1) against the robot body, both arms, both shoulder variants.

Usage (from cad/v2_arm/arm_covers):
    xvfb-run -a python3 -u swing74.py <out dir> <E1 step a> <E1 step b> <sbB inputs dir> <body dir>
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
Outputs: <out>/swing74.json (full table), <out>/swing74.log lines printed here, pictures <out>/top_worst_E4a.png, top_worst_E4b.png,
  top_home_both_E4a.png, top_home_both_E4b.png."""
import os, sys, json, time, glob, math
import numpy as np
import cadquery as cq
from scipy.spatial import cKDTree
T0 = time.time()
def log(*a): print('[%5.0fs]' % (time.time() - T0), *a, flush=True)
OUT, STEPA, STEPB, SBB, BODY = sys.argv[1:6]; os.makedirs(OUT, exist_ok=True)
STEP = float(os.environ.get('STEP74', 2.0)); ERR = 2 * STEP / math.sqrt(3); PASS = 10.0
BAR0, BAR_LO, BAR_HI = 784.45, 384.45, 1184.45
BARS = np.arange(BAR_LO, BAR_HI + 0.01, 50.0)
J1S = np.arange(-90.0, 155.01, 2.0)
AX = {'L': np.array([299.0, 238.0]), 'R': np.array([299.0, -238.0])}
RCLIP = 330.0                      # body points kept within this horizontal radius of either turret axis
QMAX = float(os.environ.get('QMAX74', 60.0))   # nearest-point search radius: pairs farther apart than this are not listed (they pass)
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
mount = {'L': [i for i, b in enumerate(bodies) if b[0].startswith('B0_L')], 'R': [i for i, b in enumerate(bodies) if b[0].startswith('B0_R')]}
def tree(sel):
    idx = [i for i in sel]; P = np.vstack([bodies[i][5] for i in idx]); lab = np.concatenate([np.full(len(bodies[i][5]), i) for i in idx])
    return cKDTree(P), lab
mov_all = [i for i, b in enumerate(bodies) if b[2]]; fix_all = [i for i, b in enumerate(bodies) if not b[2]]
TM, LM = tree(mov_all); TF, LF = tree(fix_all)
log('trees: carriage %d pts, fixed %d pts' % (TM.n, TF.n))

def rotz(P, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return P @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]).T
def place(Parm, side, j1, bar):
    """arm-frame points posed by J1 -> robot frame"""
    P = rotz(Parm, j1)
    if side == 'R': P = P * np.array([1, -1, 1])
    return P + np.array([AX[side][0], AX[side][1], bar])

RES = dict(search_radius=QMAX, step=STEP, error_bound=round(ERR, 2), pass_mm=PASS, j1=[float(J1S[0]), float(J1S[-1]), 2.0], bars=BARS.round(2).tolist(),
           j1_only='E1 is fixed to the turret (link 1): J2 does not move it; J1 alone is swept', variants={})
PNG = {}
for V_, stp in (('E4a', STEPA), ('E4b', STEPB)):
    try:
        if not os.path.exists(stp): raise FileNotFoundError(stp)
        sh = imp(stp); Vs, Ts = tess(sh, 0.2); S = sample(Vs, Ts); log('SHELL %s %s pts %d box(arm frame) %s' % (V_, os.path.basename(stp), len(S), np.r_[S.min(0), S.max(0)].round(1).tolist()))
        rmax = float(np.hypot(S[:, 0], S[:, 1]).max()); log('SHELL %s swing radius about the turret axis %.1f mm' % (V_, rmax))
        per = {}                       # (side, body name) -> list of (d, j1, bar, point)
        worst = None
        for side in ('L', 'R'):
            other = 'R' if side == 'L' else 'L'
            Oth = place(S, other, 0.0, BAR0); TO = cKDTree(Oth)
            for j1 in J1S:
                Pm = place(S, side, j1, BAR0)                                  # against carriage-riding parts and the other arm: bar-independent
                d, k = TM.query(Pm, distance_upper_bound=QMAX, workers=-1)
                for lab in np.unique(LM[k[np.isfinite(d)]]):
                    m = np.isfinite(d) & (LM[np.minimum(k, len(LM) - 1)] == lab); i = np.argmin(np.where(m, d, np.inf))
                    per.setdefault((side, bodies[lab][0]), []).append((float(d[i]), float(j1), None, Pm[i].round(1).tolist()))
                d2, _ = TO.query(Pm, distance_upper_bound=QMAX, workers=-1); i = int(np.argmin(d2))
                if np.isfinite(d2[i]): per.setdefault((side, 'other arm shell at home (%s)' % other), []).append((float(d2[i]), float(j1), None, Pm[i].round(1).tolist()))
                for bar in BARS:                                               # against column-fixed parts
                    Pf = Pm + np.array([0, 0, bar - BAR0])
                    d, k = TF.query(Pf, distance_upper_bound=QMAX, workers=-1)
                    if not np.isfinite(d).any(): continue
                    i = int(np.argmin(d)); lab = LF[k[i]]
                    per.setdefault((side, bodies[lab][0]), []).append((float(d[i]), float(j1), float(bar), Pf[i].round(1).tolist()))
            log('swept', V_, side)
        rows = []
        for (side, n), L_ in per.items():
            L_.sort(key=lambda r: r[0]); d0, j0, b0, p0 = L_[0]
            byj = {}
            for d, j, b, p in L_: byj[j] = min(byj.get(j, 1e9), d)
            spread = max(byj.values()) - min(byj.values()) if len(byj) > 1 else 0.0
            own = (n.startswith('B0_L') and side == 'L') or (n.startswith('B0_R') and side == 'R')
            rows.append(dict(arm=side, body=n, min_sampled=round(d0, 2), lower_bound=round(max(d0 - ERR, 0), 2), j1=j0, bar=b0, point=p0,
                             j1_invariant=bool(spread < 0.5), own_mount=own,
                             verdict='own mount (contact by design)' if own else ('PASS' if d0 - ERR >= PASS else 'FAIL')))
        rows.sort(key=lambda r: r['min_sampled'])
        judged = [r for r in rows if not r['own_mount']]
        w = judged[0] if judged else None
        RES['variants'][V_] = dict(step_file=os.path.basename(stp), swing_radius=round(rmax, 1), shell_points=int(len(S)), worst=w,
                                   fails=[r for r in judged if r['verdict'] == 'FAIL'], table=rows)
        for r in rows[:25]:
            log('ROW %s arm %s  %-58s sampled %7.2f  LB %7.2f  J1 %6.1f  bar %s  %s%s' % (V_, r['arm'], r['body'][:58], r['min_sampled'], r['lower_bound'], r['j1'],
                '%.2f' % r['bar'] if r['bar'] is not None else 'any   ', r['verdict'], '  (J1-invariant)' if r['j1_invariant'] else ''))
        if w: log('WORST %s: %.2f mm sampled (>= %.2f true) arm %s J1 %.0f bar %s against %s -> %s' % (V_, w['min_sampled'], w['lower_bound'], w['arm'], w['j1'],
                  w['bar'] if w['bar'] is not None else 'any (rides with the carriage)', w['body'], w['verdict']))
        log('RESULT %s: %d body / arm pairs within the search radius, %d FAIL (< %.0f mm lower bound), own-mount rows %d' % (V_, len(judged), len(RES['variants'][V_]['fails']), PASS, len(rows) - len(judged)))
        PNG[V_] = (Vs, Ts, w)
    except Exception as e:
        import traceback; traceback.print_exc(); log('VARIANT FAILED', V_, repr(e)[:200]); RES['variants'][V_] = dict(error=repr(e)[:300])
json.dump(RES, open(os.path.join(OUT, 'swing74.json'), 'w'), indent=1)
log('wrote swing74.json')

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
log('SWING74 done')
