"""12-12 column +Y wall, round 4: the o1 outward step leaves only 1.0 nominal to the carriage collar's inner pads (|y| 149.5..151 at x -40 / 20 / 60,
carriage.collar), below the 2 mm running rule. So: less outward growth + the solid zone A (x -70..114, +Y, full height, E x1.0; rest x0.6).
  s1zA : no outward step (pad gap 2.5 as today)      o05zA : +0.5 outward (pad gap 2.0)      o10zA : +1.0 (pad gap 1.5)
usage: CQ python fea_wallvar4.py [FEA python] -> out/fea_joint_{s1,o05,o10}zA.json"""
import os, sys, subprocess, traceback, cadquery as cq
import fea_wallvar2 as W2
H = os.path.dirname(os.path.abspath(__file__)); FEA = sys.argv[1] if len(sys.argv) > 1 else '/Users/yl526/helpfulcad/mobile_manipulator/cad/review/fea/.venv/bin/python'
X0 = -70.0
if __name__ == '__main__':
    for g in ('s1', 'o05', 'o10'):
        try:
            W2.variant(g)
            for i in (1, 2, 3):
                t = cq.importers.importStep(os.path.join(H, 'out', f'x_{g}_tier{i}.step')); b = cq.Workplane().box(114.5 - X0, 40.0, 2000.0, centered=False).translate((X0, 120.0, 0.0))
                z, r = t.intersect(b), t.cut(b); print(f'{g} zone A tier {i}: zone {z.val().Volume() / 1000:.1f} cm3, rest {r.val().Volume() / 1000:.1f} cm3', flush=True)
                cq.exporters.export(z, os.path.join(H, 'out', f'x_{g}zA_z{i}.step')); cq.exporters.export(r, os.path.join(H, 'out', f'x_{g}zA_r{i}.step'))
        except Exception: traceback.print_exc(); continue
        print('=== joint', g, 'zone A', flush=True)
        subprocess.run([FEA, os.path.join(H, 'fea_joint.py')], cwd=H, env=dict(os.environ, FJ_TIER=f'x_{g}zA_r', FJ_ZONE=f'x_{g}zA_z', FJ_KE='0.6', FJ_KEZ='1.0', FJ_CASES='near the front edge,front edge', FJ_OUT=f'fea_joint_{g}zA.json'))
