"""Firmware joint-rule sweep (2026-12-17, V2 arm session; main item 4 of the 12-17 visual review). Drop-in for visual_1217 scripts/scenes.py (check_asm.py only):
  FW*: rule edge of V2-FOLDWRIST (q4 >= 30 below q3 -140) + V2-FOLDLOW (q2 >= 25 below q3 -140): every ALLOWED corner just inside both rules.
  J1*: J1 from -90 to -40 with typical arm poses, to set the 'forearm out of the centre below J1 -60' rule (both arms mirrored = worst case for HIT_LR).
q in deg as arm_v2b AXES (same as scenes.py). Lift bar MID only (arm vs carriage / mast / other arm all ride the bar; LO / HI add nothing for these)."""
MID = 784.45
S = []
for q3 in (-141.0, -150.0, -160.0, -170.0, -181.5):
    for q2 in (25.0, 45.0, 90.0, 140.0, 186.0):
        for q4 in (30.0, 85.0):
            S.append((f'FW_q2{q2:g}_q3{q3:g}_q4{q4:g}', {2: q2, 3: q3, 4: q4}, MID, 'fold rule edge (allowed)'))
S.append(('FW_q2_0_q3_140_q4_0', {2: 0.0, 3: -140.0, 4: 0.0}, MID, 'both rules at their edge'))
S.append(('FW_q2_24_q3_141_q4_30', {2: 24.0, 3: -141.0, 4: 30.0}, MID, 'just inside FOLDLOW (blocked; expected hit or near)'))
ARM = [('a20_90', {2: 20, 3: -90}), ('reach0', {2: 0, 3: -6}), ('v66', {2: 60, 3: -80, 4: 20}), ('up', {2: 90, 3: -6}), ('down', {2: -10, 3: -60, 4: -30}),
       ('park', {2: 186, 3: -181.5, 4: 85}), ('fold45', {2: 45, 3: -150, 4: 30})]
for q1 in (-90.0, -80.0, -70.0, -60.0, -50.0, -40.0):
    for t, q in ARM:
        qq = dict(q); qq[1] = q1; S.append((f'J1_{q1:g}_{t}', qq, MID, f'J1 {q1:g} with arm pose {t}'))
SCENES = S
import os as _os
_part = _os.environ.get('SCENE_PART')
if _part: SCENES = SCENES[int(_part) - 1::2]
