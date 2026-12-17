"""Switches for the parts the user may still merge or drop. Defaults = the approved set. Change ONLY on the user's word (main relays it). Each switch is independent.
COVERS_TRAY    separate | in_shells   (in_shells: floor halves printed into the front shells, no tray screws; fuse access then needs the front shells off)
COVERS_SHROUDS separate | in_crown    (in_crown: both black shrouds become part of the crown print; NOT PROVEN: needs a second colour and the crown has to drop over both lenses)
COVERS_STRIPS  none | separate        (default none since 12-12, user: base covers all PETG, no TPU; none: no TPU strips, and the front shells lose their groove rail and strip bosses)
COVERS_DOCK    none | shoes          (default none since 12-16, user via main: "for my first build im not gonna have the docking stuff at all so design a cover version around that"; none: the base side windows are closed in the shells (skin to the hem, + the 5 mm band where it clears the bearing brackets) and the window guards and their 6 M8 drop; shoes: the dock-shoe windows + guards, as up to 12-16)"""
import os
def _o(n, *v):
    x = os.environ.get('COVERS_' + n, v[0]); assert x in v, f'COVERS_{n} must be one of {v}'; return x
TRAY, SHROUDS, STRIPS = _o('TRAY', 'separate', 'in_shells'), _o('SHROUDS', 'separate', 'in_crown'), _o('STRIPS', 'none', 'separate')
DOCK = _o('DOCK', 'none', 'shoes')
