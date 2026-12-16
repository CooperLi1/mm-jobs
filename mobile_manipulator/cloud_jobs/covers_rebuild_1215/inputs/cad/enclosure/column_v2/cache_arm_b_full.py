"""Light arm for the hero renders (coordinator 2026-11-29): cad/arm_b/out/arm_b_full.step (frame A: J1 axis on the bar top, y outboard, left
arm; the STEP's own pose), read only, tessellated coarse and placed at both J1 (299, +-238) (right arm mirrored). Writes cache/arm_b_full.npz with
P in CARRIAGE coords (z = dz above the bar top). mesh.mech() / carriage scene2.arm() use it when present."""
import os, sys, time, numpy as np, cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); CAD = os.path.dirname(os.path.dirname(HERE))
J1X, J1Y = 299.0, 238.0
t = time.time(); sh = cq.importers.importStep(os.path.join(CAD, 'arm_b', 'out', 'arm_b_full.step')).val()
Ps, Ts, off = [], [], 0
for s in sh.Solids():
    v, tr = s.tessellate(0.6, 0.5)
    if not tr: continue
    P = np.array([p.toTuple() for p in v]); T = np.array(tr)
    for sg in (1, -1):
        Q = P.copy(); Q[:, 1] *= sg; Q += [J1X, sg * J1Y, 0.0]
        Ps.append(Q); Ts.append((T if sg > 0 else T[:, ::-1]) + off); off += len(Q)
np.savez_compressed(os.path.join(HERE, 'cache', 'arm_b_full.npz'), P=np.vstack(Ps).astype(np.float32), T=np.vstack(Ts).astype(np.int32))
print('arm_b full x2', off, 'verts', round(time.time() - t), 's', flush=True)
