"""views74.py: pictures of concept E5 (concept74.py, job 76), one run per shoulder variant = views73.py (ran in job 73) with:
  colours      scheme H: each cover body in the colour concept74.json gives it (dark grey #3E3F42 shells, black #151516 wrist head + gripper collar,
               light grey #B8BBBE the two shoulder hub cap discs); lighting as jobs 72 / 73 (camera light + fill light)
  keeper       the arm file's wrist keeper 'KP_J5' is NOT drawn; the rev A keeper KP_J5A_L.step (cad/v2_arm_r14/out/kp_j5_A, link 4) is drawn instead
  close-ups    variant a: only the shoulder close-ups (identical elsewhere to b): 16 pictures; variant b: all 20 (same names as job 73)
Arm metal grey / motors black, gripper grey, the fixed tray ONE grey context body. The concept draws no cover screws: a grey dot on a cover is arm hardware.
Run: xvfb-run -a python3 -u views74.py <src out/concept74/E5b> <dst folder>   (must sit in cad/v2_arm/arm_covers)"""
import os, sys, time, json, math
import numpy as np
import vtk
HERE = os.path.dirname(os.path.abspath(__file__)); src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
ARM = os.environ.get('ARM74') or os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'arm_v2b.py')); LOOPS = os.path.join(os.path.dirname(ARM), 'out_loops')
KEEPER = os.path.normpath(os.path.join(os.path.dirname(ARM), 'out', 'kp_j5_A', 'KP_J5A_L.step'))
ALT_LT = os.path.normpath(os.path.join(HERE, '..', '..', 'assembly', 'onshape_param', 'armv2p', 'ref', 'loops_fbfa5453', 'LT_L.step'))
os.environ['LIB'] = '1'; g = {'__file__': ARM, '__name__': 'arm_lib'}; t0 = time.time()
try: exec(compile(open(ARM).read(), ARM, 'exec'), g)
except SystemExit: pass
cq = g['cq']; P = g['P']; posed_one = g['posed_one']; AXES = g['AXES']; GRIP_REAL = g['GRIP_REAL']; box = g['box']; cyl = g['cyl']; prof = g['prof']
print('arm loaded', round(time.time() - t0), 's', flush=True)
COL = dict(screw=(0.25, 0.25, 0.27), bracket=(0.55, 0.57, 0.6), motor=(0.16, 0.16, 0.18), rotor=(0.35, 0.35, 0.38), proxy=(0.62, 0.63, 0.65),
           bought=(0.8, 0.62, 0.35), spring=(0.55, 0.62, 0.2), print=(0.22, 0.22, 0.24))
WHITE = (0.95, 0.95, 0.93); LOOPC = (0.85, 0.3, 0.25); CTX = (0.80, 0.81, 0.83)
imp = lambda p: cq.importers.importStep(p).val()
RES = json.load(open(os.path.join(src, 'concept74.json'))); CONCEPT = RES.get('concept', '?'); VAR = RES.get('shoulder', 'a')
hexrgb = lambda h: tuple(int(h.lstrip('#')[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
cv = {}
for row in RES['parts']:
    p = os.path.join(src, row['name'] + '.step')
    if os.path.exists(p): cv[row['name']] = (imp(p), int(row['link']), hexrgb(row.get('hex', '#F2F2ED'))); print('cover', row['name'], row.get('colour'), row.get('hex'), flush=True)
    else: print('MISSING', row['name'], flush=True)
print('concept', CONCEPT, 'covers loaded', sorted(cv), flush=True)
EXTRA = []
for f, li in ((ALT_LT if os.path.exists(ALT_LT) else os.path.join(LOOPS, 'LT_L.step'), 0), (os.path.join(LOOPS, 'LD_L.step'), 1)):
    if os.path.exists(f): EXTRA.append((imp(f), li))
    else: print('EXTRA MISSING', f, flush=True)
KP_A = None
try: KP_A = imp(KEEPER) if os.path.exists(KEEPER) else None
except Exception as e: print('keeper rev A import failed:', repr(e)[:100], flush=True)
print('keeper rev A', KEEPER, 'drawn on link 4' if KP_A is not None else 'MISSING (the arm file keeper is not drawn either)', flush=True)
def poly(shape, tol=0.3):
    vs, ts = shape.tessellate(tol)
    pts = vtk.vtkPoints(); pts.SetNumberOfPoints(len(vs))
    for i, v in enumerate(vs): pts.SetPoint(i, v.x, v.y, v.z)
    cells = vtk.vtkCellArray()
    for a, b, c in ts:
        cells.InsertNextCell(3); cells.InsertCellPoint(a); cells.InsertCellPoint(b); cells.InsertCellPoint(c)
    pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells); return pd
def metal_items(q, cam=False):
    """cam=True: job 68's item list (tray STEP, no context body), used only to place the ALL_home camera exactly as in job 68"""
    COVER_PD.clear()                  # every scene builds its metal items first, then its cover items: ids of freed polydata from older scenes never mark metal see-through
    it = []
    for k, (s_, li, kind) in P.items():
        if k == 'GRIP' or kind in ('capenv', 'cover') or k.startswith('h_CVsk') or k == 'KP_J5': continue      # KP_J5: superseded by rev A (drawn from its STEP below)      # 'cover' = old cover placeholders in the arm file, if any
        try: it.append((poly(posed_one(s_, li, q)), COL.get(kind, COL['bracket'])))
        except Exception as e: print('skip', k, repr(e), flush=True)
    if KP_A is not None: it.append((poly(posed_one(KP_A, 4, q), 0.1), COL['print']))
    try: it.append((poly(posed_one(GRIP_REAL, 6, q), 0.5), COL['proxy']))
    except Exception as e: print('skip gripper', repr(e), flush=True)
    ctx = [] if cam else tray_ctx_items()
    for s_, li in EXTRA:
        if li == 0 and ctx: continue                       # the grey context tray replaces the tray STEP
        it.append((poly(posed_one(s_, li, q)), CTX))        # job 69: one grey (was red)
    return it + ctx
def screw_items(q):
    it = []
    for s in RES.get('screws', []):
        if not s.get('draw') or not s.get('sg'): continue
        try:
            h_ = cq.Solid.makeCylinder(3.45, 1.65, cq.Vector(s['x'], s['y'], s['z']), cq.Vector(0, s['sg'], 0)); it.append((poly(posed_one(h_, int(s['link']), q), 0.05), COL['screw']))
        except Exception as e: print('skip screw', repr(e), flush=True)
    return it
COVER_PD = set()
def cover_items(q, tol=0.1):
    out = []
    for nm, (s_, li, col) in cv.items():
        pd = poly(posed_one(s_, li, q), tol); COVER_PD.add(id(pd)); out.append((pd, col))
    return out + screw_items(q)
def scene(items, size=(1800, 1200), alpha=1.0):
    """alpha < 1: the cover items are drawn see-through, everything else solid"""
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1)
    for pd, col in items:
        nrm = vtk.vtkPolyDataNormals(); nrm.SetInputData(pd); nrm.SetFeatureAngle(40.0); nrm.SplittingOn(); nrm.ConsistencyOn()
        mp = vtk.vtkPolyDataMapper(); mp.SetInputConnection(nrm.GetOutputPort()); mp.ScalarVisibilityOff()
        ac = vtk.vtkActor(); ac.SetMapper(mp); pr = ac.GetProperty(); pr.SetColor(*col); pr.SetAmbient(0.25); pr.SetDiffuse(0.75); pr.SetSpecular(0.05)
        if alpha < 1.0 and id(pd) in COVER_PD: pr.SetOpacity(alpha)
        ren.AddActor(ac)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetSize(*size)
    if alpha < 1.0:
        try: w.SetAlphaBitPlanes(1); w.SetMultiSamples(0); ren.SetUseDepthPeeling(1); ren.SetMaximumNumberOfPeels(12); ren.SetOcclusionRatio(0.0)
        except Exception as e: print('depth peeling not set (see-through covers may sort badly):', repr(e)[:80], flush=True)
    w.AddRenderer(ren); return ren, w
def shot(sc, d, path, focal, scale):
    ren, w = sc; cam = ren.GetActiveCamera(); cam.ParallelProjectionOn(); f = np.array(focal, float); d = np.asarray(d, float); d = d / np.linalg.norm(d)
    cam.SetFocalPoint(*f); cam.SetPosition(*(f + 3000.0 * d)); cam.SetViewUp(*((0, 1, 0) if abs(d[2]) > 0.99 else (0, 0, 1))); cam.SetParallelScale(float(scale)); ren.ResetCameraClippingRange()
    ren.RemoveAllLights(); lt = vtk.vtkLight(); lt.SetLightTypeToCameraLight(); lt.SetPosition(0.3, 0.6, 1.0); lt.SetIntensity(0.8); ren.AddLight(lt)
    l2 = vtk.vtkLight(); l2.SetLightTypeToCameraLight(); l2.SetPosition(-0.8, -0.2, 0.6); l2.SetIntensity(0.45); ren.AddLight(l2)      # fill light (job 70: white faces turned away from the one light read as dark grey metal)
    w.Render(); wi = vtk.vtkWindowToImageFilter(); wi.SetInput(w); wi.ReadFrontBufferOff(); wi.Update()
    wr = vtk.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(wi.GetOutputPort()); wr.Write(); print('wrote', os.path.basename(path), flush=True)
def bounds(items):
    b = np.array([pd.GetBounds() for pd, _ in items]); lo = np.array([b[:, 0].min(), b[:, 2].min(), b[:, 4].min()]); hi = np.array([b[:, 1].max(), b[:, 3].max(), b[:, 5].max()])
    return (lo + hi) / 2.0, float(np.linalg.norm(hi - lo))
def step(name, fn):
    try: fn(); print('STEP ok', name, round(time.time() - t0), 's', flush=True)
    except Exception:
        import traceback; traceback.print_exc(); print('STEP FAILED', name, flush=True)
def tray_context():
    """the fixed tray as its owner described it 12-17 (context only): floor r 90..144.5; rear / body-side channel 122..302 deg with walls to z 51 and a lid to z 53.4
    (outer edge rolled R 8 over the wall); front / outer half: outer rim dropped to a low lip at z 30"""
    ring = lambda r0, r1, z0, z1: cyl(2 * r1, (0, 0, z0), (0, 0, z1)).cut(cyl(2 * r0, (0, 0, z0 - 1), (0, 0, z1 + 1)))
    wedge = prof('XY', [(0.0, 0.0)] + [(400.0 * math.cos(math.radians(a)), 400.0 * math.sin(math.radians(a))) for a in range(122, 303, 20)], 0.0, 100.0)
    out = [ring(90.0, 144.5, 22.0, 24.5)]
    try: out.append(ring(142.0, 144.5, 24.5, 30.0).cut(wedge))                                    # low front lip
    except Exception as e: print('tray context: front lip skipped', repr(e)[:80], flush=True)
    try: out.append(ring(142.0, 144.5, 24.5, 51.0).intersect(wedge)); out.append(ring(90.0, 92.5, 24.5, 51.0).intersect(wedge))   # channel walls
    except Exception as e: print('tray context: channel walls skipped', repr(e)[:80], flush=True)
    try:
        lid = cyl(2 * 147.0, (0, 0, 43.0), (0, 0, 53.4))
        try:
            l2 = cq.Workplane('XY').add(lid).faces('>Z').edges().fillet(8.0).val()
            if l2.isValid(): lid = l2
        except Exception as e: print('tray context: lid edge left square', repr(e)[:80], flush=True)
        lid = lid.cut(cyl(2 * 144.5, (0, 0, 42.0), (0, 0, 51.0))).cut(cyl(2 * 93.0, (0, 0, 42.0), (0, 0, 60.0))).intersect(wedge); out.append(lid)
    except Exception as e: print('tray context: lid skipped', repr(e)[:80], flush=True)
    return [(poly(s_, 0.2), CTX) for s_ in out]
_CTX = None
def tray_ctx_items():
    global _CTX
    if _CTX is None:
        _CTX = []
        if os.environ.get('TRAYCTX', '1') != '0':
            try: _CTX = tray_context(); print('tray context built (owner part, one grey, in every picture):', len(_CTX), 'bodies', flush=True)
            except Exception as e: print('tray context failed, present tray STEP drawn grey instead:', repr(e)[:100], flush=True); _CTX = []
    return _CTX
VIEWS = dict(iso_front=(1, -1.3, 0.8), iso_out=(0.9, 1.3, 0.7), side_out=(0, 1, 0), top=(0, 0, 1), iso_rear=(-1, -1.2, 0.7), iso_in=(0.9, -1.3, 0.7), iso_in_high=(0.9, -1.3, 1.7))
def world(pt, li, q):
    """a home-pose point of link li at pose q (numpy, the arm's own AXES)"""
    p = np.array(pt, float)
    for j in sorted(q, reverse=True):
        if q[j] and li >= j:
            c, a = np.array(AXES[j][0], float), np.array(AXES[j][1], float); a = a / np.linalg.norm(a); t = math.radians(q[j]); v = p - c
            p = c + v * math.cos(t) + np.cross(a, v) * math.sin(t) + a * (a @ v) * (1 - math.cos(t))
    return p
X3, Z3, X4, Z4 = (float(g[k]) for k in ('X3', 'Z3', 'X4', 'Z4'))
HOME = {}; REACH = {2: 60.0, 3: -80.0, 4: 20.0, 5: 30.0}; _pk = [float(v) for v in (os.environ.get('PARK') or '186,-167,85').split(',')]; PARK = {2: _pk[0], 3: _pk[1], 4: _pk[2]}; print('park pose drawn: shoulder %g, elbow %g, wrist pitch %g' % tuple(_pk), flush=True)
def s_all(alpha, tag):
    met = metal_items(HOME); cov = cover_items(HOME); c, dg = bounds(met + cov); sc = scene(met + cov, (1800, 1200), alpha)
    for vn in ('iso_front', 'iso_out', 'side_out', 'top') + (('iso_rear',) if not tag else ()): shot(sc, VIEWS[vn], os.path.join(dst, 'ALL_home_%s%s.png' % (vn, tag)), c, dg * 0.36)
    print('camera ALL_home%s centre' % tag, np.round(c, 1), 'scale', round(dg * 0.36, 1), flush=True)
def s_pose(name, q, view='iso_out'):
    met = metal_items(q); cov = cover_items(q); c, dg = bounds(met + cov); sc = scene(met + cov, (1800, 1200))
    shot(sc, VIEWS[view], os.path.join(dst, name + '.png'), c, dg * 0.36); print('camera', name, 'pose', q, 'centre', np.round(c, 1), 'scale', round(dg * 0.36, 1), flush=True)
def s_close():
    sc = scene(metal_items(HOME) + cover_items(HOME), (2000, 1500))
    lst = (('shoulder', 'iso_out', (10.0, -15.0, 140.0), 200.0), ('shoulder', 'iso_rear', (10.0, -15.0, 140.0), 200.0), ('elbow', 'iso_out', (X3 + 5.0, -5.0, Z3 + 50.0), 180.0),
                           ('wrist', 'iso_out', (X4 + 85.0, 2.0, Z4), 170.0), ('wrist', 'iso_in', (X4 + 85.0, 2.0, Z4), 170.0),
                           ('shoulder', 'iso_in', (-20.0, -50.0, 170.0), 230.0), ('gripper', 'iso_out', (X4 + 180.0, 0.0, Z4), 130.0), ('shoulder', 'iso_in_high', (-30.0, -50.0, 165.0), 230.0))
    for nm, vn, c, sca in lst:
        if VAR == 'a' and nm != 'shoulder': continue           # identical to variant b
        shot(sc, VIEWS[vn], os.path.join(dst, 'CLOSE_%s_%s.png' % (nm, vn)), np.array(c), sca); print('camera CLOSE_%s_%s' % (nm, vn), 'centre', c, 'scale', sca, flush=True)
step('whole arm, home', lambda: s_all(1.0, '')); step('whole arm, home, covers see-through', lambda: s_all(0.35, '_xray'))
step('reach pose', lambda: s_pose('POSE_reach_iso_out', REACH)); step('park pose', lambda: s_pose('POSE_park_iso_out', PARK)); step('shoulder up', lambda: s_pose('POSE_shoulder_up_iso_rear', {2: 120.0}, 'iso_rear')); step('close-ups', s_close)
n = len([f for f in os.listdir(dst) if f.endswith('.png')])
NEXP = 20 if VAR == 'b' else 16
print('VIEWS74', CONCEPT, 'done', n, 'png (%d expected)' % NEXP, round(time.time() - t0), 's', flush=True)
sys.exit(0 if n >= NEXP else 3)
