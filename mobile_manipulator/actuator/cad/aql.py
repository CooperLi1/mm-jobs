"""AQL rev C (safe mass trims, Codex aql_c2 8.5) on rev B (Codex aql_r1 fixes on rev A): lightened AQ2 (rev H) for "Damiao-like: light, cheap, powerful" (user 12-19). Codex concept review/aql_c1.md,
with the output bearing changed to a self-supported THK RA8008 crossed roller so it stays a drop-in module (no clevis bearing).
Same RO100 Lite frameless motor, moteus-r5, 12/33/78 m0.8 7.5:1 floating-sun planetary as rev H.   Run: python -I aql.py out_aql
Changes vs rev H:
- ONE stator housing (stator seat + bonded ring seat + front web + RA8008 nose + arm mount face, 6 x M4 at the FRONT).
  Front housing, ring retainer and hub->housing screws/dowels deleted.
- Rear housing = 1.3 mm drum (Ø122/119.4) + rear plate in one part; 3 x M3x45 tie screws from the rear rim to the web;
  drum registers on a notched Ø119.35 spigot on the web.
- RA8008 80x96x8 (110 g) replaces RB6013 (300 g): carrier Ø80 journal, Ø84 inner shoulder; split outer race clamped by a 3 mm cover.
- Ring Ø68, bonded + 3 x Ø2 seam keys (no M74 retainer). Planets: 7.5 mm deep side grooves (5.3 web).
- Rotor cup: 6 mm bond collar, deeper reliefs. Coupling insert with 2 drive ears (dowels deleted); sun hex AF6.9 (wire EDM).
- Output flange 7 mm: clamps the inner race, centres on a Ø69.9 spigot, 2 x Ø4 dowels, 6 x M4 link holes tapped through.
Assembly: ring bonded + keyed into the housing from the rear; stator bonded; encoder board from the front; gearbox
cartridge from the front (clock planet 1 at 0 deg); RA8008 onto the carrier journal + into the nose; flange (8 x M3),
cover (8 x M3); rotor module + rear housing/drum from the rear (3 tie screws); moteus, spreader, cap.
"""
import math, sys, os, json, itertools, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
import numpy as np
from params_aql import *
import gears

OUT = sys.argv[1] if len(sys.argv) > 1 else "out_aql"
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

# ================= stationary: one-piece stator housing (stator seat + ring seat + front web + RA8008 nose) =================
RING_INS_Z = (3.0, 25.0)
WEB_Z = (28.5, 31.0)                                                           # inner web (throat Ø64.4)
OSH_Z = (31.0, 33.5)                                                           # outer web: outer-race shoulder Ø92
CRB_Z = (33.5, 33.5 + CRB["w"])                                                # RA8008 41.5 front
MNT_Z1 = 35.5                                                                  # arm mounting face (6 x M4, front)
NOSE_OD = 106.0
sh = tube(ST_BORE - 0.15, RING_OD + 0.1, 0.0, 23.5)                            # stator seat Ø77.85 (finish to measured bore), ring bond bore Ø68.10
sh = sh.union(tube(79.0, RING_OD + 0.1, 23.5, RING_INS_Z[1]))                  # lamination stop lip
sh = sh.union(tube(79.0, 64.4, RING_INS_Z[1], WEB_Z[0]))                       # ring shoulder; throat Ø64.4 > planet sweep Ø63.2
sh = sh.union(tube(SHELL_OD, 64.4, *WEB_Z))
sh = sh.union(tube(SHELL_OD, CRB["out_sh"], *OSH_Z))
sh = sh.union(tube(SHELL_OD, NOSE_OD, OSH_Z[1], MNT_Z1))                       # mounting ring
sh = sh.union(tube(NOSE_OD, CRB["D"], CRB_Z[0], CRB_Z[1] - 0.15))              # nose 0.15 short: the cover clamps the split outer race
sh = sh.union(tube(119.385, 117.4, 26.5, WEB_Z[0]))                            # spigot: registers the rear drum, 10-20 um selected clearance
KEY_A = [30 * DEG, 150 * DEG, 270 * DEG]
KEYS = [polar(34.2, a) for a in KEY_A]                                         # Ø2 seam keys, drilled + reamed after bonding
KEY_Z = (RING_INS_Z[0], RING_INS_Z[0] + 14.0)
sh = sh.cut(cyl(71.0, -0.1, RING_INS_Z[0]))                                    # rev B: Ø71 x 3 rear entrance: drill/ream/key access
sh = holes(sh, KEYS, 2.0, KEY_Z[0] - 0.1, KEY_Z[1])
MAG_Z = (25.0, 28.5)
SENS_Z = (MAG_Z[0] + MAG_Z[1]) / 2 + SENS_OFFSET
sh = sh.cut(radial(30.0, 33.05, 16.0, RING_INS_Z[1] - 0.05, WEB_Z[1] + 0.1, A_ENC))   # encoder PCB pocket, R33.05 bonded wall
EC_IN, EC_OUT = polar(36.8, A_ENC), polar(43.7, A_ENC)
sh = sh.cut(radial(30.0, 36.8, 8.0, 28.4, WEB_Z[1] + 0.1, A_ENC)).cut(cyl(8.0, 28.4, WEB_Z[1] + 0.1, *EC_IN))   # from the front
sh = sh.cut(radial(43.7, 60.2, 8.0, WEB_Z[0] - 0.1, WEB_Z[1], A_ENC)).cut(cyl(8.0, WEB_Z[0] - 0.1, WEB_Z[1], *EC_OUT))   # from the rear, 0.8 skin
sh = sh.cut(radial(40.0, 60.2, 10.0, WEB_Z[0] - 0.1, 31.6, A_PH))             # phase-lead slot, Ø10 cutter from the rear, 0.8 skin
for a, w in [(A_PH, 12.0), (A_ENC, 9.0)] + [(math.atan2(y, x), 6.0) for x, y in ring_at(3, 57.6, 30 * DEG)]:
    sh = sh.cut(radial(56.0, 61.0, w, 26.4, WEB_Z[0] + 0.01, a))          # spigot notches: wires + tie screws
COV_SCREWS = ring_at(8, 50.5, 22.5 * DEG)
sh = holes(sh, COV_SCREWS, 2.60, CRB_Z[1] - 0.15 - 7.0, CRB_Z[1])              # M3 pre-tap, 7 deep
MOUNT = ring_at(6, 57.0, 0.0)                                                  # 6 x M4 arm mount on the front face
sh = holes(sh, MOUNT, 3.41, WEB_Z[0] - 0.1, MNT_Z1 + 0.1)
TIE = ring_at(3, 57.6, 30 * DEG)                                               # 3 x M3x45 from the rear rim, between the M4s
sh = holes(sh, TIE, 2.60, WEB_Z[0] - 0.1, MNT_Z1 + 0.1)                         # rev B: tapped through the 7 mm mounting ring
DOWELS_ST = [polar(57.0, 15 * DEG), polar(57.0, 195 * DEG)]
sh = holes(sh, DOWELS_ST, 4.0, MNT_Z1 - 3.5, MNT_Z1 + 0.1)                    # rev B: 2 x Ø4 stationary torque dowels
P["stator_housing"] = (sh, "aluminium", BODY)

ring_ins = gears.ring(ZR, M, RING_INS_Z[1] - RING_INS_Z[0], RING_OD, x=XP, bl=BL, ra=RING_TIP_R).translate((0, 0, RING_INS_Z[0]))
ring_ins = holes(ring_ins, KEYS, 2.0, KEY_Z[0] - 0.1, KEY_Z[1])
P["ring_gear"] = (ring_ins, "steel, nitrided", STEEL)
for i, (x, y) in enumerate(KEYS):
    P[f"ring_key_{i}"] = (cyl(2.0, KEY_Z[0] + 0.2, KEY_Z[1], x, y), "bought", STEEL)

cov = tube(NOSE_OD, CRB["out_sh"], CRB_Z[1], CRB_Z[1] + 4.0, 0, 0.6)          # rev B: 4 mm ground steel presser (THK 4-9.6)
cov = holes(cov, COV_SCREWS, 3.4, CRB_Z[1] - 0.1, CRB_Z[1] + 4.1)
P["bearing_cover"] = (cov, "steel, ground, black oxide", FACE)

# ================= rotor =================
CUP_OD = 111.0
CUP_Z = (-4.5, RO_Z[0])
B3803_Z = (-13.5, -6.5)
HUB_END = -16.5
cup = cyl(CUP_OD, *CUP_Z)
cup = cup.union(tube(CUP_OD, RO_OD + 0.15, CUP_Z[1], 5.0))                     # AQL: 6 mm bond collar (was the full 28)
cup = cup.union(cyl(20.0, B3803_Z[1], CUP_Z[0]))
cup = cup.union(cyl(B6803["d"], B3803_Z[0], B3803_Z[1]))
cup = cup.union(cyl(15.2, HUB_END, B3803_Z[0]))
cup = cup.union(tube(65.0, 63.0, CUP_Z[1], 2.5))                               # labyrinth rib under the ring
cup = cup.cut(cyl(60.0, -2.0, CUP_Z[1] + 0.1))
INS_Z = (-9.5, -2.0)
cup = cup.cut(cyl(14.0, INS_Z[0] - 0.2, INS_Z[1] + 0.1))                       # rev B: bore 0.2 deeper: the ears seat axially
EARS = [0.0, math.pi]
for a in EARS:
    cup = cup.cut(radial(6.5, 11.7, 4.04, -4.0, CUP_Z[1] + 0.1, a))           # drive-ear pockets, 0.2 radial end clearance
cup = cup.cut(cyl(MAG_ROTOR["d"] + 0.05, HUB_END - 0.1, HUB_END + MAG_ROTOR["h"]))
cup = cup.cut(tube(96.0, 68.0, CUP_Z[0] - 0.1, CUP_Z[0] + 1.4))                # AQL reliefs
cup = cup.cut(tube(54.0, 34.0, CUP_Z[0] - 0.1, CUP_Z[0] + 0.65))
P["rotor_cup"] = (cup, "aluminium", ALU)
HEX_AF = 6.9                                                                    # AQL: wire-EDM sun (corner Ø7.97 < shoulder Ø8)
ins = cyl(14.0, *INS_Z)
for a in EARS:
    ins = ins.union(radial(6.5, 11.5, 4.0, -4.0, INS_Z[1], a))
ins = ins.cut(cq.Workplane("XY").workplane(offset=INS_Z[0] - 0.1).polygon(6, (HEX_AF + 0.03) / math.cos(math.pi / 6)).extrude(INS_Z[1] - INS_Z[0] + 0.2))
P["coupling_insert"] = (ins, "steel 4140, 48-52 HRC, EDM hex, 2 drive ears", STEEL)
rn = tube(21.0, 15.2, HUB_END, B3803_Z[0])
for a in (0, math.pi):
    rn = rn.cut(radial(8.0, 11.0, 2.0, HUB_END - 0.1, HUB_END + 1.0, a))
rn = rn.cut(cyl(17.2, B3803_Z[0] - 0.4, B3803_Z[0] + 0.1))
P["rotor_nut"] = (rn, "steel", STEEL)
P["rotor_magnet"] = (cyl(MAG_ROTOR["d"], HUB_END, HUB_END + MAG_ROTOR["h"]), "bought", MAGNET)

SUN_G_Z = (3.5, 24.0)
sun = cq.Workplane("XY").workplane(offset=-9.4).polygon(6, HEX_AF / math.cos(math.pi / 6)).extrude(-1.95 + 9.4)
sun = sun.union(cyl(8.0, -1.95, -0.5))
sun = sun.union(cyl(7.6, -0.5, SUN_G_Z[0]))
SUN_PHASE = 180.0 / ZS if ZP % 2 == 0 else 0.0
sun = sun.union(gears.spur(ZS, M, SUN_G_Z[1] - SUN_G_Z[0], x=XS, bl=BL, ra=SUN_TIP_R).rotate((0, 0, 0), (0, 0, 1), SUN_PHASE).translate((0, 0, SUN_G_Z[0])))
sun = sun.union(cyl(3.0, SUN_G_Z[1], SUN_G_Z[1] + 0.35))
P["sun"] = (sun, "steel, case-hardened", STEEL)

# ================= output: carrier, bridge, planets, flange =================
pins = ring_at(N, A)
posts = ring_at(N, POST_R, math.pi / 3)
CAR_Z0 = 24.5
PLATE_Z = (-1.25, 3.05)
PL_FLOOR = 1.2
car = cyl(MAG_OUT["id"] - 0.1, CAR_Z0, MAG_Z[1])
car = car.union(cyl(58.0, MAG_Z[1], CRB_Z[0]))
car = car.union(tube(CRB["in_sh"], 72.0, OSH_Z[0] + 1.0, CRB_Z[0]))           # inner-race shoulder Ø84 (ID 72: clear of the encoder board)
car = car.union(tube(CRB["d"], 70.0, CRB_Z[0], CRB_Z[1] - 0.15))              # journal Ø80, 0.15 short: the flange clamps the inner race
car = car.union(tube(70.0, 30.0, CRB_Z[0], 37.35))                             # front disc (rear side: open from the front)
car = holes(car, posts, 6.05, CAR_Z0 - 0.1, CAR_Z0 + 1.5)
car = holes(car, posts, 2.60, CAR_Z0 + 1.4, CAR_Z0 + 8.5)
car = holes(car, pins, PIN_D, CAR_Z0 - 0.1, PLATE_Z[0] + PL_FLOOR + PIN_LEN + 0.6)
car = car.cut(cyl(5.0, CAR_Z0 - 0.1, CAR_Z0 + 4.0))
car = car.cut(tube(24.0, 10.0, CAR_Z0 - 0.1, CAR_Z0 + 5.5))                     # rev C: centre recess r5-12 around the thrust button
car = car.cut(tube(56.0, 32.0, 37.35 - 1.5, 37.35 + 0.1))                       # rev C: turned groove in the front disc, 1.5 deep
car = car.cut(cyl(30.0, PLATE_Z[0] + PL_FLOOR + PIN_LEN + 2.1, CRB_Z[1] + 0.1))
FLANGE_SCREWS = ring_at(8, 37.5, 22.5 * DEG)
car = holes(car, FLANGE_SCREWS, 2.60, CRB_Z[1] - 0.15 - 7.0, CRB_Z[1])
DOWELS_OUT = [polar(31.5, 0.0), polar(31.5, math.pi)]
car = holes(car, DOWELS_OUT, 4.0, 33.85, 37.45)
P["carrier"] = (car, "aluminium 7075", ALU)
P["output_magnet"] = (tube(MAG_OUT["od"], MAG_OUT["id"], *MAG_Z), "custom magnet", MAGNET)
P["thrust_button"] = (cyl(5.0, CAR_Z0, CAR_Z0 + 4.0), "bought", STEEL)

pl8 = tube(54.0, 14.0, *PLATE_Z)
pl8 = holes(pl8, pins, PIN_D, PLATE_Z[0] + PL_FLOOR, PLATE_Z[1] + 0.1)
pl8 = holes(pl8, pins, 4.0, PLATE_Z[0] - 0.1, PLATE_Z[1])
for x, y in posts:
    pl8 = pl8.union(cyl(POST_D, PLATE_Z[1] - 0.1, CAR_Z0, x, y)).union(cyl(6.0, CAR_Z0, CAR_Z0 + 1.25, x, y))
pl8 = holes(pl8, posts, 3.4, PLATE_Z[0] - 0.1, CAR_Z0 + 1.35)
pl8 = csk(pl8, posts, PLATE_Z[0], 6.8, 3.4, +1)
P["carrier_plate"] = (pl8, "aluminium 7075, hard anodised, integral posts", ALU)

OF_Z = (CRB_Z[1], CRB_Z[1] + 7.0)                                              # 7 mm 7075 flange: clamps the inner race, carries the link
of = tube(CRB["in_sh"], 42.0, *OF_Z)                                          # Ø42 bore doubles as the link pilot
of = of.union(tube(69.9, 56.0, 37.7, OF_Z[0]))                                 # rev B: Ø56 ID (1.5 dowel ligaments), 3.8 long                                 # spigot: centres in the Ø70 journal bore, carries the dowels
OUT_LINK = ring_at(6, 25.5, 30 * DEG)                                          # rev B: 2.5 ligament to the Ø42 bore
of = holes(of, OUT_LINK, 3.41, OF_Z[0] - 0.1, OF_Z[1] + 0.1)                   # 6 x M4 link, tapped through 7
of = holes(of, FLANGE_SCREWS, 3.4, 37.4, OF_Z[1] + 0.1)
of = holes(of, FLANGE_SCREWS, 6.2, OF_Z[1] - 3.2, OF_Z[1] + 0.1)
of = holes(of, DOWELS_OUT, 4.0, 37.6, OF_Z[1] + 0.1)
P["output_flange"] = (of, "aluminium 7075, hard anodised", FACE)
for i, (x, y) in enumerate(DOWELS_OUT):
    P[f"dowel_out_{i}"] = (cyl(4.0, 33.95, OF_Z[1] + 3.5, x, y), "bought", STEEL)

for k, (x, y) in enumerate(pins):
    ang = math.atan2(y, x)
    rot = math.degrees(ang) * (1 - ZR / ZP)
    W = P_Z[1] - P_Z[0]
    pl = gears.spur(ZP, M, W, bore=HK["D"], x=XP, bl=BL)
    pl = pl.cut(tube(20.0, 16.0, -0.1, 7.5)).cut(tube(20.0, 16.0, W - 7.5, W + 0.1))   # AQL: 7.5 deep grooves, 5.3 web
    P[f"planet_{k}"] = (pl.rotate((0, 0, 0), (0, 0, 1), rot).translate((x, y, P_Z[0])), "steel, case-hardened", STEEL)
    P[f"pin_{k}"] = (cyl(PIN_D, PLATE_Z[0] + PL_FLOOR + 0.2, PLATE_Z[0] + PL_FLOOR + 0.2 + PIN_LEN, x, y), "bought", STEEL)
    for j, z0 in enumerate((P_Z[0] + 0.15, P_Z[0] + 0.15 + HK["w"])):
        P[f"hk_{k}{j}"] = (tube(HK["D"], HK["d"], z0, z0 + HK["w"]).translate((x, y, 0)), "bought", (0.5, 0.5, 0.55))
    for j, (z0, z1) in enumerate(((PLATE_Z[1], PLATE_Z[1] + 0.5), (P_Z[1], CAR_Z0))):
        P[f"thrust_washer_{k}{j}"] = (tube(16.0, 8.2, z0, z1).translate((x, y, 0)), "steel, ground", STEEL)

# ================= bought bearings, encoder board =================
P["crossed_roller"] = (tube(CRB["D"], CRB["d"], *CRB_Z), "bought", STEEL)
P["b3803"] = (tube(B6803["D"], B6803["d"], *B3803_Z), "bought", STEEL)
BR_Z = (HUB_END, B3803_Z[0])
br = tube(27.25, 22.0, BR_Z[0], BR_Z[1] - 0.5).union(tube(25.8, 22.0, BR_Z[1] - 0.5, BR_Z[1]))
for a in (math.pi / 2, -math.pi / 2):
    br = br.cut(radial(10.5, 14.2, 2.0, BR_Z[0] - 0.1, BR_Z[0] + 1.0, a))
P["bearing_retainer"] = (br, "steel", STEEL)
sb = radial(31.4, 33.0, 11.4, 25.2, 31.5, A_ENC).union(radial(30.6, 31.4, 3.0, SENS_Z - 1.5, SENS_Z + 1.5, A_ENC))
P["output_encoder_board"] = (sb, "custom PCB", PCB)

# ================= wires (routing check) =================
ph = radial(44.0, 46.5, 7.5, ST_Z[1], 31.5, A_PH)
ph = ph.union(radial(44.0, 59.2, 7.5, 29.0, 31.5, A_PH))
ph = ph.union(radial(56.7, 59.2, 7.5, -8.5, 31.5, A_PH))
ph = ph.union(radial(44.0, 59.2, 7.5, -8.5, -6.0, A_PH))
ph = ph.union(radial(44.0, 46.5, 7.5, -24.0, -6.0, A_PH))
P["phase_leads"] = (ph, "bought", WIRE)
ec = radial(33.0, 59.2, 3.0, 28.6, 30.6, A_ENC)
ec = ec.union(radial(57.2, 59.2, 3.0, -8.5, 30.6, A_ENC))
ec = ec.union(radial(44.0, 59.2, 3.0, -8.5, -6.5, A_ENC))
ec = ec.union(radial(44.0, 46.0, 3.0, -17.0, -6.5, A_ENC))
P["encoder_cable"] = (ec, "bought", (0.9, 0.9, 0.9))

# ================= rear housing = thin drum + rear plate (one part), moteus, cap =================
SHELL_Z0 = -5.5
RH_PLATE = (-8.0, SHELL_Z0)
RIM_Z0 = -10.5
rh = tube(108.0, 34.0, *RH_PLATE)
rh = rh.union(tube(REAR_OD, 108.0, RH_PLATE[0], SHELL_Z0))                      # rev C: rim only as thick as the plate
for x, y in TIE:
    rh = rh.union(cyl(9.0, RIM_Z0, RH_PLATE[0], x, y).cut(tube(130.0, REAR_OD, RIM_Z0 - 1, RH_PLATE[0] + 1)))   # rev C: local tie-screw head bosses, trimmed to Ø122
rh = rh.union(tube(SHELL_OD, SHELL_ID, SHELL_Z0, WEB_Z[0], 0, 0.5))            # AQL: 1.3 mm drum, onto the front spigot
rh = rh.union(tube(34.0, B6803["D"], HUB_END, SHELL_Z0))
rh = rh.cut(tube(27.25, 0.0, HUB_END - 0.1, B3803_Z[0]))
rh = rh.union(tube(B6803["D"] + 0.1, 22.0, B3803_Z[1], SHELL_Z0))
BOARD_Z = -19.5
h = DRV["hole_sq"] / 2
drv_pts = [polar(math.hypot(h, h), math.radians(DRV["rot_deg"]) + math.atan2(sy * h, sx * h)) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
for x, y in drv_pts:
    rh = rh.union(cyl(6.0, BOARD_Z, RH_PLATE[0], x, y))
    rh = rh.union(radial(16.0, math.hypot(x, y), 6.0, -15.5, RH_PLATE[0], math.atan2(y, x)))
rh = holes(rh, drv_pts, 2.60, BOARD_Z - 0.1, BOARD_Z + 8.0)
CAP_SCREWS = ring_at(3, 47.0, 30 * DEG)
CAP_BOSS_Z0 = -15.5
for x, y in CAP_SCREWS:
    rh = rh.union(cyl(7.0, CAP_BOSS_Z0, RH_PLATE[0], x, y))
rh = holes(rh, CAP_SCREWS, 2.60, CAP_BOSS_Z0 - 0.1, -6.0)
rh = holes(rh, TIE, 3.4, RIM_Z0 - 0.1, SHELL_Z0 + 0.1)
rh = rh.cut(radial(40.0, SHELL_ID / 2, 10.0, -9.5, SHELL_Z0 + 0.1, A_PH))      # phase-lead pass-through
rh = rh.cut(radial(43.0, SHELL_ID / 2, 6.0, -9.5, SHELL_Z0 + 0.1, A_ENC))      # encoder-cable pass-through
P["rear_housing"] = (rh, "aluminium", BODY)
for i, (x, y) in enumerate(TIE):
    P[f"tie_screw_{i}"] = (cyl(3.0, RIM_Z0, WEB_Z[0] + 6.0, x, y), "bought", STEEL)   # M3x45 (drawn Ø3: pre-tap bore is the fit)

FCU_Z = BOARD_Z - DRV["t"]
VSTEP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reference", "moteus_r5", "vendor_step")


def vendor(fn):
    v = cq.importers.importStep(os.path.join(VSTEP, fn))
    return v.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, BOARD_Z)).rotate((0, 0, 0), (0, 0, 1), DRV["rot_deg"])


P["moteus_r5"] = (vendor("moteus_r5.step"), "bought", (0.1, 0.1, 0.35))
SPR_Z = (FCU_Z - 10.0, FCU_Z)
P["heat_spreader"] = (vendor("heat_spreader_r5.step"), "bought", (0.75, 0.75, 0.78))
CAP_T = 1.0
CAP_OD = 106.0
CAP_IN = FCU_Z - DRV["comp_h"] - 1.0
CAP_Z0 = CAP_IN - 1.0                                                          # rev C: 1.0 base (towers are the compression stops)
cap = tube(CAP_OD, CAP_OD - 2 * CAP_T, CAP_Z0, RH_PLATE[0], 0.5, 0)
cap = cap.union(cyl(CAP_OD - 1.0, CAP_Z0, CAP_IN))
cap = cap.union(cyl(36.0, CAP_IN - 0.1, SPR_Z[0] - 0.4))
for x, y in CAP_SCREWS:
    cap = cap.union(cyl(7.0, CAP_Z0, CAP_BOSS_Z0 - 0.2, x, y)).union(radial(47.0, CAP_OD / 2 - 0.5, 4.0, CAP_Z0, CAP_BOSS_Z0 - 0.2, math.atan2(y, x)))   # rev B: tower webbed to the wall
cap = holes(cap, CAP_SCREWS, 3.4, CAP_Z0 - 0.1, CAP_BOSS_Z0)
cap = cap.cut(radial(CAP_OD / 2 - 3, CAP_OD / 2 + 1, 6.0, RH_PLATE[0] - 3.0, RH_PLATE[0] + 0.1, A_ENC))
cap = cap.cut(radial(CAP_OD / 2 - 3, CAP_OD / 2 + 1, 16.0, CAP_IN + 2.0, RH_PLATE[0] + 0.1, A_PH))
P["rear_cap"] = (cap, "aluminium", BODY)

# ================= export, summary, clash + clearance check =================
asm = cq.Assembly(name="AQL")
summary = {}
for n, (s, mat, col) in P.items():
    asm.add(s, name=n, color=cq.Color(*col))
    sols = s.solids().vals()
    summary[n] = dict(material=mat, volume_cm3=round(sum(v.Volume() for v in sols) / 1000, 2), solids=len(sols))
    if mat != "bought" and not n.startswith("tie_screw"):
        cq.exporters.export(s, os.path.join(OUT, f"{n}.step"))
asm.export(os.path.join(OUT, "AQL_asm.step"))
length = OF_Z[1] - CAP_Z0
dens = {"aluminium 7075": 2.81, "aluminium": 2.70, "steel": 7.85}
def rho(mat):
    return next((v for k, v in sorted(dens.items(), key=lambda kv: -len(kv[0])) if mat.startswith(k)), 0)
mass = sum(d["volume_cm3"] * rho(d["material"]) for d in summary.values())
BOUGHT_G = dict(motor=525, crossed_roller=110, pins=36, hk=6 * 3, b3803=14, magnets_board_wires=40, moteus=10, spreader=19, screws_dowels=40, adhesive_grease=12)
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
            ("output_encoder_board", "stator_housing"), ("tie_screw", "stator_housing"), ("tie_screw", "rear_housing")]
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
STAT = ["stator", "stator_housing", "bearing_cover", "rear_housing", "tie_screw_0", "tie_screw_1", "tie_screw_2", "bearing_retainer", "phase_leads",
        "encoder_cable", "output_encoder_board", "moteus_r5", "rear_cap", "ring_gear", "heat_spreader"]
pairs = [(a_, b_) for a_ in ROT for b_ in STAT + OUTP] + [(a_, b_) for a_ in OUTP for b_ in STAT]
pairs += [(f"planet_{k}", b_) for k in range(N) for b_ in ("carrier", "carrier_plate", "sun", "ring_gear", "output_encoder_board")]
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
