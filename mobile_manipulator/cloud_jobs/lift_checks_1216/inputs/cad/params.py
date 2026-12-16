"""Shared top-level parameters (mm, kg). Owner: base agent. Other agents READ ONLY.
Frame: +X forward, +Y left, +Z up, origin on the floor at the base centre.
REV 5 = reach-study option G (user approval 2026-11-26, cad/review/reach_study/REACH_STUDY.md): FOUR omni wheels in an "X" (the same straddle
modules rotated 45 deg into the corners), octagon plate 798 x 638, NO stiffener angles (base FE: not needed; bolt-on option), no corner pads, lift at COLUMN_X 0 with an
800 mm stroke (~7 ft overhead), crossbar 141.25 mm further forward on carriage gussets (J1 x +299), battery + electronics + optional ballast at the rear.
Archived: the "+" base in base/rev4_plus/ (its params.py = this file at rev 4i), the 3-wheel base in base/rev_3wheel/, lift rev 4d in lift/rev4d/."""
import math, os

# ---------------------------------------------------------------- top level
BASE_WIDTH = 640.0           # overall envelope width (Y): door-limited (robot incl. parked arms <= 646). Plate 638
BASE_LENGTH = 800.0          # overall envelope length (X). Plate 798
PLATE_HALF_L = 399.0         # plate front / rear edge at x = +-399 (798)
PLATE_HALF_W = 319.0         # plate side edges at y = +-319 (638)
FOOTPRINT_D = math.hypot(BASE_WIDTH, BASE_LENGTH)   # = 1024: envelope diagonal (name kept for old readers)
WHEEL_D = 201.9              # rev 5.1 (user 2026-11-26): AndyMark 8 in. Dualie omni am-0463a, dia 7.95 in (drawing). Was OW200 210 (documented alternative: same brackets, plate 4 mm higher)
WHEEL_D_OW200 = 210.0        # the plate's wheel notches stay sized for this wheel too
LIFT_STROKE = 800.0          # rev 5: 1000 -> 800 (user: ~7 ft overhead is enough). Standard 1000 mm HGR15 rails + SFU1610 (Amazon stock lengths), stroke = 1000 - 200
RIDE_DROP = (WHEEL_D_OW200 - WHEEL_D) / 2   # = 4.05: the whole robot rides this much lower on the Dualie (axle stays 50.0 above the plate top)
SHOULDER_Z_MIN = 550.7 - RIDE_DROP   # = 546.65: J2 axis at the bottom of travel (the lift is unchanged relative to the plate: bar top 333.5 above the plate top + 162.2)
SHOULDER_Z_MAX = SHOULDER_Z_MIN + LIFT_STROKE   # = 1346.65 (OW200: 1350.7). Arm straight up: fingertip ~ 1346.65 + 821 = 2168 >= 7 ft (2134)
# Crossbar / J1 (lift owns the bar; J1_Y is set by the arm: cad/arm/LIFT_INTERFACE.md + CROSSBAR_REQUEST.md).
J1_Y = 238.0
CROSSBAR_END_BEYOND_J1 = 80.0            # arm rev 7.1 (LIFT_INTERFACE 22:17): bar end 80 outboard of J1 -> bar 636 (lift rev 5.1c). Was 65:          # lift rev 5 / arm rev 7: bar end 65 outboard of J1 (arm asks 64.75: its JB outboard wall bears on the bar top)
CROSSBAR_LEN = 2 * (J1_Y + CROSSBAR_END_BEYOND_J1)          # = 636 (arm rev 7.1)
# Arm geometry as BUILT (arm rev 6 + claw C), information for the base's point-mass models; re-measure when rev 7 lands.
UPPER_ARM = 263.5
FOREARM = 244.4
WRIST_TO_GRIP = 286.1
ARM_REACH = 813.3                                           # J1 axis -> grip centre, arm straight and level (arm rev 6)

# ---------------------------------------------------------------- base plate datum
PLATE_MATERIAL = 'steel_375'         # mild steel, flat, .375" (9.53 mm). Every plate thread is M8, SCS-tapped (never hand-tapped, user rule)
PLATE_T = {'steel_250': 6.35, 'steel_375': 9.53, 'steel_500': 12.7}[PLATE_MATERIAL]
AXLE_ABOVE_PLATE = 50.0              # wheel axle above the plate top: fixed by the two wheel brackets (same parts for either wheel)
PLATE_TOP_Z = WHEEL_D / 2 - AXLE_ABOVE_PLATE   # = 50.95 (OW200: 55.0). Top face of the base plate: the mounting datum for everything on the base

# ---------------------------------------------------------------- wheels: 4 identical straddle modules, "X" layout (rev 5)
WHEEL_LAYOUT = 'X'
N_WHEELS = 4
WHEEL_ANGLES_DEG = (45.0, 135.0, 225.0, 315.0)   # azimuth of each module's AXLE (outward): FL, RL, RR, FR. Each wheel rolls at 90 deg to it
WHEEL_W = 50.8                           # Dualie hub / roller width 2.00 in (the wheel's own 3 screw heads stand 5.08 further out on the outboard face: 55.9 overall). OW200: 57.5
WHEEL_W_OW200 = 57.5
WHEEL_CENTER_R = 258.0                   # reference radius the module is MODELLED at (module frame, base/model.py); placement below moves it
# Contacts: the module outline (measured from the CAD: +-115.97 in x and y at 45 deg, bearing-bracket tab corners) put 0.5 mm inside the
# 798 x 638 plate edges -> contacts at (+-282.5, +-202.5). (Study: +-283 / +-203, flush.)
WHEEL_CONTACT = (282.5, 202.5)
WHEEL_CONTACTS = [(WHEEL_CONTACT[0] * sx, WHEEL_CONTACT[1] * sy) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]   # FL, RL, RR, FR (CCW), same order as WHEEL_ANGLES_DEG
def _rs(a, c):
    u = (math.cos(math.radians(a)), math.sin(math.radians(a))); t = (-u[1], u[0])
    return (c[0] * u[0] + c[1] * u[1], c[0] * t[0] + c[1] * t[1])
# Plate outline for other agents (CCW; = base/model.py plate_vertices()): 798 x 638 rectangle, each corner cut at 45 deg 3 mm outside the bearing bracket.
PLATE_OUTLINE = [(399.0, 144.0), (224.0, 319.0), (-224.0, 319.0), (-399.0, 144.0), (-399.0, -144.0), (-224.0, -319.0), (224.0, -319.0), (399.0, -144.0)]
WHEEL_R = {a: _rs(a, c)[0] for a, c in zip(WHEEL_ANGLES_DEG, WHEEL_CONTACTS)}      # = 342.95: contact radius along the axle direction
WHEEL_S = {a: _rs(a, c)[1] for a, c in zip(WHEEL_ANGLES_DEG, WHEEL_CONTACTS)}      # = -+56.57: tangential offset of the module (toward the x axis)
WHEEL_AXIAL_INSET = 62.0
WHEEL_OUT_BRACKET_X = 38.0               # wheel centre plane -> outer face of the outboard bracket (asserted in base/params_base.py)
WHEEL_OUT_BRACKET_HALF_LEN = 126.0       # half length of the outboard bracket (along the rolling direction)
WHEEL_AXLE_TIP_X = 63.5                  # rev 5: 61 -> 63.5 (KFL001 ring corrected to 14.5 wide: the axle screw head ends 63.0 from the wheel centre plane)
PLATE_R = FOOTPRINT_D / 2                # only used as a tool length in the model
# Rigid four-wheel base (WHEEL_CONTACT.md decision kept). In the X the CG sits off both diagonals, so the robot no longer see-saws on a twisted floor.
SWING_ENABLED = False                    # the rev 4c swing plate does not exist for the X (archived in base/rev4_plus)
RIGID_SETTLE = 2.0                       # wheel gap (mm) before the 4th wheel lands on a twisted floor; its tilt is subtracted in the tip-acceleration margins
SWING_TRAVEL = 3.0; SWING_PRELOAD_N = 250.0   # names kept for old readers (cad/assembly); unused

# ---------------------------------------------------------------- interface base <-> lift (two wide-set uprights, mounted entirely from above)
COLUMN_X = float(os.environ.get('MM_COLUMN_X', 0.0))   # rev 5: lift plane (upright centres) at x 0 (was -100). The env variable is for studies only
COLUMN_Y = 0.0
UPRIGHT_Y = 80.0                     # lift rev 5 NARROW column (user 2026-11-26): uprights at (COLUMN_X, +/-80), rails 160 apart (was 157 / 314); whole lift inside |y| <= 147 at the plate
# Lift foot = one side bracket per upright + 4 end angles (lift BASE_REQUESTS rev 4). On the X base nothing of the base is within x -137..+137 at
# |y| 135..230, so the side-bracket leg takes its native length (COLUMN_X + 63) again (the "+" base cut it at x -66 for the side wheel modules).
LIFT_BRACKET_Y = UPRIGHT_Y + 52.35                   # = 209.35: screw line of each bracket's horizontal leg
LIFT_FOOT_X_MAX = 1.0e9                              # no base limit on the foot length any more (was -66, "+" side modules)
LIFT_BRACKET_X1 = COLUMN_X + 70.0                    # lift rev 5: side bracket symmetric fore-aft (x -70..+70), one part number for both sides
LIFT_HOLD_DOWN = ([(x, sg * LIFT_BRACKET_Y) for sg in (1, -1) for x in (COLUMN_X - 55.0, COLUMN_X, COLUMN_X + 55.0)]   # side brackets (lift rev 5: symmetric -55 / 0 / +55)
                  + [(COLUMN_X - 71.85, sg * UPRIGHT_Y) for sg in (1, -1)]                                      # rear end angles
                  + [(COLUMN_X + 71.85, sg * UPRIGHT_Y) for sg in (1, -1)])                                     # front end angles
LIFT_LINK_SCREWS = []                # no shared screws with the base stiffeners (the angles stop clear of the foot, base/PARTS.md)
LIFT_DOWEL_HOLES = []                # no pins (user rule)
LIFT_LOCATING_HOLES = []; LIFT_CLEARANCE_HOLES = []
LIFT_BRACKET_FOOT = dict(x0=COLUMN_X - 70.0, x1=LIFT_BRACKET_X1, y0=UPRIGHT_Y + 20.0, y1=UPRIGHT_Y + 66.4)    # bracket leg on the plate
UPRIGHT_THREAD = 'M8x1.25'
LIFT_MOTOR_CUTOUT = (COLUMN_X + 1.0, COLUMN_X + 83.0, -UPRIGHT_Y + 23.0, -UPRIGHT_Y + 94.0)   # x0, x1, y0, y1 (82 x 71, R8): stepper hangs through, beside the -Y upright. Base 5.1h-2e (lift 5.2p request): +4 in y (was +19 / +90)
LIFT_BELOW_PLATE_MIN_Z = 30.0
LIFT_ZONE = dict(x0=COLUMN_X - 105.0, x1=COLUMN_X + 100.0, half_w=UPRIGHT_Y + 67.0)           # lift rev 5: plan keep-in x -105..100, |y| <= 147 (foot, chain + switches behind the uprights, ToF on the -Y front angle)
LIFT_BRACKET_ZONE = dict(x0=COLUMN_X - 70.0, x1=LIFT_BRACKET_X1, y0=UPRIGHT_Y + 20.0, y1=UPRIGHT_Y + 67.0)
LIFT_REAR_ANGLE_ZONE = dict(x0=COLUMN_X - 98.0, x1=COLUMN_X - 40.0, y0=UPRIGHT_Y - 18.0, y1=UPRIGHT_Y + 18.0)
LIFT_LINK_ZONE = dict(x0=COLUMN_X + 40.0, x1=COLUMN_X + 98.0, y0=UPRIGHT_Y - 18.0, y1=UPRIGHT_Y + 18.0, z0=PLATE_TOP_Z)        # front end angles (name kept)
LIFT_GUARD_ZONE = None
LIFT_PLATE_FLATNESS = 0.3
LIFT_FOOT_STIFFNESS = 1.8e9          # N.mm/rad per upright (lift agent): upright-to-plate joint
LIFT_HIGH_ZONE = dict(x0=COLUMN_X - 105.0, x1=COLUMN_X - 40.0, y0=-115.0, y1=115.0, z0=200.0)   # lift rev 5: drag chain + limit switches BEHIND the uprights
ROLLER_K = 500.0                     # N/mm per wheel contact, mid-window value used in the sums (UNMEASURED for the Dualie's SBR 80A rollers too: test T1)
ROLLER_K_WINDOW = (550.0, 600.0)
CORNER_PADS = None                   # rev 5: DELETED (the X corners are wheels). Push tipping: interlock only (base/PUSH_TIPPING.md)
SPINE_ENABLED = False
FOOT_HOLES = []

# ---------------------------------------------------------------- arm placement (READ by the arm agent)
CROSSBAR_FWD = 139.25                # lift rev 5.2: HGH20CA blocks are 2 mm taller (30 vs 28): -2 keeps J1 at 299. arm rev 7.1: -20 so J1 (SHOULDER_X 299) sits on the bar centreline (lift rev 5.1c). Was 161.25:               # crossbar carried this far further forward than rev 4d on the carriage side-flange gussets (lift rev 5; +20 for arm rev 7: bar centreline 20 ahead of J1)
J1_BEHIND_BAR = 0.0                  # arm rev 7.1: J1 on the bar centreline (was 20: rear top slot).                # arm rev 7: J1 axis over the bar's REAR top slot, 20 behind the bar centreline (cad/arm/params_arm.py J1_FWD)
SHOULDER_AHEAD = 159.75 + CROSSBAR_FWD - J1_BEHIND_BAR   # lift rev 5.2: 159.75 = upright half 40 + HGH20CA 30 + carriage 4.75 + 45 + bar half 40   # = 299.0: J1 axis ahead of the lift plane
SHOULDER_X = COLUMN_X + SHOULDER_AHEAD               # = +299.0: J1 x, 100 mm behind the plate front edge (399). Arm bases at y = +/-J1_Y
CROSSBAR_X = SHOULDER_X + J1_BEHIND_BAR              # = +299.0 (arm rev 7.1): crossbar centreline (bar front face x 339)
J1_X = SHOULDER_X
ARM_PARK_ENVELOPE = dict(x_max=PLATE_HALF_L, half_w=323.0, note='parked / stowed arms (lift at the bottom): x <= 399 (plate front edge), |y| <= 323 '
                         '(646 door rule). '
                         'park (user): arms face forward, folded BACKWARD beside the column: the lift is inside |y| <= 125 behind the bar above z 275 (cad/lift/ARM_INTERFACE.md)')

# ---------------------------------------------------------------- masses / positions for whole-robot calcs
LIFT_FIXED_MASS = 21.89; LIFT_FIXED_CG_Z = 491.0 - RIDE_DROP     # lift rev 5 as built (cad/lift/out/kinematics.json: 21.887 kg, CG (14.9, -7.3, 491.0) with the plate top at 55). Was 20.26 / 575.7; lift rev 4c (integration rev 5, built): + camera mast with top / rear cameras (0.14 kg at z ~1440); rev 4b 20.11 / 580.6
CARRIAGE_MASS = 8.86                                # lift rev 5 moving mass (carriage + gussets + crossbar 606 + drag chain), CG 203.1 ahead of the column plane, 75.1 below the bar top. Was 5.88: moving, built (integration rev 5, arm rev 6): carriage + seat angles + crossbar 596 (+180 mm x 2.4 kg/m light 4080 = +0.43) + rear-face connector brackets + front camera; NO receivers (deleted)
LIFT_MASS = LIFT_FIXED_MASS + CARRIAGE_MASS
ARM_SPRING_MASS = 0.27                               # J2 balancer spring + 2 posts, each arm (user 2026-11-26)
ARM_MASS = 10.512                                    # base rev 5.1: cad/arm/out/kinematics.json total_mass 10.512 (21:17) INCLUDES the J2 spring (in link1 / link2; was 10.234 + 0.27).: arm rev 7 (cad/arm/out/kinematics.json total_mass 10.234) + spring. Was 9.81: each as lifted off, arm rev 6 (9.66 incl. the JB bracket) + its printed park dock (0.15); integration rev 5 (ASSEMBLY_NOTE 5); rev 5.1 9.66 (excl. 0.48 receiver)
RECEIVER_MASS = 0.0                                  # arm rev 6: receiver DELETED (only 4 M6 T-nuts stay on the bar, counted with the arm). Name kept for old readers; rev 5.1: 0.476
PAYLOAD = 2.0                                        # spec: 2 kg level tool at full reach (3 kg tool-down / within ~600 mm), user 2026-11-26
ARM_CG_FRAC = 0.344                                  # integration rev 5: arm rev 6 as lifted (incl. JB + dock), CG ahead of J1 outstretched / ARM_REACH 813.3 (set from the built model below)
# (SHOULDER_AHEAD / SHOULDER_X / J1_X: see 'arm placement' above)

