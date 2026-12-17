import os, sys, importlib.util
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, g2 as G, sleeve2 as S, lead_plate as L
BV1 = os.path.join(G.ENC, 'base_v1'); sys.path.insert(0, os.path.join(G.ENC, 'a_soft_pebble'))
_s = importlib.util.spec_from_file_location('bv1_render', os.path.join(BV1, 'render.py'))
cwd = os.getcwd(); os.chdir(BV1); sys.path.insert(0, BV1); R = importlib.util.module_from_spec(_s); _s.loader.exec_module(R); os.chdir(cwd)
def tess(w):
    v, t = w.val().tessellate(0.2, 0.3); return np.array([[q.x, q.y, q.z] for q in v]), np.array(t)
lp = L.lead_plate(); ba, bb = L.tower_halves()
col = S.h0_collar(); dx = L.BC_X - G.ARM_MODULE['g0']['xy'][0]; dy = L.BC_Y - G.ARM_MODULE['g0']['xy'][1]
collar = col['a'].union(col['b']).intersect(S.box(0, 500, 0, 200, -50, 50)).translate((dx, dy, 0))
ti = S.T_inner().cut(L.ti_cutout()).cut(S.mirror(L.ti_cutout())).intersect(S.box(200, 320, 0, 120, 0, 40))
kit = S.camera_kit(); mast = kit.get('mast') if isinstance(kit, dict) else None
import scene2 as SC
LP_, LT_, LMOV_, LBAR_ = SC.lift(); P = LP_ - [0, 0, LBAR_]
sc = [dict(P=P, T=LT_[LMOV_], color=(0.36, 0.37, 0.40))]
for w, c in ((lp, (0.25, 0.25, 0.27)), (ba, (0.1, 0.1, 0.1)), (bb, (0.15, 0.15, 0.15)), (collar, (0.5, 0.2, 0.2))):
    Pp, Tt = tess(w); sc.append(dict(P=Pp, T=Tt, color=c))
if mast is not None: Pp, Tt = tess(mast if hasattr(mast, 'val') else S.cq.Workplane().add(mast)); sc.append(dict(P=Pp, T=Tt, color=(0.7, 0.7, 0.72)))
b = [[215, 25, -10], [305, 80, 30]]
R.shot(sc, os.path.join(L.OUT, 'lead_plate_noTI.png'), (-0.5, 0.9, 0.8), size=(1400, 1000), fov=18, bounds=b, ground=False, labels=['C1 lead plate r2 (TI hidden): H0 axis (253, 47)', 'LP grey, tower halves black, H0 collar red, mast light grey'])
Pp, Tt = tess(ti); sc2 = sc + [dict(P=Pp, T=Tt, color=(0.95, 0.935, 0.905))]
R.shot(sc2, os.path.join(L.OUT, 'lead_plate_TI.png'), (-0.3, 0.6, 1.0), size=(1400, 1000), fov=18, bounds=b, ground=False, labels=['C1 lead plate r2 with TI (cut-out 44 x 26, neck flush)', ''])
print('RENDER OK', type(kit), list(kit.keys())[:10] if isinstance(kit, dict) else '')
