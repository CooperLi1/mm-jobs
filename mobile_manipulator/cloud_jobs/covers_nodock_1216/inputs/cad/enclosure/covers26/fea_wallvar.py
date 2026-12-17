"""12-12 column +Y side wall study, CadQuery python. Builds tier solids for fea_joint.py with column.py monkeypatched (column.py itself untouched):
  old : +Y wall as before the 12-11 ~10:00 cable change (14 thick at x -70..91, inner |y| 133, like -Y today). Counterfactual only: the cables need the thin wall.
  f1  : proposal 'front post': +Y lip at x 91..111 filled in from |y| 138 to 135 (the front return's own edge line), 12 thick.
  f13 : f1 + rear stub: +Y x -70..-62 inner |y| 138 -> 133 (as -Y), just behind the cable band x -62..62.
Writes out/x_<v>_tier1..3.step, then runs fea_joint.py (FEA python) for f1, f13 and for the current tiers printed solid (FJ_KE 1.0) on the
front-edge cases. The queued command runs the 'old' joint case itself (FJ_TIER=x_old_tier)."""
import os, subprocess, importlib, cadquery as cq
import column as C
from prims import Box
H = os.path.dirname(os.path.abspath(__file__)); FEA = '/Users/yl526/helpfulcad/mobile_manipulator/cad/review/fea/.venv/bin/python'
def variant(v):
    importlib.reload(C); w0, b0 = C.wall, C.bore
    if v == 'old': C.NEAR = tuple(C.THICK[:3]); C.ZCAB = -1.0      # +Y bore cut back to |y| 133 over x -70..91 at every z, no thin band / tie groove
    if v in ('f1', 'f13'): C.wall = lambda z0, z1: w0(z0, z1) + Box(C.THICK[1], C.X1 - C.T, C.LIP, C.WI + 0.01, z0, z1)
    if v == 'f13': C.bore = lambda z0, z1: b0(z0, z1) - Box(-70.0, C.THIN[0], 133.0, 140.0, z0 - 1, z1 + 1)
    for i, n in enumerate(C.tube3()): w = n.cq(); print(f'x_{v}_tier', i + 1, w.val().isValid(), len(w.solids().vals()), round(w.val().Volume() / 1000), flush=True); cq.exporters.export(w, os.path.join(H, 'out', f'x_{v}_tier{i + 1}.step'))
import traceback
for v in ('old', 'f1', 'f13'):
    try: variant(v)
    except Exception: traceback.print_exc()
CASES = 'near the front edge,front edge'
for tag, env in (('f1', dict(FJ_TIER='x_f1_tier')), ('f13', dict(FJ_TIER='x_f13_tier')), ('ke1', dict(FJ_KE='1.0'))):
    print('=== joint variant', tag, flush=True); subprocess.run([FEA, os.path.join(H, 'fea_joint.py')], cwd=H, env=dict(os.environ, FJ_CASES=CASES, FJ_OUT=f'fea_joint_{tag}.json', **env))
