"""Whole-arm look of the soap-bar covers: loads every cover STEP in out/soap (built by soap_forearm / soap_upperarm / soap_shoulder / soap_wrist),
puts each on its link, renders the arm at home / park / a reach pose, and writes a weight table. Builds nothing, edits nothing.
Env: CQW (cadquery-workshop path), SUB (sub-folder of out/soap for a variant of the wrist, e.g. closed), TAG (suffix of the outputs).
Run: python soap_all.py"""
import os, sys, json, time, hashlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out', 'soap')
ARM = os.path.normpath(os.path.join(HERE, '..', '..', 'v2_arm_r14', 'arm_v2b.py')); LOOPS = os.path.join(os.path.dirname(ARM), 'out_loops')
os.environ['LIB'] = '1'; g = {'__file__': ARM, '__name__': 'arm_lib'}; t0 = time.time()
try: exec(compile(open(ARM).read(), ARM, 'exec'), g)
except SystemExit: pass
cq = g['cq']; P = g['P']; posed_one = g['posed_one']; GRIP_REAL = g['GRIP_REAL']
MD5 = hashlib.md5(open(ARM, 'rb').read()).hexdigest()[:8]; print('arm', MD5, round(time.time() - t0), 's', flush=True)
SUB = os.environ.get('SUB', ''); TAG = os.environ.get('TAG', SUB)
COVERS = dict(CV0_lid=0, CV1_hub=1, CV1_front=1, CV1_rear=1, CV2_in=2, CV2_out=2, CV3_in=3, CV3_out=3, CV4_in=4, CV4_out=4, CV4_kt=4, CV4_kb=4, CV5_L=5, CV5_R=5)
imp = lambda p: cq.importers.importStep(p).val()
cv = {}; tab = {}; missing = []
for nm, li in COVERS.items():
    p = os.path.join(OUT, SUB, nm + '.step') if SUB and os.path.exists(os.path.join(OUT, SUB, nm + '.step')) else os.path.join(OUT, nm + '.step')
    if not os.path.exists(p): missing.append(nm); continue
    s = imp(p); cv[nm] = (s, li); v = s.Volume() / 1000.0
    tab[nm] = dict(link=li, solids=len(s.Solids()), vol_cm3=round(v, 2), g_PETG=round(v * 1.27, 1), g_TPU=round(v * 1.21, 1), g_TPU_foamed=round(v * 0.75, 1), file=os.path.relpath(p, OUT))
tot = {k: round(sum(t[k] for t in tab.values()), 1) for k in ('vol_cm3', 'g_PETG', 'g_TPU', 'g_TPU_foamed')}
by_link = {}
for nm, t in tab.items(): by_link[t['link']] = round(by_link.get(t['link'], 0.0) + t['g_PETG'], 1)
RES = dict(arm=MD5, variant=SUB or 'default', parts=tab, total=tot, g_PETG_by_link=by_link, missing=missing)
json.dump(RES, open(os.path.join(OUT, f'soap_all{("_" + TAG) if TAG else ""}.json'), 'w'), indent=1)
for nm, t in tab.items(): print(nm, t, flush=True)
print('TOTAL', tot, 'by link (PETG g)', by_link, 'missing', missing, flush=True)

CQW = os.environ.get('CQW', '/Users/yl526/Documents/ChatGPT/cad/products/cadquery-workshop'); sys.path.insert(0, CQW)
from cqw import render as R
COL = dict(screw=(0.25, 0.25, 0.27), bracket=(0.55, 0.57, 0.6), motor=(0.16, 0.16, 0.18), rotor=(0.35, 0.35, 0.38), proxy=(0.62, 0.66, 0.72),
           bought=(0.8, 0.62, 0.35), spring=(0.55, 0.62, 0.2), print=(0.22, 0.22, 0.24))
W = (0.95, 0.95, 0.93); LTC = (0.9, 0.9, 0.88)
EXTRA = []
for f, li in (('LT_L.step', 0), ('LD_L.step', 1)):
    p = os.path.join(LOOPS, f)
    if os.path.exists(p):
        s = imp(p)
        if li == 0 and s.BoundingBox().xmax > 110.0: s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 102.0)     # ROT 0 tray file: turn to ROT 102
        EXTRA.append((s, li))
def scene(q, covers=True, white_metal=False):
    it = []
    def add(s, col):
        Pp, Tt, _ = R._tris(s, 0.3); it.append((Pp, Tt, np.tile(col, (len(Tt), 1)), []))
    for k, (s_, li, kind) in P.items():
        if k == 'GRIP' or kind == 'capenv' or k.startswith('h_CVsk'): continue
        add(posed_one(s_, li, q), W if (white_metal and kind == 'bracket') else COL.get(kind, COL['bracket']))
    add(posed_one(GRIP_REAL, 6, q), COL['proxy'])
    for s_, li in EXTRA: add(posed_one(s_, li, q), LTC)
    if covers:
        for nm, (s_, li) in cv.items(): add(posed_one(s_, li, q), W)
    return R._vtk_scene(it, (1800, 1200))
def shot(vt, dvec, path, f, sc):
    vtk_, ren, w = vt; cam = ren.GetActiveCamera(); cam.ParallelProjectionOn(); f = np.array(f, float); d = np.asarray(dvec, float); d /= np.linalg.norm(d)
    cam.SetFocalPoint(*f); cam.SetPosition(*(f + 3000 * d)); cam.SetViewUp(0, 0, 1); cam.SetParallelScale(sc); ren.ResetCameraClippingRange()
    light = vtk_.vtkLight(); light.SetLightTypeToCameraLight(); light.SetPosition(0.3, 0.6, 1); ren.RemoveAllLights(); ren.AddLight(light)
    w.Render(); f_ = vtk_.vtkWindowToImageFilter(); f_.SetInput(w); f_.ReadFrontBufferOff(); f_.Update()
    wr = vtk_.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(f_.GetOutputPort()); wr.Write(); print('wrote', path, flush=True)
T_ = ('_' + TAG) if TAG else ''
VIEWS = (('iso_front', (1, -1.3, 0.8)), ('iso_out', (0.9, 1.3, 0.7)), ('side_in', (0.001, -1, 0.001)), ('side_out', (0.001, 1, 0.001)), ('top', (0.001, -0.001, 1)), ('below', (0.4, -0.6, -1)))
vt = scene({})
for vn, d in VIEWS: shot(vt, d, os.path.join(OUT, f'ALL{T_}_home_{vn}.png'), (330, 30, 200), 400)
vt = scene({}, white_metal=True)                                      # white-metal comparison render only: user 12-15 decided the arm metal stays BARE (no powder coat)
for vn, d in VIEWS[:2]: shot(vt, d, os.path.join(OUT, f'ALL{T_}_home_whitemetal_{vn}.png'), (330, 30, 200), 400)
vt = scene({}, covers=False)
for vn, d in VIEWS[:2]: shot(vt, d, os.path.join(OUT, f'ALL{T_}_home_bare_{vn}.png'), (330, 30, 200), 400)
vt = scene({2: 186, 3: -181.5, 4: 85})
for vn, d in VIEWS[:3]: shot(vt, d, os.path.join(OUT, f'ALL{T_}_park_{vn}.png'), (20, 30, 230), 330)
vt = scene({2: 60, 3: -80, 4: 20, 5: 30})
for vn, d in VIEWS[:2]: shot(vt, d, os.path.join(OUT, f'ALL{T_}_reach_{vn}.png'), (200, 30, 300), 420)
print('done', round(time.time() - t0), 's')
