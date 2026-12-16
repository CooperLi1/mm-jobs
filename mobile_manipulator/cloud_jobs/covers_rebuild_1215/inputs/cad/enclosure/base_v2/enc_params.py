"""Base enclosure v2 (one-colour, rolled top edge, band in 2 slide-on halves): every number of the design (mm, robot frame: +X forward, +Y left, +Z up, origin on the floor at the base centre).
Read-only inputs come from cad/params.py (plate, wheels, lift) and cad/out/base_plate_hole_table.json; nothing outside this folder is edited."""
import os, math, json, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); CAD = os.path.dirname(os.path.dirname(HERE))
_sp = importlib.util.spec_from_file_location('mm_params', os.path.join(CAD, 'params.py')); MP = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(MP)
HOLES = {g['group']: g['xy'] for g in json.load(open(os.path.join(CAD, 'out', 'base_plate_hole_table.json')))['reduced_taps']}
PT = MP.PLATE_TOP_Z; PB = PT - MP.PLATE_T                 # plate top 55.0, underside 45.47
PL, PW = MP.PLATE_HALF_L, MP.PLATE_HALF_W                 # 399, 319
PLATE = MP.PLATE_OUTLINE
PRINTER = dict(name='Bambu Lab H2S', bed=(340.0, 320.0, 340.0))   # ASSUMED: the largest single-nozzle Bambu volume I know of (H2D: 350 x 320 x 325)

E = dict(
    # ---- measured on the real STEPs (hmap.py), bottom of travel, arms parked
    seat_low=327.0,          # lowest moving point outside the well: seat-plate screw heads (seat plates 333), |y| 135..196, x 234..406
    tray_low=258.0,          # tray + flange webs in front of the column: |y| <= 127, x 176..406 (5 mm PAST the plate front edge)
    carriage_low=166.0,      # deep part of the carriage / chain end, x -98..184, |y| <= 136 (screw heads)
    overtravel=4.8,          # lift hard stop below the bottom of travel
    gap=25.0,                # moving-to-fixed rule: >= 25 (or <= 4)
    # ---- heights
    hem_z=30.0,              # skirt hem above the floor (rule >= 20; 13 mm bevelled threshold + 17)
    top_z=296.0,             # v2: band top = deck top (flush, shadow line); v1 deck top level, so every moving gap stays as checked in v1
    cover_t=3.0,             # white sheet; top face 1 mm below the rim (296)
    dip_z=226.0,             # v2: carriage_v2 keel (x <= 390, bottom >= 247 at the front) must stay >= 25 from the dip rim corner (x 399.5)
    _dip_z_v1=228.0,             # band rim across the well mouth at the front: tray_low - overtravel - gap = 228.2
    dip_hy=175.0, dip_run=6.5,    # FINAL (carriage_v2 09:10 + column_v2 col.py 09:26): dock |y| 179 (wall to 181.5); dip flat |y| <= 175, full height at 181.5
    _dip_hy_old=175.0,    # v2: dip flat |y| <= 175 (carriage_v2 keel |y| 150 + 25), full height at |y| 181.5 = column_v2 dock outer wall face (no sightline past it)
    # (no e-stop on the base: the only e-stop is on the lift / column top)
    dock_floor=135.0,        # column_v2 D1 deep floor top (its floor tabs sit on the 4 dock standoffs, tab 3 thick)
    dock_hy=181.5,           # column_v2 D1 dock outer wall face |y| (inner 179, wall 2.5)
    pocket_x0=87.0,
    pocket_wall_x1=391.0,    # D1 side walls above the dip rim end at x 391 (front wall cut x 396 +- 5 above z 224)          # front pocket from the column front x 87 to the band
    col_outline=(-108.0, 87.0, 147.0, 36.0, 18.15, -2.0),  # column outer outline x0, x1, hy, R rear, R front; deck opening = outline - 2 (= wrap inner face): the wrap + D2 shoe stand ON the deck, no gap (sightline)
    _dock_hy_old=181.5,           # column_v2 D1 outer wall face |y|; band parts inside the band face are cut back to it at the front
    dip_ledge=218.0,         # top of the two ledge tabs on the front studs (thumb-screw head ends at 228)
    # ---- band (foaming TPU), plan
    t=3.0,                   # wall, uniform (sides: 319 + 0.5 + 3.0 = 322.5 -> 645 overall, limit 646)
    fit=0.5,                 # band inner face to the plate edge (sides)
    fit_x=1.5,               # front / rear: 1.5 (base corner bearing brackets reach x 398.5: >= 1 mm clear, audit F24); length +2, width unchanged
    diag_in=423.0,           # band inner face on the diagonals, from the centre: Dualie base 22:32 -> bearing housing reach 405.9 (17 clear, fixed); wheel tyre >= 25 from the skin (rotating: 4/25 rule)
    r_in=55.0,               # plan corner radius of the band inner face
    rib=4.0, ledge=5.5,      # depth of the inward ribs (plate hooks) and of the deck ledge
    side_half=323.0,         # SIDE BUMPER: outer half-width over the band (rule <= 330 = 660 overall). 327 = 654: lip / bead 8 past the plate, 8.25 past the deck edge.
                             # >= 20 beyond the parked arms (arm agent tucking to <= 606 -> 303 + 20 = 323). Bead on the sides = side_half - (plate 319 + fit + wall)
    seam_groove=(0.0, 0.0),  # 2026-12-02 (coordinator / user: zero gap, smooth, as the carriage): NO seam shadow grooves (was 2.0 x 1.0, audit F18)
    deck_gap=0.0, dome_gap=0.3,   # 2026-12-02: band strip -> deck wing edge 2.0 -> 0 (TPU, zero gap); dome toe -> wing 2.0 -> 0.3 (PETG / Al tight lap)
    roll_R=26.0, flange_w=6.0, shadow=2.0, shelf_w=20.0,   # v2 rolled top edge (outer radius), flat top strip, shadow line, deck shelf under the deck edge
    joint_x=402.0, joint_step=5.0, side_joint=150.0, side_layer=321.0,   # side joints x +-150: outer layer (|y| > 321) at x +-(150+5), inner at +-150   # band halves: stepped joint at y 0 (outer 1.5 mm layer) / y +5 (inner layer), front (dip) and rear (lintel)
    lintel_z=190.0,          # rear: band lintel bottom 3.7 BELOW the base-STEP panel top (z 193.7): the lintel laps over the panel face, no slot above it (audit F12)
    rear_hy=98.0,            # rear opening below the lintel: band ends overlap the 200-wide panel by 2 each side
    lip=4.5, lip_h=14.0,     # TOP RUB LIP at deck level: 4.5 proud of the band wall = 8.0 past the plate edge, 8.25 past the deck edge, all round;
                             # 14 tall to the rim, underside 45 deg (prints upright without supports)
    bead=6.0, bead_z=(36.0, 64.0),    # rub bead outside the plate edge on front / rear / diagonals (not on the sides: door)
    vrib_pitch=45.0, vrib=(4.0, 4.0),   # vertical tambour ribs inside (width along the band, depth)
    # ---- well (opening in the deck for the carriage) and rear bay
    well_hy=179.0,           # FINAL: deck well |y| <= 179, x -140 ... front (carriage_v2 tall collar + 25; column_v2 dock walls under the deck edge)
    well_x0=-140.0,          # FINAL: well rear edge = lid front edge (dock rear wall x -140 ... -142.5 under it)
    bay_hy=104.0,            # rear bay half width (rear panel bracket is 200 wide)
    lid_hy=188.0,            # lid / wing joint line y +-188 behind the well: 2 mm shadow line (lid edge 187, wing edge 189) over the backer
    # ---- crescents (5052 .190 under the plate) and studs
    screw_hole=10.0,         # M8 screw through the sheet / TPU: 10.0, NOT the 8.5 M8 rule (fit-up: the studs float in the d8.5 plate holes); the 17.5 flange covers it
    rtab_t=5.0,              # band rear-end tab thickness under the lid (lid 3 + tab 5 + 12 thread in the coupling nut = M8 x 20)
)
# Heights above were measured / set with the plate top at z 55 (lift STEP datum, cad/lift/BASE_REQUESTS.md). The Dualie base rides
# 4.05 lower (params.PLATE_TOP_Z 50.95): the lift, its carriage and the enclosure all sit on the plate, so every height moves with it.
LIFT_DATUM = 55.0; DZ = PT - LIFT_DATUM
for _k in ('seat_low', 'tray_low', 'carriage_low', 'hem_z', 'top_z', 'dip_z', 'dip_ledge'): E[_k] = round(E[_k] + DZ, 2)
E['bead_z'] = tuple(round(v + DZ, 2) for v in E['bead_z'])
E['cover_top'] = E['top_z']; E['cover_bot'] = E['cover_top'] - E['cover_t']
A_IN, B_IN = PL + E['fit_x'], PW + E['fit']                          # 399.5, 319.5
C_IN = A_IN + B_IN - E['diag_in'] * math.sqrt(2)                   # plan chamfer of the inner face
def octagon(a, b, c): return [(a, b - c), (a - c, b), (-(a - c), b), (-a, b - c), (-a, -(b - c)), (-(a - c), -b), (a - c, -b), (a, -(b - c))]
RHO = dict(TPU=0.70, PETG=1.27 * 0.55, ABS=1.05, AL=2.68, STEEL=7.85)   # g/cm3: varioShore foamed (245 C, flow 65 %); PETG print 3 walls + 25 % infill
USD = dict(TPU=80.0, PETG=22.0)                                         # $/kg filament
# studs: (x, y, role). 'screw' = M8 thumb screw holds a cover piece; 'rest' = coupling-nut top only; 'bolt' = short M8 only
def studs():
    """v2 standoffs: M8 rod screwed into a VENDOR-TAPPED M8 plate hole from above (threadlocker) + M8 x 30 coupling nut threadlocked on top.
    (x, y, role, note). 'screw wing+lid+backer' = the joint screw clamps lid edge, wing edge and the joint backer."""
    s = []
    for sy in (1, -1):
        s += [(0.0, 200.0 * sy, 'screw wing', 'NEW tapped hole (wing inner edge at |y| 179)'), (165.0, 200.0 * sy, 'screw wing', 'NEW tapped hole'),
              (-165.0, 166.0 * sy, 'screw dome+wing', 'tapped hole (moved from the y 174 angle hole 2026-11-29): head clamps the dome toe + wing edge + joint backer'),
              ((145.0, 278.0 * sy, 'screw wing+shelf', 'NEW tapped hole on the band tongue joint x 145: locks the front corner + side band segments') if sy < 0 else
               (11.0, 278.0, 'screw wing+shelf', 'NEW tapped hole (L side moved from x 145 for the DDR-480 arm supply, 2026-11-29): wing + BM-L shelf')),
              (-145.0, 278.0 * sy, 'screw wing+shelf', 'NEW tapped hole on the band tongue joint x -145: locks the rear corner + side band segments'),
              (110.0, 165.0 * sy, 'dock', 'NEW tapped hole: column_v2 D1 dock floor tab (moved from y 140 with D1, base 5.1h-2f)'), (350.0, 100.0 * sy, 'dock', 'NEW tapped hole: D1 dock floor tab (clear of the corner bearing bracket)')]
    s.append((145.0, 278.0, 'screw wing+shelf seamlock', 'NO plate tap: M8 x 20 into the printed SL1 seam-lock nut block under the shelf (L front side seam)'))
    return s
# SEAM LOCK, L front side seam (2026-11-29): the DDR-480 supply fills x 21-193 under the +y shelf, so no plate stud can reach the seam there.
# A printed PETG block SL1 (captive M8 nyloc DIN 985, side groove, bored through both faces) slides in (+y) from inside the robot into a slot
# under the shelf that spans both band pieces at the tongue joint; the M8 x 20 from above clamps wing + both shelves to it: the seam is held
# to the (stiff, screwed-down) deck wing and the two pieces to each other. Fitted after BF-L / BM-L, before the wing.
SEAM_LOCK = dict(xy=(145.0, 278.0), block=((133.0, 157.0), (266.0, 286.0), (271.0, 285.9)), slot=((132.0, 158.0), (255.0, 287.0), (270.5, None)),
                 nut=dict(af=13.0, h=6.5, z=(275.8, 282.5), groove=13.4, bore=8.5, kind='DIN 934'))   # 2026-12-02: DIN 985 nyloc -> DIN 934 M8 plain nut (review: nyloc prevailing torque ~6 N.m on 2.1 mm PETG walls; deck screws are nylon-patch); pocket 6.7 tall, top 282.5 kept

import numpy as np
def rpoly(pts, r, n=10):
    """Polygon with every corner rounded; returns an (N, 2) array of points."""
    pts = [np.array(p, float) for p in pts]; out = []; N = len(pts)
    for i in range(N):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % N]
        u, v = (p0 - p1) / np.linalg.norm(p0 - p1), (p2 - p1) / np.linalg.norm(p2 - p1)
        ang = math.acos(max(-1, min(1, float(u @ v)))); d = r / math.tan(ang / 2); ri = r
        a, b = p1 + u * d, p1 + v * d; bis = (u + v) / np.linalg.norm(u + v); c = p1 + bis * (ri / math.sin(ang / 2))
        a0, a1 = math.atan2(*(a - c)[::-1]), math.atan2(*(b - c)[::-1]); da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        out += [c + ri * np.array([math.cos(a0 + da * k / n), math.sin(a0 + da * k / n)]) for k in range(n + 1)]
    return np.array(out)

# ---- 2026-11-28 rebuild (d1 battery dome, brake-resistor vents, BAT+ notch) ----
# d1 BATTERY DOME (user-approved look): ONE white PETG print, roof on the bed (no supports). Replaces the rear lid (TC2 gone).
#  - inner x -367.1 ... -150, |y| <= 150 (electrical: inner rear wall not forward of -361; BAT+ keep-out to x -360.7); wall 2.4 (6 x 0.4 perimeters)
#  - rear outer face FLUSH with the deck rear edge x -369.5 (the band's 2 mm shadow line runs straight up it); front outer -147.6 (collar sweep >= 25)
#  - roof: 5.4 thick (0.8 skins + 15-20 % gyroid core) -> stiff enough for a 200 N lean; inner top 510.6 (lug keep-out top 491); outer top 516 (+3 on the 513 study)
#  - top edge: R26 roll from the wall to 45 deg, then a 45 deg print chamfer + R5 blend into the roof (a pure R26 cannot print roof-down)
#  - foot: a 45 deg flare (sides 15.6 / front 6.6) down to a square-cornered toe in the DECK plane: toe |y| <= 168 (336 wide = H2S 340 bed limit),
#    x -369.5 ... -141 (well edge); 2 mm shadow line to the deck wings, which now run in to |y| 170 behind the well (no rear lid)
#  - held by the 2 existing joint screws (-165, +-174) via an M8 ISO 7093 fender washer (d24 x 2): the washer straddles the dome toe and the wing
#    (a dome that reaches y 183 to take the screw head alone would be 366 wide: does not fit the H2S bed in any orientation)
#  - walls: FRONT 2.4 (6 x 0.4 perimeters; collar sweep / pack air zone), SIDES 5.0 and REAR 4.5 as sandwiches (2 x 0.8 perimeters + 20 % gyroid):
#    a 2.4 side / rear wall dents 10-20 mm under a 100 N palm push. Sides thicken outward (interior unchanged), the rear inward to x -365.0
#    (BAT+ envelope -355 ... -349: 10 mm, electrical's rule; keep-out box edge -360.7)
DOME = dict(x_in=(-365.0, -150.0), hy_in=150.0, t=2.4, top=516.0, roof_in=510.6, R=26.0, blend=5.0, plan_r=26.0, r_in=22.0,
            toe_hy=168.0, toe_x=-141.0, washer=(24.0, 2.0, 8.4), pocket_d=26.0, joint_screw=(-165.0, 174.0))
DOME['x_out'] = (-369.5, DOME['x_in'][1] + DOME['t']); DOME['hy_out'] = DOME['hy_in'] + 5.0
DOME['flare_h'] = DOME['toe_hy'] - DOME['hy_out']                      # 13.0 (45 deg on the sides)
DOME_JOINT = DOME['toe_hy'] + E['dome_gap']                              # wing inner edge behind the well: |y| 170
# BRAKE-RESISTOR VENTS (right band side, natural convection; electrical REGEN_CLAMP_DECISION: module optional, 8 ohm / 100 W, x 115-175 on the
# right panel y -215): 12 slots per row, 4 wide, 35 tall, 8 pitch, as 2 x 6 either side of the front side seam x 150 (no slot crosses a seam,
# the seam stays on its shelf stud). Inlet z 62-97 (clear of the side bead top 59.95), outlet z 150-185. Free area 12 x 4 x 35 = 16.8 cm2 per row.
VENTS = dict(xc=tuple(100.0 + 8 * i for i in range(6)) + tuple(160.0 + 8 * i for i in range(6)), w=4.0, rows=((62.0, 97.0), (150.0, 185.0)), side=-1, fillet=1.0)
# BAT+ DROP (electrical fit_study route 'BAT+ pack + -> CB1 line (top)': x -360.7 ... , y -87.8 ... -65.2, through the deck plane):
# notch the rear band shelf + 45 deg web under the dome (inside the dome footprint, not visible)
BATP_NOTCH = dict(x=(-366.0, -340.0), y=(-100.0, -40.0), z=(220.0, None))   # BAT+ (y -87.8 ... -65.2) and BAT- (to y -54.7) drops
# brake-resistor keep-out for the clash check (RESUME 5): x 110-200, y -215 ... -255, z 70-115, plus electrical's module wire / air zones
BRAKE_KO = dict(x=(110.0, 200.0), y=(-264.0, -215.0), z=(70.0, 115.0), grow=10.0)
# FAN VENTS (electrical MECHANICAL_REQUESTS 2026-11-28 evening, item 5): two 60 mm fans on the side panels blow OUTWARD:
# L panel x 30 ... 90, R panel x -170 ... -110, z 205 ... 265. Slots stop at z 234: above z 236.95 the 45 deg web closes the roll cavity
# behind the wall (no air path). Right field split round the rear side seam x -150 (BR tongue x -150 ... -145).
FAN_VENTS = [dict(side=1, xc=tuple(32.0 + 8 * i for i in range(8))),
             dict(side=-1, xc=(-174.0, -166.0, -158.0, -140.0, -132.0, -124.0, -116.0))]
FAN_VENT_Z = (198.0, 234.0)
# DOCK rev 1.2 (electrical/dock README 2.6, 2026-11-28 17:29; the guide shoes still need the USER'S OK): one 6061 laser-cut stack per side,
# z 50.95 ... 101.75, outer face y +-328 (5 mm proud of the band), x +25 round the rear corner to t -32 on the diagonal, 3 x M8 into NEW plate taps
# (-186 / -3 / +17, +-306) + 2 corner ties. Band change asked of us: a WINDOW in the skin over the stack footprint + 0.5, z 57.0 ... 102.25;
# hem, bead below 57, plate groove and every plate hook kept; L2 underside is the keeper of the strip below the window.
DOCK_SHOES = dict(on=True, steps=[os.path.join(CAD, '..', 'electrical', 'dock', 'out', 'robot_side', f'guide_shoe_stack_{s}.step') for s in 'LR'],
                  grow=0.5, z=(57.0, 102.25), plate_taps=((-186.0, 306.0), (-3.0, 306.0), (17.0, 306.0)))

# ---- 2026-11-29 vent layout = electrical MECHANICAL_REQUESTS "base electrical mounting on base 5.1h" item 5 (latest; supersedes VENTS / FAN_VENTS above)
# Slots <= 4 wide, 8 pitch, R2 ends, 1 mm rims. Above z 237 the 45 deg web sits behind the wall: the same through-cut also slots the web there
# (air path wall -> roll cavity -> web slot -> inside); slots stop at z 262 (roll starts 265.95). No slot crosses a seam (x +-150, y 0).
VENT_FIELDS = [
    dict(name='brake resistor (L panel)', side=1, x=(-33.0, 63.0), z=(206.0, 256.0)),
    dict(name='fan exhaust L', side=1, x=(78.0, 138.0), z=(201.0, 261.0)),
    dict(name='fan exhaust R', side=-1, x=(-130.0, -70.0), z=(201.0, 261.0)),
    dict(name='PS1 intake R', side=-1, x=(-118.0, 98.0), z=(112.0, 178.0)),   # asked z 103-180: kept 9.75 above the dock window top (102.25)
]
def vent_slots(f, pitch=8.0, w=4.0):
    n = int((f['x'][1] - f['x'][0] - w) // pitch) + 1; x0 = (f['x'][0] + f['x'][1]) / 2 - (n - 1) * pitch / 2
    return [x0 + i * pitch for i in range(n)]
# dock rev 1.2 window (MECHANICAL_REQUESTS item 7, R3): the +y SHADOW of the stack, cut straight through the band for every |y| >= 150
DOCK_SHOES.update(win_x=(-331.5, 30.5), z=(56.3, 102.25), shadow_y=150.0, plate_taps=((-186.0, 302.0), (-3.0, 302.0), (17.0, 302.0)))
# STANDOFF ROD (hole-registration audit 2026-11-29): the M8 rod ends 18 below the coupling-nut top (12 of the nut's 30 on the rod), so no M8 x 20
# deck screw bottoms out: free thread 18 vs screw in the nut 17 (wing), 14 (wing + shelf), 12 (dome: washer 2 + toe 3 + backer 3); >= 1.5 D everywhere.
E['rod_top_below_nut'] = 18.0
# 2026-11-29 later: base packaging rev 7 (DDR-480 on the L side panel): L side needs ~8000 mm2 open over x 35-195, z 110-285 (DDR convection,
# exhausting up and out) + the fan-L intake x -100 ... -20, z 60-140. Slots stop at z 262 (roll) and 9.75 above the dock window (z 112); no slot
# crosses the x 150 seam (tongue 145-150). L total ~14,700 mm2. R side unchanged.
VENT_FIELDS = [
    dict(name='DDR / brake L (rear of seam)', side=1, x=(35.0, 141.0), z=(112.0, 262.0)),
    dict(name='DDR L (front of seam)', side=1, x=(159.0, 195.0), z=(112.0, 262.0)),
    dict(name='brake resistor L', side=1, x=(-33.0, 31.0), z=(206.0, 256.0)),
    dict(name='fan L intake', side=1, x=(-100.0, -20.0), z=(112.0, 140.0)),
    dict(name='fan exhaust R', side=-1, x=(-130.0, -70.0), z=(201.0, 261.0)),
    dict(name='PS1 intake R', side=-1, x=(-118.0, 98.0), z=(112.0, 178.0)),
]
# SL1 narrowed for the DDR top vent zone: 17.6 wide = 13.4 nyloc groove + 2 x 2.1 walls (packaging asked 12: a 13 AF nut cannot fit in 12)
SEAM_LOCK['block'] = ((136.2, 153.8), (266.0, 286.0), (271.0, 285.9)); SEAM_LOCK['slot'] = ((135.2, 154.8), (255.0, 287.0), (270.5, None))
# packaging rev 7b: fan L raised (x -100 ... -20, z 105-185) -> intake field z 112-185; the "brake" field now serves the lift drive;
# the braking resistor moved to the L lower front (x 28-121, z 55-103, on the +y panel) behind solid band: keep-out moved there.
VENT_FIELDS = [f if f['name'] != 'fan L intake' else dict(f, z=(112.0, 185.0)) for f in VENT_FIELDS]
VENT_FIELDS = [f if f['name'] != 'brake resistor L' else dict(f, name='lift drive L') for f in VENT_FIELDS]
BRAKE_KO = dict(x=(28.0, 121.0), y=(215.0, 264.0), z=(55.0, 103.0), grow=10.0)
# 2026-12-02 packaging request F (MECHANICAL_REQUESTS 2026-12-01 evening + 2026-12-02 fresh 3): fields moved to the real fan / drive faces.
#   Fan L intake x -96 ... -16 (face z 104-184: slots from 110, 8 above the dock window); fan R EXHAUST x 91 ... 171 split at the x 150 seam
#   (tongue 145-150 -> 91-141 + 159-171), z 203 ... 262 (roll above); lift drive x -137 ... 3, z 192 ... 262 (8 web above the fan-L field);
#   NEW REQUIRED MGGi buck field (+y) x 35-135, z 140-240 is inside the existing 'DDR / brake L' field (x 35-141, z 112-262, 50 % open). PS1 kept.
VENT_FIELDS = [f for f in VENT_FIELDS if f['name'] not in ('fan L intake', 'fan exhaust R', 'lift drive L')] + [
    dict(name='fan L intake', side=1, x=(-96.0, -16.0), z=(110.0, 184.0)),
    dict(name='fan R exhaust (rear of seam)', side=-1, x=(91.0, 141.0), z=(203.0, 262.0)),
    dict(name='fan R exhaust (front of seam)', side=-1, x=(159.0, 171.0), z=(203.0, 262.0)),
    dict(name='lift drive L', side=1, x=(-137.0, 3.0), z=(192.0, 262.0))]
# dock rev 1.2 R19 FINAL (user APPROVED the guide shoes 2026-11-29): window z 57.0-102.05, x -331.3 ... +30.3, straight through for |y| >= 150;
# stack ends square at -331.0 / +30.0, faces z 57.3-101.75 -> 0.3 mm slits all round. Plate taps (-186 / -3 / +17, +-302) in base 5.1h-2g.
DOCK_SHOES.update(win_x=(-331.3, 30.3), z=(57.0, 102.05))
# 2026-11-29 later: coordinator HOLD on the dock-shoe window (user wants a dock redesign; robot-side shoes may be dropped -> band unbroken).
# The R19 window is kept in DOCK_SHOES above; set on=True to cut it again.
DOCK_SHOES['on'] = False
# 2026-11-29 afternoon: dock rev 2.0 APPROVED, keeps the robot-side guide shoes -> R19 window back ON
DOCK_SHOES['on'] = True
# ---- 2026-11-29 evening: frozen-covers review (cad/review/covers_review_2026-11-29.md) fixes ----
# MA-11b holes: ISO 273 medium M8 9.0 everywhere (the plate taps are SCS-tapped and fixed; no float to absorb)
E['screw_hole'] = 9.0
# MA-12 wings: 5052-H32 .125" (3.175) powder-coated white, laser cut (SCS), same outline; ~26x stiffer than 3 mm cast acrylic (200 N at the
# front corner: ~50 MPa in acrylic -> ~45 MPa in Al vs Sy 193). Top 0.175 proud of the band strip (flush tolerance 0.5).
WING_T = 3.175
JB_T = 3.175   # 2026-12-02: joint backers = 5052 .125 white powder coat like the wings (was modelled 3.0 'acrylic': acrylic in an M8 clamp stack cracks)
# MA-13 dome joint screws moved (-165, +-174) -> (-165, +-166): the flanged head bears fully on the dome toe (counterbored in the solid foot
# flare, which is the boss) and laps the wing edge; no fender washer. Plate taps move with it (base 5.1h-2g, asked).
DOME['joint_screw'] = (-165.0, 166.0); DOME['washer'] = None; DOME['seat_d'] = 19.0
DOME['toe_r'] = 3.0            # 2026-11-30 (covers agent: toe r1 corners refused the R1.5 tidy fillets)
# MA-11a: PETG compression sleeves (d12 OD / d9 ID x 3.0) in d12.2 holes through the TPU band shelf at every shelf screw: the clamp is metal wing
# -> PETG sleeve -> coupling nut (or SL1); the TPU is located by the sleeve but never in the clamp load path.
SLEEVE = dict(od=12.0, id=9.0, h=3.0, hole=12.2)
# MA-11c: white PETG caps press-fitted (3 crush ribs) over every M8 flanged head on the deck: d22, 6.5 tall, R3 top edge.
CAP = dict(d=22.0, h=6.5, pocket_d=17.8, pocket_h=4.6, rib=0.3, r=3.0)
SEAM_LOCK['nut']['bore'] = 9.0          # ISO 273 medium clearance through SL1 (project rule 2026-11-29)
# 2026-12-03 SELF-PLUG charge inlet (user: ONE front inlet, rear SB50 deleted; self-plug owner final request via main, 2026-12-03): 3 plain
# through-holes in the BF-L 45 deg chamfer wall (outer face s = (x + y) / sqrt2 = 426), axes normal to that face (+x+y)/sqrt2. NOTHING else
# (no pockets / bosses / taps / PEMs): the M4x20 ISO 7380 + ISO 10511 nylocs and the SP2 carrier belong to self-plug. Holes cut s 418 .. 432 only.
SELF_PLUG = dict(on=True, n=(1.0, 1.0, 0.0), s_cut=(418.0, 432.0),
                 holes=(('socket', (340.12, 262.34, 208.0), 34.6), ('boss A', (372.65, 229.81, 208.0), 9.6), ('boss B', (307.59, 294.87, 208.0), 9.6)))
# ---- 2026-12-05 tier-3 covers: LT50 dome (LiTime 36V 50Ah pack, packaging rev 12i-G) ----
# Hole sizes: project rule (main brief 2026-12-05) M3 3.2 / M4 4.2 / M5 5.3 / M6 6.4 / M8 8.5 (Onshape: hole-size studio).
E['screw_hole'] = 8.5
SEAM_LOCK['nut']['bore'] = 8.5
# T-plan dome in 2 mirror halves (whole dome 251 x 384 x 250 no longer fits the H2S 340 x 320 bed; a half is 256 x 192 x 250, roof down).
#  wide rear part: outer x -403.5 (flush with the band wall, clipped to the band outer outline) ... -173.6, |y| <= 192; inner x -399 ... -176.0, |y| <= 187
#    (main: inner half-width >= 187 at the strap band; packaging DOME_IN12 rear inner <= -385; front inner -176.0 = hold-down post front -176.5 + 0.5)
#  nose: inner x -176 ... -150, |y| <= 150; outer front -147.6, |y| <= 155 (packaging tongue_x -176 / tongue_hy 150)
#  bottom: z 265.95 (= band roll start ZR, on the trimmed band wall + an inner locating lip) for x <= -351.5; ON the wing top for x > -351.5
#  joint: 2 x M8 x 20 ISO 7380-2 through corner pads (x -176 ... -147.6, |y| 150 ... 176, 5 thick) and the wing into the studs (-165, +-166)
#  halves: 4 x M4 x 16 ISO 7380 + DIN 934 M4 (hex pocket in the R fin) through 2 x 6 mm inward seam fins at y 0 (rear wall, roof, nose front)
DOME_LT50 = dict(xo=(-403.5, -173.6), hyo=192.0, xi=(-399.0, -176.0), hyi=187.0,
                 nose_xo1=-147.6, nose_hyo=155.0, nose_xi1=-150.0, nose_hyi=150.0, nose_x0=-205.0,
                 z_rear=265.95, x_step=-351.5, lip=dict(off=(-0.3, -3.3), z=(259.95, 265.95), hy=160.0),
                 pad=dict(x=(-176.0, -147.6), y=(150.0, 176.0), h=5.0, cb_d=19.0, cb_h=7.0),
                 fin=dict(t=6.0, hole=4.2, nut_af=7.0, nut_h=3.4,
                          rear=dict(x=(-399.5, -387.0), z=(280.0, 480.0)), roof=dict(x=(-370.0, -200.0), z=(494.0, 511.0)),
                          front=dict(x=(-162.0, -149.5), z=(300.0, 325.0)),
                          screws=(('rear', -393.0, 310.0), ('rear', -393.0, 450.0), ('roof', -285.0, 502.5), ('front', -155.5, 312.5))),
                 trim_gap=0.5)
DOME_LT50['trim'] = dict(x1=-351.0, hy=DOME_LT50['hyo'] + DOME_LT50['trim_gap'], z0=265.95)   # band cut: everything above z0 inside this plan
BATP_NOTCH = dict(x=(-386.0, -340.0), y=(-100.0, -40.0), z=(220.0, None))   # 2026-12-05: BAT+ (x -370) / BAT- (x -378) drops of packaging rev 12 (ROUTES_D1)
WING_OPEN_R = 14.0   # wing well-opening rear corners R14 about the D1 corner centre (-126, +-165): covers the D1 corner void (JB tab deleted)
# 2026-12-05 (same day): the pack-probe strap envelope (packaging fit_study _st: loop OUTSIDE the 4 posts, front run x -176.5 ... -174.21, |y| <= 183.29,
# z 298.7 ... 324.1) runs 1.8 into a -176.0 front wall -> wide front wall moved forward: inner -173.5 (strap + 0.7), outer -171.1. The M8 head (d17.5,
# x >= -173.75) then laps the wall: d18.5 x 4.6 head pocket through the wall foot over the pad (head below the strap: pad top 297.1 < strap 298.7).
DOME_LT50.update(xo=(-403.5, -171.1), xi=(-399.0, -173.5))
DOME_LT50['pad'].update(x=(-173.5, -147.6), cb_d=18.5, cb_h=4.6)
# wide-part plan corners: outer r 7.4 / inner r 5.0 (an r 26 / 23.6 inner corner cut the post l2 / r2 corner (-176.5, +-181), the bar ends and the strap corner)
DOME_LT50['plan_r'] = (7.4, 5.0)
DOME_LT50['pad']['cb_h'] = 5.2   # hole audit C5 (run 1205_005543): head volume + 0.5 tool zone needs the pocket >= 4.9 deep
if os.environ.get('NO_SP') == '1': SELF_PLUG['on'] = False   # 2026-12-05 diagnostic only (sightline without the self-plug inlet holes, whose parts are not modelled)
# ROUND 4 (2026-12-05): the d18.5 head pocket through the front-wall foot left a see-through annulus into the dome cavity (plugged sightline, ~8 px views).
# Now the pads sit IN the wing plane on the stud nuts (like the old dome toe): pad x -176.0 ... -147.6, |y| 150 ... 176, z ZC0 288.95 ... 298.125
# (top 0.575 under the strap 298.7; back face 0.5 off the post front -176.5), d18.5 x 4.9 counterbore from the top (head 4.4 + 0.5), floor 4.3 PETG.
# The wing gets a 0.3 cut-out round each pad; the front wall above the pad is untouched (no hole into the cavity).
DOME_LT50['pad'].update(x=(-176.0, -147.6), z=(288.95, 298.125), cb_d=18.5, cb_h=4.9, wing_gap=0.3)
DOME_LT50['pad']['head_z'] = DOME_LT50['pad']['z'][1] - DOME_LT50['pad']['cb_h']   # 293.225 = screw head bearing face
# ROUND 7: the 0.3 pad / wing gap was see-through (no JB backer under it any more): the pad's upper part (above the wing top) laps the wing by 2.5 on the
# outboard and front sides (lip x -176 ... -145.1, |y| 150 ... 178.5, z 292.125 ... 298.125). The dome still lifts straight up.
DOME_LT50['pad']['lip'] = dict(x=(-176.0, -145.1), y=(150.0, 178.5))
# ROUND 8 (2026-12-05, main / packaging E-review E4): the TAUT pack-probe strap (chords from the post corner (-176.5, +-181) to the pad edge (-168.65, +-25),
# outer face -172.65 at |y| 150, -173.5 at 166.9, -174.0 at 176.9) needs the wide front wall inner >= -172.15 (0.5): wall +1.35 -> inner -172.15, outer -169.75.
DOME_LT50.update(xo=(-403.5, -169.75), xi=(-399.0, -172.15))
# Found on the way (self, LESSONS K65): since round 4 the M8 x 20 heads (d17.5, x -173.75 ... -156.25) could NOT be fitted: the front wall (x -173.5 ... -171.1,
# now -172.15 ... -169.75) stands over the counterbore from z 299.1 up (STEP check: 4402 mm3 of DM-L in the head's vertical path). With the strap behind the
# wall no wall position clears the head. New corner joint (screws only, no new screw type):
#  - the M8 x 20 ISO 7380-2 at (-165, +-166) clamps the WING only (head on the wing top HEAD_Z, as the other deck screws); fitted BEFORE the dome; the wing
#    gets its pad cut-out back (full wing round the stud);
#  - the dome pad is a 5.9 flange ON the wing top (x -176 ... -145.1, |y| 150 ... 178.5, z HEAD_Z 292.125 ... 298.025; 0.675 under the strap 298.7) with a
#    BLIND pocket d19 x 4.7 from below over the M8 head (head 4.4 + 0.3; 1.2 roof; closed: no see-through);
#  - 1 x M4 x 10 ISO 7380-2 per pad at (-150.5, +-166) through a d4.2 pad hole into an M4 TAP in the wing (SCS pre-tap 3.41, 5052 .125).
_HZ = E['cover_bot'] + WING_T                                                       # wing top (= enclosure.HEAD_Z) 292.125
DOME_LT50['pad'].update(x=(-176.0, -145.1), y=(150.0, 178.5), z=(_HZ, _HZ + 5.9), mode='r8', head_z=_HZ, pocket=dict(d=19.0, h=4.7),
                        m4=dict(xy=(-150.5, 166.0), hole=4.2, tap=3.41, L=10.0, head_d=9.5, head_h=2.2), cb_d=None, cb_h=None, wing_gap=0.0)
DOME_LT50['pad']['lip'] = dict(x=(-176.0, -145.1), y=(150.0, 178.5))
# round 8b: outer -169.75 made OCC drop the whole nose from the outer union (silent; dome 727 cm3, 2 solids, sightline 175 views). Outer -169.7
# (front wall 2.45) unions cleanly; enclosure.battery_dome() now raises if the union loses the nose (LESSONS K66).
DOME_LT50.update(xo=(-403.5, -169.7))
# round 8b E1 (packaging service path: CSB lug re-torque with wing L off and BM-L slid out +y): the BM-L inner lip under the shelf (y 270.5 ... 272.6)
# caught the 2 shelf-stud couplings (11, 278) / (-145, 278) after 5 mm of slide. Straight notch through the lip: x +-7.7 round each coupling, y 268 ... 276
# (relative to the stud: -10 ... -2), z 278.5 ... shelf bottom. Internal (under the shelf, behind the band wall).
BML_SLIDE_NOTCH = dict(hw=7.7, y=(-10.0, -2.0), z0=278.5)
# round 8b hole audit: M4 x 10 in the .125 wing tap = 3.175 engagement < 0.8 D (C4 FAIL) -> M3 x 12 ISO 7380 (the column ring screw; 3.175 = 1.06 D),
# SCS M3 pre-tap 2.60, pad hole d3.2. Pad 5.9 -> 6.05 (top 298.175, 0.525 under the strap) and the M8 head pocket 4.7 -> 4.9 (head + 0.5, C5), roof 1.15.
DOME_LT50['pad'].update(z=(_HZ, _HZ + 6.05), pocket=dict(d=19.0, h=4.9),
                        m4=dict(xy=(-150.5, 166.0), hole=3.2, tap=2.60, L=12.0, head_d=5.7, head_h=1.65, size='M3'))
# 2026-12-06 PRINTED STANDOFF SPACERS (user: "hexagonal 3D print spacers ... nuts on each side", then "it could be like a square ... lock nuts slide in
# on the top and bottom"; threadlocker OK). Replaces every M8 rod + M8 x 30 coupling nut (10 deck + 4 dock D1). Base plate FROZEN: same 14 SCS M8 taps.
#  - 1 x M8 x 25 socket set screw (ISO 4026 flat point) per site, threadlocked into the plate tap, bottom flush with the plate underside (sticks up 15.47);
#  - 1 printed PETG spacer per site: round d22 with 2 wrench flats 19 AF (19 mm spanner), full length, d8.5 bore, 2 side slots for DIN 985 M8 nylon-insert
#    lock nuts (AF 13, h 8.0), both slots open through the same flat (print lying on the other flat, slots up, no supports);
#  - BOTTOM nut: slot floor 4.0 above the spacer bottom; the spacer is the wrench: spin it onto the set screw until its bottom face sits on the plate;
#    the nylon insert (facing up) locks it. Height is set by the spacer length (bottom face on the plate), not by a gauge;
#  - TOP nut: under a 3.0 PETG cap (the screw pulls the nut up against it); the pocket is 1.0 deeper than the entry channel, so the nut drops into it
#    and has to be lifted 1 mm to slide out (gravity trap: stays put while the spacer is turned and before the cover goes on; no snap, no glue).
#    Insert faces down (the cover screw enters the plain end from above).
#  - The final angle of each spacer is set by the thread, so the clearance envelope is the full d22 cylinder (+0.5 static).
SPACER = dict(on=True, d=22.0, af=19.0, bore=8.5, nut_af=13.0, nut_h=8.0, slot_w=13.3, slot_h=8.3, floor=4.0, cap=3.0, drop=1.0,
              setscrew=dict(size='M8 x 25', L=25.0), clear=0.5)
# Spacer knock-ons in the band: the 4 shelf sites (11, 278), (-145, +-278), (145, -278) run 190-383 mm3 into the band web / BM-L lip (web hole d18 and
# lip notch x +-7.7 were sized for the d14.4 coupling). Needed: web hole d23, lip notch x +-11.5 (0.5 to the d22 spacer). Main ruling 2026-12-06: the BAND
# agent owns the band geometry and ports it in its combined band delta; these two numbers are used here only by spacer_fit.py's local tail cut.
SPACER['web_hole'] = SPACER['d'] + 2 * SPACER['clear']; SPACER['lip_notch_hw'] = SPACER['d'] / 2 + SPACER['clear']
# REV B (2026-12-06 later, same agent): the d22 envelope hit wire routes at 8 of 14 sites (they run 3.5-7 mm off the old d8 rod) and electrical
# fastener heads at (-145, +-278) / (165, -200). Slimmer spacer, still >= d17 at the nut zones (main):
#  - nut blocks: round d19 with 2 flats 17 AF (17 mm spanner), 16 long at each end (bottom: floor 4 + slot 8.3 + 3.7; top: cap 3 + pocket 9.3 + 3.7);
#    slots open through the ROUND side (+x), flats at +-y: side walls 1.85, back wall 1.82; prints lying on a flat (slots open sideways, short bridges);
#  - neck between the blocks: d17 (tangent to the flats: lies on the bed, no supports), SOLID; d8.5 bore only 20 deep from each end (set-screw tip
#    PT + 15.47; cover-screw tip >= 14.5 below the top);
#  - TIGHT sites (0, +-200), (165, -200), (110, -165): neck d13 (print with slicer supports under the neck, 3 mm off the bed).
SPACER.update(d=19.0, af=17.0, block=16.0, neck=17.0, neck_tight=13.0, bore_depth=20.0,
              tight=((0.0, 200.0), (0.0, -200.0), (165.0, -200.0), (110.0, -165.0)))
SPACER['web_hole'] = SPACER['d'] + 2 * SPACER['clear']; SPACER['lip_notch_hw'] = SPACER['d'] / 2 + SPACER['clear']
# REV B final: ONE neck size for every site, d13 solid (4 part types that differ only in length; more wire clearance everywhere). Prints lying on a
# flat with slicer supports under the neck (2.0 off the bed). Buckling (solid d13, 238 long, pinned under the cover): ~490 N per spacer.
SPACER.update(neck=13.0, tight=())
# REV B2: electrical 5052 .187 plates lie on the base plate round 4 studs with d18 holes (side panel L/R foot flanges at (-145, +-278), board-case
# sub-plate at (110, +-165)): the d19 block ran 49 / 138 mm3 into them (z PT .. PT + 4.76). Foot d17 (0.5 to the d18 holes) for z PT .. PT + 5.5, bottom
# slot floor 4.0 -> 5.5 (slot above the plates), bottom block 16 -> 17.5, set screw M8 x 25 -> M8 x 30 (flush with the plate underside: tip PT + 20.47,
# 4.97 past the nut), bottom bore 25 deep.
SPACER.update(floor=5.5, foot=dict(d=17.0, h=5.5), block_bot=17.5, bore_bot=25.0, setscrew=dict(size='M8 x 30', L=30.0))
# ---- 2026-12-07 BASE LEDGE + band rev L + spacer rev C (ledge agent; user: "covers only mounted by like one screw ... same screws as the top ...
#      a ledge at the bottom where there are nuts embedded inside ... screw the cover in from the outside into the bottom ledge ... the spacers ...
#      can just be like square columns with like slots at the bottom for nuts"). Source: ledge.py (build / check / render), spacers.py rev C.
# SPACER REV C: plain SQUARE columns 18 x 18 (R1.5 vertical edges), same 14 sites; the band leaves the lid clamp, so the 4 shelf sites become 238 like
# the deck sites (3 part types: 238 x10, 74.55 x2, 165.55 x2). Nut slots / pocket / bores / d17 foot spigot / set screw as rev B2. After it bottoms on the
# plate the spacer is backed off to the nearest square position (<= 1/4 turn = 0.31 mm) so its faces are parallel to the robot x / y axes.
SPACER.update(rev='C', square=18.0, sq_r=1.5)
# BAND REV L: plate hooks (top + bottom) deleted; band held at the bottom by M4 x 12 ISO 7380-2 (flanged) from OUTSIDE into DIN 934 M4 nuts in
# printed ledges screwed to the plate (new M5 taps); at the top only by laps (wing over the shelf + 2 shelf ribs per BM in wing slots). No band screw
# is shared with the lid. Section 10 BS1 / BS2 / BS3 / BS5 / BS6 are superseded (BS4 dome-rear kept).
LEDGE = dict(
    z_hi=66.0,                 # band-screw axis z of the ledge screws above the bead line (head d9.5: z 61.25 .. 70.75, bead / TPU strip top 59.95)
    top=73.0,                  # ledge top (plate top PT 50.95: 22.05 tall)
    nut_af=7.0, nut_h=3.2, fit=0.3, wall=3.0,       # DIN 934 M4; nut cavity = nut + 0.3 (slip); ledge wall between the band inner face and the nut
    hold=dict(size='M5', d=5.5, cb_d=9.0, floor=6.5, L=16.0, head_d=8.5, head_h=5.0),   # ISO 4762 M5 x 16 A2 into NEW SCS M5 plate taps
    screw=dict(L=12.0, head_d=9.5, head_h=2.2, d=4.0, hole=4.2),  # ISO 7380-2 M4 x 12 A2 (flange d9.5)
    # front LF: x 381.0 .. band inner face, |y| <= 100; seam screw at y 0 (nut on the plate, axis z = PT + 0.15 + corner 4.04), 2 more at y +-90 (z_hi)
    LF=dict(x0=381.0, hy=100.0, screws=((0.0, 'seam'), (90.0, 'hi'), (-90.0, 'hi')), taps=((390.25, 45.0), (390.25, -45.0))),
    # sides LS-L / LS-R: |y| 300.0 .. band inner face, x 32 .. 192 (dock shoe ends x 30; bearing-bracket foot from x 197)
    LS=dict(y0=300.0, x=(32.0, 192.0), screws=(45.0, 140.0, 175.0), taps=((92.0, 309.75), (157.5, 309.75))),
    # BR side brackets LB-L / LB-R: foot on the plate between the bearing-bracket foot (x <= -197) and the (-145, 278) spacer, inboard of the dock
    # shoe (y < 293); column up beside the shoe; arm over the shoe top (z 101.75 + screw heads) to the band inner face; band screws above the window.
    LB=dict(foot=dict(x=(-195.0, -157.0), y=(279.0, 292.5)), flange_top=61.0, col_x=(-177.0, -157.0), arm=dict(x=(-207.0, -157.0), y0=292.5, z=(108.0, 126.0)),
            screws=(-165.0, -198.0), z=117.0, taps=((-186.0, 285.75), (-167.0, 285.75))),
    # top laps: 2 shelf ribs per BM in through-slots in the wing (wing drops over them; no screw)
    RIB=dict(x=(-75.0, 75.0), len=20.0, w=3.0, o=-40.0, top_below_wing_top=0.175 + 0.3, slot_clear=0.3),
    # U-notches through shelf + web + lip at the 4 shelf spacers (square 18 + 0.5 per side), open to the band's inner edge
    NOTCH=dict(hw=9.5, y_out=287.5),
)
# TPU 95A BUMPER STRIP on BF-L / BF-R (skin agent's option B, end stops by the band screws): replaces the 6-proud PETG bead on the front straight,
# front arc and 45 deg diagonal. PETG male dovetail rail on the wall face (o 3 .. 6, root z 41 .. 51, tip z 38 .. 54, 45 deg flanks); TPU strip o 3 .. 9,
# z 31.95 .. 59.95 (the old bead envelope), groove = rail + 0.4 per flank, + 0.5 at the tip. Entry end at the y 0 front seam: captured (0.5 gap, not
# clamped) by the flange of the seam screw (head on the PETG wall); far end: the PETG bead end face at the diagonal -> side arc tangent point.
SKIN = dict(rail=dict(o=(3.0, 6.0), root=(41.0, 51.0), tip=(38.0, 54.0)), strip=dict(o=(3.0, 9.0), z=(31.95, 59.95)), clr_flank=0.4, clr_tip=0.5,
            end_gap=0.5, lead_in=1.5)
# LB rev 2 (2026-12-07 check job 1206_131713: the first bracket hit the dock-shoe inner face y 291 (bottom layers), the shoe M8 heads (top z 109.8)
# and, on the R side, 2 wire routes (XB3 pole 2a / F29 load, x -176 .. -157, y -279 .. -292.5, z 81 .. 97)): one column x -190.5 .. -177.5,
# y 279 .. 290.5 (between the bearing-bracket foot x <= -191.3, the wires x >= -176.1 and the shoe y >= 291), arm above the shoe heads.
LEDGE['LB'] = dict(foot=dict(x=(-190.5, -177.5), y=(279.0, 290.5)), flange_top=None, col_x=(-190.5, -177.5), arm=dict(x=(-207.0, -157.0), y0=290.5, z=(110.5, 128.0)),
                   screws=(-165.0, -198.0), z=119.25, taps=((-184.0, 284.75),))
# SPACER REV C2 (2026-12-07 spacer_alt.json / spacer_alt2.json): a full-height 18 square hit hard wire routes at 7 sites (0,+-200 / 165,-200 / 110,-165 /
# -165,-166 / 165,200 / -145,+-278). C2 = square NUT BLOCKS 17 x 17 (R3 vertical edges), 12 / 16 long at the ends, round d13 neck between (as B2's neck).
# The 2 rear shelf sites (-145, +-278) turn the square -/+33.7 deg so a flat faces the electrical fastener head at (-130, +-268) (1.5 clear; axis-aligned
# square 17 hit it 1.6 mm3). Band shelf U-notch there widened to hw 11.5 (rotated block reaches x +-10.6).
SPACER.update(rev='C', square=17.0, sq_r=3.0, neck=13.0, block_bot=17.5, block=16.0, ang={(-145.0, 278.0): -33.7, (-145.0, -278.0): 33.7})
LEDGE['NOTCH'].update(hw=9.5, hw_rot=11.5)
LEDGE['NOTCH'].update(y_out_rot=289.5)   # rotated block reaches |y| 288.63 (check job 1206_135056_55163 pairwise: BR 9.5 / BM 0.7 mm3 at y 287.5)
# SPACER REV C3 (2026-12-07, user via main: "the whole thing should at least just be like a square extended upwards ... we need more material around the
# nuts"): FULL-HEIGHT square 24 x 24 (R3 vertical edges) from the d17 x 5.5 foot to the top, no neck. Walls round the M8 nut slot (13.3 wide, hex corners
# on +-x): flats 5.35, back wall at the hex corner 4.32. Per-site angle + local wire reliefs (never inside the nut zones) from spacer_c3.py -> out/ledge/spacer_c3.json.
SPACER.update(rev='C', c3=True, square=24.0, sq_r=3.0, ang={}, nut_keep=4.0)
# LEDGE HOLD-DOWNS M6 (2026-12-07, main ruling + user "i approve all changes"; FREEZE_REGISTER 12:30 / 12:50): the SCS M5 pre-tap 4.32 < 0.5 t = 4.77
# in the .375 A36 plate (laser rule, LESSONS F11/F38) -> the 8 plate taps are M6 (#m6Tap 5.16, tapped through) at the same positions.
# LF / LS: ISO 4762 M6 x 16 A2 in d11 counterbores (floor 6.5 -> tip flush with the plate underside, engagement 9.5 = 1.6 D).
# LB-L / LB-R: the 13 x 11.5 column cannot take a d11 counterbore -> M6 set screw / stud (DIN 976-1 M6 x 100 A2, ISO 4026 stops at 60) in the plate tap,
# d6.6 clearance up the whole column, ISO 10511 M6 nyloc (s 10, m 6) on the column top z 128. NO threadlocker (user: threadlocker only at J2).
LEDGE['hold'].update(size='M6', d=6.6, cb_d=11.0, L=16.0, head_d=10.0, head_h=6.0)
LEDGE['hold_LB'] = dict(size='M6', d=6.6, L=100.0, rod_d=6.0, nut_s=10.0, nut_h=6.0, plate_t=9.53)
