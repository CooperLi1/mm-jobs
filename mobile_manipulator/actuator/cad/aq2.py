"""AQ2 rev H: machined-metal pancake actuator. CubeMars RO100 Lite frameless outrunner, one 7.5:1 planetary stage (12/33/78, rev H) nested
inside the stator (Mini Cheetah layout), RB6013 crossed-roller output, moteus-r5 on the back.   Run: python -I aq2.py out2
Revs B-G = Codex reviews r1-r6 (review/aq2_r*.md) + the DFM pass, each verified (NOTES.md). Threads, fits and blind
depths are controlled by ../MACHINING_SCHEDULE.md and ../GDT.md, not by the simplified STEP cylinders.

Layout (Z axis, output toward +Z):
- STATIONARY: stator bonded on the aluminium hub (fixtured, 0.05-0.10 radial bond gap; no dowels). The steel ring insert
  sits in the hub bore, driven by 3 x Ø2.5 hardened keys (drilled + reamed at the seam, 0.2 below the ring face). It is clamped forward against
  the hub shoulder by a threaded M74x1 ring retainer (Ø66 bore, Ø70.6 contact nose). Hub flange -> RB6013 outer race -> front housing
  (8 x M3, 2 dowels, Ø104 register). Shell -> rear housing: 6 x M3, continuous Ø116 register. The rear housing rim
  is the arm-link mount (6 x M4) and the heat path.
- ROTOR: aluminium cup on one 3803-2RS in the rear housing. The inner race is clamped by a 3 mm M16x0.75 nut, the
  outer race by an M28x0.75 ring. A hardened steel coupling insert (through-broached hex, 2 dowels) drives the
  FLOATING sun: 8.000 AF hex in 8.030 AF, 10-20 um crown per flat (drawing note). Sun axial float 0.2 between the insert face and a hardened thrust button.
- OUTPUT: 3 planets (20.3 wide, 0.15 end float, ground washers) on HK0810 pairs on Ø8 pins. Pins are pressed in the
  carrier and captured by the blind holes of a 4140 rear plate (Ø54 x 4), which is clamped to the carrier through
  its 3 integral Ø10.5 posts (one 7075 part, M3 x32 FH). Carrier on the RB6013; 9 mm 7075 presser, Ø24 pilot, 2 x Ø5 dowels into the link.
- ENCODERS: the r5's own Ø6 magnet in the cup hub end, 2.1 mm from the MA600 (B.Cu, facing the rotor). Output: ring
  magnet on the carrier, read side-on by an MA600 board bonded on the R33.05 wall of a 16-wide front pocket.
- WIRES: phase leads cross over the cup edge (recess), run back in a Ø20 axial scallop (R51) at 315 deg (next to the moteus phase terminals), through
  the rear housing into the cap. Leads need extending to 150-180 mm. Encoder cable: two Ø8 crossover cuts in the hub, Ø12 scallop at 90 deg.
- DRIVER COOLING: moteus FETs (F.Cu) under the bought r5 heat spreader -> 0.5 mm pad (0.40 gap) -> flat cap land -> cap.

Assembly (insertion paths checked against throats):
1. Ring insert into hub from the rear; ream + fit the 3 keys; ring retainer from the rear (Ø66 bore).
2. Stator onto the hub (fixture, bond). Encoder board into its slot from the front.
3. Gearbox cartridge on the bench (supplied as a matched set: carrier with pins fitted + rear bridge):
   washers, needles, planets; rear bridge with integral posts (3 x M3x32 FH). Check end float and free rotation.
4. Cartridge into the hub from the FRONT (planet sweep Ø63.2 < throat Ø64.4), planets mesh into the ring; RB6013
   onto the carrier, presser (8 x M3); front housing over it (8 x M3, 2 dowels). The crossed roller never sees
   the pin press force.
5. Rotor: coupling insert + 2 dowels into the cup, cure, verify/grind the Ø17 journal WITH the insert in; 3803 into
   the rear housing (M28 ring); cup journal into it (M16 nut); sun into the insert.
   The rotor module slides in from the back (sun into the planets); rear housing to shell (6 x M3).
6. moteus on the 4 bosses, spreader, pad, cap (3 x M3x25 into the rear-housing bosses).
"""
import math, sys, os, json, itertools, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
import numpy as np
from params_aq2 import *
import gears

OUT = sys.argv[1] if len(sys.argv) > 1 else "out2"
if os.path.isdir(OUT):
    for f in os.listdir(OUT):
        if f.endswith((".step", ".npz", ".json")):
            os.remove(os.path.join(OUT, f))
os.makedirs(OUT, exist_ok=True)
DEG = math.pi / 180


def cyl(d, z0, z1, x=0, y=0):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)


def tube(od, idd, z0, z1, ch0=0.0, ch1=0.0, chi0=0.0, chi1=0.0):
    ro, ri = od / 2, idd / 2
    pts = []
    pts += [(ri, z0 + chi0), (ri + chi0, z0)] if chi0 else [(ri, z0)]
    pts += [(ro - ch0, z0), (ro, z0 + ch0)] if ch0 else [(ro, z0)]
    pts += [(ro, z1 - ch1), (ro - ch1, z1)] if ch1 else [(ro, z1)]
    pts += [(ri + chi1, z1), (ri, z1 - chi1)] if chi1 else [(ri, z1)]
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


def ring_at(n, r, phase=0.0):
    return [(r * math.cos(phase + 2 * math.pi * k / n), r * math.sin(phase + 2 * math.pi * k / n)) for k in range(n)]


def holes(part, pts, d, z0, z1):
    for x, y in pts:
        part = part.cut(cyl(d, z0, z1, x, y))
    return part


def polar(r, a):
    return (r * math.cos(a), r * math.sin(a))


def box(cx, cy, w, h, z0, z1, ang=0.0):
    b = cq.Workplane("XY").workplane(offset=z0).center(cx, cy).rect(w, h).extrude(z1 - z0)
    return b.rotate((0, 0, 0), (0, 0, 1), math.degrees(ang)) if ang else b


def radial(r0, r1, w, z0, z1, a):
    """Box spanning radius r0..r1, width w, at angle a."""
    return box((r0 + r1) / 2, 0, r1 - r0, w, z0, z1, a)


def csk(part, pts, z_face, d_head, d_hole, depth_dir=1):
    """Countersink (90 deg) opening at z_face; depth_dir +1 = material is at z > z_face."""
    h = (d_head - d_hole) / 2
    for x, y in pts:
        z0 = z_face if depth_dir > 0 else z_face - h
        cone = cq.Solid.makeCone(d_head / 2 if depth_dir > 0 else d_hole / 2, d_hole / 2 if depth_dir > 0 else d_head / 2,
                                 h, cq.Vector(x, y, z0), cq.Vector(0, 0, 1))
        part = part.cut(cq.Workplane().add(cone))
    return part


P = {}
BODY, FACE, TRIM = (0.24, 0.24, 0.26), (0.07, 0.07, 0.08), (0.62, 0.63, 0.65)
STEEL, ALU, COPPER, MAGNET, PCB = (0.72, 0.73, 0.76), (0.80, 0.81, 0.83), (0.72, 0.45, 0.20), (0.35, 0.35, 0.40), (0.10, 0.40, 0.20)
WIRE = (0.85, 0.15, 0.10)
A_PH, A_ENC = -math.pi / 4, math.pi / 2       # rev H: phase route at 315 deg, next to the moteus phase terminals              # phase-lead route / encoder-cable route angles

# ================= motor (bought) =================
lam = tube(ST_LAM_OD, ST_BORE, *ST_LAM_Z)
for a in (0, math.pi):
    lam = lam.cut(cyl(2.0, ST_LAM_Z[0] - 1, ST_LAM_Z[1] + 1, *polar(ST_BORE / 2, a)))
ends = tube(ST_LAM_OD - 1, ST_WIND_ID, ST_Z[0], ST_LAM_Z[0]).union(tube(ST_LAM_OD - 1, ST_WIND_ID, ST_LAM_Z[1], ST_Z[1]))
P["stator"] = (lam.union(ends), "bought", COPPER)
P["rotor_ring"] = (tube(RO_OD, RO_ID, *RO_Z), "bought", MAGNET)

# ================= stationary: stator hub (aluminium) + steel ring insert =================
# Turned part + drilled holes + slots reachable along Z (DFM pass): no integral keys, no internal side pockets.
RING_INS_Z = (3.0, 25.0)
FL_Z = (28.5, 35.5)                                                            # flange 7 mm: M3 engagement 6 (F7)
RET_Z = (0.0, RING_INS_Z[0])                                                   # threaded ring retainer M74x1 (3 pitches; axial load ~0)
hub = tube(ST_BORE - 0.15, RING_OD, RET_Z[0], 24.5)                            # rev F: Ø77.85 nominal: bond gap, finish to measured stator bore                                   # stator seat around the ring insert
hub = hub.cut(tube(73.0, RING_OD - 1, RET_Z[0] - 0.1, RET_Z[1]))              # M74x1 thread, drawn at pre-thread bore Ø73 (minor 72.92 > ring Ø71)
hub = hub.union(tube(79.0, RING_OD, ST_LAM_Z[1], RING_INS_Z[1]))               # lip: axial stop for the lamination stack
hub = hub.union(tube(79.0, 64.4, RING_INS_Z[1], FL_Z[0]))                      # shoulder the ring is clamped against
hub = hub.union(tube(104.0, 64.4, FL_Z[0], 33.0))                              # rev H: throat Ø64.4 > planet sweep Ø63.2: gearbox cartridge goes in from the front
hub = hub.union(tube(104.0, 67.0, 33.0, 34.5))                                 # 0.5 mm labyrinth around the carrier shoulder
hub = hub.union(tube(104.0, CRB["out_sh"], 34.5, FL_Z[1]))                     # relief: outer-race shoulder ID >= 82
# rev D: no stator pins (12:1 half-holes). Stator bonded on a fixtured 0.05-0.10 radial bondline; torque 12 N.m -> 0.06 MPa shear.
KEY_A = [30 * DEG, 150 * DEG, 270 * DEG]
KEYS = [polar(34.3, a) for a in KEY_A]                                         # Ø2.5 keys at R35.1: drill envelope R36.35 < thread minor R36.46
KEY_Z = (RING_INS_Z[0], RING_INS_Z[0] + 14.0)
hub = holes(hub, KEYS, 2.5, KEY_Z[0] - 0.1, KEY_Z[1])
FH_SCREWS = ring_at(8, 48.5, 22.5 * DEG)
hub = holes(hub, FH_SCREWS, 2.60, FL_Z[0] - 0.1, FL_Z[1] + 0.1)                 # M3 pre-tap (F4), 7 mm through
DOWELS_FH = [polar(48.5, 45 * DEG), polar(48.5, 225 * DEG)]
hub = holes(hub, DOWELS_FH, 4.0, 31.0, FL_Z[1] + 0.1)
MAG_Z = (25.0, 28.5)
SENS_Z = (MAG_Z[0] + MAG_Z[1]) / 2 + SENS_OFFSET
hub = hub.cut(radial(30.0, 33.05, 16.0, RING_INS_Z[1] - 0.05, FL_Z[1] + 0.1, A_ENC))  # rev F: PCB pocket 16 wide, R33.05 bonded wall (datum), from the front
EC_IN, EC_OUT = polar(36.8, A_ENC), polar(43.7, A_ENC)                          # rev F: cable crossover = two Ø8 axial cuts that overlap at Z28.4-31
hub = hub.cut(radial(30.0, 36.8, 8.0, 28.4, FL_Z[1] + 0.1, A_ENC)).cut(cyl(8.0, 28.4, FL_Z[1] + 0.1, *EC_IN))     # from the front
hub = hub.cut(radial(43.7, 53.0, 8.0, FL_Z[0] - 0.1, 31.0, A_ENC)).cut(cyl(8.0, FL_Z[0] - 0.1, 31.0, *EC_OUT))   # from the rear
PH_C, ENC_C = polar(51.0, A_PH), polar(54.5, A_ENC)                           # rev D: wire channels are Ø20 / Ø12 end-mill scallops along Z
hub = hub.cut(cyl(20.0, FL_Z[0] - 0.1, 32.5, *PH_C))                           # phase-lead crossover (from the rear)
P["stator_hub"] = (hub, "aluminium", ALU)

ring_ins = gears.ring(ZR, M, RING_INS_Z[1] - RING_INS_Z[0], RING_OD, x=XP, bl=BL, ra=RING_TIP_R).translate((0, 0, RING_INS_Z[0]))
ring_ins = holes(ring_ins, KEYS, 2.5, KEY_Z[0] - 0.1, KEY_Z[1])
P["ring_gear"] = (ring_ins, "steel, nitrided", STEEL)
for i, (x, y) in enumerate(KEYS):
    P[f"ring_key_{i}"] = (cyl(2.5, KEY_Z[0] + 0.2, KEY_Z[1], x, y), "bought", STEEL)   # 0.2 below the ring rear face
rr = tube(73.0, 66.0, RET_Z[0], RET_Z[1] - 0.5).union(tube(69.0, 66.0, RET_Z[1] - 0.5, RET_Z[1]))   # rev E: Ø70.6 nose clamps the ring, body 0.5 short of the step
rr = holes(rr, [polar(34.8, math.pi / 2), polar(34.8, -math.pi / 2)], 1.8, RET_Z[0] - 0.1, RET_Z[0] + 1.5)   # face-spanner holes
P["ring_retainer"] = (rr, "steel", STEEL)

# ================= stationary: front housing + shell =================
CRB_Z = (FL_Z[1], FL_Z[1] + CRB["w"])
FRONT_Z1 = CRB_Z[1] + 7.0                                                      # 7 mm outer-race clamp lip
SHELL_Z0 = -5.5
NOSE_OD = 108.0
fh = tube(REAR_OD, 116.0, SHELL_Z0, 0.0)                                       # rear band Ø130, continuous turned Ø116 bore (no bosses)
fh = fh.union(tube(SHELL_OD, 116.0, 0.0, 3.0)).union(tube(SHELL_OD, SHELL_ID, 3.0, 4.0)).union(tube(SHELL_OD, 120.0, 4.0, FL_Z[0]))   # rev H: Ø120 bore mid-shell (-35 g)
fh = fh.union(tube(SHELL_OD, 104.0, *FL_Z))                                    # register on the hub flange Ø104 H7/g6
fh = fh.union(tube(NOSE_OD, CRB["D"], *CRB_Z))                                 # stepped nose around the RB6013
fh = fh.union(tube(NOSE_OD, CRB["out_sh"], CRB_Z[1], FRONT_Z1, 0, 1.0, 0, 0.6))
fh = holes(fh, FH_SCREWS, 3.4, CRB_Z[0] - 0.1, FRONT_Z1 + 0.1)
fh = holes(fh, FH_SCREWS, 6.2, FRONT_Z1 - 4.2, FRONT_Z1 + 0.1)                 # M3x22: 6.2 mm full engagement
fh = holes(fh, DOWELS_FH, 4.0, CRB_Z[0] - 0.1, CRB_Z[0] + 4.5)
RH_SCREWS = ring_at(6, 60.5, 0.0)                                            # rev H: reclocked clear of the 315 deg phase route
fh = holes(fh, RH_SCREWS, 2.60, SHELL_Z0 - 0.1, SHELL_Z0 + 8.0)
MOUNT = ring_at(6, 60.5, 45 * DEG)
# rev E: no tip relief in the shell (was a 0.25 crescent): link M4 length set for 7-7.5 mm in the 8.5 rim
fh = fh.cut(cyl(20.0, SHELL_Z0 - 0.1, 32.5, *PH_C))                            # phase channel: Ø20 cutter at R50.5 (2.5 wall left)
fh = fh.cut(cyl(12.0, SHELL_Z0 - 0.1, 31.0, *ENC_C))                           # encoder channel: Ø12 cutter at R54.5
P["front_housing"] = (fh, "aluminium", BODY)

# ================= rotor =================
CUP_OD = 111.0                                                                 # 1.6 mm wall around the back iron
CUP_Z = (-4.5, RO_Z[0])
B3803_Z = (-13.5, -6.5)
HUB_END = -16.5                                                                # rev D: 3 mm nut + retainer (was 2)
cup = cyl(CUP_OD, *CUP_Z)
cup = cup.union(tube(CUP_OD, RO_OD + 0.15, CUP_Z[1], RO_Z[1]))                 # rev F: Ø108.45 nominal bond gap
cup = cup.union(cyl(20.0, B3803_Z[1], CUP_Z[0]))                               # inner-race shoulder
cup = cup.union(cyl(B6803["d"], B3803_Z[0], B3803_Z[1]))                       # ground Ø17 journal
cup = cup.union(cyl(15.2, HUB_END, B3803_Z[0]))                                # rev E: M16x0.75 end thread (drawn at minor), separate from the journal
cup = cup.union(tube(65.0, 63.0, CUP_Z[1], 2.5))                               # labyrinth rib inside the ring retainer (2.5 overlap)
cup = cup.cut(cyl(60.0, -2.0, CUP_Z[1] + 0.1))                                 # 1 mm recess under the carrier plate
INS_Z = (-9.5, -2.0)
cup = cup.cut(cyl(14.0, INS_Z[0], INS_Z[1] + 0.1))                             # bore for the steel coupling insert
CPL_DOWELS = [polar(7.0, 0), polar(7.0, math.pi)]
cup = holes(cup, CPL_DOWELS, 2.0, -6.3, INS_Z[1] + 0.1)
cup = cup.cut(cyl(MAG_ROTOR["d"] + 0.05, HUB_END - 0.1, HUB_END + MAG_ROTOR["h"]))
cup = cup.cut(tube(94.0, 70.0, CUP_Z[0] - 0.1, CUP_Z[0] + 0.8))               # rev D: two turned grooves replace 12 milled pockets
cup = cup.cut(tube(54.0, 34.0, CUP_Z[0] - 0.1, CUP_Z[0] + 0.5))
P["rotor_cup"] = (cup, "aluminium", ALU)
HEX_AF = 8.0
ins = cyl(14.0, *INS_Z).cut(cq.Workplane("XY").workplane(offset=INS_Z[0] - 0.1).polygon(6, (HEX_AF + 0.03) / math.cos(math.pi / 6)).extrude(INS_Z[1] - INS_Z[0] + 0.2))
ins = holes(ins, CPL_DOWELS, 2.0, -6.3, INS_Z[1] + 0.1)
P["coupling_insert"] = (ins, "steel, hardened, through-broached hex", STEEL)
for i, (x, y) in enumerate(CPL_DOWELS):
    P[f"coupling_dowel_{i}"] = (cyl(2.0, -6.3, INS_Z[1], x, y), "bought", STEEL)
rn = tube(21.0, 15.2, HUB_END, B3803_Z[0])                                     # M16x0.75 nut, pre-thread bore Ø15.2
for a in (0, math.pi):
    rn = rn.cut(radial(8.0, 11.0, 2.0, HUB_END - 0.1, HUB_END + 1.0, a))        # face-drive slots
rn = rn.cut(cyl(17.2, B3803_Z[0] - 0.4, B3803_Z[0] + 0.1))                      # rev F: 0.4 recess over the journal end: no bottoming
P["rotor_nut"] = (rn, "steel", STEEL)                                           # M16x0.75 nut, 3 mm, Loctite 243
P["rotor_magnet"] = (cyl(MAG_ROTOR["d"], HUB_END, HUB_END + MAG_ROTOR["h"]), "bought", MAGNET)

SUN_G_Z = (3.5, 24.0)
sun = cq.Workplane("XY").workplane(offset=-9.4).polygon(6, HEX_AF / math.cos(math.pi / 6)).extrude(-1.95 + 9.4)   # crowned (barrel) hex
sun = sun.union(cyl(10.0, -1.95, -0.5))                                        # shoulder: rear axial stop on the insert (0.05)
sun = sun.union(cyl(7.6, -0.5, SUN_G_Z[0]))                                   # hob runout neck below root Ø8.40
SUN_PHASE = 180.0 / ZS if ZP % 2 == 0 else 0.0
sun = sun.union(gears.spur(ZS, M, SUN_G_Z[1] - SUN_G_Z[0], x=XS, bl=BL, ra=SUN_TIP_R).rotate((0, 0, 0), (0, 0, 1), SUN_PHASE).translate((0, 0, SUN_G_Z[0])))
sun = sun.union(cyl(3.0, SUN_G_Z[1], SUN_G_Z[1] + 0.35))                       # nose: front stop on the thrust button (0.15)
P["sun"] = (sun, "steel, case-hardened", STEEL)

# ================= output: carrier, posts, rear plate, planets =================
pins = ring_at(N, A)
posts = ring_at(N, POST_R, math.pi / 3)
CAR_Z0 = 24.5
PLATE_Z = (-1.25, 3.05)                                                        # rev H: 7075 bridge, 4.3 thick
PL_FLOOR = 1.2                                                                 # pocket floor stays at Z -0.05
car = cyl(MAG_OUT["id"] - 0.1, CAR_Z0, MAG_Z[1])                               # magnet seat Ø49.9 (bond gap)
car = car.union(cyl(58.0, MAG_Z[1], 33.5))
car = car.union(cyl(CRB["in_sh"], 33.5, CRB_Z[0]))                             # inner-race shoulder Ø66 (<= 67)
car = car.union(cyl(CRB["d"], CRB_Z[0], CRB_Z[1] - 0.15))                     # journal 0.15 short: presser clamps the inner race
car = holes(car, posts, 6.05, CAR_Z0 - 0.1, CAR_Z0 + 1.5)                      # post pilots
car = holes(car, posts, 2.60, CAR_Z0 + 1.4, CAR_Z0 + 8.5)                      # M3 pre-tap
car = holes(car, pins, PIN_D, CAR_Z0 - 0.1, PLATE_Z[0] + PL_FLOOR + PIN_LEN + 0.6)
car = car.cut(cyl(5.0, CAR_Z0 - 0.1, CAR_Z0 + 4.0))                            # hardened thrust button seat
car = car.cut(cyl(30.0, PLATE_Z[0] + PL_FLOOR + PIN_LEN + 2.1, CRB_Z[1] + 0.1))     # front bore: 1.5 mm behind the pin bores
OUT_LINK = ring_at(8, 21.0, math.pi / 8)
car = holes(car, OUT_LINK, 3.41, CRB_Z[1] - 9, CRB_Z[1] + 0.1)                # M4 pre-tap, link interface
FLANGE_SCREWS = ring_at(8, 26.5, 14.5 * DEG)                                  # rev E: 8 presser screws (THK >= 8)
car = holes(car, FLANGE_SCREWS, 2.60, CRB_Z[1] - 0.15 - 8.5, CRB_Z[1] + 0.1)   # rev F: 8.5 predrill for M3x12
DOWELS_OUT = [polar(24.5, math.pi / 2), polar(24.5, -math.pi / 2)]
car = holes(car, DOWELS_OUT, 5.0, CRB_Z[1] - 5, CRB_Z[1] + 0.1)
P["carrier"] = (car, "aluminium 7075", ALU)
P["output_magnet"] = (tube(MAG_OUT["od"], MAG_OUT["id"], *MAG_Z), "custom magnet", MAGNET)
P["thrust_button"] = (cyl(5.0, CAR_Z0, CAR_Z0 + 4.0), "bought", STEEL)          # Ø5 hardened dowel, end ground flush

pl8 = tube(54.0, 14.0, *PLATE_Z)
pl8 = holes(pl8, pins, PIN_D, PLATE_Z[0] + PL_FLOOR, PLATE_Z[1] + 0.1)              # blind: the plate floor captures the pins
pl8 = holes(pl8, pins, 4.0, PLATE_Z[0] - 0.1, PLATE_Z[1])
for x, y in posts:                                                             # rev H: posts integral (3 turned spacers deleted)
    pl8 = pl8.union(cyl(10.5, PLATE_Z[1] - 0.1, CAR_Z0, x, y)).union(cyl(6.0, CAR_Z0, CAR_Z0 + 1.25, x, y))
pl8 = holes(pl8, posts, 3.4, PLATE_Z[0] - 0.1, CAR_Z0 + 1.35)
pl8 = csk(pl8, posts, PLATE_Z[0], 6.8, 3.4, +1)                                  # Ø6.8: ISO 10642 M3 head max 6.72
P["carrier_plate"] = (pl8, "aluminium 7075, hard anodised, integral posts", ALU)

OF_Z = (CRB_Z[1], CRB_Z[1] + 9.0)                                             # 9 mm 7075 presser (review r2 #7)
of = cyl(CRB["in_sh"], *OF_Z).cut(cyl(16.0, OF_Z[0] - 1, OF_Z[1] + 1))
of = of.cut(cyl(24.0, OF_Z[1] - 2.0, OF_Z[1] + 0.1))                           # Ø24 x 2 output pilot
of = holes(of, OUT_LINK, 4.5, OF_Z[0] - 1, OF_Z[1] + 1)
of = holes(of, FLANGE_SCREWS, 3.4, OF_Z[0] - 1, OF_Z[1] + 1)
of = holes(of, FLANGE_SCREWS, 6.2, OF_Z[1] - 3.2, OF_Z[1] + 1)
of = holes(of, DOWELS_OUT, 5.0, OF_Z[0] - 1, OF_Z[1] + 1)
P["output_flange"] = (of, "aluminium 7075, hard anodised", FACE)
for i, (x, y) in enumerate(DOWELS_OUT):
    P[f"dowel_out_{i}"] = (cyl(5.0, CRB_Z[1] - 4.5, OF_Z[1] + 3.5, x, y), "bought", STEEL)   # 3.5 mm into the link
for i, (x, y) in enumerate(DOWELS_FH):
    P[f"dowel_fh_{i}"] = (cyl(4.0, 31.5, CRB_Z[0] + 4.0, x, y), "bought", STEEL)

for k, (x, y) in enumerate(pins):
    ang = math.atan2(y, x)
    rot = math.degrees(ang) * (1 - ZR / ZP)
    W = P_Z[1] - P_Z[0]
    pl = gears.spur(ZP, M, W, bore=HK["D"], x=XP, bl=BL)
    pl = pl.cut(tube(20.0, 16.0, -0.1, 2.5)).cut(tube(20.0, 16.0, W - 2.5, W + 0.1))
    P[f"planet_{k}"] = (pl.rotate((0, 0, 0), (0, 0, 1), rot).translate((x, y, P_Z[0])), "steel, case-hardened", STEEL)
    P[f"pin_{k}"] = (cyl(PIN_D, PLATE_Z[0] + PL_FLOOR + 0.2, PLATE_Z[0] + PL_FLOOR + 0.2 + PIN_LEN, x, y), "bought", STEEL)   # 0.2 off the plate floor
    for j, z0 in enumerate((P_Z[0] + 0.15, P_Z[0] + 0.15 + HK["w"])):
        P[f"hk_{k}{j}"] = (tube(HK["D"], HK["d"], z0, z0 + HK["w"]).translate((x, y, 0)), "bought", (0.5, 0.5, 0.55))
    for j, (z0, z1) in enumerate(((PLATE_Z[1], PLATE_Z[1] + 0.5), (P_Z[1], CAR_Z0))):
        P[f"thrust_washer_{k}{j}"] = (tube(16.0, 8.2, z0, z1).translate((x, y, 0)), "steel, ground", STEEL)

# ================= bought bearings, encoder board =================
P["crossed_roller"] = (tube(CRB["D"], CRB["d"], *CRB_Z), "bought", STEEL)
P["b3803"] = (tube(B6803["D"], B6803["d"], *B3803_Z), "bought", STEEL)
BR_Z = (HUB_END, B3803_Z[0])
br = tube(27.25, 22.0, BR_Z[0], BR_Z[1] - 0.5).union(tube(25.8, 22.0, BR_Z[1] - 0.5, BR_Z[1]))   # rev E: Ø25.8 nose on the outer race
for a in (math.pi / 2, -math.pi / 2):
    br = br.cut(radial(10.5, 14.2, 2.0, BR_Z[0] - 0.1, BR_Z[0] + 1.0, a))
P["bearing_retainer"] = (br, "steel", STEEL)                                    # M28x0.75 ring, face slots, Loctite 243
sb = radial(31.4, 33.0, 11.4, 25.2, 31.5, A_ENC).union(radial(30.6, 31.4, 3.0, SENS_Z - 1.5, SENS_Z + 1.5, A_ENC))
P["output_encoder_board"] = (sb, "custom PCB", PCB)

# ================= wires (routing check) =================
ph = radial(44.0, 46.5, 7.5, ST_Z[1], 31.5, A_PH)
ph = ph.union(radial(44.0, 59.6, 7.5, 29.0, 31.5, A_PH))
ph = ph.union(radial(57.1, 59.6, 7.5, -8.5, 31.5, A_PH))
ph = ph.union(radial(44.0, 59.6, 7.5, -8.5, -6.0, A_PH))
ph = ph.union(radial(44.0, 46.5, 7.5, -24.0, -6.0, A_PH))
P["phase_leads"] = (ph, "bought", WIRE)
ec = radial(33.0, 59.7, 3.0, 28.6, 30.6, A_ENC)
ec = ec.union(radial(57.5, 59.7, 3.0, -8.5, 30.6, A_ENC))
ec = ec.union(radial(44.0, 59.7, 3.0, -8.5, -6.5, A_ENC))
ec = ec.union(radial(44.0, 46.0, 3.0, -17.0, -6.5, A_ENC))
P["encoder_cable"] = (ec, "bought", (0.9, 0.9, 0.9))

# ================= rear housing, moteus, cap =================
RH_PLATE = (-8.0, SHELL_Z0)
RIM_Z0 = -14.0
rh = tube(110.0, 34.0, *RH_PLATE)
rh = rh.union(tube(REAR_OD, 110.0, RIM_Z0, SHELL_Z0))                          # rim = link mount face + heat path
rh = rh.union(tube(116.0, 113.0, SHELL_Z0, SHELL_Z0 + 2.0))                    # continuous turned register in the Ø116 bore
rh = rh.union(tube(34.0, B6803["D"], HUB_END, SHELL_Z0))                       # bearing boss
rh = rh.cut(tube(27.25, 0.0, HUB_END - 0.1, B3803_Z[0]))                       # M28x0.75 pre-thread bore Ø27.25
rh = rh.union(tube(B6803["D"] + 0.1, 22.0, B3803_Z[1], SHELL_Z0))              # outer-race shoulder
BOARD_Z = -19.5                                                                # rev E2: 1.2 mm from the nut to 1.8-tall parts, MA600 gap 2.1                                                                # moteus B.Cu face (MA600 side, toward the rotor)
h = DRV["hole_sq"] / 2
drv_pts = [polar(math.hypot(h, h), math.radians(DRV["rot_deg"]) + math.atan2(sy * h, sx * h)) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
for x, y in drv_pts:
    rh = rh.union(cyl(6.0, BOARD_Z, RH_PLATE[0], x, y))
    rh = rh.union(radial(16.0, math.hypot(x, y), 6.0, -15.5, RH_PLATE[0], math.atan2(y, x)))   # rev E: web to the Ø34 island (no Ø1.9 gap)
rh = holes(rh, drv_pts, 2.60, BOARD_Z - 0.1, BOARD_Z + 8.0)                    # rev F: 8 predrill for M3x14
CAP_SCREWS = ring_at(3, 47.0, 30 * DEG)
CAP_BOSS_Z0 = -15.5                                                            # rev D: standoffs deleted
for x, y in CAP_SCREWS:
    rh = rh.union(cyl(7.0, CAP_BOSS_Z0, RH_PLATE[0], x, y))
rh = holes(rh, CAP_SCREWS, 2.60, CAP_BOSS_Z0 - 0.1, -6.0)                      # M3x25: tip -8.6, 6.9 engaged, flat-bottom predrill to -6.0
rh = holes(rh, RH_SCREWS, 3.4, RIM_Z0 - 0.1, SHELL_Z0 + 0.1)
rh = holes(rh, RH_SCREWS, 6.2, RIM_Z0 - 0.1, RIM_Z0 + 3.2)
rh = holes(rh, MOUNT, 3.41, RIM_Z0 - 0.1, SHELL_Z0 + 0.1)                      # 6 x M4 link mount, tapped through 8.5
rh = rh.cut(cyl(20.0, -9.5, SHELL_Z0 + 2.1, *PH_C))                           # phase-lead pass-through, same Ø20 cutter
rh = rh.cut(cyl(12.0, -9.5, SHELL_Z0 + 2.1, *ENC_C)).cut(radial(43.0, 52.0, 6.0, -9.5, SHELL_Z0 + 0.1, A_ENC))
P["rear_housing"] = (rh, "aluminium", BODY)

FCU_Z = BOARD_Z - DRV["t"]
VSTEP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reference", "moteus_r5", "vendor_step")


def vendor(fn):
    """mjbots STEP (B.Cu face at z=0, F.Cu up): flip so B.Cu faces the rotor at BOARD_Z, clock to the boss square."""
    v = cq.importers.importStep(os.path.join(VSTEP, fn))
    return v.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, BOARD_Z)).rotate((0, 0, 0), (0, 0, 1), DRV["rot_deg"])


P["moteus_r5"] = (vendor("moteus_r5.step"), "bought", (0.1, 0.1, 0.35))      # rev E2: vendor STEP (rotor-side parts 1.8 tall)
SPR_Z = (FCU_Z - 10.0, FCU_Z)                                                  # vendor spreader: 40 x 40 x 10 on F.Cu
P["heat_spreader"] = (vendor("heat_spreader_r5.step"), "bought", (0.75, 0.75, 0.78))
CAP_T = 1.5
CAP_OD = 108.0
CAP_IN = FCU_Z - DRV["comp_h"] - 1.0
CAP_Z0 = CAP_IN - CAP_T
cap = tube(CAP_OD, CAP_OD - 2 * CAP_T, CAP_Z0, RH_PLATE[0], 1.0, 0)
cap = cap.union(cyl(CAP_OD - 2.0, CAP_Z0, CAP_IN))
cap = cap.union(cyl(36.0, CAP_IN - 0.1, SPR_Z[0] - 0.4))                       # flat land: 0.5 pad at 0.40 gap (20 % compression), bare/masked
cap = holes(cap, CAP_SCREWS, 3.4, CAP_Z0 - 0.1, CAP_IN + 0.1)
cap = cap.cut(radial(CAP_OD / 2 - 3, CAP_OD / 2 + 1, 6.0, RH_PLATE[0] - 3.0, RH_PLATE[0] + 0.1, A_ENC))
cap = cap.cut(radial(CAP_OD / 2 - 3, CAP_OD / 2 + 1, 16.0, CAP_IN + 2.0, RH_PLATE[0] + 0.1, A_PH))   # open-edge U exit + grommet
P["rear_cap"] = (cap, "aluminium", BODY)

# ================= export, summary, clash + clearance check =================
asm = cq.Assembly(name="AQ2")
summary = {}
for n, (s, mat, col) in P.items():
    asm.add(s, name=n, color=cq.Color(*col))
    sols = s.solids().vals()
    summary[n] = dict(material=mat, volume_cm3=round(sum(v.Volume() for v in sols) / 1000, 2), solids=len(sols))
    if mat != "bought":
        cq.exporters.export(s, os.path.join(OUT, f"{n}.step"))
asm.export(os.path.join(OUT, "AQ2_asm.step"))
length = OF_Z[1] - CAP_Z0
dens = {"aluminium 7075": 2.81, "aluminium": 2.70, "steel": 7.85}
def rho(mat):
    return next((v for k, v in sorted(dens.items(), key=lambda kv: -len(kv[0])) if mat.startswith(k)), 0)
mass = sum(d["volume_cm3"] * rho(d["material"]) for d in summary.values())
BOUGHT_G = dict(motor=525, crossed_roller=300, pins=34, hk=6 * 3, b3803=14, magnets_board_wires=40, moteus=10, spreader=19, screws_dowels=55)
total = mass + sum(BOUGHT_G.values())
json.dump(dict(ratio=RATIO, od=SHELL_OD, length=length, made_parts_mass_g=round(mass), est_total_g=round(total), parts=summary),
          open(os.path.join(OUT, "summary.json"), "w"), indent=1)
print(f"ratio {RATIO:.1f}  OD {SHELL_OD}  length {length:.1f} (cap back {CAP_Z0} -> output face {OF_Z[1]})")
print(f"made-part mass {mass:.0f} g; with bought parts about {total:.0f} g")
for n, d in summary.items():
    flag = "" if d["solids"] == 1 else f"  <-- {d['solids']} solids"
    g = d["volume_cm3"] * rho(d["material"])
    print(f"{n:22s} {d['material'][:24]:24s} {d['volume_cm3']:7.2f} cm3 {g:6.0f} g{flag}")

INTENDED = [("hk", "planet"), ("hk", "pin"), ("phase_leads", "stator"), ("encoder_cable", "output_encoder_board"),
            ("output_encoder_board", "stator_hub")]
shapes = {n: (cq.Compound.makeCompound(s.solids().vals()) if len(s.solids().vals()) > 1 else s.val()) for n, (s, m, c) in P.items()}
bad = []
for (a_, sa), (b_, sb_) in itertools.combinations(shapes.items(), 2):
    ba, bb = sa.BoundingBox(), sb_.BoundingBox()
    if ba.xmax < bb.xmin or bb.xmax < ba.xmin or ba.ymax < bb.ymin or bb.ymax < ba.ymin or ba.zmax < bb.zmin or bb.zmax < ba.zmin:
        continue
    v = sa.intersect(sb_).Volume()
    if v > 0.5:
        ok = any((p in a_ and q in b_) or (p in b_ and q in a_) for p, q in INTENDED)
        bad.append((a_, b_, round(v, 1), "intended fit" if ok else "CLASH"))
print("\nclash check (common volume > 0.5 mm3):")
for r in bad:
    print("  ", *r)
print("CLASHES:", sum(1 for r in bad if r[3] == "CLASH"))

# running clearances between parts that move relative to each other (target >= 0.3 mm, wires >= 1 mm)
ROT = ["rotor_cup", "coupling_insert", "rotor_nut", "rotor_magnet", "rotor_ring", "sun"]
OUTP = ["carrier", "carrier_plate", "output_flange", "output_magnet", "thrust_button"]
STAT = ["stator", "stator_hub", "front_housing", "rear_housing", "ring_retainer", "bearing_retainer", "phase_leads",
        "encoder_cable", "output_encoder_board", "moteus_r5", "rear_cap", "ring_gear", "heat_spreader"]
pairs = [(a_, b_) for a_ in ROT for b_ in STAT + OUTP] + [(a_, b_) for a_ in OUTP for b_ in STAT]
pairs += [(f"planet_{k}", b_) for k in range(N) for b_ in ("carrier", "carrier_plate", "sun", "ring_gear", "ring_retainer", "output_encoder_board")]
skip = {("rotor_cup", "rotor_ring"), ("rotor_magnet", "rotor_cup"), ("rotor_cup", "sun"), ("coupling_insert", "sun")}
print("\nrunning clearances (mm), closest first:")
cl = []
for a_, b_ in pairs:
    if a_ not in shapes or b_ not in shapes or (a_, b_) in skip or (b_, a_) in skip:
        continue
    if a_.startswith("planet") and b_ in ("sun", "ring_gear"):
        continue                                                               # meshes: covered by the clash check
    try:
        d = shapes[a_].distance(shapes[b_])
    except Exception:
        continue
    cl.append((round(d, 2), a_, b_))
for d, a_, b_ in sorted(cl)[:28]:
    tgt = 1.0 if ("leads" in b_ or "cable" in b_) else 0.3
    print(f"  {d:6.2f}  {a_} / {b_}  {'LOW' if d < tgt else ''}")

mesh = {}
cutbox = cq.Workplane("XY").box(400, 200, 400).translate((0, 100, 0)).val()
for n, s in shapes.items():
    for tag, sh in (("full", s), ("sec", s.cut(cutbox))):
        try:
            vs, ts = sh.tessellate(0.04, 0.2)
        except Exception:
            continue
        if ts:
            mesh[f"{tag}::{n}::P"] = np.array([(v.x, v.y, v.z) for v in vs]); mesh[f"{tag}::{n}::T"] = np.array(ts)
np.savez_compressed(os.path.join(OUT, "mesh.npz"), **mesh)
json.dump({n: list(c) for n, (s, m, c) in P.items()}, open(os.path.join(OUT, "colors.json"), "w"))
