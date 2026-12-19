"""Lift + carriage + crossbar module: parameters.

Frame: +X forward, +Y left, +Z up, origin on the floor at base centre, mm.
TOP-LEVEL parameters are in section 1. Everything else is a vendor dimension (with its source) or DERIVED.
Any dimension that is not taken from a vendor STEP or an official drawing is tagged  # UNVERIFIED  and
listed in OPEN_ISSUES.md.
"""
import importlib.util
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
VENDOR = os.path.normpath(os.path.join(HERE, '..', '..', 'vendor_models'))
CQW_ROOT = '/Users/yl526/Documents/ChatGPT/cad/products/cadquery-workshop'


def _base(names, default):
    """Read an interface constant from the base agent's cad/params.py if it exists (read only)."""
    p = os.path.join(HERE, '..', 'params.py')
    if os.path.exists(p):
        try:
            spec = importlib.util.spec_from_file_location('mm_base_params', p)
            m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
            for n in names:
                if hasattr(m, n):
                    return getattr(m, n), f'cad/params.py:{n}'
        except Exception as ex:                                   # never let the base file break the lift build
            return default, f'default (cad/params.py failed: {type(ex).__name__})'
    return default, 'default (cad/params.py absent or name missing)'


# ------------------------------------------------------------------ 1. TOP-LEVEL / INTERFACE
PLATE_TOP_Z, PLATE_TOP_Z_SRC = _base(('PLATE_TOP_Z', 'BASE_PLATE_TOP_Z'), 55.0)
PLATE_T, _ = _base(('PLATE_T',), 12.7)
COLUMN_X, _ = _base(('COLUMN_X',), 0.0)             # x of the lift plane (centre of both uprights): layout G = 0
BASE_UPRIGHT_Y, UPRIGHT_SRC = _base(('UPRIGHT_Y',), 80.0)
UPRIGHT_Y = BASE_UPRIGHT_Y    # rev 5 NARROW column (user): +-80, rails 160 apart (rev 4d: +-157)
                             # uprights at (COLUMN_X, +-UPRIGHT_Y): rail-to-rail spacing = 2 x UPRIGHT_Y
FOOTPRINT_D, _ = _base(('FOOTPRINT_D',), 640.0)
MOTOR_MIN_Z = 30.0           # user: motor may hang through the base plate down to 30 mm above the floor
SHOULDER_Z_MIN, _ = _base(('SHOULDER_Z_MIN',), 550.7)   # J2 axis at the bottom of travel (arm rev 4: 550.7 -> 1550.7, overhead reach 2345 >= 2286)
SHOULDER_ABOVE_BAR = 162.2   # arm rev 4: J2 straight above J1, 162.2 above the bar top (was 164.2, 45 ahead); bar window unchanged 388.5..1388.5
LIFT_L = 1000.0              # ONE top-level length: ball screw overall length = rail length. Rev 5 (option G, user: ~7 ft overhead is enough): 1200 -> 1000,
                             # the standard Amazon length of both the SFU1610 kit and the HGR15 rail pair (PARTS.md cites the listings); stroke 800, J2 550.7 -> 1350.7
SCREW_L = LIFT_L
RAIL_L = LIFT_L
STROKE = LIFT_L - 200.0      # 1000 at 1200 mm, 800 at 1000 mm
J1_Y_TOP, _ = _base(('J1_Y',), 220.0)                    # J1 axes at +-J1_Y (cad/params.py; arm rev 4 moves them outboard of the bar ends)
J1_INSET, _ = _base(('CROSSBAR_END_BEYOND_J1',), 84.0)   # bar end beyond J1: +84 (rev 3.1 stool needs 84 mm), negative when the arm overhangs the bar end (rev 4)
CROSSBAR_L = 2 * (J1_Y_TOP + J1_INSET)                    # = 608 today
STOOL_BOLTS = (20.0, 52.0)   # OBSOLETE (rev 3 stool pattern, not read by any script): receiver bolts are RECEIVER_BOLTS below
BAR_TOP_FREE_Y = 88.0        # bar top face kept free of lift parts from |y| 88 to the bar end (arm rev 6: JB feet |y| 88..154 and 252..296)
ARM_KEEP_R, ARM_KEEP_DZ = 125.0, 72.0         # arm rev 5 keep-clear: r 125 about each J1 from bar top + 72 up (rev 4: 95)
ARM_PARK = None   # rev 5: the rev 6 forward park (claw at CROSSBAR_X + 75..199 = x 374..498) is past the 399 front edge; the arm agent re-designs the park
                  # (inward / above the bar). Free volumes the lift leaves are listed in ARM_INTERFACE.md. Was dict(x=(75.0, 199.0), y=(155.0, 264.0), dz=(-145.0, -7.0))
ARM_FOLD = dict(y_out=177.0, dz0=70.0, r=330.0, j1_max_deg=170.0)   # rev 5: fold back to J1 170 deg only  # fold-back: outside |y| 177, from bar top + 70 up, behind the bar, within r 330 of J1
ARM_STOWED = dict(x=(-33.0, 293.0), y=(88.0, 314.4), z=(248.0, 918.0))   # stowed envelope, lift at the bottom (arm rev 6 L8, robot frame)
END_CAPS = False             # R3 (user, 2026-11-26): printed crossbar end caps DELETED (not needed; the arm connector is on the bar rear face). Bar ends stay plain cut, no end taps.
END_CAP_T = 12.0             # (only if END_CAPS) printed end cap on each bar end (arm rev 6: <= 12, PLAIN: the arm connector moved to the bar rear face, BAR_CONN)
END_CAP_UNDERHEAD_CB = 8.5    # counterbore for the M8 SHCS heads (3.5 mm of print under the head)
END_CAP_CONN = (16.2, 7.8)     # (tall, wide) window for the Amass XT30PW(2+2)-M on its carrier PCB (arm rev 4: body 15.5 x 7.1 +-0.3, Amass 2026V0E), on the bar axis
END_CAP_USB = dict(d=12.0, dx=22.0)   # 2nd window for the camera USB lead, d12 at CROSSBAR_X + dx (connector TBD by the arm agent); replaces the 2nd cap screw
CROSSBAR_FWD, _ = _base(('CROSSBAR_FWD',), 161.25)   # rev 5 (reach study option G): crossbar carried this much further forward on the side-flange gussets
J1_BEHIND_BAR, _ = _base(('J1_BEHIND_BAR',), 20.0)   # arm rev 7: J1 over the bar's rear top slot, 20 behind the bar centreline
BAR_FWD = 45.0 + CROSSBAR_FWD  # crossbar rear face ahead of the carriage plate front (rev 4d 45; rev 5 186.25)
Z_MIN = SHOULDER_Z_MIN - SHOULDER_ABOVE_BAR     # CROSSBAR TOP height at the bottom of travel (all carriage dz are measured from the bar top)
Z_MAX = Z_MIN + STROKE

# ------------------------------------------------------------------ 2. MATERIALS / SENDCUTSEND (research/fab_and_models.md A2, A3)
RHO_AL, RHO_ST, RHO_PLA = 2.68e-6, 7.85e-6, 1.24e-6       # kg/mm3 (5052 2.68)
E_AL, E_ST = 70000.0, 206000.0                              # MPa
YIELD_5052 = 193.0                                          # MPa, 5052-H32
SHEET = {            # thickness: (eff. inside radius, K, die width, min flange)   5052-H32
    4.75: dict(ri=6.35, k=0.43, die=25.0, min_flange=20.27),
    6.35: dict(ri=6.35, k=0.42, die=40.0, min_flange=34.82),
    1.60: dict(ri=0.89, k=0.42, die=12.0, min_flange=7.70),
}
SHEET_ST = {         # MILD STEEL (SCS HRP&O A36), research/fab_and_models.md A2 per-thickness table (sendcutsend.com/guidelines/bending): .250 is the thickest SCS bends
    6.35: dict(ri=3.81, k=0.36, die=40.0, min_flange=34.57),
    4.75: dict(ri=3.18, k=0.36, die=25.0, min_flange=19.84),   # rev 5.3b: SCS A36 .187 HRPO (research A2 table) for the foot inner angle
}
YIELD_A36 = 250.0                                           # MPa, A36 minimum (SCS .250 HRP&O A36/A1018)
T_BRKT = 4.75        # foot brackets, motor bracket, carriage plate (.187" 5052)
T_SUP = 9.53         # BK12 support plate (.375" 5052, flat, M6 tapped 1.4 D; also gives the motor 4 mm to the column)
TAP_RULE = 'tap when thread engagement >= 0.8 D in 5052 and the hole is >= die/2 from every bend'
CLR = {3: 3.4, 4: 4.5, 5: 5.5, 6: 6.6, 8: 9.0, 10: 11.0}  # rev 5.2q (coordinator 2026-11-29, Onshape seating finding): ISO 273 MEDIUM again + deburr / edge-break on every clearance hole (SCS deburring). ISO 4762 under-head fillet da max (M5 5.7, M8 9.2) did not seat on the 2026-11-26 fine holes (3.2 / 4.2 / 5.3 / 6.4 / 8.5 / 10.5, user rule): that rule is superseded, user to confirm
PRETAP = {3: 2.60, 4: 3.41, 5: 4.32, 6: 5.16, 8: 6.96, 10: 8.74}    # SCS pre-tap sizes (sendcutsend.com/services/tapping, read 2026-11-29). rev 5.2r (user tapped-hole rule, DESIGN_NOTES 14:20): M8 6.80 -> 6.96 (6.8 was the ISO drill)
TAP_ISO = {3: 2.5, 4: 3.3, 5: 4.2, 6: 5.0, 8: 6.8, 10: 8.5}        # rev 5.2r: ISO coarse tap drill, for holes WE (or a non-SCS vendor) tap; vendor parts are modelled as the vendor models them
try:                                                                # rev 5.2r: shared table cad/common/holes.py (base agent) wins when it exists
    import importlib.util as _ilu, os as _os
    _hp = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'common', 'holes.py')
    if _os.path.exists(_hp):
        _sp = _ilu.spec_from_file_location('common_holes', _hp); _H = _ilu.module_from_spec(_sp); _sp.loader.exec_module(_H)
        for _src, _dst in (('SCS_PRETAP', PRETAP), ('TAP_DRILL', PRETAP), ('ISO_TAP_DRILL', TAP_ISO)):
            for _k, _v in dict(getattr(_H, _src, {})).items():
                _m = int(str(_k).lstrip('Mm')) if str(_k).lstrip('Mm').isdigit() else None
                if _m is not None: _dst[_m] = float(_v)
except Exception as _e:                                             # never let the shared table break the lift build
    print('WARN cad/common/holes.py not used:', _e)

# ------------------------------------------------------------------ 3. VENDOR DIMENSIONS
# --- T-slot extrusion, 40 series, slot 8 (generic "4040 / 4080" bought by the metre; no vendor chosen yet)
P40 = 40.0
SLOT_OPEN = 8.13       # rev 5.2t: 80/20 catalog p.157, 40-4040-Lite profile drawing (40 series slot, same on 40-4080-Lite): "8.13 TYP" slot opening
SLOT_LIP = 4.5         # rev 5.2t VERIFIED vs that drawing (vector outline digitised, scale checked on 40.00 / d6.81 / 20.57 / 12.32): lip-nose underside 4.51 below the NOMINAL face plane
                       #   (the face dips ~0.3-0.45 toward the opening, so the catalog's "4.06 TYP" lip thickness is measured from the local face); a relief raises the underside to 3.55 for |x| 6.9..9.6 (not modelled: conservative)
SLOT_CAV_W = 20.57     # rev 5.2t: catalog "20.57 TYP" cavity width (was 20.0 UNVERIFIED)
SLOT_DEPTH = 12.32     # rev 5.2t: catalog "12.32 TYP" face to cavity floor (was 12.25 UNVERIFIED); core 15.36 = 40 - 2 x 12.32 checks
SLOT_TAPER_C = 17.64   # rev 5.2t: 45 deg cavity taper, depth = SLOT_TAPER_C - |x| (digitised, all 4 slots; was 17.75 implied); floor corner ~R3.5 -> inscribed chord (6.64, 11.0) .. (3.6, 12.32)
SLOT_FLOOR_CHORD = ((SLOT_TAPER_C - 11.0, 11.0), (3.6, SLOT_DEPTH))
SLOT_SRC = '80/20 Inc. catalog p.157 "40-4040-Lite Profile" (8020.net literature; copy at airinc.net/wp-content/uploads/2021/09/40-4040-LITE-Profile.pdf, rev 2019-10-16)'
EXT_CORE_D = 6.81      # 80/20 40-4080-Lite core bore (reseller figure, model audit row 33); not used for any thread in the lift
KGM_4080, KGM_4040, KGM_8080 = 3.38, 1.70, 5.9   # 4080: 80/20 40-4080-Lite 3.38 kg/m (8020.net/40-4080-lite.html, research/fab_verify/FAB_VERIFY.md); others UNVERIFIED
I_4080_WEAK, I_4080_STRONG = 1.88e5, 7.19e5   # mm4: 80/20 40-4080-Lite Iy 18.8 / Ix 71.9 cm4 (FAB_VERIFY.md V3)
I_4040 = 1.0e5                            # UNVERIFIED mm4
J_4040 = 5.0e4                            # UNVERIFIED mm4 torsion constant (item/Bosch 40x40 slot-8 class: 4.5e4..6e4)
I_8080 = 1.30e6                           # UNVERIFIED mm4 (80x80 slot-8, 4 cores: 1.0e6 light .. 1.4e6 standard)
J_8080 = 1.0e6                            # UNVERIFIED mm4 torsion constant (closed 80x80 section, 0.8e6..1.3e6)
J_4080 = 1.5e5                            # UNVERIFIED mm4
COL_DX, COL_DY = 80.0, 80.0               # COLUMN SECTION (x size, y size). 8080 chosen for stiffness (CALCS.md S); 4080 = (40, 80)
COL_I_PITCH, COL_I_ROLL, COL_J, COL_KGM = I_8080, I_8080, J_8080, KGM_8080
TNUT_M8 = dict(l=22.0, w=13.7, t=5.9)     # rev 5.2q: THE PROJECT STANDARD slot-8 nut (DESIGN_NOTES 2026-11-29 T-nut rule; generics: 80/20 13035 self-aligning SS, uxcell 4040 slot-8 M8 spring-ball roll-in). 80/20 40-3915 M8 roll-in T-nut w/ ball spring: 22.0 x 13.7 x 7.0 overall (Steiner Electric / Zoro line drawing A/C/F); t = thread body 5.9 (drawing dim B, meaning UNVERIFIED)
TNUT = dict(l=22.0, w=13.7, t=5.9)        # rev 5.2q (T-nut rule): the ONE secondary nut = 80/20 40-3913 M5 roll-in w/ ball spring, same 22.0 x 13.7 x 7.0 body as 40-3915 (Zoro listing); used ONLY under the HGR20 rails (M5 forced by the rail counterbores). Was an Amazon M6 / M4 / M5 mix

# --- HIWIN HGR15 rail + HGH15CA block: measured from the DamenCNC STEPs (cad/tools/measure_vendor.py) and catalog G99TE25
# rev 5.2 (user): ANWOK one-box kit B09DY2RWQ1 = 2 x HGR20-1000 + 4 x HGH20CA + SFU1605-1000 + BK12/BF12 + DSG16H (+ coupler). HIWIN STEPs (damencnc) and
#   HIWIN catalogue G99TE25 p. HG (vendor_models/hiwin_hg_catalog): HGH20CA H 30, W 44, B 32, C 36, L1 50.5, L 77.5, M5 x 6; HGR20 20 x 17.5, holes 6 / 9.5 x 8.5, P 60, E 20.
RAIL_STEP = os.path.join(VENDOR, 'hgr20', 'HIWIN_HGR20R_L1000_STEP214_damencnc.stp')
BLOCK_STEP = os.path.join(VENDOR, 'hgh20ca', 'HIWIN_HGH-20-CA-Z0-H_STEP214_damencnc.stp')
RAIL_W, RAIL_H = 20.0, 17.5
RAIL_PITCH, RAIL_END = 60.0, 20.0
RAIL_HOLE_D, RAIL_CBORE_D, RAIL_CBORE_H = 6.0, 9.5, 8.5
RAIL_SCREW_EVERY = 2         # use every second rail hole (CALCS 2.1): halves the T-nut count
BLOCK_H = 30.0               # rail base -> block top (HGH20CA)
BLOCK_W = 44.0
BLOCK_HOLE_DY, BLOCK_HOLE_DZ = 32.0, 36.0     # 4x M5 x 6 deep (catalogue B 32 / C 36; STEP: +-16, 19.75 / 55.75)
BLOCK_TAP_DEPTH = 6.0
BLOCK_CY = 37.75             # STEP: block centre along the rail in the vendor frame
BLOCK_HALF = 39.95           # STEP: seal face at 77.70 -> 39.95 from the centre (catalogue L 77.5)
BLOCK_NIPPLE = 10.5          # STEP: grease nipple beyond the body at the vendor -Y end (-12.71)
BLOCK_STEEL_HALF = 25.25     # catalogue L1 = 50.5
HG = dict(C=27100.0, C0=36680.0, MR=270.0, MP=280.0, MY=280.0, m_block=0.30, kgm_rail=2.21)   # HGH20CA, N and N.m (catalogue G99TE25, HG table)
# rev 5.2n: quick-swap prepared for the pending user call "HGH20CA vs HGH20HA" (CALCS 3.1b). Default stays CA. Setting 'HA' changes the block catalogue data,
#   the carriage-plate hole spacing C 36 -> 50, the block length and BLOCK_UP / BLOCK_DZ (below) so the blocks keep the same overall envelope on the
#   1000 rail (rail-end margin unchanged). HA STEP: NOT downloaded yet (needs the user's OK): vendor_models/hgh20ha/; BLOCK_CY / BLOCK_NIPPLE are
#   catalogue-derived until it is measured.
RAIL_BLOCK = 'CA'
if RAIL_BLOCK == 'HA':      # HIWIN G99TE25 HG table: HGH20HA C 50, L1 65.2, L 92.2, K1 12.6; C 32.7 kN, C0 47.96 kN, MR 0.35, MP / MY 0.48 kN.m, 0.39 kg
    BLOCK_STEP = os.path.join(VENDOR, 'hgh20ha', 'HIWIN_HGH-20-HA-Z0-H_STEP214_damencnc.stp')
    BLOCK_HOLE_DZ = 50.0
    BLOCK_CY = 37.75 + 7.35          # UNVERIFIED until the STEP is measured (assumes the same vendor-frame convention, body 14.7 longer)
    BLOCK_HALF = 39.95 + 7.35
    BLOCK_STEEL_HALF = 32.6
    HG = dict(C=32700.0, C0=47960.0, MR=350.0, MP=480.0, MY=480.0, m_block=0.39, kgm_rail=2.21)
HG20_PRICE_NOTE = 'coordinator: generic HGR20 2-rail kits ~$58-64 at 1000 mm, ~$75-110 at 1200 mm; HGR15 kits are a few $ less (UNVERIFIED)'

# --- BK12 / BF12: DamenCNC STEPs (measured) + TBI L011175 / L011178
BK_STEP = os.path.join(VENDOR, 'bk12_bf12', 'BK12_STEP214_damencnc.stp')
BF_STEP = os.path.join(VENDOR, 'bk12_bf12', 'BF12_STEP214_damencnc.stp')
BK_W, BK_H, BK_CH = 60.0, 43.0, 25.0         # width, height, centre height
BK_L = 25.0                                  # body -12.5..12.5
BK_THREAD_FACE = 13.0                        # STEP: cover on the screw-thread side at -13 (vendor Z)
BK_COLLAR_FACE = 13.0                        # STEP: inner collar the screw shoulder seats on ends at -13.0, the same plane as the cover (model audit row 21; was 12.5)
BK_LOCKNUT = 22.0                            # STEP: locknut end at +22 (drive side)
BK_BASE_HOLES = [(sx * 23.0, sz * 6.5) for sx in (-1, 1) for sz in (-1, 1)]   # 4x d6.6, cbore 11 x 1.5 at 32.5 above base
BF_L = 20.0
BF_BASE_HOLES = [(-23.0, 0.0), (23.0, 0.0)]
BK_BOLT_THRU = 31.0                          # material under the head (32.5 shoulder - 1.5 cbore)

# --- SFU1610 screw + nut (TBI SFNU01610-3 / Sorotec sheet), ends as sold by Sorotec for SFU16xx
SCREW_D = 16.0
SCREW_ROOT_D = 12.9          # UNVERIFIED (16 - 3.175 ball, approx; used for critical speed / buckling only)
LEAD = 5.0                   # rev 5.2: SFU1605 (kit B09DY2RWQ1); was SFU1610
FIX_JOURNAL_D, FIX_JOURNAL_L = 12.0, 39.0    # Sorotec DK2 / LK2 (TBI: E = 36)  -- UNVERIFIED for the Amazon kit
STUB_D, STUB_L = 10.0, 15.0                  # Sorotec DK1 / LK1
FLOAT_D, FLOAT_L = 10.0, 11.0                # Sorotec DF1 / LF1
FLOAT_BEARING_CENTRE = 4.0                   # 6000 bearing (8 wide) against the shoulder
NUT_BODY_D, NUT_FLANGE_D, NUT_FLANGE_T, NUT_L = 28.0, 48.0, 10.0, 50.0   # rev 5.2: SFU1605 nut LN 50 (Sorotec SFU table; SFU1610 was 57)
NUT_BC, NUT_FLATS, NUT_HOLE_D, NUT_HOLES = 38.0, 40.0, 5.5, 6
NUT_MASS = 0.22
# --- nut housing "16H" (Sorotec sheet; an Amazon DSG16H must be checked against it)
HSG_W, HSG_H, HSG_CH, HSG_L = 52.0, 40.0, 20.0, 40.0     # UNVERIFIED for the DSG16H as bought
HSG_BASE_B, HSG_BASE_L2 = 40.0, 24.0                    # 4x M5 x 12 deep  (b across, l2 along the screw)  UNVERIFIED
HSG_TAP_DEPTH = 12.0
HSG_CHAMFER = 12.0

# --- stepper 24HS34-5004D-E1000-B280 (official dimension SVG, vendor_models/stepperonline_24hs34_e1000_b280)
# rev 5.2 (user): StepperOnline DSY-RS400L2B2-M17S 48 V 400 W AC-servo-type motor with 24 V brake + its drive: 60 flange, 4 x d5.5 on PCD 70, pilot d50 h7,
#   shaft d14 x 30 keyed (5 mm key), body 125 incl. brake (coordinator from the StepperOnline drawing; the drawing URL returned 'access denied' to us:
#   flange thickness, pilot height and connector positions UNVERIFIED). 1.27 N.m rated / 3.81 peak, 3000 rpm, brake 1.52 N.m.
MOT_SQ = 60.0
MOT_HOLE_SQ, MOT_HOLE_D = 70.0 / 2 ** 0.5, 5.5     # 4 holes on PCD 70 at 45 deg = 49.5 square
MOT_PILOT_D, MOT_PILOT_H = 50.0, 3.0
MOT_SHAFT_D, MOT_SHAFT_L = 14.0, 30.0
MOT_BODY_L, MOT_MID_L, MOT_REAR_L, MOT_REAR_D = 125.0, 0.0, 0.0, 50.0
MOT_FLANGE_T = 7.0           # UNVERIFIED
MOT_CONN = (21.0, 9.0, 30.0) # connector block (width, protrusion, length); length UNVERIFIED
MOT_MASS = 1.7               # UNVERIFIED (60 mm 400 W servo with brake)
MOT_HOLD, MOT_BRAKE = 1.27, 1.52   # N.m: rev 5.2 = RATED continuous torque (peak 3.81) and brake; calcs use torque at speed, not holding
MOT_PEAK, MOT_RPM_RATED = 3.81, 3000.0
MOT_TQ_LIMIT = 0.75   # rev 5.2i: DSY driver TORQUE LIMIT, fraction of RATED torque (0.95 N.m, 25 % of peak): stall thrust 4309 -> ~1080 N = ~2 x the worst need
                      #   (carriage + 2 arms at 6 kg near the body + 3 m/s2 controlled stop, CALCS 3.2). Set in the driver (electrical, DSY config).
# --- flexible coupler from the SFU1610 kit
CPL_D, CPL_L = 30.0, 35.0    # rev 5.2: jaw coupler 10 x 14 (keyed 14 side), D30 L35 class (UNVERIFIED part: the kit's coupler is 6.35/8 x 10). Was D25 L30 10 x 10:    # 10 x 10 mm jaw coupler D25 L30, BOUGHT SEPARATELY (StepperOnline MH2530-10-10 class: 6 N.m rated; Amazon B08XVSW91G). The SFU1610 kit's coupler is 6.35 x 10 and does not fit the d10 motor shaft (model audit row 29)
CPL_TOP_CLEAR = 0.5          # rev 5.2q: coupler top end below the screw stub / journal shoulder (was -0.5 = overlap)
SHAFT_GAP = 4.0              # gap between motor shaft tip and screw stub inside the coupler

# --- drag chain (R3 S09 + user 2026-11-26: "use an Amazon chain, mount it the way its end connectors are made"):
#     **uxcell R55 25 x 25 open type with end connectors, 1 m** (Amazon ASIN B07MCJCTWQ, $29.79): inner 25 x 25, outer 36 x 40 (H x W), 698 g/m, R55.
#     Same T2525 size code as the ATO-CDC-T2525 datasheet (ato.com cable-drag-chain-25-x-60mm, drawing saved in vendor_models/drag_chain_t2525):
#     outer 36 x 40, pitch 46.4 (22 links/m), R55 -> H 146, D 120, K 276 (length = S/2 + K); END CONNECTOR (fig. 1, 25.25.Q.12PZ): 2 round holes
#     d6.3 THROUGH THE FLAT MOUNTING FACE that lies on the machine surface, i.e. the run's OUTER face (fixed end: under the fixed run; mobile terminal: on
#     the outside of the moving run), A = 14 apart across the width, B = 11.5 from the terminal's end edge. No STEP: links + terminals modelled from these
#     numbers; terminal length (one pitch) and floor thickness are NOT dimensioned -> CHAIN_TERM_L / CHAIN_FLANGE_T UNVERIFIED (measure on receipt).
#     R55 vs the USB uplink: Tsubaki TRAXLINE USB 2.0 S 700 CD (5.2 mm, KRmin 10 x d = 52) fits; Newnex HF2 (12 x 4.6 = 55.2) is marginal.
#     Superseded: igus 15.025.075.0 (R75; its bracket hole pattern did not land on the slot either) and WCP-0157 (R 27.9).
CHAIN_STEP = None
CHAIN_PART = 'uxcell R55 25x25 drag chain with end connectors (Amazon B07MCJCTWQ, T2525 size)'
CHAIN_W, CHAIN_H, CHAIN_R, CHAIN_PITCH = 40.0, 36.0, 55.0, 46.4
CHAIN_BI, CHAIN_HI = 25.0, 25.0
CHAIN_END_HOLES = 14.0       # end connector hole spacing A (across the width)
CHAIN_END_B = 11.5           # hole centre from the terminal's end edge
CHAIN_END_D = 6.3            # end connector hole (M6)
CHAIN_TERM_L = 46.4          # terminal length along the run (one pitch, UNVERIFIED)
CHAIN_FLANGE_T = (36.0 - 25.0) / 2   # terminal floor = (outer H - inner H) / 2 = 5.5 (derived; UNVERIFIED, measure: M5x10 engages 4.5 = 0.9 D)
CHAIN_BRACKET_T = CHAIN_FLANGE_T
CHAIN_MOV_TAPPED = True   # rev 5.2o (column_v2 NOTE_TO_LIFT 2026-11-28 20:30): mobile terminal -> +Y gusset tail now M5x10 DIN 7984 (existing type) into SCS-tapped holes (4.5 engaged = 0.9 D), no washer / nyloc; tips at y 125.5, inside the tail (were 140, 0.2-0.9 mm to the rear corner post)
CAMERAS = False              # R3 (user): body cameras (crossbar front wedge, column-top mast + top / rear cameras) REMOVED from the CAD; placement to be redesigned
CHAIN_KGM = 0.698            # listing weight 698 g per 1 m (V)
# fixed end: one flat 5052 .187 adapter plate on the +Y upright's inner face (2 x M6x16 into spring-ball T-nuts in its two slots, x COLUMN_X -+ 20),
# carrying the fixed terminal's 2 x M5 in SCS-tapped holes (4.75 = 0.95 D). Moving end: the carriage chain tab sits on the OUTSIDE (-Y) of the moving
# run; the mobile terminal's floor lies on the tab, 2 x M5 SCS-tapped in the tab. Both terminal screw pairs are driven from inside the open terminal box.
CHAIN_FIX_PLATE = dict(t=7.0, y0=-(UPRIGHT_Y + 18.0), x1_back=22.0, dz=(-6.0, CHAIN_TERM_L + 40.0), tnut_dz=(CHAIN_TERM_L + 4.0, CHAIN_TERM_L + 30.0))   # rev 5 (cost pass): PRINTED fixed-end adapter (PETG, 8 mm walls): leg 1 on the -Y upright's BACK face (2 x M4 T-nuts), leg 2 rearward at y -25 carrying the terminal

# --- limit switch: Omron V-156-1C25 (V-15 body, hinge ROLLER lever, 1.23 N class). Every number below is read off the Omron "V" datasheet
#     drawing "Hinge roller lever V-156-1[]5" and its operating-characteristics table, unless marked UNVERIFIED.
#     Switch frame: b = along the body from the roller-end mounting hole toward the hinge/terminal end, d = operating direction "A" reversed
#     (out of the lever side of the body); origin = the roller-end mounting hole centre (the datasheet's OP reference line).
SW_L, SW_H, SW_T = 27.8, 15.9, 10.3      # body
SW_HOLE_PITCH, SW_HOLE_D = 22.2, 3.1     # holes d3.1 (+0.13/-0.03) and d3.4 +-0.15, 22.2 +-0.1 apart along the body ...
SW_HOLE_RISE = 10.3                      # ... and 10.3 +-0.1 apart across it: roller-end hole 2.8 from the bottom, hinge-end hole 2.8 from the top
SW_HOLE_EDGE = 2.8
SW_OP, SW_OP_TOL = 20.7, 1.2             # roller top above the roller-end hole line at the operating position
SW_PT_MAX, SW_OT_MIN, SW_MD_MAX = 4.0, 1.6, 1.5      # pretravel max, overtravel min, movement differential max (at the roller)
SW_OF, SW_RF = 1.23, 0.14                # N
SW_ROLLER_D, SW_ROLLER_W = 4.8, 4.8      # polyacetal roller
SW_LEVER_L = 34.0                        # +-0.8: roller centre to the hinge-end mounting hole, along the body
SW_PIVOT_B = 8.1                         # lever fulcrum from the hinge-end hole, toward the roller
SW_PIVOT_ABOVE = 1.6                     # UNVERIFIED fulcrum height above the body top (scaled off the drawing; only shifts the lever angle, not OP/OT)
SW_LEVER_T, SW_LEVER_W = 0.5, 4.0        # stainless lever t = 0.5; blade width UNVERIFIED
SW_TERMINAL = 10.0                       # solder terminals beyond the hinge end of the body (37.8 +-0.8 overall)
SW_TOP_OVER = 2.9                        # 18.8 - 15.9: common terminal below the body's bottom face
# --- TOF400C (VL53L1X) breakout
TOF_PCB = (25.0, 10.7, 1.6)              # UNVERIFIED
TOF_HOLE_PITCH, TOF_HOLE_D = 20.0, 3.0   # UNVERIFIED
TOF_FOV_HALF_DEG = 13.5                  # VL53L1X datasheet: 27 deg full FoV (ROI can narrow it to ~15 deg)
TOF_STANDOFF = 5.0

# --- crossbar candidates (section properties: extrusions UNVERIFIED catalogue-class values, tube computed from its geometry)
TUBE_W, TUBE_H, TUBE_T = 80.0, 40.0, 3.2          # 6061-T6 rectangular tube 80 x 40 x 3.2 (3" x 1.5" x 1/8" class), laid flat
def _tube(w, h, t):
    A = w * h - (w - 2 * t) * (h - 2 * t)
    Iv = (w * h ** 3 - (w - 2 * t) * (h - 2 * t) ** 3) / 12          # bending in the vertical plane (about the x axis)
    Ih = (h * w ** 3 - (h - 2 * t) * (w - 2 * t) ** 3) / 12
    J = 4 * ((w - t) * (h - t)) ** 2 * t / (2 * ((w - t) + (h - t)))  # Bredt, closed thin wall
    return dict(A=A, Iv=Iv, Ih=Ih, J=J, kgm=A * 2.70e-3, h=h, w=w)
KGM_4080L, I_4080L_STRONG, I_4080L_WEAK = 2.4, 5.5e5, 1.4e5     # UNVERIFIED: 'light' 40x80 slot-8 series (item / Bosch light class)
J_4080L = 1.1e5                           # UNVERIFIED mm4: thinner walls, taken 27 % below the standard profile's (itself a guess)
BAR_CAND = {
    '4040 extrusion': dict(Iv=I_4040, Ih=I_4040, J=J_4040, kgm=KGM_4040, h=40.0, w=40.0),
    '4080 extrusion flat': dict(Iv=I_4080_WEAK, Ih=I_4080_STRONG, J=J_4080, kgm=KGM_4080, h=40.0, w=80.0),
    '4080 light extrusion flat': dict(Iv=I_4080L_WEAK, Ih=I_4080L_STRONG, J=J_4080L, kgm=KGM_4080L, h=40.0, w=80.0),
    '4080 extrusion on edge': dict(Iv=I_4080_STRONG, Ih=I_4080_WEAK, J=J_4080, kgm=KGM_4080, h=80.0, w=40.0),
    '8080 extrusion': dict(Iv=I_8080, Ih=I_8080, J=J_8080, kgm=KGM_8080, h=80.0, w=80.0),
    'tube 80x40x3.2 flat': _tube(TUBE_W, TUBE_H, TUBE_T),
    'tube 80x80x3.2': _tube(80.0, 80.0, 3.2),
}
BAR_NAME = '4080 extrusion flat'            # rev 5: 80/20 40-4080-Lite (slot 8, 3.38 kg/m). NOT Misumi HFS8-4080 (10 mm slot, d10.5 cores: FAB_VERIFY.md). Amazon 'European standard 4080' = unverified equivalent
BAR = BAR_CAND[BAR_NAME]
BAR_W, BAR_H = BAR['w'], BAR['h']
# --- uprights
UPR_DX, UPR_DY = 80.0, 40.0                       # 4080, 80 mm side along X (strong axis for the fore-aft arm moment)
# (light-series constants are defined above BAR_CAND)
UPR_KGM, UPR_I_PITCH, UPR_I_SIDE, UPR_J = KGM_4080, I_4080_STRONG, I_4080_WEAK, J_4080     # rev 5: 80/20 40-4080-Lite (J UNVERIFIED: not published)
UPR_END_TAP = None             # rev 5 (user: 'is an end-tapped extrusion a real thing?'): it is orderable (80/20 two-hole M8 x 1.25 end tap, 31.75 deep, $7.17 per end) but NOTHING in the lift uses end taps: the cap clamps on the side slots, so any slot-8 4080 cut to length works
UPR_END_TAP_DEPTH = 25.0       # fastener rule: cap screws are M8x25 SHCS like every other M8 (was 20 deep + M8x25 BHCS, 0.25 mm from bottoming)
UPR_END_HOLES_DX = (-20.0, 20.0)

# ------------------------------------------------------------------ 4. LAYOUT (derived)
XF = COLUMN_X + UPR_DX / 2       # upright front faces
XB = COLUMN_X - UPR_DX / 2       # upright back faces
Y_IN = UPRIGHT_Y - UPR_DY / 2    # inner side faces at y = +-Y_IN
SIDE_SLOT_X = [COLUMN_X - 20.0, COLUMN_X + 20.0]     # slots on the 80 mm side faces
SIDE_SLOT_FRONT = SIDE_SLOT_X[-1]
SUP_SIDE = -1                    # screw supports hang on the inner face of the -Y upright; drag chain + switches on the +Y one
RAIL_YS = (-UPRIGHT_Y, UPRIGHT_Y)
T_CARR = 4.75                    # carriage plate (.187" 5052; the seat screws go into T-nuts in the bar, so no M6 taps are needed in the plate)
PLATE_BACK_X = XF + BLOCK_H      # carriage plate back face = block tops
PLATE_FRONT_X = PLATE_BACK_X + T_CARR
BAR_X0 = PLATE_FRONT_X + BAR_FWD                 # crossbar rear face
CROSSBAR_X = BAR_X0 + BAR_W / 2                  # crossbar centreline = J1 axes
_SHX, _ = _base(('CROSSBAR_X',), None)
assert _SHX is None or abs(CROSSBAR_X - _SHX) < 0.01, f'CROSSBAR_X {CROSSBAR_X} != cad/params.py CROSSBAR_X {_SHX}'
J1_Y = CROSSBAR_L / 2 - J1_INSET
SCREW_X = PLATE_BACK_X - HSG_CH  # nut housing bolts flat to the plate back
# rev 5.2g (user: "the gap is bad"): the washers are replaced by ONE full-contact laser-cut 5052 .100 (2.54) SHIM between the upright face and the
#   plate (face region x -30..39 only), so there is no gap and no washer. The plate can NOT lie flush on the face itself: the HGH20CA block (44 wide)
#   overhangs the 40 face by 2.0 and sweeps past the plate's BK12 tongue (x 44.6..70, z >= 160) at the bottom of travel; the shim stops at x 39, the
#   tongue stands 2.54 off in free air (0.54 clear of the block). Axis moves 0.06 toward the column (all parts follow SCREW_Y).
SUP_SHIM = dict(t=6.35, x=(-30.0, 39.0))   # rev 5.2p: .100 -> .250 (moves the BK12 support plate 3.81 inboard so the carriage-plate notch wall can sit 1 x d from the lower -Y block's inner holes)
SUP_GAP = 6.35   # rev 5.2p (was 2.54): = SUP_SHIM t; ball-screw line, BK12 / BF12 / motor / nut housing all move +3.81 in y.   # was 2.6                    # rev 5.2: the BK12 support plate stands 2.6 off the -Y upright's inner face on 1 x DIN 125-A M8 (1.6) + 1 x DIN 988 8 x 14 x 1.0 per T-nut screw: the HGH20CA block (44 wide) overhangs the 40 face by 2 mm and passes the plate at the bottom of travel (0.6 clear)
Y_SUPF = Y_IN - SUP_GAP
SCREW_Y = SUP_SIDE * (Y_SUPF - T_SUP - BK_CH)      # BK12 base-down on a flat plate on (1.0 off) the upright's inner face
BLOCK_UP = -62.0                 # upper block centre below the bar top. rev 5: -77 -> -62 (the bar is 206 mm ahead now: a straight driver reaches the upper block screws (z -49) under the bar bottom (-40))
BLOCK_DZ = 112.0                 # block spacing along the rail = pitch-moment arm (rev 5: 100 -> 112, rail-end margin 11.6 as rev 4d)
if RAIL_BLOCK == 'HA':      # keep the CA block envelope (top end -22.05, bottom end -213.95) and the upper-screw driver reach (holes z -44 < bar bottom -40)
    BLOCK_UP, BLOCK_DZ = -69.35, 97.3
BLOCK_Z = (BLOCK_UP - BLOCK_DZ, BLOCK_UP)
HSG_DZ = -74.0                   # housing centre below the bar top
NUT_FLANGE_DOWN = True

END_CLEAR = 8.0                  # hard-stop over-travel each end (carriage plate edge onto the BK12 / BF12 body)
RAIL_END_MARGIN = (RAIL_L - STROKE - BLOCK_DZ - 2 * BLOCK_HALF) / 2   # F23: block-to-rail-end margin made equal at both ends (11.6; was 10 top / 13.2 bottom)
THREAD_L = SCREW_L - FIX_JOURNAL_L - STUB_L - FLOAT_L
GAP_BK_BF = THREAD_L + (BK_COLLAR_FACE - BK_THREAD_FACE) + FLOAT_BEARING_CENTRE - BF_L / 2
WEB_TOP = 1.0                    # plate top edge above the bar top = upper hard-stop edge (meets BF12 before the bar does)
NOTCH_Z0 = WEB_TOP - (GAP_BK_BF - STROKE - 2 * END_CLEAR)    # notch edge up to rev 5.3b: still fixes Z_BK (the screw / BK12 / motor stack does not move)
NOTCH_Z = NOTCH_Z0 - 3.2 - 0.5   # (5.3c run 2: the pad sat on the collar plane BK_COLLAR_FACE 13.0, the BK12 BODY top is BK_L / 2 = 12.5: edge 0.5 lower still, so it really lands on the body)   # (3.2 = BUMPER_T, defined further down) rev 5.3c (user: solid stops, no pads): edge 3.2 lower = lands metal-on-metal on the BK12 face where the pad top was (ZC_STOP_LO unchanged).   # lower hard-stop edge (bottom of the centre notch), derived
WEB_BOT = BLOCK_Z[0] - BLOCK_HALF - 3.6

Z_BK = Z_MIN + NOTCH_Z0 - END_CLEAR - BK_THREAD_FACE
Z_THREAD0 = Z_BK + BK_COLLAR_FACE
Z_STUB0 = Z_THREAD0 - FIX_JOURNAL_L - STUB_L
Z_THREAD1 = Z_THREAD0 + THREAD_L
Z_SCREW_TOP = Z_THREAD1 + FLOAT_L
Z_BF = Z_THREAD1 + FLOAT_BEARING_CENTRE
Z_MOTOR_FACE = Z_STUB0 - SHAFT_GAP - MOT_SHAFT_L
Z_MOTOR_BOTTOM = Z_MOTOR_FACE - (MOT_BODY_L + MOT_MID_L + MOT_REAR_L)
SHOULDER_MIN_POSSIBLE = SHOULDER_Z_MIN - (Z_MOTOR_BOTTOM - MOTOR_MIN_Z)     # with the motor at the 30 mm floor limit

RAIL_Z1 = Z_MAX + BLOCK_Z[1] + BLOCK_HALF + RAIL_END_MARGIN
RAIL_Z0 = RAIL_Z1 - RAIL_L
T_CAP = 4.75                     # top cap plate: ties the uprights (4 x M8 into their end taps) and carries BF12 underneath
T_SOLE = 9.53                    # sole plate under each upright (.375" 5052): bolted UP into the end taps on the bench, DOWN into the base plate from above
COL_Z0 = PLATE_TOP_Z             # upright ends rest directly on the base plate (side brackets hold them; user decision)
CAP_Z0 = Z_BF + BF_L / 2         # cap underside = BF12 top face
CAP_GAP = 1.0                    # the cut upright end stops this far below the cap's inside bend radius: the cap hangs on its 4 side-slot M6 only
COL_L = 1155.0                   # rev 5.2p: exact BOM cut length (was derived = 1155.15); the gap under the cap bend becomes 1.15 (>= CAP_GAP)
COL_Z1 = COL_Z0 + COL_L          # upright top (cut end up, +-2 mm is fine)
assert CAP_Z0 - SHEET[4.75]['ri'] - COL_Z1 >= CAP_GAP - 1e-6, 'upright top too close to the cap bend'
TOP_Z = CAP_Z0 + T_CAP           # top face of the cap plate
CAP_FLANGE = 38.0                # cap side flanges down the uprights' outer faces (2 x M6 each into the side slots)
CAP_SCREW_DZ = 24.0              # flange screws below the cap underside

# BK12 support plate (flat, on the inner face of the SUP_SIDE upright)
SUP_X0, SUP_X1 = SIDE_SLOT_X[0] - 10.0, SCREW_X + BK_W / 2 + 2.0
SUP_TONGUE = 15.0               # rev 5.2q (edge_rule FAIL 5.2p, real): +-12.5 left 3.4 mm under the BK12 M6 taps (z +-6.5); now 5.9 (>= 1 x d)
SUP_EAR_X1 = SCREW_X - 20.5     # rev 5.2q (edge_rule FAIL 5.2p, real): ear edge 28 left 3.75 at the x 20 M8 holes; 29.5 -> 5.25 (>= 0.5 t 4.77; < 1 x d, WARN). The .250 shim already runs to x 39 there
SUP_EAR = 50.0
SUP_EAR_TOP = 70.0               # rev 5: ear taller above the BK12 line for a third T-nut row (stall-thrust eccentricity, CALCS)
SUP_TNUT_DZ = (32.0,)
SUP_TNUT_ZS = (-32.0, 32.0, 58.0)   # rev 5: 6 x M6 (3 rows x 2 slots) about the BK12 line
SUP_TAP_DZ = 6.5
Z_SUP_BK = Z_BK

# motor bracket = bottom tie: web across both upright back faces, flange forward between the uprights
MB_T = 6.35                      # rev 5 (user: 'solid chance it deflects'): motor bracket .187 -> .250 5052 (2.4 x stiffer flange)
MB_WEB_Y = (SUP_SIDE * (UPRIGHT_Y + UPR_DY / 2 - 2.0), SCREW_Y + MOT_SQ / 2 + 2.0)   # rev 5.2c: web end flush with the flange edge (was +3.5: a 1.5 mm step left a sharp internal corner)   # web on the support-side upright's back face only (the back stays open for the chain)
MB_WEB_TOP = Z_MOTOR_FACE + 75.0
MB_FLANGE_Y = (SCREW_Y - MOT_SQ / 2 - 2.0, SCREW_Y + MOT_SQ / 2 + 2.0)   # rev 5.2: margin 3.5 -> 2.0 (the HGH20CA block passes the flange's -Y edge)
MB_FLANGE_X1 = SCREW_X + MOT_SQ / 2 + 2.0
MB_TNUT_Z = (Z_MOTOR_FACE + 34.0, Z_MOTOR_FACE + 62.0)
MOT_SCREW = 5                    # rev 5.2: DSY flange holes d5.5 -> M5 into the SCS-tapped .250 bracket (6.35 = 1.27 D, strip 8.3 kN > M5 8.8 proof 8.2 kN)
TOF_MOUNT = 'printed'          # rev 5 (user): TOF400C on a printed, adjustable mount on the -Y FRONT end-angle's T-slot column, looking UP at a flat target tab on the -Y gusset root
                               # foot of the -Y FRONT end angle (2 x M3 SCS-tapped in the angle foot, all 4 angles identical) and looks up at a small target tab
                               # bent inward off the bottom of the -Y gusset root (carriage plate, +1 bend, no new part). Was: motor-bracket tab under the bar
TOF_TARGET_Y_IN = 140.0        # target tab inner edge |y| (tab spans |y| 140 .. the flange bend, x = gusset root)
MB_TAB_Y = (SCREW_Y + 8.0, MB_FLANGE_Y[1])

# top cap plate
CAP_X = (XB, SCREW_X + 23.0 + 5.5)       # arm rev 4: front edge 3.25 mm past the BF12 screw holes (was BK_W/2 + 4): keeps it behind the arm stool / receiver (x >= CROSSBAR_X - 76) at the top of travel
CAP_TIE_W = 50.0                 # width (x) of the cap's tie strip between the two upright ends
CAP_Y = UPRIGHT_Y + UPR_DY / 2

# carriage plate (carriage coordinates: y, dz from the crossbar TOP)
YF_OUT = UPRIGHT_Y + 41.0        # outer face of the forward side flanges (= 121: just outside the blocks)
YW = YF_OUT - T_CARR - SHEET[T_CARR]['ri']       # web flat half width
# rev 5.2j (FEA lift_parts3: gusset hot spot at the seat-plate / tab end x 212-214): seat tab AND A36 seat plate start 15 earlier (ext_r 45 -> 60,
#   x0 214 -> 199), moving their end off the peak; the knee stays at x 189 (seat_x0 fixed at 70).
SEAT = dict(t=9.53, mat='mild steel A36 .375 flat (SCS: laser + 2 x M8 tapped)', ext_r=60.0, ext_f=45.0, in0=1.5, w=108.5, rows=(25.0, 50.0, 75.0, 100.0), m8_y=30.0, m8_in=15.0, tab_w=117.5)   # rev 5.2l (user approved): FOURTH row (|y| 234): 8 x M8 per side   # rev 5.2j (FEA crash T-nut 3.26 kN): THIRD seat-screw row (|y| 206): 6 x M8 per side, plate + tab 27.5 wider; seat M8 at 6 N.m (preload <= ~4 kN, 40-3915 lip unrated)
#   rev 5 TWO-PIECE SEAT (user): the seat tab is bent OUTWARD off the gusset top and is ext_r + 80 + ext_f long; ONE flat steel seat plate lies under it
#   (edge in0 from the bend tangent, w wide). 4 x M6 from below through plate + tab into the bar's bottom-slot T-nuts; 2 x M8 from above through the tab into
#   the plate's SCS-tapped holes at the plate ends (m8_in from each end). The seat angle + doubler of rev 4b are gone (seat_fe.py variant L).
FL_X1 = BAR_X0 + BAR_W + SEAT['ext_f']     # gusset front edge = seat tab front end
CARR_FLANGE = 100.0              # carriage side flange depth ahead of the web (SCS U-channel rule: base 220 >= 2 x flange)
CARR_FL_X1 = PLATE_FRONT_X + CARR_FLANGE
GUS_T = 6.35                     # gusset plates (x2, 5052 .250): flat plate bolted on the OUTSIDE of each carriage flange, one bend (the outward seat tab). .250 after the seat FE (.187: 0.99 x at the crash)
GUS_BOLTS = [(PLATE_FRONT_X + dx, dz) for dx in (27.0, 82.0) for dz in (-192.0, -112.0, -35.0)]
GUS_BOLTS_REPROFILE = [(135.0, -185.0) if (abs(x - (PLATE_FRONT_X + 82.0)) < 0.1 and dz == -192.0) else (x, dz) for x, dz in GUS_BOLTS]   # rev 5.2c: lower-front bolt moved in/up to clear the carriage_v2 bottom re-profile (13.2 mm edge distance): crash slip margin 2.55 -> 2.39
CARR_PROFILE = None   # rev 5.2d: carriage_v2 WITHDREW the bottom re-profile (all 6 gusset bolts kept at their rev 5 places). Was ((130.0, None), (172.75, -150.0))   # rev 5.2c (carriage_v2 NOTE 2): flange + gusset bottom edge runs at WEB_BOT to x 130, then straight to (172.75, -150), then (gusset) to the seat at (189, -125)   # 6 x M8 + nyloc per side, gusset -> carriage flange (x, dz)
GUS_TAIL = dict(x0=XB - 58.0, dz=(-85.0, -25.0))   # each gusset runs REARWARD past the upright's outer face as a tail: +Y carries the chain's mobile terminal, -Y the limit-switch striker
SEAT_Z = -BAR_H                  # seat tab top face = crossbar underside
SEAT_TAN_Y = YF_OUT + GUS_T + SHEET[GUS_T]['ri']   # seat-tab bend tangent |y| (outward bend off the gusset top: flat starts ri outside the gusset's outer face)
TAB_Y_OUT = SEAT_TAN_Y + SEAT['tab_w']       # seat tab outer edge
TAB_Y_IN = SEAT_TAN_Y                        # (name kept for old readers: inner end of the tab flat)
SEAT_ROWS_Y = tuple(SEAT_TAN_Y + r for r in SEAT['rows'])     # rev 5.3d: rows (17.5, 45, 72.5, 100) -> (25, 50, 75, 100): 40-3915 T-nuts are 22 long, so pitch >= 25 (run 1: 20 pitch merged the nut windows, sliders N1/N2/P1/P2 split). First row 25.0 (SCS Deformation Warning on gusset L/R: d9 edge 20.1 from the seat-tab bend CL warned; 27.6 passed, SCS probe C)
     # two seat-screw rows per slot (8 x M6), under the arm's JB feet (|y| 164..)
TAB_HOLE_Y = sum(SEAT_ROWS_Y) / 2   # mean row (FE reference point)       # d6.6 clearance (M6 SHCS up into slide-in T-nuts in the bar's bottom slots), >= die/2 from the tab bend (F37: was mis-commented 'M6 tapped')
SEAT_STRIP = dict(t=9.53, w=25.0, bar_in=1.5)   # F02 option studied and REJECTED (seat_fe.py variant S): flat steel strip under each tab, edge 1.5 from the bend tangent
SEAT_DOUBLER = None            # rev 5: deleted (two-piece seat)
SEAT_CLAMP_MODEL = 'cones'      # seat_fe.py variant A: clamped patches = preload cones round the 4 seat screws (rev 4b); 'flat' = rev 4a rectangle
SEAT_ANGLE = None              # rev 5: deleted (two-piece seat)
# F02 FIX (seat_fe.py variant A): mild-steel .250" angle under each seat tab, one bend. Horizontal leg sandwiched under the tab by the two seat M6
# (from |y| = y_in out to its bend), corner nested inside the carriage bend (its outer radius ri + t clears the carriage's inside radius), vertical
# leg on the flange's inner face, 2 x M8x25 SHCS + nyloc through flange + leg at CROSSBAR_X +- screw_dx, screw_dz below the leg's flat start.
# The arm pitch couple then reaches the flange through the steel corner and two M8 in shear, not through the 4.75 aluminium bend.  ri UNVERIFIED (SCS .250 steel tooling).
BAR_SCREW_X = (CROSSBAR_X - 20.0, CROSSBAR_X + 20.0)
HORN_TOP = -15.0                 # rear stop horns on the flanges (locate the bar fore-aft)
NOTCH_Y0 = SUP_SIDE * (Y_IN - SUP_GAP + 2.0) if SUP_SIDE < 0 else None     # rev 5.2p: centre notch, support side wall 2.25 outboard of the BK12 support plate (was Y_IN + 1.5 = -61.5, which cut the lower -Y block's inner M5 holes at y -64: 0.2 mm break-out, user Onshape finding); now -55.65: 5.65 ligament (1.05 d), 2.0 to the support plate
CHAIN_SIDE = -1                   # rev 5: loop in the Y-Z plane BEHIND the uprights; the fixed run is on the -Y side of the moving run
CHAIN_BACK = 17.0                 # rev 5.2g (user): was 14; e-stop bracket M8 heads on the +Y upright back reach x -52.75, motor-bracket M4 heads -50.35 -> chain front x -57 (>= 3 mm to every head)
CHAIN_X = XB - CHAIN_BACK - CHAIN_W / 2          # chain x -92..-52
CHAIN_MOV_Y = YF_OUT - CHAIN_H / 2               # moving run: its outer face (mobile terminal floor) on the +Y gusset tail's inner face
CHAIN_FIX_Y = CHAIN_MOV_Y - 2 * CHAIN_R          # fixed run 110 inboard: its terminal floor faces -Y, on the bent fixed-end bracket
# rev 5.3c (solid bottom stop): the BK12 support-plate tongue top stands 2.0 above the BK12 face, under the -Y end of the notch edge (y -53.65..-44.12):
#   with the edge lowered 3.2 it would land on the support plate first. The edge is STEPPED: at y < NOTCH_STEP['y'] (2.0 inboard of the plate's inner
#   face) it is dz higher = 2.0 clear of the support plate at the stop; inboard of that it lands on the BK12 top (strip y -42.1..-1.1 = 41 x 4.75).
NOTCH_STEP = dict(y=-(Y_SUPF - T_SUP) + 2.0, dz=(Z_SUP_BK + SUP_TONGUE) - (Z_BK + BK_L / 2) + 3.0) if SUP_SIDE < 0 else None   # rev 5.3d: +3.0 (5.3c measured 1.88 from the step's corner round to the support-plate corner; D42 >= 2). 5.3c run 2: from the BK12 body top, +2.5 (the step's corner round measured 1.59 at +2.0)
NOTCH_BK_HEAD = dict(y=(-15.6, -4.6), dz=2.5)   # rev 5.3d (D42): relief in the lower-stop edge over the BK12 M5 counterbore head (head y -13.1..-7.1, top 0.95 under the BK12 top / stop face, 5.3c 1.0 to the plate): 2.5 clear each way; the edge still lands on the BK12 body over y -42.1..-15.6
NOTCH_Y1 = 44.0                   # centre notch, +Y wall (BK12 / motor / ToF boom pass through the notch)
BF_NOTCH = (7.0, 6.0)            # (depth, margin): plate top edge is relieved over the BF12 screw heads so the edge lands on the BF12 body
HSG_SLOT = 3.0
ELEC_HOLES = []                  # rev 5: electronics-tray holes dropped until the top-of-lift tray is defined (OPEN_ISSUES)

# drag chain: hanging loop between the uprights
CHAIN_MOV_DZ = GUS_TAIL['dz'][0] + 5.0           # top of the moving run; the mobile terminal sits above it on the tail (its holes B 11.5 from its top end)
CHAIN_MOV_RUN_MIN = 40.0         # shortest moving run (bottom of travel): one link straight below the terminal; keeps the loop above the foot brackets' rear tips
CHAIN_LINKS = int(math.ceil((STROKE / 2 + math.pi * CHAIN_R + CHAIN_MOV_RUN_MIN + 15.0) / CHAIN_PITCH))
CHAIN_LEN = CHAIN_LINKS * CHAIN_PITCH
CHAIN_FIX_Z = Z_MIN + CHAIN_MOV_DZ + CHAIN_LEN - math.pi * CHAIN_R - 2 * CHAIN_MOV_RUN_MIN

# ---- limit switches (rev 5, user 2026-11-26): each switch lies ACROSS the travel, lever toward the approaching carriage; a flat printed STRIKER on the
#      chain tab presses the roller ALONG the travel direction just before the hard stop. Trip -> hard stop is limited by the switch's guaranteed
#      overtravel (1.6 mm): the switch says 'you are on the stop'; braking distance comes from the firmware soft limits + END_ZONE speed cap (CALCS 12.1).
BUMPER_T = 3.2                   # rev 5.3c (user 2026-12-03: 'no pads, they perfectly touch'): NO PU pads any more. BUMPER_T is kept only as the 3.2 offset that holds ZC_STOP_LO / ZC_STOP_HI (and so the switch heights) where they were: the notch edge is 3.2 lower (bottom, on the BK12 face) and the printed top stop block 3.2 longer (top). Was: polyurethane 90A, adhesive back, 1/8" (McMaster 8997K11): pads bonded on BK12 / under BF12 where the carriage plate edge lands
STRIKER_W = 12.0                 # striking face width (y); roller 4.8 wide along X, d4.8
SW_Y_ROLLER = -UPRIGHT_Y         # roller on the -Y upright's centre line, BEHIND its back face
STRIKER_Y = (-YF_OUT, SW_Y_ROLLER + STRIKER_W / 2)   # printed striker arm from the -Y gusset tail's inner face to 6 mm past the roller line
STRIKER_NUT_Y = 4.0              # rev 5.2h: nyloc pocket starts 4 mm in from the tail face
STRIKER_DZ = (-60.0, -35.0)      # bottom / top striking faces (carriage coords)
SWM_PAD_T = 16.0                 # printed mount: switch plane this far behind the upright back face (the striker passes behind the chain-bracket screw heads)
SW_X_MID = XB - SWM_PAD_T - SW_T / 2               # switch mid-plane (thickness along X)
STRIKER_X = (CHAIN_X - CHAIN_END_HOLES / 2 - 8.0, SW_X_MID + 5.0)   # 2026-12-18 striker v2 (user: "2 millimeters further away from the extrusion"): face toward the upright back face -54.15 -> -56.15, 2.15 -> 4.15 mm to the back-face M8 LHCS heads (switch-mount lever-side + chain-fix bracket); roller edge 4.6 -> 2.6 inside the striker edge; trip / OT unchanged (z faces unchanged). Was SW_X_MID + 7.0.   # the striker uses the SAME two tail holes as the chain terminal (identical gusset flat pattern both sides)
STRIKER_SCREWS = [(CHAIN_X - CHAIN_END_HOLES / 2, CHAIN_MOV_DZ + CHAIN_TERM_L - CHAIN_END_B), (CHAIN_X + CHAIN_END_HOLES / 2, CHAIN_MOV_DZ + CHAIN_TERM_L - CHAIN_END_B)]   # (x, dz): 2 x M5x16 from outside through the tail into heat-set inserts
SW_ROLLER_B = SW_HOLE_PITCH - SW_LEVER_L           # roller centre along the body from the roller-end hole (-11.8)
SW_HOLE_Y = SW_Y_ROLLER - SW_ROLLER_B              # roller-end mounting hole y (body runs toward +Y, i.e. inboard)
SW_TRIP_BEFORE_STOP = 1.2        # trip this far before the carriage plate edge touches the bumper pad (<= OT min 1.6)
ZC_STOP_LO = Z_MIN - (END_CLEAR + BK_THREAD_FACE - BK_COLLAR_FACE) + BUMPER_T   # bar-top height at first bumper contact, bottom (pad bonded on the BK12 body face)
ZC_STOP_HI = Z_MAX + END_CLEAR - BUMPER_T
Z_SW_LO = ZC_STOP_LO + SW_TRIP_BEFORE_STOP + STRIKER_DZ[0] - SW_OP      # roller-end hole height, lower switch (lever up)
Z_SW_HI = ZC_STOP_HI - SW_TRIP_BEFORE_STOP + STRIKER_DZ[1] + SW_OP      # upper switch (lever down)
# rev 5.2q (user T-nut rule + queued round-hole fix): 2 x M8x16 SHCS through ROUND d9.0 holes into 80/20 40-3915 (was 2 x M4 in 6 mm Z-slots); base 7.4 -> 7.0 (9.0 below the slot face), z_ext +-2 (4.75 PETG round the d8.5); Z set on the continuous T-slot
SWM = dict(y=(-(UPRIGHT_Y + 18.0), -40.0),   # rev 5.3c (D42): outer edge -99 -> -98 (2.0 to the cap side flange at the top switch; was 1.0)
            base_t=7.0, y_thick=-72.0, z_ext=(-28.0, 39.0), screw_dz=(-19.0, 30.0), half_z=26.0, slot=None, nut_af=5.5, nut_t=4.0, nut_x=4.0)   # rev 5.2h: DIN 985 M3 nyloc (h 4.0) 4.0 behind the switch face, pocket from the back   # printed mount on the -Y upright back face: thin base + thick block under the switch; 2 x M4 in +-0.75 mm Z slots; z_ext / screw_dz along the lever direction (the lever-side screw sits beyond the roller so a driver reaches it)
SWM_UNDERHEAD = 4.0
SWM_NUT_AF, SWM_NUT_T = 5.5, 4.0   # rev 5.2h: DIN 985 M3 nyloc
import sys as _sys; _sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from common import nut_pockets as _NP
M3_POCKET_AF, M5_POCKET_AF = _NP.af('M3'), _NP.af('M5')   # USER 2026-12-18 final: drawn TRUE across flats M3 5.65, M5 8.15 (cad/common/nut_pockets.py; check the cut with `python cad/common/nut_pockets.py <stl>`)

# hardware lengths (checked against the stacks in checks.py).  FASTENER RULE (DESIGN_NOTES 2026-11-26): metric, ISO 4762 socket head cap only,
# M4 + M8 in parts we design; M3 / M5 / M6 only where a bought part forces it (reason in the comment), few lengths.
# T-NUT RULE (rev 5.2q, user 2026-11-29): every slot-8 joint uses the ONE standard nut, M8 roll-in w/ ball spring (80/20 40-3915 or generic equal),
#   d9.0 round holes (CLR[8], ISO 273 medium); the only secondary is M5 (80/20 40-3913, same body) under the HGR20 rails, forced by their d6 / 9.5 counterbores.
HW = dict(
    tnut_brkt=('M8x16 LHCS', 8, 16.0),   # rev 5.2q: DIN 7984 low head (k 5): the -Y back-face heads must stay inside x -54.15 (striker sweep); SHCS (k 8) reached -54.35..-55
      # rev 5.2q (T-nut rule): M4 -> M8 into 40-3915; .250 web + 9.65 below the slot face. Holes d9.0 x 13.0 slotted in Y (kept: motor-to-ball-screw alignment, the T-slot gives Z only; coupler takes ~0.1 mm).   # motor bracket -> upright T-nuts (was M6x14 BHCS): 1.95 kg motor, ~0.1 kN per screw
    tnut_sup=('M8x25 SHCS', 8, 25.0),    # rev 5.2p: shim .250 -> stack 15.88, 9.12 below the face (8.9..11.8 OK); M8x25 already used (seat)    # rev 5.2g: plate 9.53 + 2.54 laser-cut shim (was 2.6 of washers) -> 9.87 below the slot face. M8x22 DIN 912 is stocked (Zoro M8-1.25 x 22 black oxide 100-pk, MRO Supply 8.8 zinc).    # rev 5.1c (SCREW_TYPES tier a): 80/20 40-3915 M8 roll-in nuts, 12 N.m cap. Was M6x20: M6 FORCED by the slot-8 extrusion: largest screw a slot-8 T-nut takes (M8 does not
                                         #   pass the 8 mm opening); friction must carry the stall thrust (4 x 0.15 x 5 kN = 3 kN vs 1.7 kN; 4 x M4 would give ~1.8 kN).
                                         #   Backed by the positive stop (backing strip, F23) anyway.
    rail=('M5x20 LHCS', 5, 20.0),        # rev 5.2x (consolidation L1): DIN 7984 10.9, dk 8.5 = SHCS (same 0.5 radial clearance in the HGR20 d9.5 x 8.5 counterbore), k 3.5: head 5.0 below the rail top; engagement / tip unchanged (11.0 below the slot face); key 4 -> 3.   # rev 5.2: forced M5 by HGR20 (d6 / 9.5 x 8.5 counterbores): 9.0 under the head, 11.0 below the slot face (M5 slot-8 T-nuts)
    block=('M5x10 LHCS', 5, 10.0),       # rev 5.2f: DIN 7984 low-head socket cap, class 10.9 (head 3.5): heads end at x 79.25, 2.95 mm to the column C8 panel (>= 2.5). ISO 7380 button heads were dropped: their max torque (M5 10.9: 4 N.m TR Fastenings, 3.6-5.1 N.m Hobson) is far below HIWIN's 8.83 N.m (CALCS 3.1).       # rev 5.2: forced M5 by HGH20CA (M5 x 6): + DIN 125 M5 (1.0) -> 4.25 engaged of 6. Was M4 by HGH15CA; + DIN 125-A 4.3 washer: 4.45 mm engaged of 5 (F19: was M4x8, 3.25 mm = 0.81 D)
    housing=('M5x16 LHCS', 5, 16.0),     # rev 5.2f: DIN 7984 low-head 10.9 (column_v2 C8 clearance), same engagement.     # rev 5.1c (SCREW_TYPES tier b): M5x16 + DIN 125 M5 washer (1.0): 10.25 engaged of 12, 1.75 to the bottom. Was M5x14 = 9.25 engaged of 12 (model audit R6: M5x16 left 0.75 mm to bottoming)
    nut=('M5x16 LHCS', 5, 16.0),         # rev 5.2u (consolidation 10): DIN 7984 10.9 (type already on the housing); ball-nut torque <= 7.6 N.m. Was ISO 4762:         # forced M5 by the housing threads / nut flange d5.5; 4 of the 6 flange holes used (was 6 x M5x20)
    bkbf=('M6x40 SHCS', 6, 40.0),        # rev 5.2 (coordinator): THE ONE M6 EXCEPTION. M5 pre-tap 4.32 < 50 % of the .375 plate (SCS laser rule) and neither SCS nor Fabworks confirms M5 tapping in .375: back to SCS-tapped M6 (pre-tap 5.16), 9.0 engaged = 1.5 D
    bf=('M4x35 SHCS', 4, 35.0),          # BF12 -> cap: THROUGH BF12 (d5.5) + cap (d4.5), DIN 985 nyloc on top (F36: was M5 tapped 0.95 D in 4.75 5052)
    foot=('M8x22 SHCS', 8, 22.0),    # rev 5.2m: through bracket + nested inner angle (12.7) into the 9.53 plate: 9.3 engaged (1.16 D)
    tnut_foot2=('M8x22 SHCS', 8, 22.0),   # rev 5.2m: dz-40 row through bracket + inner angle
    foot_old=('M8x16 SHCS', 8, 16.0), tnut_foot=('M8x16 SHCS', 8, 16.0),   # rev 4: foot M8 through the 6.35 steel leg only (no clamp bar): 9.53 engaged, tip flush   # foot brackets: M6 FORCED by slot 8 (friction joint, 5 kN preload); BHCS -> SHCS
    xbolt=('M8x65 SHCS', 8, 65.0),       # class 10.9 + lock nut
    cv2_mast=('M8x16 SHCS', 8, 16.0),    # rev 5.2s: carriage_v2 stereo-mast gusset foot (3.18) + DIN 125-A washer (1.6) -> 11.22 below the top-slot face
    cv2_bridge=('M8x16 SHCS', 8, 16.0),  # 2026-12-15: stereo mast web 3.175 + DIN 125-A washer 1.6 -> 11.225 below the face. Was:  # rev 5.2q: carriage_v2 camera bridge (6.35) -> crossbar rear-face slot: 9.65 below the face (M8x20 asked: 13.65 would bottom in the 12.25 slot)
    armab=('M8x22 SHCS', 8, 22.0),       # rev 5.2x: arm-module AB bracket web (9.53, arm part) + DIN 125-A M8 (1.6) -> 40-3915 roll-in in the crossbar front / rear face slot: 10.87 below the face
    ea_c9=('M8x22 SHCS', 8, 22.0),       # rev 5.2q (column_v2 2026-11-29): FRONT end angle, TOP T-nut row only: clamps the column C9 foot (5052 .250) too: 12.7 + 9.3 below the face (same part as the cap screws)
    ea_tnut=('M8x16 SHCS', 8, 16.0),     # rev 5.1c: end angles -> 80/20 40-3915 M8 roll-in nuts (was M6x16)
    ea_m8=('M8x16 SHCS', 8, 16.0), cap=('M8x22 SHCS', 8, 22.0),       # rev 5.2p: M8x20 -> M8x22 (projection 8.9 -> 10.9, inside 8.9..11.8: clears the long-standing flag; M8x22 already used). rev 5.1d (enclosure): M8x20 clamps the cap flange 4.75 + the enclosure's C4 crown bracket 4.75. rev 5.1c: M8 into 40-3915 (was M6). rev 5 cap: 4 x M6 through the cap's side flanges into T-nuts (no end taps); M6 FORCED by slot 8
    motor=('M5x16 LHCS', 5, 16.0),       # rev 5.2u (consolidation 10): DIN 7984 10.9. Was ISO 4762:       # rev 5.2: DSY flange (~7, UNVERIFIED) -> SCS-tapped M5 in the .250 bracket, tip 2.65 above. Was M4x12:       # rev 5.1c (user: tapped hole instead of a nut where sound): motor bracket .250 5052 SCS-tapped M4: 6.35 engaged = 1.59 D (rule 1.5 D), 4 nylocs gone
    boom=('M4x25 SHCS', 4, 25.0),        # ToF boom -> motor-bracket tab, through + nyloc underneath
    chain_mov=('M5x25 SHCS', 5, 25.0),   # rev 5.1c (SCREW_TYPES tier b: x20 -> x25).   # chain mobile terminal -> +Y gusset tail, through + nyloc outside (no taps in the gusset)
    bar=('M8x25 SHCS', 8, 25.0),         # rev 5.2b (user: the <=4/>=25 trap rule is a preference; fix only if free): back to SHCS (no extra screw type); the 23.8 gap is listed in OPEN_ISSUES. Was rev 5.2 BHCS (enclosure carriage_v1): ISO 7380 button head (4.4 tall vs 8): the heads under the seat plates sit 27.4 above the base deck at the low hard stop (rule <= 4 / >= 25; SHCS gave 23.8). Lowering the stop instead would put it above the switch trip point.         # rev 5.1b (CROSSBAR_STUDY option 2): through seat plate 9.53 + tab 6.35 into 80/20 40-3915 M8 roll-in T-nuts in the bar's bottom slots
    seat=('M8x16 SHCS', 8, 16.0),        # rev 5: seat tab -> seat plate (SCS-tapped M8 in A36 .375), from above, 2 per side
    gus=('M8x22 SHCS', 8, 22.0),         # rev 5.2u (consolidation 10): M8x20 -> M8x22 (one screw type fewer; tail past the nyloc +2). Was:         # rev 5: gusset -> carriage flange, 6 per side, DIN 985 nyloc inside the channel
    clip=('M8x16 LHCS', 8, 16.0),        # rev 5.3c: zip-tie holders on the back face, DIN 7984 (as chain_fix / sw_mount). Was SHCS:        # rev 5.2q (T-nut rule): M5 LHCS -> M8x16 SHCS (existing spec) into 40-3915: base 5.0 + 11.0 below the face; head top y 113 (bundle / tie envelope 113.5).   # rev 5.2n: cable clip (5.0 PETG) into M5 roll-in T-nuts: 11 below the face (same DIN 7984 as the nut housing)
    striker=('M5x20 LHCS', 5, 20.0),     # rev 5.2x (consolidation L2): DIN 7984, same length (nyloc engagement unchanged), head 1.5 lower.   # rev 5.2h: gusset 6.35 + 4 wall in the print + DIN 985 nyloc (5.0) in a pocket from the striker top
    chain=('M5x16 LHCS', 5, 16.0),       # rev 5.2u (consolidation 10): DIN 7984 10.9. Was ISO 4762:       # chain fixed terminal -> printed adapter; striker -> -Y gusset tail. rev 5.1c (user): NO heat-set inserts: captive M5 nuts in the prints = DIN 985 nylocs in pockets (consolidation L6: the old ISO 4032 wording was wrong)
    chain_fix=('M8x16 LHCS', 8, 16.0),   # rev 5.2q: DIN 7984 low head (striker sweep, see tnut_brkt)
      # rev 5.2q (T-nut rule): M4 -> M8 into 40-3915, round d9.0 (was 4.2 x 6 Z-slots): 7.0 PETG + 9.0 below the face
    sw_mount=('M8x16 LHCS', 8, 16.0),    # rev 5.2q: DIN 7984 low head (striker sweep, see tnut_brkt)
       # rev 5.2q (T-nut rule): M4 -> M8 into 40-3915, round d9.0: 7.0 PETG + 9.0 below the face.   # switch mounts -> upright T-nuts. rev 5.1c (SCREW_TYPES tier b): x12 -> x16, printed base +4
    sw=('M3x20 BHCS', 3, 20.0),          # rev 5.2x (consolidation L5): ISO 7380 (head 1.35 lower, dk +0.2, key 2.5 -> 2.0); nut / tip unchanged.   # forced M3 by the Omron V switch (d3.1 holes): through the body (10.3) into the printed mount + hex nut
    cam=('M4x12 SHCS', 4, 12.0),         # striker -> gusset tail (into M4 heat-set inserts in the print)
    tof=('M3x10 SHCS', 3, 10.0),         # forced M3 by the ToF board holes (into the printed mount)
    endcap=('M8x25 SHCS', 8, 25.0),      # crossbar end caps -> bar core holes tapped M8 x 25 (was 2 self-tapping M5 per cap, not counted before)
    guard=('M8x16 SHCS', 8, 16.0),       # rev 5.2q: DISABLED part (GUARD_ENABLED False); if re-enabled its hole must be d8.5 into 40-3915 (T-nut rule).   # F07 rear guard -> upright outer-face T-nuts
    conn=('M8x16 SHCS', 8, 16.0),        # rev 5.2q (T-nut rule): M4 drop-in -> M8 into 40-3915 (roll-in), 6.0 PETG flange + 10.0 below the face.   # rev 5 (arm rev 6): bar rear-face connector bracket -> drop-in M4 T-nut in the rear slot
    estop=('M8x16 SHCS', 8, 16.0),       # rev 5.1c: rear e-stop bracket (.250) -> 40-3915 M8 in the +Y upright back slot: 9.65 below the face
    dwbody=('M5x10 LHCS', 5, 10.0),      # rev 5.2g: sensor bottom face M5 (its own threads) up through the .187 shelf: 5.25 engaged
    dwbase=('M8x16 SHCS', 8, 16.0),      # rev 5.1c: draw-wire base bracket (.187 since rev 5.2g) -> 40-3915 in the +Y upright inner-face slots
    dwclamp=('M4x12 BHCS', 4, 12.0),     # rev 5.2x (consolidation L3): ISO 7380 10.9 black oxide, same length (low-torque joint, <= 2.6 N.m cap).   # rev 5.1c: through the web (4.75) into the tapped .250 clamp: 6.35 engaged = 1.59 D
    dwend=('M4x10 BHCS', 4, 10.0),       # rev 5.2x (consolidation L3): ISO 7380.   # rev 5.1c: wire end ring (~1 mm) -> tapped clamp arm
    stereo=('M8x16 SHCS', 8, 16.0),      # rev 5.2q: DISABLED (STEREO_MOUNT False); T-nut rule: M8 into 40-3915 if re-enabled (holes d8.5).  was      # rev 5.2: stereo bracket (4.75) -> M4 T-nuts in the bar front slot: 11.25 below the face
    vcam=('M4x10 BHCS', 4, 10.0),        # rev 5.2x (consolidation L3): ISO 7380 into the PEM.   # rev 5.1d (DFA): camera bracket -> PEM CLS-M4-2 press-in nut in the cap (no nyloc)
    bfpem=('M4x25 BHCS', 4, 25.0),       # rev 5.2x (consolidation L3): ISO 7380 on the DIN 125-A M4 washer (kept), same length.   # rev 5.1d (DFA): BF12 (20) + washer -> PEM CLS-M4-2 in the cap, from below (no nyloc): 4.2 past the cap underside        # rev 5: camera mounts (front: T-nuts in the bar front slot; mast: through the cap + nyloc)
    topstop=('M3x20 BHCS', 3, 20.0),     # rev 5.3c: up from the block's counterbore (block 23.2 - cbore 13.5 + cap 4.75 + washer 0.5 = 14.95; 5.05 past for the DIN 985). Was:     topstop=('M3x35 SHCS', 3, 35.0),     # rev 5.2x (screws-only bumpers): cap 4.75 + stop block 20 + PU pad 3.2 + DIN 125-A M3 washer 0.5 = 28.45; 6.55 past for the DIN 985 M3 (4.0)
    coax=('M3x16 SHCS', 3, 16.0),        # rev 5.2x (DFA S24): coax saddle lid leg 4.0 + e-stop flange 4.75 + cheek wall 0.7 = 9.45; 6.55 past -> DIN 985 M3 (4.0) in the cheek pocket, tip 2.25 out of the cheek
    relay=('M3x10 BHCS', 3, 10.0),       # rev 5.2x (DFA doc item + consolidation L7): ISO 7380 M3x10, -Y gusset outer face (6.35) -> relay M3 x 10 F-F standoff (was x 11; = the top-board SKU): 3.65 in (1.2 D); carriage end M3x10 + 0.5 washer 5.5 in -> tips 0.85 apart
    topboard=('M3x10 BHCS', 3, 10.0),    # rev 5.2x: same stack on the +Y gusset -> top-board M3 x 10 F-F standoff (electrical, not modelled): 3.65 in; board end M3x6 4.4 in, tips 1.95 apart
    dwfoot=('M4x10 BHCS', 4, 10.0),      # rev 5.2x: draw-wire bracket foot (4.75) -> PEM CLS-M4-2 in the cap (same as vcam, ISO 7380 per consolidation L3): 5.25 into / past the PEM
)
FASTENERS_BEFORE = dict(screws=128, specs=17, heads=('SHCS', 'BHCS'), note='rev 3b PARTS.md, plus 4 self-tapping M5 in the end caps not counted there')
HEAD = {('LHCS', 5): (8.5, 3.5, 3.0), ('LHCS', 8): (13.0, 5.0, 5.0), ('SHCS', 8): (13.0, 8.0, 6.0),   # LHCS M8 = DIN 7984: dk 13, k 5, s 5
          # LHCS = DIN 7984 low-head socket cap (M5: dk 8.5, k 3.5, s 3)
         ('BHCS', 8): (14.0, 4.4, 5.0), ('BHCS', 6): (10.5, 3.3, 4.0), ('BHCS', 5): (9.5, 2.75, 3.0), ('BHCS', 4): (7.6, 2.2, 2.5),
        ('SHCS', 6): (10.0, 6.0, 5.0), ('SHCS', 5): (8.5, 5.0, 4.0), ('SHCS', 4): (7.0, 4.0, 3.0), ('SHCS', 3): (5.5, 3.0, 2.5),
        ('BHCS', 3): (5.7, 1.65, 2.0)}   # rev 5.2x: ISO 7380 M3 (dk 5.7, k 1.65, s 2.0) for the relay / top-board standoff screws   # (head d, head h, hex key)
WASHER_T = 1.0                   # rev 5.2: DIN 125-A 5.3 under the 16 block screws (M5); BF12 stack too. Was 0.8 (M4) (also bridges the slave-side slots)
BF_WASHER_T = 0.8                # rev 5.2t (Onshape port question): DIN 125-A M4 (4.3 / 9 / 0.8) under each of the 4 bfpem M4 heads on BF12. KEPT (decision): the M4 head (d7) on BF12's d5.5 through hole bears on a 0.75 mm ring, 14.7 mm2 -> ~270 MPa at the M4 preload (~4 kN), above the limit for an aluminium / unknown-alloy housing; the washer spreads it to d9. Was modelled as the M5 WASHER_T 1.0 and missing from PARTS.
NUT_SCREW_IDX = (0, 2, 3, 5)     # ball-nut flange holes used (45, 135, 225, 315 deg)
NYLOC_H = {3: 4.0, 4: 5.0, 5: 5.0, 8: 8.0}       # DIN 985 heights
CLR.setdefault(8, 9.0)
CLR_V = {3: 3.4, 4: 4.5, 5: 5.5}   # rev 5.2q: vendor-pattern holes = ISO 273 medium too (was 3.3 / 4.3 / 5.4)
PEM_M4 = dict(part='NONE since rev 5.3a (user 2026-12-03: no special nuts): the 10 cap holes are SCS-tapped M4, PRETAP[4], in the 4.75 cap = 1.19 D. Was PEM CLS-M4-2', hole=5.4)   # rev 5.1d (DFA): press-in nuts in the cap
C9_T = 6.35                        # rev 5.2q: column_v2 C9 foot (5052 .250) under the FRONT end angles' top T-nut screw (stack only)
C4_T = 6.35                        # rev 5.2: column_v2 C4 handle leg is 5052 .250 (stack only). Was 4.75:                        # enclosure column_v1 C4 crown bracket clamped under the cap-flange screws (enclosure part, stack only)
GUS_M5_TAPS_ABS = ()   # rev 5.2b (user): column front = fixed acrylic tube, NO blinds -> no roller-cheek holes. Was ((84, -25), (84, -35))   # rev 5.2 (column_v2 NOTE_TO_LIFT 3): upper blind roller cheeks, (x, dz) absolute; asked x 78: moved to 84 (78 had only 61 % material round the hole)
GUS_M5_TAPS = ()   # column_v1 positions superseded by column_v2   # rev 5.2 (enclosure column_v1): M5 SCS-tapped per gusset: 2 at the TOP (upper-roller bracket) + 1 at the bottom front (lower roller); x from FL_X1, dz from the top / bottom
SLEEVE_M5_GUS = ((140.0, -35.0), (140.0, -60.0), (140.0, -100.0), (300.0, -90.0))   # rev 5.2o (carriage_v2 NOTE_TO_LIFT 'SB holes move to x 140': column front +27, SB jog bend at x 124): first two 129 -> 140 (16.75 to the M8 gusset bolt (156.75, -35): 10.4 mm hole-to-hole ligament; 20 below the gusset top edge; the carriage flange is behind them, so the SB M5 must not exceed SB + 6.35)
GUS_TOPBOARD_M3 = ((180.0, -68.0), (256.0, -78.0), (180.0, -116.0), (256.0, -116.0))   # rev 5.3b (SCS quote: Deformation Warning): pattern dz -10 so (180, -58) -> -68 is >= die/2 from the seat-tab bend centreline (x -4 hit the carriage flange)   # rev 5.2o (electrical rev 2.1 item 1): +Y gusset, 4 x d3.2 through for the passive top board (M3 x 10 F-F standoffs; rev 5.2u bug fix (consolidation, LESSONS F27): GUSSET end M3x10 ISO 7380 (6.35 gusset -> 3.65 into the standoff = 1.2 D; was M3x6, which could not reach it), BOARD end M3x6 (1.6 PCB -> 4.4 in); tips 1.95 apart inside the 10 standoff). Asked (256, -58): 5.3 below the seat-tab bend start (zt -52.7) fails the SCS hole-to-bend rule (10.8 < 20) -> (256, -68) (20.8); electrical to move that PCB hole (or say otherwise)
TIE_HOLE_D = 4.2                    # rev 5.2q: cable-tie holes are a fixed d4.2 (not CLR[4], which went to 4.5)
GUS_TIE_THRU = ((95.0, -21.5),)     # rev 5.2q (electrical carriage review 6): d4.2 tie hole through the +Y carriage-plate side flange AND the +Y gusset (bolted together there), for the chain-cable lane tie; 8.5 ligament to the (101.75, -35) M8, 4.4 to the top edge
GUS_TIE_HOLES = ((-35.0, -33.5), (45.0, -33.5))   # rev 5.2o (electrical rev 2.1 item 5): +Y gusset, 2 x d4.2 tie points for the moving chain bundle; asked dz -30 (2.9 mm ligament to the top edge dz -25) -> -33.5 (6.35 = 1 x t ligament)
CARR_PEM_M5 = None   # rev 5.2b: no blinds -> no hem-bar PEM nuts. Was dict(part='PEM CLS-M5-2 (hole 6.75, UNVERIFIED)', hole=6.75, y=(-100.0, 100.0), dz_above_web_bot=8.0)   # rev 5.2 (column_v2 NOTE 3): lower blind hem bar; 4.75 plate is too thin for an M5 tap (0.95 D) -> press-in nuts; screw must not pass the plate back (HGH20CA block behind)   # rev 5.2 (enclosure carriage_v1 PARTS.md): 4 x M5 SCS-tapped per gusset, horizontal, (x, dz): sleeve bracket SB + keel pod K
SLEEVE_M5_SEAT = ((250.0, 165.0), (360.0, 178.0))   # rev 5.2d: hull wings from below (through the seat plate, tapped in the tab); front one moved from (379, 145) (clashed with the FB bracket hole and sat 11 mm from the tab bend)
FB_M5_TAB = ((352.0, 164.0), (372.0, 177.0))   # rev 5.2v STAGED (carriage_v2 2026-12-01 item 3 + REPLY 2026-12-01): (352, 152) deleted; (372, 177) added (asked (374, 164) overlapped the seat M8 hole (369, 163.7); lift's (374, 152) sat 2.15 from their FB foot bend). (372, 177): 6.97 ligament to the d9 M8, 7.7 to the wing tap (360, 178), 9.8 to the tab front edge x 384; seat-plate d5.5 through 7.4 to the M8 tap. Was ((352, 152), (352, 164)):   # rev 5.2q (carriage_v2 hole audit): (376, 152) -> (352, 164): the old point sat under the FB's own deck tab (undrivable); 12 apart = 7.7 ligament
CV2_BRIDGE = dict(t=3.175, washer=1.6, y=(-30.0, 30.0), dz=-20.0)   # 2026-12-15 (Astra asm review, main): the part on the bar rear face is now the stereo mast v4 WEB (5052 .125 = 3.175) + ONE DIN 125-A M8 washer (1.6) per screw: stack t + washer = 4.775, M8x16 tip 11.225 below the slot face (rule <= 11.8; without the washer 12.825 bottoms in the 12.32 slot). t = web thickness, washer separate, as in CV2_MAST_TOP (their part, stack only). Was t=6.35:   # rev 5.2q (carriage_v2): camera-bridge L (5052 .250, THEIR part) on the crossbar REAR face: 2 x M8x16 into 40-3915 in the rear-face slot at y +-30, dz -20; no slider (the bar-connector tongues sit in that slot at |y| 60..110): roll the nuts in after the bar is on
CV2_MAST_TOP = dict(x=279.0, y=(-50.0, 50.0), foot_t=3.175, washer=1.6)   # rev 5.2v STAGED (carriage_v2 NOTE_TO_LIFT 2026-12-01 item 1: stereo mast v4 .125 channel, foot hole >= 9.1 from its bend): y +-44 -> +-50, foot 3.18 -> 3.175. Was:   # rev 5.2s (carriage_v2 stereo mast, optional kit): 2 x 40-3915 in the crossbar TOP rear slot at y +-44; M8x16 + DIN 125-A M8 washer through the 3.18 gusset foot (11.22 below the face)
_FB_M5_TAB_OLD = ((352.0, 152.0), (376.0, 152.0))   # rev 5.2d (carriage_v2): front-deck bracket M5 from ABOVE, SCS-tapped in the seat tab (asked |y| 146: too near the tab bend for the SCS hole-to-bend rule -> 152); d5.3 through the seat plate below for the tips     # rev 5.2c: hull-wing M5 from below: d5.3 THROUGH the seat plate into an SCS-tapped M5 in the .250 gusset seat tab above (the .375 plate is too thick for an M5 laser pre-tap); M5x20, tips free (no bar above x 250 / 379)
GUS_RAMP = 30.0     # rev 5.2k (FEA lift_parts4: peak at the seat-tab start, x 197-198, the step from HORN_TOP down to the tab level): the gusset top edge ramps down over 30 mm into the bend relief instead of a vertical step
GUS_CHAMFER = 10.0                 # rev 5.2 (enclosure): 10 mm chamfer on each gusset's lower-front corner (dock-step 4/25 rule at the bottom stop)
EA_HOOK_DZ = 44.0                  # rev 5.1d (enclosure): 1 x M5 SCS-tapped hook point per FRONT end angle, z = plate top + 44 (~95), on the slot line between T-nut rows   # USER RULE (rev 5.1c): holes in OUR plate that line up with a VENDOR part's own holes (motor face, BK12 / BF12, HGH15 blocks, DSG16H, chain terminals, sensor body)
TOF = False                        # rev 5.1c (user): TOF400C, its boom and the target tray REMOVED; height = draw-wire sensor (DRAW_WIRE) + stepper encoder, homed on the lower switch
# ---- rev 5.3c (electrical / main 2026-12-03): PN = Amazon B0FR4M317B, CALT CWP-S1000 0-5 kOhm pot, ~$197.25 (B0FR4M12NF is the "Protection Box" accessory, NOT a sensor).
# ---- rev 5.1c (user): draw-wire (string-pot) height sensor, Amazon B0FR4M12NF "1000mm Range Draw Wire Displacement Sensor ... Potentiometer Type
#      (Protection Box)". NO maker drawing / STEP could be read (Amazon blocked; CALT CWP-S1000 page gives an unlabelled table A 94 / B 48 / J 78 / K 38 ...;
#      the public Onshape 'Draw-Wire Sensor' models are not this body): the body is an UNSOURCED ENVELOPE box (x, y, z) with the wire exit on the top face
#      at its centre; re-measure and move the bracket holes (slots) when the part arrives.
# rev 5.2g (user): sensor body MODELLED FROM LISTING DRAWING: the B0FR4M12NF listing is a CALT CWP-S1000 clone; dimensioned drawing CWP-S1000.jpg
#   (ksensors.co.kr reseller page, CALT drawing): body B 48 x B 48 (front) x I 40 deep, pot housing d K 38 out the back to J 78 overall, wire guide on
#   top to A 94 above the mounting face, wire tangent F 15.92 off the drum axis (100 mm drum), E 25 from the front face; 2 x M5 in the bottom face
#   (C 28 apart, H 18 from the back face), 2 x M5 in the side face (G 20, alternate). Tube / gland diameters scaled from the drawing (approx.).
#   The "protection box" variant's extra shroud is NOT shown in that drawing (UNVERIFIED).
#   Placed: drum axis along Y, front face toward +Y (y 46), pot toward -Y, body x -38..10 (drum axis x -14), wire up at (1.92, 21).
#   Bracket: ONE bent 5052 .187 L (was .250; the load is ~0.5 kg + wire pull), flange on the +Y upright inner face (2 x M8x16 into 40-3915), shelf
#   RAISED 14 mm over the base plate so the 2 x M5x10 LHCS heads (3.5) sit under it and a ball-end key reaches them from behind the column; d5.3 holes.
DW_BODY = dict(w=48.0, h=48.0, d=40.0, pot_d=38.0, pot_l=38.0, A=94.0, F=15.92, E=25.0, holes_c=28.0, holes_h=18.0, side_g=20.0,
               tube=((13.5, 20.0),), fitting=(10.0, 26.0), side_holes=dict(dz=(8.0, 40.0), from_front=20.0), gland=(10.5, 8.0), xd=-14.0, yf=46.0, exit_sign=1.0, shelf_gap=14.0)
# rev 5.2x (2026-12-02, coordinator / user via SERVICE.md (a)): sensor MOVED to the TOP of the cap, upside down (mounting face up, wire guide down through
#   a d11 hole in the bracket foot + cap), drum axis along Y, front face +Y at y 72, body x -24..24 / y 32..72 (pot y -6..32 over the camera strip, 1.5 over
#   its M4 heads), wire at (15.92, 47) straight down to the carriage clamp (now pulled UP). Bracket: ONE 5052 .187 C (2 bends, same direction): foot on the
#   cap under the body (2 x M4x10 into PEM CLS-M4-2 at (+-32, 50), outside the body), leg at y 72.5..77.25 (tapers 76 -> 40 wide), top flange over the
#   body with 2 x M5x10 DIN 7984 down into the sensor's mounting-face threads. Service: crown off, carriage at the top, 2 x M4 out, lift sensor + bracket
#   (guide slides out of the cap hole); end ring M4 via a long 3 mm key through the cap hole. No battery out. Free volume checked on the column_v2 meshes
#   (x -40..45, y 21..100, z 1218..1351 empty but the e-stop flange x <= -40; under the cap x -40..40, y -40..58 empty).
# rev 5.2y (5.2x checks CLASH drawwire_sensor x drawwire_bracket 455 mm3): with leg_gap 0.5 the body's front corners sat inside both bend radii (ri 6.35);
#   the top flange clamps ON the body top (no z gap there), so the leg must stand off >= ri: leg_gap 0.5 -> ri + 0.5 = 6.85 (leg y 78.85..83.6).
# rev 5.3c (user 2026-12-03, LESSONS D41 / D42 + vendor-drawing check of the CWP-S1000): the fixed guide is a d13.5 x 20 BLACK TUBE (was modelled d10 x 26 + d8 x 20,
#   i.e. the d11 foot / cap hole was SMALLER than the real tube); the brass end fitting (d10 x 26, cross-hole + tapped end) rides on the wire end. Foot + cap
#   hole d11 -> d17.5 (tube + 4, 2 radial). Body-to-bracket gaps >= 2 where nothing clamps: z_gap 0.5 -> 2.5 (guide face over the foot), leg_gap 6.85 -> 8.35
#   (= ri + 2: the top bend starts 2.0 past the body's front edge; was 0.5). Foot y0 34 -> 32 (6.25 ligament to the d17.5 hole). Side-face M5 per the
#   drawing: 2 x M5, D 16 apart vertically (8 / 40 above the mounting face), G 20 from the front face (were drawn 20 apart; no bracket uses them).
DW_TOP = dict(xd=0.0, yf=72.0, exit_sign=1.0, z_gap=2.5, hole=17.5, t=4.75, leg_gap=8.35, foot=dict(x=(-38.0, 38.0), y0=32.0, pem=((-32.0, 50.0), (32.0, 50.0))),
              flange=dict(x=(-38.0, 38.0), y0=40.0))   # rev 5.3b (SCS quote: Insufficient Contact, the 76 -> 40 trapezoid leg left the foot bend's ends without a flange): leg + top flange 76 wide = one rectangle, both bends 76 long
_DWX = DW_TOP['xd'] + DW_TOP['exit_sign'] * DW_BODY['F']; _DWY = DW_TOP['yf'] - DW_BODY['E']
DRAW_WIRE = dict(box=(48.0, 78.0, 94.0), xc=_DWX, yc=_DWY, wire_d=1.0, range=1000.0,
                 base=dict(t=4.75, flange_h=None, x=(-38.0, 38.0), bolts=((-20.0, 160.0), (20.0, 160.0)), y0=8.5, motor_notch=(8.0, 13.5)),   # rev 5.2p: shelf corner notched x >= 8, y < 13.5 (the motor moved +3.81 in y to y 10.88: 2.6 mm clearance; the sensor body ends at x 10, its M5 at y 24 keep 8 mm)
                 clamp=dict(t=6.35, y=(33.0, 56.0), hole_y=50.5,   # rev 5.3c (D42): shifted -0.5 (23 wide kept): 2.0 to the HGH20CA blocks at the top stop (was 1.5)
                      # 5.3b: web taps stay at y 50.5 (at 45 the lower one broke out of the carriage web outline)
                    # rev 5.3b (SCS quote: 16.8 wide < 22.6 tapping minimum): 12 -> 23 wide, grown toward -y only (y1 56.5 kept: +y hits the +Y upright / blocks), web taps at y 45
                  dz_top=-88.0, dz_arm=-150.35, holes_dz=(-98.0, -115.0),   # rev 5.2s (DFM audit B5): taps were -108 / -128, the lower 7.95 from the bend tangent (< 1/2 die 20); now >= 20 from it; flange top -95 -> -88 for the upper tap's edge distance
                 tongue_y=(_DWY - 7.3, _DWY + 7.7)))
#   envelope 55 x 44 x 85 fits between the motor (x >= 18, y <= 4.7) and the +Y upright inner face (bend zone to y 47.3); a bigger real body
#   would have to stand in front of the column (outside LIFT_ZONE x <= 100: base agent) -> measure the bought part first.
#   base: ONE bent 5052 .250 L on the +Y upright's INNER face (2 x M8x16 into 40-3915 in its slots at x -20 / +20, z 150), shelf just above the base plate
#   with 4 x M4 SCS-tapped for the sensor body (holes = the body's own, UNSOURCED). clamp: ONE bent 5052 .250 L behind the carriage web (y 46..61,
#   between the web notch and the -Y... +Y blocks), 2 x M4x12 from the FRONT of the web into SCS-tapped holes in the clamp flange (6.35 = 1.59 D), a 90 deg
#   bend rearward and a plate reaching to the wire axis; the wire's end ring on 1 x M4x12 into an SCS-tapped hole at the axis.

# loads at each J1 base (coordinator, turret arm): N and N.m
RECEIVER_MASS, _ = _base(('RECEIVER_MASS',), 0.0)    # arm rev 6: receiver DELETED (cad/params.py 0.0); kept as a name for old readers
# ---- arm rev 6 bar mount (cad/arm/LIFT_INTERFACE.md L1-L8, CROSSBAR_REQUEST.md C1-C7, integration rev 5): ONE bracket JB per arm screwed straight down
#      into the bar's two TOP slots. Lift side = the slots + 4 drop-in M6 spring-ball T-nuts per arm (arm hardware, counted in cad/arm/fasteners.py).
ARM_JB = dict(x=(-74.0, 62.0), y=(238.0 - 90.0, 238.0 + 80.0), dz=(10.0, 16.35), leg_bottom=None)   # arm rev 7.1 (LIFT_INTERFACE 22:17): JB plate x -74..62 about J1 = CROSSBAR_X, |y| 148..318, underside 10 above the bar top, no front leg. Was:   # arm rev 7 JB about CROSSBAR_X (J1 20 behind): low plate 10 above the bar top, overhanging the bar's rear face by 50; front leg down to bar top - 38
ARM_TNUTS = dict(dx=20.0, y=(102.0, 138.0))                # 4 x M6 per arm at (CROSSBAR_X +- 20, |y| 102 / 138) = J1_Y - 136 / - 100
ARM_TNUT_BOLT = ('M6x16 SHCS + DIN 125', 6, 16.0)          # the 2 plain ones (arm); M6 = slot-8 vendor-forced exception (DESIGN_NOTES fastener rule)
ARM_KEY = dict(part='ISO 7379 d8 f9 x 8 shoulder screw, M6 x 11 thread', n=2, slot_dx=20.0, y=(102.0, 138.0), proud=3.25, thread_l=11.0, foot_t=4.75)   # left arm in the x +20 slot, right arm x -20 (mirror); thread 11 = McMaster / Elesa-Ganter ISO 7379-8-M6 tables
RECEIVER = None; RECEIVER_BOLTS = dict(dx=ARM_TNUTS['dx'], y=ARM_TNUTS['y']); RECEIVER_BOLT = ARM_TNUT_BOLT; RECEIVER_KEY = ARM_KEY   # OBSOLETE aliases (rev 5.1 names)
BAR_CONN = dict(t=8.0, y=(58.0, 112.0), dz=(-35.0, -5.0), xt30_y=92.0, win=(6.0, 16.2), usb_y=71.0, usb_d=None, screw_y=92.0, pocket=1.6, flange_t=6.0)   # rev 5.2z (MECHANICAL_REQUESTS 'X4 carrier', packaging 2026-12-02 night): win = (along z, along y) 6.0 x 16.2 (was 16.2 tall x 7.8 wide) for the VERTICAL XT30(2+2)PB-M (LCSC C19268029, body 15.5 y x 5.2 z, long axis along y so all pin tails sit in the rear slot opening); pocket 2.0 -> 1.6 = board t.  Was:   # rev 5: moved inboard of the gussets (|y| 116..121)
# rev 5.2u (electrical MECHANICAL_REQUESTS 2026-11-29 review 9 M2 / review 10 M3): the d12 USB placeholder -> a vertical (180 deg) through-hole USB-A female receptacle
#   on a carrier PCB in a bar-side pocket, mating face toward -x through a rectangular window. Part = cheapest in-stock LCSC USB-A 180 deg TH receptacle WITH soldered
#   shell legs (retention for ~35 N plug forces): SHOU HAN AF 180 ZJB13.7, LCSC C456015, $0.0389 (min 10), stock 460 (EasyEDA/LCSC API 2026-12-01). Cheaper C42544
#   ($0.037) is the 'no-leg' (无脚) variant with a 15.7 rolled edge: rejected (retention, width). Footprint (EasyEDA USB-A-TH_AF-ZJB13.7): pins 2.5 / 2.0 / 2.5,
#   shell legs at +-6.55, 2.4 off the pin row; 3D body 14.3 x 6.9, 13.7 above the PCB.
USB_RCPT = dict(lcsc='C456015', mpn='SHOU HAN AF 180 ZJB13.7', w=14.3, h=6.9, l=13.7, price=0.0389)
USB_WIN = (USB_RCPT['w'] + 4.0, USB_RCPT['h'] + 4.0)     # rev 5.3c (D41 / D42): 2.0 clearance per side (was 0.5)   # window y x z: 0.5 clearance per side (the shell + rolled mouth pass through from the bar side)
USB_PCB = dict(w=15.6, h=18.0, t=1.6, pocket=1.6)       # rev 5.2w (2026-12-02, MECHANICAL_REQUESTS D): USB pocket depth 2.0 -> 1.6 = board t (line-to-line; FR4 +-0.16 is taken by the PETG bracket under the M8 clamp), was 0.4 axial float. XT30 pocket stays BAR_CONN pocket 2.0.
# carrier: legs + pads inside +-7.8; |y| 63.2..78.8 (XT30 carrier pocket starts at 79.0); z -29..-11
#   arm L5 / C5 (integration rev 5): ONE printed connector bracket per side on the bar REAR face (x = BAR_X0), |y| 92..146, bar top -35..-5. XT30PW(2+2)-M carrier
#   PCB (arm's part, 2 x M3 into the print) in a 2 mm pocket on the bar side, window 16.2 x 7.8 at |y| 120 (= arm H0 start, plug mates 8 behind the rear face,
#   pointing rearward); d12 USB window at |y| 102 (connector TBD). L-shaped: a 6 mm flange under the bar to its REAR BOTTOM slot (x CROSSBAR_X - 20), 1 x M4x16 UP
#   into a drop-in M4 T-nut there (straight driver from below, like the seat screws; from behind there is only 37 mm to the carriage plate) + a tongue in the rear-face slot.
# ---- cameras (DESIGN_NOTES 2026-11-26 CAMERAS; integration rev 5). Board camera envelope UNVERIFIED (generic 38 x 38 USB 2.0 board, M12 lens holder):
VCAM_BOARD = dict(w=38.0, t=1.6, holder=(15.0, 15.0, 12.0), lens=(14.0, 16.0), hole_pitch=34.0, mass=0.015)   # UNVERIFIED: set hole_pitch from the board bought (M2 heat-set inserts)
VCAM_FRONT = dict(y=0.0, tilt=35.0, ear_w=80.0, ear_t=6.0, screw_dy=32.0, pad=44.0, z=(-38.0, -2.0), boss=(7.0, 3.0))   # on the crossbar FRONT face, y 0, looking forward 35 deg down;
#   2 x M4x16 into drop-in M4 T-nuts in the front slot (bar top - 20); moves with the carriage
VCAM_MAST = dict(y0=60.0, x=(-125.0, -105.0), base_t=8.0, flange=(24.0, 72.0), w=44.0, pad=44.0, tilt_f=35.0, tilt_r=35.0, screw_dy=30.0, boss=(7.0, 3.0))
#   ONE printed mast on the top cap plate's tie strip (x -140..-90) at y +60 (clear of the e-stop at y 0): front camera (fixed, forward 35 deg down) on its front face,
#   rear camera (rearward 35 deg down) on its rear face; 2 x M4x16 down through the mast flange + the 4.75 cap, DIN 985 nyloc under the cap (as the BF12 screws)
ARM_MASS = 8.9   # rev 5.2s+ (2026-11-30, STATUS: arm 8.4-8.9 kg per arm; upper bound used; LIFT_INTERFACE not reissued, J1 loads recomputed from cad/arm_b/loads_b.py MASS at 8.9 kg: reach+4 126.5 N / 55.7 N.m, crash 3g+4 380 N / 167 N.m, G2o 191 N.m, yaw 79 N.m, all inside the ARM_K 1.236 envelope). Was 8.3: rev 5.2r (arm lead 2026-11-29, light arm package B): ~8.3 kg per arm with gripper (turret + J1/J2 3.06). Was 13.59:   #   # rev 5.2l (arm agent): covers + claw. Was 10.234                                       # arm rev 7 as lifted off (cad/arm/LIFT_INTERFACE.md); cad/params.py still carries the rev 6 figure
PAYLOAD = 4.0                                           # DESIGN payload for the lift load cases (arm rev 5: 4 kg at full reach is the static worst case)
PAYLOAD_SPEC, _ = _base(('PAYLOAD',), 2.0)              # user spec: 2 kg level at full reach
ARM_K = (13.59 + 4.0) / (10.234 + 4.0)   # rev 5.2r (after the CHECKED publish, CALCS only, no geometry): KEPT at 1.236 on the rev 7 set (165.7 x 1.236 = 205 N.m crash moment) because the light arm's G2 shove tilt is 178 N.m > 165.7 (arm lead 2026-11-29: S4 47, CR' 89, G2 178); arm lead agreed. The 5.2l FEA stays valid. Mass/CG use ARM_MASS 8.3.   #    # rev 5.2l: arm loads SCALED from rev 7 (10.234 kg) to 13.59 kg (extra mass assumed at the same mean lever) until LIFT_INTERFACE is reissued
ARM_DOWN, ARM_FWD_M, ARM_SIDE_M = 139.6 * ARM_K, 55.2 * ARM_K, 55.2 * ARM_K     # arm REV 7 (cad/arm/LIFT_INTERFACE.md): reach + 4 kg, per arm at J1 on the bar top incl. the JB, tilt in any azimuth. Rev 6.1: 135.9 / 58.8
ARM_SPEC = (129.8, 47.7)                                # reach + 3 kg (arm rev 7; 2 kg spec 120.0 / 40.2)
ARM_YAW = 76.8 * ARM_K                                          # side knock 100 N at the grip, N.m about Z (arm rev 7)
ARM_CRASH_M, ARM_CRASH_F = 165.7 * ARM_K, 418.9 * ARM_K                 # arm rev 7: 3 g, 4 kg at full reach (rev 6.1: 176.5 / 407.8)
ARM_NEAR = (153.6, 40.4)                                # arm rev 6: 6 kg near the body (published)
M_ROLL = ARM_SIDE_M + PAYLOAD * 9.81 * J1_Y_TOP / 1e3    # one arm sideways + the payload asymmetry at |y| = J1_Y (J1 outboard of the bar end since rev 4)
G = 9.81
RAIL_BALL_X = XF + 9.5
J1_X = CROSSBAR_X - J1_BEHIND_BAR
M_PITCH = 2 * ARM_FWD_M + 2 * ARM_DOWN * (J1_X - RAIL_BALL_X) / 1000.0     # at the rail blocks
BASE_COMPLIANCE_TIED = (0.0126 * 1.2 / 1.88, 0.0126 * 1.45 / 1.88)   # base agent's ESTIMATE with the lift foot tied to its stiffener angles (1.2..1.45 mm per 100 N.m instead of 1.88)
ROLLER_K, _ = _base(('ROLLER_K',), 500.0)                # N/mm per OW200 contact (UNMEASURED, base test T1)
ROLLER_K_WINDOW, _ = _base(('ROLLER_K_WINDOW',), (300.0, 600.0))   # rev 4b (R09): T1 acceptance window
WHEEL_CONTACT, _ = _base(('WHEEL_CONTACT',), (282.5, 202.5))   # rev 5: X layout, 4 contacts at (+-282.5, +-202.5); every contact carries pitch AND roll
WHEEL_RF = WHEEL_CONTACT[0]                             # pitch: theta = M / (4 k x_c^2); roll: M / (4 k y_c^2) (tyres, rigid base on 4 equal springs)
WHEEL_RS = WHEEL_CONTACT[1]
def _base_fe():
    p = os.path.join(HERE, '..', 'out', 'base_calcs.json')
    try:
        import json
        d = json.load(open(p)).get('lift_foot_compliance')
        if d: return dict(pitch=float(d['pitch']), roll=float(d['roll'])), 'cad/out/base_calcs.json lift_foot_compliance (base FE, X plate)'
    except Exception:
        pass
    return dict(pitch=0.0050, roll=0.0040), 'PROVISIONAL (reach study X plate at col 0 with stiffener angles; base FE pending)'
BASE_COMPLIANCE, BASE_COMPLIANCE_SRC = _base_fe()   # mrad/N.m at the lift foot (plate + wheel modules, no tyres)
                                                    # Roller (tyre) stiffness NOT included (base CALCS, test T1)
                                                    # (MISMATCHES M7: was 0.0126 / 0.0009; .500" plate gave 0.0057 / 0.0013)

# foot: one large side bracket per upright (same part both sides, turned 180 deg about Z is NOT possible -> mirrored pair, see PARTS)
T_FB = 6.35                      # rev 4 foot: MILD STEEL .250" (was 5052): bends cleanly at 1 t, 3 x stiffer; no clamp bar needed
FB_RHO = RHO_ST
FB_CLAMP = False                 # rev 4: clamp bars deleted (steel leg carries the screw load at the bend: CALCS 2.3)
FB_X0 = COLUMN_X - 70.0          # rev 5 (cost pass R11): the side bracket is SYMMETRIC fore-aft about the column plane (x -70..+70), so ONE part number serves both sides
FB_SIDE_X_MAX, _ = _base(('LIFT_FOOT_X_MAX',), -66.0)   # BASE RULE: "+" base: -66 (side wheel modules); X base (rev 5): no limit (1e9)
FB_X1 = COLUMN_X + 70.0
FB_XFULL = XF                    # full height over the upright (x -40..40), tapering equally to both tips
FB_H = 220.0                     # leg height above the base plate
FB_KNEE = (2.5, 109.0)   # rev 5.3c (D42): knee x 4.0 -> 2.5: the HGH20CA lower block clears the wing by >= 2 at the low stop (was 0.8).  Was (4.0, 109.0)           # rev 5.2: the wing tapers through (XF + 4, plate + 109) so the HGH20CA lower block (2 mm proud of the upright's side face) passes above it at the low hard stop
FB_H_FRONT = 70.0                # height of the gusset wing at its front tip
FB_H_TIP = FB_H_FRONT if FB_X1 > FB_XFULL + 1.0 else FB_H   # front tip: tapered wing only where the leg reaches past the full-height part
FB_LEG_W = 40.0                  # horizontal leg reach beyond the vertical leg's outer face
FB_BOLT_DY = 26.0                # plate screws: distance from the vertical leg's outer face (>= die/2 from the bend)
FB_BOLT_X = (COLUMN_X - 55.0, COLUMN_X, COLUMN_X + 55.0)   # 3 x M8 per bracket from above, symmetric
FB_DOWEL_X = ()                  # rev 4b (R04): locating spring pins DELETED. ISO 8752 d8 free end is 8.5-8.8 (would not enter a d8.2 hole); the lift only needs +-1 mm
                                 # on the plate (nearest gap 4.0 mm), which the 10 x M8 in d9 bracket holes already give (+-0.5 + laser +-0.13). Was ((FB_BOLT_X[1] + FB_BOLT_X[2]) / 2,)
FB_DOWEL_HOLE = 8.2              # bracket hole for the ISO 8752 d8 slotted spring pin in the plate's laser-cut d8.0 hole: round on -Y, slot (+3 along Y) on +Y
FB_TNUT_Z = (40.0, 90.0, 140.0, 190.0)                     # rev 5: 4 rows x 2 slots = 8 x M6 per side bracket (friction carries the side joint, CALCS 4)
FB_SLOT = 0.0                    # rev 5.2q (hole_reg / user round-hole rule): ROUND d9.0 (was 3 mm Z-slots). Z float is the T-slot itself: the nuts ride in their slider, which slides with the upright until its end sits on the base plate
EA_SLOT = 0.0                    # rev 5.2q: end-angle T-nut holes round too (were 3 mm Z-slots, same reason)

# ---- foot rev 3b (reviewer's option B + front tie): clamp bars, cross-bolts, end angles, link plates
T_BAR = 9.53                     # mild steel clamp bars / link plates (flat, laser-cut)
CLAMP_W = 32.0
BAR_IN = 1.5                     # bar edge this far outboard of the bend tangent
FB_XBOLT_X = {-1: SIDE_SLOT_X[0], 1: SIDE_SLOT_X[1]}      # cross-bolt slot: REAR slot on the -Y upright (motor at the front slot), FRONT slot on the +Y upright (chain on the rear slot)
FB_XBOLT_Z = ()                  # rev 4: cross-bolts + backing strips DELETED (they needed hand match-drilling); was (40.0, 115.0)
FB_XBOLT_Z_OLD = (40.0, 115.0)       # above the plate; upper one stays under the motor-bracket flange (z 189.5) and the BK12 plate (z 206) with its nut
FB_XCOL_TNUT_Z = None           # rev 4: both slot columns take the full T-nut pattern        # the one T-nut screw left in the cross-bolt column
T_BACK = 4.75                    # steel backing strip under the two lock nuts on the upright's inner face
EA_T = 6.35                      # end angle (x4, identical): mild steel .187", one bend, on the FRONT and BACK face of each upright
EA_RI = SHEET_ST[6.35]['ri']     # rev 4b: SCS mild steel .250 radius 3.81 (research A2 table; was 6.35 assumed); no rear bar / link plate on its foot
EA_W = 36.0
EA_W_IN = dict(front=0.0, rear=33.0)   # rev 5.2m (foot hold-down, heavier arms): REAR end angles (the tension side in a forward tip) grown INBOARD 36 -> 69 (foot bending x 0.52); the FRONT ones stay 36 (the motor sits inboard of the -Y front angle)
EA_H = 92.0                      # front one must stay under the rail and the carriage
EA_FOOT = 58.0                   # rev 5: 48 -> 58 so the ToF board (front -Y angle) gets 2 x M3 >= 8 mm from the foot end; same part x 4
EA_BOLT = 25.5                   # rev 4b: 28 -> 25.5 keeps the foot lever (bend tangent -> screw) at 21.7 with the SCS steel radius 3.81; hole edge 22.0 from the bend centreline (>= 20)
EA_TNUT_Z = (32.0, 56.0, 80.0)   # FRONT angles: 3 x M6 at 24 pitch (spring-ball T-nuts are 22 long); first row >= 20 mm (half die) from the bend; the rail starts above
EA_H_REAR = 118.0                # rev 5.2: 140 -> 118 (the motor face moved 9 mm down with the DSY: the motor-bracket web sits above it). Was 140:                # REAR angles are taller (the back face is free): they are the ones in tension when the arms pull the column forward
EA_TNUT_Z_REAR = (32.0, 56.0, 80.0, 104.0)   # rev 5.2: 4 x M8 (was 5 x M6; M8 40-3915 at 12 N.m give ~1.5 x the M6 friction each)
_lk, _ = _base(('LIFT_LINK_SCREWS',), [(COLUMN_X + 110.0, 140.0)])
LINK_BASE = (_lk[0][0], abs(_lk[0][1])) if _lk else (COLUMN_X + 110.0, 140.0)   # base deleted its stiffener angles (LIFT_LINK_SCREWS = []): unused since rev 4
FOOT_LINK = False                # rev 4: link plates + shared M8 to the base stiffener angles DELETED (base deleted its stiffeners)
FOOT_REAR_BAR = False            # rev 4: rear bars DELETED (6.35 steel angle foot needs no clamp bar)   # the base's first stiffener-angle screw (x, |y|) = (COLUMN_X + 110, 140): shared M8 (BASE_REQUESTS)

# ---- review fixes 2026-11-26 (cad/review/ADVERSARIAL_REVIEW.md): F03 rail alignment, F05 stops, F07 guard, F08 speed, F23 positive stop
MASTER_SIDE = SUP_SIDE           # F03: the -Y rail is the master (gauged straight to its upright); the +Y (slave) blocks float laterally
SLAVE_SLOT = 2.0                 # slave-side block screw holes are slots along Y, +-1 mm (washers bridge them); tightened after a full stroke
PLATE_FLATNESS = 0.3             # REQUEST TO BASE: base-plate flatness over the lift landing (x COLUMN_X-86 .. COLUMN_X+128, |y| <= 224), mm
FOOT_PAD_COPLANAR = 0.2          # the 10 foot pads (2 bracket legs, 4 end-angle feet... measured at the 12 M8) coplanar within this, else shim
SHIM_T = (0.1, 0.2)              # stainless shim washers d17/d8.5 under a bracket leg or angle foot
DRAG_ACCEPT = dict(rails_N=10.0, screw_Nm=0.15, peak_ratio=1.5)   # UNVERIFIED targets: carriage friction on the rails (nut loose), drag torque at the coupler
SCREW_RPM_MAX = 2100.0           # rev 5.2 (lift_speed REPORT): 175 mm/s on 5 mm lead, under the critical speed (CALCS); set IN THE DRIVE. Was 900 (SFU1610)
V_MAX = SCREW_RPM_MAX * LEAD / 60.0                    # 150 mm/s -> full stroke in 6.7 s
V_END = 100.0                    # F05: speed cap within END_ZONE of either end of the stroke (firmware), also homing approach <= 20 mm/s
END_ZONE = 40.0
STOP_DECEL = 3000.0              # mm/s2, controlled stop commanded by the MCU on a switch trip (closed-loop driver, motor 0.8 N.m at 600 rpm)
STOP_LATENCY = 0.005             # s, switch -> MCU -> driver
# (BUMPER_T is set with the limit switches above: 3.2)
I_END = 0.75   # rev 5.2i: end-zone limit is now 0.75 x the (already limited) torque: 808 N, ~2 x the static lift. Was 0.5 of full peak.                      # F07: driver current (torque) limit inside END_ZONE as a fraction of full current (stall thrust halves)
GUARD_ENABLED = False            # rev 4b (user 2026-11-26): rear guard DELETED - the column enclosure shell closes the back over the lower ~400 mm (F07), cad/enclosure/BRIEF.md
GUARD_T = 1.60                   # rev 4b: .040 -> .063 (SCS publishes 5052 bend data from .063: die 12, ri 0.89, min flange 7.70); F07: rear guard, 5052 .063", 2 bends; covers the back of the lift from the plate to 400 mm up
GUARD_X = XB - 50.0              # its inner face: 4 mm behind the lower switch mount, 32 mm behind the cam shoe
GUARD_Z = (PLATE_TOP_Z + 4.0, Z_MIN - END_CLEAR + 70.0 - 5.0)   # top 5 mm below the arm fold-back space (|y| > 177 from bar top + 70) at the bottom hard stop: z 445.5
GUARD_Y = UPRIGHT_Y + UPR_DY / 2                         # side returns lie on the upright outer faces above the foot brackets
GUARD_SCREW_Z = PLATE_TOP_Z + 360.0                      # 1 x M4 T-nut per side in the REAR outer-face slot
GUARD_SLOT = (6.0, 60.0, 14.0)   # vent / sight slots (width, length, pitch): ISO 13857 6 mm slot needs >= 20 mm to the hazard (cam shoe 32 mm)
BK_STOP = True                   # rev 4: positive stop = a leg of the BK12 support plate standing on the base plate (backing strip deleted)
SUP_LEG_X = (SIDE_SLOT_X[0] - 10.0, COLUMN_X - 6.0)   # rev 5.3c (D42): x1 -4 -> -6 (2.0 to the motor bracket; was 0.5)   # x of that leg (behind the motor and the base cut-out)
# ---- R11 (rev 4b): second e-stop on top of the lift: a tongue on the cap plate behind the uprights carries a standard 22 mm panel-mount mushroom
#      e-stop (latching, twist release, 1 NC + monitoring contact), head up at z ~1422-1460, reachable from every side at ~1.4 m. Envelope generic
#      (IEC 60947-5-5 22 mm class, e.g. Schneider XB5AS8442 / IDEC XA1E): head d40 x 38 above the panel, contact block 34 x 46 x 60 below. UNVERIFIED until a part is chosen.
# R3 S08 (finger trap at the top of travel): the -Y arm's JB rear leg (x = CROSSBAR_X - 65.3) rises past the BF12 front face (14.5 mm) and the cap
# nose (16.0 mm), inside the 4..25 mm trap band. Fix: ONE printed PETG guard on the BF12 front, its front face GAP mm behind the JB rear leg (<= 4 with the
# +-1.2 mm stack: SCS bend +-1 deg over ~30 mm + bend line +-0.38 + JB on the bar +-0.2 + print +-0.3), |y| y_in..y_out (JB inner edge 88 + 4; outer end
# stops 2.8 mm short of the arm's H0 lead at the hard stop: H0 runs up at |y| 120 -> 138 over bar top -20..+10, cad/arm/harness.py). Held by the 2 front
# BF12 M4 (their nylocs clamp its 3 mm top flange on the cap). The cap nose is trimmed to the BF12 outer face (was 6 mm past it) so nothing fixed
# outboard of the guard comes within 25 mm of the JB.
BF12_GUARD = None                # rev 5: the crossbar (and the arm's JB) is 200 mm ahead of BF12 / the cap: no 4..25 mm trap any more, guard deleted
CAP_NOSE_OUT = 0.5               # cap nose outer edge past the BF12 outer face (was 6.0 before R3 S08)
ESTOP_TOP = None   # rev 5.1b (user): top e-stop + cap tongue REMOVED for now (a 2nd e-stop is still planned: OPEN_ISSUES). Was dict(tongue=(62.0, 28.0), hole_d=22.5, dx=-38.0, head=(40.0, 38.0), body=(34.0, 46.0, 60.0))   # tongue (length behind XB, half width); hole at XB + dx, y 0. Amazon B0B7H6GX3H class (22 mm, 1NC, twist release)
# ---- rev 5.1c (user): REAL e-stop back, on the BACK of the +Y upright near its top, head 45 deg between rearward and upward.
#      Model: Schneider Electric XB5AS8442 (22 mm, d40 red mushroom, latching turn-to-release, 1 NC), TraceParts STEP from a public Onshape copy
#      (vendor_dl/estop/XB5AS8442.stp). Buy XB5AS8445 (same head / body, 1 NO + 1 NC: NO = monitoring contact). Local STEP frame: axis +z,
#      panel front (bezel shoulder) at z 19.3, head top 54.83, contact block to z -23.4; panel hole d22.4.
#      Bracket: ONE bent 5052 .187 part (XB5 takes panels 1-6 mm: .250 = 6.35 would not fit), 60 wide (y 40..100), 2 bends in one direction: flange on the +Y upright's back face (2 x M8x16 into 80/20 40-3915 in the back
#      slot), rising above the upright top, 90 deg rearward arm, 45 deg down-back plate carrying the e-stop (axis up-back 45 deg).
# ---- rev 5.2e (user: CHEAP Amazon e-stop, not the Schneider): COMOK 22 mm NC red mushroom, latching, turn-to-release, ZB2-BE102C (Amazon B07MJPRMRL,
#      ~$9-12; a Schneider XB2-BS542 clone) + uxcell 60 mm yellow EMERGENCY STOP ring (Amazon B07FKSWSB4, 2 pcs). No maker CAD: modelled FROM LISTING
#      DRAWING (vendor_models/estop/B07MJPRMRL/make_model.py): head d40, top 33 above the panel front, depth 74.5, hole 22.3 +0.4/0, panel 1-6 mm.
#      Panel stack = bracket .187 (4.75) + ring 1.0 = 5.75 <= 6. Local frame: +z axis, z 0 = panel front (ring underside). 1 NC only (no monitoring NO).
# rev 5.2y (coordinator 2026-12-02 ~19:20, column owner option d): e-stop panel RAISED +24 (z1 1290 -> 1314) so the 45 deg plate, the contact block and the
#   bezel sit above the column wrap top 1249.5 + 10 mm lift-off + 1 (>= 1260.5) and the +Y wrap half lifts off for service; column owner's exact test: +12 intersects
#   (contact block), +24 clear (1.2 mm at up 10). Flange bolts (z 1170 / 1194) and the coax saddles (z 1232 / 1270) unchanged; the flange is 24 longer.
ESTOP_REAR = dict(step='vendor_models/estop/B07MJPRMRL/ZB2-BE102C_from_listing.step', panel_z=0.0, head_top=33.0, ring=(60.0, 1.0), panel_range=(1.0, 6.0), hole_d=22.4, t=4.75, w=60.0, y=70.0, bolt_y=80.0, z0=1160.0, z1=1314.0, x2=-70.0, s=30.0,
                  lp_extra=24.0, bolts_z=(1170.0, 1194.0), tilt=45.0)
#   45 deg: a palm coming down from above and one pushing forward from behind both meet the 40 mm head at <= 45 deg to its axis (a mushroom latches
#   with an off-axis push up to ~45 deg); straight up would be hit only from above, straight back only from behind.
SVC_BRAKE = '24 V service input in parallel with the brake coil + momentary BRAKE RELEASE button (PARTS, F16)'

# ---- lightening windows (laser-cut, free): (lo, hi) pairs in the part's own plane; corners r >= 2
CARR_WEB_WIN = [((-45.0, 45.0), (-12.0, -6.0))] and []          # rev 5 narrow web: no lightening window (the web between the notch and the top edge is the tie between the rails)
# rev 5: windows in (x, dz) with x RELATIVE TO PLATE_FRONT_X (converted below). Root part of each flange (behind the gusset) as rev 4d:
_FL_TRI_REL = [[(62.25, -195.0), (62.25, -100.0), (-2.75, -195.0)], [(-17.75, -85.0), (42.25, -85.0), (-17.75, -175.0)]]   # -Y flange, 25 mm diagonal
_FL_RECT_REL = ((12.25, 37.25), (-160.0, -100.0))                                                                          # +Y flange (between the electronics-tray holes)
CARR_FL_TRI = []        # rev 5: root windows DELETED - the flange root is now only GUSSET['root'] long; the gusset window replaces them
CARR_FL_RECT = None
# ---- rev 5 GUSSET (reach study option G): each side flange runs forward from the blocks to the moved seat as a triangular gusset.
#      Outline in (x, dz): full height (WEB_BOT .. HORN_TOP) for `root` mm ahead of the bend, then a straight free bottom edge rising to `seat_bot`
#      below the bar top at `seat_x0` behind the bar's rear face; under the bar it keeps `seat_bot` to the flange front. Top edge: HORN_TOP behind
#      the bar, seat level under it (as rev 4d). One lightening window per gusset, offset `web` from every edge (SCS: >= 25 mm webs, r 6).
# rev 5.2h (FEA, cad/review/fea/out/lift_carriage_asm.json): the knee of the free bottom edge under the seat-plate rear end (211, +-125, 729) failed
#   (3 g crash 0.95, 3 g bump 1.02): free edge dropped 25 (seat_bot -125 -> -150) and the knee opened R35 -> R60 (laser profile, no cost).
GUSSET = dict(root_x1=CARR_FL_X1, seat_bot=-150.0, seat_x0=70.0, web=25.0, win_r=6.0, knee_r=60.0)   # knee_r: radius at the knee of the free bottom edge (re-entrant corner)

BASE_ZONES = dict(charge=((-256.9, -234.9), (-20.0, 20.0), (55.0, 95.0)), estop=((-256.9, -234.9), (105.0, 145.0), (55.0, 115.0)),
                  power=((-256.9, -234.9), (-145.0, -105.0), (55.0, 105.0)))   # base agent's rear-edge zones (cad/base/params_base.py), reference only


def summary():
    keys = ['PLATE_TOP_Z', 'COLUMN_X', 'UPRIGHT_Y', 'COL_Z0', 'COL_Z1', 'COL_L', 'RAIL_Z0', 'RAIL_Z1', 'SCREW_X', 'SCREW_Y', 'CROSSBAR_X', 'Z_BK', 'Z_BF',
            'Z_MOTOR_FACE', 'Z_MOTOR_BOTTOM', 'Z_MIN', 'Z_MAX', 'TOP_Z', 'Z_SW_LO', 'Z_SW_HI', 'CAM_X_LAND', 'SW_HOLE_X', 'CHAIN_FIX_Z', 'CHAIN_MOV_Y', 'CHAIN_LEN', 'BAR_NAME']
    return {k: globals()[k] for k in keys if k in globals()}


if __name__ == '__main__':
    for k, v in summary().items():
        print(f'{k:16s} {v}')

# rev 5 ToF position (needs XF, EA_*): board centre over the -Y front end-angle foot, 10 mm from its end
TOF_XY = (XF + EA_FOOT - 10.0, SUP_SIDE * UPRIGHT_Y)
TOF_Z0 = PLATE_TOP_Z + EA_T      # board standoffs sit on the angle foot


# ------------------------------------------------------------------ rev 5 additions (user feedback 2026-11-26)
INT_R, INT_R_MIN = 3.0, 1.5      # RULE: every internal (concave) corner of a plate part gets r >= 3 (>= 1.5 where tight); checks.py corner_check
GUS_RELIEF_W = 7.0               # rev 5.3d (SCS 'Deformation Warning' on gusset L/R: relief 6.5 wide x 3 deep sat inside the 40 mm die strip): >= t 6.35
GUS_RELIEF_D = 15.0              # rev 5.3d: relief bottom 15 below the bend tangent (>= Ri + t 12.7; die/2 = 20 from the CL = 12.9 below the tangent -> 2.1 margin) (was 3)
# was 6.5, rev 5.2k: gusset seat-tab relief 6.5 so both slot-bottom corners take r 3 (FEA hot spot)
RELIEF_W = 4.0                   # bend-relief slot width (>= t/2, r 1.5 ends), depth = bend radius + t beyond the bend tangent
# ---- ToF height sensor: TOF400C (VL53L1X) module, Amazon B0CLDKMGZR (Teyleten 3-pack) / B09LCHPTNM. NO dimension drawing is published for this board:
#      outline / hole pattern / chip position below are UNVERIFIED (seller photos; listings disagree: 25 x 10.7, 20 x 11, 13 x 10.4) -> caliper on receipt;
#      the printed mount takes them as parameters (reprint only).
TOF_PCB = (25.0, 10.7, 1.6)      # UNVERIFIED
TOF_HOLE_PITCH, TOF_HOLE_D = 20.0, 3.0   # UNVERIFIED
TOF_ROI_HALF_DEG = 7.5           # VL53L1X ROI narrowed to 4 x 4 SPADs: ~15 deg full cone (datasheet: 27 deg at 16 x 16)
TOF_DMIN = 45.0                  # emitter -> target at the bottom of travel (VL53L1X minimum range 40)
TOF_XY = (BAR_X0 + 11.0, 0.0)    # beam axis: under the crossbar's rear half, on the centre line (the pan spans the gussets from the carriage flanges to the seat front)
TOF_PAN = dict(t=2.4, wall=3.0, dz=-128.0, x=(CARR_FL_X1 + 3.0, FL_X1), flange=20.0, gap=0.6, screw_x=(BAR_X0 - 54.0, FL_X1 - 19.0), screw_dz=10.0)
#   flat TARGET TRAY (cost pass: PRINTED PETG, matte, 2.4 floor + 3 mm side walls) between the gussets, underside 130.4 below the bar top: the only thing the 15 deg cone sees over the whole travel
TOF_Z = Z_MIN + TOF_PAN['dz'] - TOF_PAN['t'] - TOF_DMIN     # emitter height (fixed)
TOF_BOOM = dict(t=10.0, w=24.0, tab_y=(SCREW_Y + MOT_SQ / 2 + 6.0, SCREW_Y + MOT_SQ / 2 + 36.0), tab_x=(XB + 8.0, SCREW_X + 34.0), screw_x=(SCREW_X + 6.0, SCREW_X + 26.0), slot=10.0)
#   printed boom on a tab of the motor-bracket flange (2 x M4 SCS-tapped in the tab, 10 mm x-slots in the boom = adjustment), running forward through the
#   carriage plate's centre notch to the beam axis; the board sits on its end on 2 x M3.
# ---- rev 5.1b (user 2026-11-26): BOTH column-top cameras centred at y 0, back to back on the cap: overhead (front) looks forward, rear looks rearward,
#      both 40 deg below horizontal. Camera: Arducam UB0233 (Amazon B0972KK7BC, 5MP OV5648, M12 lens, USB 2.0 UVC): board 32 x 32, holes 28 x 28 pitch,
#      90 deg HORIZONTAL FoV (welectron.com UB0233 listing: 32 x 32 mm, 28 x 28 hole pitch, FoV 90 deg H). V / D FoV not published: 73.7 / 102.7 deg
#      derived for the 4:3 OV5648 array (2592 x 1944). Hole d (M2) and the 4-pin JST connector position are NOT published (drawing behind a login):
#      modelled as a 4-pin JST-ZR side-entry header on the back, centred on one edge (UNSOURCED) -> that edge faces the bracket's open side.
VCAM_BOARD = dict(w=38.0, t=1.6, holder=(15.0, 15.0, 12.0), lens=(14.0, 12.6), hole_pitch=34.0, hole_pitch2=28.0, hole_d=2.2, mass=0.015,
                  jst=(10.0, 6.0, 5.0), jst_dx=4.9, fov_h=110.0, fov_v=85.0, model='ELP-USBFHD01M-L28 (model FROM DRAWING, no vendor 3D model)')
# rev 5.2 (ELP drawing, vendor_models/cameras/elp_usbfhd01m_l28): corner holes on a 33.5-33.8 square (the bracket slots run 28 -> 34, covering both),
#   4-pin header on the BACK ~4.9 right of centre (cable straight back through the bracket's open middle), board -> lens front ~24.6, FoV 110 H.
# rev 5.2 (electrical/CAMERAS.md): TOP cameras = ELP-USBFHD01M-L28: board 38 x 38 x 1.6 (inferred), M2 holes on a 34 x 34 square (2 from the edges) AND on
#   28 x 28 (the bracket is slotted for both), lens at the centre, board front -> lens front ~25 (holder 12 + lens 13 here), 4-pin header on the BACK near
#   one edge (8 mm free behind: standoffs 12), cable exit at that edge = the bracket's open side. FoV 110 D / ~90 H / ~70 V; REAR camera gets a
#   1.8-2.1 mm lens, ~130 H (V ~100 assumed).   # jst: header along the edge x height off the back x depth in from the edge (UNSOURCED)
# rev 5.2g (user): ONE bracket part for both cameras (rear = the same part turned 180 deg about Z). Flange 55 long from the bend line, 2 x M4 round
#   holes 36 / 48 from the bend line. The 24 mm lens-position difference (front lens x 106.5, rear -130.5) is taken by WHERE the part sits on the cap
#   (bend line at |x| 45.37 front / 69.37 rear): the cap's PEM holes differ, the part does not. Flanges: front x -9.63..45.37, rear -69.37..-14.37 (4.7 gap).
CAM_SHROUD = dict(top=dict(mass=0.057, d=35.0), rear=dict(mass=0.024, d=35.0))   # column_v2 2026-11-30: C2f 57 g (2 perimeters, 5 % gyroid), C2r + plug 24 g; was 70 / 35   # rev 5.2s (column_v2 2026-11-30): printed PETG shrouds C2f / C2r on the board M2 screws; mass upper bound, CG 10-35 ahead of the board (35 taken)
CAM_BRACKET = dict(t=4.75, w=42.0, flange=55.0, bolt_d=(36.0, 48.0), bolt_d_by=dict(top=(36.0 + 5.10, 48.0 + 5.10), rear=(36.0, 48.0)), xb1=dict(top=45.37 + 5.10, rear=69.37), zb2_by=dict(top=1297.49 - 7.55), zb2=1297.49, s_c=30.0, h_so=12.0, closed_w=11.0, win_slot=8.0, win_band=8.0, win_band_x=14.0, bolts=(12.0, 22.0), bolt_slot=1.0, m2=2.4, standoff=(4.0, 12.0), m5_nut=(8.0, 4.7))   # rev 5.1d (enclosure column_v1): TWO bends (90 up, 40 forward), lens fronts at x +100 / -127, z ~1300; front / rear = 2 part numbers (flange length)
#   rev 5.2v (user 2026-12-01, column_v2 view-volume rule): FRONT camera tilt 40 -> 30 deg, LENS 4 mm forward at the same height: lens front (106.5, z 1300) -> (110.5, 1300).
#   Solved: wall +5.10 (xb1 top 50.47) and bend 2 down 7.55 (zb2_by top 1289.94; the 30 deg plate otherwise lifts the lens); front bolt offsets +5.10 (bolt_d_by) so the cap PEM holes do NOT move. Rear camera unchanged (40 deg; lens change pending column / electrical).
#   rev 5.1c (user): BENT SHEET-METAL open-L bracket, SendCutSend 5052-H32 .187 (4.75), ONE bend (50 deg up), one flat pattern, mirror-free (the rear one
#   is the same part turned 180 deg about Z with its board: the front camera's open side faces world +Y, the rear one's world -Y). Flange flat on the cap from
#   |x| xa to the bend line at |x| xb (overhangs the cap edge |x| 40 by xb - 40), 2 x M4x16 SHCS down through flange + cap (d4.5 ISO 273 medium),
#   DIN 985 nyloc under the cap. Plate rises at 50 deg (board plane, camera 40 deg down) as an L: a full-width strip under the board's bottom edge and a
#   closed_w strip up the -Y edge [superseded rev 5.2f: window bracket, see win_*]. Board on 3 x M2 x 6 F-F hex standoffs
#   (h_so), M2 x 8 from behind the plate + M2 x 4 through the board, plate holes d2.4 (ISO 273 medium). s_c = board centre along the plate from the
#   bend tangent (bottom holes >= die/2 from the bend centreline). Internal corner r 3 (rule).
# rev 5.2h (user: back to the OPEN-L style): window behind the board PLUS the whole free corner (+x frame = world +Y front / -Y rear, top) cut away:
#   board held at 3 corners, nothing at the 4th (connector + cable). Strength rule dropped (inside the crown pods): sized for stiffness only.
#   One-bend L not possible at the enclosure's lens pose (z 1300, 82 above the cap): a single 50 deg bend would put the bend at x -15 (front and
#   rear flanges collide) or drop the lens 73 mm; the two-bend body stays. Stiffness: see cam_check stiffness (first mode >> 50 Hz).
# rev 5.2f (user): WINDOW bracket: the L cut-out is replaced by the largest window behind the board that keeps all 4 M2 slot pads (>= 4.8 = t from slot
#   edge to window edge) and a frame: 16 wide slot (|x| <= 8) from 8 below the board centre out through the plate's free end (cable / plug drop in from
#   the end, header position only inferred) + a 28 x 16 cross band; side rails 7 wide. 4 x M2 standoffs.
CAMS = dict(top=dict(face=+1, tilt=30.0, fov=(110.0, 85.0)), rear=dict(face=-1, tilt=40.0, fov=(110.0, 85.0)))   # rev 5.2v (coordinator 2026-12-01): rear lens -> the same ELP 2.8 mm as the front (was 1.8-2.1 mm, 130 x 100); same board + lens model, no geometry change; dock tag stays in view (enclosure owner)   # V assumed from 4:3 + wide-lens distortion
# ---- rev 5.2 (user): STEREO camera on the CARRIAGE, y 0, on the crossbar FRONT face, looking forward 30 deg down (rides with the arms).
#      Waveshare AR0144 2MP Stereo USB Camera (global shutter, Amazon $82.99; drawing electrical/ref_images/waveshare_ar0144_stereo_drawing.jpg):
#      board 66 x 30 x 1.6 (R2 corners), 4 x d3.2 (M3) on 60 x 24 (3 from the edges; the 4 x d1.8 on 52 x 18 hold the lens holders: not used),
#      baseline 52 (lens centres 7 from each short edge, on the long centreline), holders 13.1 sq / barrel d14, back of board -> lens front 17.72,
#      FoV 74 D / 65 H / 43 V, USB-C on the BACK face, centred, near one long edge (right-angle plug, ~15 mm free behind, cable exits behind).
#      Everything below is a parameter: re-dimension here when the real part / model lands in vendor_models/cameras/.
STEREO = dict(board=(66.0, 30.0, 1.6), holes=(60.0, 24.0), hole_d=3.2, lens_dx=26.0, holder=(13.1, 8.0), barrel=14.0, lens_front=17.72, fov=(65.0, 43.0), tilt=30.0,
              usb=(8.9, 3.3, 3.2), usb_edge=+1, model='Waveshare AR0144 2MP Stereo USB Camera (model FROM DRAWING, no vendor 3D model)')   # USB-C 3.2 proud on the back
STEREO_MOUNT = False   # rev 5.2 (coordinator): stereo camera goes OVERHEAD of the arms (placement by the carriage-sleeve agent, cad/enclosure/carriage_v2/NOTE_TO_LIFT.md): mount ON HOLD, not in the model
STEREO_BR = dict(t=4.75, w=None, z0=-36.0, zb=-2.0, s_c=24.0, h_so=15.0, closed_w=10.0, bolts_y=(-25.0, 25.0), bolt_dz=-20.0, m3_tap=True, standoff=(5.5, 15.0))
#   ONE bent 5052 .187 open-L bracket (w = board + 10): flange on the bar FRONT face (2 x M4x16 into M4 T-nuts in the front slot, dz -20), one 30 deg bend
#   forward, plate holding the board by 3 of its 4 M3 holes on M3 x 15 M-F hex standoffs screwed into SCS-TAPPED M3 in the plate (4.75 = 1.58 D), board
#   on M3 x 6 into the standoffs (no nuts). The 4th corner and the whole upper middle (USB-C behind the board, near the top long edge) are open.
RELAY = dict(size=(80.0, 60.0, 20.0), xc=210.0, dzc=-92.0,   # rev 5.3b (SCS quote: Deformation Warning): dzc -90 -> -92, top holes dz -68 = edge 20.7 from the seat-tab bend centreline (>= 20)
              side=-1, standoff=10.0, holes=((-30.0, -24.0), (30.0, -24.0), (-30.0, 24.0), (30.0, 24.0)))   # rev 5.2c (gaps audit F02): the ONLY relay board, vertical on the -Y gusset's INNER face under the crossbar (x 180..260, dz -58..-118), inside the sleeve, in front of the column panel; USB plugs face +Y into the free space between the gussets
#   rev 5.2x (consolidation L7): relay standoffs M3 x 11 F-F -> M3 x 10 F-F (the top-board SKU): the board sits 1.0 closer to the gusset; carriage M3x10 + 0.5 washer (5.5 in) + lift M3x10 (3.65 in) = 9.15 <= 10. Packaging re-runs the carriage fit (P6).
#   carriage camera-relay board (electrical, size TBD, ~80 x 60 x 20, 3 USB in: stereo + 2 wrist cameras, Ethernet + 12 V out via the chain): on 4 x M3 x 10
#   M-F standoffs screwed into SCS-tapped M3 in the carriage WEB front face (4.75 = 1.58 D), y 0, dz -80 (between the nut-housing heads and the clamp).
TOPCAM = dict(base_t=CAM_BRACKET['t'], h=45.0)     # (names kept for old readers: calcs.py)
CAMERAS = False                  # (rev 4 body-camera code paths stay off)

# ---- rev 5.2h (user): 3 printed PETG cable clips up the +Y upright's BACK-face slot (y 80) for the bundle to the column top (top cameras, e-stop,
#      LED ring, upper switch): quarter-turn T-head in the slot (no screw), 30 x 16 x 2.5 pad on the face with 2 x 4.5 x 2 zip-tie slots at y 80 -+ 11;
#      bundle <= 8 on the pad -> outermost point x -52.5 vs the chain front x -57 (>= 3 clear); z clear of the motor-bracket web (<= 251) and the
#      e-stop flange (>= 1160).
CABLE_CLIPS = dict(z=(450.0, 750.0, 1050.0), y=80.0, pad=(30.0, 16.0, 2.5), tie=(4.5, 2.0), tie_dy=11.0, head=(7.4, 14.0, 3.5), bundle_d=8.0)
# rev 5.2n (user: the STRUCTURE holds the bundle, every enclosure removable; electrical MECHANICAL_REQUESTS 2026-11-28 Wi-Fi): the clips MOVE to the
#   +Y upright's OUTER side face (y 100) under the C7 trough route (x -12..12): T-head in the REAR side slot (x -20), 2.0 pad reaching to x +14,
#   bundle (LED, 2 x camera USB, e-stop, 2 x LMR-195 OD 4.95) laid 2 deep across x -12..12, y 102..112; 2 zip-tie slots 5 x 2 at x -14 / +14 (tie
#   around the whole bundle). 4 clips <= 300 apart over z 275..1170. Outermost y ~113.5 vs the gusset inner face y 121 (carriage sweep).
# rev 5.2n (user redesign): NO quarter-turn head. Each clip = a 52 x 24 x 5 PETG base across the side face, 2 x M5x16 DIN 7984 (the M5 LHCS already on
#   the lift) into M5 roll-in T-nuts in BOTH side slots (x -20 / +20) at the clip's lower half; a zip-tie TUNNEL (5 x 2.5, bridged, no support) runs
#   along x through the base's upper half, 1.3 under the top face, so the tie passes under the bundle and round it without touching the extrusion.
# rev 5.2q (T-nut rule): 2 x M8x16 SHCS into 40-3915 (was M5 LHCS): base 52 x 24 -> 58 x 30 (head d13 inside, 4.75 PETG round the d8.5), screw_dz -6 -> -7.5, tunnel_dz 5.5 -> 7.5
CABLE_CLIPS2 = dict(face_y=100.0, z=(300.0, 590.0, 880.0, 1150.0), base=(58.0, 30.0, 5.0), screw_dz=-7.5, tunnel=(5.0, 2.5, 1.3), tunnel_dz=7.5,
                    bundle=(24.0, 10.0), tie=(4.8, 1.3), tie_x=14.0, fillet=1.5)   # tie_x: exit slots (2.5 x 5) at x -+14 either side of the bundle
#   rev 5.2x (coordinator / column owner a1562cd, C7 trough screwed per the screws-only rule): each clip gets a DIN 934 M3 hex pocket (AF 5.5 + 0.3) from the
#   base front face y 105 down to y 102.6 (2.4 = nut height) + a d3.4 hole on to y 100.5, at x 22 and the clip's z; the column's C7 trough takes 1 x M3x16 per segment into it.
_CLIP_C7_NUT_52X = dict(x=22.0, dz=1.5, y_pocket=102.6, y_hole=100.5, af=5.8, d=3.4)
# rev 5.3c (user 2026-12-03, coordinator answer A): the 4 side clips are REPLACED by 4 zip-tie holders on the +Y upright's BACK face (x -40):
#   'move ziptie holders onto this face, 2 screws to mount it, and a circle hole ... in the middle area between the two extrusions, so that neither side is
#   blocked by the extrusion face'; 'dont need 12mm hole, 6 is enough'; no spacers ('exact pose doesnt really matter'). Each holder: printed PETG plate
#   5 thick (x -45..-40), y 22..100, z +-22, on the back face; 2 x M8x16 DIN 7984 at y 80, z +-12 into 40-3915 (same spec / T-nut as the chain-fix and
#   switch mounts); ONE d6 tie hole along x at y 50 (10 inboard of the inner face y 60: free on both sides). Tie: through the hole, round the plate edge
#   (y 22) and the bundle, which lies against the plate's front face INSIDE the column between the uprights (x -40..-30, y 24..48, 24 x 10).
#   Heights 300 / 590 / 880 kept; the top one 1150 -> 1130 (the e-stop bracket flange sits on the same back face from z 1160).
#   The C7 trough M3 nut pocket is gone with the side clips (hand-off to the column / enclosure owner).
CLIP_C7_NUT = None
CABLE_CLIPS2 = None
TIE_HOLDERS = dict(z=(300.0, 590.0, 880.0, 1130.0), t=5.0, y=(22.0, 100.0), h=44.0, screw_y=80.0, screw_dz=(-12.0, 12.0), hole_y=50.0, hole_d=6.0,
                   bundle=dict(x=(-40.0, -30.0), y=(24.0, 48.0), z=(275.0, 1150.0)), tie=(4.8, 1.3), fillet=3.0)   # dz +1.5 (coordinator + column owner 2026-12-02 ~17:45): at dz 0 the M3 shank cut 0.44 into the clip's own M8 head at (20, z - 7.5); now 0.5 clear, 1.6 wall to the M8 hole
ESTOP_RING_PRINT = dict(od=48.0, t=1.0)   # 2026-11-28 user: printed yellow PETG ring replaces the uxcell B07FKSWSB4; slim (4 mm of yellow round the d40 head), same 1.0 thickness so the panel-nut stack (4.75 + 1.0 <= 6) is unchanged; flat print, no supports
COAX_SADDLES = dict(z=(1232.0, 1270.0), x=(-51.0, -45.0), y=113.0, od=4.95, arm_x0=-55.2, slot=None, screw=dict(y=94.5, cheek_t=5.0, leg_t=4.0, leg_dz=11.5, lid_t=4.5, nut_depth=4.3, tongue=(4.0, 1.5), dz=(-6.0, 6.0), cheek_dz=11.5))   # rev 5.3c (cover audit, user rule: every cover >= 2 fastener points): 2 x M3 per lid at z -+6 (was 1 at dz 0); lid leg + cradle cheek z -+5 / -+6 -> -+11.5 (saddle 1 bottom z 1220.5, 2.3 over the free-face limit 1218.2)   # rev 5.2n: 2 printed saddles hooked on the e-stop bracket flange's +Y edge (y 100), ABOVE the upright / cap flange (z > 1218.2, where the flange's +x face is free); each held by 1 zip tie that passes through a laser slot in the flange (slot y 93..96, 5.4 tall, round ends) and the saddle cheek, and loops round both coax: positive retention in y and z, no screw (the side face above z 1175 is taken by the cap flange + column_v2 C4)   # rev 5.2o (column_v2): coax seats 1 mm toward +x and the arm end trimmed, so the tie strap clears the C3 bezel (x -58, z >= 1240) by >= 2.8 (was 1.4); tie heads on the +x run
#   rev 5.2x (2026-12-02, DFA S24, user screws-only rule): the zip tie is GONE. Each saddle = a printed CRADLE (cheek on the flange -x face + block over
#   the flange edge with the lower half seats) + a printed LID (bar with the upper half seats + a leg down the flange +x face, tongue in a cradle groove
#   = no relative z / rotation). ONE M3x16 ISO 4762 from the lid-leg side (x -36, reached from +x over the cap) through leg 4.0 + flange 4.75 + 0.7 cheek
#   wall into a DIN 985 M3 in a hex pocket (4.3 deep) in the cheek: closed d5.25 bores round each LMR-195 (od 4.95). Flange laser slot -> round d3.4 at y 94.5.
#   arm_x0 -55.2 = the old tie's outer edge (C3 bezel x -58: 2.8 as before); lid top y 117.5 (old tie 116.9); leg z +-5 (C4 +Y top z 1225: 2.0 under saddle 1).
SLIDERS = True   # rev 5.2h (user): numbered printed T-slot sliders (sliders.py): every T-nut row on the lift + the arm's J1 rows
BAG = dict(m=11.0, dx=320.0)   # rev 5.2l (arm agent, cad/arm/out/bag): both arms hold an 11 kg trash bag ~320 mm ahead of J1, top of travel
# rev 5.2m (foot hold-down with the 13.59 kg arms; coordinator-approved SCS-only fix, OSH Cut .375 rejected: no second vendor):
#   ONE nested A36 .250 inner angle per side bracket (same part both sides), in the bracket's outside corner: vertical leg on the bracket's vertical
#   leg (held by the dz-40 T-nut row), horizontal leg on the bracket's horizontal leg (held by the 3 plate M8). Two angles in parallel at the root.
FB_INNER = dict(h=62.0, rows=(40.0,), t=4.75)   # rev 5.3b (SCS 5.3a quote: Deformation Warning, plate-M8 holes 16.1 from the bend centreline < die/2 20 in .250): A36 .250 -> .187 (die 25: 17.4 >= 12.5); foot leg margins re-run in CALCS

# ---- rev 5.2x (2026-12-02, lift owner session 3c)
# Top bumper (coordinator: screws-only; stud bumpers too soft for the 1.2 mm switch trip): printed PETG stop block (x 60..86, y 0..16, 20 tall = the BF12
#   underside plane, so ZC_STOP_HI is unchanged) hung under a cap-nose EXTENSION (x 58..87, y -10.1..18, the nose used to end at y -10.1), the PU 90A pad
#   under it; both held by 2 x M3x35 ISO 4762 from the cap top + DIN 125-A M3 washer + DIN 985 M3 under the pad at x 81 (washer edge 2.75 in front of the
#   plate-edge strip x 70..74.75). Plate-edge contact 4.75 x 16 = 76 mm2 (was 4.75 x 9 under BF12). Bottom pad on BK12 stays bonded (named exception).
# rev 5.3c (user 2026-12-03: 'a 3dp part on the top ... counterbore screws through the bottom with nuts on the top. again no pad, only the 3dp part'):
#   NO PU pad. The printed block (PA12-CF, 100 % infill) is 3.2 longer (20 -> 23.2: underside = the old pad face, so ZC_STOP_HI is unchanged) and the carriage
#   plate's top edge lands on it directly. 2 x M3x20 ISO 7380 BHCS UP from the block underside in d6.5 x 13.5 counterbores (heads 11.85 above the
#   underside, outside the plate-edge strip x 70..74.75), through the block + cap, DIN 125-A + DIN 985 on the cap top. Block in compression; the screws only locate.
TOP_STOP = dict(x=(60.0, 86.0), y=(1.0, 17.0), screws=((81.0, 5.0), (81.0, 13.0)),   # rev 5.3c (D42): block + screws +1 in y: 2.1 to the BF12 body (was 1.1)
                nose=(58.0, 87.0, 18.0), washer=0.5, cbore=(6.5, 13.5), solid=True)
# Gusset nut keeper (DFA M2): printed PETG ladder per side on the carriage-flange INNER face, 6 hex pockets (AF 13 + 0.3, 8.5 deep, nyloc 8.0) + a 2.0 back
#   wall with d9.0 for the screw tip: the 6 DIN 985 M8 sit in it, one key from outside, no spanner in the channel. Same part both sides (flipped).
# rev 5.2z (column owner volume scan + coordinator 2026-12-02 night): the 5.2x ladder (rungs x 101.75..156.75, rear bar to x 111.25) swept through the FIXED
#   column front panel C8a (x 111..114, |y| <= 112.25) over the whole travel, 929.5 mm3 per side. Now 2 separate bars per side, NO rungs. Hex FLATS toward
#   +-x; the +x flat is OPEN (a closed wall there could only be 1.1 thick; coordinator: nut walls >= 2): the bar ends at the flat plane x0 + af / 2
#   (rear bar x 93.1..108.4 = 2.6 behind C8a's rear face). The opening is one flat wide (7.68 < AF 13), so the nut cannot leave through it; every wall
#   left is >= wall_x 2.0. HANDED (open side toward +x on both sides): keeper_L x 2 (+Y), keeper_R x 2 (-Y, mirror). A wrong-hand bar would reach
#   x0 + 8.65 = 110.4, still 0.6 behind C8a. x_keepout = the checked limit for the rear bar's front edge.
# rev 5.3e-b (USER 2026-12-11 "Yes, both"; FREEZE_REGISTER; assembly-simplify b1): LOCATING LIP. The bar's top end runs up the flange inner face to the
#   flange top edge (HORN_TOP; the gusset top is flush with it over the whole flange, x <= CARR_FL_X1), a cap rests on the flange top edge (this sets the
#   pocket height), bridges the gusset top with gus_clear of air (the gusset edge may stand proud of the flange edge), and a short lip hangs down the gusset
#   OUTER face with gap_y of play. The bar then sits on the flange by its own weight, nuts in, while its 3 screws start: no hand in the channel. The lip
#   only locates; the 3 M8 hold the bar as before. No change to the gusset, the flange, any hole, screw or nut position. Same x range as the bar, so the
#   C8a keep-out (x_keepout) is unchanged. Print with the -x wall on the bed (the lip profile is constant along x: no support).
GUS_KEEPER = dict(pocket=8.5, wall=2.0, wall_x=2.0, end_z=9.5, af=13.3, x_keepout=109.5,
                  lip=dict(cap=3.0, gus_clear=1.0, gap_y=0.5, lip=2.4, drop=4.0, plain=((1, 0),)))
# rev 5.3e-c (Astra review 2026-12-11, verified in electrical/carriage/carriage_fit.py l.89-92, l.441): the +Y REAR bar (side +1, col 0) gets NO lip. The
#   chain cables lie on the +Y flange / gusset top edge over x 62..125 (24 V quad d10 at y 121.4, dz -9.5; Ethernet d7 at y 130, dz -11) and their cable
#   tie passes the d4.2 hole at (x 95, dz -21.5): the neck would block the hole and the cap would sit in the cables. That one bar keeps its 5.2z shape
#   (held by hand or tape while its screws start). Also: the hook of the front bars stops at the start of the gusset top ramp (x 162.0; the bar ends at
#   163.4), so the lip engages the full 4.0 everywhere it exists.
# Arm bolt-on module (coordinator 2026-12-02 ~16:00, arm module owner): 2 robot-side 6061 L-brackets AB-F / AB-R per arm (THEIR parts, web 9.53 on the
#   crossbar FRONT / REAR face), each 2 x M8x22 ISO 4762 + DIN 125-A M8 (1.6) into 40-3915 roll-in nuts in the face slot (dz -20) at |y| = J1 +- 40 =
#   198 / 278: 8 nuts per robot, rolled in from the face (no slider). Replaces the top-slot J1 rows Q / R (|y| 174.5 / 301.5, deleted in sliders.ARM_J1).
#   Stack 9.53 + 1.6 = 11.13 -> tip 10.87 below the face (window 8.9..11.8). Rear slot: carriage_v2 bridge y +-30 and the bar-connector tongues |y| 60..110 are clear.
ARM_MODULE_AB = dict(t=9.53, washer=1.6, y=(-278.0, -198.0, 198.0, 278.0), dz=-20.0)
