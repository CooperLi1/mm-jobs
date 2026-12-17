"""2026-12-08 final-check agent: re-shoot ledge_section_seam.png. The ledge.py view looked from -y into the kept y < 0 half (clip normal -y), so the
camera sat behind BF-R / the R side and the image was a flat grey wall. Here the camera looks from +y at the y 0 cut face."""
import os, sys, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ledge as L, render as R
P = L.load_parts(); hw = pickle.load(open(os.path.join(L.OUT, 'hw.pkl'), 'rb'))
def tess(s, tol=0.1):
    v, t = s.tessellate(tol, 0.2); return dict(P=np.array([p.toTuple() for p in v], float), T=np.array(t, int))
G = (215 / 255, 217 / 255, 220 / 255); LC = (0.55, 0.75, 0.95); TP = (0.25, 0.27, 0.30); K = (0.15, 0.15, 0.16); N = (0.75, 0.6, 0.2)
col = lambda k: TP if k.startswith('BS-') else LC if k.startswith(('LF', 'LS', 'LB')) else G
near = lambda s: (lambda b: b.xmax > 360 and b.ymin < 25 and b.ymax > -25 and b.zmin < 90)(s.BoundingBox())
it = [dict(**tess(s), color=col(k)) for k, s in P.items() if k[:2] in ('BF', 'BS', 'LF') and near(s)]
it += [dict(**tess(s), color=N if 'nut' in n or 'DIN' in n else K) for n, s in hw if near(s)]
import cadquery as cq, enc_params as EP
pl = cq.Workplane('XY', origin=(0, 0, EP.PT - EP.MP.PLATE_T)).polyline(EP.PLATE).close().extrude(EP.MP.PLATE_T).val()
it.append(dict(**tess(pl, 0.5), color=(0.62, 0.62, 0.64)))
R.shot(it, os.path.join(L.REN, 'ledge_section_seam.png'), (0.0, 1.0, 0.2), size=(1400, 1100), zoom=1.0, clip=[(0, 0.0, 0), (0, -1, 0)],
       bounds=[[370, -2, 35], [420, 2, 80]], labels=['section y 0 (front seam), from +y: seam M4 x 12 through BF-L / BF-R into the DIN 934 nut in LF (nut on the plate); TPU strips each side'])
print('SEAM_RENDER_DONE', flush=True)
