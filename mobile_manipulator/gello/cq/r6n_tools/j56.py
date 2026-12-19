"""rev6n C swap: handle (link 6 parts) vs link 5 + J6 / J5 module parts over a J5 x J6 grid; hand env vs C-body / clamp. -> out/j56.json"""
import sys, os, json; sys.argv = sys.argv[:1]; os.environ['KEEPOUT'] = '1'
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import leader_arm as LA, cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
def vol(s):
    p = GProp_GProps(); BRepGProp.VolumeProperties_s(s.wrapped, p); return p.Mass()
def cv(a, b):
    c = BRepAlgoAPI_Common(a.wrapped, b.wrapped); c.Build(); assert c.IsDone(); return vol(cq.Shape.cast(c.Shape()))
links = LA.build_links()
parts = {k: (v, int(k[4])) for k, v in links.items()}
for li, d in LA.EXTRA.items():
    for k, v in d.items(): parts[k] = (v.val() if isinstance(v, cq.Workplane) else v, li)
parent_of = {'J1': 0, 'J2': 1, 'J3': 2, 'J4': 3, 'J5': 4, 'J6': 5}
CHILD = ('bolt', 'nyloc', 'washer0', 'washer1', 'washer2', 'washer3', 'washer4', 'magnet', 'hubset')
for j in ('J5', 'J6'):
    hw, pr = LA.module_parts(j); p = parent_of[j]
    for k, v in pr.items(): parts['%s_%s' % (j, k)] = (v, p + 1 if k == 'magnet_cap' else p)
    parts['%s_board' % j] = (LA.board_world(j), p)
    for k, v in hw.items(): parts['%s_%s' % (j, k)] = (v, p + 1 if any(k.startswith(t) for t in CHILD) else p)
six = {k: s for k, (s, li) in parts.items() if li == 6 and not k.startswith('J6_') and 'hand_env' not in k}
five = {k: s for k, (s, li) in parts.items() if li in (4, 5) and not (k.startswith('J6_') and any(k[3:].startswith(t) for t in CHILD))}
out = {'hits': []}
for q5 in (-78, -40, 0, 40, 78):
    for q6 in (-118, -90, -60, -30, 0, 30, 60, 90, 118):
        L = LA.pose_locs({'J2': 60, 'J3': -100, 'J4': 40, 'J5': q5, 'J6': q6})
        for a, sa in six.items():
            wa = sa.moved(L[6])
            for b, sb in five.items():
                v = cv(wa, sb.moved(L[parts[b][1]]))
                if v > 1.0: out['hits'].append((q5, q6, a, b, round(v, 1)))
    print(q5, len(out['hits']), flush=True)
hp = LA.EXTRA[6]
out['hand_vs_own'] = {k: round(cv(hp['handle_hand_env'], v), 1) for k, v in hp.items() if k.startswith(('handle_cbody', 'handle_clamp', '_handle', 'handle_lap', 'handle_m3', 'handle_nut'))}
print(out)
json.dump(out, open(os.path.join(HERE, 'out', 'j56.json'), 'w'), indent=1)
