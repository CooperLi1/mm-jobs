"""Poses for the 12-17 visual review. Joint numbers / signs as arm_v2b.py AXES (q in deg; q = {} is the model home).
Soft limits (DESIGN_NOTES A6): J1 -90..155, J2 -10..185, J3 -181.5..-6, J4 -88..90, J5 +-90, J6 +-120; park = {2: 186, 3: -181.5, 4: 85} as arm_v2b.py / views66.py;
rule V2-FOLDLOW: no elbow under -140 while the shoulder is under 15 (job 67). Lift bar (crossbar top) 384.45 / 784.45 / 1184.45 (covers26 ctx.py)."""
import numpy as np
MID, LO, HI = 784.45, 384.45, 1184.45
POSES = [
    ('home', {}, 'model home q = 0'),
    ('park', {2: 186, 3: -181.5, 4: 85}, 'park (stowed) q2 186 q3 -181.5 q4 85'),
    ('reach_fwd', {2: -10, 3: -6, 4: 0}, 'full reach forward, J2 -10, J3 -6 (soft limits)'),
    ('reach_down', {2: -10, 3: -60, 4: -30}, 'reach down (arm_v2b reach_down)'),
    ('reach_up', {2: 90, 3: -6, 4: 0}, 'reach up, J2 90, J3 -6'),
    ('fold_limit', {2: 15, 3: -181.5}, 'elbow fully folded at soft limit -181.5 (shoulder 15, FOLDLOW)'),
    ('fold_overshoot', {2: 15, 3: -182.5}, 'elbow overshoot -182.5 (job 67 overshoot shape)'),
    ('fold_140_q2_0', {2: 0, 3: -140}, 'elbow -140 at shoulder 0 (FOLDLOW boundary)'),
    ('elbow90', {2: 60, 3: -90, 4: 0, 5: 45}, 'elbow 90 (arm_v2b elbow90)'),
    ('wrist_up', {2: 30, 3: -90, 4: 90}, 'wrist bent up, J4 +90'),
    ('wrist_down', {2: 30, 3: -90, 4: -88}, 'wrist bent down, J4 -88'),
    ('wrist_yaw_p', {2: 30, 3: -90, 5: 90, 6: 120}, 'wrist yaw J5 +90, roll J6 +120'),
    ('wrist_yaw_m', {2: 30, 3: -90, 5: -90, 6: -120}, 'wrist yaw J5 -90, roll J6 -120'),
    ('j1_in', {1: -90, 2: 20, 3: -90}, 'J1 -90 (swung in front of the robot centre)'),
    ('j1_out', {1: 155, 2: 20, 3: -90}, 'J1 +155 (swung back / out)'),
    ('reach_views66', {2: 60, 3: -80, 4: 20, 5: 30}, 'views66 "reach"'),
]
SCENES = [(t, q, MID, l) for t, q, l in POSES]
for t, q, l in POSES:
    if t in ('home', 'park', 'reach_fwd', 'reach_down', 'fold_limit'):
        SCENES.append((t + '_barLO', q, LO, l + ' / lift bottom'))
        SCENES.append((t + '_barHI', q, HI, l + ' / lift top'))

def STATIC(SL, jp, cb):
    v = [('front', (1, 0.001, 0.001), {}), ('side_left', (0.001, SL, 0.001), {}), ('side_right', (0.001, -SL, 0.001), {}), ('rear', (-1, 0.001, 0.001), {}),
         ('iso_front_left', (1, 0.9 * SL, 0.6), {}), ('iso_front_right', (1, -0.9 * SL, 0.6), {}), ('iso_rear_left', (-1, 0.9 * SL, 0.6), {}), ('iso_rear_right', (-1, -0.9 * SL, 0.6), {}),
         ('top', (0.001, 0.001, 1), dict(up=(1, 0, 0))), ('below', (0.3, 0.2, -1), {})]
    for k, (f, s) in cb.items():
        v.append((k + '_iso_front', (1, 0.8 * SL, 0.5), dict(focal=f, scale=s)))
        v.append((k + '_iso_rear', (-1, -0.8 * SL, 0.5), dict(focal=f, scale=s)))
    for j, s in (('shoulder', 170), ('elbow', 150), ('wrist', 150), ('gripper', 110)):
        v.append((j + '_close', (0.8, SL, 0.6), dict(focal=jp[j], scale=s)))
        v.append((j + '_close_under', (0.6, 0.6 * SL, -0.7), dict(focal=jp[j], scale=s)))
    return v

import os as _os
_part = _os.environ.get('SCENE_PART')
if _part: SCENES = SCENES[int(_part) - 1::2]
