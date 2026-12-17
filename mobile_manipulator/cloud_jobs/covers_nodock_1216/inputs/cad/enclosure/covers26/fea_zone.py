"""12-13: split the column FEA solids at print zone A2 (print_files.py: the tiers print SOLID, 100 % infill, over robot frame x -110..114.5, y >= 60,
full height; user-approved p1), so fea_joint.py / fea_tube.py model the part as printed: zone E x 1.0, rest E x 0.6 (sparse, estimate). Same split as fea_wallvar5.py p1.
usage (CQ python, after exact.py build column and x_export.py): fea_zone.py -> out/x_tierA2_{z,r}{1,2,3}.step, out/x_tubeA2_{z,r}.step"""
import os, cadquery as cq
H = os.path.dirname(os.path.abspath(__file__)); ZONE = (-110.0, 114.5, 60.0, 170.0)      # x0, x1, y0, y1 (y1 is past the outer face incl. the 1.5 step)
def split(src, z_out, r_out):
    t = cq.importers.importStep(os.path.join(H, 'out', src)); b = cq.Workplane().box(ZONE[1] - ZONE[0], ZONE[3] - ZONE[2], 4000.0, centered=False).translate((ZONE[0], ZONE[2], -1000.0))
    z, r = t.intersect(b), t.cut(b); print(f'{src}: zone {z.val().Volume() / 1000:.1f} cm3 solids {len(z.solids().vals())}, rest {r.val().Volume() / 1000:.1f} cm3 solids {len(r.solids().vals())}', flush=True)
    cq.exporters.export(z, os.path.join(H, 'out', z_out)); cq.exporters.export(r, os.path.join(H, 'out', r_out))
if __name__ == '__main__':
    for i in (1, 2, 3): split(f'x_tier{i}.step', f'x_tierA2_z{i}.step', f'x_tierA2_r{i}.step')
    split('x_tube.step', 'x_tubeA2_z.step', 'x_tubeA2_r.step')
