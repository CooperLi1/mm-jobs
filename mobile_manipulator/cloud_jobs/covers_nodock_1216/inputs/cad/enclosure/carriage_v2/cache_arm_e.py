"""Tessellate cad/arm/out/arm_parked.step (read only) -> cache/arm_parked_e.npz (P, T, S, B)."""
import os, numpy as np, cadquery as cq, time
HERE = os.path.dirname(os.path.abspath(__file__)); CAD = os.path.dirname(os.path.dirname(HERE))
t = time.time(); sh = cq.importers.importStep(f'{CAD}/arm/out/arm_parked.step').val(); Ps, Ts, Ss, Bs, off = [], [], [], [], 0
for i, s in enumerate(sh.Solids()):
    b = s.BoundingBox(); Bs.append([b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax]); v, tr = s.tessellate(1.5, 0.8)
    if not tr: continue
    Ps.append(np.array([p.toTuple() for p in v])); Ts.append(np.array(tr) + off); Ss.append(np.full(len(tr), i)); off += len(v)
np.savez_compressed(f'{HERE}/cache/arm_parked_e.npz', P=np.concatenate(Ps).astype(np.float32), T=np.concatenate(Ts).astype(np.int32), S=np.concatenate(Ss).astype(np.int32), B=np.array(Bs, np.float32))
bb = sh.BoundingBox(); print('arm_parked', [round(v, 1) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)], round(time.time() - t), 's')
