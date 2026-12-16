"""crown_int r4 (2026-12-11): ONE printed crown carrier, option b (main ruling 2026-12-11).
  carrier = SB-Y (r3a, unchanged in place) + C2b mic tray + C2a speaker cup, one PETG print. It enters from BEHIND the way SB-Y did:
  lowered 55 behind its place and 3 high, slid +x 55 (end block under the C4 -Y tab, cup outside the -Y leg, bridge behind the leg rear edge),
  then lowered the last 3 (CARRIER_PATH).
  SB+Y stays its own part (r3) except: its 2 lug bosses rise 1342 -> 1346 (BOSS_PY_TOP) so the tray +Y lugs, now 3 thick (1346..1349), get a
  6.0 thread length for an M3x12.
  Cup -> carrier: a bridge behind the C4 -Y leg rear edge (x -21) joins the cup back wall to the SB-Y rib (BRIDGE). The front-edge C4 notch
  approved by main is NOT used (no C4 change). The 3 cup screws are deleted: the 3 outer bosses stay as bearing pads 0.5 off the leg's outer
  face (the crown's speaker gasket pushes the cup onto them); their pilots are filled.
  Tray -> carrier: the -Y lugs are merged into the SB-Y deck bosses (pilot through, no clearance hole); the +Y lugs sit on SB+Y.
  Amp: base columns extended to the cap rails (AXR), cap columns deleted, cap screws M3x25 -> M3x12; top pad screw M3x16 -> M3x12.
  Lug screws M3x16 -> M3x12. One M3 screw type inside the crown (M3x12) plus the 3 nylon M3x8 at the antenna cover.
Imports ci_r3 (and through it r2 / r1 / col / cav_r5n) READ-ONLY; r3 parameter edits made by ci_r3 at import are inherited unchanged.
Writes nothing outside crown_int/."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from ci_r3 import *          # noqa: F401,F403  (r3a parts / numbers)
import ci_r3 as R3
import ci_r1 as R1
import ci_r2 as R2
import cadquery as cq

TAGR = 'r4'
M3x12 = 12.0
# ------------------------------------------------------------------ fit paths (translation of the part from its final place, robot frame)
CARRIER_PATH = [(-55.0, 0.0, 150.0), (-55.0, 0.0, 3.0), (0.0, 0.0, 3.0), (0.0, 0.0, 0.0)]   # down behind, +x 55 at +3, last 3 down
SBPY_PATH = [(60.0, 0.0, 150.0), (60.0, 0.0, 0.0), (0.0, 0.0, 0.0)]                         # r3 SB+Y path, unchanged (CROWN_INVENTORY step 6)
AMP_PATH = [(0.0, 0.0, 120.0), (0.0, 0.0, 0.0)]                                             # amp unit straight down onto the cup pad
BOARD_PATH = [(0.0, 0.0, 80.0), (0.0, 0.0, 0.0)]                                            # XVF board + spider straight down onto the tray
FIT_ORDER = ['rails', 'camera unit', 'SB+Y', 'carrier', 'amp unit', 'board + spider', 'harness / ISO1', 'crown']

# ------------------------------------------------------------------ carrier parameters
CUP_GAP = 0.5                                         # cup bearing pads 0.5 off the C4 -Y outer face (y -111.1): slide clearance
PAD_Y = -(YO + CUP_GAP)                               # -111.6
BRIDGE = dict(x=(-34.0, -21.75), y=(A.CUP['back_y'] - 0.5, -(YI - 0.5) + 0.25), z=(A.CUP['z'][0] + 2.75, DECK_Z[1]))
#   x -34 .. -21.75: 0.75 behind the leg rear edge (x -21); 4.5 clear of the cup's 2-wire exit (x -40, d3)
#   y -113.6 .. -104.0: 0.5 into the cup back wall, 0.25 into the SB-Y rib (rib outer face -104.25)
#   z 1282.0 .. 1342.0: cup floor to deck top
BOSS_PY_TOP = 1346.0                                  # SB+Y lug bosses raised 1342 -> 1346 (d10)
LUG_PY_Z0 = BOSS_PY_TOP                               # tray +Y lugs (and their arms / legs) start at 1346 (3 thick under the spider foot)
LUG_PILOT = (1333.5, R1.LUG_Z1 + 1.0)                 # merged -Y lug + deck boss: d2.8 pilot 1333.5 .. 1350

def _yr(a, b): return tuple(sorted((a, b)))
def tray_r4():
    """C2b tray (prop.tray, unchanged numbers) with: -Y lug holes filled (merged, pilot cut on the carrier), +Y lugs / arms / legs cut below 1346."""
    t = A.tray()
    for (x, y), a in zip(A.lug_pts(), A.TRAY['lug_ang']):
        if y < 0:
            t = t.union(cyl_z(x, y, A.SCR['clear'] / 2 + 0.05, A.TRAY['lug_z'][0], A.TRAY['lug_z'][1]))
        else:
            t = t.cut(cyl_z(0.0, 0.0, 75.0, A.TRAY['lug_z'][0] - 1.0, LUG_PY_Z0).intersect(A.wedge(a - 12.0, a + 12.0, A.TRAY['lug_z'][0] - 2.0, LUG_PY_Z0 + 0.01)))
    return t
def cup_r4():
    """r2_5 cup; outer bosses trimmed to y -111.6 (bearing pads, no screws), their pilots filled."""
    c = R2.cup_new()
    for x, z in R1.CUPB['pts']: c = c.union(cyl_y(x, z, M3['pilot'] / 2 + 0.05, R1.CUPB['pilot_end'] - 0.5, -YO + 0.5))
    return c.cut(box((-80.0, 80.0), (PAD_Y, -100.0), (1250.0, 1360.0)))
def bridge(): return box(BRIDGE['x'], BRIDGE['y'], BRIDGE['z'])
def carrier():
    s = R3.sb_mY().union(tray_r4()).union(cup_r4()).union(bridge())
    for x, y in R1.lug_pts(-1): s = s.cut(cyl_z(x, y, M3['pilot'] / 2, *LUG_PILOT))
    return s
def sb_pY_r4():
    s = R3.sb_pY()
    for x, y in R1.lug_pts(+1): s = s.union(cyl_z(x, y, 5.0, DECK_Z[1] - 0.01, BOSS_PY_TOP)).cut(cyl_z(x, y, M3['pilot'] / 2, 1333.5, BOSS_PY_TOP + 1.0))
    return s

# ------------------------------------------------------------------ amp r4 (C5 r5n numbers; only the column / screw changes)
SCR12 = dict(d=3.0, L=12.0, head_d=5.7, head_h=1.65, pilot=2.8, clear=3.4)          # M3x12 ISO 7380-1
def amp_base_r4():
    a = C5.AMP; AX0, AXP, AXB, AXT, AXR = C5.AX0, C5.AXP, C5.AXB, C5.AXT, C5.AXR
    o = box((AX0, AXP), C5.BASE_Y, C5.BASE_Z)
    for y, z in C5.amp_corners():
        sy = 1 if y == C5.AY0 else -1; sz = 1 if z == C5.AZ0 else -1
        o = o.union(box((AXP - 0.01, AXT), tuple(sorted((y - sy * 1.8, y + sy * 6.0))), tuple(sorted((z - sz * 1.8, z + sz * 6.0)))))
    o = o.cut(box((AXB, AXT + 1), (C5.AY0 - 0.2, C5.AY1 + 0.2), (C5.AZ0 - 0.2, C5.AZ1 + 0.2)))
    for y, z in C5.COLS: o = o.union(cyl_x(y, z, a['col_d'] / 2, AXP - 0.01, AXR)).cut(cyl_x(y, z, SCR12['pilot'] / 2, AX0 - 1, AXR + 1))   # r4: to the cap rails
    (yb, zb), (yt, zt) = C5.PAD_SCR
    o = o.union(cyl_x(yt, zt, 4.5, AXP - 0.01, AXB)).cut(cyl_x(yb, zb, SCR12['head_d'] / 2 + 0.5, C5.PAD_SEAT_B, AXB + 1))
    for y, z in C5.PAD_SCR: o = o.cut(cyl_x(y, z, A.SCR['clear'] / 2, AX0 - 1, AXB + 1))
    return o.intersect(box((AX0 - 1, AXR + 0.01), C5.BASE_Y, C5.BASE_Z)).cut(box((AX0 - 1, AXT + 1), (C5.BASE_Y[0] - 1, C5.AY0 + 2.0), (C5.AZ1 + 2.3, C5.BASE_Z[1] + 1)))
def amp_cap_r4():
    a = C5.AMP; p = a['post'] / 2; h = a['hole_in']; AXT, AXR, AXH, AXS = C5.AXT, C5.AXR, C5.AXH, C5.AXS; AY0, AY1, AZ0, AZ1, AZM = C5.AY0, C5.AY1, C5.AZ0, C5.AZ1, C5.AZM
    r1 = box((AXR, AXH), (AY0 - 7.0, AY0 + 1.5), (AZ0, AZ1)); r2 = box((AXR, AXH), (AY1 - 2.04, AY1 + 7.0), (AZ0, AZ1))
    o = r1.union(r2); bt, bw, bz = a['bar']
    for zc in (AZM - bz, AZM + bz): o = o.union(box((AXH - bt, AXH), (AY0, AY1), (zc - bw / 2, zc + bw / 2)))
    for y in (AY0 + h, AY1 - h):                                                       # r4: no cap columns; the 4 board-pad posts stay
        for z in (AZ0 + h, AZ1 - h): o = o.union(box((AXT, AXR + 0.01), (y - p, y + p), (z - p, z + p)))
    for y, z in C5.COLS: o = o.cut(cyl_x(y, z, SCR12['clear'] / 2, AXR - 1, AXH + 1)).cut(cyl_x(y, z, a['cbore'][0] / 2, AXS, AXH + 1))
    return o
def _screw_x(p, S): return C5._screw_x(p, S)

# ------------------------------------------------------------------ spider r4 (main 2026-12-12): driver relief so a standard d6-shank hex driver reaches the lug screws
DRV_RELIEF_R = 3.5                                     # d7 relief round each lug axis above the foot top (d6 shank + 0.5)
def spider_r4():
    s = R1.spider(); z_ft = R1.LUG_Z1 + R1.SPIDER['foot_t']
    for x, y in A.lug_pts(): s = s.cut(cyl_z(x, y, DRV_RELIEF_R, z_ft + 0.01, 1370.0))
    return s
# W44 board leg (electrical 12-12): the tube starts 0.5 INSIDE the USB-C plug's moulded boot (rear face x -81), so the plug / tube overlap is by design
USB_TUBE_IN = 0.5
def usb_route():
    r = C5.USBA['cable_d'] / 2; zp = (A.USB['z'][0] + A.USB['z'][1]) / 2; xp = A.USB['x'][0]; hy0 = JOINTS3['usb_hank'][1][0]
    a = [(xp + USB_TUBE_IN, 0.0, zp), (-86.0, -2.0, zp), (-86.0, -8.0, zp), (-83.0, -12.0, zp), (-83.0, -21.5, zp), (-79.5, -31.0, 1352.5),
         (-79.5, -70.0, 1347.5), (-79.5, hy0 + 4.0, 1346.0), (JOINTS3['usb_hank'][0][1] + r + 0.05, hy0 + 4.0, 1346.0)]   # r3a points, first point moved
    return R3._tube(a, r)
# W62 spare loop (electrical 12-12: W62 0.25 m, ~100 mm spare in one tied loop beside the cup): envelope against the cup's -x end face
W62_LOOP = dict(x=(-58.5, -50.5), y=(-146.0, -115.0), z=(1288.0, 1324.0))      # flat loop d ~32 x 8 thick [E: 2-core lead, OD ~3]
def w62_loop(): return box(W62_LOOP['x'], W62_LOOP['y'], W62_LOOP['z'])
def spider_wall_left():
    """thinnest wall left at the relief: wall r 58.5..60, lug at r 63."""
    return round(A.TRAY['lug_r'] - DRV_RELIEF_R - R1.SPIDER['wall_r'][0], 2)

# ------------------------------------------------------------------ screws (r4)
def screws():
    S = R3.screws()
    del S['cup']                                                                       # cup screws deleted (bearing pads)
    for g in ('sb_m', 'sb_p', 'lr'): S[g] = [(p, d, M3x12) for p, d, _ in S[g]]
    S['lug'] = [((x, y, R1.LUG_Z1 + R1.SPIDER['foot_t']), (0, 0, -1), M3x12) for x, y in A.lug_pts()]
    S['amp_pad'] = [((C5.PAD_SEAT_B, C5.PAD_SCR[0][0], C5.PAD_SCR[0][1]), (-1, 0, 0), M3x12), ((C5.AXB, C5.PAD_SCR[1][0], C5.PAD_SCR[1][1]), (-1, 0, 0), M3x12)]
    S['amp_cap'] = [((C5.AXS, y, z), (-1, 0, 0), M3x12) for y, z in C5.COLS]
    if globals().get('R4C'):
        del S['sb_m']                                                                  # r4c: end-block screws deleted (end block 0.5 off the leg)
        S['cup'] = [((x, -YI, z), (0, -1, 0), M3x12) for x, z in CUP_SCREW_PTS]        # r4c: 2 cup screws from inside C4 -Y
        if globals().get('R4E'): S['cup'] = [((x, TUN['seat'] - WASHER['t'], z), (0, 1, 0), M3x12) for x, z in TUN_PTS]   # r4e: from outside, through the amp-pad tunnels, into C4 M3 taps
        S['ls1'] = [((x, A.Y_GF - WASHER['t'], z), (0, 1, 0), M3x12) for x, z in LS1_PTS]   # r4c: LS1 frame -> cup, on DIN 125 washers
    return S
# thread lengths (tip inside the threaded printed part), for the record
def engagements():
    e = {}
    e['lug -Y (merged lug + deck boss)'] = round(R1.LUG_Z1 - (R1.LUG_Z1 + R1.SPIDER['foot_t'] - M3x12), 2)            # 1349 -> 1340
    e['lug +Y (SB+Y boss 1346 -> tip)'] = round(BOSS_PY_TOP - (R1.LUG_Z1 + R1.SPIDER['foot_t'] - M3x12), 2)          # 1346 -> 1340
    e['amp cap -> base column'] = round(C5.AXR - (C5.AXS - M3x12), 2)
    e['amp pad bottom'] = round(C5.AX0 - (C5.PAD_SEAT_B - M3x12), 2)
    e['amp pad top'] = round(C5.AX0 - (C5.AXB - M3x12), 2)
    if globals().get('R4C'):
        e['cup screw (boss from y -111.1)'] = round((-YO) - (-YI - M3x12), 2)
    if globals().get('R4E'):
        e.pop('cup screw (boss from y -111.1)', None); e['cup screw in the C4 M3 tap (r4e)'] = round(min(YO - YI, (TUN['seat'] - WASHER['t'] + M3x12) - (-YO)), 2)
        e['LS1 screw (ledge + boss from y -144)'] = round((A.Y_GF - WASHER['t'] + M3x12) - A.Y_FB, 2)
    return e

def parts():
    N = C5.new_parts()
    keep = ('board', 'driver', 'usb_plug', 'amp_board', 'amp_env', 'aux_plug', 'iso_env')
    P = {k: N[k] for k in keep}
    P['carrier'] = carrier_r4e() if globals().get('R4E') else carrier_r4c() if globals().get('R4C') else carrier(); P['spk_gasket'] = spk_gasket_r4c() if globals().get('R4C') else R2.spk_gasket()
    if globals().get('R4C'): P['washers'] = washers() + (cup_washers() if globals().get('R4E') else [])
    P['amp_base'] = amp_base_r4(); P['amp_cap'] = amp_cap_r4()
    P['sb_pY'] = sb_pY_r4(); P['spider'] = spider_r4(); P['gaskets'] = R1.gaskets()
    P['lr_pY'] = R2.rail(+1); P['lr_mY'] = R2.rail(-1); P['strip_pY'] = R2.strip(+1); P['strip_mY'] = R2.strip(-1)
    aep, _ = ae_parts(); P.update(aep)
    P.update(s2_parts())
    for k, (x, y, z) in JOINTS3.items(): P[k] = box(x, y, z)
    P['spl_led'] = spl_led(); P.update(led_leads()[0])
    P['c2s_a'] = c2s_half(-1); P['c2s_b'] = c2s_half(+1); P['c8k_pY'] = c8k(+1); P['c8k_mY'] = c8k(-1)
    S = screws()
    P['screws_amp'] = [_screw_x(p, SCR12) for g in ('amp_pad', 'amp_cap') for p, d, L in S[g]]
    P['screws_new'] = [R1.screw(p, d, L) for g, lst in S.items() if g not in ('crown', 'c8k_pnl', 'ae_nylon', 'amp_pad', 'amp_cap') for p, d, L in lst] + [R1.screw(p, d, L, R1.M5) for p, d, L in S['crown']]
    P['screws_nylon'] = [R1.screw(p, d, L, NYLON) for p, d, L in S['ae_nylon']]
    P['c8k_heads'] = [R1.screw(p, d, L) for p, d, L in S['c8k_pnl']]
    return P, S

PRINTS = ('carrier', 'sb_pY', 'spider', 'amp_base', 'amp_cap', 'lr_pY', 'lr_mY', 'ae_cover', 'c2s_a', 'c2s_b', 'c8k_pY', 'c8k_mY')
PRINT_DOWN = dict(carrier=None, sb_pY=(0, 0, 1), spider=(0, 0, 1), amp_base=(-1, 0, 0), amp_cap=(1, 0, 0), lr_pY=(0, 0, 1), lr_mY=(0, 0, 1), ae_cover=(0, 0, -1),
                  c2s_a=(0, 0, -1), c2s_b=(0, 0, -1), c8k_pY=(0, 1, 0), c8k_mY=(0, -1, 0))      # carrier: picked by the check (least support of 6)
BEDS = dict(H2S=(340.0, 320.0, 340.0), P1P=(256.0, 256.0, 256.0))      # user 12-11: no A2L; H2S + P1P (open frame)

# r3 parts that the carrier replaces (for the carry-over diff in ci4_chk)
def r3_union(): return R3.sb_mY().union(A.tray()).union(R2.cup_new())
# zones where r4 may differ from the r3 union (name, (x0, x1), (y0, y1), (z0, z1))
DIFF_ZONES = [('bridge', BRIDGE['x'], BRIDGE['y'], BRIDGE['z']),
              ('-Y lug holes filled / pilots', (-46.0, 32.0), (-63.0, -43.0), (1333.0, 1350.0)),
              ('+Y lugs / arms / legs cut below 1346', (-60.0, 45.0), (35.0, 70.0), (1341.0, 1346.1)),
              ('cup bearing pads trimmed 0.5, pilots filled', (18.0, 52.0), (-123.0, -111.0), (1278.0, 1337.0))]

# ================================================================== r4c (2026-12-12, Astra review via main)
# (1) LS1 screwed to the cup: FRS 7 frame holes are 4.5 x 5.8 slots on a d75.5 circle at 45 deg (visaton_FRS7_2011_2012.pdf p1);
#     an ISO 7380 M3 head (d5.7) can pull through a 5.8 slot, so each M3x12 gets a DIN 125-A M3 washer (d7 x 0.5).
#     2 opposed corners; pilots in 2 printed bosses behind the cup ledge; the EPDM ring gets 2 d8 holes round the washers.
# (2) cup held by 2 M3x12 from inside C4 -Y into the 2 bottom cup bosses (old C4 holes (24 / 46, 1284)); the bosses bear on the leg
#     (back to the r3 face y -111.1, all 3). The y play moves to the inside: end block face 0.5 off the leg (y -104.25) and its 2 screws are
#     DELETED (one side clamps; a 0.5 pull across the cup's box section would need ~1.1 kN [E]). Top pad (40, 1331) stays a pad, no screw.
R4C = True
LS1_HOLE_R = 75.5 / 2
LS1_PTS = [(A.SPK['x'] + s_ * LS1_HOLE_R / math.sqrt(2), A.SPK['z'] + s_ * LS1_HOLE_R / math.sqrt(2)) for s_ in (-1, 1)]   # bottom-left / top-right
WASHER = dict(d=7.0, t=0.5)                                                       # DIN 125-A M3
LS1_BOSS = dict(d=8.0, y=(A.Y_FB + A.CUP['ledge'] - 0.01, A.Y_FB + A.CUP['ledge'] + 8.0))   # -141.5 .. -133.5, inside the sealed cavity
CUP_SCREW_PTS = [(24.0, 1284.0), (46.0, 1284.0)]
EB_GAP = 1.0   # r4d: was 0.5 (stage 3: the 0.5 y play was used up in the dy -0.5 slide). The carrier slides at dy -0.5 (0.5 each side); the 2 cup screws pull it +y 0.5 onto the pads
def cup_r4c():
    c = R2.cup_new()                                                              # 3 bosses to y -111.1 (bearing faces), pilots open
    x, z = R1.CUPB['pts'][2]; c = c.union(cyl_y(x, z, M3['pilot'] / 2 + 0.05, R1.CUPB['pilot_end'] - 0.5, -YO))   # top pad: no screw, pilot filled to the pad face (r4d: was -YO + 0.5, 0.5 into the leg; stage 3 found 3.3 mm3)
    for x, z in LS1_PTS:
        c = c.union(cyl_y(x, z, LS1_BOSS['d'] / 2, *LS1_BOSS['y'])).cut(cyl_y(x, z, M3['pilot'] / 2, A.Y_FB - 0.5, LS1_BOSS['y'][1] - 1.0))
    return c
def carrier_r4c():
    s = R3.sb_mY()
    for x, z in M_EB_HOLES(): s = s.union(R1.slot_y(x, z, -(YI - EB['t']) - 0.5, -YI + 0.5).intersect(box(EB['x'], Yr(-1, YI - EB['t'], YI), EB['z'])))   # end-block slots filled
    s = s.cut(box((EB['x'][0] - 0.5, EB['x'][1] + 0.5), (-YI - 1.0, -YI + EB_GAP), (EB['z'][0] - 1.0, EB['z'][1] + 1.0)))           # end block EB_GAP off the leg
    s = s.union(tray_r4()).union(cup_r4c()).union(bridge())
    s = s.cut(box((-21.5, 60.5), (-YI - 1.0, -YI + EB_GAP), (EB['z'][0] - 1.0, 1350.9)))   # r4d: every inside face beside the leg EB_GAP off (stage 3 diag: faces at x -21..-15.5 and 32.5.. were 0.5 off)
    for x, y in R1.lug_pts(-1): s = s.cut(cyl_z(x, y, M3['pilot'] / 2, *LUG_PILOT))
    return s
def M_EB_HOLES(): return EB['holes']
def spk_gasket_r4c():
    g = R2.spk_gasket()
    for x, z in LS1_PTS: g = g.cut(cyl_y(x, z, (WASHER['d'] + 1.0) / 2, -152.0, -140.0))
    return g
def washers():
    return [cyl_y(x, z, WASHER['d'] / 2, A.Y_GF - WASHER['t'], A.Y_GF).cut(cyl_y(x, z, 1.6, A.Y_GF - 1, A.Y_GF + 1)) for x, z in LS1_PTS]

# ------------------------------------------------------------------ r4e (2026-12-12, Astra r4d review + user "make the crown easy")
# Cup screws turned round: 2 x M3x12 + DIN 125-A washer, along +y from OUTSIDE (crown off) with a straight 2.0 driver, through 2 tunnels in the
#   amp pad (outside the sealed cavity, so LS1 can be fitted on the bench) into M3 SCS taps in C4 -Y. Bearing bosses d9 on the leg at each screw.
#   Holes d4.5 in the carrier (+-0.75 alignment), washers bear on the tunnel floor.
# Old cup bosses: kept as bearing pads outside the back wall; their parts inside the cavity are removed (air back) and their pilots filled.
# Locating before any screw: a printed POST under the bridge rests on the C4 -Y foot-top edge (z 1224.55, 6.35 wide) behind the up-leg, and its +x face
#   stops on the up-leg rear edge (x -21). With the +Y lugs on the SB+Y bosses the carrier sits in place by itself; screws only clamp.
# Inside faces beside the leg 1.5 off (y play 1.5: the slide runs at dy -0.75, +-0.5 keeps 0.25; the cup screws pull 0.75).
# Rail relief: everything of the carrier over the -Y LED rail top (x -16..56, y -115.1..-111.1, z 1278.5) cut to z 1280.25 (1.75 over the rail).
R4E = True
TUN_PTS = [(55.5, 1297.0), (55.5, 1327.0)]          # C4 limits (mechanical 12-12): x <= 56.79, z <= 1330.08, clear of the rail tap (48, 1275.5)
TUN = dict(d=9.0, hole=4.5, seat=-116.35, front=-131.5)   # Astra r4e #4: d9 so the d7 washer floats 1.0 radial (>= the 0.75 of the d4.5 hole)
AMP_LEDGE = dict(x=(58.5, 66.3), y=(-131.0, -115.0), z=(1277.5, 1279.5), lip_x=(64.7, 66.3), lip_ys=((-131.0, -127.0), (-117.0, -115.0)), lip_z=(1279.4, 1282.0))   # Astra r4e #2: the amp base sits on it (location only)
EB_GAP_E = 1.6   # cloud r4e: 1.5 gave 0.247 at the dy -1.25 extreme
POST = dict(x=(-33.0, -21.0), y=(-110.6, -105.25), z=(1224.55, 1283.0))
RAIL_RELIEF = dict(x=(-18.5, 58.5), y=(-117.5, -110.6), ztop=1278.5 + 1.75)   # cloud r4e: 0.5 margins gave 0.901 diagonal to the rail top edges; now >= 1.9 in plan
CUP_FILL = dict(x=(-20.0, 48.0), y=(-119.1, -115.1), t=1.5)   # 12-14 s5 reviews: 1.5 past the relief edges (corner wall 0.6 -> >= 1.5)   # adversarial review 12-14 B1: in-cavity fill over the rail relief (cavity x < 48, back wall y -115.1); +85.9 mm3
def cup_washers():
    return [cyl_y(x, z, WASHER['d'] / 2, TUN['seat'] - WASHER['t'], TUN['seat']).cut(cyl_y(x, z, 1.6, TUN['seat'] - 1, TUN['seat'] + 1)) for x, z in TUN_PTS]
W62_HOLE = dict(d=4.5, x=A.SPK['x'] - 40.0, z=A.CUP['z'][0] + 10.0)   # Codex M31 / mechanical 12-13: 2 x 22 AWG UL3132 need ~3.2-3.4, FDM prints undersize; was d3 (ci_r1.py l.155)
def cup_r4e():
    c = cup_r4c(); C = A.CUP; sx = A.SPK['x']; w = C['wall']; yb = C['back_y']; z0, z1 = C['z']
    cav = box((sx - C['hx'] + w + 0.01, sx + C['hx'] - w - 0.01), (A.Y_FB + C['ledge'] + 0.01, yb - w - 0.01), (z0 + w + 0.01, z1 - w - 0.01))
    for x, z in R1.CUPB['pts']:
        c = c.cut(cyl_y(x, z, R1.CUPB['d_out'] / 2 + 0.05, R1.CUPB['y_in_end'] - 1.0, yb - w).intersect(cav))     # in-cavity boss out (air back)
        c = c.union(cyl_y(x, z, M3['pilot'] / 2 + 0.05, yb - w, -YO))                                            # old pilot through the back wall filled
    for x, z in TUN_PTS:
        c = c.union(cyl_y(x, z, 4.5, -YO, yb - 0.5))                                                             # bearing boss on the leg
        c = c.cut(cyl_y(x, z, TUN['d'] / 2, TUN['front'], TUN['seat']))                                          # driver / head tunnel
        c = c.cut(cyl_y(x, z, TUN['hole'] / 2, TUN['seat'] - 0.01, -YO + 0.5))                                   # screw hole
    c = c.cut(cyl_y(W62_HOLE['x'], W62_HOLE['z'], W62_HOLE['d'] / 2, yb - w - 1, yb + 1))                       # W62 2-wire exit d4.5
    return c
def carrier_r4e():
    s = R3.sb_mY()
    for x, z in M_EB_HOLES(): s = s.union(R1.slot_y(x, z, -(YI - EB['t']) - 0.5, -YI + 0.5).intersect(box(EB['x'], Yr(-1, YI - EB['t'], YI), EB['z'])))
    s = s.union(tray_r4()).union(cup_r4e()).union(bridge()).union(box(*[POST[k] for k in ('x', 'y', 'z')]))
    L = AMP_LEDGE; s = s.union(box(L['x'], L['y'], L['z']))
    for yr in L['lip_ys']: s = s.union(box(L['lip_x'], yr, L['lip_z']))
    s = s.cut(box((-21.5, 60.5), (-YI - 1.0, -YI + EB_GAP_E), (EB['z'][0] - 1.0, 1350.9)))                       # inside faces 1.5 off the leg
    s = s.cut(box(RAIL_RELIEF['x'], RAIL_RELIEF['y'], (1200.0, RAIL_RELIEF['ztop'])))                          # 1.75 over the -Y rail top
    s = s.union(box(CUP_FILL['x'], CUP_FILL['y'], (RAIL_RELIEF['ztop'], RAIL_RELIEF['ztop'] + CUP_FILL['t'])))       # review 12-14 B1: sealed-cup floor over the relief >= 1.5 (was 0.65..1.05)
    s = s.cut(box((-21.5, 60.5), (-106.0, -102.25), (1339.8, 1352.0)))                                        # real C4 inside bend R6.35 (mechanical 12-12): nothing within 2.5 of the leg above z 1339.8
    for x, y in R1.lug_pts(-1): s = s.cut(cyl_z(x, y, M3['pilot'] / 2, *LUG_PILOT))
    return s
