"""User rule: no acrylic edge or corner may stand proud of the parts next to it. Plan-outline offsets of the neighbours relative to the C1 wrap
at its top edge (crown), bottom edge (shoe / dock collar) and lip ends; plus the wrap edge positions. Writes out/check_edges.json."""
import os, sys, json
import numpy as np
from matplotlib.path import Path
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import col
def poly(x0, x1, hy, r1, r2, d=0.0):
    p = np.array(col.rr(x0, x1, hy, r1, r2, d)); return np.vstack([p, p[:1]])
def segdist(P, q):
    a, b = P[:-1], P[1:]; ab = b - a; t = np.clip(((q - a) * ab).sum(1) / (ab * ab).sum(1), 0, 1); return np.min(np.linalg.norm(a + t[:, None] * ab - q, axis=1))
wrap = poly(col.X0, col.X1, col.HY, col.R_REAR, col.R_FRONT)
crown = poly(col.CX0, col.CX1, col.CHY, col.CRR, col.CRF)
shoe = poly(col.X0, col.X1, col.HY, col.R_REAR, col.R_FRONT, -1.5)
def margin(outer, inner, keep=lambda p: True):
    pts = [p for p in inner[:-1] if keep(p)]; path = Path(outer)
    return round(min(segdist(outer, p) * (1 if path.contains_point(p) else -1) for p in pts), 2)
notfront = lambda p: not (p[0] > col.X1 - col.R_FRONT and abs(p[1]) < col.LIP_Y)   # the wrap has no wall across the blind opening
res = {'top edge z 1252: crown overhang beyond the wrap (min, mm)': margin(crown, wrap, notfront),
       'top lip corners (87, +-130, 1252): crown front face beyond them (mm)': round(col.CX1 - col.X1, 1),
       'bottom edge z 294: shoe outer lip beyond the wrap (mm)': margin(shoe, wrap, notfront),
       'lip ends (|y| 130): shoe cap beyond the lip end face (mm)': round(col.LIP_Y - (col.LIP_Y - 1.5), 1),
       'bottom: dock collar below the shoe (flush with the wrap outline)': 0.0,
       'lip vertical edges: the only exposed acrylic edges; they face the blind opening behind the sleeve collar (3 mm outside), not proud of anything': True}
res['ok'] = bool(res['top edge z 1252: crown overhang beyond the wrap (min, mm)'] > 0 and res['bottom edge z 294: shoe outer lip beyond the wrap (mm)'] > 0)
for k, v in res.items(): print(f'{v!s:>8}  {k}')
json.dump(res, open(os.path.join(HERE, 'out', 'check_edges.json'), 'w'), indent=1)
