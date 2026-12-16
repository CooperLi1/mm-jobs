"""Overhead arm reach vs the carry handle (grip + legs above the crown) and the crown top, at the TOP of travel.
Arm FK from carriage_v1 geom.fk (kinematics.json rev); sweep q1 -90..170, q2 0..186, q3 -180..0 (q4..6 = 0) + every named pose, both arms.
Link envelope radius 45 mm (actuators r 60 near the joints are checked as 60). Writes out/check_arm_handle.json."""
import os, sys, json, itertools
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import col
sys.path.insert(0, os.path.join(col.ENC, 'carriage_v1')); import geom as G
L = col.L; bar = L.Z_MAX
H = col.HANDLE
boxes = {'handle grip': ((-H['grip_r'], -H['grip_hy'], H['grip_z'] - H['grip_r']), (H['grip_r'], H['grip_hy'], H['grip_z'] + H['grip_r'])),
         'handle legs above crown': ((-H['foot'][0] / 2, -H['foot'][1][1], col.CZ1), (H['foot'][0] / 2, H['foot'][1][1], H['grip_z'])),
         'crown': ((col.CX0, -col.CHY, col.CZ0), (col.CX1, col.CHY, col.CZ1))}
def dbox(p, lo, hi): return float(np.linalg.norm(np.maximum(0, np.maximum(np.asarray(lo) - p, p - np.asarray(hi)))))
def segs(q, side):
    pts = [np.array([G.J1X, side * G.J1Y, bar + 30.0])] + G.fk(q, bar, side); return pts
# the arm controller keeps the arms off the column + crown anyway (its keep-out): count only poses whose links stay >= 60 + 25 from that envelope,
# and ask how close those ALLOWED poses come to the handle (grip + legs above the crown). Named poses are reported on their own.
env = ((col.CX0, -col.CHY, 0.0), (col.CX1, col.CHY, col.CZ1))
hb = [boxes['handle grip'], boxes['handle legs above crown']]
res = dict(allowed_min=(1e9, None), named={}, n_allowed=0, n_total=0)
qs = [list(q) + [0, 0, 0] for q in itertools.product(range(-90, 171, 10), range(0, 187, 6), range(-180, 1, 20))]
def pts(q, side):
    P = segs(q, side); return [a + t * (b - a) for a, b in zip(P[:-1], P[1:]) for t in np.linspace(0, 1, 8)]
for q in qs:
    for side in (1, -1):
        p = pts(q, side); res['n_total'] += 1
        if min(dbox(x, *env) for x in p) < 85.0: continue
        res['n_allowed'] += 1; d = min(dbox(x, lo, hi) for x in p for lo, hi in hb)
        if d < res['allowed_min'][0]: res['allowed_min'] = (d, dict(q=q, side=side))
for n, q in G.POSES.items():
    if not (isinstance(q, (list, tuple)) and len(q) == 6): continue      # kinematics.json now carries text notes (e.g. 'park_note') next to the poses
    res['named'][n] = round(min(dbox(x, lo, hi) for side in (1, -1) for x in pts(q, side) for lo, hi in hb) - 60.0, 1)
out = dict(allowed_poses=res['n_allowed'], swept=res['n_total'], handle_gap_min_allowed=round(res['allowed_min'][0] - 60.0, 1), at=res['allowed_min'][1],
           named_pose_gap=res['named'], note='surface gap = link centreline distance - 60 (actuator radius), arms at the TOP of travel (bar 1184.45)')
print(out)
json.dump(out, open(os.path.join(HERE, 'out', 'check_arm_handle.json'), 'w'), indent=1)
