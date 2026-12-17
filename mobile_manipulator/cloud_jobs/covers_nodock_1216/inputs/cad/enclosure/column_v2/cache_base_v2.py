"""Tessellate the CURRENT base_v2 enclosure (cad/enclosure/base_v2 enclosure.parts(), read only) + the battery pack envelope into
cache/base_v2_enc.pkl, same record format as base_v1/cache/enc.pkl (name, key, P, T). Used by mesh.mech() and carriage_v2 scene2.base()
(review 2026-11-29 CR-2: the sweeps / clash checks must see base_v2, its dome and the 13.2 kg pack, not base_v1)."""
import os, sys, pickle, time
import numpy as np, cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); ENC = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ENC, 'base_v2')); import enclosure as EN
t0 = time.time(); out = []
def tess(s, tol=0.4, ang=0.3):
    v, t = s.tessellate(tol, ang); return np.array([p.toTuple() for p in v], np.float32), np.array(t, np.int32)
for p in EN.parts():
    sh = p['shape'].val() if hasattr(p['shape'], 'val') else p['shape']
    if sh is None: continue
    P, T = tess(sh); out.append(dict(name='v2 ' + str(p.get('name', '?')), key=p.get('key', 'band'), P=P, T=T))
pack = cq.Workplane().box(180.0, 260.0, 265.0, centered=False).translate((-340.0, -130.0, 190.75)).val()   # BATTERY envelope (params_base, review CR-2)
P, T = tess(pack); out.append(dict(name='v2 battery pack envelope (13.2 kg)', key='pack', P=P, T=T))
pickle.dump(out, open(os.path.join(HERE, 'cache', 'base_v2_enc.pkl'), 'wb'))
print(len(out), 'parts', round(time.time() - t0), 's', flush=True)
