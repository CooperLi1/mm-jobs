"""2026-12-06 user feedback on the carriage covers: (1) proud ledge beside the vented keel side panel, (2) bare aluminium showing past the covers.
Renders of the CURRENT covers (sleeve2 B) + frozen lift 5.3d (cache/lift.npz) and a visibility sweep:
ID render (flat colours, one per lift body) from many outside directions; every lift body that shows past the covers is listed with its pixel area.
    python ledge/look1.py [tag]      (run from carriage_v2)  -> ledge/out/look_<tag>_*.png, ledge/out/vis_<tag>.json"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import g2 as G, scene2 as SC
import vtk
from vtk.util.numpy_support import vtk_to_numpy
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
TAG = sys.argv[1] if len(sys.argv) > 1 else 'before'
SLEEVE = os.environ.get('SLEEVE_PKL')            # optional: a pickle with dict(parts=[dict(name, P, T)]) (the AFTER design)

# ---- base_v1 shot() for the shaded renders
import importlib.util
BV1 = os.path.join(G.ENC, 'base_v1'); sys.path.insert(0, os.path.join(G.ENC, 'a_soft_pebble'))
_s = importlib.util.spec_from_file_location('bv1_render', os.path.join(BV1, 'render.py'))
cwd = os.getcwd(); os.chdir(BV1); sys.path.insert(0, BV1); R = importlib.util.module_from_spec(_s); _s.loader.exec_module(R); os.chdir(cwd); sys.path.remove(BV1)

z = np.load(os.path.join(G.HERE, 'cache', 'lift.npz')); LS = z['S']; LB = z['B'].astype(float)
LP, LT, LMOV, LBAR = SC.lift(); LP = LP - [0, 0, LBAR]
LBB = LB.copy(); LBB[:, 4:] -= LBAR   # body bboxes in carriage coords (x0 x1 y0 y1 z0 z1)
import pickle
S = pickle.load(open(SLEEVE, 'rb')) if SLEEVE else SC.sleeve('B')
def occluders():
    """column_v2 fixed parts (lift at bottom + 300), parked light arms, arm module decks MD: things that hide the carriage from outside (carriage coords)."""
    bar = G.B_LOW + 300.0; o = []
    try:
        for n, P, T in SC.column_fixed(): o.append((np.asarray(P, float) - [0, 0, bar], np.asarray(T)))
    except Exception as e: print('column not loaded', e)
    try:
        Pa, Ta = SC.arm('parked'); o.append((Pa, Ta))
    except Exception as e: print('arms not loaded', e)
    try:
        import cadquery as cq
        A = os.path.join(G.ENC, '..', 'arm_b', 'out')
        for f, sy in (('module_MD.step', 1), ('module_MD_R.step', -1)):
            sh = cq.importers.importStep(os.path.join(A, f)).val().translate(cq.Vector(G.J1X, sy * G.J1Y, 0))
            v, t = sh.tessellate(0.3, 0.3); o.append((np.array([[q.x, q.y, q.z] for q in v]), np.array(t)))
    except Exception as e: print('MD not loaded', e)
    return o
OCC = occluders() if os.environ.get('OCC', '1') == '1' else []
ALU = (0.36, 0.37, 0.40); WHITE = (0.95, 0.935, 0.905); ORANGE = (1.0, 0.45, 0.0)

def scene(lift_col=ALU):
    o = [dict(P=LP, T=LT[LMOV], color=lift_col)]
    for p in S['parts']: o.append(dict(P=p['P'], T=p['T'], color=WHITE))
    for k, (P, T) in S.get('kit', {}).items(): o.append(dict(P=P, T=T, color=(0.6, 0.6, 0.6)))
    for P, T in OCC: o.append(dict(P=P, T=T, color=(0.80, 0.80, 0.78)))
    return o

def renders():
    sc = scene()
    for nm, d, b, fov in (('ledge_side', (0.55, 1.0, -0.35), [[100, 120, -120], [230, 200, -30]], 16),     # +Y side, the vented keel panel and what is above it
                          ('ledge_rear', (-0.6, 1.0, -0.25), [[100, 120, -120], [230, 200, -30]], 16),
                          ('below_front', (1.0, 0.6, -0.55), [[100, -330, -230], [395, 330, 20]], 18),
                          ('below', (0.15, 0.0, -1.0), [[100, -330, -230], [395, 330, 20]], 18),
                          ('below_side', (0.2, 1.0, -0.6), [[100, -330, -230], [395, 330, 20]], 18),
                          ('wing_rear', (-0.5, 0.6, -0.5), [[150, 100, -90], [300, 330, -20]], 16)):
        R.shot(sc, f'{OUT}/look_{TAG}_{nm}.png', d, size=(1500, 1000), zoom=1.0, fov=fov, bounds=b, ground=False,
               labels=[f'{TAG}: carriage covers (white) + frozen lift 5.3d (dark grey aluminium)', nm])

def fib(n):
    i = np.arange(n) + 0.5; phi = np.arccos(1 - 2 * i / n); th = np.pi * (1 + 5 ** 0.5) * i
    return np.c_[np.cos(th) * np.sin(phi), np.sin(th) * np.sin(phi), np.cos(phi)]

def id_actor(P, T, rgb):
    pts = vtk.vtkPoints(); pts.SetData(vtk.util.numpy_support.numpy_to_vtk(np.ascontiguousarray(P, np.float64), deep=True))
    ca = vtk.vtkCellArray(); Tn = np.ascontiguousarray(T, np.int64)
    ca.SetData(vtk.util.numpy_support.numpy_to_vtkIdTypeArray(np.arange(0, 3 * len(Tn) + 1, 3, dtype=np.int64), deep=True),
               vtk.util.numpy_support.numpy_to_vtkIdTypeArray(Tn.ravel(), deep=True))
    pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(ca)
    m = vtk.vtkPolyDataMapper(); m.SetInputData(pd); a = vtk.vtkActor(); a.SetMapper(m)
    pr = a.GetProperty(); pr.SetColor(*rgb); pr.LightingOff(); pr.SetAmbient(1.0); pr.SetDiffuse(0.0); pr.SetSpecular(0.0)
    return a

def sweep(n=120, px=900, zmax=0.35):
    """ID render. Lift bodies: colour = body index + 1 in R,G (8 bit each); covers / kit: black. Directions: fibonacci sphere with dz <= zmax (side + below;
    from above the deck is covered by TI / arm module decks / arms, not modelled here)."""
    import vtk.util.numpy_support
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1)
    Tm = LT[LMOV]; Sm = LS[LMOV]
    bodies = np.unique(Sm)
    for bi in bodies:
        q = int(bi) + 1; ren.AddActor(id_actor(LP, Tm[Sm == bi], ((q % 256) / 255.0, (q // 256) / 255.0, 0.0)))
    for p in S['parts']: ren.AddActor(id_actor(p['P'], p['T'], (0, 0, 0)))
    for k, (P, T) in S.get('kit', {}).items(): ren.AddActor(id_actor(P, T, (0, 0, 0)))
    for P, T in OCC: ren.AddActor(id_actor(P, T, (0, 0, 0)))
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.AddRenderer(ren); w.SetSize(px, px); w.SetMultiSamples(0)
    try: w.SetLineSmoothing(0); w.SetPolygonSmoothing(0)
    except Exception: pass
    cam = ren.GetActiveCamera(); cam.ParallelProjectionOn()
    c = np.array([250.0, 0.0, -90.0]); res = {}
    per_dir = []
    for d in fib(n):
        if d[2] > zmax: continue
        cam.SetFocalPoint(*c); cam.SetPosition(*(c + d * 3000)); cam.SetViewUp(*((0, 0, 1) if abs(d[2]) < 0.95 else (1, 0, 0)))
        cam.SetParallelScale(360.0); ren.ResetCameraClippingRange()
        w.Render(); f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.SetInputBufferTypeToRGB(); f.ReadFrontBufferOff(); f.Update()
        im = vtk_to_numpy(f.GetOutput().GetPointData().GetScalars()).reshape(px, px, 3).astype(int)
        bg = (im[:, :, 0] == 255) & (im[:, :, 1] == 255) & (im[:, :, 2] == 255)
        idx = im[:, :, 0] + 256 * im[:, :, 1] - 1; idx[bg] = -1; idx[(im[:, :, 2] != 0)] = -1
        u, cnt = np.unique(idx[idx >= 0], return_counts=True)
        mm2 = (2 * 360.0 / px) ** 2
        row = {}
        for b_, k in zip(u, cnt):
            if b_ not in bodies: continue
            a = float(k * mm2); row[int(b_)] = a
            r = res.setdefault(int(b_), dict(max_mm2=0.0, ndirs=0, best=None))
            r['ndirs'] += 1
            if a > r['max_mm2']: r['max_mm2'] = a; r['best'] = [round(float(v), 3) for v in d]
        per_dir.append(dict(d=[round(float(v), 3) for v in d], seen=row))
    out = []
    for b_, r in sorted(res.items(), key=lambda kv: -kv[1]['max_mm2']):
        bb = LBB[b_]; out.append(dict(body=b_, bbox=[round(float(v), 1) for v in bb], **r))
    return out, per_dir

if __name__ == '__main__':
    what = os.environ.get('WHAT', 'renders,sweep').split(',')
    if 'renders' in what: renders()
    if 'sweep' in what:
        out, per_dir = sweep()
        json.dump(dict(bodies=out, per_dir=per_dir), open(f'{OUT}/vis_{TAG}.json', 'w'), indent=1)
        print('VISIBLE lift bodies (max projected mm2 over directions with dz <= 0.35):')
        for r in out:
            if r['max_mm2'] >= 2.0: print(f"  body {r['body']:4d} max {r['max_mm2']:9.1f} mm2 in {r['ndirs']:3d} dirs best {r['best']} bbox {r['bbox']}")
    print('LOOK1 DONE')
