"""Carriage sleeve v2 numbers (carriage coordinates: x, y robot; z = dz from the crossbar top). Reuses carriage_v1/geom.py (lift, arm, FK) read-only."""
import os, math, sys, math, importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ENC = os.path.dirname(HERE); CAD = os.path.dirname(ENC)
_s = importlib.util.spec_from_file_location('g1', os.path.join(ENC, 'carriage_v1', 'geom.py')); G1 = importlib.util.module_from_spec(_s); _s.loader.exec_module(G1)
L = G1.L
B_LOW, B_HIGH, OT_LO, OT_HI = G1.B_LOW, G1.B_HIGH, 4.8, 8.0
J1X, J1Y = G1.J1X, G1.J1Y
DECK_TOP = 291.95

# column_v2 (NOTE_TO_CARRIAGE.md 2026-11-27 11:30): wrap rear x -108, sides |y| 147, rear R36, front posts R12, FRONT FACE x 114 (was 87: +27 for the
# acrylic face + ribs), slots at the face |y| 114.75..135;
# dock collar below the deck (same outline), crown from z 1252; e-stop (requested pose) z >= 1276
COL = dict(x0=-108.0, x1=114.0, hy=147.0, r=36.0, lip=135.0, rf=12.0)
DX_FRONT = 27.0                                     # 2026-11-28: everything tied to the column front moved +27 (collar front, keel rear wall, chin, SB jog)

CROWN_Z0, ESTOP_ZMIN = 1252.0, 1276.0
DOCK = dict(hy=179.0, x0=-140.0, floor=135.0, x_n=182.0, mid=150.0, x_deep=225.0, shallow=222.0)   # column_v2 D1 (walls = collar outer + 25)

# ---- sleeve v2 -------------------------------------------------------------------------------------------------------
GAP, WALL = 3.0, 4.0
KEEL_X0 = COL['x1'] + GAP                           # 117: keel rear wall outer face / collar chin strip start = column face + 3
SB_JOG = (92.17 + DX_FRONT, 97.0 + DX_FRONT)         # SB jog (bend leg -> spine) 5.17 in front of the column face
CHAIN_KO = dict(x1=150.0, y1=135.0, dz=(-20.0, 8.0))  # 2026-11-28 electrical rev 2 chain bundles (d8 + d12) through the column front slot at y 121..133, dz -15..+5.5,
                                                     # then inboard over the flange inside the keel: the SB keeps out of x < 150, |y| < 135, dz -20..+8
CI = dict(x0=COL['x0'] - GAP, hy=COL['hy'] + GAP, r=COL['r'] + GAP)                # collar inner: x -111, |y| 150, R39 (column_v2 agreed)
CO = dict(x0=CI['x0'] - WALL, hy=CI['hy'] + WALL, r=CI['r'] + WALL)               # skirt outer: x -115, |y| 154, R43
CU = dict(x0=COL['x0'] - 12.0, hy=COL['hy'] + 12.0, r=COL['r'] + 12.0)           # upper band outer: x -120, |y| 159, R48 (R8 top roll)
CUI_HY = 155.0                                      # upper band inner at the sides: outside the aluminium spine (|y| 150..154.83)
Z_BELT = -62.0                                      # belt line: upper band above, slim skirt below (>= 25 from the deck edge 179 at the bottom stop)
X_REAR_SPLIT = -60.0                                # collar rear piece (x < -60) slides off rearward for the wrap (column_v2 fitting order)
COLLAR_X1 = 112.0 + DX_FRONT                        # collar front edge 139 (chin top strip x 117..139); the T sheets start here
ZT = 20.5                                           # top surface: T sheets 17.5..20.5 (over the J1 bracket +16.35), collar top
ZTC = 23.0                                          # turret seal rings: 4 under the rotating turret (+27)
ZSEAM = -55.88                                      # seam band / hull = seat-plate underside
ZW = -61.0                                          # hull wing underside (>= 25 over the deck edge at the bottom stop)
ZC_BOT = L.WEB_BOT - 6.0                            # collar + keel bottom: 3 mm under the carriage plate / flange bottom (lift rev 5.2b: -217.55) + 3 wall
X_FRONT, HY_END = 390.0, 322.0                      # front face; band ends (width 644 <= 646; bar end 318 inside, 1 mm)
X_WING = 200.0                                      # wing rear face
# 2026-12-06 USER (bare aluminium): the lift seat plate end (x 199.0, |y| 133.7..251.2, dz -55.88..-40) stood 1.0 proud of the band wing rear wall in a
#   62.7 x 16.4 window. The OUTER rear face of the band wing wall AND of the hull wing moves rearward to WING_REAR_X 195.5 (plate end - 0.5 gap - 3.0 skin);
#   every inner cut / groove / bead / rebate keeps X_WING 200 (TI, MD, ledge unchanged). Band rear wall: 7.5 solid TPU (seat relief leaves a 3.0 skin).
WING_REAR_X = 195.5
# 2026-12-06 E-BAND2 (strength of the band front wall): the band's bottom edge only RESTED on the keel / wing top, so a palm push bent the 3 mm front wall
#   as a cantilever from the TI ledge. A 2.0 lip on the keel / wing tops, 0.2 inside the band front wall (x 384.8..386.8, dz ZSEAM-3 .. ZSEAM+5), holds the
#   bottom edge inward (wall then spans ledge -> lip). 0.8 to the seat plate / gusset ends (x 384). Front straight only (|y| <= 304, before the R18 corner).
BAND_LIP = dict(on=True, x=(384.8, 387.0), dz=(-58.88, -50.88), hy=304.0)
R_END, R_FRONT, R_CONC = 25.0, 18.0, 30.0           # outboard corners limited by the arm 7.1d J1 bracket corners (x 225..374, |y| 318) inside the 646 width           # plan radii: wing rear-outer, front-outer, concave (chin -> wing)
BEAD = 10.0; RB = 8.0; GROOVE = 3.0                # band top bead width / outer roll radius / groove that captures the T and cap edges
KEEL_HY = 154.0                                     # keel half-width = collar skirt: the keel blends into the collar (dock walls |y| 179)
DECK_CORNER = (179.0, DECK_TOP - (B_LOW - OT_LO))   # deck well edge (|y|, dz) at the bottom stop: concave cove R25 round it
TRAY = dict(x=(175.75, 384.0), hy=118.0, z=(-130.4, -128.0))
GUSSET_REPROFILE = None                             # gaps audit F03: no re-profile; the keel follows the CURRENT flanges / gussets (+3)

# 2026-12-06 USER ("cover over these aluminum things that are sticking out"): the lift gusset bottom edges (dz -150, x 189..384) showed 15.5 below the
#   keel floor through the EXIT2 slots. The front keel floor drops -134.5 -> KEEL_FLOOR -156.0 (inner -153.0; verify_pen2 sized it, see below); the slant keeps
#   its old plane (183, ZC_BOT) .. (235, -134.5) and now ends where it meets the new floor (X_SLANT1 222.4). Room left to the column D1 well floor (z 222)
#   at the bottom over-travel: 1.7 (check2; <= 4: no finger trap; moving >= 1.5). Keel slots: no longer needed (KEEL_SLOT on=False).
KEEL_ROLL_R = 2.5   # 2026-12-06 main review: band chin face -> keel cove break rolled R2.5 (R >= 4 fails at the shelf top under the wing) (behind the wing + round the R30 corner)
KEEL_FLOOR = -156.0   # 2026-12-06 verify_pen2: at -154 the inner slant->floor knee (x ~222) cut 1.2 into the gusset lower edge curve (z -152 at x 222); -156: inner -153, >= 0.6 to it
_SLOPE = (-134.5 - ZC_BOT) / 52.0
X_SLANT1 = round(183.0 + (KEEL_FLOOR - ZC_BOT) / _SLOPE, 3)
def keel_depth(x, v='B'):
    """outer keel bottom (dz) at x. Adopted variant B (straight slant): planar faces print with the least support and smooth with plain fillets."""
    if x <= 183: return ZC_BOT
    if x >= X_SLANT1: return KEEL_FLOOR
    return ZC_BOT + _SLOPE * (x - 183)

SCREWS = dict(
    SB_once=[(140.0, -35.0), (140.0, -60.0)],          # M5x10 (2026-11-29 hole audit: x12 reached the carriage plate behind the gusset)          # SB -> gusset outer face (x, dz). 2026-11-28: REQUEST to lift (was 5.2d (129, -35/-60)): the SB jog moved to
                                                        # x 119..124 (+27, in front of the column face 114), so 129 would sit 5 mm from the jog bend; 140 is 16 from it
    collar=[],                                          # 2026-11-28: the from-above screw (103, 137) into the SB tab is gone: the tab now starts at x 150 (chain pass)
    collar_spine=[(20.0, -25.0), (75.0, -25.0), (-45.0, -25.0), (48.0, 2.0)],   # 2026-12-06 USER (more cover screws): +2 per side at (-45, -25) / (48, +2)
      # 2026-12-05 R1 (covers design owner, user rule >= 2 screw points): 2nd M4x10 per side at x 75 (55 from x 20; 18.75 from the M8 pass notch x 93.75; column flat side to x 78)   # 2026-12-01 smoothing pass (user: fewer screws): ONE screw per side; hooks at x 96 / -35 rest on the spine top edge (dz 12.67), the screw stops the lift-off
    collar_hooks=(96.0, -35.0),   # 2026-12-01 (G1 real R): front one (100, -25) -> (96, -12): 15.2 from the jog bend tangent, clear of the M8 pass notch
      # collar side half -> spine (x, dz), horizontal from outside; x 100 replaces the front one (19 from the jog bend)
    rear_piece=[(-70.0, -25.0), (-70.0, 2.0)],   # 2026-12-06 USER (more cover screws): +1 per side at (-70, +2)
                           # collar rear piece wall -> spine end (x, dz), horizontal from outside, 1 per side
    # TCf_FB removed (review MA-9: the inner front-cap piece now has a tongue under TI)                              # 2026-11-29: inner front-cap piece -> FB outward tab, M5x10 (d5.8 in the cap, SCS tap 4.32, 13.2 from the bend)
    T=[(160.0, 104.0), (371.0, 115.0)],   # 2026-12-06 USER (more cover screws): front pair back at (371, +-115) into FB tab taps (DFM B13 position)
      # 2026-12-01 smoothing pass: the front TI screws (371, +-115) are gone: the TPU band groove + 2 detents hold the TI front edge
      # 2026-12-01 (G1, real R 6.35): SB tab now x 150..170 only (no flare past the leg) to y 95: tap (160, 104) 14.8 from the bend tangent; FB tap 115 = 12.5 from it
      # 2026-11-30 DFM B13: FB tap 122 -> 115 (tab widened to y 110; edge 12.5 from the bend tangent)                 # 2026-11-29 DFM: TI -> SB / FB tabs, both tabs now bent INWARD (SCS min flange 20.27, taps >= die/2 12.5 from the bend)
    TC=[],                                              # review 2026-11-29 MA-10: no cap screws (light-arm JB has no M4 cap holes); caps held by tongues under TI
    FB_once=[(352.0, 164.0), (372.0, 177.0)],   # 2026-12-01: lift kept (352, 164); (374, 164) is 5.0 from their seat M8 hole (369, 163.7); their (374, 152) is 2.15 from our .187 foot bend tangent (y 147.1, rule 5.9); (338, 164) hits the crossbar -> (372, 177): 27.7 from the tangent, web 6.9 to the M8 hole, 7.2 to the wing tap (360, 178), 9.8 to the tab edge x 384
             # FB foot -> seat tab top, from above. 2026-11-29: (376, 152) was under the FB's own deck tab -> (352, 164) (lift tap move)
    wing=[(250.0, 165.0), (360.0, 178.0)],              # hull wing -> through the seat plate (d5.3) into the SCS M5 tap in the .250 seat tab above: M5x20 (2026-11-29)
    keel=[(140.0, -100.0), (300.0, -90.0)],
    keel_sb=[(160.0, -64.0)],          # 2026-12-06 USER (more cover screws): keel side -> SB leg (new SCS M4 tap), M4x25 ISO 7380-2 through a solid printed boss, head in a d10.5 c-bore 3.3 under the face
    band=dict(ys=(275.0, 292.0), z=-48.0, face=195.5, x=(198.0, 214.0), boss_d=8.0, pilot=3.8, notch=8.4, cb_d=10.5))   # 2026-12-06 main (no proud heads): BOTH band screws on the 7.5 rear wall (front wall 3.0: no room for a head recess), M4x12 ISO 7380-2 (dc 9.5, k 2.2), NO washer; head in a U counterbore d10.5 x 2.5 (head top 0.3 under the face), boss end at x 198 = the counterbore shoulder: the flange traps the TPU shoulder (0.55 overlap), boss carries the clamp; y 275 / 292 clear the wrist notch (262 +- 3.25) and the R25 end corner (tangent 297)

# ---- stereo camera mast (camera kit: lift fabricates; carriage-mounted) --------------------------------------------------
# 2026-11-29 (hole audit + electrical plug room): the bridge no longer bolts to the gussets (no gusset above dz -55 at x 210..248). It is ONE 5052 .250 L:
# web x 210..252.65, |y| <= 55, dz +8..+14.35 (above the bar top, under the deck), bent down at x 252.65..259 onto the crossbar REAR face, 2 x M8x16 SHCS (lift 5.2q CV2_BRIDGE; x20 would bottom in the slot)
# into lift M8 roll-in T-nuts in the bar rear slot (dz -20, y +-30); the bar brackets are at |y| 58..112. Frees the old web zone (dz -25..-20, |y| <= 121)
# for the top-board / Pi plugs.
# 2026-11-30 (user: overhead camera mount had no camera / holes, make it stronger). The bridge is GONE. New stereo mount:
# MAST (5052 .250, SCS, 2 bends): a WEB plate flat on the crossbar REAR face (x 252.65..259; |y| <= 40 from dz -36 to 6.35, |y| <= 25 above) with
#   2 x M8x16 ISO 4762 into the existing CV2_BRIDGE T-nuts (rear slot, dz -20, y +-30); 2 C flanges bent REARWARD at |y| 18.65..25, x 212.65..252.65,
#   dz 6.35..430 (above the bar top: clear of the arm jumper cables below); a TOP TAB bent rearward at dz 430..436.35 carrying the camera bracket.
# GUSSETS GA L/R (5052 .250 L, SCS, 1 bend): vertical leg on the web FRONT face above the bar (x 259..265.35, |y| 26..46, dz 0..16), 2 x M5 SCS taps
#   for the web screws; horizontal leg on the bar top (x 259..300) with 1 x M8x16 ISO 4762 + DIN 125-A M8 washer into a NEW top-slot T-nut (279, +-36)
#   (lift 5.2t; the washer keeps the tip off the slot floor). Fitted once.
#   The web is held at 2 levels 20 apart (rear-face M8 + gusset couple), not by plate bending.
# CAMERA BRACKET CB2 (5052 .190 L, SCS, ONE bend, one corner free per the camera-bracket rule): horizontal leg on the mast top tab (2 x M5 SCS taps),
#   bent UP-FORWARD 50 deg so the plate normal = the camera axis (40 deg down); 4 x M3 SCS taps (pre-tap 2.60) on 60 x 24 for the Waveshare AR0144
#   stereo (66 x 30 x 1.6, 4 x d3.2), on M3 x 6 F-F standoffs; window for the right-angle USB-C plug; cable down inside the mast C.
# HOOD CH (printed PETG): protects the board (sides / top / back), front open; its edges stay >= 3 deg outside the 65 x 43 deg FoV.
# 2026-11-30 DFM audit A12 / A13 / B6 (coordinator): NO formed C / tab / bent gussets. MAST = FLAT 5052 .250 web (laser cut, no bends) on the
#   crossbar rear face + 2 bought 6063-T52 angles 1 x 1 x 1/8 in. bolted to its rear face as the C flanges; GUSSETS = bought 6063 unequal angle
#   2 x 1 x 1/8 in., vertical leg sawn to 16 (under the TI deck); camera bracket = .190 L whose VERTICAL leg bolts to the web front face (40 deg bend
#   to the plate), board centre 35 up the plate (taps 23 / 47 from the bend, USB window u 13..23: all >= 1/2 die 12.5 from the bend).
# 2026-12-01 USER DECISION ("Yes, all of it": cad/review/part_consolidation_2026-11-30.md item 1, option A): ONE SCS 5052 .125 bent channel replaces
#   the .250 flat web + 2 bought angles + 2 bought gussets (-4 parts, -8 M5 + taps). Built here with the flanges bent FORWARD over the bar top and the
#   feet folded OUTWARD off the flange bottom edges (the study's rearward flanges + web-wing feet would leave dz 0..~55 as a bare .125 web at the
#   root: ~430 MPa at the 100 N top knock). Web on the crossbar REAR face (x 255.825..259, |y| <= 32 above dz 0, |y| <= 40 below for the existing
#   rear-slot M8 at y +-30, dz -20), flanges x 259..291 at |y| 28.825..32, dz 0..390 (U 64 / 32 = 2.0), feet x 268..299, |y| 32..62 on the bar top
#   with 1 x M8x16 + DIN 125-A at (279, +-50) (hole edge 13.5 from the flange face; lift top-slot T-nuts y +-44 -> +-50). Camera bracket kept
#   (.190, 40 deg): 2 x M5x8 from BEHIND through the web (d5.5) into SCS taps in the bracket leg = the 2-screw quick-remove module.
SHEET = {0.125: dict(t=3.175, R=3.18, K=0.44, minfl=12.09), 0.187: dict(t=4.75, R=6.35, K=0.43, minfl=20.27)}   # SCS 5052 (gauge audit 2026-12-01)
M4 = dict(tap=3.41, clear=4.2)   # 2026-12-05 (covers design owner): clearance 4.5 -> 4.2 = user hole sizes (main X1 ruling 12-05: M3 3.2, M4 4.2, M5 5.3, M8 8.5)
M5_CLEAR_R, M8_CLEAR_R = 2.65, 4.25   # 2026-12-05: d5.3 / d8.5 (were d5.5 / d9.0)   # 2026-12-01: cover screws M5 -> M4 (4.75 = 1.19 D; M5 was 0.95 D < the 1 D rule)
# 2026-12-01 FEA (fea_mast.json): flanges ending at dz 390 under the bracket left a bare web corner = 175 MPa at a 50 N camera knock -> flanges run
#   to dz 425 BESIDE the bracket leg (leg narrowed to |y| <= 27 below dz 428), so the 2 bracket screws (dz 412) land inside the channel.
# 2026-12-02 USER RULE ("extra holes to put 3dp parts where there's space"): ONE PAIR of spare d4.5 THROUGH-holes in the mast web (user correction: no 40 mm grid) (.125 is too thin
#   for an M4 tap, 0.79 D < 1 D; add-ons bolt with M4 + DIN 934 inside the channel), 2 columns y +-16 (7.4 from the flange bend tangents,
#   clear of the USB cable on the centreline) at dz 120: a printed clip / tie anchor for the stereo USB cable where it leaves the mast (clear of the root hot spot dz < 60).
# 12-15 night K1 reconcile: hy_low 40 -> 38.5 and foot x0 268 -> 271 (Onshape 'k1 web' / 'k1 foot', version 91e7e689: the flat pattern overlapped itself)
MAST = dict(x=(255.825, 291.0), web_x1=259.0, hy=32.0, hy_low=38.5, depth=32.0, t=3.175, z=(-36.0, 430.0), flange_z=(0.0, 425.0), leg_hy=25.4,
            m8=((-20.0, 30.0),), foot=dict(x=(271.0, 299.0), y=(32.0, 62.0), m8=(279.0, 50.0)), relief=1.6, br_m5=((15.0, 412.0),), spare=dict(y=(-16.0, 16.0), dz=(120.0, 360.0), d=4.5), cable_slot=dict(dz=(60.0, 78.0), hy=6.5))   # 2026-12-02 coordinator / packaging: USB lead entry: up the web REAR face from the mast foot (225, 0, -27), through a 13 x 18 slot (R6.5 ends; passes the straight USB-C overmold ~11 x 6.5) at dz 60-78 (above the root hot spot), then up inside the channel; screwed tie point = the dz 120 pair (printed clip, M4 + DIN 934)   # 2026-12-02 user correction (no grid): 2 tie / clip anchor pairs for the stereo USB-C lead (packaging C): dz 120 near the foot, dz 360 under the camera   # (key name kept; the screws are M4x8 since 2026-12-01)
# 2026-12-04 USER REVIEW ("MB mast boot: this part has no way of being assembled"): MB (TPU boot, grip fit) and PL (blank plug, press fit + snap ribs)
#   are DELETED. The TI deck's mast opening is now the channel's OUTER outline + MAST_DECK['gap'] all round (39.175 x 68, rear corners R8.355
#   concentric with the bends, front corners R2; was 41.175 x 70 square), plus ONE rear notch where the stereo USB-C lead crosses the deck on the web
#   REAR face (it enters the channel through the web slot at dz 60..78, ABOVE the deck). The channel mouth stays open: TI lifts off over the mast
#   with the lead + loop + anchors left inside the channel. tongue=True (acrylic tongue filling the mouth, U slot 7.175) is built by mast_opening()
#   but NOT adopted: with it TI only comes off after the lead is pulled out of the web slot. gap 2.0 = user rule (non-functional gap >= 2; 0.5 would not survive the stack: mast M8 in d9.0
#   +-0.5, flange bend +-1 deg = +-0.56 at the tip, TI M4 in d4.5 +-0.25, acrylic +-0.2). Notch = straight USB-C overmold 11 x 6.5 + 4 = 15 x 10.5
#   (behind the web rear face x 255.825), far corners R3. Zero new parts, zero new screws; the mast is unchanged.
# 2026-12-04 r8 (main ruling, stereo lead = StarTech USB2AC1MR): notch widened 15 x 10.5 -> 19.6 x 11.6 so the USB-A overmould (15.6 x 7.6, + 4) passes with TI fitted: no thread-before-TI order.
MAST_DECK = dict(gap=2.0, tongue=False, notch=dict(hy=9.8, depth=11.6, r=3.0), usb=dict(d=4.4, off=0.3, R=18.0, Xf=6.0, slot_start=59.5, jog_start=88.0))   # 2026-12-04 r4: every lead bend at the placeholder static R 18 (S-bend through the web slot from dz 59.5, y jog 0 -> -5 from dz 88); Xf = lead axis off the web front face
# 2026-12-04 stereo-camera regulator clamshell (electrical r19c request 4; main: self-threading M2, NO heat-set inserts, no adhesive, no snaps).
#   Bought Pololu S9V11F5 (#2836) inline in the stereo camera's right-angle USB-C lead, 0.10 m from the camera end. Envelope from Pololu's own
#   files (electrical/datasheets/pololu_s9v11f5/: drawing md5 f428ff3f..., STEP md5 335105fd...): board 7.62 x 11.43 (edge +-0.3), PCB 1.02,
#   parts 1.8 above / 1.35-1.4 below = 4.17 (STEP) / 4.22 (drawing) thick (the product page's "3.8" is NOT the full thickness), 3 pads at 2.54
#   pitch 1.27 from one short edge, no mounting hole.
#   Two printed parts (black PETG) INSIDE the mast channel on the web front face, centred on the existing spare hole pair (y +-16, dz 360):
#   base (recess 8.6 x 12.4 for the module = board at +0.3 on every edge + 0.19; wire bay 16 x 28 x 3.4 with 7.8 beyond each board end (electrical: >= 4 at the pin
#   end, all wires leave at the pin end = the TOP, camera side); 2 cable U-slots; 2 tie tongues; 2 wings) + lid (hold-down pad).
#   Vents (electrical: a closed pocket is +37 K = FAIL; 2 slots >= 1.5 x 8 on opposite faces required): 2 side slots 1.5 x 8 (low on the -y wall, high on
#   the +y wall) + 4 lid slots 1.5 x 10 (2 low, 2 high) = 84 mm2 free; the base floor (1.2) lies on the aluminium web.
#   Closed by 2 x ISO 4762 M2x8 self-threading into d1.9 pilots (user pilot table M2 1.9; 5.0 engaged = 2.5 D; boss wall >= 3.0 = 1.5 d).
#   Fixed to the mast through the wings: d3.8 holes (user pilot table M4 3.8) concentric with the web's d4.5 holes; ADOPTED = one 2.5 mm cable tie
#   through both (strap on the web rear face <= 1.2, inside the 2.0 mm TI lift-off gap); alternative with the same print = 2 x M4x10 ISO 7380-2
#   from behind the web, self-threading (6.8 engaged), but their 2.2 heads must then come out before TI lifts off. Local frame: X = x - web front
#   face (259), Y = y, Z = dz - z.
#   2026-12-04 (coordinator / electrical review): module body = the vendor STEP itself (mod_step, pins at the TOP end, underside parts on the floor).
#   Maximum material 8.2 x 12.0 x 4.3 (mod_max_t: 4.22 drawing stack + solder fillets) -> the lid pad stands t_play 0.5 above THAT (0.63 over the STEP).
#   PROVISIONAL (electrical: stereo lead part not yet chosen, placeholder OD 4.5 / static R >= 18): cable['d'] is the ONE parameter for the cable
#   entry (both U-slots + lid half-grooves follow it); MAST_DECK['usb']['d'] is the lead proxy diameter.
REG = dict(on=False,   # 2026-12-04 EC2 (main): clamshell DELETED (stereo S9V11F5 removed by the MP1584 module architecture)
            z=360.0, mod=(7.62, 11.43, 4.17), mod_under=1.35, mod_max_t=4.3, t_play=0.5, mod_step='../../../electrical/datasheets/pololu_s9v11f5/s9v11f5.step', pocket=(8.6, 12.4), floor=1.2, seat=2.4, depth=7.0, lid=3.0, hy=9.6, hz=22.0, cav=(8.0, 14.0),
           cable=dict(d=5.0, X=6.0, y=5.0), boss=dict(y=4.5, z=18.0, pilot=1.9, clear=2.4, pilot_floor=0.8), tongue=dict(l=9.0, hy=3.0, t=3.5, groove=(3.2, 1.4)),
           wing=dict(y=(9.6, 22.0), hz=5.0, hole_y=16.0, d=3.8), vents=dict(z=(-12.2, -9.8, 9.8, 12.2), hy=5.0, w=1.5), side_vents=dict(z=(5.5, 13.5), X=(4.4, 5.9)),
           tie_groove=(3.2, 0.6), screw=dict(d=2.0, l=8.0, dk=3.8, k=2.0))
# 2026-12-04 r4 PS11 carrier (main: holder is the cover agent's; PROVISIONAL like the rest). Bought Pololu D36V28F5 (drawing md5 c3348000..., STEP md5 a93376b0...:
#   17.78 x 20.32, PCB 1.57, parts 6.1 above / 1.1 below, 2 x d2.18 holes on a diagonal, 6 pads along one 17.8 edge). Electrical: 2 x M2 self-threading on posts,
#   wires leave one 17.8 edge with >= 12 clear, <= 1.5 W in FREE AIR, >= 5 mm on both faces, no face on a wall, behind a vented guard.
#   ONE print (black PETG) inside the mast channel on the web front face at the spare hole pair (y +-16, dz 120): plate 2.4 + 2 posts (board underside parts 5.0 off
#   the plate) + 2 side walls + slotted roof 5.0 over the tallest part + slotted top end; bottom end open (wires leave downward toward the web cable slot).
#   Board offset to +y (Y 5..22.8) so the stereo lead passes at Y -5. Held like the regulator clamshell: one 2.5 mm tie through the plate holes and the web's d4.5
#   holes, strap in a groove under the board. Local frame: X = x - 259, Y = y, Z = dz - z.
#   2026-12-04 r5 (electrical thermal result: the roofed guard ran 78-88 C at 1.5 W): NO PETG over the board footprint, board 10 mm off the plate, top end open.
#   Left: plate + 2 posts + two side RAILS along the 20.3 edges (1.0 off the board, 2.0 proud of the tallest part): they keep the stereo lead (y -5) and a
#   flat hand off the board; both ends and the whole front are open. Board thickness 1.575 (.062 in, vendor STEP; 1.57 gave a 0.07 mm3 head / board artefact).
#   2026-12-04 camera pass 4 (main): PS11A / PS11B and KIT_psbase are DELETED (one RECOM R-535.0PA on the injector board r1.4). on=False; the dz 120 hole pair stays as the stereo lead tie.
PS11 = dict(on=False, z=120.0, step='../../../electrical/datasheets/pololu_d36v28f5/d36v28fx-step-down-voltage-regulators.step', board=(17.78, 20.32, 1.575), above=6.10, below=1.1,
            holes=((2.2, 2.2), (15.58, 18.12)), y0=5.0, plate=2.4, air=10.0, air_front_min=5.0, plate_y=(-20.0, 25.4), hz=13.6, post=dict(d=5.5, tip_d=4.4, tip_l=1.4, pilot=1.9, pilot_depth=7.0),
            wall=1.6, side_play=1.0, rail_over=2.0, hole_y=16.0, hole_d=3.8, groove=(3.2, 1.4), screw=dict(d=2.0, l=6.0, dk=3.8, k=2.0))
GUSSET_A = None   # 2026-12-01: gussets merged into the mast channel (feet)
CAM = dict(board=(66.0, 30.0, 1.6), holes=(60.0, 24.0), base=52.0, fov=(65.0, 43.0), tilt=40.0, reach=1500.0, standoff=6.0, depth=17.72,
           bend=(262.0, 441.18), plate=(54.0, 72.0), t=4.75, c=None, bc=35.0, leg_z0=395.0)
BRIDGE = dict(web_z=(0.0, 0.0), m8=(), plug_taps=(), x=(212.65, 259.0), hy=25.0)   # (kept only so old scripts import; no bridge part)
RELAY = dict(x=(145.0, 205.0), hy=40.0, z=(-20.17, -0.17))

# 2026-12-02 packaging request B (MECHANICAL_REQUESTS 2026-12-01 evening): keel vents for the Pi 5 (closed keel 58 / 67 C vs 50 C).
#   LOW intake: 2 x 9 slots 3 x 80 in the DEEP keel floor (dz -223.6), x 128 ... 176 at 6 pitch, |y| 12 ... 92  -> 43.2 cm2 free.
#   HIGH exhaust: vertical slots 3 x 65 in both keel side walls (|y| 154) at dz -155 ... -90, x 122 ... 176 at 6 pitch, skipping the keel-screw
#   boss at x 140 (|x - 140| < 10)  -> 2 x 8 x 3 x 65 = 31.2 cm2. Centroids ~105 mm apart in height (>= 100 -> >= 30 cm2 each). Slots <= 3 wide.
KEEL_VENTS = dict(floor=dict(x=tuple(128.0 + 6.0 * i for i in range(9)), y=(12.0, 92.0), w=3.0),
                  side=dict(x=tuple(x for x in (122.0 + 6.0 * i for i in range(10)) if abs(x - 140.0) >= 10.0), z=(-155.0, -90.0), w=3.0))

# 2026-12-04 packaging O7 (keel_o7.py md5 92b7014a, LESSONS P134; main's ruling: no fan): HIGH EXHAUST field above the Pi compartment. The only outward VERTICAL face
#   between the gussets (|y| < 115) at dz -40..+10 is the FRONT wall of the band (x 387..390, foaming TPU 3 mm; the PETG hull stops at the seam dz -55.88).
#   2 x 19 columns per half-band x 2 rows of plain vertical slots 3 wide (like the keel fields), pitch 6 (ribs 3.0: TPU, not 1.2), rows dz -46..-19 and -16..+11
#   (3.0 bar between: a 57 mm TPU rib would fold under a finger), |y| 3.0..114.0 (3.0 land each side of the BL / BR seam at y 0).
#   76 slots x 3 x 27 = 61.56 cm2 free; lowest edge 65 above the Pi PCB plane (dz -111). Solid band left: 9.9 above the seam, 3.5 under the TI ledge (dz 14.5).
BAND_VENTS = dict(on=True, y0=4.5, pitch=6.0, n=19, w=3.0, rows=((-46.0, -19.0), (-16.0, 11.0)))

# 2026-12-02 overlap scan: the bracket leg (|y| <= 27) cut 8 mm3 into the mast's inner flange-bend radius (R3.18 tangent at |y| 25.6) -> leg_hy 25.4
# 2026-12-02 F30 (coordinator): the collar skirt (inner |y| 150 = 3.0 off the wrap) passes the column C1b wrap-tie heads (M5 ISO 7380-2, 2.75 proud,
#   flange r 5.9) at x -60.5 / 86, z 313. Lateral play up to 0.67 (lift CALCS 5.1) -> inside relief grooves 1.5 deep (2.75 + 0.67 + 1.0 = 4.42 <= 4.5),
#   half-width 5.9 + 1.0 + 0.67 = 7.6, full skirt height; skirt wall 4.0 -> 2.5 there; outer skin unchanged.
SKIRT_RELIEF = dict(x=(-60.5, 86.0), hw=7.6, d=1.5)
# 2026-12-02 ARM BOLT-ON MODULE (coordinator GO; DESIGN_NOTES 2026-12-02 ~16:00 + evening; cad/arm_b/module_mount.py rev M, owner a8d66e07916f6bb09 / ac59fb2a6fdc9ba7a).
#   Robot frame, LEFT (+y); the right side mirrors. The TC cap quads leave the carriage: they become the module deck MD (module_mount.md() still builds
#   it from sleeve2.TC_quads(), so that function stays). TI: open notch for the MD connector tongue (robot x 211..297, |y| 110..140) + 0.3 (open to the
#   rear rebate wall at x 207: no 3.7 mm acrylic finger; MD tongue asked to run to x 207, zero gap like the old cap). G0 grommet hole for the robot lead
#   H0 (d9.7). Band ledge (z 14.5..17.2) removed inside the MD outline and under the MD tongue (lift-out of JB / JBP / S1 / ear heads).
ARM_MODULE = dict(on=True,
                  ti_notch=dict(x=(206.0, 297.3), y=(109.7, 141.0), r=4.3),        # x0 206 = through the TI rear edge (TI starts at 207 in the rebate)
                  # 2026-12-04 G0 (main's rulings on electrical r19c FINAL rev 2): d16 / ID 12 rubber grommet -> d22.225 (7/8 in) hole for a bought Heyco SB 875-10
                  #   nylon snap bushing (part 2123 black / 2124 white), because the bundle is H0 + U0 = d10.3 and the user's pass-through rule is + 4 mm.
                  #   Heyco catalogue page 6-3 (electrical/datasheets/heyco_sb875_10/, PDF md5 7d995aa4..., drawing 51e4015f...): mounting hole .875 (22.2), ID A .63 (15.9),
                  #   head B .95 (24.2), overall height C .45 (11.5), multiple locking steps for panels up to .125 (3.2), push-back 35 lb (156 N), nylon 6/6.
                  #   NOT published: head thickness and finger shape. head_t 2.0 [E] is scaled from the catalogue outline (16 of 93 px of C); the checks use
                  #   BOTH limits: head 2.0 above TI (top dz 22.5) and head 1.6 for the body below (bottom dz 10.6 = electrical's value); fingers below the
                  #   panel modelled as a full ring r 11.9 [E] (hole r + 0.8). Head on the TI TOP (pushed in from above), body + fingers below.
                  #   Exact web to the mast opening 7.33 (was 10.44 at d16). Old value: d_prev.
                  # 2026-12-04 r4 (main: the arm pulls the lead UP; a head on top is held only by its snap fingers): the bushing is fitted from BELOW
                  #   (side='below'): head under TI, fingers above. Up-pull: collar -> head -> TI underside = positive stop; the latch only stops it dropping.
                  g0=dict(xy=(251.0, 50.0), d=22.225, d_prev=16.0, side='below',
                          bushing=dict(pn='Heyco SB 875-10 (2123 black)', id=15.9, head_d=24.2, h=11.5, body_d=22.2, panel_max=3.2, head_t=2.0, head_t_min=1.6, finger_r=11.9, pushback_N=156.0)),
                  # 2026-12-04 H0 strain-relief collar (electrical r19c rev 2: replaces the withdrawn SR bar; constraints: bore = bundle 10.3, OD <= 20 toward H0 R,
                  #   5.5 tall at dz 5.1..10.6 directly under the bushing body). TWO printed halves (black PETG) split on the plane x = 251, 0.6 gap, clamped on
                  #   the bundle by 2 x ISO 4762 M2x8 along x at y +-7.6 from the lead axis, heads on the +x half (away from H0 R), self-threading d1.9
                  #   pilots in the -x half (4.9 engaged = 2.45 D). Disc r 10 (bears on the bushing end r 7.95..11.1) + two small ears (x -6..2.8, to
                  #   |y| 10.35) that carry the screws: an OD 20 circle cannot hold an M2 with any wall. Largest radius 11.1 (ear corner): >= 0.5 to H0 R
                  #   at ANY rotation, 1.9 as fitted.
                  #   PROVISIONAL (electrical 2026-12-04): bore = the H0 + U0 bundle diameter = ONE parameter (ridges follow it). U0 holds at d6.0 -> 10.3;
                  #   if the flex-rated wrist cable is chosen (U0 d6.9) the bundle is 10.8: set bore 10.8 (pilot-to-bore wall 1.5 -> 1.25, audit >= 1.2).
                  #   2026-12-04 main's grip rule (electrical fit run c): ONE driving parameter 'bundle' (H0 + U0 bundle diameter, WORKING VALUE 10.4 = U0 d6.2;
                  #   may become ~9.9-10.0 (Gore cable) or 10.8 (flex cable): NOT frozen). collar_derive() sets bore = bundle + bore_over (0.3),
                  #   rib inner d = bundle - rib_under (0.8: 0.4 radial squeeze), rib edges R edge_r (0.5), sy / ear y / head_flat from the bore
                  #   (clearance-hole wall to the bore 1.25). Split gap 0.6 stays open at the design grip (the ribs reach the squeeze at the modelled position).
                  # 2026-12-04 r4 (main / electrical): the bundle is NOT round. H0 = 4 x 16 AWG + CAN pair in Alpha FIT-221-3/8 shrunk tight = one rigid round,
                  #   packed OD min 6.88 / nom 7.22 / max 7.57, envelope max 7.96 (sleeve dict = THE driving numbers, PROVISIONAL). U0 = 4 loose 22 AWG singles d1.6
                  #   + data cable d3.5 max (L-com) or ~2.0 (Gore). The collar GRIPS ONLY THE H0 SLEEVE: ribs (+x half) and two R1.0 noses (-x half) at
                  #   packed-min - 0.8 (0.40 radial squeeze at min, 0.57 nom, 0.745 max: the split gap opens, nothing has to close); bore = envelope max + 0.3.
                  #   U0 passes LOOSE through a pocket on the -x side (toward its break-out): mouth |Y| <= 2.4 (narrower than the smallest sleeve: the noses are a
                  #   V-seat at 57 deg), chamber |Y| <= 4.9 from X -4.6 out to r 8.4. Nothing bears on the data cable. The collar and the H0 axis sit off_x = +1.5 from the
                  #   hole axis so sleeve + U0 are both inside the bushing bore.
                  # 2026-12-04 M3 (electrical via main, constraint B): ribs straight on the H0 jacket bite 0.745 at packed max = 0.185 deeper than the min jacket wall.
                  #   A 20 mm GRIP SLEEVE (Alpha FIT-221-1/2, electrical's BOM line) is shrunk over the H0 jacket at the collar: OD 8.06..8.66 (packed basis).
                  #   grip dict = THE driving numbers: rib / nose tip d = rib_tip 7.58 (bite 0.24 at 8.06, 0.54 at 8.66: always inside the grip sleeve), bore =
                  #   max(bore_min 8.9, grip max + bore_over) = 8.96. Axial register: the sleeve's LOWER end is flush with the collar BOTTOM face (dz 10.0), it runs up
                  #   through the bushing to dz 30 (the H0 riser is only straight from dz 3.3, so it cannot hang below the collar). ch_x -4.6 -> -5.0 keeps the
                  #   bore-to-chamber web >= 1.2 at the pocket mouth with the larger bore. Hand-laid H0 (7.95 -> 9.04 sleeved) is NOT covered: flagged to main.
                  collar=dict(sleeve=dict(min=6.88, nom=7.22, max=7.57, env_max=7.96), grip=dict(pn='Alpha FIT-221-1/2', min=8.058, nom=8.35, max=8.654, length=20.0, z_below=2.0), rib_tip=7.91, rib_tip_band=(7.87, 7.95), print_tol_d=0.10, bore_min=9.2,
                              # r7 (electrical grip_sleeve_r6_pass4.py md5 38068262, PACKED basis only, comb jig mandatory): tip band 7.87..7.95 -> nominal 7.91; an FDM bore
                              #   holds about +-0.10 on diameter [E], NOT the 0.08 band -> printed tip 7.81..8.01. gap 0.0: the halves close FACE TO FACE, so the tip circle
                              #   (not the screw torque) sets the bite. Sleeve zone dz 8..28 (z_below 2.0 under the collar: +-1 axial tolerance keeps both ribs on it).
                              #   Setting gauge (harness tool): gauge dict below, sleeve2.h0_gauge().
                              bore_over=0.3, rib_under=0.8, off_x=1.5,
                              pocket=dict(hy=2.4, nose_r=1.0, ch_x=-5.2, ch_hy=4.9, r=8.6), z=(5.1, 10.6), r=10.0, gap=0.0,
                              gauge=dict(fixed=27.1, id=8.6, od=12.6, slot=6.6, lead_from_route_start_to_dz28=dict(L=139.6, R=215.3), made=dict(L=250.0, R=330.0)), ear=dict(x=(-6.0, 2.8), r=2.0), pilot=1.9, clear=2.2, hole_wall=1.95,
                              screw=dict(d=2.0, l=8.0, dk=3.8, k=2.0), rib=dict(w=1.4, z=(1.6, 3.9), edge_r=0.5)),
                  ledge_cuts=[(206.5, 385.5, 139.5, 317.8, 13.0, 17.3),           # MD outline
                              (210.5, 297.5, 109.5, 140.5, 12.5, 17.5)],          # under the MD connector tongue (S1 pigtail column x 207..259)
                  # 2026-12-06 carriage cleanup (main GO): the MD-outline cut's square corner (206.5, 317.8) is r 25.07 from the band R25 corner axis (220.5, 297),
                  #   but the top roll (tube r 8 at r 17, z 12.5) leaves the skin at r 23.4 at z 17.3: the cut broke through = a triangular hole in the roll.
                  #   Keep the band material at r >= 21.1 from that axis in the cut (>= 0.5 to the MD R8 corner, centre (215, 308.3), max r 20.57). = Onshape 'cl r25 L/R'.
                  ledge_corner_keep=dict(ax=(220.5, 297.0), r=21.1))

# 2026-12-04 WRIST CABLE EXIT (main ruling (b)): the two wrist USB cables (igus CFBUS.065, bare jacket d 5.5) do NOT go through G0. Each leaves through the band's
#   wing REAR wall (x 200..203, facing the column) at y +-262 (r1: was +-238, where the lift seat tab / plate, |y| <= 251.2, fills the space under the cable: the saddle was inside it), 24 outboard of the J1 axis (299, +-238). Band (TPU): U notch from the bottom edge, 6.5 wide
#   (d + 2 x 0.5), semicircular top r 3.25 centred dz -36.75. Wing (PETG, fitted from below): a TONGUE x 200..206 that rises into the notch to dz -40.0 (0.5 under the
#   jacket, top edges R 2.0) and closes it, and a tie SADDLE x 211..223 (top dz -40.0, edges R 2.0) with a PLT1M-C slot pair 3.5 x 2.0 at +-5.4 joined by a tunnel:
#   tie centre x 217 = 17 mm inside the exit face (CAMERA_END rev C T-C1: 15-25). Cable level = seat-plate / gusset top (dz -40) + 0.5.
#   Routes and checks: wrist_exit.py / verify_exit.py. No lift, frozen or SendCutSend part changes.
WRIST_EXIT = dict(on=True, y=262.0, d=6.0, clr=0.5,   # 2026-12-06 M17: L-com CSMUAB-3M sleeved Techflex PTN0.25 ~d6.0 (was CFBUS d5.5): rn 3.5, zc -36.5, 0.5 all round
                  z_seat=-40.0, wall_x=(195.5, 203.0),   # 2026-12-06: wall outer face 200 -> WING_REAR_X 195.5 (tongue x 195.5..206)
                  tongue=dict(x1=206.0, play=0.2, r=2.0),
                  saddle=dict(on=False, x=(211.0, 223.0), hy=8.0, r=2.0, tie_x=217.0, slot=(3.5, 2.0), off=5.4, tunnel_z=(-47.5, -45.5)), bend_R=28.0, loop_R=30.25, x_cross=245.3)   # r2 (main): 245.0 -> 245.3, TB J5 pull box 0.21 -> 0.51
WRIST_EXIT['zc'] = WRIST_EXIT['z_seat'] + WRIST_EXIT['clr'] + WRIST_EXIT['d'] / 2; WRIST_EXIT['rn'] = WRIST_EXIT['d'] / 2 + WRIST_EXIT['clr']
# 2026-12-04 FOUND while placing the exit (verify_exit, exact): the lift seat tab + A36 seat plate (x from 199.0 since lift rev 5.2j, |y| 133.7..251.2,
#   dz -55.88..-40.0) pass THROUGH the band wing rear wall (x 200..203, |y| 189..251.2) and the wing ribs at x 214 / 248 (|y| 199..251.2). Mesh-distance
#   checks read it as 0.0 contact; the all-pairs volume check has no lift body. Relief: the band wall and the ribs are cut back to gap off the seat envelope.
#   The plate end (x 199.0) stands 1.0 proud of the band outer face (x 200) in a 62 x 16.4 window per side: PROVISIONAL, main to rule (window / local bulge).
SEAT_RELIEF = dict(on=True, gap=0.5, box=(G1.SEAT['x'][0], G1.SEAT['x'][1], G1.SEAT['y'][0], G1.SEAT['y'][1], G1.SEAT['plate_dz'][0], G1.SEAT['tab_dz'][1]))
# 2026-12-04 (main ruling): keel SLOTS for the lift gusset bottom edges (dz -150 since lift 5.2h; keel floor -134.5 / inner -131.5): the edges show 15.5 below the
#   keel floor. Slot = gusset thickness |y| 121..127.35 + gap each side, from where the edge (-150 - gap) meets the slanted inner floor (x 223.9) to the gusset front
#   end 384 + gap; plan corners R 2. The keel front wall (x 387..390) and 2.5 mm of floor stay in front of the slot; the floor is whole behind x 222.5.
KEEL_SLOT = dict(on=False,   # 2026-12-06: OFF (floor dropped to KEEL_FLOOR, the gussets stay inside)
                  gap=0.5, x=(222.5, G1.GUS_OUTLINE[3][0] + 0.5), y=(G1.GUS['y'][0], G1.GUS['y'][1]), r=2.0, z_top=-128.0)

def collar_derive(bundle=None):
    """fill the derived H0 collar numbers from the ONE bundle diameter (call again after changing ARM_MODULE['collar']['bundle'])."""
    c = ARM_MODULE['collar']; sv = c['sleeve']
    if bundle is not None: sv.update(min=float(bundle) - 0.34, nom=float(bundle), max=float(bundle) + 0.35, env_max=float(bundle) + 0.74)
    c['bundle'] = sv['nom']; gs = c.get('grip') if bundle is None else None                # grip sleeve (M3): the ribs bear on IT, not on the H0 jacket
    if gs: c['bore'] = round(max(c['bore_min'], gs['max'] + c['bore_over']), 3); c['rib_d'] = c['rib_tip']; gr = gs
    else: c['bore'] = round(sv['env_max'] + c['bore_over'], 3); c['rib_d'] = round(sv['min'] - c['rib_under'], 3); gr = sv
    c['rib']['h'] = round((c['bore'] - c['rib_d']) / 2, 3)
    c['squeeze'] = dict(min=round((gr['min'] - c['rib_d']) / 2, 3), nom=round((gr['nom'] - c['rib_d']) / 2, 3), max=round((gr['max'] - c['rib_d']) / 2, 3))
    pk = c['pocket']; rn = pk['nose_r']; dn = c['rib_d'] / 2 + rn; pk['nose_xy'] = (round(-math.sqrt(dn ** 2 - (pk['hy'] + rn) ** 2), 3), round(pk['hy'] + rn, 3))
    z1 = ZT - 3.0 - ARM_MODULE['g0']['bushing']['head_t'] if ARM_MODULE['g0'].get('side') == 'below' else c['z'][1]; c['z'] = (round(z1 - 5.5, 3), round(z1, 3))   # directly under the bushing head
    c['sy'] = round(c['bore'] / 2 + c['clear'] / 2 + c['hole_wall'], 3); c['ear']['y'] = round(c['sy'] + 2.75, 3); c['head_flat'] = round(c['sy'] - c['screw']['dk'] / 2 - 0.2, 3)
    return c
collar_derive()
