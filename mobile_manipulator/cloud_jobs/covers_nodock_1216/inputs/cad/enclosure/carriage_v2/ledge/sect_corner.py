"""Task B probe: sections of CL / BL / KL / WL round the rear band corner (+y side) to find the step and the cove line main saw in look_after_ledge_*.png."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, cadquery as cq, g2 as G, sleeve2 as S
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.gp import gp_Pln, gp_Pnt, gp_Dir
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
P = {n.split()[0]: w for n, k, m, w, e in S.parts('B') if n.split()[0] in ('CL', 'BL', 'KL', 'WL')}
col = dict(CL='tab:blue', BL='tab:orange', KL='tab:green', WL='tab:red')
def sec(w, pnt, nrm):
    s = BRepAlgoAPI_Section(w.val().wrapped, gp_Pln(gp_Pnt(*pnt), gp_Dir(*nrm))); s.Build()
    segs = []
    for e in cq.Shape.cast(s.Shape()).Edges():
        pts = [e.positionAt(t) for t in np.linspace(0, 1, 25)]; segs.append(np.array([[p.x, p.y, p.z] for p in pts]))
    return segs
fig, axs = plt.subplots(2, 4, figsize=(24, 12))
for ax, x in zip(axs[0], (110.0, 125.0, 150.0, 185.0)):
    for nm, w in P.items():
        for sg in sec(w, (x, 0, 0), (1, 0, 0)): ax.plot(sg[:, 1], sg[:, 2], color=col[nm], lw=1)
    ax.set_xlim(140, 200); ax.set_ylim(-110, -40); ax.set_aspect('equal'); ax.grid(True); ax.set_title(f'YZ section x={x}')
for ax, z in zip(axs[1], (-58.0, -64.0, -70.0, -85.0)):
    for nm, w in P.items():
        for sg in sec(w, (0, 0, z), (0, 0, 1)): ax.plot(sg[:, 0], sg[:, 1], color=col[nm], lw=1)
    ax.set_xlim(90, 240); ax.set_ylim(140, 200); ax.set_aspect('equal'); ax.grid(True); ax.set_title(f'XY section z={z}')
for nm, c in col.items(): axs[0][0].plot([], [], color=c, label=nm)
axs[0][0].legend(); plt.tight_layout(); plt.savefig(os.path.join(OUT, 'sect_corner.png'), dpi=70)
bb = {nm: [round(v, 2) for v in (w.val().BoundingBox().xmin, w.val().BoundingBox().xmax, w.val().BoundingBox().ymin, w.val().BoundingBox().ymax, w.val().BoundingBox().zmin, w.val().BoundingBox().zmax)] for nm, w in P.items()}
print(json.dumps(bb)); print('SECT DONE')
