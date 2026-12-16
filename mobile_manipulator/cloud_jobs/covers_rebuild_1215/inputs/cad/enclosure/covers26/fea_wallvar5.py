"""12-12 column +Y wall, round 5, on o1 (fea_wallvar2: stepped inner face + 1.5 outward on +Y x -70..91). Need z 780 >= 26 N (25 + 1 margin), i.e. disp <= 5.19.
Solid zones (E x1.0) on +Y, full tier height:
  A  : x -70..114.5, |y| >= 120 (round 3)
  A2 : x -110..114.5, y >= 60: the whole +Y side incl. the rear corner (R 36) and the rear wall's +Y end
  H  : the whole +Y half, y >= 0 (bound)
Rest of each tier at FJ_KE: 0.6 today (2 x 1.6 skins); 0.68 = 5 walls a side (2 x 2.0 skins): bending of a 9 sandwich 1-(5/9)^3 = 0.83 vs 0.73 -> 0.6 x 0.83/0.73 = 0.68 (estimate)
  p1: A2 / 0.6     p2: A / 0.68     p3: A2 / 0.68     p4: H / 0.6
usage: CQ python fea_wallvar5.py [FEA python] -> out/fea_joint_o1p{1..4}.json; prints zone / rest cm3 and solids per tier"""
import os, sys, subprocess, traceback, cadquery as cq
import fea_wallvar2 as W2
H = os.path.dirname(os.path.abspath(__file__)); FEA = sys.argv[1] if len(sys.argv) > 1 else '/Users/yl526/helpfulcad/mobile_manipulator/cad/review/fea/.venv/bin/python'
Z = {'A': (-70.0, 120.0), 'A2': (-110.0, 60.0), 'H': (-110.0, 0.0)}
P = {'p1': ('A2', '0.6'), 'p2': ('A', '0.68'), 'p3': ('A2', '0.68'), 'p4': ('H', '0.6')}
if __name__ == '__main__':
    W2.variant('o1')
    for z_, (x0, y0) in Z.items():
        if not any(v[0] == z_ for v in P.values()): continue
        for i in (1, 2, 3):
            t = cq.importers.importStep(os.path.join(H, 'out', f'x_o1_tier{i}.step')); b = cq.Workplane().box(114.5 - x0, 170.0 - y0, 2000.0, centered=False).translate((x0, y0, 0.0))
            z, r = t.intersect(b), t.cut(b); print(f'zone {z_} tier {i}: zone {z.val().Volume() / 1000:.1f} cm3 solids {len(z.solids().vals())}, rest {r.val().Volume() / 1000:.1f} cm3 solids {len(r.solids().vals())}', flush=True)
            cq.exporters.export(z, os.path.join(H, 'out', f'x_o1{z_}_z{i}.step')); cq.exporters.export(r, os.path.join(H, 'out', f'x_o1{z_}_r{i}.step'))
    for k, (z_, ke) in P.items():
        print('=== joint o1', k, z_, ke, flush=True)
        subprocess.run([FEA, os.path.join(H, 'fea_joint.py')], cwd=H, env=dict(os.environ, FJ_TIER=f'x_o1{z_}_r', FJ_ZONE=f'x_o1{z_}_z', FJ_KE=ke, FJ_KEZ='1.0', FJ_CASES='near the front edge,front edge', FJ_OUT=f'fea_joint_o1{k}.json'))
