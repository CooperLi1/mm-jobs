"""Job 64 pictures = views59.py + (1) the tray LID (LTLID_L.step, light grey) and its bosses in the scene, (2) step rear_close: rear close-ups of the shoulder at home and at
yaw -90 / +90 / 155 with the camera turning WITH the yoke (same view of the rear at every yaw). Lines marked job 64 are new and never ran: crashes may be fixed freely.
Job 59 pictures = viewsshield.py of job 57 with (1) the NEW loop tray LT_rim_L.step (rim all round) in the scene when it is in the checkout, (2) extra shoulder close-ups: four low
side views at home and the eight CLOSE views at three shoulder-yaw angles (the base turns over the fixed tray). Lines marked job 59 are new and never ran: crashes may be fixed freely.
Below: the job 52 text. Job 52 pictures (views50.py of job 50 + frame fit for the whole-arm pose pictures and the single parts; no CV4_top: the wrist has 4 parts from rev 14), with plain VTK (no render package needed): the arm with every cover STEP of <src> on its link, at home / park / reach,
close-ups per link group, and each part alone. Also writes two meshes for local pictures later: covers_home.stl and arm_home.stl.
The fit code is NEW in job 52 and never ran (the rest ran in job 50): crashes here may be fixed freely; this script builds no cover and gates nothing.
Run: xvfb-run -a python3 -u views52.py <src out/soap> <dst folder>   (must sit in cad/v2_arm/arm_covers, like soap_all.py)"""
import os, sys, time
import numpy as np
import vtk
HERE = os.path.dirname(os.path.abspath(__file__)); src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
ARM = os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'arm_v2b.py')); LOOPS = os.path.join(os.path.dirname(ARM), 'out_loops')
ALT_LT = os.path.normpath(os.path.join(HERE, '..', '..', 'assembly', 'onshape_param', 'armv2p', 'ref', 'loops_fbfa5453', 'LT_L.step'))
NEW_LT = os.path.normpath(os.path.join(HERE, '..', '..', 'assembly', 'onshape_param', 'armv2p', 'out', 'LT_rim_L.step'))   # job 59: the tray with the rim all round
os.environ['LIB'] = '1'; g = {'__file__': ARM, '__name__': 'arm_lib'}; t0 = time.time()
try: exec(compile(open(ARM).read(), ARM, 'exec'), g)
except SystemExit: pass
cq = g['cq']; P = g['P']; posed_one = g['posed_one']; GRIP_REAL = g['GRIP_REAL']
print('arm loaded', round(time.time() - t0), 's', flush=True)
COVERS = dict(CV1_hub=1, CV1_front=1, CV1_rear=1, CV1_cheek=1, CV2_in=2, CV2_out=2, CV2_knuckle_shield=2, CV3_in=3, CV3_out=3, CV4_in=4, CV4_out=4, CV5_L=5, CV5_R=5)
GROUPS = dict(shoulder=('CV1_hub', 'CV1_front', 'CV1_rear', 'CV1_cheek'), upperarm=('CV2_in', 'CV2_out', 'CV2_knuckle_shield'), forearm=('CV3_in', 'CV3_out'),
              wrist=('CV4_in', 'CV4_out', 'CV5_L', 'CV5_R'))
COL = dict(screw=(0.25, 0.25, 0.27), bracket=(0.55, 0.57, 0.6), motor=(0.16, 0.16, 0.18), rotor=(0.35, 0.35, 0.38), proxy=(0.62, 0.66, 0.72),
           bought=(0.8, 0.62, 0.35), spring=(0.55, 0.62, 0.2), print=(0.22, 0.22, 0.24))
WHITE = (0.95, 0.95, 0.93); LOOPC = (0.85, 0.3, 0.25); LIDC = (0.78, 0.8, 0.84)
LIDD = os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'out', 'lt_lid'))   # job 64
imp = lambda p: cq.importers.importStep(p).val()
cv = {}
for nm, li in COVERS.items():
    p = os.path.join(src, nm + '.step')
    if os.path.exists(p): cv[nm] = (imp(p), li)
    else: print('MISSING', nm, flush=True)
EXTRA = []
_lt = NEW_LT if os.path.exists(NEW_LT) else (ALT_LT if os.path.exists(ALT_LT) else os.path.join(LOOPS, 'LT_L.step')); print('TRAY in the scene:', _lt, '| NEW rim tray' if _lt == NEW_LT else '| OLD tray', flush=True)   # job 59
for f, li in ((_lt, 0), (os.path.join(LOOPS, 'LD_L.step'), 1)):
    if os.path.exists(f): EXTRA.append((imp(f), li, LOOPC))
for f in ('LTLID_L.step', 'LTBOSS_L.step'):                       # job 64: the tray lid (r2) and its bosses, link 0
    if os.path.exists(os.path.join(LIDD, f)): EXTRA.append((imp(os.path.join(LIDD, f)), 0, LIDC)); print('LID in the scene:', f, flush=True)
    else: print('MISSING', f, '(the pictures are WITHOUT the tray lid)', flush=True)
def poly(shape, tol=0.3):
    vs, ts = shape.tessellate(tol)
    pts = vtk.vtkPoints(); pts.SetNumberOfPoints(len(vs))
    for i, v in enumerate(vs): pts.SetPoint(i, v.x, v.y, v.z)
    cells = vtk.vtkCellArray()
    for a, b, c in ts:
        cells.InsertNextCell(3); cells.InsertCellPoint(a); cells.InsertCellPoint(b); cells.InsertCellPoint(c)
    pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells); return pd
def metal_items(q):
    it = []
    for k, (s_, li, kind) in P.items():
        if k == 'GRIP' or kind == 'capenv' or k.startswith('h_CVsk'): continue
        try: it.append((poly(posed_one(s_, li, q)), COL.get(kind, COL['bracket'])))
        except Exception as e: print('skip', k, repr(e), flush=True)
    try: it.append((poly(posed_one(GRIP_REAL, 6, q), 0.5), COL['proxy']))
    except Exception as e: print('skip gripper', repr(e), flush=True)
    for s_, li, col in EXTRA: it.append((poly(posed_one(s_, li, q)), col))
    return it
def cover_items(q, names=None, tol=0.1): return [(poly(posed_one(s_, li, q), tol), WHITE) for nm, (s_, li) in cv.items() if names is None or nm in names]
def scene(items, size=(1800, 1200)):
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1)
    for pd, col in items:
        nrm = vtk.vtkPolyDataNormals(); nrm.SetInputData(pd); nrm.SetFeatureAngle(40.0); nrm.SplittingOn(); nrm.ConsistencyOn()
        mp = vtk.vtkPolyDataMapper(); mp.SetInputConnection(nrm.GetOutputPort()); mp.ScalarVisibilityOff()
        ac = vtk.vtkActor(); ac.SetMapper(mp); pr = ac.GetProperty(); pr.SetColor(*col); pr.SetAmbient(0.25); pr.SetDiffuse(0.75); pr.SetSpecular(0.05)
        ren.AddActor(ac)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetSize(*size); w.AddRenderer(ren); return ren, w
def shot(sc, d, path, focal, scale):
    ren, w = sc; cam = ren.GetActiveCamera(); cam.ParallelProjectionOn(); f = np.array(focal, float); d = np.asarray(d, float); d = d / np.linalg.norm(d)
    cam.SetFocalPoint(*f); cam.SetPosition(*(f + 3000.0 * d)); cam.SetViewUp(0, 0, 1); cam.SetParallelScale(float(scale)); ren.ResetCameraClippingRange()
    ren.RemoveAllLights(); lt = vtk.vtkLight(); lt.SetLightTypeToCameraLight(); lt.SetPosition(0.3, 0.6, 1.0); ren.AddLight(lt)
    w.Render(); wi = vtk.vtkWindowToImageFilter(); wi.SetInput(w); wi.ReadFrontBufferOff(); wi.Update()
    wr = vtk.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(wi.GetOutputPort()); wr.Write(); print('wrote', os.path.basename(path), flush=True)
def bounds(items):
    b = np.array([pd.GetBounds() for pd, _ in items]); lo = np.array([b[:, 0].min(), b[:, 2].min(), b[:, 4].min()]); hi = np.array([b[:, 1].max(), b[:, 3].max(), b[:, 5].max()])
    return (lo + hi) / 2.0, float(np.linalg.norm(hi - lo))
def fit(items, d, size=(1800, 1200), margin=1.08):
    """parallel scale (half the picture height) that holds every item's bounding box for view direction d, and the box centre: nothing is cropped"""
    b = np.array([pd.GetBounds() for pd, _ in items]); lo = np.array([b[:, 0].min(), b[:, 2].min(), b[:, 4].min()]); hi = np.array([b[:, 1].max(), b[:, 3].max(), b[:, 5].max()])
    d = np.asarray(d, float); d = d / np.linalg.norm(d); up = np.array([0.0, 0.0, 1.0]); rt = np.cross(up, d); rt = rt / np.linalg.norm(rt); up2 = np.cross(d, rt)
    C = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]) - (lo + hi) / 2.0
    return (lo + hi) / 2.0, float(max(np.abs(C @ up2).max(), np.abs(C @ rt).max() * size[1] / size[0]) * margin)
def write_stl(items, path):
    ap = vtk.vtkAppendPolyData()
    for pd, _ in items: ap.AddInputData(pd)
    ap.Update(); wr = vtk.vtkSTLWriter(); wr.SetFileTypeToBinary(); wr.SetFileName(path); wr.SetInputData(ap.GetOutput()); wr.Write()
    print('wrote', os.path.basename(path), os.path.getsize(path), 'bytes', flush=True)
def step(name, fn):
    try: fn(); print('STEP ok', name, round(time.time() - t0), 's', flush=True)
    except Exception:
        import traceback; traceback.print_exc(); print('STEP FAILED', name, flush=True)
VIEWS = (('iso_front', (1, -1.3, 0.8)), ('iso_out', (0.9, 1.3, 0.7)), ('side_in', (0.001, -1, 0.001)), ('side_out', (0.001, 1, 0.001)), ('top', (0.001, -0.001, 1)),
         ('below', (0.4, -0.6, -1)), ('iso_rear', (-1, -1.2, 0.7)), ('iso_rear_out', (-1, 1.2, 0.7)))
HOME = {}
def s_home():
    met = metal_items(HOME); cov = cover_items(HOME)
    write_stl(cov, os.path.join(dst, 'covers_home.stl')); write_stl(met, os.path.join(dst, 'arm_home.stl'))
    c, dg = bounds(met + cov); sc = scene(met + cov)
    for vn, d in VIEWS: shot(sc, d, os.path.join(dst, f'ALL_home_{vn}.png'), c, dg * 0.36)
    sc = scene(met)
    for vn, d in VIEWS[:2]: shot(sc, d, os.path.join(dst, f'ALL_home_bare_{vn}.png'), c, dg * 0.36)
    sc = scene(cov)
    for vn, d in VIEWS[:4]: shot(sc, d, os.path.join(dst, f'ALL_home_coversonly_{vn}.png'), c, dg * 0.36)
    sc = scene(met + cov, (2000, 1500))                             # close-ups, same scene, camera on each link group's covers
    for gn, names in GROUPS.items():
        its = cover_items(HOME, names, 0.5)
        if not its: continue
        cg, dgg = bounds(its)
        for vn, d in VIEWS: shot(sc, d, os.path.join(dst, f'CLOSE_{gn}_{vn}.png'), cg, dgg * 0.42)
def s_pose(tag, q, nv):
    def f():
        its = metal_items(q) + cover_items(q); sc = scene(its)
        for vn, d in VIEWS[:nv]: c, ps = fit(its, d); shot(sc, d, os.path.join(dst, f'ALL_{tag}_{vn}.png'), c, ps)
    return f
def s_alone():
    for nm, (s_, li) in cv.items():
        its = [(poly(s_, 0.05), WHITE)]; sc = scene(its, (1400, 1000))
        for vn, d in (('a', (1, -1.3, 0.8)), ('b', (-1, 1.3, 0.8)), ('c', (0.6, 1.0, -0.9)), ('d', (-0.6, -1.0, -0.9))):
            c, ps = fit(its, d, (1400, 1000)); shot(sc, d, os.path.join(dst, f'PART_{nm}_{vn}.png'), c, ps)
def s_shoulder_extra():                                             # job 59: the turret against the tray
    names = GROUPS['shoulder']; its0 = cover_items(HOME, names, 0.5)
    if not its0: return
    cg, dgg = bounds(its0); cg = np.array(cg) - np.array((0.0, 0.0, 45.0)); sc = scene(metal_items(HOME) + cover_items(HOME), (2000, 1500))
    for vn, d in (('low_front', (1, 0.001, 0.12)), ('low_out', (0.001, 1, 0.12)), ('low_rear', (-1, 0.001, 0.12)), ('low_in', (0.001, -1, 0.12)), ('down_rear_in', (-1, -1, 1.2)), ('down_front_out', (1, 1, 1.2))):
        shot(sc, d, os.path.join(dst, f'CLOSE_shoulder_{vn}.png'), cg, dgg * 0.42)
    for q1 in (-90, 90, 155):
        q = {1: q1}; sc = scene(metal_items(q) + cover_items(q), (2000, 1500))
        for vn, d in VIEWS: shot(sc, d, os.path.join(dst, f'CLOSE_shoulder_yaw{q1}_{vn}.png'), cg, dgg * 0.42)
step('home', s_home)
step('shoulder_extra', s_shoulder_extra)
def s_rear_close():                                                 # job 64: the rear of the shoulder, camera fixed to the yoke
    import math
    for q1 in (0, -90, 90, 155):
        q = {1: q1}; sc = scene(metal_items(q) + cover_items(q), (2000, 1500)); a = math.radians(q1); R = np.array([[math.cos(a), -math.sin(a), 0.0], [math.sin(a), math.cos(a), 0.0], [0.0, 0.0, 1.0]])
        for vn, d, f, scl in (('rear', (-1, 0.001, 0.25), (-40, -45, 120), 110), ('rear_in', (-1, -1, 0.5), (-45, -60, 115), 95), ('rear_out', (-1, 1, 0.5), (-45, -30, 115), 95), ('rear_low', (-1, -0.6, 0.05), (-50, -55, 85), 60),
                               ('rear_top', (-0.5, -0.3, 1), (-45, -55, 120), 95), ('in', (0.001, -1, 0.2), (0, -60, 120), 110), ('front_in', (1, -1, 0.3), (40, -60, 110), 100), ('mouth_top', (0.2, 0.4, 1), (0, -40, 200), 70)):
            shot(sc, R @ np.array(d, float), os.path.join(dst, f'REAR_yaw{q1}_{vn}.png'), R @ np.array(f, float), scl)
step('rear_close', s_rear_close)
step('park', s_pose('park', {2: 186, 3: -181.5, 4: 85}, 4))
step('reach', s_pose('reach', {2: 60, 3: -80, 4: 20, 5: 30}, 4))
step('wrist_bent', s_pose('wristbent', {4: -60, 5: 45, 6: 90}, 4))
step('wrist_yaw', s_pose('wristyaw', {5: -75}, 4))
step('alone', s_alone)
print('VIEWS64 done', len([f for f in os.listdir(dst) if f.endswith('.png')]), 'png', round(time.time() - t0), 's', flush=True)
