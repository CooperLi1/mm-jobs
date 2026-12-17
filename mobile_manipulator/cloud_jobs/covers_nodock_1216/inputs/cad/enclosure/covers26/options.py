"""Switches for the parts the user may still merge or drop. Defaults = the approved set. Change ONLY on the user's word (main relays it). Each switch is independent.
COVERS_TRAY    separate | in_shells   (in_shells: floor halves printed into the front shells, no tray screws; fuse access then needs the front shells off)
COVERS_SHROUDS separate | in_crown    (in_crown: both black shrouds become part of the crown print; NOT PROVEN: needs a second colour and the crown has to drop over both lenses)
COVERS_STRIPS  none | separate        (default none since 12-12, user: base covers all PETG, no TPU; none: no TPU strips, and the front shells lose their groove rail and strip bosses)
COVERS_DOCK    none | shoes          (default none since 12-16, user via main: "for my first build im not gonna have the docking stuff at all so design a cover version around that"; none: the base side windows are closed in the shells (skin to the hem, + the 5 mm band where it clears the bearing brackets) and the window guards and their 6 M8 drop; shoes: the dock-shoe windows + guards, as up to 12-16)
COVERS_TIERSCREWS two | one        (default two, 12-17: r4 fea_joint, one M4 per side per tier seam takes the side-wall touch force about 20 % down (17.4 -> 13.8 N all-sparse); vs the 12-13 printed-zone baseline 27.2 N that is about 22 N < the 25 N rule. COVERS_SCREWS fewer now acts on the base side seams only)
COVERS_SPLASH  spill | full          (default spill since 12-17, user 12-16 late: "dont need to worry abt rain, but maybe spill": rain / side-splash-only part dropped: CB1 hood (F5). The e-stop blank (F8) stays for looks (user 12-17 'up to u'; closing the frame's cut-out instead is not possible). Spill features from the tray and the top stay)
COVERS_HOOD    merged | separate      (default merged since 12-16 night, user "can u also simplify cover geometry", main approved item 1: the CB1 hood is printed onto base_RR, no hood screws)
COVERS_SCREWS  fewer | all            (default fewer since 12-16 night, same approval, items 2-3: one M4 per base side seam (z 226) and one per side per tier seam (x 82))"""
import os
def _o(n, *v):
    x = os.environ.get('COVERS_' + n, v[0]); assert x in v, f'COVERS_{n} must be one of {v}'; return x
TRAY, SHROUDS, STRIPS = _o('TRAY', 'separate', 'in_shells'), _o('SHROUDS', 'separate', 'in_crown'), _o('STRIPS', 'none', 'separate')
DOCK = _o('DOCK', 'none', 'shoes')
HOOD, SCREWS = _o('HOOD', 'merged', 'separate'), _o('SCREWS', 'all', 'fewer')      # 12-17 r5: 1 M4 per base side seam fails the base skin limit (rear corner 12.3 mm / 101 MPa vs r3 3.0 / 10.0): back to 2 (default all)
SPLASH = _o('SPLASH', 'spill', 'full')
TIERSCREWS = _o('TIERSCREWS', 'two', 'one')
SMOOTH = _o('SMOOTH', 'r7', 'none')      # 12-17 r7 (user '1-3 is fine'): PC cap blend + roof rounds, flush deck laps, outer edge rounds, crown bay corner
