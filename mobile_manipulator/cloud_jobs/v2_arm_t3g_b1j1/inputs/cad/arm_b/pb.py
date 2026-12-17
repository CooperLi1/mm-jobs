"""Light arm, package B (coordinator GO 2026-11-29; research/arm_lightweight_study.md). SHARED INTERFACE SPEC for every link builder.
Kinematics are FROZEN from cad/arm (rev 7.1h): J1 at (299, +-238) on the crossbar, J2 162.2 above the bar top straight over J1,
L1 264, L2 245, RISE 130, D45 86, J5 -> gripper face 71.35, grip 127.9 beyond it, reach 794.25. Park width <= 646.
Frames (same as cad/arm): frame A = J1 axis on the BAR TOP (x fwd, y outboard (left arm), z up). Link frames F1..F5 sit ON the joint
axis, axes parallel to A at q = 0: F2 origin J2 (x along the upper arm to J3), F3 origin J3 (forearm rises RISE in +z, then runs +x
to J4), F4 origin J4, F5 origin J5. w = y in every link frame (+ = outboard). The right arm is the mirror image (y -> -y).
Units mm, kg, N.m."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ARM = os.path.join(HERE, '..', 'arm')
sys.path.insert(0, ARM)
import params_arm as PA                       # read-only: kinematics, stock table, hole rules, RobStride ACT data
from params_arm import STOCK, D_M3, D_M4, D_M5, D_M6, D_M8, TAP_DRILL, D_A3, D_A4, D_A5, GAP_RUN
# 2026-11-29 FREEZE hole audit (user rules 14:20 / 14:50): ONE shared table cad/common/holes.py. Clearance = ISO 273 MEDIUM (also where a plate
# bolts to an actuator's own threads: the old D_A* 0.1-over rule is superseded); every tapped hole in OUR parts at its PRE-TAP size: SendCutSend
# taps everything it makes -> SCS 'Hole Size' (M3 2.6, M4 3.41, M5 4.32, M6 5.16, M8 6.96); ISO tap drill only for a part SCS cannot tap.
sys.path.insert(0, os.path.join(HERE, '..'))
from common import holes as HOLES
D_M3, D_M4, D_M5, D_M6, D_M8 = (HOLES.clear(k) for k in ('M3', 'M4', 'M5', 'M6', 'M8'))      # 3.4, 4.5, 5.5, 6.6, 9.0
D_A3, D_A4, D_A5 = D_M3, D_M4, D_M5
TAP_SCS = dict(HOLES.TAP_SCS); TAP_ISO = dict(HOLES.TAP_ISO)
TAP_DRILL = TAP_SCS                           # every arm_b tapped hole is SCS-tapped (SCS-made parts)
D_PEM_M4 = 5.4                                # PEM CLS-M4 mounting hole (PEM catalogue 5.40 +0.08)

# ------------------------------------------------------------------ frozen kinematics
J1_X, J1_Y = PA.J1_X, PA.J1_Y                 # 299, 238
SHOULDER_DZ = PA.SHOULDER_DZ                  # J2 above the bar top (162.2)
L1, L2, RISE, D45 = PA.L1, PA.L2, PA.RISE, PA.D45
L56 = PA.L56                                  # J5 axis -> gripper mounting face along F5 x (71.35; was the J6 output face)
GRIP = PA.CLAW_GRIP                           # gripper mounting face -> grip point (127.9)
REACH = L1 + L2 + D45 + L56 + GRIP            # 794.25
ZS_OLD = PA.ZS                                # old J5 stator face above the tool line (53): F4 z of the J5 stator face may change
PARK_WIDTH_MAX = 646.0

# ------------------------------------------------------------------ actuators (package B)
RS = PA.ACT                                   # RobStride RS03 (J1) / RS04 (J2): official-STEP-measured data, cad/arm/actuators.py proxies
# Damiao: Damiao 2025 selection catalogue (official), pp. 9, 13, 15 drawings; STEP files pending (user approval for the download).
# Canonical frame as RobStride: origin = centre of the OUTPUT face, +Z out of the output, body at z < 0.
DM = {
 # DM6248P (P = crossed-roller output bearing). STEP (measure_dm2.py): axis; output face = front; Ø61 front section 21.75 long; SHOULDER face (d76) 21.75
 # behind the output face carries the stator M4 on PCD 68 (8 x, 6 deep, facing the output) + 4 x d4 pins on PCD 68; output: 4 x M4 on PCD 54 (5 deep)
 # + 6 x M4 on PCD ~32 + 3 x d4 pins on PCD 24; rear: 4 x d4 on PCD 52, M3 on PCD 68 (cover). The catalogue drawing's 'stator ring on the front face' = this shoulder.
 'DM6248P': dict(mass=0.628, rated=30.0, peak=97.0, ratio=48, od=76.0, len=62.5, body_len=52.5,
                 out_d=61.0, out_proud=1.75,                       # output disc d61, 1.75 proud of the housing front face (z 0 .. -1.75 = housing face at z -1.75)
                 out_boss_d=38.3, out_pcd=25.0, out_n=6, out_ang0=0.0, out_thread='M4', out_depth=7.0, out_pin_pcd=24.0, out_pin_d=4.0, out_pin_n=3,   # OUTPUT = d38.3 centre boss (STEP; all 3 builders agree). PCD 54 (8 x M4) = STATOR front ring
                 stator_front_pcd=54.0, stator_front_n=8,
                 hub_pcd=25.0, hub_n=6, hub_thread='M4', hub_depth=6.0,
                 st_face_z=-21.75, st_pcd=68.0, st_n=8, st_thread='M4', st_depth=6.0, st_pin_pcd=68.0, st_pin_d=4.0, front_d=61.0,   # stator SHOULDER face 21.75 behind the output face (STEP)
                 rear_pcd=68.0, rear_n=6, rear_thread='M3', rear_depth=5.0, rear_spigot_d=57.0, conn_len=10.0,
                 fw_limit=60.0),
 'DMJ10010L': dict(mass=1.375, rated=40.0, peak=120.0, ratio=10, od=120.0, len=52.7, body_len=37.7,   # official install drawing (vendor_models/damiao/DM-J10010L_install_drawing.pdf) + catalogue p.20; NO STEP: stand-in
                 out_bore=28.0, out_pcd=36.0, out_n=9, out_thread='M5', out_depth=5.0, pin_d=5.0, pin_r=19.5, pin_n=3, pin_proud=3.0,
                 front_st_pcd=106.0, front_st_n=10, front_st_thread='M4', front_st_depth=5.0,          # 10 x M4-6H 5 deep on the FRONT (output-side) flange face
                 rear_face_z=-37.7, rear_st_pcd=106.0, rear_st_n=10, rear_st_thread='M4', rear_st_depth=5.0, st_ang0=90.0,   # and on the REAR face (same PCD), holes at 90 + 36 k
                 cover_d=94.0, cover_len=15.0, v='24 V nominal, 24-48 V supported (manual p.? "Rated voltage: 24V (supports 24-48V)")',
                 fw_limit=80.0),
 'DM4340P': dict(mass=0.375, rated=9.0, peak=27.0, ratio=40, od=57.0, len=56.5, body_len=54.75,
                 out_d=27.0, out_proud=1.5, out_pcd=27.0, out_n=6, out_thread='M3', out_depth=6.0, out_pin_pcd=24.0, out_pin_d=4.0,   # 4340P output PCD 27 (wrist agent, STEP)
                 st_face_z=-1.5, st_pcd=50.0, st_n=6, st_thread='M3', st_depth=5.0, st_pin_d=3.0,
                 rear_pcd=38.0, rear_n=4, rear_thread='M3', rear_depth=4.0, fw_limit=18.0),
 'DM4310P': dict(mass=0.330, rated=3.5, peak=12.5, ratio=10, od=57.0, len=49.05, body_len=47.55,   # S3 2026-11-30 J6 WRIST ROLL (wrist owner, user latitude): crossed-roller output; Damiao drawing '4310 减速电机-rau 3505-2250717' + manual V1.3 (cad/arm_b/vendor_cache/damiao)
                out_d=35.0, out_proud=1.5, out_pcd=27.0, out_n=6, out_thread='M3', out_depth=6.0, out_pin_d=4.0, out_pilot=24.25,
                st_face_z=-1.5, st_pcd=50.0, st_n=6, st_thread='M3', st_depth=5.0, st_pin_d=3.0,
                rear_pcd=38.0, rear_n=4, rear_thread='M3', rear_depth=4.0, fw_limit=3.5),
 'DM4310': dict(mass=0.300, rated=3.0, peak=7.0, ratio=10, od=57.0, len=46.0, body_len=45.0,
                out_d=35.0, out_proud=1.0, out_pcd=27.0, out_n=6, out_thread='M3', out_depth=5.0, out_pin_d=4.0,
                st_face_z=-1.0, st_pcd=50.0, st_n=6, st_thread='M3', st_depth=5.0, st_pin_d=3.0,
                rear_pcd=38.0, rear_n=4, rear_thread='M3', rear_depth=4.0, fw_limit=3.5),
}
JOINT_ACT = dict(J1='DM6248P', J2='DMJ10010L', J3='DM6248P', J4='DM6248P', J5='DM4340P', J6='DM4310P')   # ALL-DAMIAO (coordinator 2026-11-29); J6 = WRIST ROLL DM-J4310 (user 2026-11-29, 6-DOF); the gripper has its own 4310
FW_LIMIT = dict(J1=40.0, J2=80.0, J3=60.0, J4=40.0, J5=18.0, J6=3.5)                      # firmware torque limits, N.m (structural criteria)
SPRING_J2 = 9.1                               # J2 balancer max, N.m: T1 pair 2 x Century 80911CS (main ruling 2026-12-03; was 8.5 for the 81046CS), INSIDE the upper-arm box

# ------------------------------------------------------------------ structure: closed bent 5052 boxes = the skin
T090, T125, T063 = 2.29, 3.18, 1.60           # 5052-H32 .090 / .125 / .063 (SendCutSend)
R090, R125, R063 = 0.81, 3.18, 0.89           # inside bend radius (SCS: .125 in for .125; DFM audit 2026-11-30: .090 = 0.81 (was 0.61), .080 = 0.97 (forearm))
T040 = 1.02                                   # 5052-H32 .040 (covers)
MINFL = {T090: 8.28, T125: 12.09, T063: 7.70, T040: 7.26}     # SCS minimum flange, 5052 (gauge audit G10, 2026-12-01; was 6.5 / 9.3 / 6.5, latent: every flange passed the real values)
HOLE_FROM_BEND = {T090: 6.0, T125: 8.0}      # holes >= 1/2 die width from the bend centreline
CHAMFER = 8.0                                 # 45 deg chamfer bends on the long box edges (octagonal section look)
# Upper arm box (F2): outer w +-WB, z +-HB about the J2-J3 line; U = web (bottom) + 2 walls (.090), structural lid .063 on top (PEMs <= 40 pitch)
WB, HB = 38.0, 41.0                           # outer half width (J3 DM6248P 62.5 long + ~9 for its rear plug inside), outer half height
WBI = WB - T090                               # inner face of the walls
# Forearm (F3): two mirrored .090 dogleg C-shells straddling the upper-arm box end at J3, rising RISE, running to J4; closed box.
WF = WB + GAP_RUN + T090                      # forearm shell outer half width at the elbow (43.29)

# ------------------------------------------------------------------ J1 / turret (frame A)
JB_T = T125
# ALL-DAMIAO J1 (2026-11-29): DM-J6248P with its own CROSSED-ROLLER output bearing -> no separate J1 bearing (the TTB-0329 + 5 clamp rings
# + shoulder-screw drive of the RS03 version are deleted). The 6248P hangs UNDER the JB hat top plate: its d76 SHOULDER face (21.75 behind the
# output face) on the plate underside, 8 x M4 from above into the shoulder; the d61 front section passes up through a d62 hole; the yoke base
# bolts straight onto the output face (4 x M4 PCD 54 + 6 x M4 PCD ~32 + 3 x d4 pins PCD 24, per the STEP).
# RISK: Damiao publishes no moment rating for the 6248P crossed roller (Big YAM uses it at J1/J2); J1 tilt loads S4 ~45 N.m, G2 ~180 N.m.
JB_P = 50.0                                   # JB hat top-plate TOP face (z)
J1_OUT_Z = JB_P - T125 + 21.75                # 6248P output face (68.57); its rear at JB_P - T125 - 40.75 = 6.07 above the bar top
JB_DISC_R = 50.0                              # top plate disc radius
JB_LEG_Y = 48.0                               # hat leg OUTER face |y| (6248P body r 38 + 3 + t); feet out to |y| 80
JB_FOOT_Y1 = 80.0
JB_M8 = [(20.0, 63.5), (20.0, -63.5), (-20.0, 63.5), (-20.0, -63.5)]   # 2026-11-29 turret: was +-68 (foot prying); LIFT must move the T-nuts
#   # M8x16 into 80/20 40-3915 T-nuts (bar top slots x +-20)
YOKE_Z0 = J1_OUT_Z + T125                     # 71.75: yoke base on the YSP .125 spacer on the J1 output boss
YOKE_T, YOKE_R_BEND = STOCK['al_250']['t'], STOCK['al_250']['r']   # .250 (turret FEA: .187 failed G1l/G2o 0.88 with the J1 boss support)
#   # .187 (FEA 2026-11-29: .125 failed G1/G2 -- the J2 vertical couple acts at the box walls (+-38), 40 mm in from the cheeks: cheek out-of-plane bending)
YOKE_R = 84.0                                 # base disc radius (park width: J1_Y + 84 = 322 per side)
J1_DRIVE = 'ISO 7379 d5 x 20 M4 shoulder screws x 3 on the RS03 output M4 pattern, through radial slots in the yoke base: torque only'
# J2 clevis (w along y): RS04 OUTSIDE the box on the inboard side; output face on the box inboard wall (w = -WB), rear face on the yoke's
# inboard cheek; the box's outboard wall rides on a stationary stub bolted (3 screws, torque-locked) to the outboard cheek; the stub carries
# the balancer crank INSIDE the box (post A), spring to post B in the box.
J2_OUT_W = -WB                                # RS04 output face (contacts the box inboard wall outer face)
J2_REAR_W = J2_OUT_W - 0.5 - 37.7             # 2026-11-30 VENDOR STEP (aifitlab DM-J10010L-2EC): rear (mounting) face -76.2 = output face - 0.5 (output proud) - 37.7 (body); was -75.7 (stand-in error). Cheeks move out 0.5 each side (YK symmetric), box / kinematics unchanged
CHEEK_IN_W = (J2_REAR_W - YOKE_T, J2_REAR_W)      # inboard cheek
CHEEK_OUT_W = (-CHEEK_IN_W[1], -CHEEK_IN_W[0])  # outboard cheek 77.5 .. 80.68: SYMMETRIC yoke (same part both arms), both cheeks stand over the J1 bearing ring
                                              # (FEA 2026-11-29: an outboard cheek at w 41 loaded the .125 base in plate bending between the cheek and the ring: G2 0.3)
YOKE_X = 84.0                                 # base / cheek-root half length along x: cheek bends span the full base edge (no bend-end corners)
J2B_FACE_W = 43.41                            # (agreed turret/upper 2026-11-29) J2 stub bracket (hat, .125) face toward the box (41); the stub J2S hangs inward from it

# ------------------------------------------------------------------ joints downstream (interfaces the link builders must keep)
# J3 (F2 x = L1): DM6248P INSIDE the upper-arm box, front face (stator ring d68 + output d61) on the OUTBOARD wall inside face, 8 x M4 from
# outside the wall into the stator ring; output through a hole in the outboard wall -> forearm OUTBOARD shell (via a drive disc as needed).
# The forearm INBOARD shell rides on a stationary stub on the upper-arm inboard wall (bearing / bushing), Kibo-style.
# J4 (F3 x = L2, z = RISE): DM6248P inside the forearm box end, output OUTBOARD -> wrist C (W1); same clevis rule (opposite side on a stub).
# J5 (F4 x = D45): DM4340P, axis z, in the wrist C; output -> gripper adapter (W2) -> gripper mounting face at F5 x = L56 (normal +x).
# Gripper (claw agent): DM4310 inside the gripper; mounting face interface agreed with the claw agent (TBD pattern).
# Cables: through the lid seams; every pass-through open to an edge. Damiao plugs: XT30(2+2) pigtail 100 mm + GH1.25 (setup).

# ------------------------------------------------------------------ criteria (study section 2, adopted)
CRIT = {
 'S4':  dict(desc='rated payload 4 kg, level, full reach, 1 g', need=2.0),
 "CR'": dict(desc='3 g x (arm + 2 kg), level; in-plane joint moments capped at the firmware limit', need=1.2),
 'G1':  dict(desc='100 N lateral at the grip, any pose incl. wrist pitch q4 +-90 (coordinator 2026-11-30)', need=1.5),
 'G2':  dict(desc='200 N lateral at the grip, overhead, straight wrist q4 = 0 (coordinator ruling 2026-11-30)', need=1.0),
 'E1':  dict(desc='100 N lateral at J3, overhead + level, 2 kg', need=1.5),
 'PK':  dict(desc='each joint at its firmware limit (FW_LIMIT)', need=1.5),
 'PKA': dict(desc='each joint at its actuator absolute peak', need=1.0),
 'FAT': dict(desc='fatigue at holes: Kt x sigma (S4 service) <= 60 MPa in 5052', need=1.0),
}
SY = 193.0                                    # 5052-H32 yield

# ------------------------------------------------------------------ FROZEN JOINT INTERFACES (2026-11-29, all-Damiao). Link builders must not change these
# without telling the arm lead (log in RESUME.md).
# J2 (F2 at J2): J10010L output face ON the box inboard wall outer face (w -38): 9 x M5 PCD 36 (from inside the box, M5x10), 3 x d5 pins (3 proud)
#   -> holes 5.2 in the wall + an inside .125 hub doubler ring (d90) so the pins engage 5.4. Box outboard wall at J2: boss ring (6061 .250) with a
#   61808 bearing (40 x 52 x 7) on the turret's stationary stub J2S (d40, w 28.3 .. 41; 3 x M4 tapped in its outboard face for the crank).
J2S_W = (J2B_FACE_W - 16.2, J2B_FACE_W)      # 27.21 .. 43.41 (DFM 2026-11-30: 16.2, J2B face +2 for the BS2 button heads) (2026-11-30: 14.2 long, bearing-retention rule); 3 x d4.2 THROUGH (M4x30 through crank + J2S into PEMs in J2B)
J2_BEARING = '61808-2RS (40 x 52 x 7) in the upper-arm outboard boss, on the J2S stub; axially located both ways'
# J3 (F2 x = L1): DM6248P INSIDE the upper-arm box, output OUTBOARD; output face at w = J3_OUT_W (3 mm outside the box wall); its shoulder
#   (w = J3_OUT_W - 21.75) on an internal .125 bracket of the upper arm tied to BOTH walls; d61 front through a d64 hole in the outboard wall.
#   SINGLE-SIDED: the forearm hangs on the 6248P output (crossed roller) only -- no opposite stub (revisit if the bearing rating is low).
J3_OUT_W = 40.90                              # 2026-12-01 (turret/upper owner, user-approved 2 J3 rings .187 + .090 = 7.04): as-built boss face 40.90 (was 40.87).
J3FS_T = 0.10                                 # forearm J3FS diamond friction shim between the boss face and the OS cheek (forearm owner)
# (agreed upper/forearm 2026-11-29) J3 output BOSS face: the forearm HUB bolts to the 6 x M4 PCD 25 boss (NOT PCD 54 = stator)
FA_W_OUT = J3_OUT_W + J3FS_T + T090           # forearm outboard shell outer face 43.29 (boss 40.90 + shim 0.10 + OS .090; 2026-12-01: the shim is now in the stack)
FA_W_IN = -FA_W_OUT                           # forearm inboard shell outer face; forearm box outer +-43.29 over its length
# J4 (F3: x = L2, z = RISE): DM6248P inside the forearm box end, output OUTBOARD at w = J4_OUT_W (3 outside the forearm shell); shoulder on an
#   internal bracket of the forearm tied to both shells; SINGLE-SIDED (wrist hangs on the J4 output).
J4_OUT_W = 46.29                              # FROZEN (forearm + wrist built to it): J4 output boss face; wrist SP4 inner face
# J5 (F4: x = D45 from J4): DM4340P, axis z, centred on the tool line w = 0; wrist C carries its stator (6 x M3 PCD 50 front face) ;
#   output -> W2 (.125 bent) -> gripper: 4310 REAR face at F5 x = GRIPPER_FACE_X, normal +x, 4 x M3 on PCD 38 at 45 + k 90 (gripper agent).
GRIP_FROM_FACE = 87.0                         # gripper agent rev 1 (pad centre from the 4310 rear face); grip point stays at REACH
GRIPPER_FACE_X = L56 + GRIP - GRIP_FROM_FACE  # 112.25 from the J5 axis
J6_REAR_X = GRIPPER_FACE_X - 6.35 - 49.05   # S3 2026-11-30: J6 = DM-J4310P-2EC (49.05 long, crossed roller): rear face F5 56.85; output / gripper / tool point UNCHANGED. Was - 46.0 (DM-J4310)
_J6_REAR_X_OLD = GRIPPER_FACE_X - 6.35 - 46.0      # J6 RESTORE 2026-11-29 (wrist): J6 DM-J4310 rear face F5 59.90 (output 105.90 = gripper plate-A face); J6 frame at L56 71.35

# ------------------------------------------------------------------ DECISIONS 2026-11-29 (arm lead)
Q2_RANGE = (-10.0, 185.0)                     # was -15..185: the upper-arm box (HB 41) meets the yoke flange at -15 (807 mm3); -10 leaves 3.4 mm
Q1_RANGE = (-90.0, 155.0)                     # REVIEW C2 / M7 (2026-11-30, turret owner): J1 soft range -90..170 -> -90..155. The J1 hard stops (DOG1 / DOG2 on the
                                              # yoke vs post JP1 on the JB leg) touch at about -95 / +157; the dog taps must stay >= half die from the cheek bends,
                                              # which fixes the dog spacing (76 deg) and so the 254.5 deg free range. The J1 loose-wire loop lies between the dogs.
