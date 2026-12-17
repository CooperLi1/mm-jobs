"""Crown internals on STRUCTURE (crown_int r1, 2026-12-06). USER 02:45: "nothing on the inside mounts to the outer enclosure ... take the outside off and
have all of the inside stuff still fine ... mounted by 3D printed parts or brackets ... the top enclosure will just go over that."
Imports col.py, crown_av/cav_r5n.py and audio_prop/prop.py READ-ONLY; writes nothing outside crown_int/.
Robot frame, mm (+X fwd, +Y left, +Z up).

Structure used: the two C4 crown brackets (5052 .250, tier-3 column cover sheet part, NOT the frozen lift): up-legs in the planes |y| 104.75 .. 111.10,
x -21 .. 60, crown tab z 1351.15 .. 1357.5. New SCS M3 taps (pre-tap 2.60) and d3.2 clearance holes are added to C4 (C4 is not ordered yet).
NO lift part is touched (no new holes in the frozen lift).

What moves off the crown shell (crown_av r5n -> r1):
  speaker unit (cup + FRS 7 + amp base / cap / board + ISO1)  : was 4 x M3 into -Y WALL bosses  -> 3 x M3x16 from inside, through C4 -Y up-leg clearance holes,
                                                                into 3 new bosses on the cup back
  XVF3800 + mic tray                                          : was 4 x M3 up into ROOF bosses   -> tray lugs sit DOWN on two printed mic arms MA+Y / BR-Y
                                                                (on the C4 up-leg inner faces, M3 into C4 taps, vertical slots = height adjust);
                                                                printed gasket spider C2g on the board top locates 4 foam port rings; screws M3x16 down through
                                                                spider foot + lug into the arm
  S2 soft-power switch                                        : was in a crown REAR-WALL hole + pad -> in the S2 boss of BR-Y (structure); the boss fills an
                                                                open-bottom U-notch in the crown rear wall (0.5 gaps), like C2f / C2r fill the camera notches
  connector holder C2c / C2d                                  : RETIRED (it held lift-off joints for a crown-carried audio set; nothing needs unplugging now).
                                                                USB-A, W51 4-way and W60 2-way joints become inline joints tied to BR-Y (electrical to confirm)
  Wi-Fi FPC antennas AE1 / AE2                                : were in 0.5 pockets on crown inner walls -> printed antenna bracket AB on the +Y C4 up-leg, each
                                                                FPC clamped under a 0.8 printed cover (2 x M3x12), no adhesive
  LED COB band (2 strips)                                     : was on the crown core wall + feed pocket -> 2 printed LED rails LR+Y / LR-Y (strip in a lipped
                                                                channel, light baffle on top), each on a base plate with 2 x M3x12 into C4 taps
Crown shell: core wall, shelf over the band, LED feed pocket, underside closing ring, the 4 C2s tie bosses, the AV wall / roof / holder bosses,
S2 pad + hole and the ANT pockets are DELETED; grille, left vent and the 4 mic ports stay; S2 U-notch added; +2 M5 roof screws into C4 tab taps.
C2s ring: no longer screwed to the crown (it stays on the wrap with its tab screws); flange widened to 1.5 inside the crown outline + a 3 mm locating lip
that holds the crown's 1.0 band skin edge.
"""
import os, sys, math
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); COLD = os.path.dirname(HERE)
for p in (COLD, os.path.join(COLD, 'crown_av'), os.path.join(COLD, 'audio_prop')): sys.path.insert(0, p)
import col as K
import cav_r5n as C5
A = C5.A
box, cyl_x, cyl_y, cyl_z = K.box, A.cyl_x, A.cyl_y, A.cyl_z

# ------------------------------------------------------------------ numbers
YI, YO = 104.75, 111.10              # C4 up-leg inner / outer face |y|
TAB_Z0 = 1351.15                     # C4 crown tab underside
M3 = dict(d=3.0, head_d=5.7, head_h=1.65, clear=3.2, pilot=2.8, tap=2.60)          # ISO 7380-1 M3 (hex 2.0); hole-size studio #m3Med 3.2 / #m3Self 2.8; SCS tap 2.60
M5 = dict(d=5.0, head_d=10.5, head_h=2.75, clear=5.5)                               # ISO 7380-2 M5 (flange) on the crown roof (same hole variable as the handle holes)
SLOT = 1.5                           # +-1.5 vertical adjustment in printed end blocks
T = K.T_CROWN

# end blocks on the C4 inner faces (one per side) : x -15 .. 32, z 1300 .. 1342; 4 slots each
EB = dict(x=(-15.0, 32.0), z=(1300.0, 1342.0), t=6.0, holes=((-8.0, 1308.0), (22.0, 1308.0), (-8.0, 1328.0), (22.0, 1328.0)))
MP = dict(x=(-47.0, 33.0), z=(1336.0, 1342.0), y_in=42.0, boss_d=10.0, boss_z0=1333.0)  # mic plates
LUG_Z1 = A.TRAY['lug_z'][1]          # 1349.0 lug top (tray unchanged)
SPIDER = dict(z0=A.Z_PORT, t=1.2, r=(42.0, 50.3), port_hole=6.2, leg_w=8.0, wall_r=(58.5, 60.0), foot_t=1.5, foot_d=9.0)
GASK = dict(od=6.0, id=3.0, free=3.0)  # closed-cell foam ring, compressed 3.0 -> 1.8 between the board port face and the roof
# speaker cup back bosses (C4 -Y holes are clearance; screws from INSIDE the column, heads on the C4 inner face)
CUPB = dict(pts=((24.0, 1284.0), (46.0, 1284.0), (40.0, 1331.0)), d_out=9.0, d_in=8.0, y_in_end=-123.0, pilot_end=-121.5)
# S2 boss in the crown rear-wall U-notch
SWB = dict(x=(-117.5, -110.0), y=(-76.0, -34.0), z=(1290.0, 1330.0), r=7.5, tongue_x=(-117.5, -115.0), tongue_z0=1252.5, gap=0.5)
S2DX = SWB['x'][0] - C5.X_OUT       # +0.5: switch head now sits on the boss face (was on the crown outer face)
# LED rails (insets from the crown outline RRc)
LR = dict(back=(12.0, 14.5), lip=(10.3, 12.0), baffle=(4.0, 10.3), z=(1255.5, 1271.5), lip_lo=(1255.5, 1257.3), lip_hi=(1269.7, 1271.5), baffle_z=(1270.0, 1271.5),
          strip=(10.8, 12.0), strip_z=(1257.5, 1269.5), base_x=(-16.0, 56.0), base_z=(1254.0, 1278.5), base_t=4.0, web_z=(1255.5, 1259.5),
          holes=((-8.0, 1275.5), (48.0, 1275.5)), spare=((20.0, 1275.5),), ycut=88.0, rear_py=116.0)
# antenna bracket (+Y)
AB = dict(riser_x=(46.0, 58.0), riser_z=(1286.0, 1336.0), holes=((52.0, 1296.0), (52.0, 1324.0)), arm_z=(1333.0, 1336.0),
          p1=dict(x=(61.0, 106.0), y=(142.25, 145.25), z=(1316.0, 1336.0)), p2=dict(x=(114.25, 117.25), y=(54.5, 117.0), z=(1317.5, 1336.0)), cover_t=0.8, fpc_t=0.2, boss=(8.0, 9.0))
AE1 = dict(x=(65.7, 101.2), z=(1319.7, 1329.3)); AE2 = dict(y=(62.2, 97.7), z=(1320.2, 1329.8))   # r2_4: +0.5 z (cover bottom edge was 0.2 over the C2f top)
CROWN_NEW_SCREWS = ((45.0, 80.0), (45.0, -80.0))

def sh(o): return o.val() if hasattr(o, 'val') else o
def U(*ws):
    w = None
    for x in ws:
        if x is None: continue
        w = x if w is None else w.union(x)
    return w
def screw(p, d, L, S=M3):
    """p = underside-of-head point, d = shank direction (unit)."""
    w = cq.Workplane(cq.Plane(origin=p, xDir=(1, 0, 0) if abs(d[0]) < 0.9 else (0, 1, 0), normal=d))
    return w.circle(S['d'] / 2).extrude(L).union(w.circle(S['head_d'] / 2).extrude(-S['head_h']))
def tool(p, d, L=60.0, r=2.0, off=None, S=M3):
    """hex-key / driver blade d4 x 60 behind the head (2.0 hex bit, slim blade); starts at the head top."""
    off = S['head_h'] if off is None else off
    o = tuple(p[i] - d[i] * off for i in range(3))
    return cq.Workplane(cq.Plane(origin=o, xDir=(1, 0, 0) if abs(d[0]) < 0.9 else (0, 1, 0), normal=tuple(-v for v in d))).circle(r).extrude(L)
def slot_y(x, z, y0, y1, d=M3['clear'], s=SLOT):
    """vertical slot (axis along y) +-s in z."""
    return U(cyl_y(x, z - s, d / 2, y0, y1), cyl_y(x, z + s, d / 2, y0, y1), box((x - d / 2, x + d / 2), (min(y0, y1), max(y0, y1)), (z - s, z + s)))
def slot_x_dir(y, z, x0, x1, d=M3['clear'], s=2.0):
    """horizontal slot (axis along y-normal plane), +-s in x: for the LED base plates (axis along y)."""
    return None

# ------------------------------------------------------------------ crown shell
def crown_new():
    N = K.NOTCH; CZ0, CZ1, CX0, CX1, CHY = K.CZ0, K.CZ1, K.CX0, K.CX1, K.CHY
    o = K.prism(K.RRc(), CZ0, CZ1).faces('>Z').edges().fillet(K.CROWN_FILLET)
    s = o.cut(K.prism(K.RRc(T), CZ0 - 1, CZ1 - T).faces('>Z').edges().fillet(K.CROWN_FILLET - T))
    s = s.cut(K.ringc(K.T_GLOW, T + 0.01, CZ0 - 1, K.BAND1))                         # 1.0 glow band skin (kept)
    # DELETED: shelf over the band, core wall, overhang underside ring (r1: the C2s flange closes the band to the wrap; everything inside drops through)
    env_ = K.prism(K.RRc(0.01), CZ0, CZ1)
    f = K.CAM_R['face']; xin = K.CAM_R['lens'][0] + f * K.POD['gap']; xo = xin + f * K.POD['t']; ya, yb = K.POD['y_rear']
    s = s.cut(K.rear_bay(inner=True)).union(K.rear_bay())
    s = K.smooth(s, ((CX0 - 0.1, ya - 0.1, N['pod_z0'] + 0.5), (CX0 + 0.1, yb + 0.1, CZ1 - K.CROWN_FILLET)), 6.0, 'rear bay to crown R6')
    s = s.cut(K.xbox((xo - 1.0, xin + 1.0), (ya + K.POD['t'], yb - K.POD['t']), N['rear']['z'], N['rear']['r']))
    s = s.cut(box((xin, CX0 + 20.0), (ya + K.POD['t'], yb - K.POD['t']), (CZ0 - 5.0, N['pod_z0'] + 0.01)))
    for y0, y1 in ((ya, ya + K.POD['t']), (yb - K.POD['t'], yb)):
        s = s.union(box((CX0, CX0 + 20.0), (y0, y1), (CZ0, N['pod_z0'])).intersect(env_))
    nf = N['front']; s = s.cut(K.xbox(nf['x'], nf['y'], nf['z'], nf['r']))
    s = s.cut(box((K.CAM_F['lens'][0] + 1.0, CX1 - T), (-nf['hy_in'] - 0.4, nf['hy_in'] + 0.4), (CZ0 - 1.0, K.BAND1 + 3.01)))
    for sg in (1, -1):                                                              # 4 handle holes + 2 new roof screws (r1)
        for x, y in list(K.CB['screws']) + [(45.0, 80.0)]:
            s = s.cut(cq.Workplane('XY').center(x, sg * y).circle(M5['clear'] / 2).extrude(30).translate((0, 0, CZ1 - 15)))
    s = s.cut(K.rbox((K.ESTOP_HOLE['x'][0] - 20, K.ESTOP_HOLE['x'][1]), K.ESTOP_HOLE['y'], (K.ESTOP_HOLE['z0'], CZ1 + 5), 10.0, '|Z'))
    s = s.cut(box((K.X1 - K.PANEL['t'] - 2.5, K.X1 + 1), (-K.SLOT_IN - 1, K.SLOT_IN + 1), (CZ0 - 10, CZ0 - 0.01)))
    # DELETED: ANT1 / ANT2 pockets, LED feed pocket (r1)
    nr = N['rear']
    for r_ in (N['edge'], 1.5, 1.0):
        s = K.smooth(s, ((CX1 - 0.1, nf['y'][0] - 0.1, CZ0 - 0.1), (CX1 + 0.1, nf['y'][1] + 0.1, nf['z'][1] + 0.1)), r_, f'front notch edge R{r_}')
        if K.SMOOTH_LOG[-1][2] == 'ok': break
    for r_ in (N['edge'], 1.5, 1.0):
        s = K.smooth(s, ((xo - 0.1, nr['y'][0] - 0.1, N['pod_z0'] - 0.1), (xo + 0.1, nr['y'][1] + 0.1, nr['z'][1] + 0.1)), r_, f'rear notch edge R{r_}')
        if K.SMOOTH_LOG[-1][2] == 'ok': break
    s = K.smooth(s, ((K.ESTOP_HOLE['x'][1] - 1, K.ESTOP_HOLE['y'][0] - 1, CZ1 - 25), (K.ESTOP_HOLE['x'][1] + 1, K.ESTOP_HOLE['y'][1] + 1, CZ1 + 1)), 6.0, 'crown e-stop notch front edge')
    # DELETED: the 4 C2s tie bosses + DIN 934 pockets (r1: C2s is not screwed to the crown)
    # audio openings kept: -Y grille (through), +Y vent (through), 4 mic ports d1.5 (recesses deleted: the foam rings are located by the spider C2g)
    s = s.cut(A.slot_field(-1, T + 0.5)).cut(C5.vent_left())
    for px, py in A.MIC['ports']: s = s.cut(cyl_z(A.MIC['cx'] + px, A.MIC['cy'] + py, A.MIC['port_d'] / 2, A.ROOF_IN - 1.0, CZ1 + 1.0))
    # S2 U-notch, open at the bottom: boss + 0.5
    g = SWB['gap']; s = s.cut(K.xbox((CX0 - 2.0, CX0 + T + 1.0), (SWB['y'][0] - g, SWB['y'][1] + g), (CZ0 - 20.0, SWB['z'][1] + g), SWB['r'] + g))   # r2_3: from CZ0-20 so the R8 bottom corners fall below the crown (r1 left 0.09 to the tongue)
    return s

# ------------------------------------------------------------------ C2s ring change (flange to 1.5 inside the crown outline + band locating lip)
def c2s_ext():
    """added material only (the existing C2s halves are unchanged otherwise): flange z 1250.5 .. 1252 from the old outer edge (wrap + 2.3) to crown inset 1.5,
    lip inset 1.5 .. 3.0, z 1252 .. 1255 (top 0.5 x 45 chamfer in Onshape). Open where the C2s is open (front camera, rear slot, e-stop) + at the S2 notch."""
    fl = K.prism(K.RRc(1.5), K.WZ1 + 1.0, K.CZ0).cut(K.prism(K.RR(K.X0, K.X1, K.HY, K.R_REAR, K.R_FRONT, -2.3 + 0.01), K.WZ1, K.CZ0 + 1))
    lip = K.ringc(1.5, 3.0, K.CZ0, K.CZ0 + 3.0)
    s = fl.union(lip)
    s = s.cut(box((K.X1 - 6.0, K.CX1 + 5), (-K.NOTCH['front']['hy_in'] - 0.4, K.NOTCH['front']['hy_in'] + 0.4), (1200, 1300)))
    s = s.cut(K.rbox((K.ESTOP_HOLE['x'][0] - 20, K.ESTOP_HOLE['x'][1]), K.ESTOP_HOLE['y'], (1200, 1300), 10.0, '|Z'))
    s = s.cut(box((K.CX0 - 5.0, K.X0 + 7.0), (K.POD['y_rear'][0] + K.POD['t'], K.ESTOP_HOLE['y'][0] + 1.0), (1200, 1300)))
    s = s.cut(box((K.CX0 - 5.0, K.X0 + 7.0), (SWB['y'][0] - 1.0, SWB['y'][1] + 1.0), (1252.0, 1300)))      # lip open under the S2 tongue
    return s

# ------------------------------------------------------------------ speaker cup (r5n cup without ears + 3 back bosses)
def cup_new():
    c = A.CUP; s = A.SPK; z0, z1 = c['z']; w = c['wall']; yb = c['back_y']
    o = box((s['x'] - c['hx'], s['x'] + c['hx']), (A.Y_FB, yb), (z0, z1)).edges('|Y').fillet(3.0)
    cav = box((s['x'] - c['hx'] + w, s['x'] + c['hx'] - w), (A.Y_FB + c['ledge'], yb - w), (z0 + w, z1 - w)).edges('|Y').fillet(1.5)
    for x, z in CUPB['pts']: cav = cav.cut(cyl_y(x, z, CUPB['d_in'] / 2, CUPB['y_in_end'], yb))          # inner bosses (solid in the cavity corners)
    o = o.cut(cav).cut(cyl_y(s['x'], s['z'], c['bore'] / 2, A.Y_FB - 0.5, yb - w))
    r0, r1, rh = c['rail']
    for sx in (-1, 1): o = o.union(box(tuple(sorted((s['x'] + sx * r0, s['x'] + sx * r1))), (A.Y_GF + 0.5, A.Y_FB + 0.01), (s['z'] - rh, s['z'] + rh)))
    o = o.union(box((s['x'] + c['hx'] - 1.0, c['pad_x']), c['pad_y'], (z0, z1)))
    o = o.union(box((s['x'] + c['hx'] - 1.0, c['pad_x']), (C5.PAD_TOP_EXT[0][0], C5.PAD_TOP_EXT[0][1] + 0.01), (C5.PAD_TOP_EXT[1], z1)))
    for y, z in C5.PAD_SCR: o = o.cut(cyl_x(y, z, A.SCR['pilot'] / 2, c['pad_x'] - 12.5, c['pad_x'] + 1.0))
    o = o.cut(cyl_y(s['x'] - 40.0, z0 + 10.0, 1.5, yb - w - 1, yb + 1))                                    # 2-wire exit
    for x, z in CUPB['pts']:                                                                               # outer bosses to the C4 face + pilots
        o = o.union(cyl_y(x, z, CUPB['d_out'] / 2, -YO, yb - 0.5))
        o = o.cut(cyl_y(x, z, M3['pilot'] / 2, CUPB['pilot_end'], -YO + 0.5))
    return o

# ------------------------------------------------------------------ mic arms / BR-Y
def lug_pts(sg): return [(x, y) for x, y in A.lug_pts() if (y > 0) == (sg > 0)]
def end_block(sg):
    Y = tuple(sorted((sg * (YI - EB['t']), sg * YI)))
    s = box(EB['x'], Y, EB['z'])
    for x, z in EB['holes']: s = s.cut(slot_y(x, z, sg * (YI - EB['t'] - 1), sg * (YI + 1)))
    return s
def mic_plate(sg):
    Y = tuple(sorted((sg * MP['y_in'], sg * (YI - 0.5))))
    s = box(MP['x'], Y, MP['z'])
    for x, y in lug_pts(sg): s = s.union(cyl_z(x, y, MP['boss_d'] / 2, MP['boss_z0'], MP['z'][1]))
    for x, y in lug_pts(sg): s = s.cut(cyl_z(x, y, M3['pilot'] / 2, MP['boss_z0'] + 0.5, MP['z'][1] + 1))
    return s
def ma_pY(): return end_block(+1).union(mic_plate(+1))
def br_mY():
    s = end_block(-1).union(mic_plate(-1))
    s = s.union(box((-106.5, MP['x'][0] + 0.01), (-(YI - 0.5), -84.0), MP['z']))                 # top flange along the C4 line
    s = s.union(box((-106.5, EB['x'][0] + 0.01), (-(YI - 0.5), -(YI - EB['t'])), (1310.0, MP['z'][1])))   # web under it (6 x 32)
    s = s.union(box((-105.5, -95.0), (-84.01, -30.0), MP['z']))                                   # rear pad
    pl = box((SWB['x'][1], -105.5), (-80.0, -30.0), (1284.0, MP['z'][1]))                          # rear plate (U: relief + open-top spanner slot)
    pl = pl.cut(cyl_x(-55.0, 1310.0, 17.0, SWB['x'][1] - 1, -105.0)).cut(box((SWB['x'][1] - 1, -105.0), (-68.0, -42.0), (1310.0, 1350.0)))
    bs = K.xbox(SWB['x'], SWB['y'], (SWB['z'][0], SWB['z'][1]), SWB['r'])                          # S2 boss (fills the crown notch)
    tg = box(SWB['tongue_x'], SWB['y'], (SWB['tongue_z0'], SWB['z'][0] + 0.01))                     # notch filler down to the crown bottom
    s = s.union(pl).union(bs).union(tg)
    s = s.cut(cyl_x(C5.SW['y'], C5.SW['z'], C5.SW['hole'] / 2, SWB['x'][0] - 1, SWB['x'][1] + 1))
    for x, y in ((-90.0, -94.0), (-70.0, -94.0)): s = s.cut(cyl_z(x, y, M3['clear'] / 2, MP['z'][0] - 1, MP['z'][1] + 1))   # 2 spare holes
    return s

# ------------------------------------------------------------------ C2g gasket spider (board hold-down + foam ring locator)
def spider():
    S = SPIDER; z0 = S['z0']; z1 = z0 + S['t']; cx, cy = A.MIC['cx'], A.MIC['cy']
    s = A.ann(S['r'][0], S['r'][1], z0, z1, cx, cy)
    s = s.cut(A.wedge(165.0, 210.0, z0 - 1, z1 + 1, cx, cy))                                                       # USB-C / jack sector open
    for a0, a1 in ((-99.0, -81.0), (81.0, 99.0)): s = s.cut(A.ann(45.5, 60.0, z0 - 1, z1 + 1, cx, cy).intersect(A.wedge(a0, a1, z0 - 2, z1 + 2, cx, cy)))   # button reliefs: inner band r 42..45.5 kept
    for px, py in A.MIC['ports']: s = s.cut(cyl_z(cx + px, cy + py, S['port_hole'] / 2, z0 - 1, z1 + 1))
    for a, (x, y) in zip(A.TRAY['lug_ang'], A.lug_pts()):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        rm = (S['r'][1] - 1.0 + S['wall_r'][1]) / 2; L = S['wall_r'][1] - (S['r'][1] - 1.0)
        leg = cq.Workplane('XY').workplane(offset=z0).rect(L, S['leg_w']).extrude(S['t']).rotate((0, 0, 0), (0, 0, 1), a).translate((cx + rm * ca, cy + rm * sa, 0))
        wl = A.ann(S['wall_r'][0], S['wall_r'][1], LUG_Z1, z1, cx, cy).intersect(A.wedge(a - 7.0, a + 7.0, LUG_Z1 - 1, z1 + 1, cx, cy))
        ft = cyl_z(x, y, S['foot_d'] / 2, LUG_Z1, LUG_Z1 + S['foot_t']).union(
            cq.Workplane('XY').workplane(offset=LUG_Z1).rect(A.TRAY['lug_r'] - S['wall_r'][0] + 0.5, S['leg_w']).extrude(S['foot_t']).rotate((0, 0, 0), (0, 0, 1), a)
            .translate((cx + (S['wall_r'][0] + A.TRAY['lug_r']) / 2 * ca, cy + (S['wall_r'][0] + A.TRAY['lug_r']) / 2 * sa, 0)))
        s = s.union(leg).union(wl).union(ft).cut(cyl_z(x, y, M3['clear'] / 2, LUG_Z1 - 1, z1 + 1))
    return s
def gaskets():
    w = None
    for px, py in A.MIC['ports']: w = U(w, A.ann(GASK['id'] / 2, GASK['od'] / 2, A.Z_PORT, A.ROOF_IN, A.MIC['cx'] + px, A.MIC['cy'] + py))
    return w

# ------------------------------------------------------------------ LED rails
def _rail_region(sg):
    if sg > 0:
        return box((-200, 200), (LR['ycut'], 200), (1200, 1300)).cut(box((-200, -60), (0, LR['rear_py']), (1199, 1301)))
    return box((-200, 200), (-200, -LR['ycut']), (1200, 1300))
def rail(sg):
    r = K.ringc(LR['back'][0], LR['back'][1], *LR['z'])
    r = r.union(K.ringc(LR['lip'][0], LR['lip'][1] + 0.01, *LR['lip_lo'])).union(K.ringc(LR['lip'][0], LR['lip'][1] + 0.01, *LR['lip_hi']))
    r = r.union(K.ringc(LR['baffle'][0], LR['baffle'][1] + 0.01, *LR['baffle_z']))
    r = r.intersect(_rail_region(sg))
    Yb = tuple(sorted((sg * YO, sg * (YO + LR['base_t']))))
    base = box(LR['base_x'], Yb, LR['base_z'])
    web = box(LR['base_x'], tuple(sorted((sg * (YO + LR['base_t'] - 0.01), sg * (K.CHY - LR['back'][1] + 0.01)))), LR['web_z'])
    s = r.union(base).union(web)
    for x, z in LR['holes'] + LR['spare']:
        s = s.cut(U(cyl_y(x - 2.0, z, M3['clear'] / 2, sg * (YO - 1), sg * (YO + LR['base_t'] + 1)), cyl_y(x + 2.0, z, M3['clear'] / 2, sg * (YO - 1), sg * (YO + LR['base_t'] + 1)),
                    box((x - 2.0, x + 2.0), tuple(sorted((sg * (YO - 1), sg * (YO + LR['base_t'] + 1)))), (z - M3['clear'] / 2, z + M3['clear'] / 2))))   # +-2 x slots
    return s
def strip(sg): return K.ringc(LR['strip'][0], LR['strip'][1], *LR['strip_z']).intersect(_rail_region(sg))

# ------------------------------------------------------------------ antenna bracket (+Y) + covers + FPC envelopes
def ab():
    a = AB; s = box(a['riser_x'], (YO, YO + 4.0), a['riser_z'])
    s = s.union(box((a['riser_x'][0], a['p1']['x'][0] + 3.0), (YO + 3.99, a['p1']['y'][0] + 0.01), a['arm_z']))   # arm to AE1 paddle
    s = s.union(box(a['p1']['x'], a['p1']['y'], a['p1']['z']))
    s = s.union(box((a['riser_x'][1] - 0.01, a['p2']['x'][0] + 0.01), (YO, YO + 6.0), a['arm_z']))                  # arm to AE2 paddle
    s = s.union(box(a['p2']['x'], a['p2']['y'], a['p2']['z']))
    for x, z in a['holes']: s = s.cut(slot_y(x, z, YO - 1, YO + 5))
    b, L = a['boss']                                                                                                     # screw bosses behind the paddles (inward)
    for x in (AE1['x'][0] - 2.5, AE1['x'][1] + 2.5):
        zc = sum(AE1['z']) / 2; s = s.union(box((x - b / 2, x + b / 2), (a['p1']['y'][0] - L + 3.0, a['p1']['y'][0] + 0.01), (zc - b / 2, zc + b / 2)))
        s = s.cut(cyl_y(x, zc, M3['pilot'] / 2, a['p1']['y'][0] - L + 3.5, a['p1']['y'][1] + 1))
    for y in (AE2['y'][0] - 2.5, AE2['y'][1] + 2.5):
        zc = sum(AE2['z']) / 2; s = s.union(box((a['p2']['x'][0] - L + 3.0, a['p2']['x'][0] + 0.01), (y - b / 2, y + b / 2), (zc - b / 2, zc + b / 2)))
        s = s.cut(cyl_x(y, zc, M3['pilot'] / 2, a['p2']['x'][0] - L + 3.5, a['p2']['x'][1] + 1))
    return s
def ae_parts():
    a = AB; y1 = a['p1']['y'][1]; x2 = a['p2']['x'][1]
    f1 = box(AE1['x'], (y1, y1 + a['fpc_t']), AE1['z']); f2 = box((x2, x2 + a['fpc_t']), AE2['y'], AE2['z'])
    c1 = box((AE1['x'][0] - 5.0, AE1['x'][1] + 5.0), (y1 + a['fpc_t'], y1 + a['fpc_t'] + a['cover_t']), (AE1['z'][0] - 3.0, AE1['z'][1] + 3.0))
    c2 = box((x2 + a['fpc_t'], x2 + a['fpc_t'] + a['cover_t']), (AE2['y'][0] - 5.0, AE2['y'][1] + 5.0), (AE2['z'][0] - 3.0, AE2['z'][1] + 3.0))
    sc = []
    for x in (AE1['x'][0] - 2.5, AE1['x'][1] + 2.5):
        zc = sum(AE1['z']) / 2; c1 = c1.cut(cyl_y(x, zc, M3['clear'] / 2, y1 - 1, y1 + 3)); sc.append(((x, y1 + a['fpc_t'] + a['cover_t'], zc), (0, -1, 0)))
    for y in (AE2['y'][0] - 2.5, AE2['y'][1] + 2.5):
        zc = sum(AE2['z']) / 2; c2 = c2.cut(cyl_x(y, zc, M3['clear'] / 2, x2 - 1, x2 + 3)); sc.append(((x2 + a['fpc_t'] + a['cover_t'], y, zc), (-1, 0, 0)))
    return dict(ae1_fpc=f1, ae2_fpc=f2, ae1_cover=c1, ae2_cover=c2), sc

# ------------------------------------------------------------------ S2 (shifted onto the boss) + nut spanner + USB lead + joint
def s2_parts():
    P = C5.sw_parts(); out = {k: sh(v).translate(cq.Vector(S2DX, 0, 0)) for k, v in P.items() if k != 'sw_nut'}
    out['sw_nut'] = sh(P['sw_nut']).translate(cq.Vector(SWB['x'][1] - C5.X_PAD, 0, 0))      # nut on the boss inner face x -110 (panel 7.5 <= 10 max)
    return out
def s2_keepout(): return sh(C5.sw_keepout()).translate(cq.Vector(S2DX, 0, 0))
def s2_spanner():
    """open-end spanner 25 AF, 4 thick, on the nut (x -110 .. -106), handle up through the plate slot: tool check only."""
    x0 = SWB['x'][1]; return box((x0 + 0.2, x0 + 3.8), (-55.0 - 12.0, -55.0 + 12.0), (1310.0, 1420.0))
USBR = dict(x=-88.0, y=-32.0, z_low=1256.0, R=10.0)
def usb_route():
    r = C5.USBA['cable_d'] / 2; zp = (A.USB['z'][0] + A.USB['z'][1]) / 2; xp = A.USB['x'][0]
    pts = [(xp, 0.0, zp), (USBR['x'], 0.0, zp), (USBR['x'], USBR['y'], zp), (USBR['x'], USBR['y'], USBR['z_low'] + 38.0)]
    sol = []; L = 0.0
    for p, q in zip(pts[:-1], pts[1:]):
        v = cq.Vector(*q) - cq.Vector(*p); l = v.Length; L += l
        sol.append(cq.Solid.makeCylinder(r, l, cq.Vector(*p), v)); sol.append(cq.Solid.makeSphere(r, cq.Vector(*q)))
    return cq.Compound.makeCompound(sol), L
def usb_joint():
    u = C5.USBA; x, y = USBR['x'], USBR['y']; z1 = USBR['z_low'] + 38.0
    return box((x - u['sock'][1] / 2, x + u['sock'][1] / 2), (y - u['sock'][0] / 2, y + u['sock'][0] / 2), (USBR['z_low'], z1))

# ------------------------------------------------------------------ screws
def screws():
    S = {}
    S['cup'] = [((x, -YI, z), (0, -1, 0), 16.0) for x, z in CUPB['pts']]
    S['brY'] = [((x, -(YI - EB['t']), z), (0, -1, 0), 12.0) for x, z in EB['holes']]
    S['maY'] = [((x, (YI - EB['t']), z), (0, 1, 0), 12.0) for x, z in EB['holes'][2:]]          # 2 used, 2 spare taps (z 1308)
    S['lug'] = [((x, y, LUG_Z1 + SPIDER['foot_t']), (0, 0, -1), 16.0) for x, y in A.lug_pts()]
    S['lr'] = [((x, sg * (YO + LR['base_t']), z), (0, -sg, 0), 12.0) for sg in (1, -1) for x, z in LR['holes'] + LR['spare']]
    S['ab'] = [((x, YO + 4.0, z), (0, -1, 0), 12.0) for x, z in AB['holes']]
    _, sc = ae_parts(); S['ae'] = [(p, d, 12.0) for p, d in sc]
    S['crown'] = [((x, sg * y, K.CZ1), (0, 0, -1), 10.0) for x, y in CROWN_NEW_SCREWS for sg in (1,)]   # (+-80 both in the list)
    return S

def parts():
    N = C5.new_parts()                               # vendor board, tray, driver, amp set, aux / usb plugs, iso envelope (positions unchanged)
    keep = ('tray', 'board', 'driver', 'usb_plug', 'amp_base', 'amp_cap', 'amp_board', 'amp_env', 'aux_plug', 'iso_env', 'screws_amp')
    P = {k: N[k] for k in keep}
    P['cup'] = cup_new(); P['ma_pY'] = ma_pY(); P['br_mY'] = br_mY(); P['spider'] = spider(); P['gaskets'] = gaskets()
    P['lr_pY'] = rail(+1); P['lr_mY'] = rail(-1); P['strip_pY'] = strip(+1); P['strip_mY'] = strip(-1)
    P['ab'] = ab(); aep, _ = ae_parts(); P.update(aep)
    P.update(s2_parts()); P['usb_joint'] = usb_joint()
    S = screws(); P['screws_new'] = [screw(p, d, L) for g in S.values() for p, d, L in g if g is not S['crown']] + [screw(p, d, L, M5) for p, d, L in S['crown']]
    return P, S
PRINTS = ('cup', 'ma_pY', 'br_mY', 'spider', 'lr_pY', 'lr_mY', 'ab', 'ae1_cover', 'ae2_cover')

if __name__ == '__main__':
    import time; t = time.time()
    P, S = parts()
    for k in PRINTS:
        q = sh(P[k]); b = q.BoundingBox()
        print(k, 'valid', q.isValid(), 'solids', len(q.Solids()), 'vol cm3', round(q.Volume() / 1e3, 2), 'bbox x %.1f %.1f y %.1f %.1f z %.1f %.1f' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax),
              'size', round(b.xlen, 1), round(b.ylen, 1), round(b.zlen, 1))
    print('parts', round(time.time() - t, 1), 's')
