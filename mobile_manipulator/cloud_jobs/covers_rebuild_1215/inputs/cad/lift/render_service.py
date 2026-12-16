"""DFA H1 service renders: the column with crown + C2s + handle + C8a / C8b + camera shrouds off (front service state), on the real meshes
(column_v2 render.scene, READ ONLY: output goes to cad/lift/renders/svc_*.png). python render_service.py [name ...]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); COL = os.path.join(os.path.dirname(HERE), 'enclosure', 'column_v2')
sys.path.insert(0, COL)
import render as R
R.OUT = os.path.join(HERE, 'renders')
L = R.L
SKIP = ('C2 crown (white PETG, glow band)', 'C2s-a crown cap ring -Y half (white PETG, bonded under the crown)', 'C2s-b crown cap ring +Y half (white PETG, bonded under the crown)',
        'H1 carry handle (ONE printed PETG part)', 'C8a front panel (3 mm grey acrylic)', 'C8b front stiffeners x2 (bought 6063 tube 1x1x1/16 in., VHB-bonded)',
        'C2f front camera shroud (black PETG lens tunnel)', 'C2r rear camera shroud (black PETG lens tunnel)', 'C2r-w rear slot plug (white PETG, AMS second colour of C2r)', 'render glow band')
JOBS = {
    'svc_front_open_high': lambda: R.shoot(R.scene(L.Z_MAX, skip=SKIP, crown=False), 'svc_front_open_high', (1.0, -0.35, 0.22),
                                           box=((-170, -260, 30), (470, 260, 1440)), size=(1100, 1500), zoom=1.0),
    'svc_lower_bay_high': lambda: R.shoot(R.scene(L.Z_MAX, skip=SKIP, crown=False), 'svc_lower_bay_high', (1.0, -0.45, 0.75),
                                          box=((-160, -200, 40), (230, 200, 430)), size=(1400, 1100), zoom=1.05),
    'svc_top_rear_high': lambda: R.shoot(R.scene(L.Z_MAX, skip=SKIP, crown=False), 'svc_top_rear_high', (-0.55, -0.6, 1.0),
                                         box=((-160, -200, 1040), (140, 200, 1300)), size=(1400, 1100), zoom=1.05),
    'svc_front_open_low': lambda: R.shoot(R.scene(L.Z_MIN, skip=SKIP, crown=False), 'svc_front_open_low', (1.0, -0.35, 0.22),
                                          box=((-170, -260, 30), (470, 260, 1440)), size=(1100, 1500), zoom=1.0),
}
if __name__ == '__main__':
    for n in (sys.argv[1:] or JOBS):
        JOBS[n]()
