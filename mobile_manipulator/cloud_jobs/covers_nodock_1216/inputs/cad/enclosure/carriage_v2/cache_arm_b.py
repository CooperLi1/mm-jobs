"""Light arm (cad/arm_b/out/arm_b_full.step, frame A: J1 axis at the bar top, y outboard, left arm), read only -> the FIXED turret base
(every solid with z max <= 70 in frame A: JB hat + feet, JR1 ring, J6248P stator, T-nuts, M8 screws; pose independent), placed at both
J1 positions (299, +-238, carriage dz 0; right arm mirrored y -> -y). Writes cache/arm_b_base.npz (P, T) in carriage coords.
Review 2026-11-29 MA-10: re-check the turret caps / band / TI against the CURRENT light arm."""
import os, time, numpy as np, cadquery as cq
import g2 as G
HERE = os.path.dirname(os.path.abspath(__file__)); CAD = os.path.dirname(os.path.dirname(HERE))
t = time.time(); sh = cq.importers.importStep(os.path.join(CAD, 'arm_b', 'out', 'arm_b_full.step')).val()
Ps, Ts, off = [], [], 0
for s in sh.Solids():
    b = s.BoundingBox()
    if b.zmax > 70.0: continue
    v, tr = s.tessellate(0.4, 0.4)
    if not tr: continue
    P = np.array([p.toTuple() for p in v]); T = np.array(tr)
    for sg in (1, -1):
        Q = P.copy(); Q[:, 1] *= sg; Q += [G.J1X, sg * G.J1Y, 0.0]
        TT = T if sg > 0 else T[:, ::-1]
        Ps.append(Q); Ts.append(TT + off); off += len(Q)
np.savez_compressed(os.path.join(HERE, 'cache', 'arm_b_base.npz'), P=np.vstack(Ps).astype(np.float32), T=np.vstack(Ts).astype(np.int32))
print('arm_b base solids x2 ->', off, 'verts', round(time.time() - t), 's', flush=True)
