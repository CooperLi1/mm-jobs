"""New park + fold-hump rule edge (V2 arm session 2026-12-17; main picked option A, the firmware fold limit for the J2 cable hump).
Drop-in for visual_1217 scripts/scenes.py (check_asm.py AND render_asm.py). Rule V2-FOLDHUMP: q3 >= -167 while q2 >= 120 (A9 keeps q3 >= -155 below q2 120).
New park q2 186 / q3 -167 / q4 85 (was q3 -181.5). q in deg as arm_v2b AXES. Hump keep-out itself is not in this model (covers own it); this checks arm vs body / other arm."""
MID, LO, HI = 784.45, 384.45, 1184.45
S = []
for t, bar in (('park_new', MID), ('park_new_barLO', LO), ('park_new_barHI', HI)):
    S.append((t, {2: 186.0, 3: -167.0, 4: 85.0}, bar, 'NEW park: shoulder 186, elbow -167, wrist 85'))
S.append(('park_old', {2: 186.0, 3: -181.5, 4: 85.0}, MID, 'OLD park (for comparison): elbow -181.5'))
for q2 in (120.0, 140.0, 160.0, 186.0):
    for q4 in (30.0, 85.0):
        S.append((f'edge_q2{q2:g}_q4{q4:g}', {2: q2, 3: -167.0, 4: q4}, MID, f'fold-hump rule edge: shoulder {q2:g}, elbow -167, wrist {q4:g}'))
S.append(('edge_q2119_q3155', {2: 119.0, 3: -155.0, 4: 30.0}, MID, 'A9 edge below shoulder 120'))
SCENES = S
def STATIC(SL, jp, cb): return []
import os as _os
_part = _os.environ.get('SCENE_PART')
if _part: SCENES = SCENES[int(_part) - 1::2]
