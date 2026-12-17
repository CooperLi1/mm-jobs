"""views69.py = views68.py + six more cameras, for concept69.py (job 69). Twelve pictures per concept:
  the six of job 68 (same cameras), and
  CLOSE_elbow_iso_out, CLOSE_elbow_iso_in       home pose, centred on the elbow axis (seen from the outer side / from the robot-body side)
  CLOSE_elbow_folded                            shoulder 30, elbow -150, wrist pitch 30 (the firmware forbids elbow < -140 with wrist pitch < 30), outer side
  CLOSE_wrist_iso_in                            home pose, job 68's wrist camera seen from the robot-body side
  CLOSE_wrist_pitch_up, CLOSE_wrist_pitch_down  wrist pitch +85 / -88, outer side
The fixed loop tray is drawn as ONE grey context body in EVERY picture (job 68: only in the shoulder pictures; the red tray STEP is no longer drawn); the drum under
the shoulder shell is grey too. Each picture group is its own step: one failing does not stop the others.
views68.py text follows: pictures of one concept of concept68.py, with the scene / camera code of views63.py / views64.py (plain VTK; those ran). NEW, never ran: crashes here
may be fixed freely; this script builds no cover and gates nothing.
Six pictures per concept, white covers on the grey arm, cover screw heads dark:
  ALL_home_iso_front, ALL_home_iso_out        whole arm at home; camera = views63 s_home: centre and size of (arm + TODAY's covers), scale x 0.36
  CLOSE_wrist_iso_out, CLOSE_wrist_top        camera = views63 close-ups: centre and size of TODAY's wrist covers (lid, fork-leg covers, head halves), scale x 0.42
  CLOSE_shoulder_iso_out, CLOSE_shoulder_iso_rear   camera = views64 close-ups: centre and size of TODAY's four shoulder covers, scale x 0.42
The cameras are taken from TODAY's cover STEPs in <ref> so the pictures line up with today's; if a reference STEP is missing the concept's own covers are used
and a line 'CAMERA FALLBACK' is printed.
Shoulder pictures only (TRAYCTX=0 switches it off): the fixed loop tray is drawn as a light grey CONTEXT body the way its owner described it on 12-17 (rear / body-side
channel 122..302 deg with its wall at z 51 and a lid to z 53.4; front / outer half dropped to a low lip at z 30) instead of the present tray STEP. It is the arm
owner's part: nothing here changes it.
Run: xvfb-run -a python3 -u views69.py <src out/concept69/X> <dst folder> <ref folder with today's STEPs>   (must sit in cad/v2_arm/arm_covers)"""
import os, sys, time, json, math
import numpy as np
import vtk
HERE = os.path.dirname(os.path.abspath(__file__)); src, dst, ref = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(dst, exist_ok=True)
ARM = os.environ.get('ARM69') or os.environ.get('ARM68') or os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'arm_v2b.py')); LOOPS = os.path.join(os.path.dirname(ARM), 'out_loops')
ALT_LT = os.path.normpath(os.path.join(HERE, '..', '..', 'assembly', 'onshape_param', 'armv2p', 'ref', 'loops_fbfa5453', 'LT_L.step'))
os.environ['LIB'] = '1'; g = {'__file__': ARM, '__name__': 'arm_lib'}; t0 = time.time()
try: exec(compile(open(ARM).read(), ARM, 'exec'), g)
except SystemExit: pass
cq = g['cq']; P = g['P']; posed_one = g['posed_one']; AXES = g['AXES']; GRIP_REAL = g['GRIP_REAL']; box = g['box']; cyl = g['cyl']; prof = g['prof']
print('arm loaded', round(time.time() - t0), 's', flush=True)
COL = dict(screw=(0.25, 0.25, 0.27), bracket=(0.55, 0.57, 0.6), motor=(0.16, 0.16, 0.18), rotor=(0.35, 0.35, 0.38), proxy=(0.62, 0.66, 0.72),
           bought=(0.8, 0.62, 0.35), spring=(0.55, 0.62, 0.2), print=(0.22, 0.22, 0.24))
WHITE = (0.95, 0.95, 0.93); LOOPC = (0.85, 0.3, 0.25); CTX = (0.80, 0.81, 0.83)
imp = lambda p: cq.importers.importStep(p).val()
RES = json.load(open(os.path.join(src, 'concept69.json'))); CONCEPT = RES.get('concept', '?')
cv = {}
for row in RES['parts']:
    p = os.path.join(src, row['name'] + '.step')
    if os.path.exists(p): cv[row['name']] = (imp(p), int(row['link']))
    else: print('MISSING', row['name'], flush=True)
print('concept', CONCEPT, 'covers loaded', sorted(cv), flush=True)
# TODAY's covers: used for the cameras only, never drawn
REFS = dict(CV1_hub=1, CV1_front=1, CV1_rear=1, CV1_cheek=1, CV2_in=2, CV2_out=2, CV2_knuckle_shield=2, CV3_in=3, CV3_out=3, CV3_lid=3, CV4_in=4, CV4_out=4, CV5_L=5, CV5_R=5)
RGROUPS = dict(shoulder=('CV1_hub', 'CV1_front', 'CV1_rear', 'CV1_cheek'), wrist=('CV3_lid', 'CV4_in', 'CV4_out', 'CV5_L', 'CV5_R'))
rf = {}
for nm, li in REFS.items():
    p = os.path.join(ref, nm + '.step')
    try: rf[nm] = (imp(p), li)
    except Exception as e: print('REFERENCE MISSING', nm, repr(e)[:80], flush=True)
print('reference (today) covers for the cameras:', len(rf), 'of', len(REFS), flush=True)
EXTRA = []
for f, li in ((ALT_LT if os.path.exists(ALT_LT) else os.path.join(LOOPS, 'LT_L.step'), 0), (os.path.join(LOOPS, 'LD_L.step'), 1)):
    if os.path.exists(f): EXTRA.append((imp(f), li))
    else: print('EXTRA MISSING', f, flush=True)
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
    it = []
    for k, (s_, li, kind) in P.items():
        if k == 'GRIP' or kind in ('capenv', 'cover') or k.startswith('h_CVsk'): continue      # 'cover' = old cover placeholders in the arm file, if any
        try: it.append((poly(posed_one(s_, li, q)), COL.get(kind, COL['bracket'])))
        except Exception as e: print('skip', k, repr(e), flush=True)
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
def cover_items(q, tol=0.1): return [(poly(posed_one(s_, li, q), tol), WHITE) for nm, (s_, li) in cv.items()] + screw_items(q)
def ref_items(names=None, tol=0.5): return [(poly(s_, tol), WHITE) for nm, (s_, li) in rf.items() if names is None or nm in names]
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
VIEWS = dict(iso_front=(1, -1.3, 0.8), iso_out=(0.9, 1.3, 0.7), top=(0.001, -0.001, 1), iso_rear=(-1, -1.2, 0.7), iso_in=(0.9, -1.3, 0.7), out_low=(0.8, 1.3, 0.35))
def world(pt, li, q):
    """a home-pose point of link li at pose q (numpy, the arm's own AXES)"""
    p = np.array(pt, float)
    for j in sorted(q, reverse=True):
        if q[j] and li >= j:
            c, a = np.array(AXES[j][0], float), np.array(AXES[j][1], float); a = a / np.linalg.norm(a); t = math.radians(q[j]); v = p - c
            p = c + v * math.cos(t) + np.cross(a, v) * math.sin(t) + a * (a @ v) * (1 - math.cos(t))
    return p
X3, Z3, X4, Z4 = (float(g[k]) for k in ('X3', 'Z3', 'X4', 'Z4'))
HOME = {}
def cam_from(names, what):
    its = ref_items(names)
    if names is not None and len(its) < len([n for n in names if n != 'CV3_lid']):
        print('CAMERA FALLBACK', what, ': reference covers missing, the concept covers are used', flush=True); its = cover_items(HOME, 0.5)
    return its
def s_all():
    met = metal_items(HOME); cov = cover_items(HOME); r_ = ref_items()
    if len(r_) < 10: print('CAMERA FALLBACK ALL_home: reference covers missing, the concept covers are used', flush=True); r_ = cov
    c, dg = bounds(metal_items(HOME, cam=True) + r_); sc = scene(met + cov)
    for vn in ('iso_front', 'iso_out'): shot(sc, VIEWS[vn], os.path.join(dst, f'ALL_home_{vn}.png'), c, dg * 0.36)
    print('camera ALL_home centre', np.round(c, 1), 'scale', round(dg * 0.36, 1), flush=True)
def s_wrist():
    sc = scene(metal_items(HOME) + cover_items(HOME), (2000, 1500)); cg, dgg = bounds(cam_from(RGROUPS['wrist'], 'CLOSE_wrist'))
    WR['c'], WR['s'] = cg, dgg * 0.42
    for vn in ('iso_out', 'top', 'iso_in'): shot(sc, VIEWS[vn], os.path.join(dst, f'CLOSE_wrist_{vn}.png'), cg, dgg * 0.42)
    ce = np.array((X3 + 10.0, -5.0, Z3 + 25.0))                                   # elbow close-ups, home: the same scene
    for vn in ('iso_out', 'iso_in'): shot(sc, VIEWS[vn], os.path.join(dst, f'CLOSE_elbow_{vn}.png'), ce, 150.0)
    print('camera CLOSE_elbow centre', np.round(ce, 1), 'scale 150', flush=True)
    print('camera CLOSE_wrist centre', np.round(cg, 1), 'scale', round(dgg * 0.42, 1), 'lid in the reference:', 'CV3_lid' in rf, flush=True)
WR = dict(c=np.array((570.0, 2.0, 298.0)), s=117.0)      # job 68's wrist camera (fallback numbers = its log)
def s_pose(name, q, centre_pt, centre_link, view, scale):
    sc = scene(metal_items(q) + cover_items(q), (2000, 1500)); c = world(centre_pt, centre_link, q)
    shot(sc, VIEWS[view], os.path.join(dst, name + '.png'), c, scale); print('camera', name, 'pose', q, 'centre', np.round(c, 1), 'scale', round(scale, 1), flush=True)
def s_shoulder():
    sc = scene(metal_items(HOME) + cover_items(HOME), (2000, 1500)); cg, dgg = bounds(cam_from(RGROUPS['shoulder'], 'CLOSE_shoulder'))
    for vn in ('iso_out', 'iso_rear'): shot(sc, VIEWS[vn], os.path.join(dst, f'CLOSE_shoulder_{vn}.png'), cg, dgg * 0.42)
    print('camera CLOSE_shoulder centre', np.round(cg, 1), 'scale', round(dgg * 0.42, 1), flush=True)
step('all', s_all); step('wrist + elbow at home', s_wrist); step('shoulder', s_shoulder)
step('elbow folded', lambda: s_pose('CLOSE_elbow_folded', {2: 30.0, 3: -150.0, 4: 30.0}, (X3, -5.0, Z3), 2, 'out_low', 190.0))
step('wrist pitched up', lambda: s_pose('CLOSE_wrist_pitch_up', {4: 85.0}, (X4 + 25.0, 2.0, Z4 + 60.0), 3, 'iso_out', WR['s'] * 1.25))
step('wrist pitched down', lambda: s_pose('CLOSE_wrist_pitch_down', {4: -88.0}, (X4 + 25.0, 2.0, Z4 - 60.0), 3, 'iso_out', WR['s'] * 1.25))
n = len([f for f in os.listdir(dst) if f.endswith('.png')])
print('VIEWS69', CONCEPT, 'done', n, 'png (12 expected)', round(time.time() - t0), 's', flush=True)
sys.exit(0 if n >= 12 else 3)
