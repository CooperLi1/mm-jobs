"""Carriage sleeve v1 (concept): every number in one place. Robot frame mm (+X fwd, +Y left, +Z up). Carriage heights are dz from the
crossbar TOP (B). Read-only inputs: cad/params.py, cad/lift/params_lift.py, cad/arm/out/kinematics.json, base_v1 meshes."""
import os, sys, json, math, importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ENC = os.path.dirname(HERE); CAD = os.path.dirname(ENC)
sys.path.insert(0, os.path.join(CAD, 'lift'))
import params_lift as L                                   # noqa: E402  (read only)
KIN = json.load(open(os.path.join(CAD, 'arm', 'out', 'kinematics.json')))

# ---- robot (from the lift / arm files) --------------------------------------------------------------------------------------
PLATE_TOP = L.PLATE_TOP_Z                 # 50.95
B_LOW, B_HIGH = L.Z_MIN, L.Z_MAX          # bar top 384.45 .. 1184.45
OVERTRAVEL = 4.8                          # below the bottom of travel (base_v1)
J1X, J1Y = L.J1_X, L.J1_Y                 # 299, 238
BAR = dict(x=(L.BAR_X0, L.BAR_X0 + L.BAR_W), hy=L.CROSSBAR_L / 2, dz=(-L.BAR_H, 0.0))      # 259..339, 318
PLATE = dict(x=(L.PLATE_BACK_X, L.PLATE_FRONT_X), hy=L.YF_OUT, dz=(L.WEB_BOT, L.HORN_TOP))  # carriage plate 68..72.75, |y| 121
GUS = dict(y=(L.YF_OUT, L.YF_OUT + L.GUS_T), x1=L.FL_X1, root_x1=L.CARR_FL_X1, tail_x0=L.GUS_TAIL['x0'], tail_dz=L.GUS_TAIL['dz'])
GUS_OUTLINE = [(L.PLATE_FRONT_X, L.WEB_BOT), (L.CARR_FL_X1, L.WEB_BOT), (L.BAR_X0 - L.GUSSET['seat_x0'], L.GUSSET['seat_bot']),
               (L.FL_X1, L.GUSSET['seat_bot']), (L.FL_X1, -L.BAR_H), (L.BAR_X0, -L.BAR_H), (L.BAR_X0, L.HORN_TOP), (L.PLATE_FRONT_X, L.HORN_TOP)]
TAIL = [(L.GUS_TAIL['x0'], L.GUS_TAIL['dz'][0]), (L.PLATE_FRONT_X, L.GUS_TAIL['dz'][0]), (L.PLATE_FRONT_X, L.GUS_TAIL['dz'][1]), (L.GUS_TAIL['x0'], L.GUS_TAIL['dz'][1])]
SEAT = dict(x=(L.BAR_X0 - L.SEAT['ext_r'], L.FL_X1), y=(L.SEAT_TAN_Y, L.TAB_Y_OUT), tab_dz=(-L.BAR_H - L.GUS_T, -L.BAR_H))
SEAT['plate_dz'] = (SEAT['tab_dz'][0] - L.SEAT['t'], SEAT['tab_dz'][0])                   # A36 .375 seat plate: -55.88 .. -46.35
PAN = dict(x=L.TOF_PAN['x'], dz=L.TOF_PAN['dz'])
JB = dict(x=(J1X + L.ARM_JB['x'][0], J1X + L.ARM_JB['x'][1]), y=L.ARM_JB['y'], dz=L.ARM_JB['dz'])        # 225..361, |y| 148..318, +10..+16.35
RS04 = dict(r=60.0, dz=(16.35, 55.85))    # J1 actuator stator (fixed to the JB)
TURRET_LOW = 27.0                         # lowest rotating turret part above the bar top (arm STEP, solid T2 at z 411.4 with bar top 384.4)
T2_SWEEP_R = 73.0                         # T2 stop flange sweep radius (arm LIFT_INTERFACE)
JS = dict(x=(228.5, 279.7), y=(170.1, 227.9), dz=(16.4, 35.4))   # J1 stop block (fixed), left arm (arm STEP)
PARK_LOW = 62.7                           # parked upper arm underside above the bar top (arm STEP z 447.1)
PARK_INNER_Y = 205.3                      # parked arm inner face |y| (arm STEP)
CAM_FRONT = dict(x=107.2, z=1224.2, board_low=1205.0)   # lift camera_check.json lens; board lowest edge ~1205 (32 mm board tilted 35 deg: estimate)
ESTOP = dict(z0=L.ESTOP_REAR['z0'], y=(40.0, 100.0), x=(-140.0, -65.0))
DECK_TOP = 291.95                         # base_v1 white deck top (plate top 50.95)
WELL_HY = 161.0                           # base_v1 well half width

# ---- column skin (column_v1 agent: ASSUMED interface, flush prism, no outward step where the sleeve runs) ---------------------
COL = dict(x=(-115.0, 87.0), hy=143.0, lip_hy=131.0, blind_x=80.0)   # column_v1 NOTES 23:16: wrap U x -115..87, |y| 143, front lips to |y| 131, blinds at x 80

# ---- the sleeve (this concept) ----------------------------------------------------------------------------------------------
T = 3.0                                   # sheet / band wall
GAP_COL = 3.0                             # sleeve inner edge to column skin (<= 4: no finger entry), TPU wiper lip closes it to ~0
STEP_X = 180.0                            # collar (low top) | bar deck (high top)
REAR_X = -100.0                           # U-arm ends (sleeve open at the rear: the grey column back stays whole, e-stop free)
FRONT_X = 390.0                           # front band face (gussets / seat plates end at 384)
HY_COLLAR = 175.0                         # collar outer face |y| (parked arm 205 -> 30 clear)
HY_WING = BAR['hy']                       # 318: wings flush with the bar ends (no added width)
IN_HY = COL['hy'] + GAP_COL               # 156
KEEL_HY = GUS['y'][1] + 3.65              # 131: bottom-sheet slot round the gussets / ToF pan (keel hangs below)
DZ_DECK_TOP = TURRET_LOW - 4.0            # +23: deck / turret-cover top, 4 mm under the rotating turret
DZ_COLLAR_TOP = -12.0                     # collar top (3 above the carriage horns -15)
DZ_BOTTOM = SEAT['plate_dz'][0] - T       # -58.88: bottom sheet underside (top face on the seat plates)
HOLE_R = RS04['r'] + 4.0                  # 64: turret-cover hole round the J1 stator (co-moving, <= 4)
T2_REAR = (90.0, 83.0)   # T2 column-side edge: x 90 behind the wrap lips (|y| >= 128), x 83 in front of the blind plane (|y| < 128)
# keel pod K (printed, white): closes the keel (flange roots, gussets, ToF pan) below B1; dives into the closed well tub at the bottom of travel
POD = dict(hy=134.0, x0=90.0, x1=FRONT_X, deep_x1=154.0, knee_x=154.0, dz_deep=-216.0, dz_front=-131.0)   # deep bin ends x 154: >= 25 from the dock's narrowing at x 179 (column_v1)
POD_LOW = B_LOW + POD['dz_deep'] - OVERTRAVEL          # 163.65
TUB = dict(hy=WELL_HY, floor=POD_LOW - 25.0, x0=-125.0)  # closed well tub (column_v1 / base): walls on the well edge, floor <= 138.6
BASE_DIP = 223.95; BASE_BAND_IN_X = 399.5
# carriage payload (coordinator 2026-11-27, placeholders): stereo overhead camera at y 0 looking forward/down behind a window in F; camera relay board
STEREO = dict(board=(80.0, 25.0), base=60.0, x=(366.0, 384.0), lens_x=389.0, lens_r=8.0, dz_c=-8.0, tilt=35.0, fov=(90.0, 70.0), reach=1500.0)
#   placeholder board 80 (y, lenses at y +-30) x 25 (z) x 18, lens tips at x 389 (1 mm behind the F face), looking forward 35 deg down, FoV 90 x 70, 1.5 m
STEREO_WIN = dict(hy=45.0, dz=(-28.0, 12.0))                                                     # opening in F (90 x 40), TPU lip frames it
RELAY = dict(x=(239.0, 259.0), hy=40.0, dz=(-52.0, 8.0))                                         # 80 x 60 x 20 board standing on the bar REAR face, in the trough
SCREW = 'M5 x 12 ISO 7380-2 flanged button head (3 mm hex key)'

def deck_plan():
    """Outer plan outline (one side mirrored): collar |y| 175 from the rear ends to STEP_X, wings to |y| 318."""
    return [(REAR_X, HY_COLLAR), (STEP_X, HY_COLLAR), (STEP_X, HY_WING), (FRONT_X, HY_WING),
            (FRONT_X, -HY_WING), (STEP_X, -HY_WING), (STEP_X, -HY_COLLAR), (REAR_X, -HY_COLLAR), (REAR_X, -IN_HY),
            (COL['x'][1] + 1, -IN_HY), (COL['x'][1] + 1, IN_HY), (REAR_X, IN_HY)]

# screws (x, y>0 side, role); mirrored for -Y. All the same screw.
SCREWS = dict(
    fit_once=[(125.0, GUS['y'][1], 'SB bracket -> gusset outer face (SCS M5 tap in 6.35 5052), horizontal, dz -38'),
              (160.0, GUS['y'][1], 'SB bracket -> gusset outer face, horizontal, dz -38')],
    K=[(140.0, POD['hy'], 'pod side -> gusset outer face (SCS M5 tap), horizontal from outside, dz -100'),
       (300.0, POD['hy'], 'pod side -> gusset outer face (SCS M5 tap), horizontal, dz -90')],
    T2=[(-75.0, 165.0, 'T2 collar top -> SB top tab (SCS M5), from above'), (122.0, 165.0, 'T2 -> SB top tab, from above')],
    B1=[(-75.0, 165.0, 'B1 + S band rear lip -> SB bottom tab, from below'), (250.0, 165.0, 'B1 -> seat plate (SCS M5 in A36 .375), from below'),
        (379.0, 145.0, 'B1 + F band under-lip -> seat plate front end, from below')])

# ---- arm forward kinematics (left arm; right = mirror) ----------------------------------------------------------------------
J = KIN['joints']
def _ry(a):  # rotation about -y by a (deg): x -> z positive
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
def _rz(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def fk(q, bar_top, side=1):
    """Points J2, J3, elbow-rise, J4, J5, J6, tip in the robot frame (q in deg, left-arm convention; side -1 mirrors)."""
    q1, q2, q3, q4, q5, q6 = q
    o = np.array([J1X, side * J1Y, bar_top]); R1 = _rz(q1 * side)
    p2 = o + R1 @ np.array([0, 0, 162.2]); R2 = R1 @ _ry(q2)
    p3 = p2 + R2 @ np.array([264.0, 0, 0]); R3 = R2 @ _ry(q3)
    pe = p3 + R3 @ np.array([0, 0, 130.0]); p4 = p3 + R3 @ np.array([245.0, 0, 130.0]); R4 = R3 @ _ry(q4)
    p5 = p4 + R4 @ np.array([86.0, 0, 0]); R5 = R4 @ _rz(q5)
    p6 = p5 + R5 @ np.array([69.75, 0, 0]); tip = p6 + R5 @ np.array([129.8, 0, 0])
    return [p2, p3, pe, p4, p5, p6, tip]
POSES = KIN['poses_deg']
