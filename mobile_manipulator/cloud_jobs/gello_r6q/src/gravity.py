"""Gravity torque at J2 / J3 / J4 for the leader (rev3), arm stretched horizontal (zero pose = worst) and at 'ready'.
Masses: printed parts = volume x 1.24 g/cm3 x FILL (walls + 20 % infill on these chunky parts ~ 0.5); steel hardware 7.85;
bearings 7.85 x 0.8 (modelled as solid rings); boards 1.9; magnets 7.5; Nunchuk clone = 70 g [E] (sellers 60-80 g w/o cable) at its
envelope centroid; ribbon / Nunchuk cable ignored (+-10 %).  -> out/gravity_<tag>.json.  Also: the stall torque the J2-J4 felt brakes
must exceed so the arm stays where the operator lets go, and what a J2 spring would have to give."""
import sys, os, json
sys.argv = sys.argv[:1]
import leader_arm as LA
import cadquery as cq
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
INFILL = 0.15                # 12-08 lightening: 15 % infill (was 20 %)
FILL = 0.375 + INFILL * (1 - 0.375)   # walls ~0.375 of the chunky parts' volume (0.5 at 20 % infill) -> 0.469
def mp(s):
    p = GProp_GProps(); BRepGProp.VolumeProperties_s(s.wrapped, p); c = p.CentreOfMass(); return p.Mass(), (c.X(), c.Y(), c.Z())
def dens(k):
    if 'nunchuk' in k: return None
    if k.startswith('link') or k.startswith(('handle_clamp', 'handle_cbody')) or any(t in k for t in ('cover', 'lid', 'spacer', 'magnet_cap', 'brake')) or ('keeper' in k and 'm3x' not in k): return 1.24e-3 * FILL   # 12-14 Astra: printed keepers were weighed as steel
    if 'bearing' in k: return 7.85e-3 * 0.8
    if 'board' in k: return 1.9e-3
    if 'magnet' in k: return 7.5e-3
    return 7.85e-3
def val(x): return x.val() if isinstance(x, cq.Workplane) else x
links = LA.build_links()
parent_of = {'J1': 0, 'J2': 1, 'J3': 2, 'J4': 3, 'J5': 4, 'J6': 5}
parts = {k: (v, int(k[4])) for k, v in links.items()}
for li, d in LA.EXTRA.items():
    for k, v in d.items():
        if 'hand_env' not in k: parts[k] = (val(v), li)   # check-only keep-out, not a part
for j in LA.CHAIN:
    hw, pr = LA.module_parts(j); p = parent_of[j]
    for k, v in pr.items(): parts['%s_%s' % (j, k)] = (v, p + 1 if k == 'magnet_cap' else p)
    parts['%s_board' % j] = (LA.board_world(j), p)
    for k, v in hw.items(): parts['%s_%s' % (j, k)] = (v, p + 1 if k in ('bolt', 'nyloc', 'washer0', 'washer1', 'washer2', 'washer3', 'washer4', 'magnet') else p)
out = {}
for pose in ('zero', 'ready'):
    locs = LA.pose_locs(LA.POSES[pose]); res = {}
    for j, first in (('J2', 2), ('J3', 3), ('J4', 4)):
        ax = cq.Vector(*LA.QAX[j]); O = cq.Vector(*LA.J[j]['O']).transformed if False else None
        Ow = cq.Vertex.makeVertex(*LA.J[j]['O']).moved(locs[parent_of[j]]); Ow = (Ow.X, Ow.Y, Ow.Z)
        m_tot, T = 0.0, 0.0
        for k, (s, li) in parts.items():
            if li < first: continue
            s2 = s.moved(locs[li]); v, c = mp(s2)
            m = 70.0 if 'nunchuk' in k else abs(v) * dens(k)
            m_tot += m
            T += m * 9.81e-3 * (c[0] - Ow[0])          # N.mm: horizontal lever (axes J2-J4 are horizontal along y)
        res[j] = dict(mass_g=round(m_tot), torque_Nm=round(T / 1000, 2))
    out[pose] = res
    print(pose, res)
# 12-14 review: signed gravity torque about J2..J6 at PARK (+ = turns the joint +). The fork floor stops J4 + only (sweep2 J4 +2 hits),
# so a J4 / J5 torque that pushes the arm the free way means it settles on the brake, not on the rest.
locs = LA.pose_locs(LA.PARK); pk = {}
for j, first in (('J2', 2), ('J3', 3), ('J4', 4), ('J5', 5), ('J6', 6)):
    pa = parent_of[j]
    Ow = cq.Vertex.makeVertex(*LA.J[j]['O']).moved(locs[pa]); A = cq.Vertex.makeVertex(*[o + a for o, a in zip(LA.J[j]['O'], LA.QAX[j])]).moved(locs[pa])
    O = cq.Vector(Ow.X, Ow.Y, Ow.Z); ax = cq.Vector(A.X, A.Y, A.Z) - O
    T = 0.0
    for k, (s, li) in parts.items():
        if li < first: continue
        v, c = mp(s.moved(locs[li])); m = 70.0 if 'nunchuk' in k else abs(v) * dens(k)
        r = cq.Vector(*c) - O; T += r.cross(cq.Vector(0, 0, -m * 9.81e-3)).dot(ax)
    pk[j] = round(T / 1000, 3)
out['park_gravity_torque_Nm'] = pk
print('PARK gravity torque (N.m, + = turns the joint +):', pk)
mass = {}
for k, (s, li) in parts.items():
    v, c = mp(s); mass[li] = mass.get(li, 0) + (70.0 if 'nunchuk' in k else abs(v) * dens(k))
out['mass_by_link_g'] = {LA.LINK_OF[i]: round(m) for i, m in sorted(mass.items())}
print(out['mass_by_link_g'])
json.dump(out, open(os.path.join(LA.OUT, 'gravity_%s.json' % LA.TAG), 'w'), indent=1)
