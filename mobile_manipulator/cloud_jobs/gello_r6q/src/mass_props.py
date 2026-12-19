"""(mass_props.py, from gravity.py) per-link mass + centre of mass at q = 0 (all joints 0, world frame) for the pure-python
spring sizing in springs.py.  -> out/mass_props_<tag>.json.
Original gravity.py doc: Gravity torque at J2 / J3 / J4 for the leader (rev3), arm stretched horizontal (zero pose = worst) and at 'ready'.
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
mass = {}
for k, (s, li) in parts.items():
    v, c = mp(s); m = 70.0 if 'nunchuk' in k else abs(v) * dens(k)
    M, S = mass.get(li, (0.0, [0.0, 0.0, 0.0]))
    mass[li] = (M + m, [S[n] + m * c[n] for n in range(3)])
out = dict(fill=FILL, links={LA.LINK_OF[i]: dict(index=i, mass_g=round(M, 1), com=[round(S[n] / M, 2) for n in range(3)])
                            for i, (M, S) in sorted(mass.items())},
           joints={j: dict(O=LA.J[j]['O'], qax=LA.QAX[j], lim=LA.J[j]['lim']) for j in LA.CHAIN})
print(json.dumps(out['links'], indent=1))
json.dump(out, open(os.path.join(LA.OUT, 'mass_props_%s.json' % LA.TAG), 'w'), indent=1)
open(os.path.join(LA.OUT, 'mass_props_done.txt'), 'w').write('ok')
