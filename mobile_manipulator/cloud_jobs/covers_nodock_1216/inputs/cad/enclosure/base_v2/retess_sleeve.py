"""Replace cache/sleeve.npz with the FINAL carriage_v2 export (carriage_v2/out/sleeve2_B.step, read only), placed at the bottom stop."""
import os, sys, time
import numpy as np, cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); ENC = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ENC, '..', 'lift')); import params_lift as L
STOP = L.Z_MIN - 4.8
f = os.path.join(ENC, 'carriage_v2', 'out', 'sleeve2_B.step'); sl = cq.importers.importStep(f).val().Solids()
dz = STOP if min(s.BoundingBox().zmin for s in sl) < 0 else 0.0
Ps, Ts, Ss, off = [], [], [], 0
for i, s in enumerate(sl):
    v, t = s.translate(cq.Vector(0, 0, dz)).tessellate(0.4, 0.3)
    if not t: continue
    Ps.append(np.array([q.toTuple() for q in v])); Ts.append(np.array(t) + off); Ss.append(np.full(len(t), i)); off += len(v)
np.savez_compressed(os.path.join(HERE, 'cache', 'sleeve.npz'), P=np.concatenate(Ps).astype(np.float32), T=np.concatenate(Ts).astype(np.int32), S=np.concatenate(Ss).astype(np.int32), B=np.zeros((len(sl), 6), np.float32))
print('sleeve2_B.step', len(sl), 'solids', time.ctime(os.path.getmtime(f)), 'placed dz', dz)
