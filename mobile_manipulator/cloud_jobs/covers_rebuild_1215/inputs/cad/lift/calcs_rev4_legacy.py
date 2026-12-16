"""Engineering calculations for the lift module, rev 2 (two uprights). python calcs.py -> CALCS.md
Numbers come from params_lift.py and out/checks.json (geometry checks on the real solids)."""
import json
import math
import os

import params_lift as P
import assembly as A
import fab as F

L = []
def w(s=''):
    L.append(s)

E, G_AL, g = P.E_AL, 26000.0, P.G
chk = json.load(open(os.path.join(P.HERE, 'out', 'checks.json'))) if os.path.exists(os.path.join(P.HERE, 'out', 'checks.json')) else None

m_arms = 2 * (P.ARM_MASS + P.PAYLOAD + P.RECEIVER_MASS)
m_carr = chk['mass']['mid']['moving'] if chk else 4.2
W = (m_arms + m_carr) * g
M_P = P.M_PITCH * 1e3
s_blk = P.BLOCK_DZ
K_BLOCK = 1.4e5        # N/mm per HGH15CA block, ASSUMED (no rigidity table in G99TE25; ~0.7 x the HG20 class figure)
K_TNUT_AX = 5.0e4      # N/mm ASSUMED
# foot = side bracket: horizontal leg as a cantilever from the bend to each M8 (effective width 50 mm per screw), upright end resting on the plate
FB_A = P.FB_BOLT_DY - P.SHEET[P.T_FB]['ri'] / 2
K_FB_BOLT = 3 * E * (50.0 * P.T_FB**3 / 12) / FB_A**3                       # N/mm per plate screw
FB_LEV = [P.XF - x for x in P.FB_BOLT_X if x < P.XF - 5]                     # screws behind the tipping edge (upright front face), forward tip
FB_LEV_BACK = [x - P.XB for x in P.FB_BOLT_X if x > P.XB + 5]                # backward tip: pivot on the upright back edge
K_FOOT_Y_REV3 = K_FB_BOLT * sum(l * l for l in FB_LEV)                      # rev 3 bracket alone (hand value; reviewer FE 1.96e8)
# rev 3e (COLUMN_X-relative foot, side bracket leg ends at FB_SIDE_X_MAX): the reviewer's option-B FE figures are SCALED by the lever model:
# pitch by sum(l^2) of the hold-downs behind the tipping edge (forward) / ahead of the back edge (backward), lean by the leg length.
_ea_r = P.XF - (P.XB - P.EA_T - P.EA_BOLT); _ea_f = (P.XF + P.EA_T + P.EA_BOLT) - P.XB
_REF_F = [100.0, 50.0, 109.75]; _REF_B = [30.0, 90.0, 109.75]                     # rev 3b levers (COLUMN_X -128/-140 pattern): side rear, side mid, rear angle / side mid, side front, front angle
_NEW_F = [P.XF - x for x in P.FB_BOLT_X if x < P.XF - 5] + [_ea_r]
_NEW_B = [x - P.XB for x in P.FB_BOLT_X if x > P.XB + 5] + [_ea_f]
SC_FOOT_F = sum(l * l for l in _NEW_F) / sum(l * l for l in _REF_F)
SC_FOOT_B = sum(l * l for l in _NEW_B) / sum(l * l for l in _REF_B)
SC_FOOT_X = (P.FB_X1 - P.FB_X0) / 133.0
K_FOOT_Y_REF = 1.8e9
_lv_all = [P.XF - x for x in P.FB_BOLT_X if x < P.XF - 5] + [_ea_r]
K_FOOT_Y = 1.96e8 * (P.E_ST / P.E_AL) * (P.FB_X1 - P.FB_X0) / 133.0 * sum(l * l for l in _lv_all) / (100.0 ** 2 + 50.0 ** 2)   # rev 4 steel foot, ESTIMATE (2.3)
K_FOOT_X_IN, K_FOOT_X_OUT = 1.4e8 * (P.E_ST / P.E_AL) * SC_FOOT_X, 2.1e7 * (P.E_ST / P.E_AL) * SC_FOOT_X   # rev 3 bracket-alone FE (lean in / out) x steel x leg length; end angles not credited
K_FOOT_X = K_FOOT_X_IN
RACK_FACTOR = 0.7 * (12 + 8)        # one post built in; the one leaning out sits on a 9.8e7 N.mm/rad foot against its own 4EI/L = 3.2e7 -> taken as 2/3 of the way from pinned (3) to built-in (12), ASSUMED; x 0.7 for ties
YIELD_5052 = 193.0                # MPa, 5052-H32
K_SOLE_Y = 1.14e9                   # rev 2c sole plate, for the comparison
F_PRE6, F_PRE8, MU = 5000.0, 12000.0, 0.15
Z_FOOT = P.PLATE_TOP_Z
Z_CARR = lambda zt: zt + (P.BLOCK_Z[0] + P.BLOCK_Z[1]) / 2          # mid-height of the four blocks
ARM_Z = P.SHOULDER_ABOVE_BAR - (P.BLOCK_Z[0] + P.BLOCK_Z[1]) / 2     # shoulder above the block mid-height


# ------------------------------------------------------------------ rev 5: gusset (side flange) as a tapered in-plane cantilever
_G = F.gusset_pts(); _GW = F.gusset_window()
def _seg_z(poly, x):
    """vertical extent [z0, z1] of a convex polygon (x, z) at abscissa x (None if outside)"""
    zs = []
    n = len(poly)
    for i in range(n):
        (x1, z1), (x2, z2) = poly[i], poly[(i + 1) % n]
        if (x1 - x) * (x2 - x) <= 0 and x1 != x2: zs.append(z1 + (x - x1) * (z2 - z1) / (x2 - x1))
    return (min(zs), max(zs)) if zs else None
def gusset_section(x):
    """one flange's in-plane section at x: list of solid strips (z0, z1); returns (I, z_top_fibre, z_bot_fibre, strips)"""
    zt = P.HORN_TOP if x < P.BAR_X0 - 0.3 else P.SEAT_Z - P.T_CARR - P.SHEET[P.T_CARR]['ri']
    A_, B_ = _G['A'], _G['B']
    zb = P.WEB_BOT if x <= A_[0] else (A_[1] + (min(x, B_[0]) - A_[0]) * (B_[1] - A_[1]) / (B_[0] - A_[0]))
    strips = [(zb, zt)]
    wz = _seg_z([(float(a), float(b)) for a, b in _GW], x)
    if wz: strips = [(zb, wz[0]), (wz[1], zt)]
    t = P.T_CARR; Aa = sum((b - a) * t for a, b in strips); zc = sum((b - a) * t * (a + b) / 2 for a, b in strips) / Aa
    I = sum(t * (b - a) ** 3 / 12 + (b - a) * t * ((a + b) / 2 - zc) ** 2 for a, b in strips)
    return I, zt - zc, zc - zb, strips, zc
def gusset_case(Mj, Fj, n=400):
    """per FLANGE: couple Mj (N.mm) + down force Fj (N) at J1 (CROSSBAR_X). Rotation of the seat about Y (rad), peak bending stress (MPa) and where,
    bottom-chord compression (MPa) and the window-chord strip length for buckling."""
    xa, xs = _G['xa'], P.CROSSBAR_X
    th = 0.0; smax = (0.0, None); dx = (xs - xa) / n
    for i in range(n):
        x = xa + (i + 0.5) * dx
        I, ct, cb, st, zc = gusset_section(x)
        M = Mj + Fj * (xs - x)
        th += M / (E * I) * dx
        s_ = M * max(ct, cb) / I
        if s_ > smax[0]: smax = (s_, x)
    return th, smax
def gusset_buckling(sig_comp):
    """bottom chord of the window (strip GUSSET['web'] wide, t thick) between the window's two lower corners, buckling out of plane, ends fixed-ish (K 0.7)"""
    (x1, z1), (x2, z2) = _GW[0], _GW[1]
    Lc_ = math.hypot(x2 - x1, z2 - z1) + 2 * P.GUSSET['web']
    r_ = P.T_CARR / math.sqrt(12); lam = 0.7 * Lc_ / r_; s_cr = math.pi ** 2 * E / lam ** 2
    s_cr = min(s_cr, YIELD_5052) if s_cr < YIELD_5052 / 2 else YIELD_5052 * (1 - YIELD_5052 / (4 * s_cr))   # Johnson parabola above Sy/2
    return Lc_, lam, s_cr

w('# Lift module rev 2 (two uprights) - calculations')
w()
w('Generated by `cad/lift/calcs.py` from `params_lift.py` and `out/checks.json`. Units mm, N, N.m, kg. ASSUMED / UNVERIFIED inputs are the ones to attack first; they are repeated in OPEN_ISSUES.md.')
w()
w('## 0. Inputs')
w()
w('| Input | Value | Source |')
w('|---|---|---|')
w(f'| Lift plane, uprights | x = {P.COLUMN_X:.0f}, y = +-{P.UPRIGHT_Y:.0f} -> rail spacing {2*P.UPRIGHT_Y:.0f} | cad/params.py (base rev 4, four wheels, 640 x 800) |')
w(f'| Per-arm loads at J1 (on the bar top, incl. the JB; reach + 4 kg design case) | reach + 3 kg: {P.ARM_DOWN} N, {P.ARM_FWD_M} N.m tilt in any azimuth; 2 kg spec: {P.ARM_SPEC[0]} N, {P.ARM_SPEC[1]} N.m; 6 kg near: {P.ARM_NEAR[0]} N, {P.ARM_NEAR[1]} N.m; 3 g crash: {P.ARM_CRASH_F} N, {P.ARM_CRASH_M} N.m; side knock: {P.ARM_YAW} N.m yaw | cad/arm/LIFT_INTERFACE.md **rev 6** L3: J1 at (CROSSBAR_X, +-{P.J1_Y:.0f}), {P.J1_INSET:.0f} mm inside the bar end |')
w(f'| Case A: pitch moment at the rail blocks | 2 x {P.ARM_FWD_M:.0f} + 2 x {P.ARM_DOWN:.0f} N x {P.CROSSBAR_X - P.RAIL_BALL_X:.1f} mm = **{P.M_PITCH:.1f} N.m** | J1 axes are {P.CROSSBAR_X - P.RAIL_BALL_X:.1f} mm ahead of the rail ball plane |')
w(f'| Mass on the crossbar | 2 x ({P.ARM_MASS} + {P.PAYLOAD} design payload + {P.RECEIVER_MASS} receiver, deleted in rev 6) = {m_arms:.1f} kg (spec payload {P.PAYLOAD_SPEC} kg level at full reach; 3 kg tool-down / near is the design case); moving lift parts {m_carr:.2f} kg | cad/params.py; CAD |')
w(f'| Shoulder above the crossbar top | {P.SHOULDER_ABOVE_BAR:.1f} mm | cad/arm/LIFT_INTERFACE.md |')
w(f'| Uprights: 4080 light series | I strong {P.UPR_I_PITCH:.3g}, weak {P.UPR_I_SIDE:.3g} mm4, {P.UPR_KGM} kg/m (standard 4080: {P.I_4080_STRONG:.3g} / {P.I_4080_WEAK:.3g}, {P.KGM_4080}) | UNVERIFIED catalogue-class values |')
w(f'| HGH15CA | C {P.HG["C"]/1e3} kN, C0 {P.HG["C0"]/1e3} kN, MR/MP/MY {P.HG["MR"]:.0f}/{P.HG["MP"]:.0f}/{P.HG["MY"]:.0f} N.m, 0.18 kg; rail 1.45 kg/m | HIWIN G99TE25 p.41 |')
w(f'| Block stiffness | {K_BLOCK/1e3:.0f} N/um | ASSUMED |')
w(f'| Foot joint (rev 3b, per upright) | {K_FOOT_Y:.1e} N.mm/rad about Y, {K_FOOT_X_IN:.1e} / {K_FOOT_X_OUT:.1e} about X (leaning in / out) | reviewer FE option B, section 2.3 |')
w(f'| Base compliance at the lift foot | pitch {P.BASE_COMPLIANCE["pitch"]}, roll {P.BASE_COMPLIANCE["roll"]} mrad/N.m | base FE at COLUMN_X -100: rigid base, flat {P.PLATE_T} mm steel plate, NO stiffener angles or tie-in; roller stiffness not included (test T1) |')
w(f'| Base plate under the lift | mild steel {P.PLATE_T} mm, top z {P.PLATE_TOP_Z:.0f}; all lift threads in it M8, tapped by us / a shop | cad/params.py PLATE_MATERIAL |')
w(f'| SFU1610, BK12, motor | as rev 1 (Sorotec / TBI / StepperOnline) | vendor_models |')
w()

# ------------------------------------------------------------------ 1
w('## 1. Travel, stack-up, clearances (CAD)')
w()
w(f'- Crossbar top {P.Z_MIN:.0f} -> {P.Z_MAX:.0f} = **shoulder axis {P.Z_MIN + P.SHOULDER_ABOVE_BAR:.0f} -> {P.Z_MAX + P.SHOULDER_ABOVE_BAR:.0f} mm**, stroke {P.STROKE:.0f}. Hard stops {P.END_CLEAR:.0f} mm beyond each end: carriage plate edge on the BK12 body (bottom) and on the BF12 body (top), both on the screw line.')
w(f'- Motor hangs through the base plate: face z {P.Z_MOTOR_FACE:.1f}, bottom z **{P.Z_MOTOR_BOTTOM:.1f}** (limit {P.MOTOR_MIN_Z:.0f}). Stack from the floor: {P.Z_MOTOR_BOTTOM:.0f} clearance + 146 motor + 25 shaft/gap + 54 screw end + 13.5 to the BK12 top face + {P.END_CLEAR:.0f} stop gap + {-P.NOTCH_Z:.1f} plate edge to bar top + {P.SHOULDER_ABOVE_BAR:.0f} to the shoulder.')
w(f'- **How low can the bottom of travel go:** shoulder {P.SHOULDER_MIN_POSSIBLE:.0f} mm with the motor at the 30 mm floor limit (5 mm lower than built). Every further mm must come out of the {P.SHOULDER_ABOVE_BAR:.0f} mm turret offset (arm agent) or the {-P.NOTCH_Z:.1f} mm between the nut and the bar top (the nut housing sits below the bar so its screws stay reachable; putting it behind the bar would give about 40 mm).')
w(f'- Uprights z {P.COL_Z0:.0f}..{P.COL_Z1:.0f}: **length {P.COL_L:.0f} mm, top of the lift {P.TOP_Z:.0f} mm** (rev 1: 1530 / 1585). Rails z {P.RAIL_Z0:.1f}..{P.RAIL_Z1:.1f}; block bodies keep {P.RAIL_END_MARGIN:.0f} mm of rail at the stroke ends, {P.RAIL_END_MARGIN - P.END_CLEAR:.0f} mm at the hard stops.')
w(f'- Screw: thread {P.Z_THREAD0:.1f}..{P.Z_THREAD1:.1f}, BK12 centre {P.Z_BK:.1f}, BF12 centre {P.Z_BF:.1f}; BK12 face to BF12 face {P.GAP_BK_BF:.1f} = stroke + {P.WEB_TOP - P.NOTCH_Z:.1f} (plate edge to edge) + 2 x {P.END_CLEAR:.0f}.')
if chk:
    bad = [r for r in chk['interference'] if not r['allowed']]
    w(f'- Interference sweep at 5 positions (both hard stops, min, mid, max), all part pairs + the base plate with its cut-out: **{len(bad)} clashes**; {len(chk["interference"]) - len(bad)} overlaps are modelling conventions (switch roller drawn free against the cam, chain-end screw heads inside the chain envelope, journals inside the bearing models).')
    for r in bad:
        w(f'  - CLASH {r}')
    w()
    w('| Pair (moving vs fixed) | min gap mm | where |')
    w('|---|---|---|')
    for k, v in sorted(chk['clearances'].items(), key=lambda kv: kv[1][0])[:18]:
        w(f'| {k.replace(" | ", " vs ")} | {v[0]:.2f} | {v[1]} |')
w()

# ------------------------------------------------------------------ 2
w('## 2. Strength')
w()
w('### 2.1 Rails and blocks: HGR15 x 2, two blocks per rail')
Fp = M_P / s_blk / 2
M_roll = P.M_ROLL * 1e3 + W * abs(P.SCREW_Y)
Fr = M_roll / s_blk / 2
Feq = Fp + Fr
w(f'- Pitch {P.M_PITCH:.0f} N.m: couple on the {s_blk:.0f} mm block spacing, shared by 2 rails -> {Fp:.0f} N per block normal to the rail.')
w(f'- Roll {P.M_ROLL:.0f} N.m (one arm sideways) + screw offset {W:.0f} N x {abs(P.SCREW_Y):.1f} mm: lateral couple on the same spacing -> {Fr:.0f} N per block. (The two rails being {2*P.UPRIGHT_Y:.0f} apart does not help against roll: blocks carry no vertical force. It helps against twist about Z: +-M/{2*P.UPRIGHT_Y:.0f}.)')
w(f'- Worst block {Feq:.0f} N: static safety C0/F = {P.HG["C0"]/Feq:.0f}; life (C/F)^3 x 50 km = {(P.HG["C"]/Feq)**3*50:.0f} km.')
w(f'- **Why two blocks per rail:** with one block per rail each block would take {P.M_PITCH/2:.0f} N.m as a pitch moment on a 39 mm ball track: MP = {P.HG["MP"]:.0f} N.m static ({P.HG["MP"]/(P.M_PITCH/2):.1f} x) and the carriage would rotate about 2 mrad (k L^2/12 per block) instead of {1e6/(K_BLOCK*s_blk**2)*P.M_PITCH:.2f}.')
w(f'- **HGR15 instead of HGR20:** four HGH15CA carry the load {P.HG["C0"]/Feq:.0f} x over; versus four HGH20CA + two HGR20 rails they save {(2.21-1.45)*2*P.RAIL_L/1e3 + 4*0.12:.1f} kg, most of it high up, and a few dollars.')
n_used = len(A.B.rail_hole_z(used_only=True))
F_scr = Fp
I_rail = 0.7 * P.RAIL_W * P.RAIL_H**3 / 12
d_rail = F_scr * (P.RAIL_PITCH * P.RAIL_SCREW_EVERY)**3 / (192 * P.E_ST * I_rail)
w(f'- **Rail screws: every second hole** ({n_used} of 20 per rail, 120 mm apart, M4 x 20 into T-nuts). A block pulls {F_scr:.0f} N off the rail at most; one M4 at ~2 kN preload holds that {2000/F_scr:.1f} x on its own, and the rail spanning 120 mm between screws bends {d_rail*1e3:.1f} um under it. Using every hole would double the T-nut work for nothing.')
w()
w('### 2.2 Ball screw')
d = P.SCREW_ROOT_D; I_s = math.pi * d**4 / 64; A_s = math.pi * d**2 / 4
def screw_numbers(Lu):
    Pcr = 2.05 * math.pi**2 * P.E_ST * I_s / Lu**2
    ncr = 60 * 3.927**2 / (2 * math.pi * (Lu/1e3)**2) * math.sqrt(P.E_ST*1e6 * (I_s*1e-12) / (7850 * A_s*1e-6))
    return Pcr, ncr
Lu = P.GAP_BK_BF
Pcr, ncr = screw_numbers(Lu)
stall = 2*math.pi*P.MOT_HOLD*0.9/(P.LEAD/1e3)
m_near = 2 * (P.ARM_MASS + P.RECEIVER_MASS + 6.0)                 # F38: 6 kg per arm near the body (ARM_NEAR)
W_drive = max(W, (m_near + m_carr) * g)
T_lift = W_drive * P.LEAD / (2 * math.pi * 0.9) / 1e3
T_back = W_drive * P.LEAD * 0.9 / (2 * math.pi) / 1e3
v5 = P.STROKE / 5
w(f'- Axial load: 3 kg per arm at reach W = ({m_arms:.1f} + {m_carr:.2f}) x 9.81 = {W:.0f} N; **6 kg per arm near the body (F38) {m_near:.1f} + {m_carr:.2f} kg -> {W_drive:.0f} N, used for drive and brake sizing.** Unsupported length {Lu:.1f} mm, root dia {d} (UNVERIFIED).')
w(f'- Critical speed (fixed-supported): **{ncr:.0f} rpm**, 80 % = {0.8*ncr:.0f}. Full stroke in 5 s = {v5:.0f} mm/s = {v5/P.LEAD*60:.0f} rpm -> {0.8*ncr/(v5/P.LEAD*60):.2f} x; in 7 s -> {0.8*ncr/(P.STROKE/7/P.LEAD*60):.2f} x.')
w(f'- Buckling (compression, fixed-supported): Pcr = {Pcr:.0f} N -> {Pcr/W:.0f} x on W, {Pcr/stall:.1f} x on motor stall thrust ({stall:.0f} N).')
w(f'- Torque to lift {W_drive:.0f} N: {T_lift:.2f} N.m of {P.MOT_HOLD} N.m holding; brake {P.MOT_BRAKE} N.m vs back-drive {T_back:.2f} N.m -> {P.MOT_BRAKE/T_back:.1f} x.')
ncr_pp = ncr * (math.pi / 3.927) ** 2
v_cap = P.V_MAX
w(f'- **Critical speed vs end fixity (F08).** BK12 sits on a 9.5 mm plate held by T-nut friction (plus the positive stop of 2.5) on a light extrusion: it may act nearer pinned than fixed. Fixed-supported (lambda 3.927): {ncr:.0f} rpm; pinned-pinned (lambda pi): **{ncr_pp:.0f} rpm**. Worst case is with the nut at an end (whole span free).')
w(f'- **Speed cap `SCREW_RPM_MAX` = {P.SCREW_RPM_MAX:.0f} rpm, set in the DRIVER** (max-speed parameter of the closed-loop driver, not only in the host) = {v_cap:.0f} mm/s, **full stroke {P.STROKE/v_cap:.1f} s** (user accepted 5-7 s).')
w('')
w('| End fixity | critical rpm | 80 % limit | margin of the 900 rpm cap on the 80 % limit | margin on critical | 1200 rpm (5 s stroke) on the 80 % limit |')
w('|---|---|---|---|---|---|')
for nm_, n_ in (('fixed (BK12) - supported (BF12)', ncr), ('pinned - pinned (BK12 plate soft)', ncr_pp)):
    w(f'| {nm_} | {n_:.0f} | {0.8*n_:.0f} | **{0.8*n_/P.SCREW_RPM_MAX:.2f}** | {n_/P.SCREW_RPM_MAX:.2f} | {0.8*n_/1200:.2f} |')
w('')
w(f'- Bench test before fitting the arms: full strokes at 900, 1000 and 1100 rpm, watch and listen for whip with the nut at each end; keep 900 rpm unless 1100 is quiet.')
w()
LEVER_SH = P.Z_MAX + P.SHOULDER_ABOVE_BAR - Z_FOOT
w('### 2.3 Foot rev 4 (part-count pass): steel side bracket + steel end angles; no clamp bars, cross-bolts, rear bars or link plates')
w()
w(f'Per upright: one **mild steel .250 side bracket** (vertical leg on the outer face, {len(F.foot_tnut_pts(1))} x M6 T-nuts; horizontal leg on the plate, 3 x M8x16 into the plate) and two **mild steel .250 end angles** (back and front face, 3 x M6 T-nuts each, 1 x M8x16 into the plate each). The base deleted its stiffener angles (rigid base, flat plate: {P.BASE_COMPLIANCE["pitch"]} / {P.BASE_COMPLIANCE["roll"]} mrad/N.m), so the link plates and the shared M8 went with them. Locating (rev 4b, R04): no pins; the 10 x M8 in d9 bracket holes locate the lift to +-0.5 mm (+ laser +-0.13), enough for its 4.0 mm nearest gap.')
w()
levs = dict(side_rear=P.XF - P.FB_BOLT_X[0], side_mid=P.XF - P.FB_BOLT_X[1], rear_angle=P.XF - F.end_angle_bolt(1, False)[0])
if P.XF - P.FB_BOLT_X[2] > 5.0:
    levs['side_front'] = P.XF - P.FB_BOLT_X[2]
levs_b = dict(side_mid=P.FB_BOLT_X[1] - P.XB, side_front=P.FB_BOLT_X[2] - P.XB, front_angle=F.end_angle_bolt(1, True)[0] - P.XB)
def forces(M, lv, loose=None):
    act = {k: v for k, v in lv.items() if k != loose}
    s2 = sum(v * v for v in act.values())
    return {k: M * v / s2 for k, v in act.items()}
_KE = (2 * (P.ARM_MASS + P.PAYLOAD + P.RECEIVER_MASS) + 4.4) / (2 * (8.26 + 3.0 + 0.66) + 4.3)          # e-stop moment scales with the mass on the carriage (rev 3.1 basis 159 N.m)
_KC = (2 * P.ARM_CRASH_M + 2 * P.ARM_CRASH_F * 0.108) / (2 * 132.0 + 2 * 324.0 * 0.108)                     # crash scales with the arm's crash loads (rev 3.1 basis 167 N.m)
CASES = [('A static', P.M_PITCH * 1e3 / 2), ('100 N push on one shoulder + A', 99e3 + P.M_PITCH * 1e3 / 2), ('e-stop 4 m/s2, full height, arms forward', 159e3 * _KE), ('3 g crash', 167e3 * _KC)]
YS = 250.0                                            # A36 / HRPO mild steel yield, MPa
FE_CAL = 1.16                                         # reviewer FE / hand formula for the bracket leg (rev 3: 105 MPa FE vs 90.7 hand)
a_ea = P.EA_BOLT - P.EA_RI                            # angle foot: bend tangent -> screw, no clamp bar
n_side = len(F.foot_tnut_pts(1)); n_ea = len(P.EA_TNUT_Z)
def margins(M, lv, loose=None):
    f = forces(M, lv, loose)
    sides = [v for k, v in f.items() if k.startswith('side')]
    fs = max(sides) if sides else 0.0
    sig_leg = FE_CAL * 6 * fs * FB_A / (50.0 * P.T_FB ** 2)
    fa = max([v for k, v in f.items() if k.endswith('angle')] or [0.0])
    sig_ea = 6 * fa * a_ea / (P.EA_W * P.EA_T ** 2)
    fric_side = n_side * MU * F_PRE6; fric_ea = n_ea * MU * F_PRE6
    m = dict(M8=F_PRE8 / max(f.values()), leg=YS / sig_leg if sig_leg else float('inf'), angle=YS / sig_ea if sig_ea else float('inf'),
             slip_side=fric_side / sum(sides) if sides else float('inf'), slip_angle=fric_ea / fa if fa else float('inf'))
    return f, m
w('| Case (N.m per upright) | max M8 N (x on preload) | side leg yield | end angle yield | side joint slip | end angle slip | minimum |')
w('|---|---|---|---|---|---|---|')
fm = lambda v: 'n/a' if v == float('inf') else f'{v:.1f}'
worst_nom = worst_loose = worst_back = 99.0
for tag, lv, loose in (('', levs, None), (', rear side M8 LOOSE', levs, 'side_rear'), (', rear-angle M8 LOOSE', levs, 'rear_angle'), (', BACKWARD tip', levs_b, None)):
    for nm, M in CASES:
        if loose and nm.startswith(('A', '100')): continue
        f, m = margins(M, lv, loose)
        mn = min(m.values())
        if 'BACK' in tag: worst_back = min(worst_back, mn)
        elif loose: worst_loose = min(worst_loose, mn)
        else: worst_nom = min(worst_nom, mn)
        w(f'| {nm}{tag} ({M/1e3:.0f}) | {max(f.values()):.0f} ({m["M8"]:.1f}) | {fm(m["leg"])} | {fm(m["angle"])} | {fm(m["slip_side"])} | {fm(m["slip_angle"])} | **{mn:.1f}** |')
w()
w(f'- **Lowest margin, everything tight: {worst_nom:.1f}** (target 2.5; rev 3e 3.1). **One hold-down screw loose: {worst_loose:.1f}** (target 1.5; rev 3e 1.8). Backward tip with the same moments (arms folded back, crash): {worst_back:.1f}.')
w(f'- Model: lever model about the upright front edge (forward) / back edge (backward), equal stiffness per hold-down; side-leg stress = {FE_CAL} x hand cantilever (bend -> screw {FB_A:.1f} mm, 50 mm per screw, t {P.T_FB}) calibrated on the reviewer\'s rev 3 FE; angle foot = strip clamped at the bend tangent, lever {a_ea:.1f} mm; slip with M6 T-nuts at 5 kN, mu 0.15 (side joint now friction only: {n_side} x M6). Steel yield {YS:.0f} MPa.')
w(f'- **No positive path through the side joint any more** (the cross-bolts are gone, and with them the only hand-drilled holes): M6 T-nut friction carries it, {n_side} per bracket. A slip shows as a paint-mark shift (step 2d), not a collapse; the M8s into the plate stay positive.')
K_br = 1.96e8 * (P.E_ST / P.E_AL) * (P.FB_X1 - P.FB_X0) / 133.0
s_all = sum(v * v for v in levs.values()); s_br = 100.0 ** 2 + 50.0 ** 2
w(f'- **Stiffness (estimate, FE not re-run):** reviewer rev 3 bracket alone 1.96e8 N.mm/rad x {P.E_ST/P.E_AL:.2f} (steel) x {(P.FB_X1-P.FB_X0)/133.0:.2f} (shorter leg) = {K_br:.2e}, x sum(l2) of all hold-downs / bracket-only = {s_all/s_br:.2f} -> **{K_FOOT_Y:.2e} N.mm/rad per upright** (rev 3e 1.8e9). Lean in / out {K_FOOT_X_IN:.1e} / {K_FOOT_X_OUT:.1e}. The feet add {102e3/(2*K_FOOT_Y)*LEVER_SH:.2f} mm at the shoulder for 102 N.m.')
w()
fb_mass = [r for r in chk['mass']['mid']['rows'] if r[0].startswith(('foot_bracket', 'clamp_bar', 'xbolt_backing', 'end_angle', 'rear_bar', 'link_plate'))] if chk else []
w(f'Foot parts now: 2 side brackets + 4 end angles = 6 pieces, 2 designs (bracket as a mirrored pair), {sum(r[2] for r in fb_mass):.2f} kg; screws 12 x M6 + 12 x M6 + 10 x M8 = 34 (rev 3e: 14 pieces, 7 designs, 38 screws + 4 nuts, 2.6 kg).')
w()
w('### 2.4 Crossbar seat: tab FE (review F02) and the steel seat angle')
SFE = json.load(open(os.path.join(P.HERE, 'out', 'seat_fe.json'))) if os.path.exists(os.path.join(P.HERE, 'out', 'seat_fe.json')) else None
F_tab = M_P / 40.0 / 2 / len(P.SEAT_ROWS_Y)
w(f'- The 4080 bar sits on two seat tabs bent inward off the carriage flanges (4.75 5052, tab top = bar underside). Each tab has four d6.6 holes (two rows, |y| {P.SEAT_ROWS_Y[0]:.0f} / {P.SEAT_ROWS_Y[1]:.0f}) under the bar\'s bottom slots; **8 x M6x30 SHCS** go UP through a flat steel doubler, the steel seat angle and the tab into slide-in T-nuts (M6 is the largest a slot-8 nut takes; the crash needs the preload).')
w(f'- Load: the whole case-A pitch moment {P.M_PITCH:.0f} N.m is taken about the seat (conservative: about the seat centroid only the 2 x stool moment {2*P.ARM_FWD_M:.0f} N.m acts), shared by the two tabs -> +-{F_tab:.0f} N per screw row. E-stop = 1.4 x A; 3 g crash = 2 x {P.ARM_CRASH_M:.0f} N.m + 2 x {P.ARM_CRASH_F:.0f} N x {P.CROSSBAR_X - P.RAIL_BALL_X:.0f} mm, built like M_PITCH.')
if SFE:
    w(f'- **FE** (`seat_fe.py`, Kirchhoff plate, Morley triangles from `cad/base/plate_fe.py`, h = 1 mm): tab + bend + side flange (with its windows) unfolded into one plane, w = 0 on the fold line and on the flange\'s bend to the web, bending carried through both. Variants: **U** screw heads only (bar not in contact: the reviewer\'s hand model), **C** as built and preloaded (both screw contact patches, head radius + t, tied to the rigid bar), **S** with the flat steel strip suggested by the coordinator ({P.SEAT_STRIP["t"]} x {P.SEAT_STRIP["w"]:.0f}, 1.5 mm from the bend tangent), **A** with the steel angle (built). In A the angle\'s corner and vertical leg run beside the aluminium bend down to its 2 x M8, modelled as a laminate (same curvature, non-composite), so the load splits by stiffness; steel stress = aluminium stress x (E t)_steel / (E t)_al.')
    w()
    w('| Case | M per tab N.m | dF per screw N | U screw only, MPa (x yield) | C as built, MPa (x) | S flat strip, MPa (x) | **A angle: 5052 MPa (x)** | A: steel angle MPa (x on its yield) | A: M8 shear N |')
    w('|---|---|---|---|---|---|---|---|---|')
    for nm_, r_ in SFE['cases'].items():
        cell = lambda v: f"{r_[v]['peak']['sigma']:.0f} ({r_[v]['margin']:.2f})"
        w(f"| {nm_} | {r_['A']['M_tab']/1e3:.0f} | {r_['screw_dF']:.0f} | {cell('U')} | {cell('C')} | {cell('S')} | **{cell('A')}** | {r_['A']['steel_angle']:.0f} ({P.SEAT_ANGLE['fy']/r_['A']['steel_angle']:.2f}) | {r_['A']['m8_shear']:.0f} |")
    w()
    if 'roll_split' in SFE:
        rs = SFE['roll_split']['A']; rr = SFE['cases'].get('3 g crash, one arm reaching outboard')
        w(f"- **Arm rev 4, one arm reaching outboard (crash {P.ARM_CRASH_M} N.m about X at J1, 30 mm past the bar end):** the bar ties both seats, so {100 - 100*rs['share_b']:.0f} % of the moment goes as a +-{rs['Fc']:.0f} N couple across the seats ({2*P.TAB_HOLE_Y:.0f} apart) and {100*rs['share_b']:.0f} % ({rs['Mb']/1e3:.1f} N.m) as rotation of the near tab (stiffnesses from unit-load FE runs, bar taken rigid); the near seat also takes {rs['Fv_near']:.0f} N of the arm's crash weight (lever rule)." + (f" Result: 5052 {rr['A']['peak']['sigma']:.0f} MPa ({rr['A']['margin']:.2f} x), steel angle {rr['A']['steel_angle']:.0f} MPa ({250/rr['A']['steel_angle']:.2f} x). Putting the WHOLE moment on one tab instead would give ~920 MPa: the sharing through the bar is what makes it work, so the bar must stay bolted to both seats." if rr else ''))
        w()
    mc = SFE['mesh_check']
    w('Mesh check, case A (peak MPa / bar rotation mrad): ' + '; '.join(f"{k}: " + ', '.join(f"{v} {s[0]:.0f}" + (f"/{s[1]:.3f}" if s[1] else '') for v, s in d.items()) for k, d in mc.items()) + '. U does not converge (the stress at a loaded disk edge grows as the mesh refines): read it as "well over yield". C and S converge to 1 %, A to about 15 % (its peak sits at the end of the laminate band).')
    w()
    cA, cE, cX = SFE['cases']['A static'], SFE['cases']['e-stop 1.4 x A'], SFE['cases']['3 g crash']
    w(f"- **As built the tab yields at case A** (C: {cA['C']['peak']['sigma']:.0f} MPa, at the edge of the clamped patch nearest the bend; the review's 145 MPa hand figure was optimistic). The flat strip helps (S: {cA['S']['peak']['sigma']:.0f} MPa at A) but is only {cE['S']['margin']:.2f} x at the e-stop and yields at the crash ({cX['S']['peak']['sigma']:.0f} MPa): the couple still bends the 4.75 aluminium over the ~8 mm between the strip edge and the fold. Rejected. A 6.35 carriage plate with the strip would reach about {cA['S']['peak']['sigma']*(4.75/6.35)**2*cX['S']['M_tab']/cA['S']['M_tab']:.0f} MPa at the crash (+0.42 kg, every bend rule changes): also rejected.")
    w(f"- **Fix built (rev 4b, review R2 R05): A36 seat angle + flat A36 doubler.** Angle: mild steel A36 .250 (SCS HRP&O), one bend, SCS radius {P.SEAT_ANGLE['ri']} (research A2 table: K .36, die 40, min flange 34.57), horizontal leg under the tab from |y| {P.SEAT_ANGLE['y_in']:.0f}, corner nested inside the carriage bend (outer radius {P.SEAT_ANGLE['ri']+P.SEAT_ANGLE['t']:.2f} vs the plate's 6.35 inside radius: 1.6 mm gap on the diagonal), vertical leg on the flange's inner face, **2 x M8x25 SHCS + nyloc** {P.SEAT_ANGLE['screw_dz']:.0f} mm below the corner. Doubler: flat A36 .375 ({P.SEAT_DOUBLER['t']} mm, laser only, no bend), |y| {P.SEAT_DOUBLER['y_in']:.0f}..{P.SEAT_DOUBLER['y_out']:.1f} under the angle's horizontal leg, clamped by the same 4 seat screws: it spreads the screw pull over the leg right up to the angle's corner, so the seat rows could move to |y| {P.SEAT_ROWS_Y[0]:.0f} / {P.SEAT_ROWS_Y[1]:.0f} and keep **every hole >= die/2 = 20 mm from the angle's bend** (DFM table, section 7). 4130 is dropped: SendCutSend's 4130 page lists bending but warns that stress cracking is common and unavoidable when bending 4130 at .125 and thicker (sendcutsend.com/materials/4130-chromoly), and its 435 MPa is the annealed figure.")
    w(f"- **FE model changed with it (more realistic, more severe):** the clamped part of the stack is now the preload cone round each seat screw (head radius + angle thickness), like variant C, not the whole flat out to the bend tangent. Rev 4a's 4130 angle re-run in this model reaches 350-390 MPa at the crash (h 1.0 / 0.75), i.e. its 1.56 x was optimistic (A36 would be 0.65 x). Rev 4b: 5052 {cA['A']['peak']['sigma']:.0f} / {cE['A']['peak']['sigma']:.0f} / {cX['A']['peak']['sigma']:.0f} MPa (A / e-stop / crash); **steel {cA['A']['steel_angle']:.0f} / {cE['A']['steel_angle']:.0f} / {cX['A']['steel_angle']:.0f} MPa = {250/cA['A']['steel_angle']:.2f} / {250/cE['A']['steel_angle']:.2f} / {250/cX['A']['steel_angle']:.2f} x on the A36 minimum yield**. The crash peak sits at the angle's end corner next to the doubler edge and grows with mesh refinement (h 0.75: about 240 MPa, 1.03 x): read the crash as 'at yield locally, no collapse' (A36 HRP&O typically yields 280-350). Without the doubler (rows moved, angle alone) the crash peak is 490-530 MPa: the doubler is what makes the bend-rule-compliant layout work.")
    w(f"- M8 in the flange: {cA['A']['m8_shear']:.0f} N per screw at A, {cX['A']['m8_shear']:.0f} N at the crash (friction 12 kN x 0.15 = 1.8 kN carries it to the e-stop; at the crash it may slip into bearing: {cX['A']['m8_shear']/(8*P.T_CARR):.0f} MPa on the 4.75 flange, fine).")
    w(f"- Seat screws: crash dF {cX['screw_dF']:.0f} N per M6 against {F_PRE6:.0f} N preload ({F_PRE6/cX['screw_dF']:.2f} x): the joint stays closed, which models C and A need.")
    w(f"- **Seat compliance from the FE** (bar rotation per N.m of pitch, both tabs): as built {SFE['seat_compliance_mrad_per_Nm']['C']:.4f} mrad/N.m (the 10 mm-cantilever estimate used before: 0.0043), with the angle **{SFE['seat_compliance_mrad_per_Nm']['A']:.4f}**. Used in 3.2.")
    w(f"- Cost: two angles 0.72 kg + two doublers 0.53 kg moving (rev 4b: +0.71 kg moving against rev 4a, about +$12), 4 x M8x25 + 4 nylocs; seat screws M6x20 -> M6x30. The seat T-nuts become spring-ball type (F35) so they stay at the holes when the bar is off.")
w(f'- Vertical: bar + arms + payload {m_arms*g + P.BAR["kgm"]*P.CROSSBAR_L/1e3*g:.0f} N rest on the tabs in bearing; the screws only hold the bar down. With the screws out the bar still sits on the tabs and horns (it cannot fall).')
w()
w('### 2.5 BK12 support, motor bracket, top cap')
w(f'- BK12 bolts base-down (4 x M6 x 40, 1.5 D in {P.T_SUP} mm; M6 forced by the BK12 counterbores) on a flat plate on the inner face of the -Y upright; plate on 4 M6 T-nuts in that face\'s two slots: friction {MU*4*F_PRE6:.0f} N vs W {W_drive:.0f} N ({MU*4*F_PRE6/W_drive:.0f} x), vs stall thrust {stall:.0f} N ({MU*4*F_PRE6/stall:.1f} x). **Positive stop (F23, rev 4):** the support plate has a leg (x {P.SUP_LEG_X[0]:.0f}..{P.SUP_LEG_X[1]:.0f}, {P.T_SUP} thick) running down to the base plate, beside the motor and behind the base cut-out, so the plate cannot creep down even if the T-nuts slip: bearing {P.T_SUP*(P.SUP_LEG_X[1]-P.SUP_LEG_X[0]):.0f} mm2 ({stall/(P.T_SUP*(P.SUP_LEG_X[1]-P.SUP_LEG_X[0])):.0f} MPa at stall), leg {P.Z_SUP_BK - P.SUP_EAR - P.PLATE_TOP_Z:.0f} long (Euler fixed-free {math.pi**2*E*(P.SUP_LEG_X[1]-P.SUP_LEG_X[0])*P.T_SUP**3/12/(4*(P.Z_SUP_BK - P.SUP_EAR - P.PLATE_TOP_Z)**2)/1e3:.0f} kN). Set flush with the upright end on the bench. (Rev 3c used the cross-bolt backing strip, deleted with the cross-bolts.) Every load on BK12 is downward (lifting, and the nut driven into either hard stop).')
w(f'- Rails keep {P.RAIL_END_MARGIN:.1f} mm beyond the blocks at both stroke ends (balanced, F23; was 10 / 13.2), {P.RAIL_END_MARGIN - P.END_CLEAR:.1f} mm at the metal hard stops, {P.RAIL_END_MARGIN - P.END_CLEAR + P.BUMPER_T:.1f} mm at first bumper contact.')
lev = P.SCREW_X - P.XB
wfl = P.MB_FLANGE_Y[1] - P.MB_FLANGE_Y[0]
Ifl = wfl * P.MB_T**3 / 12
w(f'- Motor bracket: web on the back face of the -Y upright (2 M4x16 T-nuts, about 0.1 kN each from the motor weight and the 3 N.m stall reaction, against ~3 kN preload; the rest of the back stays open for chain and switches); flange {wfl:.0f} wide reaches {lev:.0f} mm forward to the motor: sag under the {P.MOT_MASS} kg motor {P.MOT_MASS*g*lev**3/(3*E*Ifl):.2f} mm, sigma {6*P.MOT_MASS*g*lev/(wfl*P.MB_T**2):.1f} MPa, f = {1/(2*math.pi)*math.sqrt(3*E*Ifl/lev**3*1e3/P.MOT_MASS):.0f} Hz.')
w(f'- Top cap: flat {P.T_CAP} mm plate on the two upright ends (4 x M8x25 SHCS into the end taps, now tapped 25 deep), BF12 hangs under it on **4 x M4x35 SHCS through BF12 and the cap with DIN 985 nylocs on top** (F36: was M5 tapped 0.95 D in the 4.75 plate). BF12 is the floating end: radial loads only; its d5.5 holes give +-0.75 mm to align it.')
w()

# ------------------------------------------------------------------ 3 stiffness
w('## 3. Stiffness and upright choice (user priority; tipping makes high mass expensive)')
w()
Lc = Z_CARR(P.Z_MAX) - Z_FOOT
w(f'Carriage (block mid-height) at full height: z = {Z_CARR(P.Z_MAX):.0f}, L = {Lc:.0f} mm above the plate; shoulder {ARM_Z:.0f} mm above that. Top mass for the frequency check: 25 kg (budget) + 0.24 x the distributed upright/rail/screw mass.')
w()
tube = P._tube(80.0, 40.0, 3.2)
cands = [
    ('2 x 4040', 2 * P.I_4040, P.I_4040, 2 * P.KGM_4040, 'extrusion'),
    ('2 x 4080 standard, 80 along X', 2 * P.I_4080_STRONG, P.I_4080_WEAK, 2 * P.KGM_4080, 'extrusion'),
    ('2 x 4080 light series, 80 along X (CHOSEN)', 2 * P.I_4080L_STRONG, P.I_4080L_WEAK, 2 * P.KGM_4080L, 'extrusion, UNVERIFIED light-series values'),
    ('2 x tube 80x40x3.2 (6061)', 2 * tube['Ih'], tube['Iv'], 2 * tube['kgm'], 'computed from geometry'),
    ('1 x 8080 (rev 1 column)', P.I_8080, P.I_8080 / 8, P.KGM_8080, 'for reference; one post, no frame'),
]
def upright_eval(Ip, Is_each, kgm, Lc=Lc, frame=True, mtop=25.0):
    Kf = 2 * K_FOOT_Y
    c_fa = Lc**3 / (3 * E * Ip) + Lc**2 / Kf                       # mm/N fore-aft at the carriage
    # racking: two posts built in at the plate, tied by the carriage plate at the load (fixed-guided), 0.7 knock-down for joint/tie compliance
    k_side = (RACK_FACTOR * E * Is_each / Lc**3) if frame else (3 * E * Is_each * 8 / Lc**3)
    m_eff = mtop + 0.24 * (kgm + 2 * P.HG['kgm_rail'] + 1.3) * Lc / 1e3
    f_fa = math.sqrt(1e3 / c_fa / m_eff) / (2 * math.pi)
    f_side = math.sqrt(1e3 * k_side / m_eff) / (2 * math.pi)
    th = M_P * Lc / (E * Ip) + M_P / Kf                              # rad at the carriage, case A
    dx = M_P * Lc**2 / (2 * E * Ip) + M_P * Lc / Kf + th * ARM_Z     # shoulder translation
    return dict(k_fa=1 / c_fa, k_side=k_side, f_fa=f_fa, f_side=f_side, dx=dx, th=th * 1e3)
w('### 3.1 Upright candidates')
w()
w(f'| Uprights | kg for {P.COL_L:.0f} mm (pair) | CG z | sum m z (kg.m) | fore-aft k N/mm, f Hz | racking k N/mm, f Hz | shoulder at case A (uprights + feet only) mm | passes 4 mm / 4 Hz | note |')
w('|---|---|---|---|---|---|---|---|---|')
zc_up = (P.COL_Z0 + P.COL_Z1) / 2
for nm, Ip, Is, kgm, note in cands:
    r = upright_eval(Ip, Is, kgm, frame=not nm.startswith('1 x'))
    m = kgm * P.COL_L / 1e3
    ok = r['dx'] <= 4 and min(r['f_fa'], r['f_side']) >= 4
    w(f'| {nm} | {m:.2f} | {zc_up:.0f} | {m*zc_up/1e3:.2f} | {r["k_fa"]:.1f}, {r["f_fa"]:.1f} | {r["k_side"]:.1f}, {r["f_side"]:.1f} | {r["dx"]:.2f} | {"yes" if ok else "NO"} | {note} |')
w()
rb = upright_eval(2 * P.UPR_I_PITCH, P.UPR_I_SIDE, 2 * P.UPR_KGM)
w(f'- **Two 4040s fail** fore-aft: the two posts do not act as a frame in that direction (they bend side by side), so their I simply adds.')
w(f'- **Two 4080s with the 80 mm side fore-aft pass** with margin; sideways they work as a two-post frame: one built in and one on a 9.8e7 N.mm/rad foot (2.3), tied by the top cap and by the carriage plate exactly where the load is applied. Racking stiffness uses fixed-guided posts between plate and carriage with a 0.7 knock-down (ASSUMED) for joint and tie compliance.')
w(f'- **Chosen: light-series 4080** (tipping rule: among the candidates that pass, lowest sum m z that still has T-slots): {(2*P.KGM_4080 - 2*P.KGM_4080L)*P.COL_L/1e3:.1f} kg and {(2*P.KGM_4080 - 2*P.KGM_4080L)*P.COL_L/1e3*zc_up/1e3:.1f} kg.m less than standard 4080. Its section values are UNVERIFIED (2.4 kg/m, 5.5e5 / 1.4e5 mm4): if the profile actually bought is the standard one the lift is {(2*P.KGM_4080 - 2*P.KGM_4080L)*P.COL_L/1e3:.1f} kg heavier and stiffer, nothing else changes. The plain tube is lighter still but needs ~30 located tapped holes (7.3).')
w()
w('### 3.2 Pitch compliance chain at full height (about Y, per N.m at the carriage)')
w()
Ip = 2 * P.UPR_I_PITCH
rows = []
rows.append(('Feet rev 4: steel side brackets + steel end angles', 1e6 / (2 * K_FOOT_Y), Lc * 1e6 / (2 * K_FOOT_Y), f'K = 2 x {K_FOOT_Y:.2e} N.mm/rad (reviewer FE, section 2.3)'))
rows.append(('Uprights bending (2 x 4080 light, strong axis)', Lc / (E * Ip) * 1e6, Lc**2 / (2 * E * Ip) * 1e6, f'I = {Ip:.3g}, L = {Lc:.0f}'))
rows.append(('Rail blocks (4 x HGH15CA)', 1e6 / (K_BLOCK * s_blk**2), 0.0, f'theta = M / (k s^2): two blocks per level, k = {K_BLOCK:.0f}, s = {s_blk:.0f}'))
a_web = P.YW - (P.UPRIGHT_Y + P.BLOCK_HOLE_DY / 2)
I_web = 60.0 * P.T_CARR**3 / 12
th_web = 2 * (1e3 / s_blk / 2) * a_web**3 / (3 * E * I_web) / s_blk
# rev 5: gusset = tapered in-plane cantilever per flange, integrated over its section (windows as two chords), case A split per flange, per N.m of M_P
_thA, _ = gusset_case(P.ARM_FWD_M * 1e3, P.ARM_DOWN)
th_fl = _thA / P.M_PITCH                  # rad per N.m of the case-A moment at the blocks (both flanges together rotate the seat by _thA)
I_fl = gusset_section(_G['xa'] + 1.0)[0]
rows.append(('Carriage: web strip block -> flange root + side-flange GUSSETS in-plane (rev 5)', (th_web + th_fl) * 1e3, 0.0, f'web strip {a_web:.1f} mm x 60 wide x {P.T_CARR}; gusset: tapered section integrated root -> J1 ({P.CROSSBAR_X - _G["xa"]:.0f} mm), window = two {P.GUSSET["web"]:.0f} mm chords; web {th_web*1e3:.4f} + gussets {th_fl*1e3:.4f}'))
_sfe = json.load(open(os.path.join(P.HERE, 'out', 'seat_fe.json'))) if os.path.exists(os.path.join(P.HERE, 'out', 'seat_fe.json')) else None
th_tab = (_sfe['seat_compliance_mrad_per_Nm']['A'] if _sfe else 0.0043) * 1e-3
rows.append(('Seat: tabs + steel seat angles (F02)', th_tab * 1e3, 0.0, 'plate FE, seat_fe.py variant A (as built without the angle: ' + (f"{_sfe['seat_compliance_mrad_per_Nm']['C']:.4f}" if _sfe else '?') + ')'))
PAD_Y = 0.5 * sum(P.ARM_JB['feet_y'][1])          # arm rev 6: the JB's outboard bearing pad centre (|y| 274)
c_bar = P.TAB_Y_IN - P.ARM_TNUTS['y'][0]      # rev 5 (arm rev 6): the moment enters at the preloaded JB foot (T-nuts |y| 102 / 138, feet 88..154) right at the seat; the outboard pad (bearing only, 87 mm out) is a parallel, softer path: ignored for stiffness, checked for strength below
th_bar = 0.5 * c_bar / (G_AL * P.BAR['J'])
rows.append(('Crossbar torsion, seat -> J1 (each arm carries M/2)', th_bar * 1e6, 0.0, f'{P.BAR_NAME}: J = {P.BAR["J"]:.3g} (UNVERIFIED), free length {c_bar:.1f} mm'))
w('| Element | rotation at the J1 base (mrad per N.m) | crossbar translation (um per N.m) | case A: mrad / mm at the shoulder / mm at a gripper 750 out | basis |')
w('|---|---|---|---|---|')
tr = td = 0.0
for nm, kr, dx, note in rows:
    tr += kr; td += dx
    w(f'| {nm} | {kr:.4f} | {dx:.2f} | {kr*P.M_PITCH:.2f} / {(dx + kr*ARM_Z)*P.M_PITCH/1e3:.2f} / {kr*P.M_PITCH*0.75:.2f} | {note} |')
sh = (td + tr * ARM_Z) * P.M_PITCH / 1e3
w(f'| **Sum, lift** | **{tr:.4f}** | **{td:.2f}** | **{tr*P.M_PITCH:.2f} mrad / {sh:.2f} mm / {tr*P.M_PITCH*0.75:.2f} mm** | shoulder = crossbar translation + rotation x {ARM_Z:.0f} mm |')
w()
bp = P.BASE_COMPLIANCE['pitch']
sh_b = sh + bp * P.M_PITCH * (P.Z_MAX + P.SHOULDER_ABOVE_BAR - Z_FOOT) / 1e3
lev_b = (P.Z_MAX + P.SHOULDER_ABOVE_BAR - Z_FOOT) / 1e3
w(f'**Case A ({P.M_PITCH:.0f} N.m), lift alone: shoulder moves {sh:.2f} mm (budget 4: {"PASS" if sh <= 4 else "FAIL"}); J1 base rotates {tr*P.M_PITCH:.2f} mrad.**')
w()
w('| Combined shoulder deflection, lift + base | at 102 N.m | at case A, {:.0f} N.m |'.format(P.M_PITCH))
w('|---|---|---|')
w(f'| base FE {bp} mrad/N.m ({P.PLATE_T} mm flat plate, rigid base, no tie-in) | lift {sh*102/P.M_PITCH:.2f} + base {bp*102*lev_b:.2f} = **{sh*102/P.M_PITCH + bp*102*lev_b:.2f} mm** | {sh:.2f} + {bp*P.M_PITCH*lev_b:.2f} = **{sh + bp*P.M_PITCH*lev_b:.2f} mm** |')
w()
w(f'Base compliance is the base agent\'s FE for the rigid base with the flat plate alone (stiffener angles and the lift tie-in deleted), COLUMN_X -100.')
w()
# ---- R09 (review round 2): tyre (OW200 roller) compliance in the loop. Rigid "+": pitch carried by front AND rear contacts, 2 Rf apart:
#      theta = M / (2 k Rf^2) about a floor-level axis -> shoulder moves theta x J2 height (the base's 0.0175 figure was the swing-plate case, front contact only).
w('**Tyres in the loop (review R2 R09; rev 5 X base).** Rigid X base: the pitch moment is carried by all four contacts at x = +-{:.1f} mm, so the tyres add theta = M / (4 k x_c^2) about a floor-level axis (the rev 4 "+" had 2 contacts at +-338: M / (2 k 338^2), 1.43 x softer).'.format(P.WHEEL_RF))
w()
w('| roller k per contact (N/mm) | tyre mrad/N.m | shoulder, tyres only (case A) | **lift + plate + tyres, case A** | at the 2 kg spec ({:.0f} N.m) | rocking with tyres (Hz, 25 kg top) |'.format(2 * P.ARM_SPEC[1] + 2 * P.ARM_SPEC[0] * (P.CROSSBAR_X - P.RAIL_BALL_X) / 1e3))
w('|---|---|---|---|---|---|')
M_spec = 2 * P.ARM_SPEC[1] + 2 * P.ARM_SPEC[0] * (P.CROSSBAR_X - P.RAIL_BALL_X) / 1e3
h_sh = (P.Z_MAX + P.SHOULDER_ABOVE_BAR) / 1e3
TYRE_ROWS = {}
for k_ in sorted({200.0, 300.0, 500.0, 600.0, 1000.0, 1500.0} | set(map(float, P.ROLLER_K_WINDOW))):
    ct = 1e6 / (4 * k_ * P.WHEEL_RF ** 2)        # rev 5 X base: all 4 contacts at x = +-WHEEL_RF carry pitch
    d_t = ct * P.M_PITCH * h_sh
    tot = sh + bp * P.M_PITCH * lev_b + d_t
    tot_s = (sh + bp * P.M_PITCH * lev_b) * M_spec / P.M_PITCH + ct * M_spec * h_sh
    Kt = 1e6 / ct
    m_eff_ = 25 + 0.24 * (2 * P.UPR_KGM + 2 * P.HG['kgm_rail'] + 1.3) * Lc / 1e3
    c_fa_t = 1 / rb['k_fa'] + Lc ** 2 / (1e6 / P.BASE_COMPLIANCE['pitch']) + (Lc + Z_FOOT) ** 2 / Kt
    f_t = math.sqrt(1e3 / c_fa_t / m_eff_) / (2 * math.pi)
    TYRE_ROWS[k_] = (ct, d_t, tot, tot_s, f_t)
    mark = ' (T1 window)' if P.ROLLER_K_WINDOW[0] <= k_ <= P.ROLLER_K_WINDOW[1] else ''
    w(f'| {k_:.0f}{mark} | {ct:.4f} | {d_t:.2f} | **{tot:.2f}** | {tot_s:.2f} | {f_t:.1f} |')
w()
t_lo, t_hi = TYRE_ROWS[P.ROLLER_K_WINDOW[0]], TYRE_ROWS[P.ROLLER_K_WINDOW[1]]
w(f'- **The old 4 mm budget cannot hold with tyres in the loop:** at the T1 limit k = {P.ROLLER_K_WINDOW[1]:.0f} the case-A total is {t_hi[2]:.2f} mm, at k = {P.ROLLER_K_WINDOW[0]:.0f} {t_lo[2]:.2f} mm (review R09 had 7.8 mm with the swing-plate tyre figure). The tyre term is a rigid-body tilt of the whole robot about the floor; nothing in the lift, foot or plate can stiffen it, and stiffer tyres break four-wheel contact (WHEEL_CONTACT T1).')
w(f'- **Cheap stiffening checked and not taken:** standard (not light) 4080 uprights -0.42 mm at case A for +1.8 kg at mid-height (tipping -0.05); even an infinitely stiff plate would save only {bp*P.M_PITCH*lev_b:.2f} mm; a back shear panel does nothing for pitch. None closes a 1.5-2.5 mm tyre term.')
w(f'- **Budget revised (rev 4b), with the reason:** the 4 mm number was this module\'s own structural target, not a user requirement. What matters for teleoperation is (a) that the structure we design does not add sway (structure lift + plate <= 4.0 mm at case A: **{sh + bp*P.M_PITCH*lev_b:.2f} mm, PASS**), and (b) that the whole-robot tilt stays small and slow enough for the operator: **total incl. tyres <= 7.5 mm at case A (4 kg design payload, full height) and the lowest rocking mode >= 4 Hz**. At the 2 kg spec payload the total is {t_lo[3]:.2f} mm at k {P.ROLLER_K_WINDOW[0]:.0f} and {t_hi[3]:.2f} mm at k {P.ROLLER_K_WINDOW[1]:.0f}. A quasi-static tilt of the whole robot is seen by the wrist camera and closed by the operator; the arm-to-object geometry error it causes is the shoulder figure times (1 - grip height / shoulder height), i.e. less at a table.')
w(f'- **Test gate changed (T1):** pass if **{P.ROLLER_K_WINDOW[0]:.0f} <= k <= {P.ROLLER_K_WINDOW[1]:.0f} N/mm** at 100-300 N (was k <= 600 only). Below {P.ROLLER_K_WINDOW[0]:.0f} the whole robot rocks below 4 Hz (integration full-arm model: pitch < 4 Hz below ~550, sideways 3.2 Hz at 300; this lift-only table is optimistic), and below 300 the case-A sway exceeds 7.5 mm: then buy the harder roller option (the corner pads, 24 mm off the floor, do not act on small rocking). T2 acceptance gets sway too: with the arms out at full height, a 100 N.m step at the shoulder (two 2 kg loads) moves the shoulder <= 7.5 mm and the decay shows a mode >= 4 Hz (accelerometer on the cap plate).')
w()
w(f'**Compliance at the arm interface (J1 base on the crossbar top), for summing:** pitch {tr:.4f} mrad/N.m and {td:.2f} um/N.m fore-aft at the crossbar (+ rotation x height above the carriage). Horizontal force at the carriage: fore-aft k = {rb["k_fa"]:.1f} N/mm, sideways k = {rb["k_side"]:.1f} N/mm.')
w()
w('### 3.3 Sideways: racking of the two-post frame, and roll')
F_side = 100.0
d_side = F_side / rb['k_side']
N_ax = P.M_ROLL * 1e3 / (2 * P.UPRIGHT_Y)
A_up = P.UPR_KGM / 2.70e-3
th_roll_ax = 2 * N_ax * Lc / (E * A_up) / (2 * P.UPRIGHT_Y)
th_roll_blk = P.M_ROLL * 1e3 / (K_BLOCK * s_blk**2)
th_bar_bend = P.ARM_SIDE_M * 1e3 * c_bar / (E * P.BAR['Iv'])
w(f'- Racking (side force at the carriage, full height): k = 0.7 x (12 + 8) E I_weak / L^3 (one post built in, one on its lean-out foot spring) = **{rb["k_side"]:.1f} N/mm** -> 100 N sideways moves the carriage {d_side:.2f} mm; sideways frequency {rb["f_side"]:.1f} Hz with 25 kg. Without any frame action (two free cantilevers) it would be {3*E*2*P.UPR_I_SIDE/Lc**3:.1f} N/mm and {math.sqrt(1e3*3*E*2*P.UPR_I_SIDE/Lc**3/(25+0.24*(2*P.KGM_4080+2*P.HG["kgm_rail"]+1.3)*Lc/1e3))/(2*math.pi):.1f} Hz: that is the floor if the ties were soft.')
w(f'- Roll moment {P.M_ROLL:.0f} N.m about X at the carriage: taken as +-{N_ax:.0f} N axial in the two uprights ({2*P.UPRIGHT_Y:.0f} mm apart): rotation {th_roll_ax*1e3:.3f} mrad from upright stretch + {th_roll_blk*1e3:.3f} mrad from the blocks. Here the wide stance works: 4080 axial stiffness is high.')
w(f'- Crossbar bending under the sideways case ({P.ARM_SIDE_M:.0f} N.m about X at J1, {c_bar:.0f} mm from the seat): {th_bar_bend*1e3:.2f} mrad at J1 (4080 flat, Iv = {P.BAR["Iv"]:.3g}).')
w(f'- Twist about the vertical axis: +-M/{2*P.UPRIGHT_Y:.0f} on the two rails; 15 N.m (20 N sideways at a gripper 750 out) -> {15e3/(2*P.UPRIGHT_Y):.0f} N per rail, block deflection {15e3/(2*P.UPRIGHT_Y)/(2*K_BLOCK)*1e3:.2f} um. Rev 1 (single rail) had 0.6 mrad here; this is the main gain of two rails.')
k_scr = P.E_ST * A_s / (Z_CARR(P.Z_MAX) - P.Z_THREAD0)
k_ax = 1 / (1 / k_scr + 1 / 147000.0 + 1 / 104000.0)
w(f'- Vertical: screw {k_scr:.0f} N/mm (full height), nut 147 000, BK12 104 000 in series -> {k_ax:.0f} N/mm; 2 x 3 kg sinks {2*P.PAYLOAD*g/k_ax*1e3:.1f} um.')
w()
w(f'- **Yaw (reviewer\'s finding):** a torque about Z makes the two posts bend fore-aft in opposite directions. 22 N.m (100 N sideways at a gripper 220 mm off the lift axis) -> +-{22e3/(2*P.UPRIGHT_Y):.0f} N on the posts -> {22e3/(2*P.UPRIGHT_Y)*Lc**3/(12*E*P.UPR_I_PITCH)*2/(2*P.UPRIGHT_Y)*1e3:.1f} mrad with the carriage holding the posts parallel (fixed-guided), {22e3/(2*P.UPRIGHT_Y)*Lc**3/(3*E*P.UPR_I_PITCH)*2/(2*P.UPRIGHT_Y)*1e3:.1f} mrad if it did not at all; the reviewer gives 1.6-2.7. That is {22e3/(2*P.UPRIGHT_Y)*Lc**3/(12*E*P.UPR_I_PITCH)*2/(2*P.UPRIGHT_Y)*220:.2f} mm at a shoulder.')
k_cap = 2 * (G_AL * P.UPR_J / (P.COL_L)) / (2 * P.UPRIGHT_Y)**2
k_post = 12 * E * P.UPR_I_PITCH / Lc**3 / 2
w(f'  - **Stiffening the top cap does not buy much.** For this mode the cap is a link between two post tops that move opposite ways; it can only resist through end moments, and those end moments twist the posts (GJ/L = {G_AL*P.UPR_J/P.COL_L:.1e} N.mm/rad each, J UNVERIFIED). However wide or thick the cap, the posts\' torsion caps its effect at about {k_cap:.0f} N/mm of relative fore-aft stiffness against {k_post:.0f} N/mm from the posts themselves: at most {100*k_cap/(k_cap+k_post):.0f} % less yaw, and the existing 50 mm strip with 2 x M8 per end already delivers most of that. A bottom tie adds nothing (the feet are now stiff on both faces).')
w(f'  - What would work is a shear panel or diagonal across the back of the frame (closed section: several times stiffer in yaw); the hanging chain occupies that plane. Not proposed unless yaw turns out to matter in teleoperation: 100 N sideways at one gripper is 0.4 mm at the shoulder.')
w('### 3.4 Frequencies with 25 kg at the top')
Kb = 1e6 / P.BASE_COMPLIANCE['pitch']; Kbr = 1e6 / P.BASE_COMPLIANCE['roll']
m_eff = 25 + 0.24 * (2 * P.UPR_KGM + 2 * P.HG['kgm_rail'] + 1.3) * Lc / 1e3
c_fa_b = 1 / rb['k_fa'] + Lc**2 / Kb; c_s_b = 1 / rb['k_side'] + Lc**2 / Kbr
w(f'- Lift on a rigid base: fore-aft **{rb["f_fa"]:.1f} Hz**, sideways **{rb["f_side"]:.1f} Hz** (budget 4).')
w(f'- With the base agent\'s compliance ({P.PLATE_T} mm steel plate, FE, roll {P.BASE_COMPLIANCE["roll"]}) in series: fore-aft {math.sqrt(1e3/c_fa_b/m_eff)/(2*math.pi):.1f} Hz, sideways {math.sqrt(1e3/c_s_b/m_eff)/(2*math.pi):.1f} Hz.')
w(f'- The arms hold their mass forward of and above the carriage, which adds rotary inertia; treat these as upper bounds.')
w()

# ------------------------------------------------------------------ 4 crossbar
w('## 4. Crossbar sizing')
w()
w(f'Length **{P.CROSSBAR_L:.0f} mm** (arm rev 6, integration rev 5): bar ends at y = +-{P.CROSSBAR_L/2:.0f}, plain cut ends (R3: printed end caps deleted, user); J1 axes at (CROSSBAR_X, +-{P.J1_Y:.0f}), **{P.J1_INSET:.0f} mm inside the bar end**: each arm\'s ONE-part bracket JB sits on the bar top (feet |y| {P.ARM_JB["feet_y"][0][0]:.0f}..{P.ARM_JB["feet_y"][0][1]:.0f} and {P.ARM_JB["feet_y"][1][0]:.0f}..{P.ARM_JB["feet_y"][1][1]:.0f}) on 4 x M6 into T-nuts at (CROSSBAR_X +- {P.ARM_TNUTS["dx"]:.0f}, |y| {P.ARM_TNUTS["y"][0]:.0f} / {P.ARM_TNUTS["y"][1]:.0f}). The receiver is deleted.')
w(f'Load path: the arm tilt enters the bar at the 4 T-nuts (tension) and at the JB feet edges / outboard pad (bearing). The T-nuts straddle the seat\'s inner edge (|y| {P.TAB_Y_IN:.0f}); the outboard pad (centre |y| {PAD_Y:.0f}) is {PAD_Y - P.YW:.0f} mm outboard of the seat\'s outer edge (|y| {P.YW:.0f}). The preloaded inner foot (bolts) is the stiff path: the whole arm moment is put on the free bar from the inner bolt row to the seat, **{c_bar:.0f} mm** (table); the bearing-only outboard pad is a softer parallel path (ignored for stiffness; with the whole moment on its 87 mm the lift sum would rise ~0.011 mrad/N.m, +0.46 mm at the shoulder in case A). New with rev 6: the bar end outboard of the seat now carries the pad load (cantilever, below).')
w()
w('| Section | kg/m, kg | Iv mm4 | J mm4 | tip drop mm (budget 1) | twist mrad (budget 2) | bending stress MPa, margin | f bending / torsion Hz | verdict |')
w('|---|---|---|---|---|---|---|---|---|')
I_arm = 1.98 * 0.234 * 1.6 + 3 * 0.5625      # arm rev 4: m.r = 1.98 kg.m with its CG 234 mm out, x1.6 for the spread of mass; + 3 kg at 0.75
for nm, cnd in P.BAR_CAND.items():
    drop = P.ARM_DOWN * c_bar**3 / (3 * E * cnd['Iv']) + P.ARM_SIDE_M * 1e3 * c_bar**2 / (2 * E * cnd['Iv'])
    tw = P.ARM_FWD_M * 1e3 * c_bar / (G_AL * cnd['J']) * 1e3
    sig = (P.ARM_DOWN * c_bar + P.ARM_SIDE_M * 1e3) * (cnd['h'] / 2) / cnd['Iv']
    sy = 240.0 if 'tube' in nm else 145.0
    nm = nm + ' (CHOSEN)' if nm == P.BAR_NAME else nm
    fb = math.sqrt(3 * E * cnd['Iv'] / c_bar**3 * 1e3 / 11.0) / (2 * math.pi)
    ft = math.sqrt(G_AL * cnd['J'] / c_bar / 1e3 / I_arm) / (2 * math.pi)
    ok = drop <= 1.0 and tw <= 2.0
    w(f'| {nm} | {cnd["kgm"]:.2f}, {cnd["kgm"]*P.CROSSBAR_L/1e3:.2f} | {cnd["Iv"]:.3g} | {cnd["J"]:.3g} | {drop:.3f} | {tw:.2f} | {sig:.0f}, {sy/sig:.0f} x | {fb:.0f} / {ft:.0f} | {"ok" if ok else "FAILS twist"} |')
tau = P.ARM_FWD_M * 1e3 / (2 * (P.TUBE_W - P.TUBE_T) * (P.TUBE_H - P.TUBE_T) * P.TUBE_T)
w()
w(f'- Torsion decides, not bending. T-slot profiles are poor in torsion for their weight (J values UNVERIFIED and they vary a lot between vendors); a plain closed tube is 3 x stiffer than a 4080 extrusion at 2/3 of the mass, and its J is a formula, not a catalogue guess.')
w(f'- **Chosen (user decision): 4080 T-slot extrusion laid flat**, {P.BAR["kgm"]*P.CROSSBAR_L/1e3:.2f} kg. It meets both budgets with the arm rev 5 load ({P.ARM_FWD_M:.0f} N.m per arm): twist {P.ARM_FWD_M*1e3*c_bar/(G_AL*P.BAR["J"])*1e3:.2f} mrad of 2, on a torsion constant that is a catalogue-class guess (J = {P.BAR["J"]:.2g}; if the real profile is 30 % softer it is still inside). At the 3 g crash ({P.ARM_CRASH_M:.0f} N.m) the twist is {P.ARM_CRASH_M*1e3*c_bar/(G_AL*P.BAR["J"])*1e3:.1f} mrad, elastic.')
w(f'- Versus the plain tube of rev 2a: +{(P.BAR["kgm"] - P._tube(80.0, 40.0, 3.2)["kgm"])*P.CROSSBAR_L/1e3:.2f} kg at the top of the lift and 3 x the twist, in exchange for T-slots: arm JBs on 4 T-nut bolts each (4.1), seat on 8 T-nuts, end caps on 1 tapped core hole per end, connector bracket and front camera on drop-in T-nuts.')
w()

w('### 4.1 JB to crossbar joint (arm rev 6: 4 x M6 into the top slots, 2 of them ISO 7379 d8 shoulder keys)')
w()
t_jb = P.ARM_KEY['foot_t']
lo_, hi_ = P.SLOT_LIP + 0.8 * P.TNUT['t'], P.SLOT_DEPTH - 0.5
L_m6 = P.ARM_TNUT_BOLT[2]
tip_m6 = L_m6 - t_jb - 1.6
tip_key = P.ARM_KEY['proud'] + P.ARM_KEY['thread_l']
w(f'Slot-8 profile as modelled: opening {P.SLOT_OPEN} mm, lip {P.SLOT_LIP} mm, slot depth {P.SLOT_DEPTH} mm, T-nut {P.TNUT["t"]:.0f} mm (all UNVERIFIED). Thread window below the bar top: {lo_:.1f} (full nut) .. {hi_:.2f} (not bottoming).')
w()
w('| Screw | under-head stack | tip below the bar top | in the window? |')
w('|---|---|---|---|')
w(f'| M6 x {L_m6:.0f} + DIN 125 (2 per arm) | JB foot {t_jb} + washer 1.6 | {tip_m6:.2f} | {"yes" if lo_ <= tip_m6 <= hi_ else "NO"} |')
w(f'| ISO 7379 d8 x 8 / M6 x {P.ARM_KEY["thread_l"]:.0f} shoulder (2 per arm, key) | foot {t_jb}, shoulder {P.ARM_KEY["proud"]} into the opening | {tip_key:.2f} | **{"yes" if tip_key <= hi_ else f"NO: {tip_key - P.SLOT_DEPTH:.2f} mm past the modelled slot floor"}** |')
w()
w(f'- **Finding (integration rev 5, MISMATCHES O14):** the ISO 7379 d8 shoulder screw has an {P.ARM_KEY["thread_l"]:.0f} mm M6 thread (McMaster / Elesa-Ganter ISO 7379-8-M6 tables), so with only 8 mm of shoulder its tip reaches {tip_key:.2f} mm below the bar top, {tip_key - P.SLOT_DEPTH:.2f} mm deeper than the modelled slot cavity ({P.SLOT_DEPTH}, UNVERIFIED): the screw would bottom before the head clamps the foot. Measure the bought bar\'s cavity depth (needs >= {tip_key + 0.5:.1f}); otherwise the arm needs a different key (arm owner). The same issue existed in rev 5.1 (d8 x 16 through the 12.7 receiver, tip 14.3).')
F_pre = 5000.0
Mx = P.ARM_CRASH_M * 1e3
dx_, dy_ = 2 * P.ARM_TNUTS['dx'], P.ARM_TNUTS['y'][1] - P.ARM_TNUTS['y'][0]
fb_fa = Mx / (2 * 40.0 + 2 * 60.0) * 60.0 / 60.0 if False else Mx * 60.0 / (2 * (20.0**2 + 60.0**2))   # fore-aft tilt pivoting on the bar edge: bolts 20 / 60 from it (arm CALCS 4)
r4 = math.hypot(P.ARM_TNUTS['dx'], dy_ / 2)
yaw4 = 4 * MU * F_pre * r4 / 1e3
w(f'- Joint loads per arm (crash {P.ARM_CRASH_M} N.m tilt + {P.ARM_CRASH_F} N): fore-aft tilt pivots on the bar edge, far bolt ~{fb_fa:.0f} N (arm CALCS 4: 1.32 kN); reaching inboard 1.64 kN (arm) vs 5 kN M6 preload ({F_pre/1640:.1f} x) and 5 kN T-nut pull-out [assumed]. Side knock {P.ARM_YAW} N.m yaw: friction 4 x 0.15 x 5 kN x {r4:.0f} mm = {yaw4:.0f} N.m ({yaw4/P.ARM_YAW:.2f} x), then the shoulder key (arm: 1.27 x on the lip with no friction).')
c_out = PAD_Y - P.YW
F_pad = P.ARM_CRASH_M * 1e3 / (PAD_Y - 0.5 * sum(P.ARM_TNUTS['y'])) + P.ARM_CRASH_F
M_ov = F_pad * c_out
sig_ov = M_ov * (P.BAR_H / 2) / P.BAR['Iv']
d_ov = F_pad * c_out**3 / (3 * E * P.BAR['Iv'])
w(f'- **Bar end outboard of the seat (new):** worst case = the 3 g crash tilting OUTBOARD: the moment is a couple between the T-nuts (mean |y| {0.5*sum(P.ARM_TNUTS["y"]):.0f}) and the pad ({PAD_Y:.0f}) -> pad force {F_pad:.0f} N incl. the crash weight, cantilever {c_out:.0f} mm from the seat: {M_ov/1e3:.0f} N.m, {sig_ov:.0f} MPa in the 4080 light (Iv {P.BAR["Iv"]:.2g}, UNVERIFIED; {145/sig_ov:.1f} x on 145 MPa), tip {d_ov:.3f} mm. Static (58.6 N.m): {sig_ov*P.ARM_FWD_M/P.ARM_CRASH_M:.0f} MPa.')
w(f'- End caps: none (R3, user); bar end face |y| {P.CROSSBAR_L/2:.0f}. Side slots near |y| {P.J1_Y:.0f} kept free (arm rev 7 J1 bracket screws into the outboard side slot). Connector: bar rear face (BAR_CONN, |y| {P.BAR_CONN["xt30_y"]:.0f}), 1 x M4 drop-in T-nut + tongue.')
w()

# ------------------------------------------------------------------ 5 length comparison
w('## 5. 1200 mm vs 1000 mm screw and rails (one parameter: LIFT_L)')
w()
def variant(LL):
    stroke = LL - 200.0
    zmax = P.Z_MIN + stroke
    col_top = P.Z_BK + P.BK_COLLAR_FACE + (LL - P.FIX_JOURNAL_L - P.STUB_L - P.FLOAT_L) + P.FLOAT_BEARING_CENTRE + P.BF_L / 2
    Lc_ = Z_CARR(zmax) - Z_FOOT
    col_len = col_top - P.COL_Z0
    r = upright_eval(2 * P.UPR_I_PITCH, P.UPR_I_SIDE, 2 * P.UPR_KGM, Lc=Lc_)
    Lu_ = P.GAP_BK_BF - (P.LIFT_L - LL)
    _, n = screw_numbers(Lu_)
    m_len = (2 * P.UPR_KGM * col_len + 2 * P.HG['kgm_rail'] * LL + (math.pi / 4 * 16**2 * 7.85e-6 * 1e3) * LL) / 1e3
    return dict(stroke=stroke, sh=(P.Z_MIN + P.SHOULDER_ABOVE_BAR, zmax + P.SHOULDER_ABOVE_BAR), col_len=col_len, top=col_top + P.T_CAP, r=r, ncr=n, m_len=m_len, Lc=Lc_)
va, vb = variant(1200.0), variant(1000.0)
w('| | 1200 mm (built) | 1000 mm |')
w('|---|---|---|')
w(f'| Shoulder travel | {va["sh"][0]:.0f} -> {va["sh"][1]:.0f} ({va["stroke"]:.0f}) | {vb["sh"][0]:.0f} -> {vb["sh"][1]:.0f} ({vb["stroke"]:.0f}) |')
w(f'| Highest grasp with a 750 mm arm straight up | {va["sh"][1]+750:.0f} mm | {vb["sh"][1]+750:.0f} mm (7.5 ft = 2286) |')
w(f'| Upright length / top of the lift | {va["col_len"]:.0f} / {va["top"]:.0f} | {vb["col_len"]:.0f} / {vb["top"]:.0f} |')
w(f'| Uprights + rails + screw mass | {va["m_len"]:.1f} kg | {vb["m_len"]:.1f} kg ({vb["m_len"]-va["m_len"]:+.1f}) |')
w(f'| Fore-aft k at the top, f (25 kg) | {va["r"]["k_fa"]:.0f} N/mm, {va["r"]["f_fa"]:.1f} Hz | {vb["r"]["k_fa"]:.0f} N/mm, {vb["r"]["f_fa"]:.1f} Hz |')
w(f'| Racking k at the top, f | {va["r"]["k_side"]:.0f} N/mm, {va["r"]["f_side"]:.1f} Hz | {vb["r"]["k_side"]:.0f} N/mm, {vb["r"]["f_side"]:.1f} Hz |')
w(f'| Shoulder deflection, case A (uprights + feet) | {va["r"]["dx"]:.2f} mm | {vb["r"]["dx"]:.2f} mm |')
w(f'| Screw critical speed / 80 % | {va["ncr"]:.0f} / {0.8*va["ncr"]:.0f} rpm | {vb["ncr"]:.0f} / {0.8*vb["ncr"]:.0f} rpm |')
w(f'| Full travel at 1200 rpm (200 mm/s), margin on 80 % | {va["stroke"]/200:.1f} s, {0.8*va["ncr"]/1200:.2f} x | {vb["stroke"]/200:.1f} s, {0.8*vb["ncr"]/1200:.2f} x |')
w(f'| Arms + payload moment about the floor at the top (22 kg x shoulder z) | {22*va["sh"][1]/1e3:.1f} kg.m | {22*vb["sh"][1]/1e3:.1f} kg.m |')
w(f'| Hardware | SFU1610 1200 kit $88 (given); 2-rail kit ~$75-110 (given, HGR20 class); extrusion 2 x {va["col_len"]/1e3:.2f} m | screw kit ~$10-15 less (UNVERIFIED); rails ~$58-64 (given): -$15 to -$45; extrusion -$10; **total about -$35 to -$70** |')
w()
w(f'**Pick: stay at 1200 mm.** The short version saves roughly $35-70 and {va["m_len"]-vb["m_len"]:.1f} kg, and is {vb["r"]["f_fa"]/va["r"]["f_fa"]:.2f} x stiffer in frequency at its (lower) top, but it gives up the top 200 mm of reach ({vb["sh"][1]+750:.0f} instead of {va["sh"][1]+750:.0f} mm), and nothing below changes: the bottom of travel is set by the motor and nut stack, not by the screw length. The tipping benefit of the short lift comes almost entirely from the arms not going as high ({22*(va["sh"][1]-vb["sh"][1])/1e3:.1f} kg.m of the difference), which a height-dependent speed/acceleration limit in software gives for free on the 1200 mm lift. Choose 1000 mm only if 2.1 m reach is enough and the base cannot reach its tip margin at full height.')
w()

# ------------------------------------------------------------------ 6 mass
w('## 6. Mass, CG, moment about the floor, forward offset')
w()
if chk:
    w('| Carriage position | lift mass kg | CG x, y, z | sum m z (kg.m), lift alone | + 2 arms and payloads (22 kg at the shoulder) |')
    w('|---|---|---|---|---|')
    for k, zt in (('min', P.Z_MIN), ('mid', P.Z_MIN + P.STROKE / 2), ('max', P.Z_MAX)):
        v = chk['mass'][k]
        w(f'| {k}: bar top {zt:.0f}, shoulder {zt + P.SHOULDER_ABOVE_BAR:.0f} | {v["total"]:.2f} | {v["cg"][0]:.0f}, {v["cg"][1]:.0f}, {v["cg"][2]:.0f} | {v["sum_mz"]:.2f} | {v["sum_mz"] + 22*(zt + P.SHOULDER_ABOVE_BAR)/1e3:.1f} |')
    w()
    w('| Part | kind | kg | z of its CG at mid travel |')
    w('|---|---|---|---|')
    import cadquery as cq
    parts = {p.name: p for p in A.build(P.Z_MIN + P.STROKE / 2, chain_links=False)}
    for nm, kind, m, mv in chk['mass']['mid']['rows']:
        z = cq.Shape.centerOfMass(parts[nm].shape).z if nm in parts else 0
        w(f'| {nm}{" (moving)" if mv else ""} | {kind} | {m:.3f} | {z:.0f} |')
    w(f'| screws + T-nuts | hw | {chk["mass"]["mid"]["hardware"]:.2f} | |')
    w()
    v0 = chk['mass']['mid']
    w(f'Moving mass of the lift itself: {v0["moving"]:.2f} kg (carriage plate {dict((r[0], r[2]) for r in v0["rows"])["carriage_plate"]:.2f}, crossbar {dict((r[0], r[2]) for r in v0["rows"])["crossbar_4080"]:.2f}). Heavy fixed items are low: motor centre z = {P.Z_MOTOR_FACE - 73:.0f}, BK12 z = {P.Z_BK:.0f}, coupler z = {P.Z_STUB0:.0f}.')
    w(f'Rev 1 (single 8080 column) was 20.7 kg with its CG at z = 775; rev 2 is {v0["total"]:.1f} kg with its CG at z = {v0["cg"][2]:.0f}.')
w()
m_fwd = m_arms + (m_carr if chk else 4.2)
w(f'**Forward offset.** J1 axes (crossbar centreline) are at x = {P.CROSSBAR_X:.1f}: {P.CROSSBAR_X - P.COLUMN_X:.1f} mm ahead of the lift plane, {P.CROSSBAR_X - P.XF:.1f} mm ahead of the upright front faces. Of that, `BAR_FWD` = {P.BAR_FWD:.0f} mm is a free parameter (0..45 with this carriage; more needs deeper flanges).')
w(f'**Tip cost of each extra 10 mm forward:** {m_fwd:.1f} kg (arms, payloads, crossbar, carriage) x 10 mm = {m_fwd*0.01:.2f} kg.m = **{m_fwd*g*0.01:.1f} N.m** more overturning moment about a front tipping edge, i.e. the robot CG moves forward {m_fwd*10/75:.1f} mm for a 75 kg robot (for scale: the 3-wheel base had 116 mm from centre to tipping edge; the 4-wheel 640 x 800 base will differ). The payloads alone (6 kg at 750 mm reach) are {6*g*0.75:.0f} N.m, so 10 mm of bar offset costs what {m_fwd*0.01/6*1e3:.0f} mm of extra reach with payload costs.')
w()

# ------------------------------------------------------------------ 7 assembly effort
w('## 7. T-nuts, screws, access, sheet rules')
w()
scr = A.fixed_screws() + A.carriage_screws()
tn = {}
for sc in scr:
    if sc.tnut:
        tn[sc.group] = tn.get(sc.group, 0) + 1
w('### 7.1 T-nut count')
w()
w('| Joint | T-nuts | how they go in |')
w('|---|---|---|')
how = {'rail -> upright': 'M4 SPRING-BALL (drop-in, self-holding) nuts, 11 per upright, into the front slot from the open top end before the cap; they stay where they are pushed (F22), set at pitch with a rod before the rail goes on',
       'motor bracket -> upright': 'slide-in M4, 2 in the back slot of the -Y upright, from the top end',
       'seat angle + tab -> crossbar': 'slide-in M6 SPRING-BALL nuts (F35), 2 in each bottom slot of the crossbar, from its open ends (the stool nuts go into the top slots the same way)',
       'rear guard -> upright (outer face)': 'slide-in M4, 1 in the rear outer-face slot of each upright, from the top end',
       'BK12 support plate -> upright': 'slide-in M6, 2 in each inner-face slot of the -Y upright, from the top end',
       'switch mount -> upright': 'slide-in M4, 4 in the back slot of the +Y upright, from the top end',
       'end angle -> upright (front / back face)': 'slide-in M6, 3 in the front slot and 3 in the back slot of each upright, from the open BOTTOM end on the bench',
       'foot bracket -> upright (side)': 'slide-in M6, 6 per upright in the two OUTER-face slots, from the open BOTTOM end on the bench',
       'chain fixed end -> upright (rear inner slot)': 'slide-in M4, 1 in the rear inner-face slot of the +Y upright'}
for k, v in tn.items():
    w(f'| {k} | {v} | {how.get(k, "")} |')
w(f'| **Total** | **{sum(tn.values())}** | upright nuts slide in from the upright top ends, which stay open until the cap plate (last fixed part) closes them; crossbar nuts from the bar ends, which are always open. Nothing has to be inserted behind an installed part. Keep 4 roll-in nuts as spares for a forgotten one. |')
w()
w(f'Rev 1 had 57 T-nuts (61 with every rail hole used on two rails). Rev 2: **{sum(tn.values())}**. Rev 3b: 22 are in the foot (10 on the side brackets, 12 on the four end angles) on top of rev 2c\'s 37. Kept low elsewhere: top tie on the uprights\' tapped end holes; every second rail hole; BF12 on the cap plate; one-sided motor bracket. What is left on T-nuts is what must be adjustable along the upright (rails, BK12, motor, switches).')
w()
w('### 7.2 Screws and access')
if chk:
    w()
    w('| Joint | qty | screw | under head | thread check | ok |')
    w('|---|---|---|---|---|---|')
    for r in chk['screws']:
        w(f'| {r["group"]} | {r["qty"]} | {r["screw"]} | {r["stack"]} | projection {r["projection"]}; {r["note"]} | {"yes" if r["ok"] else "NO"} |')
    acc = chk['access']; bad = [r for r in acc if r['clear_at'] is None]
    w()
    w(f'Straight-driver sweep (hex key + 1.5 mm, 100 mm long, against every part, the base plate and the floor; carriage tried at 5 heights): **{len(acc)-len(bad)} of {len(acc)} screws reachable.**')
    groups = {}
    for r in bad:
        groups.setdefault((r['group'], r['screw'], tuple(r['blocked_by'])), []).append(r)
    for (grp, sc_, by), rs in groups.items():
        w(f'- NOT reachable in place: {len(rs)} x {sc_}, {grp} (blocked by {", ".join(by)})')
    need = sorted({(r['group'], r['clear_at']) for r in acc if r['clear_at'] not in (None, P.Z_MIN + P.STROKE / 2)})
    if need:
        w('- Need the carriage parked away from mid travel: ' + '; '.join(f'{g_} (bar top z = {z:.0f})' for g_, z in need) + '.')
    dd = chk['dfm']
    w()
    w(f'Sheet-metal rules (min flange, hole edge >= die/2 from the bend centreline, tap >= 0.8 D): **{sum(r["ok"] for r in dd)} of {len(dd)} pass.**')
    for r in dd:
        if not r['ok']:
            w(f'- FAIL {r["part"]}: {r["check"]}')
w()
w('### 7.3 Extrusion vs plain tube, per member')
w()
w('| Member | T-slot extrusion | Plain 6061 tube | Verdict |')
w('|---|---|---|---|')
w(f'| Uprights (2 x {P.COL_L:.0f} mm) | 4080 light: {2*P.UPR_KGM*P.COL_L/1e3:.1f} kg (standard {2*P.KGM_4080*P.COL_L/1e3:.1f}). Cut to length + tap 2 core holes each end (8 taps, no layout). Rails, BK12, motor, switches slide to position on T-nuts; rail alignment is by pushing against a gauge. | 80x40x3.2: {2*tube["kgm"]*P.COL_L/1e3:.1f} kg, same stiffness class. Needs ~28 located tapped holes or rivnuts for the rails (M4 in 3.2 mm wall = 0.8 D), 4 for BK12, slots for switches, and end plugs or brackets at both ends (no end taps). | **Extrusion** for ease: far fewer located holes. Tube only if the base needs the last {(2*P.UPR_KGM-2*tube["kgm"])*P.COL_L/1e3:.1f} kg for tip margin. |')
w(f'| Top tie | not needed as a member: flat cap plate on the end taps | same plate, but the tube ends need inserts | **Plate on extrusion ends** |')
w(f'| Crossbar ({P.CROSSBAR_L:.0f} mm), user chose extrusion | 4080 flat: {P.KGM_4080*P.CROSSBAR_L/1e3:.2f} kg, passes the twist budget with the arm rev 2 load on an unverified J (section 4). Arm stools on 8 T-nuts, carriage screws through 4 cross-drilled holes. | 80x40x3.2: {P.BAR["kgm"]*P.CROSSBAR_L/1e3:.2f} kg, passes. 8 drilled holes for the carriage, 8 rivnuts for the two turrets. | **Extrusion (user)**: no drilling, stools on T-nuts; costs 0.68 kg at the top and stiffness margin. |')
w()

# ------------------------------------------------------------------ 8 chain
if chk:
    w('## 8. Drag chain (at the back of the lift)')
    w()
    w('| Position | fixed run | moving run | loop bottom z |')
    w('|---|---|---|---|')
    for k, v in chk['chain'].items():
        w(f'| {k} | {v["fixed_run"]} | {v["moving_run"]} | {v["bottom"]} |')
    w()
    w(f'{P.CHAIN_LINKS} links ({P.CHAIN_LEN:.0f} mm), hanging loop in the y-z plane: fixed run on the inner face of the +Y upright in its REAR slot (chain x = {P.CHAIN_X - P.CHAIN_W/2:.1f}..{P.CHAIN_X + P.CHAIN_W/2:.1f}: its back edge is flush with the upright back faces), end at z = {P.CHAIN_FIX_Z:.0f}; moving run on a tab bent back off the carriage plate, {2*P.CHAIN_R:.1f} mm inboard (bend radius {P.CHAIN_R} mm on the centreline, from the WCP STEP). The back of the lift is open on that side, so the whole chain, both end links and both switches are reached from behind. It cannot go fully behind the uprights: the chain only bends about its width axis, so a run lying on a back face would put the other run {2*P.CHAIN_R:.0f} mm further back, at x = -305, outside the plate edge (-257) and the footprint. Cable path: base -> up the +Y upright -> fixed end -> loop -> tab -> carriage plate at y = +45 -> +Y flange (electronics); the screw is at y = {P.SCREW_Y:.1f} and is not crossed.')


# ------------------------------------------------------------------ 9 wide rails
w()
w('## 9. Wide rails on the four-wheel base')
w()
I_strip = P.T_CARR * (P.WEB_TOP - P.NOTCH_Z)**3 / 12
span = P.NOTCH_Y1 - P.NOTCH_Y0
a_h = abs(P.SCREW_Y - P.NOTCH_Y0)
d_thrust = W * a_h**2 * (span - a_h)**2 / (3 * E * I_strip * span)
w(f'- Rail-to-rail **{2*P.UPRIGHT_Y:.0f} mm** (UPRIGHT_Y = {P.UPRIGHT_Y:.0f}, read from cad/params.py, base rev 4), lift plane x = {P.COLUMN_X:.0f}. (On the three-wheel base the rear wheel modules limited the spacing to 216 mm; that study no longer applies.)')
w(f'- **Carriage plate, arm moment:** unchanged by the wider span. The side flanges sit {P.YW - (P.UPRIGHT_Y + P.BLOCK_HOLE_DY/2):.1f} mm outboard of each rail\'s block screws and carry the bar down to both block levels in their own plane; nothing spans between the rails in bending (3.2).')
w(f'- **Carriage plate, screw thrust:** the nut housing is not at mid-span: it sits {abs(P.SCREW_Y) - 0:.0f} mm off centre, {P.UPRIGHT_Y - abs(P.SCREW_Y):.1f} mm from the -Y rail, on the strip of plate above the centre notch ({P.WEB_TOP - P.NOTCH_Z:.1f} mm tall, {span:.0f} mm long between the full-height ends). Thrust W = {W:.0f} N acts in the plane of that strip (in-plane I = {I_strip:.3g} mm4): deflection {d_thrust*1e3:.1f} um, stress {W*a_h*(span-a_h)/span*((P.WEB_TOP-P.NOTCH_Z)/2)/I_strip:.1f} MPa. Out of plane, the 20 mm offset between screw axis and plate gives {W*0.02:.1f} N.m, taken by the housing\'s 4 screws next to the -Y blocks. No stiffening flange is needed; the two side flanges and the chain tab already stiffen three edges.')
w(f'- **Roll from the off-centre screw:** {W:.0f} N x {abs(P.SCREW_Y):.0f} mm = {W*abs(P.SCREW_Y)/1e3:.0f} N.m, a lateral couple of {W*abs(P.SCREW_Y)/s_blk/2:.0f} N per block (included in 2.1).')
w(f'- **Top tie:** the cap plate is a {P.CAP_TIE_W:.0f} mm strip between the upright ends (4 x M8 into the end taps) widening to carry BF12 next to the -Y upright. As a beam across {2*P.Y_IN:.0f} mm it is soft in the racking direction, so the racking figure in 3.3 does not count on it: the frame action comes from the built-in feet and from the carriage plate tying the two rails wherever the load is. **Bottom tie:** the base plate through the two foot assemblies; the motor bracket is on one upright only.')
w(f'- **Racking** (3.3): {rb["k_side"]:.0f} N/mm and {rb["f_side"]:.1f} Hz with the assumed 0.7 knock-down; {3*E*2*P.UPR_I_SIDE/Lc**3:.0f} N/mm if the posts acted as two free cantilevers. The spacing does not enter either number; what the wide stance buys is roll and twist stiffness at the carriage (+-M / {2*P.UPRIGHT_Y:.0f} mm) and the look.')
w(f'- **Crossbar seat with wide rails:** the seat tabs are at |y| {P.TAB_Y_IN:.0f}..{P.YW:.0f}, under the arm JB feet (|y| {P.ARM_JB["feet_y"][0][0]:.0f}..{P.ARM_JB["feet_y"][0][1]:.0f}; rev 6), free bar {c_bar:.0f} mm, and the 4 seat screws are UNDER the JBs: they cannot be driven from the top. They come up from below through the tabs into T-nuts in the bar\'s bottom slots, heads in free air under the carriage corners (straight driver from below with the carriage parked high). The bar and both arms still lift off as one unit with those 4 screws.')
w()

# ------------------------------------------------------------------ 10 limit switches
import limit as LM
w('## 10. Limit switches: Omron V-156-1C25 on a cam shoe (rev 3)')
w()
w('Datasheet values (Omron "V" miniature basic switch, drawing "Hinge roller lever V-156-1[]5", operation in direction A):')
w()
w('| Quantity | Value | Used for |')
w('|---|---|---|')
w(f'| OP, roller top above the roller-end mounting hole | {P.SW_OP} +-{P.SW_OP_TOL} mm | depth of the cam land |')
w(f'| PT max / OT min / MD max (at the roller) | {P.SW_PT_MAX} / {P.SW_OT_MIN} / {P.SW_MD_MAX} mm | ramp depth, land depth, reset point |')
w(f'| OF max / RF min | {P.SW_OF} / {P.SW_RF} N | cam and mount loads (negligible) |')
w(f'| Roller | d{P.SW_ROLLER_D} x {P.SW_ROLLER_W} polyacetal | cam width |')
w(f'| Lever | t {P.SW_LEVER_T} stainless; roller centre {P.SW_LEVER_L} +-0.8 from the hinge-end hole; fulcrum {P.SW_PIVOT_B} from that hole | lever radius {LM.RHO:.1f} mm |')
w(f'| Body | {P.SW_L} x {P.SW_H} x {P.SW_T}; holes d3.1 and d3.4, {P.SW_HOLE_PITCH} apart along and {P.SW_HOLE_RISE} across, each 2.8 from its corner; terminals +{P.SW_TERMINAL:.0f} at the hinge end | mount |')
w(f'| Fulcrum height above the body top | {P.SW_PIVOT_ABOVE} mm, UNVERIFIED (scaled off the drawing) | only converts roller travel into lever angle; OP/OT are defined at the roller |')
w()
w(f'**Geometry.** Both switches lie along Z on the back of the +Y upright, lever hinge toward mid-travel, roller toward the end of travel, roller pointing forward (+X). The carriage\'s chain tab carries a printed cam shoe {P.CAM_W:.0f} mm wide (roller centred: {(P.CAM_W-P.SW_ROLLER_W)/2:.1f} mm each side). The shoe\'s rear face is a {P.CAM_RAMP_DEG:.0f} deg ramp {P.CAM_RAMP_D} mm deep, a {P.CAM_LAND:.0f} mm land parallel to the travel, and a second ramp: one shoe works both switches. Coming from the hinge side, the ramp pushes the roller toward the switch body (direction A); once the roller is on the land the lever does not move any further however far the carriage goes.')
w()
if chk and 'limit_switches' in chk:
    w('| | lower switch | upper switch | requirement |')
    w('|---|---|---|---|')
    lo, hi = chk['limit_switches']['lo'], chk['limit_switches']['hi']
    row = lambda t, f, req='': w(f'| {t} | {f(lo)} | {f(hi)} | {req} |')
    row('First contact, carriage bar-top z', lambda r: f'{r["zc_contact"]:.1f}')
    row('Trip (roller at OP)', lambda r: f'{r["zc_trip"]:.1f} = {r["trip_beyond_end"]:.1f} beyond the end of travel')
    row('Hard stop', lambda r: f'{r["zc_stop"]:.1f}')
    row('**Trip before the hard stop**', lambda r: f'**{r["trip_before_stop"]:.1f} mm**', '>= 5')
    row('Roller travel used up to the trip', lambda r: f'{r["pretravel_used"]:.1f} mm (PT max {P.SW_PT_MAX})')
    row('**Overtravel at the hard stop**', lambda r: f'**{r["ot_used"]:.1f} mm**', f'<= {P.SW_OT_MIN} (OT min)')
    row('Lever angle free / trip / hard stop / OT limit', lambda r: ' / '.join(f'{r["lever_deg"][k]:.1f}' for k in ('free', 'trip', 'stop', 'limit')) + ' deg', 'stop >= limit')
    row('Roller on the land at the hard stop, distance from the land end', lambda r: f'{r["on_land_at_stop"]}, {r["land_margin"]:.1f} mm')
    row('Roller side margin on the cam', lambda r: f'{r["roller_side_margin"]:.1f} mm', '>= 3')
    row('Resets (worst MD) at', lambda r: f'{r["zc_reset_max"]:.1f}')
    row('Cam to switch body / to mount at the hard stop', lambda r: f'{r["cad"]["hard_stop"]["cam_to_switch_body"]} / {r["cad"]["hard_stop"]["cam_to_mount"]} mm', '>= 2')
    row('Terminals to chain / nearest carriage screw head', lambda r: f'{r["cad"]["hard_stop"]["terminals_to_chain"]} / {r["cad"]["hard_stop"]["switch_to_carriage_screws"]} mm', '>= 5')
    row('Mount to chain (was 0.3 mm)', lambda r: f'{min(v["mount_to_chain"] for v in r["cad"].values())} mm', '>= 2')
    row('All trip checks', lambda r: 'PASS' if r['ok'] else 'FAIL: ' + ', '.join(k for k, v in r['checks'].items() if not v))
    w()
    p, m = lo['unit_OP_plus_tol_no_depth_adjust'], lo['unit_OP_minus_tol_no_depth_adjust']
    w(f'**Tolerance, stated plainly.** The datasheet lets OP vary +-{P.SW_OP_TOL} mm from unit to unit but guarantees only {P.SW_OT_MIN} mm of overtravel, so no fixed land depth is inside the guaranteed band for every unit: with the mount at its nominal depth a +{P.SW_OP_TOL} unit would see {p["ot_used"]:.1f} mm of overtravel (more than the guaranteed {P.SW_OT_MIN}) and a -{P.SW_OP_TOL} unit would {"not trip" if m["trip_before_stop"] is None else "trip late"}. The mount therefore has a +-{P.SWM_DEPTH_ADJ:.0f} mm depth adjustment (M3 screws in slots): with the roller on the land, slide the switch toward the cam until it clicks, go {P.SW_SET_OT} mm further (a {P.SW_SET_OT} mm feeler between a stop and the body), tighten. After that every unit sits at OP - {P.SW_SET_OT}: {lo["unit_OP_plus_tol_depth_adjusted"]["ot_used"]:.1f} mm of overtravel at the hard stop and a trip {lo["unit_OP_plus_tol_depth_adjusted"]["trip_before_stop"]:.1f} mm before it. Along Z the mount slides on its two T-nuts in the upright slot (unlimited, more than the +-3 mm asked for): set it so the click comes {P.SW_TRIP_BEYOND} mm past the end of travel.')
    w()
w(f'**Mount.** One printed part for both ends: arm on the upright back face (2 x M5 into the back slot, driven from behind), standing {P.SWM_RELIEF:.0f} mm off the back plane where the fixed chain run passes; pad reaching back with two long depth slots; switch on the pad\'s inboard face with 2 x M3 x 20 driven from the middle of the robot into hex nuts held in channels. Cam shoe: 2 x M4 x 12 from the +Y side into M4 tapped in the chain tab.')
w()
w('**Would a contactless sensor be simpler?** Yes, somewhat. Options at this size:')
w()
w('| Sensor | Typical price (UNVERIFIED, from memory) | Pros | Cons |')
w('|---|---|---|---|')
w('| Inductive proximity, M8 or M12 barrel, NPN NO, 2-4 mm range (LJ8A3 / LJ12A3 class) | $3-8 | senses the aluminium chain tab or a steel screw head directly; no lever, no overtravel limit, no depth setting beyond "within 1-2 mm"; sealed; cannot be crushed if mounted beside the path | needs 6-36 V supply and a level shift to a 3.3/5 V input; range on aluminium is ~40 % of the steel figure, so use a steel flag (the M4 screw heads would do) |')
w('| Optical slot interrupter on a small board (ITR9608 / TCST2103 class "endstop" boards) | $1-4 | 3.3-5 V logic directly; repeatable to ~0.1 mm (good homing reference); a 2 mm sheet flag passes THROUGH the slot, so overrun cannot damage it | open optics: dust; flag must be aligned to a 3-5 mm slot |')
w('| Hall sensor + magnet (A3144 / SS441 boards) | $1-3 | sealed, tiny | needs a magnet on the carriage; a stepper with a brake sits nearby (stray field) |')
w('| V-156-1C25 roller-lever switch (modelled) | $2-4 | no supply, NC contact = fail-safe on a broken wire, read by the MCU (controlled stop, section 12.1); audible click | lever geometry, +-1.2 mm OP tolerance vs 1.6 mm OT -> one depth setting per switch |')
w()
w('Recommendation: keep the mechanical switches as modelled, wired NC as INPUTS to the MCU (and to the driver\'s limit inputs only if it decelerates on them), never into the driver enable (section 12.1). If homing repeatability matters add one optical slot sensor at the bottom, reading a flag edge on the same shoe. If only one kind is wanted, two M8 inductive sensors looking at the shoe\'s two steel screw heads are the most forgiving to set up (any gap from 0.5 to 1.5 mm works, nothing to bend), at $3-8 each plus a divider to the logic level.')
w()

# ------------------------------------------------------------------ 11 lightening
w('## 11. Lightening pass (robot total too high; mass up high costs most)')
w()
BEFORE = {'upright_4080_R': 3.247, 'upright_4080_L': 3.247, 'rail_hgr15_R': 1.740, 'rail_hgr15_L': 1.740, 'foot (2 sole plates -> 2 side brackets)': 0.282, 'support_plate_bk': 0.172,
          'top_cap_plate': 0.427, 'bk12': 0.379, 'bf12': 0.266, 'ballscrew_sfu1610': 1.842, 'coupler': 0.050, 'motor_nema24': 1.950, 'motor_bracket': 0.207, 'tof400c': 0.003,
          'limit switches + mounts (x2) + cam shoe': 0.298, 'carriage_plate': 1.506, 'crossbar_4080': 1.867, 'bar end caps (x2)': 0.086, 'blocks HGH15CA (x4)': 0.720,
          'nut_housing_16h': 0.140, 'ballnut_sfu1610': 0.220, 'drag_chain': 0.231, 'screws + T-nuts': 0.82}
GROUP = lambda n: ('foot (2 sole plates -> 2 side brackets)' if n.startswith(('foot_bracket', 'clamp_bar', 'xbolt_backing', 'end_angle', 'rear_bar', 'link_plate')) else 'limit switches + mounts (x2) + cam shoe' if n.startswith(('limit_switch', 'switch_', 'cam_shoe')) else
                   'bar end caps (x2)' if n.startswith('bar_end_cap') else 'blocks HGH15CA (x4)' if n.startswith('block_') else n)
WHAT = {'top_cap_plate': '6.35 -> 4.75 mm; BF12 on M4 through-bolts + nylocs; cut down to a 50 mm tie strip', 'seat_angle_R': 'NEW (F02): steel seat angle', 'seat_angle_L': 'NEW (F02): steel seat angle', 'rear_guard': 'NEW (F07): rear guard, 5052 .040', 'bumper_lo': 'NEW (F05)', 'bumper_hi': 'NEW (F05)', 'carriage_plate': '2 windows in the web between the rails, truss windows in the -Y flange, 1 window in the +Y flange (bend lines, block/housing/seat bolt patterns untouched; >= 15 mm webs)',
        'crossbar_4080': 'standard 4080 -> light-series 4080, same outline and slots (section values UNVERIFIED)', 'limit switches + mounts (x2) + cam shoe': 'mounts redesigned (smaller blocks)',
        'foot (2 sole plates -> 2 side brackets)': 'HEAVIER: side brackets (user) + clamp bars, backing strips, 4 steel end angles, rear bars, link plates (reviewer option B + tie-in); all at plate level', 'screws + T-nuts': 'foot screws, cross-bolts and T-nuts',
        'upright_4080_R': 'no change: already the light series; 2 x 4040 fails stiffness (3.1)', 'upright_4080_L': 'no change', 'rail_hgr15_R': 'no change: 1200 mm is exactly the block travel + overrun', 'rail_hgr15_L': 'no change',
        'ballscrew_sfu1610': 'no change: 25 mm could come off the top end (0.04 kg), not worth a custom length', 'motor_nema24': 'no change (low: z 121)', 'support_plate_bk': 'no change: 110 x 100, filled by two bolt patterns',
        'motor_bracket': 'no change: flange is mostly motor bore already'}
if chk:
    zat = {}
    for lab, zc in (('mid', P.Z_MIN + P.STROKE / 2), ('max', P.Z_MAX)):
        for p in A.build(zc, chain_links=False):
            if p.kind != 'hw':
                zat.setdefault(GROUP(p.name), {}).setdefault(lab, []).append((p.mass, A.cq.Shape.centerOfMass(p.shape).z))
    after = {}
    for k, d in zat.items():
        m = sum(a for a, _ in d['mid'])
        after[k] = (m, sum(a * z for a, z in d['mid']) / max(m, 1e-9), sum(a * z for a, z in d['max']) / max(m, 1e-9))
    after['screws + T-nuts'] = (chk['mass']['mid']['hardware'], float('nan'), float('nan'))
    w('| Part | before kg (rev 2c) | after kg | change | CG z mid / top of travel | change in m.z at top of travel (kg.m) | what was done |')
    w('|---|---|---|---|---|---|---|')
    tb = ta = dmz = above = 0.0
    for k in sorted(after, key=lambda k: -(after[k][2] if after[k][2] == after[k][2] else 0)):
        b = BEFORE.get(k, 0.0); m, zm, zx = after[k]
        tb += b; ta += m
        d = (m - b) * zx / 1e3 if zx == zx else 0.0
        dmz += d
        if zx == zx and zx > 1000: above += b - m
        w(f'| {k} | {b:.3f} | {m:.3f} | {m-b:+.3f} | {"" if zm != zm else f"{zm:.0f} / {zx:.0f}"} | {d:+.2f} | {WHAT.get(k, "no change")} |')
    w(f'| **Total** | **{tb:.2f}** | **{ta:.2f}** | **{ta-tb:+.2f}** | | **{dmz:+.2f}** | |')
    w()
    v = chk['mass']
    w(f'- **Lift: 21.42 -> {v["mid"]["total"]:.2f} kg** ({v["mid"]["total"]-21.42:+.2f}); moving mass 4.91 -> {v["mid"]["moving"]:.2f} kg. Sum m.z min / mid / max: 12.64 / 15.01 / 17.42 -> {v["min"]["sum_mz"]:.2f} / {v["mid"]["sum_mz"]:.2f} / {v["max"]["sum_mz"]:.2f} kg.m.')
    w(f'- **Out from above z = 1 m with the carriage at the top of travel: {above:.2f} kg** (cap, crossbar, carriage plate, upper switch mount). With the carriage at mid travel only the cap and upper switch mount are above 1 m.')
    w(f'- Stiffness after lightening (sections 3.2-3.4): shoulder **{sh:.2f} mm** at case A (budget 4), fore-aft {rb["f_fa"]:.1f} Hz, sideways {rb["f_side"]:.1f} Hz on a rigid base (budget 4). Part of the change from rev 2c (1.87 mm, 10.4 / 9.2 Hz) is the softer side-bracket foot, not the lightening.')
    w('- Crossbar twist with the light profile: see section 4 (budget 2 mrad).')
    w()
w('**The 3 kg target is not met by free changes.** The lift was already built from the light upright profile, HGR15 instead of HGR20, a trimmed cap and thin sheet; what is left that is free is listed above. The remaining mass sits in purchased items whose replacement is a design decision, not a pocket:')
w()
w('| Option (NOT applied) | saves | of which above 1 m at top of travel | cost / risk |')
w('|---|---|---|---|')
w(f'| MGN15 rails + 4 MGN15H blocks instead of HGR15 | ~1.3 kg (rail 1.06 vs 1.45 kg/m, block ~0.09 vs 0.18 kg; UNVERIFIED) | ~0.5 kg | C0 ~9 kN per block still > 10 x the block load, but miniature rails are 2-row gothic-arch: far less tolerant of two rails 320 mm apart being out of parallel (non-expert alignment was a priority), M3 rail screws at 40 mm pitch (more T-nuts), softer; needs a re-layout of the carriage offset (block height 16 vs 28) |')
w(f'| Plain 80x40x3.2 tube uprights instead of 4080 light | ~1.2 kg | ~0.35 kg | passes stiffness (3.1) but every rail screw, bracket and mount becomes a located tapped hole or rivnut (~45 holes in two 1.36 m tubes) |')
w(f'| NEMA23 brake stepper (2 N.m) instead of NEMA24 3 N.m | ~0.4 kg (UNVERIFIED) | 0 (it is at z 121) | lift torque 0.48 N.m: fine; less stall thrust margin; new vendor model |')
w(f'| LIFT_L 1000 instead of 1200 (section 5) | ~1.9 kg | ~0.8 kg | loses 200 mm of stroke: J2 top 1340 instead of 1540 |')
w(f'| One block per rail | 0.36 kg | 0.36 kg | rejected: block pitch moment 52 N.m static on MP 140 N.m (2.7 x) but 3 g crash 156 N.m exceeds it, and the carriage rotates ~2 mrad |')
w(f'| Uprights stopped right above the top of travel | 0.19 kg | 0.19 kg | BF12 and the cap would have to drop 40 mm, into the carriage plate\'s top hard stop |')
w()
w('MGN15 + NEMA23 on top of what is applied would reach about 3 kg; both need vendor models and a decision on alignment tolerance, so they are flagged in OPEN_ISSUES rather than built.')
w()

# ------------------------------------------------------------------ 12 review fixes
w('## 12. Review fixes (`cad/review/ADVERSARIAL_REVIEW.md`, 2026-11-26)')
w()
w('### 12.1 End of travel: controlled stop, speed caps, bumpers (F05)')
w()
a_st, t_l = P.STOP_DECEL, P.STOP_LATENCY
s_bump = P.END_CLEAR - P.BUMPER_T - P.SW_TRIP_BEYOND            # switch trip -> first bumper contact
s_metal = P.END_CLEAR - P.SW_TRIP_BEYOND                         # switch trip -> metal stop
s_stop = lambda v: v * t_l + v * v / (2 * a_st)
v_fit = lambda s: -a_st * t_l + math.sqrt((a_st * t_l) ** 2 + 2 * a_st * s)
v_hit = lambda v, s: math.sqrt(max(0.0, v * v - 2 * a_st * (s - v * t_l))) if s > v * t_l else v
w(f'Over-travel budget: the switch trips {P.SW_TRIP_BEYOND} mm past the end of the stroke, the plate edge touches the {P.BUMPER_T:.0f} mm polyurethane bumper {P.END_CLEAR - P.BUMPER_T:.0f} mm past it and metal {P.END_CLEAR:.0f} mm past it: **{s_bump:.1f} mm from trip to bumper, {s_metal:.1f} mm to metal.** Controlled stop: {t_l*1e3:.0f} ms latency (switch -> MCU -> driver) + {a_st/1e3:.0f} m/s2.')
w()
w('| Speed at the trip | stopping distance mm | stops before the bumper? | before metal? | speed into the bumper |')
w('|---|---|---|---|---|')
for v_ in (200.0, P.V_MAX, P.V_END):
    sd = s_stop(v_)
    w(f'| {v_:.0f} mm/s{" (V_MAX, 900 rpm cap)" if v_ == P.V_MAX else " (V_END, end-zone cap)" if v_ == P.V_END else " (old 5 s stroke)"} | {sd:.1f} | {"yes" if sd <= s_bump else "no"} | {"yes" if sd <= s_metal else "no"} | {"-" if sd <= s_bump else f"{v_hit(v_, s_bump):.0f} mm/s"} |')
w()
J_rot = 9.0e-5 + math.pi / 32 * 7850 * P.SCREW_L / 1e3 * (P.SCREW_D / 1e3) ** 4 + 1.0e-5      # rotor (UNVERIFIED ~900 g.cm2) + screw + coupler, kg.m2
F_dec = (m_near + m_carr) * (g + a_st / 1e3)
T_dec = F_dec * P.LEAD / 1e3 * 0.9 / (2 * math.pi) + J_rot * (a_st / 1e3) / (P.LEAD / 1e3) * 2 * math.pi
w(f'- Largest speed that stops before the bumper: **{v_fit(s_bump):.0f} mm/s**; before metal {v_fit(s_metal):.0f} mm/s. So from 200 mm/s ({s_stop(200.0):.1f} mm) or even the 150 mm/s cap ({s_stop(P.V_MAX):.1f} mm) the stop does NOT fit: **firmware caps the speed at {P.V_END:.0f} mm/s within {P.END_ZONE:.0f} mm of each end of the stroke** ({s_stop(P.V_END):.1f} mm stop, {s_bump - s_stop(P.V_END):.1f} mm spare). Slowing from 150 to 100 mm/s takes {(P.V_MAX**2 - P.V_END**2)/(2*a_st):.1f} mm, so the ramp starts just outside the zone. Homing approach <= 20 mm/s.')
w(f'- Torque for that stop, descending with 6 kg per arm: ({m_near + m_carr:.1f} kg x {g + a_st/1e3:.1f} m/s2) through the screw + {J_rot*1e4:.1f} kg.cm2 of rotor, screw and coupler -> **{T_dec:.2f} N.m** at {P.V_END/P.LEAD*60:.0f} rpm, against 3 N.m holding (speed-torque curve UNVERIFIED, OPEN_ISSUES).')
w(f'- **Wiring (replaces the old recommendation):** the two NC switches are inputs to the lift MCU (and to the driver\'s limit inputs only if the driver decelerates on them). On a trip the MCU commands the controlled stop above, then drops the brake (24 V off), then may disable the driver once the brake has engaged (>= 100 ms). **Never cut the driver enable on the live vertical load:** a disabled closed-loop stepper is free, the screw back-drives (back-drive torque {T_back:.2f} N.m) and the load falls for the 20-50 ms the brake needs to engage.')
w(f'- Firmware soft limits at the stroke ends (0 and {P.STROKE:.0f}); the switches are only ever reached on a position fault. Driver current limited to {P.I_END:.0%} inside the end zones (stall thrust {stall:.0f} -> {stall*P.I_END:.0f} N, also F07), full current elsewhere.')
w(f'- **Bumpers:** 2 mm polyurethane 90A pads bonded to the BK12 face under the plate\'s notch edge and to the BF12 face above its top edge (modelled, `bumper_lo` / `bumper_hi`). At stall ({stall:.0f} N on about 4.75 x 38 mm) the pad sees ~{stall/(4.75*38):.0f} MPa and squeezes roughly 0.5-0.8 mm, so the plate stops before metal.')
w()
w('### 12.2 Driver supply, brake supply, service release (F06, F16)')
w()
w('- **Pack:** 13S Li-ion charges to 54.6 V (16S LFP 58.4 V), plus regen spikes from 18 QDD actuators and the wheels. The CL57T class driver (24-48 V, some listings 50 V) is NOT acceptable.')
w('- **Driver spec:** closed-loop stepper driver for the 24HS34-5004D-E1000 (5.0 A, 1000-line encoder), **rated >= 80 VDC input**, with a run-time current reduction (or Modbus current setting) for the end zones and a max-speed parameter for the 900 rpm cap. Candidates, all **UNVERIFIED (datasheets not opened)**: StepperOnline CL86T (V4.x), listed 30-100 VDC / 24-80 VAC, same encoder family as the motor; Leadshine CS-D808, listed 24-80 VDC (no margin at 80). Check: input range, encoder compatibility with the E1000 motor, current set to 5.0 A, a limit / quick-stop input that decelerates.')
w('- On the 48 V bus at the driver: TVS (~64 V standoff) + bulk capacitor; the bus-level brake resistor / clamp is an electrical-architecture item (base / integration).')
w('- **Brake supply:** 24 V DC for the B280 brake (coil power UNVERIFIED, assume < 10 W) from a small 48 -> 24 V DC-DC (>= 1 A), switched by the safety relay so it drops with the e-stop; flyback diode + 24 V TVS in series across the coil (fast release; a plain diode slows the brake by tens of ms). Sequence: enable driver -> hold -> release brake (24 V on) -> move; stop: decelerate -> zero speed -> brake (24 V off) -> >= 100 ms -> driver may be disabled. E-stop = category 1: controlled stop first, brake and power after a timed delay (safety relay with delayed contacts).')
w('- **Service brake release (F16):** a 2-pin 24 V service connector in parallel with the brake coil (diode-isolated from the DC-DC) and a momentary BRAKE RELEASE push-button in series with it, both on the motor bracket / base harness. With the robot dead: (1) take the arms off or prop the crossbar, (2) unplug the motor phases and fit a shorting plug (shorted windings brake the motor dynamically, speed limit UNVERIFIED), (3) plug in any 24 V >= 1 A supply, hold the button and lower the carriage by hand. Releasing the button re-applies the brake.')
w()
w('### 12.3 Crush and shear points (F07)')
w()
MOVING = ('carriage_plate', 'crossbar', 'cam_shoe', 'ballnut', 'nut_housing', 'block_', 'hw_carriage', 'drag_chain', 'seat_angle', 'bar_end_cap')
ACCESS = {'bk12': 'between the uprights behind the carriage: from behind only -> rear guard', 'support_plate_bk': 'between the uprights: rear guard',
          'motor_bracket': 'between the uprights, low: rear guard', 'motor_nema24': 'between the uprights, low: rear guard', 'hw_fixed_heads': 'mostly between the uprights: rear guard',
          'foot_bracket_L': 'side of the lift at plate level under the flange: reachable from the side; end-zone speed + current cap, edge trim on the flange lower edges',
          'foot_bracket_R': 'side of the lift at plate level under the flange: reachable from the side; end-zone speed + current cap, edge trim',
          'switch_mount_lo': 'behind the +Y upright, low: rear guard', 'limit_switch_lo': 'behind the +Y upright, low: rear guard', 'switch_lever_lo': 'rear guard',
          'switch_mount_hi': 'behind the +Y upright at about 1.25 m: NOT guarded (printed cover over the upper switch: OPEN)', 'limit_switch_hi': 'upper switch: NOT guarded (OPEN)',
          'switch_lever_hi': 'upper switch: NOT guarded (OPEN)', 'bf12': 'top of the lift, at the top stop: above head height; end-zone cap', 'top_cap_plate': 'top of the lift; end-zone cap',
          'bumper_lo': 'the hard stop itself (between the uprights)', 'bumper_hi': 'the hard stop itself (top)', 'upright_4080_L': 'sliding past (constant gap), the drag chain lies on it', 'upright_4080_R': 'sliding past (constant gap)',
          'rail_hgr15_L': 'sliding past (constant gap)', 'REF_base_plate': 'under the carriage at the bottom stop', 'switch_mount': 'rear guard', 'backing': 'between the uprights: rear guard', 'rear_guard': 'the guard itself'}
if chk:
    rows12 = []
    for k, (gap, at) in chk['clearances'].items():
        a_, b_ = k.split(' | ')
        mv_a, mv_b = a_.startswith(MOVING), b_.startswith(MOVING)
        if mv_a == mv_b or gap >= 25.0:
            continue
        fx = b_ if mv_a else a_
        rows12.append((gap, a_ if mv_a else b_, fx, at))
    w(f'Moving-to-fixed gaps under 25 mm (finger rule: >= 25 mm, or <= 4 mm behind a guard) from the clearance sweep: **{len(rows12)} pairs**.')
    w()
    w('| gap mm | moving | fixed | where (min) | access / protection |')
    w('|---|---|---|---|---|')
    for gap, mv_, fx, at in sorted(rows12):
        w(f'| {gap:.2f} | {mv_} | {fx} | {at} | {ACCESS.get(fx, "")} |')
    w()
w('- **Rear guard: DELETED (rev 4b, user):** the column enclosure shell must close the back of the lift from the plate to about 400 mm (z 59..445) with openings <= 6 mm or >= 20 mm from the hazard (cad/enclosure/BRIEF.md). Until the shell exists, the gaps listed above behind the uprights are open; the end-zone speed and current caps remain.') if not P.GUARD_ENABLED else w(f'- **Rear guard (built, `rear_guard`):** 5052 .040, 2 bends, 0.40 kg: back panel {P.XB - P.GUARD_X:.0f} mm behind the upright back faces from {P.GUARD_Z[0] - P.PLATE_TOP_Z:.0f} to {P.GUARD_Z[1] - P.PLATE_TOP_Z:.0f} mm above the plate, side returns on the upright outer faces (stepped over the foot brackets), 1 x M4 T-nut per side. It sits 4 mm behind the lower switch mount and 32 mm behind the cam shoe; 6 mm sight / vent slots (ISO 13857: a 6 mm slot needs >= 20 mm to the hazard). Two screws off to reach the chain and switches. Base keep-out: x {P.GUARD_X - P.GUARD_T:.0f}..{P.GUARD_X:.0f}, |y| <= {P.GUARD_Y + P.GUARD_T:.0f}, z {P.GUARD_Z[0]:.0f}..{P.GUARD_Z[1]:.0f}.')
w(f'- What is not guarded: the carriage flange lower edges against the foot bracket tips at the bottom stop (side access), and the upper switch zone. Protection there: end-zone speed {P.V_END:.0f} mm/s and current {P.I_END:.0%}, a push-on rubber edge trim on the flange lower edges (not on the web, which runs 2.4 mm past the motor bracket behind the guard), and a printed cover over the upper switch (OPEN).')
w()
w('### 12.4 Rail alignment and landing flatness (F03)')
w()
h_b = P.Z_MIN + P.BLOCK_Z[0] - P.PLATE_TOP_Z
th_l = P.PLATE_FLATNESS / (2 * P.UPRIGHT_Y)
F_l = 3 * E * P.UPR_I_SIDE * (th_l / 2) / h_b ** 2
F_l2 = 3 * E * P.UPR_I_SIDE * (P.FOOT_PAD_COPLANAR / (2 * P.UPRIGHT_Y) / 2) / h_b ** 2
w(f'- **Master / slave:** the -Y rail is the master (gauged 12.5 mm from its upright\'s inner edge at every screw, tightened middle-out). The four +Y (slave) block screws sit in **{P.SLAVE_SLOT:.0f} mm slots along Y** (+-1 mm) under washers: snug, run the carriage over the full stroke twice, tighten at mid stroke; then tighten the slave rail screw pairs with the carriage next to each ("follow the master"). The rail itself still moves only +-0.25 mm on its M4 (d4.5 holes), so an extrusion bow beyond that (typ. 0.3-0.5 mm/m, UNVERIFIED) stays in.')
w(f'- **Landing flatness (request to base):** plate flat within **{P.PLATE_FLATNESS} mm** over the lift landing (x COLUMN_X-86 .. COLUMN_X+128, |y| <= 224), and the 12 foot pads coplanar within **{P.FOOT_PAD_COPLANAR} mm** once the lift sits on them (feeler under each pad before the M8s go in; shim with {P.SHIM_T[0]} / {P.SHIM_T[1]} mm stainless washers). Why: {P.PLATE_FLATNESS} mm across the {2*P.UPRIGHT_Y:.0f} mm stance leans the uprights {th_l*1e3:.2f} mrad apart; the carriage holds them parallel, so at the bottom of travel (lowest block {h_b:.0f} mm above the plate) the two light uprights push about **{F_l:.0f} N** sideways into the blocks ({F_l2:.0f} N at {P.FOOT_PAD_COPLANAR} mm). That is small for the blocks (C0 {P.HG["C0"]/1e3:.0f} kN) but shows as drag at the bottom; 0.5 mm would double it. Twist of one upright against the other (fore-aft lean) is taken by the thin carriage web twisting (about 0.6 N.m per mrad): negligible.')
w(f'- **Acceptance before the motor goes on (PARTS step 8a), UNVERIFIED targets:** with the nut housing loose, push the carriage up and down over the full stroke with a spring scale: (F_up - F_down) / 2 <= **{P.DRAG_ACCEPT["rails_N"]:.0f} N** and no spot above {P.DRAG_ACCEPT["peak_ratio"]} x the average. With the screw coupled (motor off, brake released), drag torque at the coupler averaged up/down <= **{P.DRAG_ACCEPT["screw_Nm"]} N.m**, no tight spot above {P.DRAG_ACCEPT["peak_ratio"]} x. If it fails: loosen the slave block screws, re-run the stroke, re-tighten; then check the landing with a feeler.')
w()
w('### 12.5 Fasteners (user rule: metric, M4 + M8 in our parts, one head style)')
w()
from collections import Counter
cnt = Counter(P.HW[s_.spec][0] for s_ in A.fixed_screws() + A.carriage_screws())
w(f'**Before (rev 3b): {P.FASTENERS_BEFORE["screws"]} screws in {P.FASTENERS_BEFORE["specs"]} specs, socket AND button heads** (+ 4 self-tapping M5 in the end caps that were not counted). **After: {sum(cnt.values())} screws in {len(cnt)} specs, all ISO 4762 socket head caps.**')
w()
w('| Spec | qty | where | why this size |')
w('|---|---|---|---|')
WHY = {'M8x25 SHCS': 'our M8 everywhere: base-plate hold-downs (plate threads M8), cap, end caps, seat angles', 'M8x16 SHCS': 'foot hold-downs into the 9.53 plate (6.35 steel bracket / angle only)', 'M8x65 SHCS': 'cross-bolts, class 10.9, lock nuts',
       'M6x16 SHCS': 'FORCED by the slot-8 extrusion (foot brackets, end angles: preloaded friction joints; M8 does not pass a slot-8 opening)',
       'M6x20 SHCS': 'FORCED by slot 8 (BK12 plate: friction vs stall thrust; crossbar seat: crash preload)', 'M6x40 SHCS': 'FORCED by BK12 (d6.6 / d11 counterbores)',
       'M5x16 SHCS': 'FORCED by the DSG16H housing threads (housing + ball nut)', 'M4x10 SHCS': 'forced M4 by HGH15CA blocks; motor, cam shoe, chain end on the same length',
       'M4x12 SHCS': 'T-nut joints with a thin part (chain fixed end, guard)', 'M4x16 SHCS': 'motor bracket T-nuts (was M6)', 'M4x20 SHCS': 'forced by HGR15 (rails); switch mounts on the same length (was M5)',
       'M4x35 SHCS': 'BF12 through-bolts + nylocs (was M5 tapped)', 'M3x20 SHCS': 'FORCED by the Omron switch', 'M3x10 SHCS': 'FORCED by the ToF board'}
for k in sorted(cnt, key=lambda s_: (-int(s_[1:].split('x')[0]), float(s_.split('x')[1].split()[0]))):
    grp = sorted({s_.group for s_ in A.fixed_screws() + A.carriage_screws() if P.HW[s_.spec][0] == k})
    w(f'| {k} | {cnt[k]} | {"; ".join(grp)} | {WHY.get(k, "")} |')
w()
w('- Nuts: M8 DIN 985 x 4 (seat angles), M4 DIN 985 x 4 (BF12), M3 hex x 4 (switches). Washers (no M8 washers since rev 4): DIN 125 M4 x 18 (16 blocks, 2 chain), M8 x 8.')
w('- Why not fewer M6: a slot-8 T-nut takes at most M6. Where the joint needs preload for friction (foot, end angles, BK12 plate, seat) 4 x M4 would give about 60 % of the clamp; the foot margins of 2.3 (3.0 tight, 1.8 with a screw loose) and the BK12 thrust margin (1.8) would drop to about 1.1-1.8. The M6s are on bought interfaces or slot joints only; our own sheet parts carry no M6 tap.')
w(f'- Screw count went up by {sum(cnt.values()) - P.FASTENERS_BEFORE["screws"]}: +4 M8 seat-angle bolts (F02), +2 guard screws (F07), +4 end-cap screws now counted (were 4 self-tappers); -2 ball-nut screws (4 of 6 holes used), -1 chain screw.')
w()
w('### 12.6 Other review items')
w()
w('| Item | Disposition |')
w('|---|---|')
w(f'| F19 block screw engagement 0.81 D | M4x10 + DIN 125 washer: {P.T_CARR + P.WASHER_T - 0:.2f} under the head, {10 - P.T_CARR - P.WASHER_T:.2f} mm engaged of 5 (1.11 D), {5 - (10 - P.T_CARR - P.WASHER_T):.2f} mm short of the bottom. |')
w('| F22 22 rail T-nuts fall down the slot | spring-ball (drop-in, self-holding) T-nuts in every upright slot; set at pitch with a rod. |')
w(f'| F23 2 mm of rail at the hard stops, friction-held BK12 plate | rail margin balanced to {P.RAIL_END_MARGIN:.1f} mm each end ({P.RAIL_END_MARGIN - P.END_CLEAR:.1f} at metal); positive stop under the BK12 plate (2.5). Rail end-stops not added. |')
w('| F24 chain touches the +Y upright / 1.9 mm from fixed heads | the 0.00 is the fixed run lying on the upright it is screwed to (by design: rejected). The 1.9 mm fixed head is the chain\'s own fixed-end screw, inside its end link: also by design. |')
w('| F35 seat T-nuts slide when the bar is off | spring-ball T-nuts (7.1). |')
w('| F36 BF12 on M5 tapped in 4.75 5052 | M4x35 through BF12 and the cap, nylocs on top (2.5). |')
w('| F37 TAB_HOLE_Y comment said "M6 tapped" | fixed: d6.6 clearance into T-nuts. |')
w(f'| F38 6 kg-per-arm case left out of the screw load | {W_drive:.0f} N used for drive and brake (2.2). |')
w()

# ------------------------------------------------------------------ 13 arm rev 4 spaces
w('## 13. Arm rev 4 spaces vs the lift (`arm_clearance.py`, every carriage height)')
w()
_ac = json.load(open(os.path.join(P.HERE, 'out', 'arm_clearance.json'))) if os.path.exists(os.path.join(P.HERE, 'out', 'arm_clearance.json')) else None
if _ac:
    for ln in _ac['spaces']:
        w(f'- {ln.strip()}')
    w()
    w('| Space | nearest lift parts (gap mm, at) |')
    w('|---|---|')
    for k, v in _ac['by_space'].items():
        w(f'| {k} | ' + '; '.join(f'{pn} {d:.1f} ({at})' for d, pn, at in v[:4]) + ' |')
    w()
    w(f'**All spaces clear: {"yes" if _ac["all_clear"] else "NO"}.** Changes made for them: rear guard top lowered to z {P.GUARD_Z[1]:.1f} (its side returns at |y| 177..{P.GUARD_Y + P.GUARD_T:.0f} were inside the fold-back space at the bottom stop); cap plate front edge cut back to x {P.CAP_X[1]:.1f} (it touched a stool assumed x +-76 at the top of travel). Tightest (arm rev 6 JB space): {min(((d, pn, at) for d, pn, at in _ac["by_space"].get("JB bracket", [(999, "-", "-")])), default=(999, "-", "-"))} (gap mm, lift part, height).')
    w()

open(os.path.join(P.HERE, 'CALCS.md'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
