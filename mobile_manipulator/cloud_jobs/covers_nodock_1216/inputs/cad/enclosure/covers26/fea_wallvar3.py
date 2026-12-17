"""12-12 column +Y wall, round 3 (CadQuery python; column.py untouched). Geometry o1 (fea_wallvar2: stepped inner face + 1.5 outward on +Y x -70..91),
with a +Y zone printed solid (E x 1.0) and the rest of each tier at E x 0.6. Each tier is split into rest + zone (bonded in fea_joint via FJ_ZONE).
Zones, +Y side, full tier height, |y| >= 120 (the whole +Y wall section incl. lip and front return):
  zA: x -70..114 (cable band + front)      zB: x 0..114      zC: x 54..114 (front 60)
usage: CQ python fea_wallvar3.py [FEA python]  -> out/fea_joint_o1z{A,B,C}.json (front-edge cases)"""
import os, sys, subprocess, traceback, cadquery as cq
import fea_wallvar2 as W2
H = os.path.dirname(os.path.abspath(__file__)); FEA = sys.argv[1] if len(sys.argv) > 1 else '/Users/yl526/helpfulcad/mobile_manipulator/cad/review/fea/.venv/bin/python'
ZONES = {'A': -70.0, 'B': 0.0, 'C': 54.0}
if __name__ == '__main__':
    W2.variant('o1')      # writes out/x_o1_tier1..3.step
    for k, x0 in ZONES.items():
        try:
            for i in (1, 2, 3):
                t = cq.importers.importStep(os.path.join(H, 'out', f'x_o1_tier{i}.step')); b = cq.Workplane().box(114.5 - x0, 40.0, 2000.0, centered=False).translate((x0, 120.0, 0.0))
                z, r = t.intersect(b), t.cut(b); print(f'zone {k} tier {i}: zone {z.val().Volume() / 1000:.1f} cm3 solids {len(z.solids().vals())}, rest {r.val().Volume() / 1000:.1f} cm3 solids {len(r.solids().vals())}', flush=True)
                cq.exporters.export(z, os.path.join(H, 'out', f'x_o1z{k}_z{i}.step')); cq.exporters.export(r, os.path.join(H, 'out', f'x_o1z{k}_r{i}.step'))
        except Exception: traceback.print_exc(); continue
        print('=== joint o1 zone', k, flush=True)
        subprocess.run([FEA, os.path.join(H, 'fea_joint.py')], cwd=H, env=dict(os.environ, FJ_TIER=f'x_o1z{k}_r', FJ_ZONE=f'x_o1z{k}_z', FJ_KE='0.6', FJ_KEZ='1.0', FJ_CASES='near the front edge,front edge', FJ_OUT=f'fea_joint_o1z{k}.json'))
