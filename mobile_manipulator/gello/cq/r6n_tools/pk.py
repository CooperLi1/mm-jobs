"""rev6n park checks -> out/pk.json:
(1) entry path park_via -> PARK (J2 only, +30 .. 0): link 2..6 parts + hand env vs base + rest stand (exact volume), min distance handle -> stand;
(2) hold probes at PARK: J2 -1, J4 +-1, J5 +-2, J6 +-2, J3 +-1 -> overlap of the C-body with the stand (> 0 = that direction is blocked);
(3) PARK gravity torque J2..J6 (gravity.py method, + = turns the joint +)."""
import sys, os, json; sys.argv = sys.argv[:1]; os.environ['KEEPOUT'] = '1'
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import leader_arm as LA, cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
def vol(s):
    p = GProp_GProps(); BRepGProp.VolumeProperties_s(s.wrapped, p); return p.Mass()
def cv(a, b):
    c = BRepAlgoAPI_Common(a.wrapped, b.wrapped); c.Build(); assert c.IsDone(), 'boolean failed'; return vol(cq.Shape.cast(c.Shape()))
def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped); d.Perform(); return d.Value()
assert cv(cq.Workplane().box(10, 10, 10).val(), cq.Workplane().box(10, 10, 10).val().translate(cq.Vector(5, 0, 0))) > 400, 'canary'
links = LA.build_links()
parent_of = {'J1': 0, 'J2': 1, 'J3': 2, 'J4': 3, 'J5': 4, 'J6': 5}
parts = {k: (v, int(k[4])) for k, v in links.items()}
for li, d in LA.EXTRA.items():
    for k, v in d.items(): parts[k] = (v.val() if isinstance(v, cq.Workplane) else v, li)
CHILD = ('bolt', 'nyloc', 'washer0', 'washer1', 'washer2', 'washer3', 'washer4', 'magnet', 'hubset')
for j in LA.CHAIN:
    hw, pr = LA.module_parts(j); p = parent_of[j]
    for k, v in pr.items(): parts['%s_%s' % (j, k)] = (v, p + 1 if k == 'magnet_cap' else p)
    parts['%s_board' % j] = (LA.board_world(j), p)
    for k, v in hw.items(): parts['%s_%s' % (j, k)] = (v, p + 1 if any(k.startswith(t) for t in CHILD) else p)
fixed = {k: parts[k][0] for k in ('link0_base', 'rest_stand')}
movers = {k: (s, li) for k, (s, li) in parts.items() if li >= 2}
out = {'park': LA.PARK, 'stand_info': LA.info['base']['rest_stand']}
path = {}
for dj in [30, 24, 18, 12, 8, 6, 4, 3, 2, 1, 0.5, 0]:
    q = dict(LA.PARK); q['J2'] = LA.PARK['J2'] + dj; L = LA.pose_locs(q)
    hits = []
    for k, (s, li) in movers.items():
        w = s.moved(L[li])
        for f, fs in fixed.items():
            v = cv(w, fs)
            if v > 0.05: hits.append((k, f, round(v, 2)))
    md = {k: round(dist(movers[k][0].moved(L[movers[k][1]]), fixed['rest_stand']), 2) for k in ('handle_cbody', 'handle_hand_env', 'nunchuk_clone_envelope', 'handle_clamp')}
    path['J2+%s' % dj] = dict(hits=hits, dist_to_stand=md)
    print(dj, path['J2+%s' % dj], flush=True)
out['entry_path'] = path
L = LA.pose_locs(LA.PARK)
probe = {}
for j, dq in (('J2', -1.0), ('J4', 1.0), ('J4', -1.0), ('J5', 2.0), ('J5', -2.0), ('J6', 2.0), ('J6', -2.0), ('J3', 1.0), ('J3', -1.0)):
    q = dict(LA.PARK); q[j] = q.get(j, 0) + dq; L2 = LA.pose_locs(q)
    probe['%s%+g' % (j, dq)] = round(cv(parts['handle_cbody'][0].moved(L2[6]), fixed['rest_stand']), 2)
out['hold_probe_overlap_mm3'] = probe; print('probe', probe, flush=True)
FILL = 0.375 + 0.15 * (1 - 0.375)
def dens(k):
    if 'nunchuk' in k: return None
    if k.startswith('link') or k.startswith(('handle_clamp', 'handle_cbody', 'rest_')) or any(t in k for t in ('cover', 'lid', 'spacer', 'magnet_cap', 'felt')): return 1.24e-3 * FILL
    if 'bearing' in k: return 7.85e-3 * 0.8
    if 'board' in k: return 1.9e-3
    if 'magnet' in k: return 7.5e-3
    return 7.85e-3
def mp(s):
    p = GProp_GProps(); BRepGProp.VolumeProperties_s(s.wrapped, p); c = p.CentreOfMass(); return p.Mass(), (c.X(), c.Y(), c.Z())
pk = {}
for j, first in (('J2', 2), ('J3', 3), ('J4', 4), ('J5', 5), ('J6', 6)):
    pa = parent_of[j]
    Ow = cq.Vertex.makeVertex(*LA.J[j]['O']).moved(L[pa]); A = cq.Vertex.makeVertex(*[o + a for o, a in zip(LA.J[j]['O'], LA.QAX[j])]).moved(L[pa])
    O = cq.Vector(Ow.X, Ow.Y, Ow.Z); ax = cq.Vector(A.X, A.Y, A.Z) - O; T = 0.0
    for k, (s, li) in parts.items():
        if li < first or 'hand_env' in k: continue
        v, c = mp(s.moved(L[li])); m = 70.0 if 'nunchuk' in k else abs(v) * dens(k)
        T += (cq.Vector(*c) - O).cross(cq.Vector(0, 0, -m * 9.81e-3)).dot(ax)
    pk[j] = round(T / 1000, 3)
out['park_gravity_torque_Nm'] = pk; print('PARK gravity', pk)
json.dump(out, open(os.path.join(HERE, 'out', 'pk.json'), 'w'), indent=1, default=str)
print('DONE')
