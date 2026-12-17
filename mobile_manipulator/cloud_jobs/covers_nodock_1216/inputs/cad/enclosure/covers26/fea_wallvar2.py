"""12-12 column +Y side wall fixes, round 2 (CadQuery python; column.py untouched, monkeypatched here). Moving envelope near the +Y wall
(light.carriage_ctx, full travel, plan max |y| per x): chain Ethernet bundle 140.0 at x -10..22, 137.1..139.9 at x -54..42, 135.2 at -58..-54,
134.0 at -62..-58, 131.2 at -66..-62, 133.5 at x 54..90; cable-tie heads 142.5 (x -38..-32), 139.5 (x 42..48), 136.0 (x 92..98); gusset screw
heads 135.4 at x 95..108 (the 2.7 touch gap, lip inner face 138). The thin band today keeps 2.3 to the bundle (inner |y| 142.3).
  s1 : stepped inner face, same 2.3 to the envelope: x -70..-62 133.5, -62..-54 137.5, -54..-42 140.3, 50..62 137.7 (rest unchanged).
  o1 : s1 + the +Y side 1.5 thicker OUTWARD at x -70..91 (outer |y| 148.5): collar inner |y| 150, gap 3.0 -> 1.5.
  o2 : s1 + 2.0 outward (outer 149.0, collar gap 1.0)  [stiffness bracket only; 1.0 to a moving printed part is below the 1.5 sweep margin]
Writes out/x_<v>_tier1..3.step, then fea_joint.py front-edge cases at FJ_KE 0.6 for each, and o1 at FJ_KE 1.0 (+Y band printed solid; bound).
usage: CQ python fea_wallvar2.py [FEA python]"""
import os, sys, subprocess, importlib, traceback, cadquery as cq
import column as C
from prims import Box
H = os.path.dirname(os.path.abspath(__file__)); FEA = sys.argv[1] if len(sys.argv) > 1 else '/Users/yl526/helpfulcad/mobile_manipulator/cad/review/fea/.venv/bin/python'
STEP = [(-70.0, -62.0, 133.5), (-62.0, -54.0, 137.5), (-54.0, -42.0, 140.3), (50.0, 62.0, 137.7)]
OUT = {'s1': 0.0, 'o1': 1.5, 'o2': 2.0}
OUT_EXTRA = {'o05': 0.5, 'o10': 1.0}      # round 4 (fea_wallvar4): collar pads at |y| 149.5 leave 2.0 / 1.5

def variant(v):
    importlib.reload(C); w0, b0 = C.wall, C.bore
    C.bore = lambda z0, z1: b0(z0, z1) - sum((Box(a, b, y, 146.0, z0 - 1, z1 + 1) for a, b, y in STEP[1:]), Box(*STEP[0][:2], STEP[0][2], 146.0, z0 - 1, z1 + 1))
    o = {**OUT, **OUT_EXTRA}[v]
    if o: C.wall = lambda z0, z1: w0(z0, z1) + Box(-70.0, C.THICK[1], C.HY - 0.01, C.HY + o, z0, z1)
    for i, n in enumerate(C.tube3()): w = n.cq(); print(f'x_{v}_tier', i + 1, w.val().isValid(), len(w.solids().vals()), round(w.val().Volume() / 1000), flush=True); cq.exporters.export(w, os.path.join(H, 'out', f'x_{v}_tier{i + 1}.step'))
if __name__ == '__main__':
    for v in OUT:
        try: variant(v)
        except Exception: traceback.print_exc()
    CASES = 'near the front edge,front edge'
    for tag, env in (('s1', dict(FJ_TIER='x_s1_tier')), ('o1', dict(FJ_TIER='x_o1_tier')), ('o2', dict(FJ_TIER='x_o2_tier')), ('o1ke1', dict(FJ_TIER='x_o1_tier', FJ_KE='1.0'))):
        print('=== joint variant', tag, flush=True); subprocess.run([FEA, os.path.join(H, 'fea_joint.py')], cwd=H, env=dict(os.environ, FJ_CASES=CASES, FJ_OUT=f'fea_joint_{tag}.json', **env))
