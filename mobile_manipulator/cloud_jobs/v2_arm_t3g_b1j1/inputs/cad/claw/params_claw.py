"""Claw rev 5 ("YAM sibling", PRINTED racks and pinion: cost-down option A; rev 4.2 = bought steel racks, archived in rev4_2/):
parameters. mm, g, N. Owner: claw agent. rev1 ... rev4_2 archived in rev1/ ... rev4_2/. Strength study: PRINTED_RACK_STUDY.md.
CLAW FRAME: origin = centre of the J6 (RS05) OUTPUT face, +Z = tool axis away from the arm, +X = jaw travel,
+Y = thickness = "UP" at J6 = 0 (the wrist camera stands on the +Y side, both cables leave on +Y).
RS05 claw motor + 2 x MGN9H (kept), one printed module-2 pinion ring on a printed hub, two opposed printed racks (PA12-CF FDM,
tooth profile in the build plane), 95 mm opening, A-frame printed fingers with rubber pads. Fabrication: 3 laser-cut plates
(H1, H2, base plate) + bought stock parts + prints. No turned / milled / EDM parts, no configured-to-order gearing.
Load path: J6 output -> H1 spacer + H2 wrist plate -> 3 standoffs round the claw motor -> base plate -> rails -> carriages ->
racks -> fingers. The claw motor hangs from the base plate by its stator face and carries no external load."""
import math, os

# ------------------------------------------------------------------ top level
OPENING = 95.0
STROKE = OPENING / 2.0
PAD_H, PAD_W, PAD_T = 75.0, 20.0, 3.0          # rev 5c: YAM-style long fingers, pad 75 (rev 5b: 38.5); TPU pad 3.0 thick incl. 1.0 ribs
PAD_RIB, PAD_DOVE = 1.0, (10.0, 7.0, 1.6)      # rib height; dovetail on the pad back: wide 10 / narrow 7 / depth 1.6 (slides down from the top)
FINGER_EXT = 36.5                               # rev 5c: fingertip 36.5 further out than rev 5b
F_PEAK = 400.0                       # N per jaw: crash / overload case that is checked

# ------------------------------------------------------------------ sheet stock (SendCutSend, research/fab_and_models.md A1)
STOCK = {'al063': ('5052-H32', 1.60), 'al6061_063': ('6061-T6', 1.60), 'al6061_125': ('6061-T6', 3.18),
         'st059': ('mild steel A1008', 1.50), 'st104': ('mild steel A1008', 2.64)}
T_H1, T_H2, T_PLATE = 3.18, 3.18, 3.18           # rev 5: H1 .063 -> .125 6061 (screw-type study: J6 screws M4 x 10); rev 5d: H2 in 7075-T6 .125 (FEA)
YIELD_7075 = 503.0
T_BRK = 4.06                                    # camera bracket: 5052-H32 .160, bent (SendCutSend); rev 5d FEA (L notch / foot): was .125
# clearance holes (user rule 2026-11-26): M2 2.4, M3 3.2, M4 4.2. EXCEPTIONS (fixed-fastener stack-up between two laser / bought
# hole patterns cannot hold the 0.2 mm diametral float): J6 H1 + H2 (4.5), base plate on the RS05 stator (3.4), base plate on the
# 3 standoff studs (4.5), hub on the RS05 rotor (4.5), camera bracket foot on the base plate (3.7).
D_M2, D_M3, D_M4 = 2.4, 3.2, 4.2
D_M3_X, D_M4_X, D_BRK_X = 3.4, 4.5, 3.7
WASH_M4_T, WASH_M4_D, WASH_M3_T, WASH_M3_D = 0.8, 9.0, 0.5, 7.0   # DIN 125 M4 (J6 heads); DIN 433 M3 (stator heads)

# ------------------------------------------------------------------ RS05 (official STEP measured, out/measure_rs05.txt; manual 260713)
# output flush with the stator face; output 6x M4 PCD 24 (STEP: 6.25 deep; 3.5 used as the usable depth, as the arm measured on
# the RS04) + 3 integral pins dia 4 on PCD 19 standing 2.7 proud (2.9 long);
# stator 8x M3 PCD 41.5 (2.5 lead-in + 5.5 thread) at 22.5 + 45k deg; rear 4x M3 PCD 38.5; XT30(2+2) socket pocket at
# vendor 180 deg, 6..12 mm above the rear face, 7 mm deep. Rotor-to-stator gap at r 17.5.
ACT = dict(name='RS05', od=46.0, length=44.0, out_pcd=24.0, pin_pcd=19.0, pin_d=4.0, pin_h=2.9, out_depth=3.5,
           front_pcd=41.5, front_leadin=2.5, front_depth=5.5, rotor_r=17.5, mass=191.0, t_rated=1.6, t_peak=5.5,
           brep='RS05.brep', z_rear_vendor=-13.5, price=110, sock_ang_vendor=180.0, sock_z=(6.0, 12.0))
MOT_ROT = -90.0                      # socket to +Y (the cable / camera side). Stator holes stay at 22.5 + 45k.
# J6 = RS05 output: 6x M4 PCD 24 at 0 + 60k, 3.5 deep; dowels PCD 19 at 30/150/270, 2.9 proud; stator ring from r 17.5, flush
# rev 4.2 (user rule: NO dowels / pins): all 6 output threads used, ISO 273 medium clearance holes dia 4.5 in H1 + H2; torque by
# clamp friction only. J6's 3 integral pins pass through relief holes and locate nothing.
J6_PCD, J6_PIN_PCD, J6_THREAD = 24.0, 19.0, 3.5
J6_SCREW_ANG = (0.0, 60.0, 120.0, 180.0, 240.0, 300.0)
J6_PIN_ANG = (30.0, 150.0, 270.0)
J6_PIN_H = 2.7                       # proud of the output face (STEP)
PIN_RELIEF_H1, PIN_RELIEF_H2 = 5.0, 4.6   # relief holes for the dia 4 pins (H2: pins enter 1.1 mm; 4.6 keeps a 1.5 mm web to the screw holes)
J6_PRELOAD, MU_AL = 2500.0, 0.15     # N per M4 x 8 8.8 at 2.5 N.m (3.2 mm engagement); dry aluminium on aluminium, conservative
# ------------------------------------------------------------------ plate rule (user, 2026-11-26): no sharp internal corners
R_INT, R_INT_TIGHT = 3.0, 1.5        # internal corner radius on every plate part; tight value only where 3 does not fit
# ------------------------------------------------------------------ guides: HIWIN MGN/MGW catalogue 2023 (as rev3)
# rev 5b (user: rail moment utilisation <= 0.7, conservative model): MGN12H replaces MGN9H. Ratings from a HIWIN-interchangeable
# listing (lily-bearing.com MGN12H: C0 5.9 kN, MR 38.4, MP = MY 37.49 N.m) - VERIFY against the HIWIN MGN/MGW catalogue 2023.
# Dimensions: HIWIN MGN12H (H 13, H1 3, W 27, B 20, C 20, L 45.4, M3 x 3.5; rail 12 x 8, holes 3.5 / 6 x 4.5 c'bore, pitch 25).
G9 = dict(name='MGN9H', H=10.0, H1=2.0, W=20.0, B=15.0, C=16.0, L=39.9, L1=29.9, thread=3.0, WR=9.0, HR=6.5, h=3.5, P=20.0,
          D=6.0, d=3.5, C0=4020.0, M0X=19.6, M0Y=18.6, M0Z=18.6, block=30.0, rail_per_m=380.0, k=56.0, price=15)
G = dict(name='MGN12H', H=13.0, H1=3.0, W=27.0, B=20.0, C=20.0, L=45.4, L1=32.4, thread=3.5, WR=12.0, HR=8.0, h=4.5, P=25.0,
         D=6.0, d=3.5, C0=5900.0, M0X=38.4, M0Y=37.5, M0Z=37.5, block=54.0, rail_per_m=650.0, k=80.0, price=18)
# ------------------------------------------------------------------ gearing (PRINTED, PRINTED_RACK_STUDY.md)
# module 2, 20 deg, pinion 12 teeth with profile shift +0.4 (no undercut: x_min 0.294), pitch radius 12; rack face 14, tooth 4.5 high.
# Print: PA12-CF (Bambu PAHT-CF class) FDM, 100 % infill, tooth profile in the build plane (claw Z = build axis) for racks and ring.
MODULE, PINION_Z, PROFILE_X, PA_DEG = 2.0, 14, 0.4, 20.0     # rev 5c: 14 teeth (r 14): one-jaw force at 3.5 N.m 292 -> 250 N (MGN12H <= 0.7 with the longer fingers)
R_P = MODULE * PINION_Z / 2.0                                     # 12.0
R_TIP = R_P + MODULE * (1 + PROFILE_X); R_ROOT = R_P - MODULE * (1.25 - PROFILE_X)   # 14.8 / 10.3
ROOT_FILLET = 0.6                    # 0.3 m root radius on rack and ring (ring: trochoid generated by a 0.6 tip-radius cutter)
TIP_RADIUS = 0.3                     # rack tooth tip corners (printable; contact ratio 1.42 with it, 1.52 sharp)
# rev 5e (FEA 2026-11-28: the printed PA12-CF racks failed, teeth 1.25 / 0.80 and body 0.98 / 0.63, layer-limited):
# LASER-CUT 7075-T6 RACK STACK, 4 identical .125 plates (7075 over 6061: Hertz contact vs the 304 pinion, 6061 first-yield SF 1.31 at 5.5 N.m) (teeth + body in one profile, root space 1.32 at the root fillet), on a
# vendor-bent 5052-H32 .050 LUG PLATE (the end-stop tab) that sits between the carriage and the stack. Printed rack archived in rev5d_printed_rack/.
T_RP, N_RP = 3.175, 4                # 7075-T6 .125 rack plates (same stock as H2)
RHO_7075 = 2.81
T_LUGP, LUGP_RI = 1.27, 1.0          # 5052-H32 .050 lug plate; bend inner radius 1.0 (SCS, confirm at quote), K 0.44
RACK_B = T_LUGP + N_RP * T_RP        # 13.97: carriage top -> rack top (rev 5d printed: 14.0)
RACK_CUT_FRONT = (2.0, 36.0)         # rev 5e mass: front block outboard of the finger foot (x > 2, y > 36) cut away
RACK_CUT_REAR = (-47.0, 25.0)        # rev 5e mass: rear overhang behind the carriage (x < -47, y > 25) cut away
RACK_WINDOWS = ((-29.1, -18.4, 20.0, 44.0), (-44.0, -38.4, 20.0, 44.0))   # rev 5e mass: 2 windows over the carriage (between the screw columns), R3 corners, 3 mm webs
RACK_SCREW_OUTER = ('btn3', 14)      # rev 5e (FOV): the 2 OUTER rack screws (y 43.5, camera side) sink into a dia 6.4 slot in the TOP plate, head on a DIN 433
                                     # on plate 3 (top 1.0 under the rack top); the inner pair stays M3 x 16 through all 4 plates (clamps the top plate)
RACK_SCREW = ('btn3', 16)            # rev 5e: 4x ISO 7380 M3 x 16 from the top through the whole stack into the carriage (no washer, no c'bore:
                                     # heads 1.65 high stay 1.5 under finger B's bridge)
BACKOFF = 0.20                       # rev 5c: 0.20 model back-off (14T ring: clean flank gap at every phase); 0.15 flank gap per mesh
T_LIMIT_NM = 3.5                     # REQUIRED firmware torque limit on the claw motor (study: without it one blocked jaw sees 5.5 N.m)
# hub (one print) on the RS05 rotor: flange under 6x ISO 7380 M4 x 8 + the rotor's own 3 pins, round neck with a nut pocket,
# collar (ring seat), hexagon neck AF 15 through the ring; M4 x 25 through-bolt + washer on top, M4 nut trapped in the pocket.
HUB_D, T_FLANGE = 33.0, 4.3           # 4.3 + 0.8 DIN 125 under the M4 x 8 button heads: 2.9 engaged, 0.6 short of the 3.5 thread bottom
HUB_SCREW_ANG = tuple(30.0 + 60.0 * k for k in range(6))          # all 6 rotor threads (claw frame, MOT_ROT applied)
NECK_D, COLLAR_D, HEX_AF, HEX_FIT = 16.0, 18.4, 15.0, 0.05         # ring bore = hexagon AF 15.05 (review fix 2; tune on a test coupon)
NUT_AF, NUT_H, NUT_POCKET_AF = 7.0, 3.2, 7.2                        # finger slots: slide fit
HUB_NUT_POCKET_AF = 6.9                                             # (rev 5b printed hub only)
# rev 5c (solid FEA, 2026-11-27): the PRINTED hub fails the 5.5 N.m one-jaw case at the head-pocket / neck junction (65-74 MPa
# across layers, factor ~0.4, singular). The hub is now CNC-MACHINED 6061-T6 (outside service), same envelope: the pinion bolt
# threads into an M4 tapped hole in the hub (no nut), rotor pins in dia 4.05 reamed-fit holes, R1.0 at every pocket / neck edge.
# NOTE: this is the claw's ONE machined part (user rule was laser + bought + printed); chosen as the cheapest way to pass.
HUB_MACHINED = False                 # rev 5d: the CNC hub is gone (user): laser disc + merged printed pinion/hub
HUB_MERGED = False
# rev 5d (user): LASER-CUT 304 STAINLESS PINION, a stack of 8 x .074 (1.88) plates (5 full + 3 rings with a dia 16.4 head pocket on top),
# on 3 laser 6061 spacer plates (.125 scalloped over the rotor button heads, .250, .100), on the 6061 .190 disc, clamped by 3x M4 x 25.
T_PP, N_PP, N_PP_RING, PP_RING_D = 1.88, 7, 2, 16.4      # 7 plates (face 13.16, all engaged with the 14 rack), the top 2 are rings
PP_WIN = None                        # (lightening windows removed: FEA peak 1.76 at their inner edge at 5.5 N.m; they saved ~6 g)
SPACERS = ((3.18, 'scallop'), (0.76, 'skirt'), (6.35, 'plain'), (2.03, 'plain'))   # 6061-T6 .125 / 304 .030 SPLASH SKIRT / 6061 .250 / .080
SKIRT_D, SKIRT_ID = 38.5, 18.0      # rev 5d waterproof #9: skirt overhangs the dia 34.5 plate hole by 2.0 (1.1 under the stop lugs, 0.75 inside the carriages)
SPACER_D = 24.6
HUB_TAP_Z = (2.0, 10.0)                                             # M4 thread from Z_CAP1 - 25 + 0.5 ... (relative to the bolt tip)
WASHER_D, WASHER_T = 21.0, 1.5                                      # ring clamp washer: laser-cut steel .059, dia 21 (> hexagon corners 17.4): the bolt clamps the RING
T_HCLAMP = 0.8                                                      # hub: a DIN 125 M4 steel washer under each button head, in an open pocket (review fix 4;
# a one-piece steel clamp ring was tried: it caps the neck root at dia 16 and the hub fails the jam case, see PRINTED_RACK_STUDY 5)
HUB_POCKET_D = 8.4                                                  # rev 5d: blind pockets from below over the button heads + ISO 7092 (dia 8)
NECK2_D = 24.6                                                      # rev 5d: neck dia 24.6 (= 14T root dia) up into the teeth
HUB_FILLET = 3.0; BED_CHAMFER = 0.4                                 # neck-root fillet; 0.4 x 45 on printed bed faces (elephant foot)
BOLT_L = 25.0
# rack on the carriage: 4x M3 x 10 into all four MGN9H threads, c'bored 6.4 from the top (2.4 engaged, 0.6 short of the 3.0 thread
# bottom); finger: 2x M4 x 20 from below (heads c'bored 2.3 into the rack underside so they pass over the stop posts and the rail)
# into M4 hex nuts that slide into slots in the finger (no heat-set inserts: user rule).
CB_M3, CB_M3_D, FIN_CBORE, FIN_CBORE_D = 7.4, 6.5, 3.1, 9.5      # rack c'bores: DIN 433 M3 washer (6 x 0.5) under each head, 2.9 engaged in the
RACK_SLOT = 0.4                      # MGN12H 3.5 thread; rack holes SLOTTED +-0.4 in Y (mesh set at assembly). Finger: DIN 125 M4 under each head
FIN_WASH = 0.8
# rack -> finger: 2 x M4 x 20, spread in Y and X (review fix 3), + an integral shear boss on the finger foot into a groove in the rack top
FIN_BOLTS = ((8.5, 21.0), (21.5, 28.5), (25.0, 9.0), (25.0, -5.0))   # rev 5e v10: bolts 3, 4 x 23.5 -> 25 (heads clear of the blade-root fillet toe x 20.6)   # rev 5e v8: bolt 1 x 10 -> 8.5 (longer prying lever; pocket wall to the front face 2.0)   # rev 5d: 4 bolts spaced so every nut pocket keeps >= 2 mm walls; the last two in the rack's inward extension
FIN_NUT_FL_D, FIN_NUT_FL_H, FIN_NUT_H = 9.0, 0.8, 5.0   # rev 5d (user nut rule): DIN 985 M4 nyloc (7 AF x 5.0) on a DIN 125 washer (dia 9 x 0.8) in each finger pocket
FIN_SCREW_L = 25                     # rev 5e: ISO 7380 M4 x 25 from below + DIN 125 under the head (button head clears the stop posts, no c'bore)
FIN_SCREW_KIND = 'btn4'
FIN_TOP_BOLTS = (2, 3)               # rev 5e (FEA: their +X nut slots weakened the pivot edge): bolts 3, 4 go in FROM THE TOP (ISO 7380 M4 x 30 + DIN 125
FIN_TOP_WASHER = False               # rev 5e v10: no washer under the top button heads (dk 7.6 would overhang the finger end)
FIN_TOP_SCREW_L = 30                 # on the bridge top) into M4 taps (SCS) in the BOTTOM rack plate: no nut, no slot
TONGUE = None                        # rev 5e: shear boss dropped (bolts bear in 6061 after slip)
TONGUE_5D = (2.4, 11.4, 24.5, 33.0, 4.0)  # (rev 5d) shear BOSS 9 x 11 x 4 on the finger foot (x0, x1, y0, y1, h; jaw A closed); rack groove +0.15 per side
FIN_NUT_Z = 4.7                      # rev 5e (FEA): 3.2 -> 4.7 (meat under the nut-slot floors); finger nut pocket floor above the rack top (rev 5d 3.2) above the rack top; washer + nyloc + 0.2; pocket enters from the +Y face (bolts 1, 2) or the +X face (3, 4)

# ------------------------------------------------------------------ Z stack (from the J6 face)
HEAD_M4, HEAD_M3, BTN_M4_K, BTN_M4_D = 4.0, 3.0, 2.2, 7.6   # ISO 4762 head heights; ISO 7380 button
Z_H2 = T_H1                          # H2 underside
Z_H2T = T_H1 + T_H2                  # H2 top (J6 screw heads sit here)
L_STANDOFF = 50.0                    # rev 5d: 4x brass hex F-F M4 x 50, 6 AF (uxcell B016B2F85M); claw raised 0.7 so the standoff is a stock 50
Z_ST = Z_H2T + L_STANDOFF            # stator + rotor face = base plate underside (56.36; rev 5c 55.66)
Z_MOT0 = Z_ST - ACT['length']        # claw motor rear face: 1.2 above the J6 screw heads (on DIN 125 washers)
ZP = Z_ST + T_PLATE                  # base plate top = rail seat
Z_CARR = ZP + G['H']                 # carriage top = rack underside
Z_RACK = Z_CARR + RACK_B             # rack top
Z_TEETH0 = Z_CARR + T_LUGP          # rev 5e: bottom of the rack plate stack (top of the lug plate)
# rev 5d hub, option A (no machined part): laser-cut steel disc on the rotor + ONE printed PA12-CF part = pinion + hub
T_DISC, DISC_D = 4.75, 33.0          # rev 5d waterproof #3: 304 stainless .187 (SendCutSend, taps 304; was 6061 .190 / A1008), 6x dia 4.5 (M4 x 8 ISO 7380 + ISO 7092), 3x dia 4.3 on the rotor pins, 3x M4 tapped (SCS)
WASH7092_T, WASH7092_D = 0.5, 8.0    # ISO 7092 M4 small washer
Z_DISC1 = Z_ST + T_DISC              # disc top = printed hub underside
Z_FL = Z_DISC1                        # (legacy name)
Z_HSEAT = Z_DISC1 + WASH7092_T        # button-head seat on the disc (ISO 7092 under each head)
HUB_POCKET_DEPTH = WASH7092_T + 2.2 + 0.3   # blind head pockets from below in the printed hub base
Z_BODY1 = ZP + 5.5                   # top of the dia 33 base; R3 fillet to the dia 24.6 neck clears the stop lug band (0.46 at r 13.45)
HUB_CLAMP_R, HUB_CLAMP_ANG = 4.2, (0.0, 120.0, 240.0)   # rev 5d steel pinion: 3x M4 x 25 ISO 4762 (no washer: heads on 304) at r 4.2, through the stack into the disc's tapped M4
HUB_CB_D = 8.4                       # counterbore for head + ISO 7092 washer (heads stay below the pinion top)
HUB_GROOVE_R, HUB_GROOVE_GAP = 10.8, 1.5   # rev 5d (FEA): undercut under the teeth, r 10.8, 1.5 clear below the tooth bottoms: the teeth end free like a cut gear
RING_Z0 = Z_ST + 4.75 + 3.18 + 0.76 + 6.35 + 2.03   # rev 5d: 304 disc + spacer / skirt / spacer / spacer (73.43, 0.89 over the rack underside: the stop lug passes under)
Z_PIN1 = RING_Z0 + 7 * 1.88            # rev 5d: 7 x .074 304 plates (86.42, just under the rack top 86.54)
Z_NECK_TOP = Z_PIN1 - 0.3            # hexagon neck 0.3 BELOW the ring top: the bolt clamps washer -> ring -> collar (review fix 2)
Z_CAP1 = Z_PIN1                      # rev 5d: no centre bolt / washer: nothing stands above the pinion top
HUB_CLAMP_SEAT = Z_PIN1 - 2 * 1.88         # rev 5d: clamp-screw heads straight on the 304 plate in the pocket of the 2 top ring plates (tips 1.3 above the rotor face, 3.53 in the disc; heads 0.24 proud of the pinion top, 3.0 under the finger)
Z_NECK1 = Z_CAP1                      # (legacy)
SH_HEAD_D, SH_HEAD_H = 7.0, 4.0      # M4 x 25 ISO 4762 through-bolt head (finger notch sized for it)
Z_TIP = Z_ST + 76.54 + FINGER_EXT    # fingertip (rev 5b: Z_ST + 76.54 = 132.2)
GRIP_Z = None                        # set below = pad centre (rev 5c; rev 5b: 105.2)
BRIDGE_T = 15.0                      # rev 5e: +1.5 with the higher nut floors (M4 x 25: 0.95 past the nyloc, 1.7 under the top); rev 5d 8.5: +1.5 so the wall over the nyloc pockets is >= 2 mm
FIN_POCKET_R = 1.5                   # rev 5d (FEA): truss-pocket tips rounded R1.5 (the sharp tips were a stress singularity)
FIN_POCKETS = 0                      # rev 5e (FEA 0.50 at a pocket tip): SOLID blade. Back-open pockets cut the back fibre: section modulus /4
FIN_ROOT_R = 6.0                     # rev 5e: fillet between the blade back face and the foot top (was a sharp re-entrant corner)
FIN_HOLE_CHAMFER = 1.0               # rev 5e v8 (FEA syy at the bolt-1 hole edge): 1 x 45 on the finger's bolt holes at the rack face
FIN_FRONT_CHAMFER = 0.8              # rev 5e v11 (FEA +X 1.49 at the keep-out recess exit on the front face): 0.8 x 45 on the foot's front-bottom edge
FIN_SLAB_LOW_B = 88.7                # rev 5e v12 (build clash): over rack B the slab stays 0.54 above its M3 button heads
FIN_SLAB_LOW = 87.3                  # rev 5e v9: finger slab underside behind x 15 at z 87.3 (pinion top 86.59 + 0.7; rack B top 86.51 + 0.8)
FIN_EXT_FILLET_R = 0.0               # rev 5e v7 (FEA -X 0.95): R3 under the slab overhang at the extension's -Y face
FIN_ROOT_FILL = True                 # rev 5e (FEA 1st pass 0.32-0.75 at the slot end y 13.3): bridge filled x 15..29 over the rack extension
FIN_KEEPOUT_DEPTH = 0.8              # rev 5e (FEA syy at the pocket ceiling): pinion keep-out under the foot only 0.8 deep (pinion top +0.08 over the rack top, +0.7 gap)
FIN_KEEPOUT_EDGE_R = 0.5             # rev 5e (FEA): R2.5 on the ceiling edge of the pinion keep-out pocket under the foot
PAD_Z0 = Z_TIP - 4.0 - PAD_H         # 84.82
PAD_ZC = PAD_Z0 + PAD_H / 2.0        # pad centre = tool-frame grip point (rev 5c)
GRIP_Z = PAD_ZC
Z_X = PAD_Z0 - 0.7                   # underside of a finger where it crosses the other jaw and the pinion bolt
FACE_ENG = min(Z_RACK, Z_PIN1) - max(RING_Z0, Z_TEETH0)   # rev 5e: 12.70 engaged
Z_MESH = (Z_TEETH0 + Z_RACK) / 2.0
Z_GUIDE = ZP + G['HR'] * 0.7         # raceway height used for carriage moments
assert Z_X >= Z_CAP1 + 0.7

# ------------------------------------------------------------------ plan
Y_REF = R_P + PROFILE_X * MODULE + BACKOFF   # rack reference line (jaw A at +Y)
Y_TIP = Y_REF - MODULE                # rack tooth tips
Y_ROOT = Y_REF + 1.25 * MODULE
RAIL_Y = 33.5                         # rev 5c: +2 with the 14T pinion (rev 5b 31.5): carriage inner edge 20, rack c'bore wall 2.4 behind the roots
Y_OUT = RAIL_Y + G['W'] / 2           # carriage outer edge = rack back face
Y_BACK = Y_OUT
HY = Y_OUT + 0.5                      # plate half width (91 mm plate; rev 5: 77; rev 4.2: 66)
HX = 55.5                             # plate half length (111, as rev 4.2)
PLATE_R = 8.0
XC_CLOSED = -STROKE / 2.0             # carriage centre, jaw A, closed
RAIL_LEN = 100.0                      # stock MGNR12 100 mm, uncut (4 holes on a 25 pitch, 12.5 from each end)
RAIL_XS_ALL = (-37.5, -12.5, 12.5, 37.5)
RAIL_XS = (-37.5, -12.5, 37.5)        # rail A; rail B uses -x. Each is reachable from the top at one end of travel (review fix 1)
X_RACK1 = 29.0                        # rev 5d: rack front end (jaw A, closed), extended 10.5 so the rack top reaches inward across the pinion line
X_EXT0, Y_EXT0 = 18.5, -12.0          # rev 5d: inward extension x 18.5..29, y -12..13 (1.0 from rack B's tooth tips, 0.7 from the pinion tips at the closed stop)
X_RACK0 = -54.0                       # rack rear end: teeth 6.5 past the last mesh point at full open
RACK_LEN = X_EXT0 - X_RACK0           # toothed length (teeth stop at the extension)
RACK_SCREW_X = (XC_CLOSED - G['C'] / 2, XC_CLOSED + G['C'] / 2)
RACK_SCREW_Y = (RAIL_Y - G['B'] / 2, RAIL_Y + G['B'] / 2)         # 20.5, 35.5: all four carriage threads
FIN_SCREW_X, FIN_SCREW_Y = tuple(b[0] for b in FIN_BOLTS), FIN_BOLTS[0][1]   # legacy names (first bolt)
ACCESS_S = 8.0                        # jaw travel at which the finger screws sit over the plate's access holes
ACCESS_D = 7.5
X_FIN0 = PAD_T
X_FIN1 = X_RACK1
HY_F = 33.0                           # finger bridge half width (as rev 4.2)
PIN_KEEPOUT_R = R_TIP + 0.7           # finger foot stays this far from the pinion axis
PLATE_HOLE_D = 34.5
STATOR_ANG = (22.5, 157.5, 202.5, 337.5)                         # 4 of 8 stator holes: heads stay inside |y| 10.7
# standoffs: bought M-F, M4, round dia 7. Positions keep the plate-top screw heads inside |y| <= 10.5 (clear of the stop lugs)
SO_D = 7.0; SO_AF = 6.0              # rev 5d: hex F-F M4 x 50, 6 AF, 6061-T6 ALUMINIUM (mass; was brass); M4 x 10 ISO 7380 button heads at both ends, 2.5 N.m
STANDOFFS = ((26.5, 6.4), (-26.5, 6.4), (14.4, -23.1), (-14.4, -23.1))   # rev 5d: 4 on r 27.25, symmetric trapezoid (FEA: the brief pattern gave 1.87 at 200 N +-Y on the tip)
R_NECK_I, R_NECK_T = 31.5, 1.0
H2_D = 2 * (R_NECK_I + R_NECK_T)     # 65.0: wrist plate = neck diameter (>= 56 so it still traps the arm's J6 sleeve)
# housing (one print): tray round the plate + neck + cable spine (NO camera pod; the camera has its own mount)
SPINE_Y = 36.5                       # spine outer face
COVER_T, COVER_GAP, COVER_BOSS = 1.0, 0.3, 5.0     # rev 5d (mass): walls 1.0 (was 1.2); bosses +2 (M4 x 10, screw-type study)
SEAM_BAND, SEAM_T = 4.0, 3.0          # rev 5d waterproof #8: walls 3.0 within +-4 of the seam: a 3 mm land for 1.5 mm EPDM tape, compressed to the seam gap
NECK_CUFF = (12.0, 21.0, 34.0, 1.0)   # waterproof #7: sleeve cuff band z 12..21, outer r 34.0, groove 1.0 deep (z 15..18)
NECK_SKIRT = (22.0, 24.0, 37.0)       # shingle skirt over the cuff: z 22..24, r 37.0
DRIP_LIP = (33.5, 34.5, 3.4)          # drip lip round H2's rim: r 33.5..34.5 down to z 3.4 (1.0 radial labyrinth gap to H2, no contact)
DRAINS = ((25.5, 0.0), (-25.5, 0.0)); DRAIN_D = 4.0   # waterproof #10: base-plate drains from the motor bay to the wet zone
COVER_Z_SIDE = Z_RACK - 0.5          # rev 5d: side walls hide rails, carriages and racks; top 0.5 under the rack top so it stays out of the 35 deg camera view
COVER_Z_END = ZP + 4.0               # end walls stay under the racks, the stop lugs and the finger screw heads
COVER_SCREWS = ((48.5, 20.0), (48.5, -20.0), (-48.5, 20.0), (-48.5, -20.0))   # rev 5d: 2x M4 x 10 per housing half from below into tapped plate holes
HOUSING_SPLIT_GAP = 0.75              # rev 5d waterproof #8: seam gap = 1.5 EPDM foam tape compressed 50 % (the X slide-on compresses it)
HOUSING_LAP = 4.0                     # lap strip length behind the seam (neck and spine, on the +X half)
# ------------------------------------------------------------------ hard end stops (rev 5: printed lug + stock posts)
# Each rack carries an integral LUG on its underside, in the band between the hub and the carriage (y 11.4..17.0, z 61..66.46).
# Four bought posts (M4 F-F standoff dia 7 x 8, one M4 x 8 from below each) stand on the base plate in that band: for each jaw one
# stops the lug 1 mm past 95 mm opening and one 1 mm past pad contact. Load path: rack -> lug -> post -> base plate; nothing goes
# into the carriages or the rail ends, and the stop torque does not pass through the other jaw's mesh. Both jaws are captive
# even with every tooth gone (rev 4.2 stopped jaw A only).
OVERTRAVEL = 1.0
LUG_X = (-27.0, -13.0)               # lug extent along X (jaw A, closed)
LUG_Y = (16.9, 16.9 + T_LUGP)      # rev 5e: the lug plate's bent tab (outer face 16.9: 1.1 outside the pinion tip circle at the bend)
Z_LUG0 = ZP + 6.6                    # rev 5d: lug raised over the printed hub base (R3 fillet clears it by 0.46)
POST_D, POST_L, POST_Y = 7.0, 10.0, 16.0   # rev 5e: posts at y 15.4 (cover the whole tab thickness, 1.1 from the carriage path); 10 long (tab overlap 3.4)
_PX = (max(0.0, (POST_D / 2) ** 2 - max(0.0, LUG_Y[0] - POST_Y) ** 2)) ** 0.5   # rev 5e: the tab meets the post off its centre line (dy 0.9)
POSTS_A = ((LUG_X[1] + STROKE + OVERTRAVEL + _PX, POST_Y), (LUG_X[0] - OVERTRAVEL - _PX, POST_Y))   # (open stop, closed stop), jaw A
POSTS = POSTS_A + tuple((-x, -y) for x, y in POSTS_A)             # jaw B: the same, turned 180 deg
ACCESS = ()                           # rev 5b: finger screws are fitted on the bench (rack + finger sub-assembly); no plate access holes
# ------------------------------------------------------------------ wrist camera (bought) on a BENT SHEET-METAL bracket (rev 5)
# User: camera raised above the gripper body (+Y = up at q6 = 0) and pitched down onto the jaws (ALOHA / UMI style). Rev 5 (user):
# the mount is a bent 5052 sheet bracket from SendCutSend, not a print ("not robust enough"). Board held at 3 corners on M2 F-F
# standoffs; the 4th corner (the connector side) is left unheld and the plate has a window behind the connector, so the plug and
# lead stay free and go straight out the back. (An open notch from the plate edge was tried: it left a 14 mm column, SF < 1.)
# elp38 board = ELP-USBGS1200P01-H120 (AR0234, svpro.cc listing: 38 x 38, 4P-2.0 USB socket). Geometry from the public Onshape
# model "ELP AR0234 Case" (Judson James, doc 91b90124d4596b7d961cedf0, read only; vendor_cache/camera_cad/): board 38.5 x 1.5,
# 4 holes dia 2.0 on a 34 pitch, holder 16 sq x 6.5, lens dia 15.5, connector block 10.2 x 4.8 x 6 on the back centred on one edge.
# It agrees with the seller photos (hole pitch, holder screws, connector). UNSOURCED: mass, exact PCB thickness, which edge the
# connector is on relative to image-up (modelled on the image-bottom edge), lens length (lens-dependent).
CAM_BOARDS = {
    # rev 5c: CHOSEN by electrical (electrical/CAMERAS.md): ELP-USBFHD01M-L28, Amazon B00KA80N9U. 38 x 38, PCB 1.6 (inferred), M2 holes on
    # a 34 square AND a 28 square (bracket slots fit both), lens on the board centre, M12 2.8 mm lens, board front -> lens front 25
    # (design), 4-pin header on the back near one edge (8 mm free behind the board + cable exit there). All INFERRED from photos
    # (matches the Arducam B0469 drawing), not an ELP drawing. FOV placeholder 90 H x 70 V (110 diagonal).
    # FROM DRAWING (vendor_models/cameras/SOURCES.md; no vendor 3D model): corner holes on a 33.5-33.8 square (modelled 33.75; the
    # bracket slots cover 33.5-34.0 and the 28 inner square), M2 / dia 2.3; 4-pin 2.0 header on the back 4.9 right of centre (front
    # view); board -> lens front 24.6 (+-2 focus); FOV 110 H (L28 lens) x 78 V (16:9).
    'elp_fhd01m': dict(name='ELP-USBFHD01M-L28 (Amazon B00KA80N9U), 38 x 38 USB 2.0 board, M12 2.8 mm lens (model from drawing)', board=38.0, pitch=33.75, pitch2=28.0,
                       hole=2.3, pcb_t=1.6, back_h=6.0, holder=16.0, holder_h=8.0, lens_d=14.0, lens_l=16.6, hfov=110.0, vfov=78.0, mass=20.0,
                       conn=(10.0, 5.0, 6.0, 13.0), conn_x=4.9, price=(25, 40)),
    'elp38': dict(name='ELP-USBGS1200P01-H120 (AR0234 global shutter, USB 2.0, 38 x 38, M12)', board=38.5, pitch=34.0,
                  hole=2.0, pcb_t=1.5, back_h=6.0, holder=16.0, holder_h=6.5, lens_d=15.5, lens_l=11.5, hfov=100.0, vfov=73.0, mass=28.0,
                  conn=(10.2, 4.8, 6.0, 13.45), price=(110, 135)),
    'uvc32': dict(name='generic 32 x 32 UVC board (28 mm hole pitch assumed, M12 holder)', board=32.0, pitch=28.0,
                  hole=2.2, pcb_t=1.6, back_h=6.0, holder=14.0, holder_h=10.0, lens_d=14.0, lens_l=11.0, hfov=100.0, vfov=78.0, mass=14.0,
                  conn=(8.0, 4.5, 6.0, 10.0), price=(15, 30))}
CAM_BOARD = os.environ.get('CLAW_CAM', 'elp_fhd01m')
CAM = dict(CAM_BOARDS[CAM_BOARD])
# pose: lens front point (relative to the plate underside Z_ST, so the camera moves with the claw body) and pitch toward -Y
# rev 5c (user: nothing of the claw body in the camera view except the fingers): lens raised above the housing and the finger
# roots, beside the jaws on +Y, looking 61 deg down from the tool axis toward -Y. FOV PLACEHOLDER 90 x 70 deg until the generic
# USB camera is chosen (electrical); the FOV solid is out/fov_wrist.step.
# rev 5d (user): the camera sits BEHIND the rack-top plane (gripped parts cannot hit it), pitched 35 deg (45 puts the housing and racks
# in view from here: CALCS 00d). Lens front at y 65, 4.5 below the rack top.
CAM.update(tilt=35.0, lens_front=(0.0, 80.0, 86.54 - 8.8))   # rev 5e: pinned to the rev 5d rack top (camera group unchanged)
# (rev 5d: lens z = Z_RACK - 8.8)   # rev 5d (waterproof #4): windowed pod rim -> lens lower + further out so the pod top stays under the rack top
FOV_LEN = 500.0
CAM_CONN = ('JST-GH 4-pin (1.25 mm, latching) inline in the spine just above the H2 slot (J6 side): board pigtail on the claw side, '
            'high-flex USB 2.0 lead on the arm side')
# bracket (one bent part, 5052-H32 .090, 2 bends, inner radius 1 t, K 0.44): FOOT = two tongues under the base plate's +Y side
# (2x M3 x 6 from below into M3 holes tapped by SendCutSend in the base plate), BEND 1 down 55 deg, WEB (window in the middle for the
# housing spine and the camera lead), BEND 2 up 90 deg into the CAMERA PLATE parallel to the board (3x M2 F-F standoff x 8).
BRK_RI, BRK_K = 4.06, 0.44          # inner radius 1 t
BRK_FOOT_X = (12.0, 40.0)            # leg extent |x| at bend 1
BRK_FOOT_Y0, BRK_Y1 = 11.0, 49.5     # flat origin (lowest tongue y); rev 5d: bend 1 starts at y 49.5, 0.5 outside the housing wall
BRK_SINGLE = False                   # rev 5d: two bends again (foot -> down PHI -> web -> up PHI + tilt = 90 -> camera plate)
# tongue outlines under the plate (claw x, y): clear of the motor (r 23.5), the standoffs, the stop-post screw heads
BRK_TONGUE_A = ((12.0, 21.5), (19.5, 13.5), (23.0, 11.0), (33.5, 11.0), (34.5, 20.3), (40.0, 20.3))   # rev 5e: tongue tips 18.5 -> 20.3 (stop-post screw heads now at y 16)
BRK_TONGUE_B = ((-12.0, 21.5), (-18.5, 15.0), (-22.5, 11.0), (-26.5, 11.0), (-26.5, 20.3), (-40.0, 20.3))
BRK_PHI = 65.0                       # rev 5d: bend 1 65 deg down, bend 2 100 deg up (camera plate parallel to the board; M2 slots 12.3 from bend 2, rule 2t + r = 12.2)
BRK_PLATE_HW = 30.0                  # rev 5d: camera plate + web half width 30
BRK_PLATE_TOP = 21.0                 # camera plate top edge, board-local y
BRK_WIN = None                       # (open-back window superseded by the L style)
BRK_L = (4.0, -4.0, -20.0)           # rev 5d (user + FEA): L style: NO material behind the connector corner: camera plate removed for x > 4, board y -20 .. -4 (open to the side edge); bend 2 full width
BRK_SLOT_HW = 3.5                    # rev 5d: 7 mm cable slot from the window down through bend 2, the web and bend 1, open between the tongues
BRK_GAP_X = (12.0, 25.0, 44.0)       # rev 5d FEA: foot window (motor clearance) only to y 25; the foot is solid where the camera moment flows
COVER_T_CAM, COVER_FRONT_T = 2.5, 4.0   # rev 5d: printed camera cover (PETG): walls 2.5, front wall 4.0 (FEA: 1.10 at 3.0 with a square holder hole)
CAM_COVER_COLLAR = 2.1               # rev 5e (cover v3 FEA 1.82): solid collar z holder+0.9 .. +3.0, r 7.4 .. tube OD, ties the nose base to the tube
CAM_TAB_T, CAM_TAB_W = 6.0, 14.0     # cover tabs (FEA: the 4 x 10 tab root was the weak point)
CAM_RIM_PROUD = 2.5                  # rev 5d: rim 2.5 ahead of the lens tip: PC window 1.5 (back 0.5 ahead of the lens), recessed 0.5 behind the rim
CAM_WIN = (1.5, 0.5, 9.6, 9.2)       # waterproof #4: PC window thickness, gap to the lens tip, pocket half sizes x / y (window 19.0 x 18.2)
CAM_COVER_SCREWS = ((25.5, 4.0), (-25.5, 4.0))   # board-local (x, y): 2x M3 x 10 into SCS-tapped M3 in the camera plate (above the L cut)
BRK_WIN_X = 11.0                     # web window half width (spine x 9.5)
CAM_SO_L = 8.0                       # M2 F-F standoffs: clear the 6 mm connector / back parts
CAM_HELD = ((-1, 1), (1, 1), (-1, -1))   # board corners held; (+1, -1) is open (connector side)
CAM_MNT_HOLES = ((30.5, 15.5), (-22.0, 15.5))      # base plate, M3 tapped by SCS; hole edges 9.65 from bend 1 (rule 2 t + r = 9.5)
RHO_PETG = 1.27
# materials
RHO_AL, RHO_STEEL, RHO_PA12, RHO_TPU, RHO_PACF, RHO_BRASS = 2.70, 7.85, 1.01, 1.2, 1.06, 8.5
E_PACF = 4200.0                      # Bambu PAHT-CF, XY, dry
E_AL, E_STEEL, E_PA12, UTS_PA12, YIELD_6061, YIELD_5052, YIELD_MILD = 69000.0, 200000.0, 1700.0, 48.0, 276.0, 193.0, 250.0
# ------------------------------------------------------------------ forces (T = 2 F r: both racks on one pinion)
UTIL_PER_N = 1 / G['C0'] + (PAD_ZC - Z_GUIDE) / 1000 / G['M0Y'] + RAIL_Y / 1000 / G['M0Z']   # conservative, as rev 4.2
F_SF15 = 1 / (1.5 * UTIL_PER_N)      # force that leaves a static factor of 1.5 on one carriage
T_LIMIT = T_LIMIT_NM                 # set by the printed teeth and the hub (study), not by the carriages
F_LIMIT = T_LIMIT / (2 * R_P / 1000) # 145.8 N per jaw
assert F_LIMIT <= F_SF15
F_RATED = ACT['t_rated'] / (2 * R_P / 1000)
F_PEAK_MOTOR = ACT['t_peak'] / (2 * R_P / 1000)

# read by cad/arm/params_arm.py: neck diameter from the J6 face to the plate (H2 + printed neck), kept under this name
CAP_D = H2_D
Z_SL = Z_RACK
