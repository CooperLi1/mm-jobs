"""meshes only for render_ci4.py (r4e): tess_r4e.pkl = tess_r4.pkl with carrier / gasket / spider / washers / screws replaced; crown = covers26 crown."""
import os, sys, pickle
import numpy as np, cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ci_r4 as M
sh = M.sh; OUT = os.path.join(HERE, 'out')
def comp(lst): return cq.Compound.makeCompound([sh(o) for o in lst])
def tess(o, tol=0.1, ang=0.2):
    Ps, Ts, off = [], [], 0
    for s_ in (sh(o).Solids() or [sh(o)]):
        v, t = s_.tessellate(tol, ang)
        if not t: continue
        Ps.append(np.array([p.toTuple() for p in v], float)); Ts.append(np.array(t, np.int64) + off); off += len(v)
    return np.concatenate(Ps), np.concatenate(Ts)
P, S = M.parts()
for k in ('screws_new', 'washers'): P[k] = comp(P[k])
Tm = pickle.load(open(os.path.join(OUT, 'tess_r4.pkl'), 'rb'))
for k in ('c2s_ring', 'c8k_pY', 'c8k_mY', 'c8k_heads'): Tm.pop(k, None)
for k in ('carrier', 'spk_gasket', 'spider', 'washers', 'screws_new'): Tm[k] = tess(P[k])
Tm['usb_tube'] = tess(M.usb_route()[0]); Tm['crown'] = tess(cq.importers.importStep(os.path.join(HERE, '..', '..', 'covers26', 'out', 'crown.step')).val(), 0.05, 0.1)
pickle.dump(Tm, open(os.path.join(OUT, 'tess_r4e.pkl'), 'wb')); print('tess_r4e.pkl written', len(Tm))
