"""Follow-up to sweep_check.py (rev3): (a) can PARK be left / entered by J2 alone (the D-guard lifts straight out of the cradle)?
(b) first-contact J4 angle at 'ready' (handle vs upper arm, handle vs base), 2 deg steps; which part of the base is hit."""
import sys; sys.argv = sys.argv[:1]
import json, os
import sweep_check as SC
LA = SC.LA
out = {}
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
import cadquery as cq
def where(q, a, b):
    locs = LA.pose_locs(q); sa = SC.keep[a][0].moved(locs[SC.keep[a][1]]); sb = SC.keep[b][0].moved(locs[SC.keep[b][1]])
    c = BRepAlgoAPI_Common(sa.wrapped, sb.wrapped); c.Build(); return [round(x) for x in SC.bbox(cq.Shape.cast(c.Shape()))]
park = dict(LA.PARK)
a = []
for d in range(0, 31, 2):
    q = dict(park); q['J2'] = park['J2'] + d; a.append((d, SC.check(q)))
    print('park J2 +%d' % d, a[-1][1], [where(q, h[0], h[1]) for h in a[-1][1]], flush=True)
out['park_lift_J2'] = a
for d in (-6, -4, -2, 2, 4, 6):                                  # and J4 alone around park (wrist tilts in the cradle)
    q = dict(park); q['J4'] = park['J4'] + d; print('park J4 %+d' % d, SC.check(q), flush=True)
b = []
for j4 in range(-98, -54, 2):
    q = dict(LA.POSES['ready']); q['J4'] = j4; b.append((j4, SC.check(q)))
    print('ready J4', j4, b[-1][1], [where(q, h[0], h[1]) for h in b[-1][1]], flush=True)
out['ready_J4'] = b
json.dump(out, open(os.path.join(LA.OUT, 'sweep2_%s.json' % LA.TAG), 'w'), indent=1, default=str)
print('done')
