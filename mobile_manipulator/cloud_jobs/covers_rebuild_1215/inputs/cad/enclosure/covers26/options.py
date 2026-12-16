"""Switches for the parts the user may still merge or drop. Defaults = the approved set. Change ONLY on the user's word (main relays it). Each switch is independent.
COVERS_TRAY    separate | in_shells   (in_shells: floor halves printed into the front shells, no tray screws; fuse access then needs the front shells off)
COVERS_SHROUDS separate | in_crown    (in_crown: both black shrouds become part of the crown print; NOT PROVEN: needs a second colour and the crown has to drop over both lenses)
COVERS_STRIPS  none | separate        (default none since 12-12, user: base covers all PETG, no TPU; none: no TPU strips, and the front shells lose their groove rail and strip bosses)"""
import os
def _o(n, *v):
    x = os.environ.get('COVERS_' + n, v[0]); assert x in v, f'COVERS_{n} must be one of {v}'; return x
TRAY, SHROUDS, STRIPS = _o('TRAY', 'separate', 'in_shells'), _o('SHROUDS', 'separate', 'in_crown'), _o('STRIPS', 'none', 'separate')
