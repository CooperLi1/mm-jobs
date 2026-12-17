"""Job 66 copy of views61.py (names changed). Job 61 pictures = views60.py (which ran in job 60) + NEW, never ran: the cover screws drawn as dark heads (band 4, forearm 7), three SECTION views through the
T04 washer recess / cable blister wall of CV2_out (SECTION_T04_*), close fold views, CV2 seat close-ups without the arm. Crashes may be fixed freely; nothing is gated.
Job 60 text: (the scene / camera code of views52.py = viewsshield.py of jobs 54 / 57, which ran; the picture list below is NEW and never ran: crashes here may
be fixed freely; this script builds no cover and gates nothing). Plain VTK. What it shows: the forearm cover rev 12 from below (closed bottom, cable patch), the
upper-arm band rev 11 close-ups (trimmed notch, covered top strip, cap over the seam screw), both at home and at the elbow fold, the four parts alone, and STLs.
Colours: covers white; in the *_2tint views the two INBOARD halves (CV3_in, CV2_in) are pale blue; arm metal grey, motors black, screws dark, gripper blue-grey, the
two static shoulder cable loops red (the moving loops are not drawn).
Run: xvfb-run -a python3 -u views60.py <src out/soap> <dst folder>   (must sit in cad/v2_arm/arm_covers)"""
import os, sys, time
import numpy as np
import vtk
HERE = os.path.dirname(os.path.abspath(__file__)); src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
ARM = os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'arm_v2b.py')); LOOPS = os.path.join(os.path.dirname(ARM), 'out_loops')
ALT_LT = os.path.normpath(os.path.join(HERE, '..', '..', 'assembly', 'onshape_param', 'armv2p', 'ref', 'loops_fbfa5453', 'LT_L.step'))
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
WHITE = (0.95, 0.95, 0.93); LOOPC = (0.85, 0.3, 0.25)
imp = lambda p: cq.importers.importStep(p).val()
cv = {}
for nm, li in COVERS.items():
    p = os.path.join(src, nm + '.step')
    if os.path.exists(p): cv[nm] = (imp(p), li)
    else: print('MISSING', nm, flush=True)
EXTRA = []
for f, li in ((ALT_LT if os.path.exists(ALT_LT) else os.path.join(LOOPS, 'LT_L.step'), 0), (os.path.join(LOOPS, 'LD_L.step'), 1)):
    if os.path.exists(f): EXTRA.append((imp(f), li))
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
    for s_, li in EXTRA: it.append((poly(posed_one(s_, li, q)), LOOPC))
    return it
TINT = dict(CV3_in=(0.80, 0.86, 0.95), CV2_in=(0.80, 0.86, 0.95))          # the inboard halves pale blue where a view asks for two tints
_MC = {}
def met_c(q):
    k = str(sorted(q.items()))
    if k not in _MC: _MC[k] = metal_items(q)
    return _MC[k]
# job 61: the cover screws (flanged head d6.9 x 1.65 on its seat; washers not drawn). (x, seat y, z, outward sign, link)
SCREWS = [(166.9, 25.9, 137.1, 1, 2), (58.71, 25.9, 173.2, 1, 2), (211.93, -40.0, 170.13, -1, 2), (64.64, -38.86, 185.16, -1, 2),
          (479.0, 48.8, 257.2, 1, 3), (227.0, 48.8, 317.2, 1, 3), (296.0, 49.8, 149.2, 1, 3), (308.0, -49.8, 182.2, -1, 3), (236.0, -48.8, 329.2, -1, 3), (338.0, -48.8, 287.2, -1, 3), (440.0, -50.0, 319.5, -1, 3)]
def screw_items(q):
    it = []
    for x, y, z, sg, li in SCREWS:
        try:
            h_ = cq.Solid.makeCylinder(3.45, 1.65, cq.Vector(x, y, z), cq.Vector(0, sg, 0)); it.append((poly(posed_one(h_, li, q), 0.05), COL['screw']))
        except Exception as e: print('skip screw', repr(e), flush=True)
    return it
def cover_items(q, names=None, tol=0.1, tint=False, skip=(), screws=True):
    return [(poly(posed_one(s_, li, q), tol), TINT.get(nm, WHITE) if tint else WHITE) for nm, (s_, li) in cv.items() if (names is None or nm in names) and nm not in skip] + (screw_items(q) if screws and names is None else [])
def scene(items, size=(1800, 1200)):
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1)
    for pd, col in items:
        nrm = vtk.vtkPolyDataNormals(); nrm.SetInputData(pd); nrm.SetFeatureAngle(40.0); nrm.SplittingOn(); nrm.ConsistencyOn()
        mp = vtk.vtkPolyDataMapper(); mp.SetInputConnection(nrm.GetOutputPort()); mp.ScalarVisibilityOff()
        ac = vtk.vtkActor(); ac.SetMapper(mp); pr = ac.GetProperty(); pr.SetColor(*col); pr.SetAmbient(0.25); pr.SetDiffuse(0.75); pr.SetSpecular(0.05)
        ren.AddActor(ac)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetSize(*size); w.AddRenderer(ren); return ren, w
def shot(sc, d, path, focal, scale, up=(0, 0, 1)):
    ren, w = sc; cam = ren.GetActiveCamera(); cam.ParallelProjectionOn(); f = np.array(focal, float); d = np.asarray(d, float); d = d / np.linalg.norm(d)
    cam.SetFocalPoint(*f); cam.SetPosition(*(f + 3000.0 * d)); cam.SetViewUp(*up); cam.SetParallelScale(float(scale)); ren.ResetCameraClippingRange()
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

HOME = {}; FOLD = {3: -181.5}; BENT = {3: -90.0}
def s_stl():
    for nm in ('CV3_out', 'CV3_in', 'CV2_out', 'CV2_in'):
        if nm in cv: write_stl([(poly(cv[nm][0], 0.05), WHITE)], os.path.join(dst, nm + '.stl'))
def s_forearm():
    met = met_c(HOME); cov = cover_items(HOME); sc = scene(met + cov, (2000, 1500))
    shot(sc, (0.02, -0.04, -1), os.path.join(dst, 'FOREARM_below_straight.png'), (372, 0, 230), 110, up=(0, -1, 0))      # straight from below: -y (inboard) is up in the picture
    shot(sc, (0.02, -0.04, -1), os.path.join(dst, 'FOREARM_below_straight_close.png'), (372, 0, 230), 55, up=(0, -1, 0))
    shot(sc, (0.55, -0.75, -1), os.path.join(dst, 'FOREARM_below_iso_inboard.png'), (372, 0, 235), 95)
    shot(sc, (0.55, 0.75, -1), os.path.join(dst, 'FOREARM_below_iso_outboard.png'), (372, 0, 235), 95)
    shot(sc, (-0.8, -0.5, -1), os.path.join(dst, 'FOREARM_below_from_elbow.png'), (360, 0, 232), 85)
    shot(sc, (0.001, -1, 0.001), os.path.join(dst, 'FOREARM_side_in.png'), (372, 0, 250), 110)
    sc = scene(met_c(HOME) + cover_items(HOME, tint=True), (2000, 1500))
    shot(sc, (0.02, -0.04, -1), os.path.join(dst, 'FOREARM_below_straight_2tint.png'), (372, 0, 230), 75, up=(0, -1, 0))
    sc = scene(cover_items(HOME, ('CV3_in', 'CV3_out'), tint=True), (2000, 1500))                                        # the two halves with no arm: is the patch edge clean, is the floor one sheet
    shot(sc, (0.02, -0.04, -1), os.path.join(dst, 'FOREARM_halves_below_2tint.png'), (372, 0, 230), 75, up=(0, -1, 0))
    shot(sc, (0.3, -0.5, 1), os.path.join(dst, 'FOREARM_halves_floor_from_inside_top.png'), (372, 0, 240), 70)
def s_fold():
    for tag, q in (('fold', FOLD), ('bent90', BENT)):
        its = met_c(q) + cover_items(q); sc = scene(its, (2000, 1500))
        for vn, d in (('side_in', (0.001, -1, 0.001)), ('side_out', (0.001, 1, 0.001)), ('iso_front', (1, -1.3, 0.8)), ('below', (0.4, -0.6, -1))):
            c, ps = fit(its, d, (2000, 1500)); shot(sc, d, os.path.join(dst, f'ELBOW_{tag}_{vn}.png'), c, ps)
        shot(sc, (0.001, -1, 0.001), os.path.join(dst, f'ELBOW_{tag}_side_in_close.png'), (264, 0, 165), 95)
        shot(sc, (0.001, 1, 0.001), os.path.join(dst, f'ELBOW_{tag}_side_out_close.png'), (264, 0, 165), 95)
        shot(sc, (0.4, -0.6, -1), os.path.join(dst, f'ELBOW_{tag}_below_close.png'), (250, 0, 150), 80); shot(sc, (0.4, 0.6, -1), os.path.join(dst, f'ELBOW_{tag}_below_close_out.png'), (250, 0, 150), 80)
def s_band():
    for tag, skip in (('', ()), ('_nohub', ('CV1_hub',))):
        sc = scene(met_c(HOME) + cover_items(HOME, tint=True, skip=skip), (2000, 1500))
        shot(sc, (-0.25, -1.0, 0.55), os.path.join(dst, f'BAND_notch_close{tag}.png'), (105, -40, 195), 55)
        shot(sc, (0.1, -0.35, 1.0), os.path.join(dst, f'BAND_top_strip_close{tag}.png'), (85, -33, 209), 45)
        shot(sc, (0.001, -0.001, 1), os.path.join(dst, f'BAND_top_straight{tag}.png'), (110, -15, 209), 70)
        shot(sc, (0.15, -1.0, 0.1), os.path.join(dst, f'BAND_cap_close{tag}.png'), (75, -40, 137), 24)
        shot(sc, (0.001, -1, 0.001), os.path.join(dst, f'BAND_side_in{tag}.png'), (140, 0, 165), 100)
    sc = scene(met_c(HOME) + cover_items(HOME, tint=True), (2000, 1500))
    shot(sc, (0.2, 1.0, 0.25), os.path.join(dst, 'BAND_T04_close.png'), (167, 30, 137), 22); shot(sc, (-0.2, 1.0, 0.25), os.path.join(dst, 'BAND_T05_close.png'), (59, 30, 173), 22)
    shot(sc, (0.3, -1.0, 0.2), os.path.join(dst, 'BAND_T07_close.png'), (212, -43, 170), 22)
    sc = scene(cover_items(HOME, ('CV2_in', 'CV2_out'), tint=True), (2000, 1500))                                        # the two halves with no arm
    shot(sc, (-0.25, -1.0, 0.55), os.path.join(dst, 'BAND_halves_notch.png'), (105, -40, 195), 55); shot(sc, (0.1, -0.35, 1.0), os.path.join(dst, 'BAND_halves_top_strip.png'), (85, -33, 209), 45)
    shot(sc, (0.15, -1.0, 0.1), os.path.join(dst, 'BAND_halves_cap.png'), (75, -40, 137), 24); shot(sc, (0.3, -1.0, 0.2), os.path.join(dst, 'BAND_halves_T07.png'), (212, -43, 170), 22)
def s_all():
    for tag, q in (('home', HOME), ('park', {2: 186, 3: -181.5, 4: 85}), ('reach', {2: 60, 3: -80, 4: 20, 5: 30})):
        its = met_c(q) + cover_items(q); sc = scene(its)
        for vn, d in (('iso_front', (1, -1.3, 0.8)), ('iso_out', (0.9, 1.3, 0.7)), ('below', (0.4, -0.6, -1))): c, ps = fit(its, d); shot(sc, d, os.path.join(dst, f'ALL_{tag}_{vn}.png'), c, ps)
def s_alone():
    for nm in ('CV3_out', 'CV3_in', 'CV2_out', 'CV2_in'):
        if nm not in cv: continue
        its = [(poly(cv[nm][0], 0.05), WHITE)]; sc = scene(its, (1400, 1000))
        for vn, d in (('a', (1, -1.3, 0.8)), ('b', (-1, 1.3, 0.8)), ('c', (0.6, 1.0, -0.9)), ('d', (-0.6, -1.0, -0.9))):
            c, ps = fit(its, d, (1400, 1000)); shot(sc, d, os.path.join(dst, f'PART_{nm}_{vn}.png'), c, ps)
def s_section():
    # sections of CV2_out through the T04 washer recess (axis along y at x 166.9, z 137.1) and the cable blister beside it. U = unit vector from the T04 axis to the blister axis
    import math
    A, B = (169.0, 153.8), (197.0, 135.2); T4 = (166.9, 137.1); L = math.hypot(B[0] - A[0], B[1] - A[1]); ax = ((B[0] - A[0]) / L, (B[1] - A[1]) / L)
    t = (T4[0] - A[0]) * ax[0] + (T4[1] - A[1]) * ax[1]; F = (A[0] + t * ax[0], A[1] + t * ax[1]); D = math.hypot(F[0] - T4[0], F[1] - T4[1]); U = ((F[0] - T4[0]) / D, (F[1] - T4[1]) / D); N = (-U[1], U[0])
    s_ = cv['CV2_out'][0]
    def prism(pts, y0, y1): return cq.Workplane('XZ').polyline([(float(a), float(b)) for a, b in pts]).close().extrude(-(y1 - y0)).translate((0, y0, 0)).val()
    keep = prism([(T4[0] - 60 * U[0], T4[1] - 60 * U[1]), (T4[0] + 60 * U[0], T4[1] + 60 * U[1]), (T4[0] + 60 * U[0] - 60 * N[0], T4[1] + 60 * U[1] - 60 * N[1]), (T4[0] - 60 * U[0] - 60 * N[0], T4[1] - 60 * U[1] - 60 * N[1])], -10.0, 60.0)
    cut = s_.intersect(keep); its = [(poly(cut, 0.02), WHITE)]; sc = scene(its, (2000, 1500)); f = (T4[0] + 5 * U[0], 33.0, T4[1] + 5 * U[1])
    shot(sc, (N[0], 0.0, N[1]), os.path.join(dst, 'SECTION_T04_through_axis_and_blister.png'), f, 13, up=(0, 1, 0))          # cut plane = recess axis + direction to the blister axis; y (outboard) is up: the wall between recess and cavity is the upright strip in the middle
    shot(sc, (N[0], 0.35, N[1]), os.path.join(dst, 'SECTION_T04_through_axis_and_blister_tilted.png'), f, 16, up=(0, 1, 0))
    for yc in (33.0, 38.5):                                                 # slices at constant y: mid height of the old liner, and in the old thin zone (37.8 .. 39.6)
        sl = s_.intersect(cq.Solid.makeBox(80.0, 80.0, 80.0, cq.Vector(T4[0] - 40.0, yc - 80.0, T4[1] - 40.0))); sc = scene([(poly(sl, 0.02), WHITE)], (2000, 1500))
        shot(sc, (0.001, 1, 0.001), os.path.join(dst, 'SECTION_T04_slice_y%s.png' % str(yc).replace('.', 'p')), (T4[0] + 5 * U[0], yc, T4[1] + 5 * U[1]), 13)
    sc = scene(cover_items(HOME, ('CV2_in', 'CV2_out'), tint=True), (2000, 1500))
    shot(sc, (0.2, 1.0, 0.25), os.path.join(dst, 'BAND_halves_T04.png'), (167, 30, 137), 22); shot(sc, (-0.2, 1.0, 0.25), os.path.join(dst, 'BAND_halves_T05.png'), (59, 30, 173), 22); shot(sc, (-0.2, -1.0, 0.3), os.path.join(dst, 'BAND_halves_T06.png'), (65, -40, 185), 16)
step('stl', s_stl); step('section', s_section); step('forearm', s_forearm); step('band', s_band); step('fold', s_fold); step('all', s_all); step('alone', s_alone)
print('VIEWS66 done', len([f for f in os.listdir(dst) if f.endswith('.png')]), 'png', round(time.time() - t0), 's', flush=True)
