"""Arm-module parameters, REV 7 (mm, kg, deg). Owner: arm agent. Rev 6 archived (runnable) in rev6/, the interrupted rev 6.1 pass in
rev6_1_partial/ (reference only).
REV 7 = the USER-APPROVED layout sketch (sketch_rev7/rev7_layout_sketch.png, DESIGN_NOTES 'ARM REV 7 LAYOUT APPROVED'):
 - TOP VIEW: ONE centre line. J2 RS04, J3 RS04, J4 RS03, J5 RS06, J6 RS05 are all CENTRED on the arm line (lateral w = 0); the link boxes
   are 68.6 wide and centred on it. A RobStride sits between two walls: one link's wall on its stator face (via a printed stator ring for
   the RS04s, a shim for the RS03), the next link's wall on its output face. Off the line: only the flat side plates the RobStride
   mounting forces (elbow plate EP at J3; the wrist hub plate W1 at J4, because the RS03 mounts by its FRONT lugs) and printed stop pads.
 - SIDE VIEW: upper arm box horizontal (J2 -> J3 = L1); flat vertical elbow plate rising RISE; forearm box horizontal, parallel
   (J3' -> J4 = L2); J5 RS06 standing on top of the wrist (axis vertical, straight pose); J6 + claw on the forearm / tool line.
 - FOLDED (q2 180, q3 -180): forearm stacked ON TOP of the upper arm, same plane (YAM folded photo).
 - NO shoulder spring (user decision 2026-11-26: design without it first). The upper-arm box interior is kept free.
Frames (all built LEFT arm, +w = outboard = robot +Y; right arm = mirror): every link frame has its axes parallel to the robot frame at
q = 0 (x forward along the link, y outboard, z up). Pitch joints (J2, J3, J4) turn about the link's -y axis by +q (+q = tool up).
Read at build time (read only): cad/params.py, cad/lift/params_lift.py, cad/claw/out/variant_<V>.json + params_claw.py."""
import math, os, sys, json, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); CAD = os.path.join(HERE, '..')
if os.path.basename(HERE).startswith('rev'): CAD = os.path.join(HERE, '..', '..')      # archived copy
sys.path.insert(0, CAD)
import params as TOP                                              # base agent (read only)
def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    d = os.path.dirname(path); sys.path.insert(0, d)
    try: spec.loader.exec_module(m)
    finally: sys.path.remove(d)
    return m
try:
    LIFT = _load(os.path.join(CAD, 'lift', 'params_lift.py'), 'arm_ro_params_lift')
except Exception as e:
    print('params_arm: lift params not readable, using fallbacks:', e); LIFT = None
def _lp(k, d): return getattr(LIFT, k, d) if LIFT is not None else d

# ------------------------------------------------------------------ interface: base and lift (read, never written)
BASE_HALF_W = TOP.BASE_WIDTH / 2 - 1.5
BASE_HALF_L = TOP.BASE_LENGTH / 2 - 1.5
COLUMN_X = _lp('COLUMN_X', TOP.COLUMN_X)
CROSSBAR_X = _lp('CROSSBAR_X', 57.75)          # crossbar centreline (lift owns it)
# J1 fore-aft = ONE parameter (coordinator 2026-11-26: a parallel study may move the arms +50..+200 forward). The J1 bracket JB is defined
# relative to the BAR (its front leg on the bar's front face), so moving the bar moves the arm without redesign. J1_FWD = J1 axis relative
# to the bar centreline (-20: J1 over the rear top slot, so the RS03 (r 53) clears the wrap leg on the bar front face by 7).
# J1 is READ from cad/params.py SHOULDER_X (base / lift agents own it; reach study option G moves it to ~ +299). Env ARM_J1_X overrides
# (studies). The arm needs the crossbar CENTRELINE 20 mm AHEAD of J1 (J1 over the bar's rear top slot, so the RS03 (r 53) clears the wrap
# leg on the bar's front face by 7): REQUESTED crossbar x = J1_X + 20 (CROSSBAR_REQUEST.md). The JB is defined relative to the bar.
J1_FWD = 0.0                                   # rev 7.1 (user: 'the arm doesn't mount to the extrusion properly'): J1 ON the bar centreline (was -20).
                                               # REQUEST to the lift: J1_BEHIND_BAR 0 (CROSSBAR_FWD -20), bar end J1 + 80 (LIFT_INTERFACE.md)
J1_X = float(os.environ.get('ARM_J1_X', getattr(TOP, 'SHOULDER_X', CROSSBAR_X + J1_FWD)))
CROSSBAR_X_REQ = J1_X - J1_FWD                 # where the arm needs the bar centreline (lift today: CROSSBAR_X)
J1_Y = getattr(TOP, 'J1_Y', 238.0)
UPRIGHT_Y, UPR_DX, UPR_DY = _lp('UPRIGHT_Y', 157.0), _lp('UPR_DX', 80.0), _lp('UPR_DY', 40.0)
CARR_FLANGE_Y = _lp('YF_OUT', 198.0)
BAR_TOP_MIN = getattr(TOP, 'SHOULDER_Z_MIN', 550.7) - 162.2      # bar top at the bottom of travel (J2 travel read from cad/params.py)
STROKE = float(os.environ.get('ARM_STROKE', getattr(TOP, 'LIFT_STROKE', 1000.0)))
CB_W, CB_H = 80.0, 40.0                        # 4080 laid flat
BAR_DX = -J1_FWD                               # bar centreline ahead of J1 in frame A (+20)
BAR_FRONT = BAR_DX + CB_W / 2                  # bar front face, frame A x (+60)
BAR_REAR = BAR_DX - CB_W / 2                   # (-20)
BAR_SLOT_X = (BAR_DX - 20.0, BAR_DX + 20.0)    # the two top slots (frame A x: 0 and +40)
BAR_SIDE_SLOT_Z = -CB_H / 2                    # front-face slot centre (-20 below the bar top)
SLOT_DEPTH = _lp('SLOT_DEPTH', 12.25)
SLOT_OPEN = _lp('SLOT_OPEN', 8.13)               # 80/20 40-series slot opening (lift params_lift)
SLOT_LIP = _lp('SLOT_LIP', 4.5)                  # UNVERIFIED (params_lift)
SLOT_CAV_W = _lp('SLOT_CAV_W', 20.0)             # UNVERIFIED (params_lift)
BASE_TOP_Z = 215.0

# ------------------------------------------------------------------ claw (cad/claw rev 4.1, variant C)
CLAW_VARIANT = os.environ.get('CLAW_VARIANT', 'C')
_cj = os.path.join(CAD, 'claw', 'out', f'variant_{CLAW_VARIANT}.json')
_c = json.load(open(_cj)); _o = _c['open']
CLAW_GRIP, CLAW_TIP, CLAW_MASS = _c['grip_z'], _c['z_tip'], _o['mass_g'] / 1000.0
CLAW_COM = tuple(_o['cg'])
if _o['mass_g'] < 1240.0:     # rev 7.1h-9: claw rev 5e final numbers (coordinator, 2026-11-29) until cad/claw/out/variant_C.json is refreshed by the claw agent; envelope unchanged
    CLAW_MASS, CLAW_COM = 1.247, (0.08, 8.61, 62.49)
_ = None; CLAW_BB = (tuple(_o['bbox_min']), tuple(_o['bbox_max'])); CLAW_SWEPT_R = _o['swept_radius_bound']
CLAW_CLOSED_BB = (tuple(_c['closed']['bbox_min']), tuple(_c['closed']['bbox_max'])) if 'closed' in _c else CLAW_BB
CLAW_CAM = (_c.get('camera') or {}).get('envelope_camera_group_claw_frame'); CLAW_NECK_JSON = _c.get('neck'); CLAW_SRC = f'cad/claw/out/variant_{CLAW_VARIANT}.json'
_env = os.environ.get('CLAW_VARIANT'); os.environ['CLAW_VARIANT'] = CLAW_VARIANT
try:
    CLAWP = _load(os.path.join(CAD, 'claw', 'params_claw.py'), 'arm_ro_params_claw')
    CLAW_PLATE_Z, CLAW_ZSL, CLAW_HX, CLAW_HY = CLAWP.Z_ST, getattr(CLAWP, 'Z_SL', CLAWP.ZP + 16.0), CLAWP.HX, CLAWP.HY
except Exception as e:
    print('params_arm: claw params not readable:', e); CLAW_PLATE_Z, CLAW_ZSL, CLAW_HX, CLAW_HY = 55.0, 77.5, 55.5, 34.4
finally:
    if _env is None: os.environ.pop('CLAW_VARIANT', None)
    else: os.environ['CLAW_VARIANT'] = _env

# ------------------------------------------------------------------ actuators (measured on the official RobStride STEPs, unchanged from rev 6).
# Canonical frame: origin = centre of the OUTPUT face, +Z out of the output, body at z < 0.
ACT = {
 'RS03': dict(mass=0.880, rated=20.0, peak=60.0, od=106.0, body_d=89.32, len=56.6, price=225,
              z_stator=-2.5, z_rear=-56.6, out_d=70.0, out_pcd=30.36, out_n=6, out_thread='M4', out_depth=9.0, out_ang0=0.0,
              pin_pcd=30.36, pin_d=4.0, pin_n=3, pin_ang0=30.0, pin_proud=0.0,
              st_pcd=98.0, st_n=8, st_thread='M4', st_ang0=22.5, st_depth=8.0, lug_r=4.0, cover_d=79.5, conn_r=51.0),
 'RS04': dict(mass=1.420, rated=40.0, peak=120.0, od=120.0, body_d=120.0, len=55.7, price=255,
              z_stator=-0.5, z_rearface=-39.5, z_rear=-52.7, out_d=50.0, out_pcd=36.0, out_n=9, out_thread='M5', out_depth=3.5, out_depth_manual=6.5,
              out_angs=(45, 75, 105, 165, 195, 225, 285, 315, 345), pin_pcd=35.86, pin_d=6.0, pin_angs=(15, 135, 255), pin_proud=3.0,
              st_pcd=106.0, st_n=10, st_thread='M4', st_ang0=21.0, st_depth_rear=6.0,
              cover_d=94.0, stub_ang=75.0, stub_d=7.3, stub_z=-45.8, stub_r=58.2, conn_ang=255.0),
 'RS02': dict(mass=0.380, rated=6.0, peak=17.0, od=78.5, body_d=78.5, len=45.5, price=145,
              z_stator=-4.0, z_rear=-45.5, out_d=30.0, out_ring_d=43.0, out_pcd=24.0, out_n=6, out_thread='M4', out_depth=6.0, out_ang0=43.9,
              pin_pcd=24.0, pin_d=4.0, pin_n=3, pin_ang0=46.1, pin_proud=0.0,
              st_pcd=73.0, st_n=9, st_thread='M3', st_ang0=33.9, st_depth=8.0, cover_d=65.0),
 'RS06': dict(mass=0.621, rated=11.0, peak=36.0, od=87.0, body_d=87.0, len=50.5, price=210,
              z_stator=-1.5, z_rear=-50.5, out_d=52.0, out_pcd=24.0, out_n=6, out_thread='M4', out_depth=4.2, out_ang0=30.0,
              pin_pcd=24.0, pin_d=4.0, pin_n=3, pin_ang0=0.0, pin_proud=0.0,
              st_pcd=82.0, st_n=8, st_thread='M3', st_ang0=22.5, st_depth=30.0, rear_d=70.0, z_step=-34.5),
 'RS00': dict(mass=0.310, rated=5.0, peak=14.0, od=57.0, body_d=57.0, len=52.1, price=125,
              z_stator=-1.0, z_rear=-52.1, out_d=35.0, out_pcd=27.0, out_n=6, out_thread='M3', out_depth=6.0, out_ang0=30.0,
              pin_pcd=24.46, pin_d=3.0, pin_n=3, pin_ang0=0.0, pin_proud=0.0,
              st_pcd=50.0, st_n=6, st_thread='M3', st_ang0=0.0,
              rear_pcd=38.0, rear_n=4, rear_thread='M3', rear_ang0=45.0, rear_depth=4.1, conn_z=-45.8, conn_w=15.5, conn_h=5.2),
 'RS05': dict(mass=0.191, rated=1.6, peak=5.5, od=46.0, body_d=46.0, len=44.0, price=110,
              z_stator=0.0, z_rear=-44.0, out_d=30.0, out_pcd=24.0, out_n=6, out_thread='M4', out_depth=6.25, out_ang0=0.0,
              pin_pcd=19.0, pin_d=4.0, pin_n=3, pin_ang0=30.0, pin_proud=2.7,
              st_pcd=41.5, st_n=8, st_thread='M3', st_ang0=22.5,
              rear_pcd=38.5, rear_n=4, rear_thread='M3', rear_ang0=37.0, rear_depth=9.6, conn_z=-36.5, conn_w=14.0, conn_h=5.2),
}
JOINT_ACT = dict(J1='RS04', J2='RS04', J3='RS04', J4='RS03', J5='RS06', J6='RS05')
STALL = dict(RS04=28.5, RS03=13.0, RS06=8.0, RS00=3.5, RS05=1.1)     # manual stall-continuous ('held', indefinitely); RS05 est rated / 1.41

# ------------------------------------------------------------------ stock (SendCutSend table, research/fab_and_models.md A2)
STOCK = {
 'al_187': dict(t=4.75, r=6.35, die=25.0, min_flange=20.27, rho=2.68, E=70e3, Sy=193.0, name='5052-H32 .187"'),
 'al_250': dict(t=6.35, r=6.35, die=40.0, min_flange=34.82, rho=2.68, E=70e3, Sy=193.0, name='5052-H32 .250"'),
 'al_125': dict(t=3.18, r=3.18, die=16.0, min_flange=12.09, rho=2.68, E=70e3, Sy=193.0, name='5052-H32 .125"'),
 'al_313': dict(t=7.94, r=0.0, die=0.0, min_flange=0.0, rho=2.68, E=70e3, Sy=193.0, name='5052-H32 .313" flat'),
 'al_375': dict(t=9.53, r=0.0, die=0.0, min_flange=0.0, rho=2.68, E=70e3, Sy=193.0, name='5052-H32 .375" flat'),
 'al_500': dict(t=12.7, r=0.0, die=0.0, min_flange=0.0, rho=2.68, E=70e3, Sy=193.0, name='5052-H32 .500" flat'),
 'al_063': dict(t=1.60, r=0.89, die=12.0, min_flange=7.70, rho=2.68, E=70e3, Sy=193.0, name='5052-H32 .063"'),
 'pr_125': dict(t=3.18, r=0.0, die=0.0, min_flange=0.0, rho=1.25, E=2.0e3, Sy=50.0, name='PETG print 3.18 + steel sleeves 1/8"'),
 'pr_187': dict(t=4.75, r=0.0, die=0.0, min_flange=0.0, rho=1.25, E=2.0e3, Sy=50.0, name='PETG print 4.75 + steel sleeves 3/16"'),
 'pr_313': dict(t=7.94, r=0.0, die=0.0, min_flange=0.0, rho=1.25, E=2.0e3, Sy=50.0, name='PETG print 7.94 + steel sleeves 5/16"'),
 'pr_500': dict(t=12.7, r=0.0, die=0.0, min_flange=0.0, rho=1.25, E=2.0e3, Sy=50.0, name='PETG print 12.7 + steel sleeves 1/2"'),
 'pr_cov': dict(t=2.0, r=1.0, die=0.0, min_flange=0.0, rho=1.25, E=2.0e3, Sy=50.0, name='PETG print, 2 mm cover with captive M4 square nuts'),
 'petg':   dict(t=0.0, r=0.0, die=0.0, min_flange=0.0, rho=1.25, E=2.0e3, Sy=50.0, name='PETG print, 100 % infill at the sleeves'),
}
# Part -> stock. SP3 = .313 + .187 laminate (2 laser plates), SP = .313 + .063 laminate: the 50 % hole rule rules out .375 / .500 plates.
# 2026-11-26 (strength table + fab_verify + mfg_costdown): no .313; flat plates up to .500 are legal; output spacers = PETG discs with steel sleeves
# (R14); covers printed (R2); J2 / J3 / J4 get the structural plates the strength table asked for (SD, CD, EP .375, W1 .250).
HMIN = dict(al_063=(0.36, 0.56), al_125=(0.81, 1.12), al_187=(1.07, 1.65), al_250=(1.45, 2.24), al_313=(1.91, 2.29), al_375=(2.16, 3.30), al_500=(3.18, 4.32))   # SCS laser hole: hard minimum, recommended (fab_verify 1.2)
K = dict(SLD='al_250', JB='al_250', T2='al_250', SP1='al_187', TR='al_250', ICL='al_063', ORT='al_125', SD='al_500', CD='al_250', BM='al_187', CB='al_063', RC3D='al_125', SP2='al_125', EP='al_500', SHF='al_250',
         FA='al_125', FAD='al_125', BMS='al_187', BMA='al_125', BMB='al_125', T2E='al_250', JF='al_250', SO='al_375', CF='al_063', SH4='al_063', W1='al_313', W1C='al_250', W1K='al_250', W2='al_250', SP6='al_313', SP3A='al_500', SPA='al_500', SPB='al_125',
         R2='petg', R3='petg')
def T(k): return STOCK[K[k]]['t']
def S(k): return STOCK[K[k]]
RHO_PRINT = 1.25
D_M3, D_M4, D_M5, D_M6, D_M8, D_M10 = 3.2, 4.2, 5.3, 6.4, 8.5, 10.5   # user rule 2026-11-26 (replaces ISO 273 medium)
TAP_DRILL = dict(M3=2.5, M4=3.3, M5=4.2, M6=5.0)            # rev 7.1b: SendCutSend-tapped holes (user: tapped where sound, >= 1.5 D in 5052, no hand tapping)
D_A3, D_A4, D_A5 = 3.3, 4.3, 5.4                   # user 2026-11-26: holes where a plate bolts to an ACTUATOR's own threads (0.1 over the general rule: settles the stack-up)
SCS_POS_TOL = 0.127                                 # SendCutSend hole position tolerance +- .005 in (published)
WASHER_M5 = 1.0
a3, a4, a5, a6 = ACT['RS03'], ACT['RS04'], ACT['RS05'], ACT['RS06']

# ------------------------------------------------------------------ LATERAL layout (w = Y in every link frame, + = outboard). Everything centred on w = 0.
W_OUT4 = -a4['z_rear'] / 2                        # RS04 (J2, J3) output face at +26.35: the motor (52.7 long) is centred on the line
W_REAR4 = W_OUT4 + a4['z_rearface']            # its rear mounting face at -13.15
BI = W_OUT4 + T('SP2')                         # upper-arm wall inner faces +-31.10 (J2 output -> SP2 .187 -> upper-arm outboard wall .125)
BO = BI + STOCK['al_125']['t']                 # rev 7.1h-9: forearm / T2-cheek link-box outer faces +-32.71 (the .125 forearm; was BI + T('BM') while BM was .125)
BO_BM = BI + T('BM')                           # rev 7.1h-9 (BM FEA adjudication): upper-arm BM is .187 again, its walls grow OUTWARD (inner faces BI fixed by SP2): outer faces +-34.28
RING_T = BI + W_REAR4                          # printed stator ring R3 (J3, on the upper arm's inboard wall): 17.95
CHEEK_I = BO - T('T2')                         # T2 cheek inner face -27.93: the cheek's OUTER face is flush with the link box (-34.28)
RING2_T = CHEEK_I + W_REAR4 - T('CD')          # (minus the cheek doubler CD between the cheek and the ring)
_RING2_OLD = CHEEK_I + W_REAR4                    # printed stator ring R2 (J2, on the T2 cheek): 14.78
W_EP = W_OUT4 + T('SP3A')          # elbow plate inner face (+39.04): 4.76 outside the upper arm's outboard wall (= SHF .187)
# EP is .313: a single flat side plate carries the forearm's YAW / roll moments in TORSION (open section, J = b t^3 / 3); .187 twisted 4 deg
# per 100 N side load at the grip. J3 screws: 9 x M5 x 25 through a .063 washer ring WR3 + EP .313 + SP3 (.313 + .187): 2.77 engaged of 3.5.
FA_I = BO - T('FA')                            # forearm inner faces +-31.10 (same OUTER faces as the upper arm)
W_LUG4 = FA_I - T('SH4')                       # J4 RS03 lug (stator) face on the shim SH4 on the forearm's outboard wall. rev 7.1h (assembly check): SH4 .063 (was .125) so the RS03 has the 2.5 mm float its output hub needs to drop into the forearm box
W_OUT_J4 = W_LUG4 - a3['z_stator']             # J4 output face (+28.85)
J4_OFF = W_OUT_J4 + a3['z_rear'] / 2 + 0.0     # RS03 centre: (28.85 - 28.3) = +0.55 (the nearest stock shim to centring it)
# rev 7.1f (solid FEA: the one-sided J5 shelf failed): CLOSED-FRAME WRIST. W1 = flat .313 outboard hub plate (J4 output), W1C = one bent .250
# part round the J5 RS06: shelf + inboard wall + top bridge + flange back onto W1, plus 2 up-flange segments from the shelf's outboard edge.
W1X = True
W_W1 = W_OUT_J4 + T('SPA') + T('SPB')          # W1 hub plate inner face (+44.73): clears the RS06 rim (r 43.5) above the shelf
W1C_IN = 50.5                                   # inboard wall inner face at y = -W1C_IN. rev 7.1h (assembly check): was 44.5, and the RS06 rim (r 43.5, from the shelf top up) sat 1.25 into the shelf -> wall bend (r 6.35); now 43.5 + 6.35 + 0.65: the rim stands on the flat shelf
W1C_X = (40.0, 133.0)                           # frame length along x (the RS06 rim spans 42.5 .. 129.5)
W1C_ZBR = 105.0                                 # top-bridge underside (RS06 rear face at ZS + 48 = 101)
W1C_ZF = 89.0                                   # bridge down-flange bottom (above the RS06 rim top, ZS + 33)
W1C_ZU = 75.0                                   # shelf up-flange top
W1C_SEG_OLD = ((40.0, 64.0), (108.0, 133.0))        # shelf up-flange segments (clear of the RS06 rim at +y, x 66.7 .. 105.3)
# rev 7.1h (assembly check): with the two bent-up segments the RS06 rim (r 43.5, z 54.5..87.5) cannot enter the closed frame along x or y.
# The segments go; the RS06 slides in along x. Two separate .125 CLIP angles W1K then close the frame: horizontal leg UNDER the shelf (outside
# the W2 sweep, r >= 50 from J5), 1 x M4x8 ISO 7380 from below into the SCS-tapped shelf; vertical leg up past the shelf edge (notched) onto
# W1's inner face, 2 x M4x12 through W1 into PEM CLS-M4 in the leg.
W1K = True
W1C_SEG = () if W1K else W1C_SEG_OLD
W1K_X = ((45.0, 63.0), (116.0, 134.0))     # rev 7.1h-3: rear clip from x 45 (its .250 leg bottom at z 40.3 must stay r >= 60 from J4: forearm end disc r 57 + 3)          # clip extents along x (rev 7.1h-2: .250 clips, solid FEA: the .125 clips failed G2U / J5 peak)
W1K_Y0, W1K_ZT = 11.3, 84.0                       # horizontal leg inner edge (y), vertical leg top (z; W1C down-flange from 89)
W1K_SHELF = [(54.0, 25.0), (54.0, 31.5), (125.0, 22.0), (125.0, 29.5)]        # (x, y): clip -> shelf screw (from below)
W1C_BOLTS = [(x, 93.8) for x in (50.0, 70.0, 102.0, 125.0)] + [(x, z) for x in (54.0, 125.0) for z in (64.0, 76.0)]   # rev 7.1h: lower row -> W1K clips (SCS-tapped)   # M4x12 through W1 into the tapped W1C flanges (x, z)
GAP_RUN = 3.0                                  # minimum running gap (R3 S06)

# ------------------------------------------------------------------ side profile (link lengths are PARAMETERS: env ARM_L1 / ARM_L2)
L1 = float(os.environ.get('ARM_L1', 264.0))     # J2 -> J3 (YAM 264)
L2 = float(os.environ.get('ARM_L2', 245.0))     # J3' -> J4 along the forearm (YAM 245)
RISE = 130.0                                   # elbow plate rise: forearm line above the J3 line (sketch ~120; YAM 60). 130 so the folded J4 RS03 (d106)
                                               # + its shim clear the J2 RS04 (d120) by >= 5 at the fold STOP (q3 -181.5): 120 left 0.5 mm (checks.py fold)
HB = 35.0                                      # link box half depth (70 deep)
D45 = 86.0                                     # J4 -> J5 (YAM 74): W1's shelf must stay r >= 60 from J4 (RS03 r 53 + forearm disc r 57 + 3)
ZS = 53.0                                      # J5 RS06 stator face (W1 shelf top) above the tool line (YAM 40.5)
SP6_T = T('SP6')
W2_U = ZS + a6['z_stator'] - SP6_T             # W2 hub flange TOP face above the tool line (44.15)
W2_V = 21.0                                    # J5 axis -> W2's J6 flange back face: W2's top corners stay r <= 35.4 about J5, so they pass
                                               # under W1's hub plate (y >= 38.4) at every q5 (checks.py gaps J5)
L56 = W2_V + T('W2') + a5['len']               # J5 axis -> J6 output face (78.75)
L_WRIST = D45 + L56 + CLAW_GRIP                # J4 -> grip (267.6)
REACH = L1 + L2 + L_WRIST                      # J2 -> grip, straight (776.6)
X_F0 = -30.0                                   # forearm box rear end (F3 x, behind J3')
EP_R = 40.0                                    # elbow plate disc round J3 (SP3 d50, M5 heads + washers at r 23)

# ------------------------------------------------------------------ turret + J1 bracket (frame A: origin J1 axis on the BAR TOP, x fwd, y outboard, z up)
# USER DECISION 2026-11-26: J1 = RS04 (was RS03): door-opening sideways force, J1 tilt / bearing margin. The RS04 mounts ONLY by its rear
# face (10 x M4 on PCD 106, 6 deep), rear cover d94 x 13.2 below it. So the JB is now a LOW plate under the motor: the cover hangs through
# a d97 hole to 3.15 above the bar top; the plate stands on 3 bought 10 mm spacers (M6 down into the top slots) and its front edge is bent
# down over the bar's FRONT face (2 M6 into the front side slot).
J1_COVER = a4['z_rearface'] - a4['z_rear']     # 13.2
STANDOFF = dict(od=24.0, id=8.5, l=9.53, x=(-40.0, 40.0))   # rev 7.1h (carriage FEA: the JB M8 separated in the 3 g crash): 2 laser-cut 5052 .375 spacer BLOCKS, 80 x 24, one per slot row
# across the full bar width (x +-40): the plate rocks about the bar EDGE (lever 60 / 20 to the two rows, was 48 / 8 on d16 spacers). od = block width (y), l = height.
JB_PLATE_Z = STANDOFF['l'] + T('JB')           # JB plate top = RS04 rear (mounting) face above the bar top (16.35; cover 3.15 above the bar)
T1_H = STANDOFF['l']                           # plate underside (name kept: old "top plate underside")
J1_OUT_Z = JB_PLATE_Z - a4['z_rearface']       # J1 output face (55.85)
JB_TOP = JB_PLATE_Z
J1_CLOCK = -3.0                                # RS04 turned -3 deg about J1: rear-face holes at +-18 deg about +x (those two are NOT used: they
                                               # fall on the front bend), stub at 72 deg, connector at 252 deg
# rev 7.1c (user): J1 SUPPORT BEARING ThriftyBot TTB-0329 (6 x 5.5 x .25 X-contact, = Kaydon KA055XP0 class) around the RS04 can. Stationary
# inner ring on a printed tower TW (JB plate -> bearing), clamped by ICL; rotating outer ring in a printed skirt SKT + retainer ORT hanging
# from a 5052 turret ring TR under the T2 base. The RS04 output carries TORQUE ONLY: its 3 pins drive SP1 (slotted holes), 0.2 axial float,
# no output screws; SP1 + TR + T2 base are one turret body. J2 above the bar is unchanged (the cheek gets shorter).
J1B = dict(part='ThriftyBot TTB-0329 6 x 5.5 x .25 X-contact bearing', price=89.99, bore=139.7, od=152.4, w=6.35, mass=0.113, split_r=73.0,
           M0=0.5 * 567.0, Fa0=0.5 * 4360 * 4.4482, M0_KA060=0.5 * 670.0)     # static moment / thrust, catalogue Kaydon KA055XP0 x 0.5 derating (research/j1_bearing/THRIFTY.md)
J1_FLOAT = 0.2                                 # axial float of the turret body over the RS04 output face
TR_R = 84.0                                    # turret ring radius (park width: J1_Y + 84 per side)
SKT_R = (74.0, 84.0)                           # skirt / retainer annulus (overlaps the outer ring face r 74..76.2)
TW_R = (61.0, J1B['bore'] / 2 - 0.1)           # printed tower annulus (RS04 can r 60 inside, bearing bore on the outside)
ICL_R = (61.0, 71.5)
TW_SCREW_R, TW_SCREW_ANG = 67.5, (0.0, 40.0, 140.0, 180.0, 220.0, 320.0)    # 6 x M4x16 from below the JB into slide-in square nuts in the tower; rev 7.1h (assembly check): all |x| >= 50, i.e. reachable from below BESIDE the bar with the JB already bolted on (was 60 deg pitch: 4 sat over the bar)
TW_ICL_R = 66.2                                 # rev 7.1h (nyloc rule): ICL M3 circle (2 mm print round the M3 nyloc pocket and bore in the pilot)
TW_ICL_ANG = (20.0, 80.0, 140.0 + 20.0, 200.0, 260.0, 320.0 + 20.0)          # 6 x M3x10 ICL -> tower pilot (offset from the M4 pockets below)
TW_SHOULDER_R = 72.4                          # tower shoulder under the bearing inner ring (r 69.85 .. 73.0)
SKT_SCREW_R, SKT_SCREW_N = 80.4, 8             # 8 x M4x30 from below the retainer through the skirt + TR, flange nuts on TR (outside the T2 base)
TR_SCREW_R, TR_SCREW_ANG = 40.0, (0.0, 20.0, -20.0, 180.0, 160.0, 200.0)     # 6 x M4x12 CSK from below TR into the SCS-tapped T2 base
SP1_SCREW_ANG = (75.0, 195.0, 315.0)           # 3 x M4x10 CSK from below SP1 into the SCS-tapped TR (r = output pin circle)
Z_SP1 = J1_OUT_Z + J1_FLOAT                    # frame A
Z_TR = Z_SP1 + T('SP1')
Z_T2 = Z_TR + T('TR')                          # T2 base underside (frame A)
J1B_TOP = Z_TR - 3.0 - 3.0 - T('ICL')          # bearing top: TR underside - running 3 - M3 head 3 - ICL
J1B_BOT = J1B_TOP - J1B['w']
SHOULDER_DZ = 162.2                            # J2 above the bar top (unchanged from rev 4 .. 6: no lift change)
J2_H = SHOULDER_DZ - J1_OUT_Z                  # J2 above the J1 output (106.35)
J2_XO = 0.0                                    # J2 straight above J1 (sketch)
# rev 7.1 J1 -> crossbar joint, redesigned (coordinator / user 2026-11-26). 80/20 40-4080-Lite laid flat: TOP face 80 wide with TWO slots
# on centrelines 20 mm either side of the bar centreline (40-series = 20 mm slot module from each edge; lift params_lift: slot opening 8.13,
# lip 4.5 / cavity depth 12.25 UNVERIFIED). J1 now sits ON the bar centreline, so the motor load goes straight down through 4 spacers that
# stand on the two slot centrelines either side of J1. Every screw is an M8 into an 80/20 40-3915 M8 roll-in T-nut (22.0 x 13.7, params_lift
# TNUT_M8) on a slot centreline; the rear row has TWO screws (user decision). No front leg, no front-slot screws: a flat plate.
# rev 7.1b: no J1 stop block, so the pattern is symmetric (2 x 2 on the slot centrelines, |y| 68) and the JB is one part for both arms.
JB_X = (-75.0, 88.0)   # rev 7.1h: front edge 88 for the JF front legs (top leg >= min flange; was 75)                           # rev 7.1c: the J1 bearing tower (r 69.75) and its 6 screws (r 65.4) stand on the plate; bar is x -40..40
JB_Y = (-80.0, 80.0)                           # plate y extent (symmetric, both arms: rev 7.1b, no stop block); outboard edge flush with the requested bar end (J1 + 80)
JB_CORNER_R = 12.0
JS_N = 3                                       # J1 stop block = 3 stacked .250 arcs
JB_TOP_SCREWS = [(BAR_SLOT_X[1], 68.0), (BAR_SLOT_X[1], -68.0), (BAR_SLOT_X[0], 68.0), (BAR_SLOT_X[0], -68.0)]   # (x, y): front row x +20, rear row x -20 (symmetric: rev 7.1b)
JB_TOP_HOLES = JB_TOP_SCREWS
JB_TOP_BOLT = dict(spec='M8x25 ISO 4762', L=25.0, head_d=13.0, head_k=8.0)   # no washer (keeps r >= 60 + 6.5 + 1 beside the RS04): d13 head on .250 5052 at 5 kN = 61 MPa on the 8.5 hole
TNUT = '80/20 40-3915 M8 roll-in T-nut'
JB_CAP_HOLES = [(-66.0, 67.0), (66.0, 67.0)]   # carriage_v2 turret-base cap: 2 x vendor-TAPPED M4 per JB (asked M5 at x -+67: M5 in .250 is 1.27 D and strips below its proof load -> M4 1.59 D; x 66 for the edge distance), outboard side; right arm = the flipped JB
TNUT_L = 22.0                                  # 40-3915 overall length along the slot (params_lift TNUT_M8, Zoro / Steiner line drawing)
H0_CONN_Y = 92.0                               # lift rev 5: connector window on the bar rear face at |y| 92 (lift's printed bracket; arm wiring TBD)
JB_SIDE_SCREWS = []                            # rev 7.1: no front-slot screws (front leg deleted)
REC_BOLT = 'M8x25 ISO 4762 into 80/20 40-3915 M8 roll-in T-nuts (4 per arm, all on top-slot centrelines)'
BAR_END_REQ = 80.0                             # rev 7.1 REQUEST: bar end 80 outboard of J1 (lift today 65): bar 636 long, ends |y| 318 (base 640)
BAR_END_Y = J1_Y + max(getattr(TOP, 'CROSSBAR_END_BEYOND_J1', 65.0), BAR_END_REQ)   # the arm models the REQUESTED bar
# J1 hard stop: T2 carries a FLANGE bent down in front of the motor (inner face r 63 from J1, y T2_FL_Y, down to FL_Z0 above the bar);
# the stop block JS (2 x .313 arcs on the JB plate) fills the dead arc. The stop force is IN the flange's plane.
T2_FL_X = a4['od'] / 2 + GAP_RUN + 0.5               # 63
T2_FL_Y = (-18.0, 18.0)                       # symmetric: the SAME T2 serves both arms (mfg R3)
T2_FL_Z0 = 27.0                                # rev 7.1: flange bottom above the bar top (JS top 35.4: 8.4 overlap; ISO 4762 M8 heads on the JB end at 24.35)
JS_R = (61.5, 71.5)
def _js_ang():
    a_lo = math.degrees(math.atan2(T2_FL_Y[0], T2_FL_X)); a_hi = math.degrees(math.atan2(T2_FL_Y[1], T2_FL_X + T('T2')))
    return ((STOPS_J1[1] + a_hi) % 360, (STOPS_J1[0] + a_lo) % 360)
STOPS_J1 = (-92.5, 175.0)                     # rev 7.1b (user): NO J1 hard stop (stop block JS and the T2 stop flange deleted): FIRMWARE limits only
JS_ANG = _js_ang()                             # block between the flange's + edge at q1 175 and its - edge at q1 -92.5 (~ 200.4 .. 254.1 deg)
CHEEK_RAY, CHEEK_CLIP = 60.0, 62.0             # T2 cheek neck: edges along rays at -CHEEK_RAY / -(180 - CHEEK_RAY) deg from J2, clipped at +-CHEEK_CLIP at the base
RD3_L = 0.0                                    # inside stator doubler at J3 (K['RD3']): tongue length back from J3 (0 = none)
SD_L, SD_H = 170.0, 35.0                       # shoulder doubler SD (.313 flat, OUTSIDE the upper arm's outboard wall at J2): length from J2, half depth
SH4_Z = (-27.0, 19.0)      # tongue depth about the forearm line (between the web bend and the cover flange)
SH4_TONGUE = 0.0                             # J4 stator shim SH4 runs this far back along the forearm wall (inside the box) as a doubler

# ------------------------------------------------------------------ actuator screws: ONE entry per joint interface (model audit, Appendix D).
# Thread depths disagree between the vendor STEP and the manual, so each interface carries BOTH depths; the length is chosen so the screw
# cannot bottom at the SHALLOWER one (>= 0.45 = the ISO 4762 length tolerance), and `alt` is the longer screw to switch to IF the gauge on
# receipt shows the deeper value. GAUGE ON RECEIPT IS BLOCKING for the three RS04 outputs (3.5 vs 6.5: 0.55-0.6 D engagement today).
# key: (spec, length, washer, thread, depth STEP, depth manual, alt spec if the deeper depth is real)
PIN_HOLE = 6.2                                  # rev 7.1b: RS04 output pins d6 (3 per output, 3 proud) in the 5052 discs: they carry the output torque
OUT_PRELOAD = {'J2 output': 5500.0, 'J3 output': 5500.0}      # (J1 output: no screws from rev 7.1c, pins only)   # rev 7.1b: RS04 M5 output preload [N], <= thread strip / 1.5 at the engagement (calc 5); torque K 0.2: 4.5 kN = 4.5 N.m
TRUST_MANUAL = ('J2 output', 'J3 output')       # user: design the RS04 M5 lengths to the manual's 6.5 mm
SCREWS = {
 'J2 output':             ('M5x28', 28.0, 0.0, 'M5', 3.5, 6.5, None),     # rev 7.1h-9: SD .500 + BM .187 + SP2 .187 (5.8 engaged)
 'J3 output':             ('M5x30', 30.0, 0.0, 'M5', 3.5, 6.5, None),     # rev 7.1h-9: EP .500 + SP3A .500 (4.6 engaged; SP3A .500 keeps EP >= 3 off the .187 BM outer face)
 'J4 output':             ('M4x30 + ISO 7092 washer', 30.0, 1.0, 'M4', 9.0, 6.0, None),     # rev 7.1g: W1 .313 + SPA .500 + SPB .125 (5.2 engaged)
 'J5 output':             ('M4x18', 18.0, 0.0, 'M4', 4.7, 6.0, None),        # rev 7.1b: W2 .250 + SP6 .313 (3.71 engaged; x16 too short, x20 bottoms at the STEP 4.7)
 'J6 rear (RS05)':        ('M3x10', 10.0, 0.0, 'M3', 11.5, 10.0, None),     # tier b: x12 -> x10 (W2 .250: 3.65 engaged)
 'J1 stator (rear face)': ('M4x12 + ISO 7092 washer (8 of 10)', 12.0, 1.0, 'M4', 7.0, 6.0, None),
 'J2 stator (rear face)': ('M4x25 + sleeve', 25.0, 0.0, 'M4', 7.0, 6.0, None),
 'J3 stator (rear face)': ('M4x25 + sleeve', 25.0, 0.0, 'M4', 7.0, 6.0, None),
 'J4 stator (lugs)':      ('M4x10 ISO 7380', 10.0, 0.0, 'M4', 12.0, 8.0, None),
 'J5 stator':             ('M3x10 ISO 10642 (6 of 8)', 10.0, 0.0, 'M3', 9.25, 8.5, None),
}

# ------------------------------------------------------------------ ranges and hard stops
RANGE = dict(J1=(-90, 170), J2=(-15, 185),   # rev 7.1c: J2 lower -25 -> -15 (cover note: the J1 bearing skirt left a 10-14 mm finger gap under the upper-arm web at -26; now >= 25)
             J3=(-180, 5), J4=(-100, 90), J5=(-90, 90), J6=(-120, 120))
MIRROR_RIGHT = True     # rev 7.1d (user request, coordinator 2026-11-27): right arm = mirror image of the left (spring inboard on both; side plates outboard on both)
# rev 7.1e (200 N arm-up knock): SECOND J2 SUPPORT = an outboard EAR bent up from the T2 base (same part, 3rd bend). A shoulder screw
# ISO 7379 d10 x 12 (M8) in the tapped SD centre runs in an igus flange bushing (GFM-1012-06) in the ear. Cheek + ear form a yoke, so the
# out-of-plane moments on the cheek become in-plane forces in both (couple over EAR_D).
YOKE = True
SD_OUT = BO_BM + T('SD')                          # SD outer face (y)
EAR_Y = SD_OUT + 12.0 - T('T2')                # ear inner face: shoulder length 12 = (ear outer face - SD outer face)
EAR_ROOT, EAR_RD, EAR_HOLE = 44.0, 20.0, 12.0  # ear root half width (44: solid FEA 7.1e had 165 MPa at the 32 root bend, x 1.37 width -> margin about 1.6), disc radius round J2, bushing hole
EAR_D = (EAR_Y + T('T2') / 2) - (-(CHEEK_I + T('T2') / 2))     # yoke span between the cheek and ear mid-planes
# rev 7.1h (assembly check): the integral ear covered the 9 J2-output M5 heads (0.65 mm above them, no key access) and blocked the upper arm
# going on along the J2 axis. The ear is now a SEPARATE flat .250 plate T2E (same plane, same outline) bolted to a short STUB bent up from
# the T2 base just outside it: 6 x M4x12 ISO 4762 from outside through the stub into the SCS-tapped T2E. It goes on after the upper arm.
EAR_SPLIT = True
# rev 7.1h (coordinator: carriage FEA): FRONT LEGS JF, 2 x .250 angles under the JB front edge down the bar's front face, one M8 each into a 40-3915 T-nut
# in the front slot (bar face x +40, slot z -20): 6 x M8 per bracket. Legs at y +-(JF_Y) between the tower screws (0 and +-40 deg).
JF_Y = (8.0, 34.0)                              # each leg spans |y| 8 .. 34 (J1-relative); screws at |y| 21
JF_SCREW_Y = 21.0; JF_TOP_X = 76.0              # front-face M8 at (40, +-21, -20); JB <- JF top-leg M8 + nyloc at (76, +-21)
RC3_SPLIT = 1.0                                  # rev 7.1h: RC3 printed as two half rings with a 1.0 gap at z 0 (assembly: dropped round the J3 motor front)
EAR_STUB_TOP = (Z_T2 - J1_OUT_Z) + 50.0          # stub top (F1 z): 50 outside from the base underside (>= min flange 34.8)
EAR_SCREWS = [(x, z) for x in (-34.0, 0.0, 34.0) for z in (EAR_STUB_TOP - 25.0, EAR_STUB_TOP - 9.0)]   # (x, z in F1)
EAR_COVER_TAPS = [(0.0, 82.0), (-25.0, 70.0)]   # SCS-tapped M4 on the ear plate for the arm_v2 turret cover TS (front, rear)
FW_LIMIT = dict(J1=80.0, J4=45.0, J5=24.0, J6=3.5)               # rev 7.1b REQUIRED firmware limit_torque (N.m): J1 (T2 cheek / EP / JB yaw, strength review), J5 (W1 ligament); others = actuator peak
STOPS = dict(J1=STOPS_J1, J2=(-16.0, 186.0), J3=(-181.5, 6.5), J4=(-102.0, 92.0))   # printed pads, first contact (checks.py verifies)
PAD_BAND = dict(J2=(68.0, 84.0), J3=(42.0, 54.0), J4=(40.0, 54.0))   # rev 7.1h: J3 band from r 42 (at r 40 = EP_R the whole circle counted as EP and P3F self-intersected: invalid solid)   # radial band of each stop pad about its joint

# ------------------------------------------------------------------ misc
SPRING = os.environ.get('ARM_SPRING', '1') == '1'   # rev 7.1 (user 2026-11-26): J2 balancer = one extension spring on two screw posts, cheek side (balancer.py)
from balancer import BAL
J2_CLOCK = 49.0                                # J2 RS04 turned about its axis: rear-face screws at 100 / 136 deg leave room for the spring post at 118 deg; cable stub at -26 deg
CABLE_MASS_PER_M = 0.12
HARN_KG = 0.20                                 # harness on the arm (2 x 18 AWG + CAN + USB, ~1.6 m) [assumed]
