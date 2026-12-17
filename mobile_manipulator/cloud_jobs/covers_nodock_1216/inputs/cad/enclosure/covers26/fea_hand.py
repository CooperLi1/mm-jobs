"""12-13: hand-load patch for the column FEA (fea_tube.py, fea_joint.py). The case points sit at y +-147 (HY). Since p1 the +Y outer face is at 148.5 over x -70..91 (OUTY),
so a tol 1.0 patch at x 0 found nothing ('empty rigid group hand', splash5). Rule: the old tol 1.0 patch where it finds facets (keeps the p1 / wallvar numbers comparable);
else the outermost face facing the push, within 5 mm of the point; else fail loudly with the point named. Facets come from every body (zone and rest alike)."""
import numpy as np
def hand_patch(M, q, nv, F, R=14.0):
    f = M.patch(q, nv, R, 1.0)
    if len(f): return f
    a = np.asarray(nv, float); a = a / np.linalg.norm(a); s = -np.sign(float(np.dot(F, a))) or 1.0
    f5 = M.patch(q, nv, R, 5.0)
    if len(f5):
        ax = s * (a @ (M.bc[:, f5] - np.asarray(q, float)[:, None])); f = f5[ax >= ax.max() - 0.6]
        print(f'hand patch at {tuple(q)}: no face within 1.0, snapped {s * ax.max():+.2f} mm along {tuple(nv)} ({len(f)} facets)', flush=True); return f
    raise RuntimeError(f'hand patch empty at {tuple(q)}, normal {tuple(nv)}: no outer face within 5 mm')
