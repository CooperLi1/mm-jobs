"""Round 2 colour schemes (consumer-appliance look). Read-only: cached Onshape tessellations (work/tess) + local arm motors.
Usage: python scripts/render2.py <scheme|all> [--views v1,v2,v3] [--turret]
Views: v1 = 3/4 front (Design pose, parallel), v2 = eye level 1.1 m looking slightly up (perspective, closer), v3 = 3/4 rear (Pose=Rest gives the same arm transforms as Design).
Writes round2/<scheme>_<view>.png, round2/<scheme>_sheet.png, round2_overview.png (when 'all')."""
import os, sys, json, re, hashlib
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = '@@ROOT@@/review/colour_schemes_1216/'
W = OUT + 'work/'; R2 = OUT + os.environ.get('R2DIR', 'round2') + '/'; os.makedirs(R2, exist_ok=True)
H = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
BOLD = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'; REG = '/System/Library/Fonts/Supplemental/Arial.ttf'

# ---------------- grouping (by design role, not by part split) ----------------
FAST = re.compile(r'^(80-20|rail_hgr|block_hgh|MGN|PIN |SL |Spacer )')
METAL = re.compile(r'(5052|6061|7075|304 SS|steel|AR500|^Base plate|^Rear panel|^Bearing bracket|^Motor bracket|^Hub (base|cap|tapped) disc|^KFL retainer|^Pilot ring|^Carriage plate|^End angle|^Foot bracket|^Foot inner angle|^Gusset|^Seat plate|^C4 crown bracket|^E-stop bracket|^Top cap)')
WHEEL = re.compile(r'^(4in Crown Roller|8 Molded Trick Plate|Axel Omni|Bushing Omni)')
def group(name, top):
    arm = top.startswith('Arm V2')
    if name.startswith('LED1 '): return 'led'
    if name.startswith('CFP '): return 'face'
    if name.startswith('C2 crown'):
        return {'[handle]': 'handle', '[grip]': 'grip', '[front]': 'crown_front'}.get(name.rsplit(' ', 1)[-1], 'crown')
    if re.match(r'^(C2f |C2r |KIT_hood|KIT_mask)', name): return 'camera'
    if name.startswith('CEF '): return 'estop'
    if re.match(r'^(CLG |CMB )', name): return 'tpu'
    if name.startswith('CFB '): return 'indent_m'
    if FAST.search(name): return 'bare'
    if WHEEL.search(name): return 'wheel'
    if re.match(r'^(FIN |PAD )', name): return 'grip_func'
    if re.match(r'^(POD |CAP )', name): return 'camera'
    if re.match(r'^SP1S ', name): return 'tpu'
    if re.match(r'^(CV_GR|CPG )', name): return 'gripper'
    if METAL.search(name) or name.startswith('CFB '): return 'metal_arm' if arm else ('metal_base' if top == 'Base asm' else 'metal')
    if name.startswith('CV1_hub'): return 'hub'
    if name.startswith('CV2_knuckle'): return 'knuckle'
    if name.startswith('CV5_'): return 'wrist_j'
    if arm and re.match(r'^(CV|LT|CAP4|CAP5)', name): return 'arm'
    if re.match(r'^(DM-)', name): return 'dome'
    if name.startswith('BWT '): return 'indent'
    if re.match(r'^(BF-|BM-|BR-|BG-|BWT |BPC |SP1S |BCH )', name): return 'base'
    if re.match(r'^(CC collar|CD |CDG-|CS-)', name): return 'carriage'
    if re.match(r'^(CT\d|LED rail|CC crown carrier|TI |CMD |CEB |SB\+Y)', name): return 'column'
    return 'vendor'

# ---------------- schemes ----------------
# finish: m = matte PETG, s = satin coat, g = gloss, e = emissive (light)
def S(**k): return k
WH, LG = '#F5F4F1', '#CFCCC8'
SCHEMES = {
 'C2': dict(title='C2 Home white', rule='Rule "bumper + joints": white body, light-grey base, joints and gripper; dark only on the face and cameras',
            bg='#eeedeb', c=S(column=(WH, 'm'), crown=(WH, 'm'), handle=(WH, 'm'), grip=(WH, 'm'), crown_front=(WH, 'm'), carriage=(WH, 'm'), arm=(WH, 'm'), _wrist=(WH, 'm'),
            joint=(LG, 'm'), gripper=(LG, 'm'), base=(LG, 'm'), dome=(LG, 'm'), face=('#1E1E20', 'g'), camera=('#1E1E20', 'g'), led=('#9FD3FF', 'e'), estop=(WH, 'm'),
            metal=(LG, 's'), metal_arm=(LG, 's'))),
 'C3': dict(title='C3 Home white + coral', rule='Rule "touch points": as C2, coral only where you touch or look: handle grip underside + e-stop frame',
            bg='#eeedeb', c=S(column=(WH, 'm'), crown=(WH, 'm'), handle=(WH, 'm'), grip=('#E8774A', 'm'), crown_front=(WH, 'm'), carriage=(WH, 'm'), arm=(WH, 'm'), _wrist=(WH, 'm'),
            joint=(LG, 'm'), gripper=(LG, 'm'), base=(LG, 'm'), dome=(LG, 'm'), face=('#1E1E20', 'g'), camera=('#1E1E20', 'g'), led=('#FF9A6E', 'e'), estop=('#E8774A', 'm'),
            metal=(LG, 's'), metal_arm=(LG, 's'))),
 'D2': dict(title='D2 Dark grey toy', rule='Rule "face + joints": grey body, gloss black face, light-grey joint caps, dark gripper',
            bg='#3a3b3f', dark=True, c=S(column=('#4A4A4D', 's'), crown=('#4A4A4D', 's'), handle=('#4A4A4D', 's'), grip=('#4A4A4D', 's'), crown_front=('#111112', 'g'), carriage=('#4A4A4D', 's'),
            arm=('#4A4A4D', 's'), _wrist=('#8C8C90', 's'), joint=('#8C8C90', 's'), gripper=('#1A1A1A', 's'), base=('#4A4A4D', 's'), dome=('#4A4A4D', 's'), face=('#111112', 'g'),
            camera=('#111112', 'g'), led=('#F4F7FF', 'e'), estop=('#4A4A4D', 's'), metal=('#4A4A4D', 's'), metal_arm=('#4A4A4D', 's'))),
 'E': dict(title='E Two-tone graphite', rule='Rule "body vs moving": static base, column + crown graphite; moving carriage + arms white; graphite joints + gripper',
            bg='#ecedee', c=S(column=('#3C3D40', 'm'), crown=('#3C3D40', 'm'), handle=('#3C3D40', 'm'), grip=('#3C3D40', 'm'), crown_front=('#151516', 'g'), carriage=('#E9E8E5', 'm'),
            arm=('#E9E8E5', 'm'), _wrist=('#3C3D40', 'm'), joint=('#3C3D40', 'm'), gripper=('#3C3D40', 'm'), base=('#3C3D40', 'm'), dome=('#3C3D40', 'm'), face=('#151516', 'g'),
            camera=('#151516', 'g'), led=('#4FE6F0', 'e'), estop=('#3C3D40', 'm'), metal=('#3C3D40', 's'), metal_arm=('#3C3D40', 's'))),
 'F': dict(title='F White on stone bumper', rule='Rule "bumper + joints", high contrast: white body + arm links on a stone-grey base; joints + gripper stone; gloss black face',
            bg='#efeeec', c=S(column=('#F4F3EF', 'm'), crown=('#F4F3EF', 'm'), handle=('#F4F3EF', 'm'), grip=('#F4F3EF', 'm'), crown_front=('#1C1C1E', 'g'), carriage=('#F4F3EF', 'm'),
            arm=('#F4F3EF', 'm'), _wrist=('#7E7B77', 'm'), joint=('#7E7B77', 'm'), gripper=('#7E7B77', 'm'), base=('#7E7B77', 'm'), dome=('#7E7B77', 'm'), face=('#1C1C1E', 'g'),
            camera=('#1C1C1E', 'g'), led=('#FFC06A', 'e'), estop=('#F4F3EF', 'm'), metal=('#7E7B77', 's'), metal_arm=('#7E7B77', 's'))),
 'G': dict(title='G White + light grey', rule='Rule "white upper, grey lower" (ref 1): everything above the base white incl. joints + gripper; whole base light grey incl. wheels; grey only on shoulder hub caps; dark only screen + cameras',
            bg='#eeeff0', c=S(column=(WH, 'm'), crown=(WH, 'm'), handle=(WH, 'm'), grip=(WH, 'm'), crown_front=(WH, 'm'), carriage=(WH, 'm'), arm=(WH, 'm'),
            joint=(WH, 'm'), hub_cap=('#B8BBBE', 'm'), gripper=(WH, 'm'), base=('#B8BBBE', 'm'), dome=('#B8BBBE', 'm'), wheel=('#B8BBBE', 'm'), face=('#1E1E20', 'g'), camera=('#1E1E20', 'g'),
            estop=(WH, 'm'), metal=(WH, 's'), metal_arm=(WH, 's'), metal_base=('#B8BBBE', 's'))),
 'H': dict(title='H Dark grey + black + light-grey trim', rule='Rule "dark body, black face + running gear, thin light trim" (ref 2): dark grey everywhere incl. arms; black face, crown front, cameras, wheels + the hand (wrist housing, gripper); light grey only on the handle + shoulder hub cap discs',
            bg='#ecedee', c=S(column=('#3E3F42', 'm'), crown=('#3E3F42', 'm'), handle=('#B8BBBE', 'm'), grip=('#B8BBBE', 'm'), crown_front=('#151516', 'g'), carriage=('#3E3F42', 'm'),
            arm=('#3E3F42', 'm'), joint=('#3E3F42', 'm'), hub_cap=('#B8BBBE', 'm'), wrist_j=('#151516', 'm'), gripper=('#151516', 'm'), grip_func=('#151516', 'm'), base=('#3E3F42', 'm'), dome=('#3E3F42', 'm'),
            wheel=('#151516', 'm'), face=('#151516', 'g'), camera=('#151516', 'g'), estop=('#3E3F42', 'm'), metal=('#3E3F42', 's'), metal_arm=('#3E3F42', 's'), metal_base=('#3E3F42', 's'))),
}
def _I(acc, name, fingers=False):
    c = S(column=(WH, 'm'), crown=(acc, 'm'), handle=(acc, 'm'), grip=(acc, 'm'), crown_front=(acc, 'm'), carriage=(WH, 'm'), arm=(WH, 'm'), joint=(WH, 'm'), gripper=(WH, 'm'),
          base=('#D3D0CB', 'm'), dome=('#D3D0CB', 'm'), metal_base=('#D3D0CB', 's'), face=('#1E1E20', 'g'), camera=('#1E1E20', 'g'), estop=(WH, 'm'), metal=(WH, 's'), metal_arm=(WH, 's'))
    if fingers: c['grip_func'] = (acc, 'm')
    return dict(title=f'I Cap accent ({name})', bg='#efeeec', c=c, views=IVIEWS,
                rule=f'Rule "one cap" (Sunday Memo): white above a warm-grey base; the whole crown + handle {name}' + (' + gripper fingers' if fingers else '') + '; dark only screen + cameras')
IVIEWS = [('v1', 'counter', 'front', '3/4 front, counter pose'), ('v2', 'counter', 'eye', 'eye level, counter pose'), ('v3', 'wave', 'front', '3/4 front, waving')]
SCHEMES['I_orange'] = _I('#F26B1D', 'orange', True); SCHEMES['I_blue'] = _I('#2F6FDE', 'blue', True); SCHEMES['I_orange_plain'] = _I('#F26B1D', 'orange, cap only')
JV = [('v1', None, 'front', '3/4 front'), ('v2', None, 'eye', 'eye level 1.1 m')]
JP = [('v1', 'counter', 'front', '3/4 front, counter pose'), ('v2', 'counter', 'eye', 'eye level, counter pose'), ('v3', 'wave', 'front', '3/4 front, waving')]
def _J(title, rule, views=JV, **ov):
    c = dict(SCHEMES['G']['c']); c.update(ov); return dict(title=title, rule=rule, bg=SCHEMES['G']['bg'], c=c, views=views)
LGP = '#C9C8C5'
_GB = 'G base: white upper, light grey base incl. wheels, grey hub cap discs, cameras dark'
SCHEMES['J1'] = _J('J1 White front panel', _GB + '; front panel white like the column (no screen)', face=(WH, 's'))
SCHEMES['J2'] = _J('J2 Light grey front panel', _GB + '; front panel light grey #C9C8C5 (ties to the base)', face=(LGP, 's'))
SCHEMES['J3'] = _J('J3 Warm mid-grey front panel', _GB + '; front panel warm mid grey #9E9B96', face=('#9E9B96', 's'))
SCHEMES['J4'] = _J('J4 Light grey panel + small dark face', _GB + '; front panel light grey; only the crown front stays dark as a small face/screen', face=(LGP, 's'), crown_front=('#1E1E20', 'g'))
SCHEMES['J5'] = _J('J5 Inverted: grey upper, white base', 'Column, crown, carriage, arms + joints light grey #B8BBBE; base white; white hub cap discs; front panel light grey like the column; cameras dark',
    column=('#B8BBBE', 'm'), crown=('#B8BBBE', 'm'), handle=('#B8BBBE', 'm'), grip=('#B8BBBE', 'm'), crown_front=('#B8BBBE', 'm'), carriage=('#B8BBBE', 'm'), arm=('#B8BBBE', 'm'),
    joint=('#B8BBBE', 'm'), gripper=('#B8BBBE', 'm'), hub_cap=(WH, 'm'), base=(WH, 'm'), dome=(WH, 'm'), wheel=(WH, 'm'), metal_base=(WH, 's'), metal=('#B8BBBE', 's'), metal_arm=('#B8BBBE', 's'), face=('#B8BBBE', 's'))
SCHEMES['J6'] = _J('J6 G + orange cap, white panel', _GB + '; whole crown + handle orange #F26B1D (cap); front panel white', face=(WH, 's'), crown=('#F26B1D', 'm'), handle=('#F26B1D', 'm'), grip=('#F26B1D', 'm'), crown_front=('#F26B1D', 'm'))
SCHEMES['J4L'] = dict(SCHEMES['J4'], title='J4 Light grey panel + small dark face: lift top / bottom', views=[('v1', 'top_fwd', 'front', 'lift at TOP, arms forward: 3/4 front'), ('v2', 'top_fwd', 'eye_hi', 'lift at TOP, arms forward: eye level (wider)'),
    ('v3', 'bottom_park', 'front', 'lift at BOTTOM, arms parked: 3/4 front'), ('v4', 'bottom_park', 'eye', 'lift at BOTTOM, arms parked: eye level')])
SCHEMES['P'] = dict(SCHEMES['H'], title='P Bambu PETG Basic Gray + Black + light-grey trim', rule='Rule as H, with the body in Bambu PETG Basic Gray (30107) instead of dark grey: Gray everywhere incl. arms; Black (30105) face, crown front, cameras, wheels + the hand; light grey only on the handle + shoulder hub caps',
    c={k: (('#8E9089', v[1]) if v[0] == '#3E3F42' else (('#D4D6D8', v[1]) if v[0] == '#B8BBBE' else v)) for k, v in SCHEMES['H']['c'].items()})
SCHEMES['H2'] = dict(SCHEMES['H'], title='H2 Dark grey + black, front well black', rule='As H (PETG HF Dark Gray body, Black face / hand / wheels, light-grey handle + shoulder caps) + the front well of the base in Black', c=dict(SCHEMES['H']['c'], indent=('#151516', 'm'), indent_m=('#151516', 'm')))
SCHEMES['H3'] = dict(SCHEMES['H'], title='H3 Dark grey + black, front well + column front panel light grey', rule='As H, but the front well of the base and the column front panel in light grey (PETG HF Gray)', c=dict(SCHEMES['H']['c'], indent=('#B8BBBE', 'm'), face=('#B8BBBE', 'm')))
SCHEMES['HP'] = dict(SCHEMES['H'], title='Body grey matched to the product photo (#6E7072) + black + light-grey trim', rule='Body and arms #6E7072 (sampled look of the Bambu product photo); Black face, cameras, wheels, hand; light grey handle + shoulder caps',
    c={k: (('#6E7072', v[1]) if v[0] == '#3E3F42' else v) for k, v in SCHEMES['H']['c'].items()})
SCHEMES['HP2'] = dict(SCHEMES['HP'], title='Photo grey #6E7072, front well black', c=dict(SCHEMES['HP']['c'], indent=('#151516', 'm'), indent_m=('#151516', 'm')))
SCHEMES['MC'] = dict(SCHEMES['HP2'], title='Bambu PLA Matte Dark Chocolate body (#433A34) + black + light-grey trim', rule='Body and arms Dark Chocolate (#433A34, sampled from the Bambu photo); Black face, cameras, wheels, hand, front well + valley; light grey handle + shoulder caps',
    c=dict({k: (('#433A34', v[1]) if v[0] == '#6E7072' else v) for k, v in SCHEMES['HP2']['c'].items()}))
SCHEMES['MA'] = dict(SCHEMES['HP2'], title='Bambu PLA Matte Ash Grey body (#6B727B) + black + light-grey trim', rule='Body and arms Ash Grey (#6B727B, sampled from the Bambu photo); Black face, cameras, wheels, hand, front well + valley; light grey handle + shoulder caps',
    c=dict({k: (('#6B727B', v[1]) if v[0] == '#6E7072' else v) for k, v in SCHEMES['HP2']['c'].items()}))
SCHEMES['MK'] = dict(SCHEMES['HP2'], title='Bambu PLA Matte Charcoal body (#222225) + black + light-grey trim', rule='Body and arms Charcoal (#222225, sampled from the Bambu photo); Black face, cameras, wheels, hand, front well + valley; light grey handle + shoulder caps',
    c=dict({k: (('#222225', v[1]) if v[0] == '#6E7072' else v) for k, v in SCHEMES['HP2']['c'].items()}))
def _M(title, upper, lower, arm, acc, trim, hand=None):
    c = S(column=(upper, 'm'), crown=(upper, 'm'), handle=(trim, 'm'), grip=(trim, 'm'), crown_front=(acc, 'm'), carriage=(lower, 'm'), arm=(arm, 'm'), joint=(arm, 'm'),
          hub_cap=(trim, 'm'), wrist_j=(hand or acc, 'm'), gripper=(hand or acc, 'm'), grip_func=(hand or acc, 'm'), base=(lower, 'm'), dome=(lower, 'm'), wheel=('#151516', 'm'),
          face=(acc, 'm'), camera=(acc, 'g'), estop=(upper, 'm'), metal=(upper, 's'), metal_arm=(arm, 's'), metal_base=(lower, 's'), indent=(acc, 'm'), indent_m=(acc, 'm'))
    return dict(title=title, bg='#ecedee', c=c, rule=title)
CH = '#1C1C1E'
for k_, a_ in {
    'M1': ('1 Nardo Gray + Charcoal + Bone White trim', '#636365', '#636365', '#636365', CH, '#DED9CE'),
    'M2': ('2 Ash Gray + Charcoal + Marine Blue trim', '#6A717A', '#6A717A', '#6A717A', CH, '#17588D'),
    'M3': ('3 Dark Chocolate + Charcoal + Desert Tan trim', '#413833', '#413833', '#413833', CH, '#B1A176'),
    'M4': ('4 Dark Blue + Charcoal + Ivory White trim', '#202E4A', '#202E4A', '#202E4A', CH, '#CAC9C5'),
    'M5': ('5 Ivory White top, Nardo Gray base, Charcoal face, Mandarin Orange trim', '#CAC9C5', '#636365', '#CAC9C5', CH, '#E9824A'),
    'M6': ('6 Dark Green + Charcoal + Desert Tan trim', '#465134', '#465134', '#465134', CH, '#B1A176'),
    'M7': ('7 Bone White top, Latte Brown base, Charcoal face, Dark Chocolate hands', '#DED9CE', '#937966', '#DED9CE', CH, '#937966', '#413833'),
    'M8': ('8 Charcoal body, Nardo Gray arms, Mandarin Orange handle', '#222225', '#222225', '#636365', '#0D0D0F', '#E9824A'),
}.items(): SCHEMES[k_] = _M(*a_)
for k_, a_ in {
    'D1': ('D1 Nardo Gray body, Charcoal arms, Bone White trim', '#636365', '#636365', '#2A2A2D', CH, '#DED9CE'),
    'D2': ('D2 Dark Blue + Charcoal + Mandarin Orange trim', '#202E4A', '#202E4A', '#202E4A', CH, '#E9824A'),
    'D3': ('D3 Dark Brown + Charcoal + Desert Tan trim', '#5D4D44', '#5D4D44', '#5D4D44', CH, '#B1A176'),
    'D4': ('D4 Dark Chocolate top, Charcoal base, Latte Brown trim', '#413833', '#26262A', '#413833', CH, '#937966'),
    'D5': ('D5 Charcoal body, Ash Gray arms, Bone White trim', '#26262A', '#26262A', '#6A717A', '#0D0D0F', '#DED9CE'),
    'D6': ('D6 Dark Green top, Charcoal base, Bone White trim', '#465134', '#26262A', '#465134', CH, '#DED9CE'),
    'D7': ('D7 Nardo Gray top, Charcoal base, Scarlet Red trim', '#636365', '#26262A', '#636365', CH, '#B3302F'),
    'D8': ('D8 Dark Blue top, Charcoal base, Ash Gray arms, Bone White trim', '#202E4A', '#26262A', '#6A717A', CH, '#DED9CE'),
}.items(): SCHEMES[k_] = _M(*a_)
SV, LG, GR, BK = '#ACADAF', '#BBBBBB', '#7A7573', '#161617'   # Bambu PLA Basic Silver 10102, Light Gray 10104, Gray 10103, Black 10101 (sampled from store photos)
for k_, a_ in {
    'X1': ('X1 H3C: Silver body + arms; Black face, crown + hand (PLA Basic Silver / Black)', SV, SV, SV, BK, BK, BK),
    'X2': ('X2 H3C: Silver upper + arms; Black base, face + hand (PLA Basic Silver / Black)', SV, BK, SV, BK, BK, BK),
    'X3': ('X3 H3C: Silver body, Gray arms; Black face, crown + hand (PLA Basic Silver / Gray / Black)', SV, SV, GR, BK, BK, BK),
    'X4': ('X4 H3C: Light Gray body + arms; Black face, crown + hand (PLA Basic Light Gray / Black)', LG, LG, LG, BK, BK, BK),
}.items(): SCHEMES[k_] = _M(*a_)
for k_ in ('X1', 'X2', 'X3', 'X4'): SCHEMES[k_]['c']['crown'] = (BK, 'm')
# round 10 (12-18): silver satin + darker so it reads as metal not white; bare column extrusion toned down so the frame recedes
SVS, DG, PG = '#9C9DA0', '#515151', '#A3A6A8'   # Silver (satin render), PETG HF Dark Gray, PETG HF Gray (approx.)
for k_, a_ in {
    'X5': ('X5 Satin Silver upper + arms; Black base, carriage, crown, face + hand; dark extrusion', SVS, BK, SVS, BK, BK, BK),
    'X6': ('X6 All PETG HF tonal: Black base + crown, Dark Gray column + carriage, Gray arms, Black hand', DG, BK, PG, BK, BK, BK),
    'X7': ('X7 PETG HF Gray body; Black crown, arms + hand (arms dark to hide hardware)', PG, PG, BK, BK, BK, BK),
    'X8': ('X8 Black body; Satin Silver arms as the hero; Black hand', BK, BK, SVS, BK, SVS, BK),
}.items(): SCHEMES[k_] = _M(*a_)
for k_ in ('X5', 'X6', 'X7', 'X8'): SCHEMES[k_]['c']['crown'] = (BK, 'm'); SCHEMES[k_]['c']['face'] = (BK, 'g')
for k_ in ('X5', 'X8'):
    for g_ in ('column', 'arm', 'joint', 'metal', 'metal_arm'):
        if SCHEMES[k_]['c'][g_][0] == SVS: SCHEMES[k_]['c'][g_] = (SVS, 's')
SCHEMES['X5']['c']['carriage'] = (BK, 'm'); SCHEMES['X5']['c']['bare'] = ('#5E5F62', 's')
SCHEMES['X6']['c']['carriage'] = (DG, 'm'); SCHEMES['X6']['c']['bare'] = ('#3C3C3E', 's')
SCHEMES['X7']['c']['bare'] = ('#6E6F72', 's'); SCHEMES['X8']['c']['bare'] = ('#2E2E30', 's')
# X5 + painted arm interior (user 12-18): the arm's sheet-metal frame sprayed, printed arm covers stay Silver
import copy as _cp
for k_, (col_, nm_) in {'X5a': ('#141415', 'satin black'), 'X5b': ('#3A3A3C', 'satin dark grey')}.items():
    SCHEMES[k_] = _cp.deepcopy(SCHEMES['X5']); SCHEMES[k_]['c']['metal_arm'] = (col_, 's')
    SCHEMES[k_]['title'] = SCHEMES[k_]['rule'] = 'X5 + arm metal frame painted ' + nm_ + ' (printed arm covers Silver)'
# no arm covers (user 12-18 "what if we had no covers and painted arms?"): hide every printed arm cover, paint the sheet metal
for k_, (col_, nm_) in {'X5n': ('#9C9DA0', 'Silver-grey'), 'X5nb': ('#141415', 'satin black')}.items():
    SCHEMES[k_] = _cp.deepcopy(SCHEMES['X5']); SCHEMES[k_]['c']['metal_arm'] = (col_, 's')
    SCHEMES[k_]['hide'] = r'^(CV|CAP4|CAP5|CPG )'
    SCHEMES[k_]['title'] = SCHEMES[k_]['rule'] = 'X5 body, NO arm covers: arm sheet metal painted ' + nm_ + ' (motors as bought)'
# lightly covered (user 12-18): bare arms painted satin black, a few printed covers kept as Silver accents
_LK = {
    'L1': ('joint caps only (round hub + elbow knuckle discs)', r'^(CV1_hub|CV2_knuckle)'),
    'L2': ('forearm shells only (one long silver piece per arm)', r'^CV3_'),
    'L3': ('outer side shells only (outside faces silver, inside bare)', r'^(CV1_hub|CV2_out|CV2_knuckle|CV3_out|CV4_out)'),
    'L4': ('hands + joint caps (gripper covers, hub + knuckle)', r'^(CV1_hub|CV2_knuckle|CV_GR|CPG )'),
    'L5': ('upper arm + forearm shells, bare shoulder + wrist', r'^(CV2_|CV3_)'),
}
for k_, (nm_, keep_) in _LK.items():
    SCHEMES[k_] = _cp.deepcopy(SCHEMES['X5']); SCHEMES[k_]['c']['metal_arm'] = ('#141415', 's')
    SCHEMES[k_]['hide'] = r'^(?!' + keep_[1:] + r')(CV|CAP4|CAP5|CPG )'
    SCHEMES[k_]['recolor'] = [(r'^LT', ('#161617', 'm'))]
    SCHEMES[k_]['title'] = SCHEMES[k_]['rule'] = k_ + ' Bare black arms + Silver accents: ' + nm_
SCHEMES['L4']['recolor'] = [(r'^LT', ('#161617', 'm')), (r'^(CV_GR|CPG )', (SVS, 's'))]
for k_ in list(_LK):   # same, with the carriage Silver (user 12-18 "what if u make the carriage silver")
    SCHEMES[k_ + 'c'] = _cp.deepcopy(SCHEMES[k_]); SCHEMES[k_ + 'c']['c']['carriage'] = (SVS, 's')
    SCHEMES[k_ + 'c']['title'] = SCHEMES[k_ + 'c']['rule'] = SCHEMES[k_]['title'] + '; carriage Silver'
# Helpful Machines logo as a sticker, Bambu-style (user 12-18): small wordmark, light on black panels, dark on silver
# S0 baseline (user 12-18 "i like the silver carriage look", "remove logo for now"): X5 body + silver carriage, bare satin-black arms, no logo
SCHEMES['S0'] = _cp.deepcopy(SCHEMES['X5nb']); SCHEMES['S0']['c']['carriage'] = (SVS, 's')
SCHEMES['S0']['recolor'] = [(r'^LT', ('#161617', 'm'))]
SCHEMES['S0']['title'] = SCHEMES['S0']['rule'] = 'S0 Baseline: silver carriage + column, black base + crown, bare satin-black arms, no logo'
_SB = {
    'SB1': ('front well walls + well tray silver (a silver scoop in the black base)', r'(\[well\]$|^BWT)'),
    'SB2': ('rear battery dome silver (echoes the silver carriage)', r'^DM-'),
    'SB3': ('small accents only: top PC cap + side inlet pod silver', r'^(BPC|SP1S)'),
    'SB4': ('well + PC cap + inlet pod silver', r'(\[well\]$|^BWT|^BPC|^SP1S)'),
}
for k_, (nm_, rx_) in _SB.items():
    SCHEMES[k_] = _cp.deepcopy(SCHEMES['S0']); SCHEMES[k_]['recolor'] = [(r'^LT', ('#161617', 'm')), (rx_, (SVS, 's'))]
    SCHEMES[k_]['title'] = SCHEMES[k_]['rule'] = k_ + ' S0 + base silver accent: ' + nm_
SCHEMES['LG1'] = _cp.deepcopy(SCHEMES['L3c']); SCHEMES['LG1']['title'] = SCHEMES['LG1']['rule'] = 'Logo A: light wordmark on the black crown front + the black base side (on L3, silver carriage)'
SCHEMES['LG1']['decals'] = [('hm_light.png', (124, 0, 1272), (1, 0, 0), 150), ('hm_light.png', (-60, -323, 205), (0, -1, 0), 220)]
SCHEMES['LG2'] = _cp.deepcopy(SCHEMES['L3c']); SCHEMES['LG2']['title'] = SCHEMES['LG2']['rule'] = 'Logo B: dark badge on the silver carriage front corner + light wordmark on the base front lip (on L3, silver carriage)'
SCHEMES['LG2']['decals'] = [('hm_dark.png', (390, -215, 590), (1, 0, 0), 130), ('hm_light.png', (403, 0, 120), (1, 0, 0), 200)]
SCHEMES['HL'] = dict(SCHEMES['H'], title='H Dark grey + black + light-grey trim: lift top / bottom', views=SCHEMES['J4L']['views'])
for k_ in list(SCHEMES):
    if k_.startswith('J') and k_ != 'J4L': SCHEMES[k_ + 'p'] = dict(SCHEMES[k_], views=JP, title=SCHEMES[k_]['title'] + ' (poses)')
FIX = dict(bare=('#c9ccd1', 's'), wheel=('#2a2a2c', 'm'), grip_func=('#2a2a2c', 'm'), tpu=('#3b3c3f', 'm'), motor=('#202022', 's'), rotor=('#38383b', 's'))

# ---------------- geometry ----------------
def kid(l): return hashlib.md5(json.dumps((l['did'], l['mv'], l['ver'], l['eid'], l['pid'], l['cfg'])).encode()).hexdigest()[:12]
LINKRE = [(0, r'^(B0 |LT)'), (1, r'^(B1 |B1_R |B1o |DBL |CV1_)'), (2, r'^(B2|CV2_)'), (3, r'^(B3|CV3_|CAP4 )'), (4, r'^(B4|CV4_|CAP5 )'), (5, r'^(B5 |CV5_)'), (6, r'^CPG ')]
def arm_link(l):
    if not l['top'].startswith('Arm V2'): return None
    if any(n.startswith('Gripper V2 asm') for n in l['names'][1:-1]): return 6
    for li, rx in LINKRE:
        if re.match(rx, l['name']): return li
    raise SystemExit('no link for ' + l['name'])
ARM_T = {}
TAGS = {}
RIDE = set()   # id(V) of parts that ride the lift carriage
RIDE_RE = re.compile(r'^(Carriage plate|Gusset|Seat plate|80-20|block_hgh)')     # id(V) -> (side, link)
def load_pose(pose):
    L = json.load(open(W + f'leaves_vis_{pose}.json')); items = []; miss = []
    for l in L:
        f = W + 'tess/' + kid(l) + '.npz'
        if not os.path.exists(f): miss.append(l['name']); continue
        d = np.load(f); T = np.array(l['T']).reshape(4, 4); V = d['P'] @ T[:3, :3].T + T[:3, 3] * 1000; F = d['F']
        if len(F) == 0: continue
        if l['name'].startswith('C2 crown'):           # split the one-part crown: body / handle (grip = handle underside) / front face
            c = V[F].mean(1); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
            hd = c[:, 2] > 1362.0; gr = hd & (n[:, 2] < -0.5); hd &= ~gr; fr = (c[:, 2] <= 1362.0) & (np.abs(n[:, 0]) > 0.6) & (c[:, 0] > 100.0)
            bd = ~(hd | gr | fr)
            for tag, m in (('[body]', bd), ('[handle]', hd), ('[grip]', gr), ('[front]', fr)):
                if m.any(): items.append((l['name'] + ' ' + tag, group(l['name'] + ' ' + tag, l['top']), V, F[m], None))
            continue
        if l['name'].startswith('BF-') or (l['name'].startswith('BM-') and os.environ.get('VALLEY')):                # base front shell: the well (front indent) walls vs the outer shell
            c = V[F].mean(1); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
            w = (np.abs(c[:, 1]) < 185.0) & (c[:, 2] > 200.0) & (c[:, 0] > (float(os.environ.get('BMX', '105')) if l['name'].startswith('BM-') else -1e9)) & ~((n[:, 0] > 0.7) & (c[:, 0] > 395.0)) & ~((n[:, 2] > 0.7) & (c[:, 2] > 290.0))
            items.append((l['name'] + ' [well]', 'indent', V, F[w], None)); items.append((l['name'], 'base', V, F[~w], None)); continue
        if l['name'].startswith('CT1 ') and os.environ.get('VALLEY'):   # column tier 1: the side walls of the front valley below the carriage
            c = V[F].mean(1); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
            w = (c[:, 0] > float(os.environ.get('VX', '40'))) & (np.abs(n[:, 1]) > 0.7) & (c[:, 2] < float(os.environ.get('VZ', '420')))
            items.append((l['name'] + ' [valley]', 'indent', V, F[w], None)); items.append((l['name'], 'column', V, F[~w], None)); continue
        if l['name'].startswith('CV1_hub'):            # shoulder hub cover: flat outer cap discs vs the drum
            n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; cy = np.abs(V[F].mean(1)[:, 1]); cp = (np.abs(n[:, 1]) > 0.9) & (cy > np.abs(V[:, 1]).mean())   # outboard face only
            items.append((l['name'] + ' [cap]', 'hub_cap', V, F[cp], None))
            items.append((l['name'], 'hub', V, F[~cp], None))
        else: items.append((l['name'], group(l['name'], l['top']), V, F, tuple(d['col'][:3] / 255.0) if 'col' in d.files else None))
        if l['top'].startswith('Carriage cover') or (l['top'] == 'Lift asm' and RIDE_RE.match(l['name']) and not (l['name'].startswith('80-20') and np.ptp(V[:, 2]) > 100)): RIDE.add(id(V))   # 80-20: crossbar only, not the uprights
        li = arm_link(l)
        if li is not None: TAGS[id(V)] = ('R' if l['top'].endswith('R asm') else 'L', li)
    # arm motors (local arm_v2b, home pose) placed on the Onshape part of the same link
    A = np.load(W + 'arm_local.npz'); keys = sorted({k.rsplit('|', 1)[0] for k in A.files})
    LINK = {'J1': 0, 'J1rot': 1, 'J2': 1, 'J2rot': 2, 'J3': 2, 'J3rot': 3, 'J4': 3, 'J4rot': 4, 'J5': 4, 'J5rot': 5, 'J6': 5, 'J6rot': 6}
    REF = {0: ('B0 shoulder', 'B0 shoulder'), 1: ('B1 yoke', 'B1_R yoke'), 2: ('B2u upper', 'B2u_R upper'), 3: ('B3u forearm', 'B3u_R forearm'),
           4: ('B4 elbow', 'B4_R elbow'), 5: ('B5 roll', 'B5 roll'), 6: ('BP base plate', 'BP base plate')}
    for side, top, R in (('L', 'Arm V2 L asm', False), ('R', 'Arm V2 R asm', True)):
        Mi = np.diag([1, -1 if R else 1, 1])
        for k in keys:
            kind, nm = k.split('|')
            if kind not in ('motor', 'rotor'): continue
            pref = REF[3][1 if R else 0]   # one pose only (Rest = Design): every motor rides the verified B3u frame, as in round 1
            lr = next(x for x in L if x['top'] == top and x['name'].startswith(pref))
            T = np.array(lr['T']).reshape(4, 4); V = A[k + '|V'] @ Mi.T; F = A[k + '|F'][:, ::-1] if R else A[k + '|F']
            ARM_T[side] = T; Vw = V @ T[:3, :3].T + T[:3, 3] * 1000; TAGS[id(Vw)] = (side, LINK[nm])
            items.append((f'{nm} motor {side}', kind, Vw, F, None))
    return items, miss

# ---------------- arm articulation (arm_v2b.AXES, left-arm frame A; right arm = y mirror) ----------------
Z2, L1, L2, RISE, D45 = 162.2, 264.0, 245.0, 130.0, 86.0; X3, Z3 = L1, Z2; X4, Z4 = L1 + L2, Z2 + RISE; X5 = X4 + D45; TSH5 = 0.762
AXES = {1: ((0, 0, 0), (0, 0, 1)), 2: ((0, 0, Z2), (0, -1, 0)), 3: ((X3, 0, Z3), (0, -1, 0)), 4: ((X4, 0, Z4), (0, -1, 0)), 5: ((X5, 0, 0), (0, 0, 1)), 6: ((0, 0, Z4 - TSH5), (1, 0, 0))}
def rodrigues(a, deg):
    a = np.asarray(a, float); a /= np.linalg.norm(a); t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
def articulate(items, Q):
    """Q = {'L': {j: deg}, 'R': {j: deg}, '_dz': lift offset mm}; same joint angles on R give the mirror-image pose"""
    out = []; dz = Q.get('_dz', 0.0)
    for it in items:
        tg = TAGS.get(id(it[2])); rid = id(it[2]) in RIDE
        if tg is None:
            if rid and dz:
                Vn = it[2] + np.array([0, 0, dz]); RIDE.add(id(Vn)); out.append((it[0], it[1], Vn, it[3], it[4]))
            else: out.append(it)
            continue
        side, li = tg; q = Q.get(side) or {}; T = ARM_T[side]; R_, t_ = T[:3, :3], T[:3, 3] * 1000
        P = (it[2] - t_) @ R_
        if side == 'R': P[:, 1] *= -1
        for j in sorted(q, reverse=True):
            if q[j] and li >= j:
                p, a = AXES[j]; P = (P - p) @ rodrigues(a, q[j]).T + p
        if side == 'R': P[:, 1] *= -1
        Vn = P @ R_.T + t_ + np.array([0, 0, dz]); TAGS[id(Vn)] = tg; out.append((it[0], it[1], Vn, it[3], it[4]))
    return out
POSES = {
 'counter': {'L': {1: -6, 2: -45, 3: 55, 4: -40}, 'R': {1: -6, 2: -45, 3: 55, 4: -40}},   # checked: >= 18 mm arm-to-body
 'top_fwd': {'L': {}, 'R': {}, '_dz': 1188.5 - 591.3},   # lift at the top: bar top 1188.5 (J2 1350.7), arms at the Onshape home
 'bottom_park': {'L': {2: 186, 3: -181.5, 4: 85}, 'R': {2: 186, 3: -181.5, 4: 85}, '_dz': 388.5 - 591.3},   # bottom: bar top 388.5 (J2 550.7); arm_v2b park
 'wave': {'R': {1: 75, 2: 40, 3: 70, 4: 0, 6: 20}, 'L': {1: 10, 2: -10, 3: -80}},   # checked: >= 80 mm arm-to-body
}
def clearance(items):
    from scipy.spatial import cKDTree
    arm = [it for it in items if TAGS.get(id(it[2])) and TAGS[id(it[2])][1] >= 2]
    rest = np.concatenate([it[2] for it in items if not TAGS.get(id(it[2]))])
    tr = cKDTree(rest[::2]); res = []
    for it in arm:
        d, _ = tr.query(it[2][::3]); res.append((round(float(d.min()), 1), it[0][:40]))
    L_ = np.concatenate([it[2] for it in items if TAGS.get(id(it[2])) and TAGS[id(it[2])][0] == 'L' and TAGS[id(it[2])][1] >= 2])
    R_ = np.concatenate([it[2] for it in items if TAGS.get(id(it[2])) and TAGS[id(it[2])][0] == 'R' and TAGS[id(it[2])][1] >= 2])
    dLR = float(cKDTree(L_[::3]).query(R_[::3])[0].min())
    return sorted(res)[:6], round(dLR, 1)

# ---------------- VTK scene ----------------
WPX, HPX = 900, 1000
def build(items, bg):
    ren = vtk.vtkRenderer(); ren.SetBackground(*H(bg))
    acts = []
    for name, g, V, F, oc in items:
        pts = vtk.vtkPoints(); pts.SetData(numpy_to_vtk(np.ascontiguousarray(V, np.float64), deep=True))
        F64 = np.ascontiguousarray(F, np.int64); cells = vtk.vtkCellArray()
        cells.SetData(numpy_to_vtkIdTypeArray(np.arange(0, 3 * len(F64) + 1, 3, dtype=np.int64), deep=True), numpy_to_vtkIdTypeArray(F64.ravel(), deep=True))
        pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells)
        nf = vtk.vtkPolyDataNormals(); nf.SetInputData(pd); nf.SplittingOn(); nf.SetFeatureAngle(35)
        mp = vtk.vtkPolyDataMapper(); mp.SetInputConnection(nf.GetOutputPort()); mp.ScalarVisibilityOff()
        a = vtk.vtkActor(); a.SetMapper(mp); ren.AddActor(a); acts.append((a, g, name, oc))
    ALL = np.concatenate([i[2] for i in items])
    # ground with a soft contact shadow: footprint of everything below 260 mm, blurred twice (contact + ambient)
    x0, x1, y0, y1 = -3000, 3600, -3300, 3300; N = 1100
    img = Image.new('L', (N, N), 0); dr = ImageDraw.Draw(img); img2 = Image.new('L', (N, N), 0); dr2 = ImageDraw.Draw(img2)
    sx = lambda x: (x - x0) / (x1 - x0) * N; sy = lambda y: (y1 - y) / (y1 - y0) * N
    for name, g, V, F, oc in items:
        c = V[F].mean(1)
        for m, d_ in ((c[:, 2] < 70, dr), (c[:, 2] >= 70, dr2)):
            for t in F[m][::1 if d_ is dr else 3]:
                dr_pts = [(sx(V[i, 0]), sy(V[i, 1])) for i in t]; d_.polygon(dr_pts, fill=255)
    s1 = np.asarray(img.filter(ImageFilter.GaussianBlur(4)), float) / 255; s2 = np.asarray(img.filter(ImageFilter.GaussianBlur(28)), float) / 255
    s3 = np.asarray(img2.filter(ImageFilter.GaussianBlur(40)), float) / 255
    sh = np.clip(0.55 * s1 + 0.35 * s2 + 0.12 * s3, 0, 0.8)
    tex = (np.array(H(bg))[None, None, :] * (1 - sh[..., None]) * 255).astype(np.uint8)[::-1].copy()
    im = vtk.vtkImageData(); im.SetDimensions(N, N, 1); arr = numpy_to_vtk(tex.reshape(-1, 3), deep=True); arr.SetNumberOfComponents(3); im.GetPointData().SetScalars(arr)
    t = vtk.vtkTexture(); t.SetInputData(im); t.InterpolateOn()
    ps = vtk.vtkPlaneSource(); ps.SetOrigin(x0, y0, -0.5); ps.SetPoint1(x1, y0, -0.5); ps.SetPoint2(x0, y1, -0.5)
    gm = vtk.vtkPolyDataMapper(); gm.SetInputConnection(ps.GetOutputPort()); ga = vtk.vtkActor(); ga.SetMapper(gm); ga.SetTexture(t)
    ga.GetProperty().LightingOff(); ren.AddActor(ga)
    win = vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.AddRenderer(ren); win.SetSize(WPX, HPX); win.SetMultiSamples(8)
    lk = vtk.vtkLightKit(); lk.SetKeyLightIntensity(1.0); lk.SetKeyToFillRatio(1.7); lk.SetKeyToHeadRatio(2.6); lk.SetKeyToBackRatio(3.0)
    lk.SetKeyLightElevation(50); lk.SetKeyLightAzimuth(20)
    if sum(H(bg)) < 1.0: lk.SetKeyLightIntensity(1.15); lk.SetKeyToFillRatio(1.3); lk.SetKeyToBackRatio(1.4)   # dark scheme: more fill + rim to separate grey from backdrop
    lk.AddLightsToRenderer(ren)
    return ren, win, acts, ALL

def add_decal(ren, png, c, nrm, width, off=0.8):
    """Flat sticker: png (RGBA) centred at c on a face with outward normal nrm (+x/-x/+y/-y), width in mm, reads left->right for a viewer facing the face."""
    up = np.array([0, 0, 1.0]); n = np.array(nrm, float); u = np.cross(-n, up)   # viewer looks along -n; right = (-n) x up
    rd = vtk.vtkPNGReader(); rd.SetFileName(png); rd.Update(); dx, dy, _ = rd.GetOutput().GetDimensions(); h = width * dy / dx
    o = np.array(c, float) + n * off - u * width / 2 - up * h / 2
    ps = vtk.vtkPlaneSource(); ps.SetOrigin(*o); ps.SetPoint1(*(o + u * width)); ps.SetPoint2(*(o + up * h))
    t = vtk.vtkTexture(); t.SetInputConnection(rd.GetOutputPort()); t.InterpolateOn()
    m = vtk.vtkPolyDataMapper(); m.SetInputConnection(ps.GetOutputPort()); a = vtk.vtkActor(); a.SetMapper(m); a.SetTexture(t)
    pr = a.GetProperty(); pr.SetAmbient(0.45); pr.SetDiffuse(0.6); pr.SetSpecular(0.05); ren.AddActor(a)

def paint(acts, sc):
    C = dict(FIX); C.update(SCHEMES[sc]['c'])
    for k_, fb in (('hub', 'joint'), ('knuckle', 'joint'), ('wrist_j', 'joint'), ('metal_base', 'base'), ('hub_cap', 'hub'), ('indent', 'base'), ('indent_m', 'metal')):
        if k_ not in C and fb in C: C[k_] = C[fb]
    HIDE = re.compile(SCHEMES[sc]['hide']) if SCHEMES[sc].get('hide') else None
    for a, g, n, oc in acts:
        a.SetVisibility(0 if (HIDE and HIDE.search(n)) else 1)
        col, fin = C.get(g, (None, 'm'))
        for rx_, cf_ in SCHEMES[sc].get('recolor', []):
            if re.search(rx_, n): col, fin = cf_; break
        col = col; p = a.GetProperty(); p.LightingOn(); p.SetSpecularColor(1, 1, 1)
        if col is None:            # vendor parts keep their Onshape appearance colour
            rgb, fin = (oc if oc is not None else H('#2b2b2d')), 's'
        else: rgb = H(col)
        p.SetColor(*rgb)
        if fin == 'm': p.SetAmbient(0.16); p.SetDiffuse(0.86); p.SetSpecular(0.06); p.SetSpecularPower(12)
        elif fin == 's': p.SetAmbient(0.18); p.SetDiffuse(0.78); p.SetSpecular(0.28); p.SetSpecularPower(22)
        elif fin == 'g': p.SetAmbient(0.15); p.SetDiffuse(0.6); p.SetSpecular(0.7); p.SetSpecularPower(70)
        elif fin == 'e': p.LightingOff()

def cam_parallel(ren, ALL, d, scale_pad=1.05):
    cam = ren.GetActiveCamera(); cam.SetWindowCenter(0, 0); d = np.asarray(d, float); d /= np.linalg.norm(d)
    rt = np.cross(d, [0, 0, 1.0]); rt /= np.linalg.norm(rt); up = np.cross(rt, d)
    S_ = ALL[::7]; u = S_ @ rt; v = S_ @ up; w_ = S_ @ d
    fc = rt * (u.min() + u.max()) / 2 + up * (v.min() + v.max()) / 2 + d * (w_.min() + w_.max()) / 2
    cam.ParallelProjectionOn(); cam.SetFocalPoint(*fc); cam.SetPosition(*(fc + 7000 * d)); cam.SetViewUp(*up)
    cam.SetParallelScale(scale_pad * max((v.max() - v.min()) / 2, (u.max() - u.min()) / 2 * HPX / WPX)); ren.ResetCameraClippingRange()
def cam_eye(ren, tz=1150.0):
    cam = ren.GetActiveCamera(); cam.ParallelProjectionOff()
    tgt = np.array([380.0, 0.0, tz]); pos = tgt + np.array([0.80 * 3500, -0.60 * 3500, -50.0])   # eye at 1.10 m, looking slightly up
    cam.SetFocalPoint(*tgt); cam.SetPosition(*pos); cam.SetViewUp(0, 0, 1); cam.SetViewAngle(30); cam.SetWindowCenter(0.0, float(os.environ.get('WCY', '-0.5')))
    ren.ResetCameraClippingRange()
def cam_turret(ren):
    cam = ren.GetActiveCamera(); cam.ParallelProjectionOff()
    tgt = np.array([300.0, -238.0, 655.0]); pos = tgt + np.array([620.0, -560.0, 330.0])
    cam.SetFocalPoint(*tgt); cam.SetPosition(*pos); cam.SetViewUp(0, 0, 1); cam.SetViewAngle(27); ren.ResetCameraClippingRange()

CLS = [('white', (1, 1, 1)), ('light grey', (.6, .6, .6)), ('dark grey', (.3, .3, .3)), ('black', (0, 0, 0)), ('accent', (1, .5, 0))]
def cls_of(rgb):
    r, g, b = rgb; lum = .2126 * r + .7152 * g + .0722 * b
    if max(rgb) - min(rgb) > .25 and lum > .15: return 4
    return 0 if lum >= .86 else 1 if lum >= .5 else 2 if lum >= .17 else 3
def measure(ren, win, acts, sc):
    from vtk.util.numpy_support import vtk_to_numpy
    keep = [(a.GetProperty().GetColor(), a.GetProperty().GetLighting()) for a, g, n, oc in acts]
    others = [x for x in ren.GetActors() if all(x is not a for a, _, _, _ in acts)]
    for x in others: x.VisibilityOff()
    bg = ren.GetBackground(); ren.SetBackground(1, 0, 1); win.SetMultiSamples(0)
    for (a, g, n, oc), (col, li) in zip(acts, keep): a.GetProperty().SetColor(*CLS[cls_of(col)][1]); a.GetProperty().LightingOff()
    win.Render(); f = vtk.vtkWindowToImageFilter(); f.SetInput(win); f.ReadFrontBufferOff(); f.Update()
    im = vtk_to_numpy(f.GetOutput().GetPointData().GetScalars())[:, :3].astype(int)
    if os.environ.get('MEASDBG'):
        from PIL import Image as _I; _I.fromarray(im.reshape(HPX, WPX, 3)[::-1].astype(np.uint8)).save(R2 + f'_meas_{sc}.png')
        u, c_ = np.unique(im, axis=0, return_counts=True); print('MEAS colours', [(tuple(x), int(y)) for x, y in zip(u, c_) if y > 2000], flush=True)
    fg = im[~((im[:, 0] > 200) & (im[:, 1] < 60) & (im[:, 2] > 200))]
    ref = np.array([c for _, c in CLS]) * 255; near = np.argmin(((fg[:, None, :] - ref[None]) ** 2).sum(-1), axis=1)
    cnt = [int((near == i).sum()) for i in range(len(CLS))]; tot = max(sum(cnt), 1)
    for (a, g, n, oc), (col, li) in zip(acts, keep): a.GetProperty().SetColor(*col); a.GetProperty().SetLighting(li)
    for x in others: x.VisibilityOn()
    ren.SetBackground(*bg); win.SetMultiSamples(8)
    return {CLS[i][0]: round(100 * c / tot) for i, c in enumerate(cnt)}

def snap(win, path):
    win.Render(); f = vtk.vtkWindowToImageFilter(); f.SetInput(win); f.ReadFrontBufferOff(); f.Update()
    wr = vtk.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(f.GetOutputPort()); wr.Write()

def caption(path, title, sub, dark=False):
    im = Image.open(path).convert('RGB'); w, h = im.size; band = 84
    c = Image.new('RGB', (w, h + band), (250, 250, 250)); c.paste(im, (0, 0)); d = ImageDraw.Draw(c)
    d.text((w // 2, h + 28), title, font=ImageFont.truetype(BOLD, 28), fill=(30, 30, 32), anchor='mm')
    d.text((w // 2, h + 62), sub, font=ImageFont.truetype(REG, 18), fill=(90, 90, 95), anchor='mm'); c.save(path)

def sheet(paths, cols, out, title, sub=None):
    ims = [Image.open(p) for p in paths]; w, h = ims[0].size; pad = 14; rows = (len(ims) + cols - 1) // cols
    if sub:
        import textwrap; mx = max(40, int((cols * w) / 11.5)); sub = '\n'.join(textwrap.fill(x, mx) for x in sub.split('\n'))
    top = (92 + 30 * sub.count('\n')) if sub else 62
    s = Image.new('RGB', (cols * w + (cols + 1) * pad, rows * h + (rows + 1) * pad + top), (255, 255, 255)); d = ImageDraw.Draw(s)
    d.text((pad, 14), title, font=ImageFont.truetype(BOLD, 32), fill=(20, 20, 20))
    if sub:
        for i_, ln in enumerate(sub.split('\n')): d.text((pad, 56 + 30 * i_), ln, font=ImageFont.truetype(REG, 22), fill=(70, 70, 74))
    for i, im in enumerate(ims): r, c = divmod(i, cols); s.paste(im, (pad + c * (w + pad), top + pad + r * (h + pad)))
    s.save(out); print('wrote', out, s.size, flush=True)

# Sticker study (user 12-18): Bambu-style big blob + small text, on base sides vs lift (column) sides, yellow vs mono; base vents avoided (BM side vents x -130..130, z 100..180)
_STV = [('v1', None, 'front', '3/4 front'), ('v2', None, 'eye', 'eye level 1.1 m'), ('v3', None, 'side', 'side')]
for k_, nm_, pb_, pc_ in (('SKY', 'yellow', 'st_yel_onblack.png', 'st_yel_onsilver.png'), ('SKM', 'monochrome', 'st_mono_onblack.png', 'st_mono_onsilver.png')):
    b_ = 'SKB' + k_[2]; l_ = 'SKL' + k_[2]
    SCHEMES[b_] = _cp.deepcopy(SCHEMES['SB3']); SCHEMES[b_]['views'] = _STV
    SCHEMES[b_]['decals'] = [(pb_, (-205, -323, 160), (0, -1, 0), 105), (pb_, (-205, 323, 160), (0, 1, 0), 105)]
    SCHEMES[b_]['title'] = SCHEMES[b_]['rule'] = 'Sticker on the BASE sides (rear of each side, clear of the vents), ' + nm_ + ', 105 mm wide'
    SCHEMES[l_] = _cp.deepcopy(SCHEMES['SB3']); SCHEMES[l_]['views'] = _STV
    SCHEMES[l_]['decals'] = [(pc_, (3, -147, 1085), (0, -1, 0), 150), (pc_, (3, 148, 1085), (0, 1, 0), 150)]
    SCHEMES[l_]['title'] = SCHEMES[l_]['rule'] = 'Sticker on the LIFT (column) sides, upper tier, ' + nm_ + ', 150 mm wide'

# Sticker lower on the lift sides (user 12-18 "a bit lower, like in the middle"): centre z 850 -> 790..910, clear of the CT2/CT3 seam at ~920
for k_, nm_, pc_ in (('SKL2Y', 'yellow', 'st_yel_onsilver.png'), ('SKL2M', 'monochrome', 'st_mono_onsilver.png')):
    SCHEMES[k_] = _cp.deepcopy(SCHEMES['SB3']); SCHEMES[k_]['views'] = _STV
    SCHEMES[k_]['decals'] = [(pc_, (3, -147, 850), (0, -1, 0), 150), (pc_, (3, 148, 850), (0, 1, 0), 150)]
    SCHEMES[k_]['title'] = SCHEMES[k_]['rule'] = 'Sticker on the LIFT sides, middle of the column, ' + nm_ + ', 150 mm wide'

# Sticker on the carriage collar sides (user 12-18 "side of the carriage ... never covered"): collar side faces y +-159, x -120..148, z 368..612
SCHEMES['SKCY'] = _cp.deepcopy(SCHEMES['SB3']); SCHEMES['SKCY']['views'] = _STV
SCHEMES['SKCY']['decals'] = [('st_yel_onsilver.png', (-45, -159, 480), (0, -1, 0), 140), ('st_yel_onsilver.png', (-45, 159, 480), (0, 1, 0), 140)]
SCHEMES['SKCY']['title'] = SCHEMES['SKCY']['rule'] = 'Sticker on the CARRIAGE sides, moved toward the rear, yellow, 140 mm wide'

# Carriage-collar sticker centred under the column (user 12-18 "centered in the column"): column x -108..114 -> centre x 3
SCHEMES['SKCC'] = _cp.deepcopy(SCHEMES['SB3']); SCHEMES['SKCC']['views'] = _STV
SCHEMES['SKCC']['decals'] = [('st_yel_onsilver.png', (3, -159, 480), (0, -1, 0), 130), ('st_yel_onsilver.png', (3, 159, 480), (0, 1, 0), 130)]
SCHEMES['SKCC']['title'] = SCHEMES['SKCC']['rule'] = 'Sticker on the carriage sides, centred under the column, yellow, 130 mm wide'

# PLA Matte palette (user 12-18 "ash gray is the silver replacement? charcoal for black with PLA matte?"): Ash Gray 11102 (#9B9EA0), Charcoal 11101 (rendered #262628 so form still reads), all matte
ASH, CHAR = '#9B9EA0', '#262628'
def _matte(t):
    h = t[0].upper()
    if h in (SVS.upper(), SV.upper(), PG.upper()): return (ASH, 'm')
    if h in (BK.upper(), '#161617', '#111112', '#151516'): return (CHAR, 'm')
    return t
SCHEMES['MT'] = _cp.deepcopy(SCHEMES['SKCC'])
SCHEMES['MT']['c'] = {k: (v if re.search(r'arm|metal|motor|rotor|joint|grip|bare|vendor|_wrist', k) else _matte(v)) for k, v in SCHEMES['MT']['c'].items()}   # arms are painted metal: keep true satin black
SCHEMES['MT']['recolor'] = [(rx, _matte(t)) for rx, t in SCHEMES['MT'].get('recolor', [])]
SCHEMES['MT']['views'] = [('v1', None, 'front', '3/4 front'), ('v2', None, 'eye', 'eye level 1.1 m'), ('v3', None, 'side', 'side'), ('v4', None, 'rear', '3/4 rear')]
SCHEMES['MT']['title'] = SCHEMES['MT']['rule'] = 'PLA Matte: Charcoal (black parts) + Ash Gray (silver parts), yellow sticker on the carriage sides'

if __name__ == '__main__':
    want = sys.argv[1]; scs = list(SCHEMES) if want == 'all' else want.split(',')
    views = (sys.argv[sys.argv.index('--views') + 1] if '--views' in sys.argv else 'v1,v2,v3,v4').split(',')
    VN = dict(v1='3/4 front', v2='eye level 1.1 m', v3='3/4 rear (no park pose in Onshape: Rest = Design)')
    scenes = {}
    for pose in ['Design']:
        items, miss = load_pose(pose); print(pose, 'items', len(items), 'missing', miss, flush=True)
        scenes[pose] = items
    if '--turret' in sys.argv:
        ren, win, acts, ALL = build(scenes['Design'], SCHEMES['C2']['bg']); paint(acts, 'C2'); (cam_eye(ren) if os.environ.get('CAMEYE') else cam_turret(ren))
        if '--ids' in sys.argv:
            import colorsys; seen = {}
            for i, (a, g, n, oc) in enumerate(acts):
                k = n.split(' ')[0].replace('_R', ''); seen.setdefault(k, len(seen))
                a.GetProperty().SetColor(*colorsys.hsv_to_rgb((seen[k] * 0.137) % 1, 0.65, 0.95))
            p = R2 + 'turret_ids.png'; snap(win, p)
            pk = vtk.vtkPropPicker(); A2N = {id(a): n for a, g, n, oc in acts}; amap = {a.GetAddressAsString(''): n for a, g, n, oc in acts}
            for xy in os.environ.get('PICK', '').split(';'):
                if not xy: continue
                x, y = map(int, xy.split(',')); pk.Pick(x, HPX - y, 0, ren); a = pk.GetActor()
                print('PICK', xy, amap.get(a.GetAddressAsString('')) if a else None, [round(v) for v in pk.GetPickPosition()], flush=True)
            ren.GetActiveCamera().GetPosition(); json.dump({k: colorsys.hsv_to_rgb((v * 0.137) % 1, 0.65, 0.95) for k, v in seen.items()}, open(W + 'turret_ids.json', 'w')); sys.exit(0)
        p = R2 + 'turret_C2.png'; snap(win, p); caption(p, 'Shoulder turret close-up (C2 colours)', 'right arm shoulder: new J1 loop tray (full round rim) under the shoulder dome'); print('wrote', p); sys.exit(0)
    DEFV = [('v1', None, 'front', '3/4 front'), ('v2', None, 'eye', 'eye level 1.1 m'), ('v3', None, 'rear', '3/4 rear (no park pose in Onshape: Rest = Design)')]
    posed = {None: scenes['Design']}; SPLIT = {}
    for sc in scs:
        VW = SCHEMES[sc].get('views', DEFV); by_pose = {}
        for v in VW:
            if v[0] in views: by_pose.setdefault(v[1], []).append(v)
        for pz, vs in by_pose.items():
            if pz not in posed:
                posed[pz] = articulate(scenes['Design'], POSES[pz]); print('pose', pz, 'clearance', clearance(posed[pz]), flush=True)
            ren, win, acts, ALL = build(posed[pz], SCHEMES[sc]['bg']); paint(acts, sc)
            for d_ in SCHEMES[sc].get('decals', []): add_decal(ren, OUT + 'logo/' + d_[0], d_[1], d_[2], d_[3])
            for vid, _, cm, lab in vs:
                if cm == 'front': cam_parallel(ren, ALL, (1.0, -0.82, 0.45))
                elif cm == 'rear': cam_parallel(ren, ALL, (-1.0, -0.9, 0.5))
                elif cm == 'side': cam_parallel(ren, ALL, (0.18, -1.0, 0.22))
                elif cm == 'eye_hi': cam_eye(ren, 1150.0); ren.GetActiveCamera().SetWindowCenter(0, -0.25); ren.GetActiveCamera().SetViewAngle(36); ren.ResetCameraClippingRange()
                else: cam_eye(ren)
                if vid in ('v1', 'v2'): SPLIT.setdefault(sc, {})[vid] = measure(ren, win, acts, sc); print(sc, vid, 'split', SPLIT[sc][vid], flush=True)
                p = R2 + f'{sc}_{vid}.png'; snap(win, p); caption(p, SCHEMES[sc]['title'], lab); print('wrote', p, flush=True)
            del ren, win, acts
    for sc in scs:
        ps = [R2 + f'{sc}_{v}.png' for v in ('v1', 'v2', 'v3', 'v4') if os.path.exists(R2 + f'{sc}_{v}.png')]
        if not ps: continue
        sub = SCHEMES[sc]['rule'] + '.'
        if sc in SPLIT: sub += '\nMeasured area share of the robot silhouette:  ' + '      '.join(f"{ {'v1': '3/4 front', 'v2': 'eye level'}[v_]}: " + ', '.join(f'{k} {x}%' for k, x in d_.items() if x >= 1) for v_, d_ in SPLIT[sc].items())
        sheet(ps, 2 if len(ps) == 4 else len(ps), R2 + f'{sc}_sheet.png', SCHEMES[sc]['title'], sub)
    if '--icompare' in sys.argv:
        sheet([R2 + f'{x}_{v}.png' for v in ('v1', 'v3') for x in ('I_orange', 'I_blue', 'I_orange_plain')], 3, R2 + 'I_compare.png', 'I Cap accent: orange vs blue (fingers in the cap colour) vs orange cap only',
              'Rows: counter pose, waving pose. One bold colour on the crown + handle (the "cap"); white above a warm-grey base; dark only on the screen + cameras.')
    if '--overview2' in sys.argv:
        O2 = os.environ.get('O2', 'C2,E,F,G,H,I_orange,I_blue').split(',')
        ps = [R2 + f'{sc}_v2.png' for sc in O2]
        sheet(ps, len(ps), OUT + os.environ.get('OVNAME', 'round2_overview2.png'), os.environ.get('OVTITLE', 'Round 2b: eye-level view, ' + ' / '.join(O2)), '  |  '.join(SCHEMES[s]['title'] for s in O2))
    elif want == 'all' or '--overview' in sys.argv:
        ps = [R2 + f'{sc}_v2.png' for sc in SCHEMES if os.path.exists(R2 + f'{sc}_v2.png')]
        sheet(ps, len(ps), OUT + 'round2_overview.png', 'Round 2: consumer-appliance colour schemes (eye-level view)',
              '  |  '.join(f"{SCHEMES[s]['title']}" for s in SCHEMES))
# SP: SB3 + silver strip on each base side (user 12-18 "maybe some accents on the side of the plate? we can build of SB3 for now")
_SP = {
    'SP1': ('thin silver line along each base side, near the top edge', 'bar_line.png', 248, 380),
    'SP2': ('silver band along each base side, near the top edge', 'bar_band.png', 238, 380),
    'SP3': ('short silver dash at the rear-top of each base side', 'bar_dash.png', 245, 120),
}
for k_, (nm_, png_, z_, w_) in _SP.items():
    SCHEMES[k_] = _cp.deepcopy(SCHEMES['SB3'])
    xc_ = -60 if w_ > 200 else -190
    SCHEMES[k_]['decals'] = [(png_, (xc_, -323, z_), (0, -1, 0), w_), (png_, (xc_, 323, z_), (0, 1, 0), w_)]
    SCHEMES[k_]['title'] = SCHEMES[k_]['rule'] = k_ + ' SB3 + base side: ' + nm_

