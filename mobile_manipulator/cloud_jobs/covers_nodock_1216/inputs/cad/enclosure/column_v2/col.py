"""Column enclosure v2 CAD (wide / slim slab, big radii, carry handle; v1 kept in ../column_v1) (local CadQuery, no Onshape). Robot frame mm (+X fwd, +Y left, +Z up, floor origin).
Every number of the design is in section 1; lift numbers are read from cad/lift/params_lift.py at run time (read only).
Fixed parts: WRAP (2 mm grey acrylic U), CROWN (white PETG, integral glow band, camera pods, e-stop opening), CROWN BRACKETS x2,
E-STOP BEZEL, UPPER HOOK BAR, LOWER ROLLER (fixed, in the dock trench), WELL DOCK + SHOE (base-well closure), CABLE TROUGH.
Moving (carriage): UPPER ROLLER (on the gussets), the two blind sheets (one end on the carriage), lower hem bar."""
import os, sys, math
import numpy as np
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); ENC = os.path.dirname(HERE); CAD = os.path.dirname(ENC)
sys.path.insert(0, os.path.join(CAD, 'lift'))
import params_lift as L        # read only

# ------------------------------------------------------------------ 1. PARAMETERS
X0, X1, HY = -108.0, 114.0, 147.0         # v2 grey slab: 294 wide x 222 deep. Front moved +27 (user: ACRYLIC front panel needs ribs behind it): face x 111..114 sits
#   between the gusset bolt-head columns (x 95..108.75 and 147+), so the slots stay narrow
R_REAR, R_FRONT = 36.0, 12.0              # front posts R12, ending at the slot outer edge |y| 135 (clear of the gusset M8 heads, |y| <= 139 at x <= 108.75)
# white crown OVERHANGS the grey wrap (user, as layout_g2 'lantern' cap +9): +10 front and rear, +5 on the sides. Side limit: the arms' fold-back
# zone starts at |y| 177 (lift ARM_FOLD) from bar top + 70 up, which reaches the crown at the top of travel -> crown |y| <= 177 - 25 = 152
CX0, CX1, CHY, CRR, CRF = X0 - 10.0, X1 + 10.0, HY + 5.0, R_REAR + 8.0, R_FRONT + 8.0
T_WRAP = 3.0                              # 3 mm grey cast acrylic (SendCutSend grey is .118 only); FLAT panels, no bending (user 2026-11-27)
LIP_Y = HY - R_FRONT                      # 130.35: slot OUTER edge = gusset outer face 127.35 + 3.0
SLOT_IN = 112.25                          # slot INNER edge (C8a edge). 2026-12-02 packaging request A: 114.75 -> 112.25 (+2.5 for the chain cables; was flange inner face 116.25 - 1.5, audit F11)
VN_D = 9.5   # 2026-12-01: C8a camera-view notch depth 6 -> 9.5 (lift 5.2v fov 110 x 85 envelope: the 6 mm notch bottom was 0.66 inside the +3 mm margin)
PANEL = dict(t=3.0, z=(132.0, 1249.5), screws_top=None, screws_bot=(140.0, 95.5), hats_y=(-48.0, 48.0),   # C8: 3 mm GREY ACRYLIC face (user) ...
             rib_t=3.0, rib_x0=81.75, rib_y=(-72.0, -48.0, -24.0, 0.0, 24.0, 48.0, 72.0))   # rib_* = STALE (2026-11-30 acrylic ribs, unused); C8b = C8B_Z bent Z (2026-12-05); back 2.5 off the DIN 7984 heads (x 79.25) -> 6.35
DECK_TOP = 291.95                         # base_v1 deck top (plate top 50.95)
FLOOR_Z = 131.0                           # dock deep-floor top (pod low 163.65 - 25 - 3.65)
SHOE_Z = 292.0                            # v2: top of the dock's column COLLAR = deck level; the wrap stands in a shoe groove here
WZ0, WZ1 = SHOE_Z + 2.0, 1249.5           # wrap bottom (2 mm into the shoe groove) / top (crown sits on it). Wrap lifts 10 and slides off REARWARD over the deck
CZ0, BAND1, CZ1 = 1252.0, 1275.0, 1360.0  # crown bottom / glow-band top / crown top (camera brackets reach z 1344.4)
CROWN_FILLET = 20.0
T_CROWN, T_GLOW = 2.5, 1.0                # crown wall; 1.0 mm white PETG in front of the COB strip
STRIP_IN = 12.0                           # strip face inset from the crown outline (11 mm air + 1 mm wall): path 904 -> 900 = 18 x 50
CORE_T = 2.0
STRIP_W, STRIP_L, STRIP_GROUP = 12.0, 600.0, 50.0   # 2 strips, 250 (+Y side, 5 x 50) + 350 (front-left to the rear camera slot, 7 x 50; 2026-11-30, were 300 + 450): paths 291 + 360 (front camera notch + C2f, rear slot)
FEED = (-90.0, 1.0)                       # feed point at the rear +Y corner (x, side)
BLIND_X, BLIND_HY, BLIND_T = 80.0, 127.0, 0.3
UR = dict(r=9.0, x=71.0, dz=-4.0)         # upper roller (MOVING, on the gusset tops): d18 mini spring roller, axis x 71, bar top - 4
LR = dict(r=9.0, x=89.0, z=116.0)         # lower roller (FIXED, dock trench), d18
HOOK = dict(x=(76.0, 79.5), z=(1230.0, 1246.0), hy=129.0)   # behind the blind plane: the blind wraps round its front face
HEM_DZ = L.WEB_BOT                        # lower blind's moving end: hem bar on the carriage plate bottom edge
CB = dict(t=6.35, x=(-40.0, 60.0), x_up0=-21.0, y_leg=(104.75, 111.10), z_leg=(1176.0, 1224.55), z_up=1357.5,
          arm_z=None, tab_y0=74.5, screws=((-12.0, 80.0), (12.0, 80.0)),   # 2026-11-30 DFM B13: |y| 84 -> 80 (tap edge 16 from the crown-tab bend tangent)
          rf_m4=((28.0, 1288.0), (28.0, 1318.0)))   # +Y only: 2 x M4 SCS taps (3.41) for the C4w RF bracket   # 2026-11-29 DFM: 2 inward bends, flanges 36.6 (>= 34.82)
#   C4 (5052 .250, 60 wide, one per side, clamped under the 2 cap-flange M8): crown-top TAB just under the crown top (z 1341.15..1347.5) with
#   2 x M5 SCS-tapped; the HANDLE bolts down through the crown top into them (the handle screws are also what holds the crown).
HANDLE = dict(foot=(40.0, (70.0, 130.0), 10.0),   # foot inner edge 74 -> 70 with the screws (counterbore wall 4.5)
               leg=(30.0, (108.0, 132.0)), grip_r=13.0, grip_z=1423.0, grip_hy=132.0, fillet=4.0)
#   H1 ONE printed part (PETG, grey, 100 % walls in the grip and legs): two feet 40 x 34 x 10 on the crown top, legs 30 x 24, grip d26 at z 1413
#   (underside 1400: 50 mm hand room over the crown top 1350, 216 mm clear between the legs)   # arm ends behind the blind plane (nothing fixed in front of it)
CAM_F = dict(lens=(106.5, 1300.0), face=+1)   # REQUESTED lens-front centres (lift rev 5.1d has +100 / -127 at z ~1300)
CAM_R = dict(lens=(-130.5, 1300.0), face=-1)
POD = dict(hy=46.0, y_front=(-22.0, 46.0), y_rear=(-46.0, 22.0),   # real lift cameras: boards reach y -16..42 (front) / -42..16 (rear)
           z=(1278.0, 1338.0), win_hy=20.0, win_z=(1280.0, 1318.0), gap=6.0, t=2.0)   # camera pods: vertical smoked windows
# 2026-11-30 (coordinator: "make the camera hole not expose the back"): rear pod +Y side 22 -> 26 (cameras are centred at y 0 now; room for the
#   shroud lip and the pane rebate; e-stop notch starts at y 30), rear opening sill 1280 -> 1283 (lip room over the pod floor), rear pod face
#   3 mm thicker (pane pocket, pane flush). Front (Onshape port, user-approved 2026-11-30, matched here): no front view trims; U-notch under the window.
POD['y_rear'] = (-28.0, 28.0)
POD['gap'] = 4.0   # 2026-12-01 (2.8 mm rear lens, view volume): bay face 2 mm closer to the lens (x -136.5; lens rim at -135.0) so the bay stays +-26 inside   # 2026-11-30 restyle: symmetric rear bay, full crown height, blended (was -46..26 short pod)
# 2026-11-30 (user: "holes around the cameras are jank, no polycarb"): NO panes. Each camera gets ONE clean rounded U-notch in the skin, open at the
#   bottom (the lift FOVs reach 82.5 deg / 90 deg down, so any closed window would sit in view), sized to the lift frustum + SHROUD['fov_da'] +
#   SHROUD['ap'] at the skin, R8 top corners, R2 outer edges. Behind / below it the black C2f / C2r shroud fills the notch 1 mm recessed (0.4 gaps),
#   its face cut by the camera keep-out (the black funnel to the lens). No view trims anywhere.
NOTCH = dict(front=dict(x=(CX1 - T_CROWN - 0.5, CX1 + 5.0), y=(-72.5, 72.5), z=(CZ0 - 20.0, 1306.0), r=8.0, hy_in=74.0),
             rear=dict(y=(-26.0, 26.0), z=(1280.0, 1308.0), r=8.0), pod_z0=1300.0,   # 2026-12-01: bay bottom 1298 -> 1300 (view volume, 2.8 mm lens)
             edge=2.0, bay_r=10.0)
# 12-15 review B1-B3 (REVIEW_scs_shroud.md): holder pocket 16 -> 18.4 (class drawing 17.2 +-0.2 holder, the 15 was UNVERIFIED) + cross ear pockets 27 x 7 x 3.5 on both axes
#   (ears on a 20 pitch, axis unknown) + lens-lock screw room (pocket + 3 a side, 3..10 off the board); relief 0.8 -> 2.0 (SMDs / LED socket); front M2 2.4 -> 2.8 (rear 3.0)
# 2026-12-15 night REVIEW_a2a6 BS1 (covers): lens-lock pocket from w 2.0 (was 3.0): opens into the 2.0 relief, no free 1 mm skin (Onshape ci7 b3, version 6f3d3884)
SHROUD = dict(plate=2.0, relief=2.0, pad=7.0, gap=0.4, over=0.5, lip=2.0, hole=18.4, ear=(27.0, 7.0, 3.5), lock=(3.0, 2.0, 10.0), m2=2.8, m2_rear=3.0, bore=4.5, fov_da=1.5, fov_back=1.0, ap=1.5, rec=1.0, front_hy=None,
              front_x0=70.0, wide_x0=100.0, front_z0=1243.0, front_z1=1332.0, tower_hy=25.0, rear_x1=-98.4, wall=1.2)   # C2f / C2r: black PETG lens tunnels
FOV = dict(h=90.0, v=70.0, tilt=40.0, lens_r=7.0, length=1500.0)
# 2026-11-30 (user: "these camera covers block the view, make the opening around them larger"; coordinator rule): every enclosure surface stays
#   >= margin_mm outside the camera's VIEW VOLUME = rectangular frustum from the lens entrance pupil (lens front - pupil_back) with half angles
#   H/2 + margin_deg + tol_deg, V/2 + margin_deg + tol_deg, Minkowski-grown by tol_mm (lens position). H / V = rectilinear upper bound from the
#   datasheet diagonal and the 16:9 OV2710 sensor (a barrel lens has smaller H / V for the same D), so the corners reach >= D/2 + 5 deg.
#   own = parts carried by the camera board (C2f / C2r), fixed = everything else. cone_check.py checks it; the openings below are SIZED from it.
def hv_from_d(D, aw=16.0, ah=9.0):
    t = math.tan(math.radians(D / 2)); n = math.hypot(aw, ah)
    return 2 * math.degrees(math.atan(t * aw / n)), 2 * math.degrees(math.atan(t * ah / n))
VIEW = dict(margin_deg=5.0, margin_mm=3.0, pupil_back=2.0, tol=dict(own=(2.5, 0.5), fixed=(4.0, 1.0)),
            top=dict(D=115.0, basis='ELP-USBFHD01M-L28 2.8 mm M12: D 100-115 (electrical/CAMERAS.md), 115 taken'),
            rear=dict(D=115.0, basis='2026-12-01 user: REAR lens = the same ELP 2.8 mm M12 as the front (D 100-115, 115 taken; was 2.1 mm ~140 D: the column rear face was in its image); dock tag stays in view (DOCK_TAG_CHECK in the report)'))
for _k in ('top', 'rear'): VIEW[_k]['H'], VIEW[_k]['V'] = hv_from_d(VIEW[_k]['D'])
# 2026-12-01 lift 5.2v CHECKED publishes CAMS fov (110, 85) for BOTH ELP 2.8 mm cameras (params_lift.py). Take the envelope of the two sources
#   (D 115 rectilinear 16:9 bound = 107.7 x 75.2; lift 110 x 85) so neither the lift's nor our frustum can see a cover.
LIFT_FOV = (110.0, 85.0)
for _k in ('top',): VIEW[_k]['H'], VIEW[_k]['V'] = max(VIEW[_k]['H'], LIFT_FOV[0]), max(VIEW[_k]['V'], LIFT_FOV[1])
#   REAR keeps the physical D 115 rectilinear 16:9 bound (107.7 x 75.2): 110 x 85 needs D ~119 (beyond the 100-115 lens estimate) and a rear bay
#   inner half-width 27 where the e-stop notch caps it at 26 (cone slack -0.15 at the bay floor with the 110 x 85 placeholder). Flagged to lift / user.
VIEW_LOG = {}
   # lift placeholder frustum 90 x 70 deg; apex set back so the section at the lens front is the d14 lens
ESTOP_P0 = np.array([-99.0, 70.0, 1301.0]);   # 2026-12-02 lift 5.2y: e-stop panel +24 (ESTOP_REAR z1 1290 -> 1314; option d). Was 1277 (5.2b).
ESTOP_AX = np.array([-1.0, 0.0, 1.0]) / math.sqrt(2)    # LIFT rev 5.2b (STEP 04:33) panel centre, axis up-back 45
ESTOP_HOLE = dict(x=(-137.0, -56.0), y=(30.0, 115.0), z0=1238.0)   # z0 now cuts only the crown + C2s ring (open-bottom, the crown lifts straight off past C3)
ESTOP_BZ = dict(z0=1260.5, skirt_z0=1246.0, skirt_gap=0.5, skirt_out=8.0, wrap_notch=False)   # 2026-12-02 coordinator option (d): the lift raises the e-stop ~12 so C3 sits >= 1 mm above the wrap top LIFTED 10 (1249.5 + 10 + 1); NO wrap notch; a C3 skirt (0.5 outside the wrap face, out to the bezel face) closes the slot down to the ring downstand line (1246). Was: wrap notch from 1238, C3 from 1240 -> the +Y wrap half could not lift out (K26)   # from z 1238: the lift's e-stop bracket low end (x -111, z 1242) passes the wrap rear top here   # open-top/rear notch: 85 wide (palm room 22 each side of the d40 head)
# well dock (base-well closure). Deep pocket behind x DOCK_STEP (narrowed to |y| <= DOCK_NARROW_Y forward of x DOCK_X_N: front wheel modules)
DOCK = dict(x0=-140.0, hy=179.0,   # v2 + carriage_v2 tall collar (outer |y| 154 / x -115 at wrap |y| 147 / x -108) + 25; base well edge moves here
            x_n=182.0, mid_z=150.0, x_deep=225.0, x1=396.0, shallow_z=222.0, t=2.5, top=288.95, front_top=224.0,
            trench=dict(x=(79.0, 104.0), hy=131.0, z=103.0))
DOCK_SCREWS = ((110.0, 165.0), (350.0, 100.0))   # D1 -> base_v2 standoffs, M8 (both signs of y)
# 2026-12-02 coordinator decision (cover-mounting review, fuse access option b): D1 front-floor SERVICE HATCH over the base-board case fuse hatches
#   (packaging a13da721228c2749e: case hatches A / B / E inside x 188 ... 302, |y| <= 68). One printed STEPPED piece = the D1 shell inside
#   x 184.5 ... 308, |y| <= 78 (floor 150 + riser at x 225 + floor 222), 0.3 gap all round, resting on 2.5 ledges under the D1 floor edges
#   (rear x 182-188, sides |y| 68-81, front x 302-311). 2 x M4x10 ISO 7380-2 at (205, +73) / (290, -73) into captive DIN 934 M4 nuts pressed
#   (from below, before D1 goes in) into bosses under the ledges. Lift up -> 2 screws -> hatch lifts straight up -> case hatch.
DOCK_HATCH = dict(x=(184.5, 308.0), hy=78.0, gap=0.3, ledge_in=10.0, ledge_out=3.0, rear=(182.0, 188.0), front_in=6.0,
                  screws=((205.0, 73.0), (290.0, -73.0)), nut=dict(af=7.0, h=3.2, boss_r=7.0, roof=1.0), hole=4.5)
D1_SEAM = 0.3   # 2026-12-02 smoothing (user: zero gap / tight laps): D1 quarter seams 1.5 -> 0.3 (PETG lap behind each seam is kept)
TROUGH = dict(x=(-31.2, 31.2), x_in=29.2, y=(100.5, 117.4), z=(275.0, 1170.0), clips=(300.0, 590.0, 880.0, 1150.0), scr_x=22.0, scr_dz=1.5, boss=7.0, hole=3.4, clip_face=105.0, m8_head=dict(x=20.0, dz=-7.5, d=14.0, y_top=113.6))   # 2026-12-02 lift 5.2x: hole at clip z + 1.5 (at clip z the M3 cut 0.44 into the clip's M8x16 SHCS head d13 at (20, z-7.5), 8 proud of y 105); boss relieved d14 around that head   # 2026-12-02 DFA H4: on lift 5.2q CABLE_CLIPS2 (base 58 x 30 x 5 at y 100..105: x +-29) -> inner +-29.2; 1 x M3x16 ISO 7380 per segment at (22, clip z) through a boss onto the clip base, into a DIN 934 M3 pocket in the printed clip (lift print)   # lift 5.2n clips (base x -26..26, y 100..105, z +-12); C7 = cover only
TROUGH['deleted'] = True   # 2026-12-05 covers tier 3: lift 5.3c removed CABLE_CLIPS2 + the C7 nut pocket; the bundle runs inside the column on the lift tie holders (+Y upright back face) -> C7 + 4 x M3x16 DELETED
WIFI = dict(   # clips = lift 5.2n coax saddles (z 1232 / 1270, on the e-stop flange; lift-owned, C10 deleted); coax_clips() is unused
            ant1=dict(x=(65.7, 101.2), z=(1319.7, 1329.3)), ant2=dict(y=(61.7, 97.2), z=(1319.7, 1329.3)), pocket=0.5,
            tab=dict(x=(88.0, 91.0), y=(124.0, None), z=(1280.0, 1306.0), holes=((137.0, 1286.0), (137.0, 1298.0)), d=6.5),
            clips=((-49.0, 113.0, 1270.0), (-49.0, 113.0, 1232.0)), coax_x=(-51.0, -45.0), coax_d=4.95)
SLEEVE_TOP_DZ, OVERTRAVEL_LO, OVERTRAVEL_HI = 20.5, 4.8, 8.0     # carriage_v1 deck top above the bar; lift hard stops

# ------------------------------------------------------------------ helpers
def rr(x0, x1, hy, rr_, rf, d=0.0):
    """closed rounded-rectangle wire points (plan), inset d; rear corners rr_, front rf."""
    a, b, h, r1, r2 = x0 + d, x1 - d, hy - d, max(rr_ - d, 0.5), max(rf - d, 0.5)
    pts = []
    for cx, cy, r, a0 in ((b - r2, h - r2, r2, 0), (a + r1, h - r1, r1, 90), (a + r1, -h + r1, r1, 180), (b - r2, -h + r2, r2, 270)):
        for t in np.linspace(a0, a0 + 90, 9): pts.append((cx + r * math.cos(math.radians(t)), cy + r * math.sin(math.radians(t))))
    return pts
def prism(pts, z0, z1):
    if isinstance(pts, tuple) and pts and pts[0] == 'RR':                     # exact rounded rectangle (lines + arcs)
        _, a, b, h, r1, r2 = pts
        s = cq.Workplane('XY').box(b - a, 2 * h, z1 - z0).translate(((a + b) / 2, 0, (z0 + z1) / 2))
        s = s.edges('|Z and <X').fillet(r1)
        return s.edges('|Z and >X').fillet(r2) if r2 > 0.05 else s
    return cq.Workplane('XY').workplane(offset=z0).polyline(pts).close().extrude(z1 - z0)
def RR(x0, x1, hy, rr_, rf, d=0.0):
    return ('RR', x0 + d, x1 - d, hy - d, max(rr_ - d, 0.5), max(rf - d, 0.0))
def box(x, y, z): return cq.Workplane('XY').box(x[1] - x[0], y[1] - y[0], z[1] - z[0]).translate(((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2))
def ring(d_out, d_in, z0, z1, x1=X1): return prism(RR(X0, x1, HY, R_REAR, R_FRONT, d_out), z0, z1).cut(prism(RR(X0, x1, HY, R_REAR, R_FRONT, d_in), z0 - 1, z1 + 1))
def RRc(d=0.0): return RR(CX0, CX1, CHY, CRR, CRF, d)
def ringc(d_out, d_in, z0, z1): return prism(RRc(d_out), z0, z1).cut(prism(RRc(d_in), z0 - 1, z1 + 1))
def cyl_y(x, z, r, hy): return cq.Workplane('XZ').center(x, z).circle(r).extrude(hy).translate((0, hy / 2 * 0, 0)).translate((0, hy / 2, 0))
def cyl_ax(p0, d, r, l):
    d = np.asarray(d, float) / np.linalg.norm(d)
    return cq.Workplane(cq.Plane(origin=tuple(map(float, p0)), xDir=tuple(np.cross(d, [0, 1, 0]) if abs(d[1]) < 0.9 else [1, 0, 0]), normal=tuple(d))).circle(r).extrude(l)

# ------------------------------------------------------------------ 2. FIXED PARTS
def rbox(x, y, z, r, axis='|Z'):
    """box with its edges along `axis` rounded r (smoothing: rounded cutters and blocks instead of fillets on finished unions)."""
    b = box(x, y, z)
    try: return b.edges(axis).fillet(min(r, 0.49 * min(x[1] - x[0], y[1] - y[0], z[1] - z[0])))
    except Exception: return b

def xbox(x, y, z, r):
    """box with its 4 edges along X rounded r (true r: only the y / z sizes limit it), for the camera U-notches and their shroud fillers."""
    return box(x, y, z).edges('|X').fillet(min(r, 0.49 * min(y[1] - y[0], z[1] - z[0])))

SMOOTH_LOG = []
def smooth(s, region, r, what):
    """fillet the edges inside a box region (lo, hi) with radius r; skip quietly (and log) if OCC refuses."""
    try:
        out = s.edges(cq.selectors.BoxSelector(region[0], region[1])).fillet(r); SMOOTH_LOG.append((what, r, 'ok')); return out
    except Exception as e:
        SMOOTH_LOG.append((what, r, 'skipped: ' + type(e).__name__)); return s

SEAM = 1.5                                # QUALITY (user): every visible joint is an even 1.5 mm shadow line with a lap behind it

def seg_grooves(p):
    """posts are printed in 3 segments: their joints are deliberate 1.5 mm shadow grooves, 1 mm deep (10 mm spigot behind)."""
    for k in (1, 2):
        zc = WZ0 + k * (WZ1 - WZ0) / 3
        band = prism(RR(X0, X1, HY, R_REAR, R_FRONT, -1), zc - SEAM / 2, zc + SEAM / 2).cut(prism(RR(X0, X1, HY, R_REAR, R_FRONT, 1.0), zc - 2, zc + 2))
        p = p.cut(band)
    return p

def quarter(cx, cy, r_out, r_in, qx, qy, z0, z1):
    """quarter annulus (plan) centred (cx, cy), in the quadrant (sign qx, sign qy), extruded z0..z1."""
    ring_ = cq.Workplane('XY').workplane(offset=z0).center(cx, cy).circle(r_out).circle(r_in).extrude(z1 - z0)
    return ring_.intersect(box((cx, cx + qx * (r_out + 1)) if qx > 0 else (cx - r_out - 1, cx), (cy, cy + qy * (r_out + 1)) if qy > 0 else (cy - r_out - 1, cy), (z0 - 1, z1 + 1)))

WRAP_TIES = dict(z=(313.0, 1225.0), x_rear=-60.5, x_front=86.0, boss=(12.0, 6.0), nut=(8.2, 5.2), key=(6.4, 3.2))   # 2026-12-02 F30 (coordinator): ties only where no moving carriage SHEET part passes: z 313 (head 307-319: above the D2 shoe, under the lowest SB spine bottom z 324) and z 1225 (above the collar top z 1205); the collar SKIRT gets 1.5 deep inside relief grooves over the z 313 heads. 8 ties (was 12 at z 450 / 773 / 1096)
SPLIT = dict(gap=0.3, seam_y=8.0, strip=dict(hy=14.0, z=(1205.0, 1243.0), t=7.0, wall_out=1.0))   # 2026-12-06 v42 (freeze packet V1, main): C1e 6 -> 7 thick (x -105..-98; inner face 1.0 off the drag-chain plane x -97), DIN 985 traps become TOP-OPEN captive slots (outer wall 1.0, pocket 5.2, inner wall 0.8, d5.5 through both)   # 2026-12-03 v39 (own-pair scan): top 1246 -> 1243 (0.5 under the C2r-w lip, z 1243.5; was 392 mm3)   # 2026-12-02 coordinator (column issue 17, H1): SPLIT WRAP: C1a in 2 halves at y 0 (0.3 seam), each half + its posts + side panel = one L that lifts 10 out of the D2 shoe and slides out +-y; rear seam = 2 x M5x10 ISO 7380 at (y +-8, z 1225) into DIN 985 traps in a printed seam strip C1e behind the seam (above the collar travel, z <= 1205)
REAR_TIES = dict(y=103.3, z=(1225.0,))   # 2026-12-02 E1a: 104.5 -> 103.3 so the ISO 7380-2 flange (r 5.9) stays 0.3 inside the acrylic edge (|y| 109.5)
#   # 2026-12-02 DFA S17 (screws rule): C1a rear panel 2 x M5x10 ISO 7380 into DIN 985 traps on the rear-post lips, ABOVE the carriage collar's travel (collar top <= z 1205; an M5 head 2.75 proud would rub the CB rear piece 3.0 off the wrap); the bottom edge is captured by the D2 shoe
#   review 2026-11-29 CR-1: each side panel is screwed to both its posts at 3 heights (one per post print segment): 12 x M5x10 ISO 7380 (black) from
#   outside through d5.5 into DIN 985 nylocs in printed traps in 6 mm bosses on the post lips (traps open inward, reachable with the wrap off).
#   2026-12-05: NO VHB (main: adhesives banned). The shoe keys + the C2s ring (now screwed to each half, WRAP_RING) locate it; the ties hold it.
#   OPEN (main / user): FROZEN 'wrap stiffness' says the unbonded post spans 912 mm between ties (~3.5 mm at 200 N): see COVERS_TIER3_STATUS W1.
def wrap_parts():
    """C1 wrap = FLAT laser-cut 3 mm grey cast acrylic panels (rear + 2 sides, SendCutSend) in 4 printed grey PETG corner posts (R36 rear, R12 front),
    inner lips 2 mm into the post wall, panels screwed to the post lips (WRAP_TIES, 8 + 2 rear + 2 seam; no VHB since 2026-12-05); 6.4 x 3.2 centring notch at each panel's bottom
    mid-width over the shoe keys. Posts printed in 3 segments (shadow grooves). z 294..1249.5 (1 mm under the C2s ring flange: no vertical clamp)."""
    z0, z1, t = WZ0, WZ1, T_WRAP; out = []; W = WRAP_TIES; kw, kh = W['key']
    rear = box((X0, X0 + t), (-(HY - R_REAR) + SEAM, HY - R_REAR - SEAM), (z0, z1)).cut(box((X0 - 1, X0 + t + 1), (-kw / 2, kw / 2), (z0 - 1, z0 + kh)))
    for sg_ in (1, -1):
        for z in REAR_TIES['z']:
            rear = rear.cut(cq.Workplane('YZ', origin=(X0 - 2, 0, 0)).center(sg_ * REAR_TIES['y'], z).circle(2.75).extrude(10))   # d5.5 -> rear post
            rear = rear.cut(cq.Workplane('YZ', origin=(X0 - 2, 0, 0)).center(sg_ * SPLIT['seam_y'], z).circle(2.75).extrude(10))   # d5.5 -> seam strip
    for sg_ in (1, -1):                                                      # 2026-12-02 split wrap: two halves, 0.3 seam at y 0
        h_ = rear.intersect(box((X0 - 1, X0 + t + 1), (SPLIT['gap'] / 2, 500) if sg_ > 0 else (-500, -SPLIT['gap'] / 2), (z0 - 1, z1 + 1)))
        out.append((f"C1a rear panel half {'+' if sg_ > 0 else '-'}Y (3 mm grey acrylic, flat)", h_, 'acrylic_grey'))
    st = SPLIT['strip']; xs0, xs1 = X0 + t, X0 + t + st['t']                # C1e seam strip (grey PETG) behind the seam
    # v42: each DIN 985 M5 sits in a slot OPEN AT THE TOP (dropped in from above, held in x by the 1.0 outer / 0.8 inner walls, in y by the flats,
    # hex corner down = centred on the axis); the C2r-w plug lip (z 1243.5) caps the slots. Was: traps open inward (+x): the -Y half's nut fell out at service.
    strip_ = box((xs0, xs1), (-st['hy'], st['hy']), st['z']); af = W['nut'][0]; ac = af / math.cos(math.pi / 6) / 2
    px0, px1 = xs0 + st['wall_out'], xs0 + st['wall_out'] + W['nut'][1]
    for sg_ in (1, -1):
        for z in REAR_TIES['z']:
            yc = sg_ * SPLIT['seam_y']
            strip_ = strip_.cut(cq.Workplane('YZ', origin=(X0 - 2, 0, 0)).center(yc, z).circle(2.75).extrude(20))
            prof = [(yc + af / 2, st['z'][1] + 1), (yc - af / 2, st['z'][1] + 1), (yc - af / 2, z - ac / 2), (yc, z - ac), (yc + af / 2, z - ac / 2)]
            strip_ = strip_.cut(cq.Workplane('YZ', origin=(px0, 0, 0)).polyline(prof).close().extrude(px1 - px0))
    out.append(('C1e rear seam strip (grey PETG)', strip_, 'petg_grey'))
    xm = (X0 + R_REAR + SEAM + X1 - R_FRONT - SEAM) / 2
    for sg in (1, -1):
        Y = lambda a, b: (a, b) if sg > 0 else (-b, -a)
        sp = box((X0 + R_REAR + SEAM, X1 - R_FRONT - SEAM), Y(HY - t, HY), (z0, z1)).cut(box((xm - kw / 2, xm + kw / 2), Y(HY - t - 1, HY + 1), (z0 - 1, z0 + kh)))
        for z in W['z']:
            for x in (W['x_rear'], W['x_front']): sp = sp.cut(cq.Workplane('XZ', origin=(0, sg * (HY + 2), 0)).center(x, z).circle(2.75).extrude(sg * 10))
        for x in WRAP_RING['x']:                                             # 2026-12-05 C1: d3.2 for the ring -> wrap M3 (z 1242)
            sp = sp.cut(cq.Workplane('XZ', origin=(0, sg * (HY + 2), 0)).center(x, WRAP_RING['z']).circle(WRAP_RING['hole'] / 2).extrude(sg * 10))
        out.append((f"C1b side panel {'+' if sg > 0 else '-'}Y (3 mm grey acrylic, flat)", sp, 'acrylic_grey'))
        def boss(p, x):
            yb0, yb1 = HY - t - W['boss'][1], HY - t
            for z in W['z']:
                p = p.union(box((x - W['boss'][0] / 2, x + W['boss'][0] / 2), Y(yb0, yb1), (z - W['boss'][0] / 2, z + W['boss'][0] / 2)))
                p = p.cut(cq.Workplane('XZ', origin=(0, sg * (HY + 2), 0)).center(x, z).circle(2.75).extrude(sg * 20))                       # d5.5
                hx = cq.Workplane('XZ', origin=(0, sg * (yb0 + W['nut'][1]), 0)).center(x, z).polygon(6, W['nut'][0] / math.cos(math.pi / 6)).extrude(sg * (W['nut'][1] + 1))
                p = p.cut(hx)                                                                                                             # nyloc trap, open inward
            return p
        rp = quarter(X0 + R_REAR, sg * (HY - R_REAR), R_REAR, R_REAR - t, -1, sg, z0, z1)
        zl = SHOE_Z + 10.5
        zt = WZ1 - 5.0       # 2026-12-03 v39 (own-pair scan): lips stop 0.5 under the C2s ring spigot (z WZ1 - 4.5 .. , 3.3..5.3 inside the wrap); were to WZ1 (185..338 mm3 per post)
        rp = rp.union(box((X0 + t, X0 + t + 3), Y(HY - R_REAR - 15, HY - R_REAR + 2), (zl, zt))).union(box((X0 + R_REAR - 2, W['x_rear'] + 7), Y(HY - t - 3, HY - t), (zl, zt)))
        rp = boss(rp, W['x_rear'])
        for z in REAR_TIES['z']:                                             # 2026-12-02: C1a screws, boss on the rear lip, DIN 985 trap open inward (+x)
            yc = sg * REAR_TIES['y']; xb0, xb1 = X0 + t, X0 + t + W['boss'][1]
            rp = rp.union(box((xb0, xb1), (yc - W['boss'][0] / 2, yc + W['boss'][0] / 2), (z - W['boss'][0] / 2, z + W['boss'][0] / 2)))
            rp = rp.cut(cq.Workplane('YZ', origin=(X0 - 2, 0, 0)).center(yc, z).circle(2.75).extrude(20))
            rp = rp.cut(cq.Workplane('YZ', origin=(xb0 + W['boss'][1] - W['nut'][1], 0, 0)).center(yc, z).polygon(6, W['nut'][0] / math.cos(math.pi / 6)).extrude(W['nut'][1] + 1))
        zl = SHOE_Z + 10.5   # 2026-12-03 v38 (own-parts exact scan): the post LIPS (3 mm behind the panels) ran down into the D2 shoe's inner lip (z 294..302): 360 / 240 mm3 per post, static. Lips now start 0.5 above the shoe top (zl); only the 3 mm skin stands in the groove
        out.append((f"C1c rear corner post {'+' if sg > 0 else '-'}Y (grey PETG, 3 segments)", seg_grooves(rp), 'petg_grey'))
        fp = quarter(X1 - R_FRONT, sg * (HY - R_FRONT), R_FRONT, R_FRONT - t, 1, sg, z0, z1)
        fp = fp.union(box((W['x_front'] - 7, X1 - R_FRONT + 2), Y(HY - t - 3, HY - t), (zl, zt)))
        out.append((f"C1d front corner post {'+' if sg > 0 else '-'}Y (grey PETG, 3 segments)", seg_grooves(boss(fp, W['x_front'])), 'petg_grey'))
    return out

def _notch(parts):
    """cut the e-stop notch (z >= ESTOP_HOLE z0) out of the wrap's rear top: the bezel fills it. 2026-12-02 option (d): OFF (ESTOP_BZ wrap_notch False)."""
    if not ESTOP_BZ['wrap_notch']: return list(parts)
    cut = rbox((ESTOP_HOLE['x'][0] - 20, ESTOP_HOLE['x'][1]), ESTOP_HOLE['y'], (ESTOP_HOLE['z0'], 2000), 10.0, '|Z')   # same R10 as the crown notch
    return [(n, p.cut(cut), m) for n, p, m in parts]

def wrap():
    s = None
    for _, p, _ in wrap_parts(): s = p if s is None else s.union(p)
    return s

def rear_bay(inner=False):
    """rear camera bay (2026-11-30 restyle): x xo..CX0+20, y POD y_rear, z pod_z0..CZ1; front vertical edges R10, top front / side edges R20 (the
    crown's top fillet), shelled 2.0 inward with the bottom and the back (inside the crown) open. inner=True: the enclosed air (to clear the crown)."""
    N = NOTCH; xo = CAM_R['lens'][0] - POD['gap'] - POD['t']; ya, yb = POD['y_rear']
    o = box((xo, CX0 + 20.0), (ya, yb), (N['pod_z0'], CZ1)).edges('|Z and <X').fillet(N['bay_r'])
    o = o.edges(cq.selectors.BoxSelector((xo - 1, ya - 1, CZ1 - 0.1), (CX0 + 19.0, yb + 1, CZ1 + 0.1))).fillet(CROWN_FILLET)
    if inner: return o.cut(o.faces('<Z or >X').shell(-(POD['t'] if inner is True else inner)))   # inner=d: the bay volume deeper than d from the outer skin
    return o.faces('<Z or >X').shell(-POD['t'])

def crown():
    o = prism(RRc(), CZ0, CZ1).faces('>Z').edges().fillet(CROWN_FILLET)
    s = o.cut(prism(RRc(T_CROWN), CZ0 - 1, CZ1 - T_CROWN).faces('>Z').edges().fillet(CROWN_FILLET - T_CROWN))
    s = s.cut(ringc(T_GLOW, T_CROWN + 0.01, CZ0 - 1, BAND1))                       # thin the glow band to 1.0 mm
    s = s.union(ringc(T_GLOW, STRIP_IN + CORE_T, BAND1, BAND1 + 3.0))              # shelf over the band
    s = s.union(ringc(STRIP_IN, STRIP_IN + CORE_T, CZ0, BAND1 + 3.0))     # 2026-11-29 review MA-7: from CZ0 (prints bottom-down, no supports)        # core wall (strip on its outer face), no ribs in the band
    s = s.union(prism(RRc(T_GLOW), CZ0, CZ0 + 1.5).cut(prism(RR(X0, X1, HY, R_REAR, R_FRONT, -0.5), CZ0 - 1, CZ0 + 3)))   # overhang underside: closes band to wrap
    # (spigot moved to the separate C2s cap ring, review MA-7 / MA-5)
    # camera openings (2026-11-30 rework, no panes): ONE rounded U-notch per camera, open at the bottom; the black shrouds fill them
    env_ = prism(RRc(0.01), CZ0, CZ1); N = NOTCH
    # rear (2026-11-30 restyle): a BAY grown out of the crown rear, full height pod_z0..CZ1, flush with the crown top, R10 front corners, R20 top
    #   edges like the crown, R6 into the crown rear face; open below; its face is open between the side walls up to z 1308 (U-notch, R8)
    f = CAM_R['face']; xin = CAM_R['lens'][0] + f * POD['gap']; xo = xin + f * POD['t']; ya, yb = POD['y_rear']
    bay = rear_bay(); bay_in = rear_bay(inner=True)
    s = s.cut(bay_in).union(bay)
    s = smooth(s, ((CX0 - 0.1, ya - 0.1, N['pod_z0'] + 0.5), (CX0 + 0.1, yb + 0.1, CZ1 - CROWN_FILLET)), 6.0, 'rear bay to crown R6')
    s = s.cut(xbox((xo - 1.0, xin + 1.0), (ya + POD['t'], yb - POD['t']), N['rear']['z'], N['rear']['r']))   # face U-notch, full inner width
    #   crown fit: nothing of the crown under the rear camera / C2r in plan: shell, band, shelf, core, strip cut below the pod; 2 mm end walls
    s = s.cut(box((xin, CX0 + 20.0), (ya + POD['t'], yb - POD['t']), (CZ0 - 5.0, N['pod_z0'] + 0.01)))
    for y0, y1 in ((ya, ya + POD['t']), (yb - POD['t'], yb)):
        s = s.union(box((CX0, CX0 + 20.0), (y0, y1), (CZ0, N['pod_z0'])).intersect(env_))
    # front: U-notch through the front skin + band; core wall / shelf / underside ring cleared behind it for C2f (and the crown fit)
    nf = N['front']; s = s.cut(xbox(nf['x'], nf['y'], nf['z'], nf['r']))
    s = s.cut(box((CAM_F['lens'][0] + 1.0, CX1 - T_CROWN), (-nf['hy_in'] - 0.4, nf['hy_in'] + 0.4), (CZ0 - 1.0, BAND1 + 3.01)))
    s = s.cut(box((CAM_F['lens'][0] + 1.0, CX1 - T_GLOW), (-nf['hy_in'] - 0.4, nf['hy_in'] + 0.4), (CZ0 - 1.0, CZ0 + 1.51)))   # overhang underside ring
    for sg in (1, -1):                                                              # 4 x d6.0 holes for the handle screws (crown clamped between handle feet and C4 tabs)
        for x, y in CB['screws']: s = s.cut(cq.Workplane('XY').center(x, sg * y).circle(2.75).extrude(30).translate((0, 0, CZ1 - 15)))   # d5.5 (ISO 273 medium, project rule)
    # e-stop opening: vertical prism through the rear-top corner (crown lifts straight off past the fixed bezel)
    s = s.cut(rbox((ESTOP_HOLE['x'][0] - 20, ESTOP_HOLE['x'][1]), ESTOP_HOLE['y'], (ESTOP_HOLE['z0'], CZ1 + 5), 10.0, '|Z'))   # rounded notch (R10 inner corners)
    s = s.cut(box((X1 - PANEL['t'] - 2.5, X1 + 1), (-SLOT_IN - 1, SLOT_IN + 1), (CZ0 - 10, CZ0 - 0.01)))   # C8 top runs up to an even 1.5 shadow line under the crown
    # Wi-Fi (electrical 2026-11-28): two 0.5 mm FPC locating pockets on flat, unribbed inner faces + the printed RF tab with 2 SMA holes
    w = WIFI; yin = CHY - T_CROWN; xin_ = CX1 - T_CROWN
    s = s.cut(box(w['ant1']['x'], (yin - 0.01, yin + w['pocket']), w['ant1']['z']))                 # ANT1, +Y side wall inner face
    s = s.cut(box((xin_ - 0.01, xin_ + w['pocket']), w['ant2']['y'], w['ant2']['z']))               # ANT2, front wall inner face
    # (RF tab removed, review MA-16: the 2 SMA bulkheads are on the +Y C4 up-leg; the FPC antennas get 300 mm U.FL-SMA pigtails)
    # LED feed pocket (15 x 25 cap + JST) at the rear +Y corner, inside the core wall
    s = s.union(box((FEED[0] - 14, FEED[0] + 14), (CHY - STRIP_IN - CORE_T - 18, CHY - STRIP_IN - CORE_T), (BAND1 + 3.0, BAND1 + 6.0)))
    # SMOOTHING (user): soften the outside edges of the rear camera pod, the front camera recess and the e-stop notch
    nf = NOTCH['front']; nr = NOTCH['rear']; xo = CAM_R['lens'][0] - POD['gap'] - POD['t']
    for r_ in (NOTCH['edge'], 1.5, 1.0):                                            # R2 on the outer notch edges (tidy lip)
        n0 = len(SMOOTH_LOG); s = smooth(s, ((CX1 - 0.1, nf['y'][0] - 0.1, CZ0 - 0.1), (CX1 + 0.1, nf['y'][1] + 0.1, nf['z'][1] + 0.1)), r_, f'front notch edge R{r_}')
        if SMOOTH_LOG[-1][2] == 'ok': break
    for r_ in (NOTCH['edge'], 1.5, 1.0):
        s = smooth(s, ((xo - 0.1, nr['y'][0] - 0.1, NOTCH['pod_z0'] - 0.1), (xo + 0.1, nr['y'][1] + 0.1, nr['z'][1] + 0.1)), r_, f'rear notch edge R{r_}')
        if SMOOTH_LOG[-1][2] == 'ok': break
    s = smooth(s, ((ESTOP_HOLE['x'][1] - 1, ESTOP_HOLE['y'][0] - 1, CZ1 - 25), (ESTOP_HOLE['x'][1] + 1, ESTOP_HOLE['y'][1] + 1, CZ1 + 1)), 6.0, 'crown e-stop notch front edge')
    R_ = RING_TIES                                                           # 2026-12-02 DFA S20 (screws rule): C2s ring halves screwed up into the crown
    for x in R_['x']:
        for sg in (1, -1):
            yc = sg * R_['y']; Y0, Y1 = sorted((sg * R_['y_in'], sg * R_['core']))
            s = s.union(box((x - R_['w'] / 2, x + R_['w'] / 2), (Y0, Y1), (CZ0, CZ0 + R_['crown_h'])))
            s = s.cut(cq.Workplane('XY').center(x, yc).circle(R_['hole'] / 2).extrude(R_['crown_h'] + 2).translate((0, 0, CZ0 - 1)))
            n = R_['nut']                                                     # DIN 934 M3 side-entry pocket, open toward the column centre
            s = s.cut(box((x - n['af'] / 2 - 0.1, x + n['af'] / 2 + 0.1), sorted((sg * (R_['y_in'] - 1.0), yc + sg * n['af'] / 2 * 1.16)), (CZ0 + n['z0'], CZ0 + n['z0'] + n['h'] + 0.2)))
    return s

def frustum(cam, length=None):
    """camera view frustum (solid pyramid) for the REQUESTED pose: axis 40 deg below horizontal, half angles h/2, v/2, apex set back so the
    cross-section at the lens front already covers the d14 lens (conservative); used to TRIM the crown and to CHECK every enclosure part."""
    f = cam['face']; th = math.radians(FOV['tilt']); d = np.array([f * math.cos(th), 0.0, -math.sin(th)])
    up = np.array([f * math.sin(th), 0.0, math.cos(th)]); side = np.cross(d, up)
    hv, hh = math.tan(math.radians(FOV['v'] / 2)), math.tan(math.radians(FOV['h'] / 2))
    back = FOV['lens_r'] / hv; apex = np.array([cam['lens'][0], 0.0, cam['lens'][1]]) - back * d; Lz = length or FOV['length']
    c = apex + Lz * d; pts = [apex] + [c + sv * Lz * hh * side + su * Lz * hv * up for sv, su in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    v = [cq.Vector(*map(float, q)) for q in pts]
    faces = [cq.Face.makeFromWires(cq.Wire.makePolygon([v[0], v[i], v[i % 4 + 1]], close=True)) for i in range(1, 5)]
    faces.append(cq.Face.makeFromWires(cq.Wire.makePolygon([v[1], v[2], v[3], v[4]], close=True)))
    return cq.Workplane('XY').add(cq.Solid.makeSolid(cq.Shell.makeShell(faces)))

def frusta():
    """lift-exported frusta (cad/lift/out/fov_*.step) when they exist, else built here from the requested camera poses."""
    out = {}
    for fn in sorted(os.listdir(os.path.join(CAD, 'lift', 'out'))):
        if fn.startswith('fov_') and fn.endswith('.step'): out[fn[:-5]] = cq.importers.importStep(os.path.join(CAD, 'lift', 'out', fn))
    if not out: out = dict(fov_top_front=frustum(CAM_F), fov_top_rear=frustum(CAM_R))
    return out

def lift_cam(which):
    """lift camera frame (cad/lift/fab.py, read only): origin = board BACK centre, xl image horizontal, yl image up, zl view axis."""
    import fab as LF
    return [np.asarray(a, float) for a in LF.cam_frame(which)], [tuple(c) for c in LF.cam_corners(which)]

def window(which):
    """the camera opening for the checks: outer skin plane x, outward sign, target region (y, z) the LOS rays aim at."""
    if which == 'top':
        nf = NOTCH['front']; return dict(x=CX1, f=+1, y=nf['y'], z=(PANEL['z'][1] - VN_D, nf['z'][1]))
    xo = CAM_R['lens'][0] - POD['gap'] - POD['t']; return dict(x=xo, f=-1, y=(POD['y_rear'][0], POD['y_rear'][1]), z=(1250.0, NOTCH['rear']['z'][1]))

def _pyr(apex, d, side, up, th, tv, Lz=400.0):
    c = apex + Lz * d; pts = [apex] + [c + sv * Lz * th * side + su * Lz * tv * up for sv, su in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    v = [cq.Vector(*map(float, q)) for q in pts]
    faces = [cq.Face.makeFromWires(cq.Wire.makePolygon([v[0], v[i], v[i % 4 + 1]], close=True)) for i in range(1, 5)]
    faces.append(cq.Face.makeFromWires(cq.Wire.makePolygon([v[1], v[2], v[3], v[4]], close=True)))
    return cq.Workplane('XY').add(cq.Solid.makeSolid(cq.Shell.makeShell(faces)))

def cam_keepout(which, grow=0.0):
    """what the shroud must leave free round a lift camera: the LIFT's frustum (L.CAMS fov, 110 x 85 front / 130 x 100 rear) opened by fov_da deg
    with its apex fov_back behind the lift apex (lens front + 0.5), the M12 holder (15 sq + 0.5) and the d14 barrel (+0.5)."""
    S = SHROUD; (o, xl, yl, zl), _ = lift_cam(which); v = L.VCAM_BOARD; c = L.CAMS[which]
    wl = v['t'] + v['holder'][2] + v['lens'][1]
    # 2026-11-30 (user: covers block the view): the 'own' VIEW volume (datasheet D bound + 5 deg + 0.5 deg, pupil +-2.5 mm, + 3 mm margin);
    #   was the lift frustum + 1.5 deg from the lens front + 0.5
    (ah, av), g_ = view_angles(which, 'own'); a_ = view_frame(which)[0]
    back = (g_ + grow) / math.sin(min(ah, av))
    ko = _pyr(a_ - back * zl, zl, xl, yl, math.tan(ah), math.tan(av))
    pl = lambda w: cq.Workplane(cq.Plane(origin=tuple(o + w * zl), xDir=tuple(xl), normal=tuple(zl)))
    ko = ko.union(pl(v['t'] - 0.5).rect(S['hole'] + 2 * grow, S['hole'] + 2 * grow).extrude(v['holder'][2] + 1.0 + grow))
    return ko.union(pl(v['t'] + v['holder'][2] - 0.5).circle(v['lens'][0] / 2 + 0.5 + grow).extrude(v['lens'][1] + 2.0 + grow))

def shroud(which):
    """C2f / C2r (2026-11-30, no panes): black PETG lens shroud. It FILLS the space from the camera board front to the skin and fills the U-notch
    (face 1 mm recessed, 0.4 gaps), minus the camera keep-out (lift frustum + fov_da, holder, barrel): seen from outside, the notch shows a
    black face with a funnel to the lens, and nothing of the inside. Back = 2 mm plate on the board FRONT (0.8 relief except 7 mm corner pads),
    clamped by the 3 camera M2 screws (black oxide M2 x 8, heads in d4.5 bores along the view axis). Comes off with the camera unit."""
    S = SHROUD; (o, xl, yl, zl), corners = lift_cam(which); g = S['gap']; rec = S['rec']; t = S['wall']
    pl = cq.Plane(origin=tuple(o + 1.6 * zl), xDir=tuple(xl), normal=tuple(zl))
    if which == 'top':                                           # SOLID FILL (native-Onshape recipe; the slicer hollows it: 3 perimeters, 10 % gyroid)
        nf = NOTCH['front']; Y = (-nf['hy_in'], nf['hy_in']); xf = CX1 - T_CROWN - g; zt = nf['z'][1] + 1.5; Yt = (-S['tower_hy'], S['tower_hy'])
        blk = box((S['wide_x0'], xf), Y, (CZ0, zt)).union(box((S['front_x0'], xf), Yt, (CZ0, S['front_z1'])))   # bottom flush with the crown bottom (no step)
        blk = blk.union(box((X1 + 0.4, CX1 - T_GLOW - g), Y, (CZ0, BAND1 - g)))                                          # behind the 1.0 band skin
        blk = blk.union(box((X1 - PANEL['t'] - 3.4, X1 - PANEL['t'] - 0.4), Y, (PANEL['z'][1] - 13.0, CZ0 + 0.01)))     # lip behind the C8a view notch
        blk = blk.union(box((S['wide_x0'], X1 - PANEL['t'] - 0.4), Y, (CZ0 - 1.5, CZ0 + 0.01)))   # 2026-12-01: 1.5 shelf from the lip back to x 100 under the widened keep-out (LOS: no view down past the lip onto C8b / C4)
        for sg_ in (1, -1): blk = blk.union(box((X1 - PANEL['t'] - 6.4, X1 - PANEL['t'] - 3.4 + 0.01), tuple(sorted((sg_ * (nf['hy_in'] - 3.0), sg_ * (nf['hy_in'] + 4.0)))), (PANEL['z'][1] - VN_D, CZ0 + 0.01)))   # 2026-12-01: lip-end ears behind the 0.4 lip / C2s-ring slit (LOS at 60 deg sideways)
        blk = blk.union(xbox((xf - 0.2, CX1 - rec), (nf['y'][0] + g, nf['y'][1] - g), (CZ0 - 20.0, nf['z'][1] - g), nf['r'] - g).intersect(box((0, 200), (-200, 200), (CZ0, 2000))))   # notch fill
    else:
        f = CAM_R['face']; xin = CAM_R['lens'][0] + f * POD['gap']; xo = xin + f * POD['t']; ya, yb = POD['y_rear']; nr = NOTCH['rear']; z0 = NOTCH['pod_z0']
        cav = box((xin + 0.4 * -f, S['rear_x1']), (ya + POD['t'] + g, yb - POD['t'] - g), (z0, POD['z'][1] - POD['t'] - g))   # in the pod
        blk = cav.intersect(rear_bay(inner=POD['t'] + g).union(box((CX0 + 0.5, 0), (-200, 200), (0, 2000))))                # 0.4 off the bay walls (rounded corners); no block below the bay
        # (the crown slot under the bay is filled by the WHITE plug C2r-w, rear_plug(): flush with the crown face and bottom)
        blk = blk.union(xbox((xo + rec, xin + 0.5), (nr['y'][0] + g, nr['y'][1] - g), (z0 - 10.0, nr['z'][1] - g), nr['r'] - g).intersect(box((-300, 0), (-200, 200), (z0, 2000))).intersect(rear_bay(inner=rec)))   # fills the face notch 1 mm in, bottom flush with the bay
    ko = cam_keepout(which)
    if which == 'top':   # 2026-11-30: below the crown bottom the view volume only grazes the lip / C8a top in the +5 deg MARGIN band (not the nominal
        ko = ko.intersect(box((-500, 500), (-500, 500), (CZ0, 2000)))   # image) at the lift's 40 deg tilt; the lip stays (it hides the C8b / C4 inside): see OPEN_ISSUES 18
    s = blk.intersect(cq.Workplane(pl).rect(900, 900).extrude(500)).cut(ko)
    relief = cq.Workplane(pl).rect(36.0, 36.0).extrude(S['relief'])
    for u in (-1, 1):
        for v in (-1, 1): relief = relief.cut(cq.Workplane(pl).center(u * (19 - S['pad'] / 2), v * (19 - S['pad'] / 2)).rect(S['pad'] + 2, S['pad'] + 2).extrude(S['relief']))
    s = s.cut(relief)
    L_, W_, D_ = S['ear']; m_, z0_, z1_ = S['lock']
    s = s.cut(cq.Workplane(pl).rect(L_, W_).extrude(D_)).cut(cq.Workplane(pl).rect(W_, L_).extrude(D_))      # holder ears, both axes (B1)
    s = s.cut(cq.Workplane(pl).workplane(offset=z0_).rect(S['hole'] + 2 * m_, S['hole'] + 2 * m_).extrude(z1_ - z0_))   # lens-lock screw on any side (B1)
    m2 = S['m2'] if which == 'top' else S['m2_rear']
    for u, v in corners:
        s = s.cut(cq.Workplane(pl).center(u, v).circle(m2 / 2).extrude(S['plate'] + 1))
        s = s.cut(cq.Workplane(pl).workplane(offset=S['plate']).center(u, v).circle(S['bore'] / 2).extrude(300))
    return s


def rear_plug():
    """C2r-w (2026-11-30, coordinator: no black block / steps under the rear bay): WHITE PETG plug in the crown slot under the bay, printed with C2r
    in one AMS two-colour job (one part; no bond). Face 0.4 behind the crown rear face (x CX0 + 0.4), bottom flush with the crown bottom (z CZ0),
    0.4 off the slot end walls; a lip inside the wrap (behind the rear panel, up to the crown bottom) closes the 2.5 shadow gap above the wrap."""
    g = SHROUD['gap']; ya, yb = POD['y_rear']; Y = (ya + POD['t'] + g, yb - POD['t'] - g); x1 = SHROUD['rear_x1']; z0 = NOTCH['pod_z0']
    return box((CX0 + g, x1), Y, (CZ0, z0)).union(box((X0 + T_WRAP + g, x1), Y, (WZ1 - 6.0, CZ0 + 0.01)))

def strip():
    ya, yb = -NOTCH['front']['hy_in'] + 2.0 - 0.4, NOTCH['front']['hy_in'] - 2.0 + 0.4
    yr = POD['y_rear']
    return ringc(STRIP_IN - 1.2, STRIP_IN, CZ0 + 5.5, CZ0 + 5.5 + STRIP_W).cut(box(ESTOP_HOLE['x'], ESTOP_HOLE['y'], (0, 2000))).cut(box((CAM_F['lens'][0], 2000), (ya - 2, yb + 2), (0, 2000))).cut(box((-2000, CX0 + 20.0), (yr[0], ESTOP_HOLE['y'][0]), (0, 2000)))   # + rear camera slot (2026-11-30)   # 2 strips: open at the e-stop notch and the front camera recess

def crown_bracket(sg):
    """C4 (5052 .250, SCS; review 2026-11-29): ONE plate in the cap-flange plane (y 104.75..111.10): foot under the 2 cap-flange M8x22 (open-bottom 9-wide
    slots), up-leg to the crown roof, ONE bend: the crown-top tab bent INWARD to y 74.5 (flange 36.6 >= 34.82) with the 2 handle M5 SCS taps (+-12, 84)
    (6.8 ligament, >= 20 from the bend). The forward arm / C8 panel tab is gone (C8a top is now held by the C2s cap ring). +Y only: 2 x d6.5 for the
    Wi-Fi SMA bulkheads (Amphenol 242201) at (10 / 30, z 1300), review MA-16."""
    y = lambda a, b: (a, b) if sg > 0 else (-b, -a); t = CB['t']; y0, y1 = CB['y_leg']; xa = CB['x_up0']
    s = box(CB['x'], y(y0, y1), CB['z_leg'])                                                                   # foot
    for xs in (-20.0, 20.0): s = s.cut(box((xs - 4.5, xs + 4.5), y(y0 - 1, y1 + 1), (CB['z_leg'][0] - 1, 1194.0)))   # open-bottom d9 slots over the cap-flange M8
    s = s.union(box((xa, CB['x'][1]), y(y0, y1), (CB['z_leg'][0] + 20.0, CB['z_up'])))                       # up-leg (same plate)
    if sg > 0: s = s.cut(box((CB['x'][0] - 1.0, -35.5), y(y0 - 1, y1 + 1), (1220.0, CB['z_leg'][1] + 1.0)))   # 2026-12-05 tier 3: corner notch 4.5 x 4.55 round the lift 5.3c coax_lid_1 leg (x -40..-36, z >= 1220.5), 0.5 clear
    s = s.union(box((xa, CB['x'][1]), y(CB['tab_y0'], y1), (CB['z_up'] - t, CB['z_up'])))                   # crown-top tab, bent inward
    for x, yy in CB['screws']:
        s = s.cut(cq.Workplane('XY').center(x, sg * yy).circle(2.16).extrude(30).translate((0, 0, CB['z_up'] - 20)))   # SCS M5 pre-tap 4.32
    if sg > 0:
        for x, z in CB['rf_m4']: s = s.cut(cq.Workplane('XZ', origin=(0, y1 + 5, 0)).center(x, z).circle(1.705).extrude(20))   # M4 SCS pre-tap 3.41 (C4w)
    return s

def try_chamfer_bore(s, x, y):
    """0.8 mm countersink on the access bore at the grip top (tidy edge); left as is if OCC refuses."""
    try:
        zt = HANDLE['grip_z'] + HANDLE['grip_r']
        c = cq.Workplane('XY').workplane(offset=zt - 0.8).center(x, y).circle(4.0).workplane(offset=0.81).circle(4.8).loft()
        out = s.cut(c); return out if out.val().isValid() else s
    except Exception:
        return s

def handle():
    """H1: ONE printed PETG U, drawn as one rounded 2D profile (feet, legs, grip; R10 outer / R6 inner corners) extruded 44 wide and edge-rounded R3."""
    h = HANDLE; fy0, fy1 = h['foot'][1]; zt = CZ1 + h['foot'][2]; zg = h['grip_z'] + h['grip_r']; zgi = h['grip_z'] - h['grip_r']
    pts = [(-fy1, CZ1), (-fy0, CZ1), (-fy0, zt), (-h['leg'][1][0], zt), (-h['leg'][1][0], zgi), (h['leg'][1][0], zgi), (h['leg'][1][0], zt),
           (fy0, zt), (fy0, CZ1), (fy1, CZ1), (fy1, zg), (-fy1, zg)]
    sk = cq.Sketch().polygon(pts)
    try: sk = sk.vertices().fillet(5.0)
    except Exception: pass
    s = cq.Workplane('YZ').workplane(offset=-22.0).placeSketch(sk).extrude(44.0)
    try: s = s.edges().fillet(3.0)
    except Exception: pass
    for sg in (1, -1):
        for x, y in CB['screws']:
            s = s.cut(cq.Workplane('XY').center(x, sg * y).circle(2.75).extrude(40).translate((0, 0, CZ1 - 5)))       # d5.5 clearance (ISO 273 medium)
            s = s.cut(cq.Workplane('XY').center(x, sg * y).circle(6.2).extrude(10).translate((0, 0, CZ1 + 2.5)))     # counterbore through the foot (2.5 PETG under the head); 2026-12-02 E3: d11 -> d12.4 for the ISO 7380-2 flange (dc max 11.8)
            s = s.cut(cq.Workplane('XY').center(x, sg * y).circle(4.0).extrude(200).translate((0, 0, CZ1 + 12.0)))   # user 2026-11-30: DRIVER ACCESS bore d8 straight down through the grip
    for sg in (1, -1):                                                                                            # (3 mm hex bit on a 1/4 holder, d6.35 + 1.65); the screw is placed from the side
        for x, y in CB['screws']:
            s = try_chamfer_bore(s, x, sg * y)
    return s

def front_panel():
    """C8a: the fixed centre front, 3 mm grey cast acrylic (SendCutSend), x 111..114, |y| <= SLOT_IN (112.25 since 2026-12-02), z 132..1249.5 (top 6 lower over |y| <= 62 for the
    top-front camera view). Review 2026-11-29 MA-2: NO top screws: the top edge is captured by the C2s cap ring (spigot behind, downstand in front);
    2 x M5x12 ISO 7380 + nylon washer at the bottom (z 140, hidden in the dock well) through d5.5 into the C9 up-tab SCS taps."""
    s = box((X1 - PANEL['t'], X1), (-SLOT_IN, SLOT_IN), PANEL['z'])
    z, y = PANEL['screws_bot']
    for sg in (1, -1): s = s.cut(cq.Workplane('YZ').center(sg * y, z).circle(2.75).extrude(20).translate((X1 - 10, 0, 0)))   # d5.5 (ISO 273 medium)
    Zs = C8B_Z                                                                # 2026-12-05 C3: 4 x d4.2 for the C8b Z end screws
    for sg in (1, -1):
        for zz in Zs['z']: s = s.cut(cq.Workplane('YZ').center(sg * c8b_screw_y(), zz).circle(Zs['hole'] / 2).extrude(20).translate((X1 - 10, 0, 0)))
    hy = NOTCH['front']['y'][1]   # 2026-12-01 smoothing audit: the view notch is as wide as the crown U-notch (was |y| 62: a stepped aperture whose grey
    #   notch ends showed through the opening at 50 deg, shroud_check); now one straight bottom edge, the sides continue the crown notch, black lip behind
    s = s.cut(rbox((X1 - PANEL['t'] - 1, X1 + 1), (-hy, hy), (PANEL['z'][1] - VN_D, PANEL['z'][1] + 10), 2.0, '|X'))   # top-front camera view notch
    return s

def c8b_screw_y(): return C8B_Z['web_y'] - C8B_Z['flange'] / 2    # flange centre, |y| 50.7

def front_ribs():
    """C8b (2026-12-05 C3, main: VHB banned): 2 x bent 5052 .080 Z stiffeners (SCS), front flange 20 on the C8a back (x 108.97..111), web 25.4 deep
    at |y| 58.67..60.7, back lip 12 outward (x 85.6..87.63, |y| 58.67..70.67); z 132..1236. 2 x M4x12 ISO 7380-2 per Z at z 145 / 1222 through C8a
    into DIN 985 M4 on the flange back (bench-assembled C8 unit). Was: bought 6063 square tube 1 x 1 x 1/16 in. on VHB 4910."""
    Zs = C8B_Z; t = Zs['t']; x1 = X1 - PANEL['t']; x0 = x1 - 25.4; z0, z1 = PANEL['z'][0], PANEL['z'][1] - 13.5; s = None; wy = Zs['web_y']
    for sg in (1, -1):
        Y = lambda a, b: tuple(sorted((sg * a, sg * b)))
        h = box((x0, x1), Y(wy - t, wy), (z0, z1))                                       # web
        h = h.union(box((x1 - t, x1), Y(wy - Zs['flange'], wy), (z0, z1)))              # front flange (on C8a)
        h = h.union(box((x0, x0 + t), Y(wy - t, wy - t + Zs['lip']), (z0, z1)))         # back lip, the other way (Z)
        for zz in Zs['z']: h = h.cut(cq.Workplane('YZ').center(sg * c8b_screw_y(), zz).circle(Zs['hole'] / 2).extrude(10).translate((x1 - 5, 0, 0)))
        s = h if s is None else s.union(h)
    return s

def foot_bracket(sg):
    """C9 (5052 .250, SCS, fitted once; review 2026-11-29 MA-8): foot on the FRONT end-angle's vertical leg (x 46.35..52.70), clamped under the
    end-angle UPPER T-nut screw (46.35, +-80, z 130.95; lift M8x22) through a CLOSED d9 hole (full head bearing; fit: remove the screw, place C9,
    refit). Foot y 87.5..98 from z 100.5 (flange 41.5 >= 34.82), wing y 68..87.5 from z 120 (above the foot->arm bend zone 100.5..113.2: no relief needed,
    above the lower screw head top 113.4). Arm z 100.5..106.85 (2026-12-01 G12; was 105) and up-tab x 104.65..111 widened to y 87.5..103.5 (16), C8a M5 SCS tap at y 95.5."""
    yy = lambda a, b: (a, b) if sg > 0 else (-b, -a); t = 6.35; xi = X1 - PANEL['t']; ys = 80.0; zs = 130.95; x0 = 46.35; za = 100.5   # 2026-12-01 gauge audit G12: arm 105 -> 100.5 so the d9 hole edge (126.45) is 13.25 >= 12.9 above the foot->arm bend tangent (113.2); lift below tops out at z 61
    s = box((x0, x0 + t), yy(87.5, 98.0), (za, 142.0)).union(box((x0, x0 + t), yy(68.0, 87.5), (120.0, 142.0)))
    s = s.cut(cq.Workplane('YZ').center(sg * ys, zs).circle(4.5).extrude(30).translate((40.0, 0, 0)))                                   # d9.0 closed hole (ISO 273 medium)
    s = s.union(box((x0, 74.0), yy(87.5, 99.0), (za, za + t))).union(box((74.0, xi), yy(87.5, 103.5), (za, za + t))).union(box((xi - t, xi), yy(87.5, 103.5), (za, 150.0)))   # arm + up-tab. 2026-12-02 v36 (K29 scan): arm y <= 99.0 for x < 74 (the lift foot-bracket leg is at y 100..106.35 out to x 70, z 61..121: the 103.5 arm was 526 mm3 inside it); 1.0 to the leg face, 4.0 past its tip
    z, y5 = PANEL['screws_bot']
    s = s.cut(cq.Workplane('YZ').center(sg * y5, z).circle(2.16).extrude(30).translate((xi - 20, 0, 0)))                            # M5 SCS pre-tap 4.32
    return s

RF_BRK = dict(x_up=(40.0, 43.5), y=(111.10, 137.5), z=(1280.0, 1326.0), flange=(20.0, 43.5), t=3.5, holes=((128.0, 1290.0), (128.0, 1316.0)), dhole=(8.0, 7.5))
def rf_bracket():
    """C4w (2026-11-29, packaging spec): printed PETG L-bracket on the +Y C4 up-leg +y face (insulates the coax shields = PC GND from the column
    metal): flange 3.5 on the C4 (x 20..43.5) with 2 x M4x10 ISO 7380 into the C4 taps; upright normal to x at x 40..43.5, y to 137.5 (2026-12-05: was 140, overlapped the crown core wall y 138-140 in plan; 12 to the
    crown wall), carrying 2 x Amphenol RF 132170 SMA jack-jack bulkheads (panel <= 4.3) in D-holes d8.0 / 7.5 flat at (y 128, z 1290 / 1316),
    26 apart (8 mm SMA wrench). Antenna side +x (FPC 150 mm + U.FL-SMA adapter), coax side -x (right-angle plugs, rearward)."""
    b = RF_BRK; y0 = b['y'][0]
    s = box(b['flange'], (y0, y0 + b['t']), b['z']).union(box(b['x_up'], (y0, b['y'][1]), b['z']))
    for x, z in CB['rf_m4']: s = s.cut(cq.Workplane('XZ', origin=(0, y0 + 10, 0)).center(x, z).circle(2.25).extrude(20))   # d4.5 (M4 medium)
    for y, z in b['holes']:
        d = cq.Workplane('YZ', origin=(b['x_up'][0] - 1, 0, 0)).center(y, z).circle(b['dhole'][0] / 2).extrude(10)
        d = d.intersect(box((b['x_up'][0] - 2, b['x_up'][1] + 2), (y - 10, y + 10), (z - b['dhole'][0] / 2, z - b['dhole'][0] / 2 + b['dhole'][1])))   # D-flat
        s = s.cut(d)
    return s

def coax_clips():
    """C10 x2 printed PETG 2-cable saddles on the +Y C4's rear edge (x -40), 1 x M5x12 each into an SCS-tapped hole in C4 (fitted once)."""
    w = WIFI; out = None
    for x, y, z in w['clips']:
        c = rbox((-58.0, -38.0), (y - 6.0, y + 9.0), (z - 6.0, z + 6.0), 2.0, '|Y')
        for xc in w['coax_x']: c = c.cut(cq.Workplane('XZ').center(xc, z).circle(w['coax_d'] / 2 + 0.3).extrude(-40).translate((0, y - 20, 0)))
        out = c if out is None else out.union(c)
    return out

def coax_runs():
    """the two LMR-195 runs (electrical's path, render / clash check only): RF tab -> rearward at y 137 -> in to y 113 behind C4 at x -52 / -46
    -> down to z 1165 -> forward to C7 at x -7 / -1, y 108 -> down C7 to z 275."""
    w = WIFI; r = w['coax_d'] / 2; out = None
    for k, (xd, xt) in enumerate(zip(w['coax_x'], (-7.0, -1.0))):
        zt = RF_BRK['holes'][k][1]                                                  # from the C4w bulkheads (coax side -x), rearward at y 128
        pts = [(RF_BRK['x_up'][0] - 12.0, 128.0, zt), (xd, 128.0, zt), (xd, 113.0, zt), (xd, 113.0, 1165.0), (xt, 113.0, 1165.0), (xt, 108.0, 1165.0), (xt, 108.0, 275.0)]
        for a_, b_ in zip(pts[:-1], pts[1:]):
            a_, b_ = np.array(a_), np.array(b_); L_ = float(np.linalg.norm(b_ - a_))
            if L_ < 1: continue
            seg = cyl_ax(a_, b_ - a_, r, L_); out = seg if out is None else out.union(seg)
    return out

def hook_bar(): return box(HOOK['x'], (-HOOK['hy'], HOOK['hy']), HOOK['z'])

def bezel():
    """grey PETG block filling the crown's e-stop opening (2 mm gap), top = 45 deg panel face through ESTOP_P0 (1.0 mm at the clamp)."""
    x0, x1 = max(ESTOP_HOLE['x'][0], CX0) + 2, ESTOP_HOLE['x'][1] - 2; y0, y1 = ESTOP_HOLE['y'][0] + 2, ESTOP_HOLE['y'][1] - 2
    zf = lambda x: ESTOP_P0[2] + (x - ESTOP_P0[0])                     # 45 deg plane
    bz = ESTOP_BZ; zb = bz['z0']
    prof = [(x0, zb), (x1, zb), (x1, min(zf(x1), CZ1)), (ESTOP_P0[0] + (CZ1 - ESTOP_P0[2]), CZ1), (x0, zf(x0))]
    s = cq.Workplane('XZ').polyline(prof).close().extrude(-(y1 - y0)).translate((0, y0, 0))
    try: s = s.edges('|Z').fillet(8.0)                                    # matches the R10 notch corners (2 mm gap)
    except Exception: pass
    if not bz['wrap_notch']:                                              # option (d) skirt: outside the wrap face only (wrap lifts in z, slides in y: never meets it)
        sk = prism(RR(X0, X1, HY, R_REAR, R_FRONT, -bz['skirt_out']), bz['skirt_z0'], zb + 0.01).cut(prism(RR(X0, X1, HY, R_REAR, R_FRONT, -bz['skirt_gap']), bz['skirt_z0'] - 1, zb + 1))
        s = s.union(sk.intersect(box((X0 - bz['skirt_out'] - 1, ESTOP_HOLE['x'][1]), (y0, y1), (bz['skirt_z0'] - 1, zb + 1))))
    s = s.cut(cyl_ax(ESTOP_P0 - 30 * ESTOP_AX, ESTOP_AX, 11.2, 40))
    if C3['cut_lift']:                                                    # 2026-12-03 (K29): cut by the REAL lift e-stop parts (+0.5): bracket, body, ring, head
        cut = None
        for v in _lift_estop().values():
            for d in ((0, 0, 0), (0.5, 0, 0), (-0.5, 0, 0), (0, 0.5, 0), (0, -0.5, 0), (0, 0, 0.5), (0, 0, -0.5)):
                q = v.translate(cq.Vector(*d)); cut = q if cut is None else cut.fuse(q)
        s = cq.Workplane('XY').add(s.val().cut(cut).clean())
    return s

C3 = dict(cut_lift=True, split_y=70.0, gap=0.3, join=((-108.0, 1271.0), (-69.0, 1307.0)), head_y=88.0, nut_y=(64.2, 66.6), cb_d=6.4, hole=3.4, nut_af=5.5)
#   2026-12-03: C3 cut by the lift's real e-stop parts can not come off in one piece (it wraps the bracket + body), and the e-stop ring nut can not clamp it
#   (lift panel stack 4.75 + 1.0 = 5.75 of 6). So: TWO halves split at the e-stop axis plane y 70 (0.3 gap), each slides on along +-y (exact OCC: 0 at
#   every step), joined by 2 x M3x25 ISO 7380 along y (heads in C3b at y 88 under a d6.4 counterbore from the +y face, DIN 934 in C3a at y 64.2..66.6 in a
#   hex pocket from the -y face). The joined pair is trapped on the bracket; the screwed crown's notch walls (2 mm) back it up. Fitted before the crown.
_LE = None
def _lift_estop():
    """lift rev 5.2y e-stop parts (read-only, built by the lift's own fab.py from params_lift): bracket, body + contact block, ring, head."""
    global _LE
    if _LE is None:
        cwd = os.getcwd(); os.chdir(os.path.join(CAD, 'lift'))
        try:
            import fab as LF
            eb, _ = LF.estop_bracket(); hd, bd, rg = LF.estop_rear_split()
        finally:
            os.chdir(cwd)
        v = lambda x: x.val() if hasattr(x, 'val') else x
        _LE = dict(bracket=v(eb), body=v(bd), ring=v(rg), head=v(hd))
    return _LE

def bezel_halves():
    """C3a (-y of the e-stop axis plane) / C3b (+y), with the 2 M3 join screws' holes, counterbores and nut pockets."""
    c = C3; s = bezel().val(); y0 = c['split_y']
    a = s.intersect(box((-300, 300), (-400, y0 - c['gap'] / 2), (0, 2000)).val()); b = s.intersect(box((-300, 300), (y0 + c['gap'] / 2, 400), (0, 2000)).val())
    A, Bw = cq.Workplane('XY').add(a), cq.Workplane('XY').add(b)
    for x, z in c['join']:
        hole = cq.Workplane('XZ', origin=(0, 200, 0)).center(x, z).circle(c['hole'] / 2).extrude(400)
        A, Bw = A.cut(hole), Bw.cut(hole)
        Bw = Bw.cut(cq.Workplane('XZ', origin=(0, 200, 0)).center(x, z).circle(c['cb_d'] / 2).extrude(200 - c['head_y']))
        A = A.cut(cq.Workplane('XZ', origin=(0, c['nut_y'][1], 0)).center(x, z).polygon(6, c['nut_af'] / math.cos(math.pi / 6)).extrude(c['nut_y'][1] - 0.0))
    return A, Bw

def lower_roller():
    return cq.Workplane('XZ').center(LR['x'], LR['z']).circle(LR['r']).extrude(BLIND_HY).translate((0, 0, 0)).union(
        cq.Workplane('XZ').center(LR['x'], LR['z']).circle(LR['r']).extrude(-BLIND_HY))

def dock_parts():
    """D1 WELL DOCK (agreed with carriage_v2 FINAL: tall collar dives at the bottom stop): walls |y| 179 / rear x -140 under the deck edge,
    floors 131 (to x 182) / 150 (to x 225, over the wheel-module tops) / 222 (over the tyres), front wall to the band dip; a COLLAR (2.5 PETG)
    continues the wrap outline below the deck (|y| <= 147, flush) with the sleeve collar 3 mm outside; nothing else inside |y| 179."""
    d = DOCK; t = d['t']
    zones = [(d['x0'], d['x_n'], FLOOR_Z), (d['x_n'], d['x_deep'], d['mid_z']), (d['x_deep'], d['x1'], d['shallow_z'])]
    outer = inner = None
    for xa, xb, fz in zones:
        o = rbox((xa - t, xb + t), (-d['hy'] - t, d['hy'] + t), (fz - t, d['top']), 14.0 + t); i = rbox((xa, xb), (-d['hy'], d['hy']), (fz, d['top'] + 50), 14.0)
        outer = o if outer is None else outer.union(o); inner = i if inner is None else inner.union(i)
    s = outer.cut(inner)
    shell0 = s                            # (2026-12-02: kept for the service hatch, before the seams / collar)
    s = s.cut(box((d['x1'] - 5, d['x1'] + 5), (-d['hy'] - 5, d['hy'] + 5), (d['front_top'], 400)))          # front wall stops at the band dip
    col_ = prism(RR(X0, X1, HY, R_REAR, R_FRONT), FLOOR_Z - 1, SHOE_Z).cut(prism(RR(X0, X1, HY, R_REAR, R_FRONT, t), FLOOR_Z - 2, SHOE_Z + 1))
    s = s.union(col_.cut(box((X1 - R_FRONT - 1, X1 + 5), (-LIP_Y, LIP_Y), (0, 400))))                    # collar, open at the slots + C8
    hole = prism(RR(X0, X1, HY, R_REAR, R_FRONT, t), FLOOR_Z - 10, FLOOR_Z + 1).union(box((X1 - 20, X1 + 1.0), (-LIP_Y, LIP_Y), (FLOOR_Z - 10, FLOOR_Z + 1)))
    s = s.cut(hole)                       # floor open inside the column outline (C8 + slots run on down)
    # 4 print quarters (split x 128, y 0): even 1.5 shadow seams, each backed by a 2.5 mm lap strip 16 wide (underneath / outside: you never see through)
    xs, gap = 128.0, D1_SEAM
    s = s.cut(box((xs - gap / 2, xs + gap / 2), (-500, 500), (0, 400))).cut(box((-500, 500), (-gap / 2, gap / 2), (0, 400)))
    ylaps = xlaps = None                       # review 2026-11-29 MA-6: 4 separate bodies with explicit lap ownership
    for xa, xb, fz in zones:                   #   y-seam laps -> the +Y quarters; x-seam laps -> the rear quarters
        l = box((xa, min(xb, d['x1'] - 1.0)), (-8, 8), (fz - 2 * t, fz - t)); ylaps = l if ylaps is None else ylaps.union(l)
    ylaps = ylaps.cut(hole)               # 2026-12-02 v36 (K29 scan): the lap strip ran on across the open floor inside the column outline, 2039 mm3 into the lift motor (x 20..80, z 126..128.5)
    ylaps = ylaps.union(box((d['x0'] - 2 * t, d['x0'] - t), (-8, 8), (FLOOR_Z, d['top'] - 5))).union(box((X0 + t, X0 + 2 * t), (-8, 8), (FLOOR_Z, SHOE_Z - 8.5)))   # 2026-12-03 v39: top SHOE_Z - 2 -> - 8.5, under the D2 tongue (z SHOE_Z - 8, 2.6..4.5 in; was 182 mm3); the tongue backs the seam above
    xlaps = box((xs - 8, xs + 8), (-d['hy'], d['hy']), (FLOOR_Z - 2 * t, FLOOR_Z - t))
    for sg in (1, -1):
        xlaps = xlaps.union(box((xs - 8, xs + 8), (d['hy'] + t, d['hy'] + 2 * t) if sg > 0 else (-d['hy'] - 2 * t, -d['hy'] - t), (FLOOR_Z - t, d['top'] - 5)))
    Q = {'RL': ((-500, xs - gap / 2), (gap / 2, 500)), 'RR': ((-500, xs - gap / 2), (-500, -gap / 2)),
         'FL': ((xs + gap / 2, 500), (gap / 2, 500)), 'FR': ((xs + gap / 2, 500), (-500, -gap / 2))}
    out = {}
    for q, (qx, qy) in Q.items():
        b = s.intersect(box(qx, qy, (0, 400)))
        if q in ('RL', 'FL'): b = b.union(ylaps.intersect(box((qx[0] if q == 'FL' else -500, qx[1] if q == 'RL' else 500), (-8, 8), (0, 400))).cut(box((xs - gap / 2, xs + gap / 2), (-9, 9), (0, 400))))
        if q in ('RL', 'RR'): b = b.union(xlaps.intersect(box((xs - 8, xs + 8), qy, (0, 400))))
        out[q] = b
    # 2026-12-03 v39 (own-pair scan, 154 mm3 x 3): the x- and y-seam laps crossed in the square |x - 128| <= 8, |y| <= 8 at the same z. RL now owns
    # that whole square (one piece under both seams: no slit); the other quarters' laps are cut out of it. Fit order RL, RR, FL, FR.
    sq = box((xs - 8, xs + 8), (-8, 8), (FLOOR_Z - 2 * t, FLOOR_Z - t))
    for q in ('RR', 'FL'): out[q] = out[q].cut(sq)
    out['RL'] = out['RL'].cut(box((xs - 8, xs + 8), (-8, 8), (FLOOR_Z - 2 * t - 0.01, FLOOR_Z - t + 0.01))).union(sq)
    # 4 x M8x20 ISO 7380-2 flanged into the base_v2 coupling-nut standoffs; each through a 3 mm floor TAB under the 2.5 floor (stud_top = floor - 5.5), d9
    for x, y in DOCK_SCREWS:
        fz = FLOOR_Z if x < d['x_n'] else d['mid_z'] if x < d['x_deep'] else d['shallow_z']
        for sg in (1, -1):
            q = ('R' if x < xs else 'F') + ('L' if sg > 0 else 'R')
            out[q] = out[q].union(rbox((x - 12, x + 12), (sg * y - 12, sg * y + 12), (fz - t - 3.0, fz - t + 0.01), 4.0))
            out[q] = out[q].cut(cq.Workplane('XY').center(x, sg * y).circle(4.5).extrude(20).translate((0, 0, fz - 12)))
    # 2026-12-02 service hatch: cut the opening out of FL / FR, add the ledges + nut bosses (each quarter takes its own y half)
    H = DOCK_HATCH; (hx0, hx1), hy, L0, L1 = H['x'], H['hy'], H['ledge_in'], H['ledge_out']; mz, sz = d['mid_z'], d['shallow_z']
    cutb = box((hx0, hx1), (-hy, hy), (mz - 3 * t, sz + 2.0))
    led = box((H['rear'][0], d['x_deep']), (-(hy + L1), hy + L1), (mz - 2 * t, mz - t)).cut(box((H['rear'][1], d['x_deep'] + 1), (-(hy - L0), hy - L0), (mz - 3 * t, mz)))
    led = led.union(box((d['x_deep'] + t, hx1 + L1), (-(hy + L1), hy + L1), (sz - 2 * t, sz - t)).cut(box((d['x_deep'], hx1 - H['front_in']), (-(hy - L0), hy - L0), (sz - 3 * t, sz))))
    for (x, y) in H['screws']:
        fz = mz if x < d['x_deep'] else sz; n = H['nut']; zb = fz - 2 * t
        led = led.union(cq.Workplane('XY').center(x, y).circle(n['boss_r']).extrude(n['h'] + n['roof']).translate((0, 0, zb - n['h'] - n['roof'])))
    for (x, y) in H['screws']:
        fz = mz if x < d['x_deep'] else sz; n = H['nut']; zb = fz - 2 * t
        led = led.cut(cq.Workplane('XY').center(x, y).circle(H['hole'] / 2).extrude(30).translate((0, 0, fz - 20)))
        led = led.cut(cq.Workplane('XY').center(x, y).polygon(6, n['af'] / math.cos(math.pi / 6)).extrude(n['h']).translate((0, 0, zb - n['h'] - n['roof'])))
    for q, qy in (('FL', (gap / 2, 500)), ('FR', (-500, -gap / 2))):
        out[q] = out[q].cut(cutb).union(led.intersect(box((xs + gap / 2, 500), qy, (0, 400))))
    out['FL'] = out['FL'].cut(led.intersect(box((xs + gap / 2, 500), (-500, -gap / 2), (0, 400))))   # 2026-12-03 v39: FL's y-seam lap ran into FR's hatch ledge (108 mm3); the ledge backs the seam there
    # 2026-12-05 C2 (main's ruling): D2 -> D1 collar bosses (rear quarters) with a DIN 985 M4 pocket open at the top (the D2 ear caps it)
    T = D2_TIES; b = T['boss']; n = T['nut']
    for sg in (1, -1):
        q = 'RL' if sg > 0 else 'RR'; Y = lambda a, c: tuple(sorted((sg * (HY - a), sg * (HY - c))))
        for x in T['x']:
            bb_ = box((x - T['w'] / 2, x + T['w'] / 2), Y(b['off'][1], b['off'][0] - 0.01), (b['z0'], b['z_step'] + 0.01))
            bb_ = bb_.union(box((x - T['w'] / 2, x + T['w'] / 2), Y(b['off'][1], b['off_up']), (b['z_step'], SHOE_Z)))
            bb_ = bb_.cut(cq.Workplane('XY').center(x, sg * (HY - T['off'])).circle(T['hole'] / 2).extrude(SHOE_Z - b['z0'] + 2).translate((0, 0, b['z0'] - 1)))
            bb_ = bb_.cut(cq.Workplane('XY').center(x, sg * (HY - T['off'])).polygon(6, n['af'] / math.cos(math.pi / 6)).extrude(n['h'] + 1).translate((0, 0, SHOE_Z - n['h'])))
            out[q] = out[q].union(bb_)
    # 2026-12-05 C2: x-seam ties FL -> RL / FR -> RR: nut boss under the rear quarter's lap (pocket open at the lap top), d4.2 through the front floor
    T = D1_TIES; n = T['nut']; zl = FLOOR_Z - t                                 # lap top = front floor underside
    for sg in (1, -1):
        for x, y in T['pts']:
            yy = sg * y; rq, fq = ('RL', 'FL') if sg > 0 else ('RR', 'FR')
            bz0 = zl - n['h'] - T['roof']
            bs = cq.Workplane('XY').center(x, yy).circle(T['boss_r']).extrude(zl - bz0).translate((0, 0, bz0))
            bs = bs.cut(cq.Workplane('XY').center(x, yy).circle(T['hole'] / 2).extrude(20).translate((0, 0, bz0 - 5)))
            bs = bs.cut(cq.Workplane('XY').center(x, yy).polygon(6, n['af'] / math.cos(math.pi / 6)).extrude(n['h'] + 1).translate((0, 0, zl - n['h'])))
            out[rq] = out[rq].union(bs.intersect(box((-500, 500), (-500, 500), (0, zl))))
            out[rq] = out[rq].cut(cq.Workplane('XY').center(x, yy).polygon(6, n['af'] / math.cos(math.pi / 6)).extrude(n['h'] + 1).translate((0, 0, zl - n['h'])))
            out[fq] = out[fq].cut(cq.Workplane('XY').center(x, yy).circle(T['hole'] / 2).extrude(20).translate((0, 0, zl - 5)))
    return out

def dock_hatch():
    """2026-12-02 D1 front-floor service hatch (dark-grey PETG like D1, printed on its side): the D1 shell inside DOCK_HATCH, stepped
    (floor 150 -> riser x 225 -> floor 222), 0.3 gap to D1 all round; 2 x d4.5 for the M4x10 screws."""
    d = DOCK; t = d['t']; H = DOCK_HATCH; g = H['gap']; (hx0, hx1), hy = H['x'], H['hy']
    zones = [(d['x0'], d['x_n'], FLOOR_Z), (d['x_n'], d['x_deep'], d['mid_z']), (d['x_deep'], d['x1'], d['shallow_z'])]
    outer = inner = None
    for xa, xb, fz in zones:
        o = rbox((xa - t, xb + t), (-d['hy'] - t, d['hy'] + t), (fz - t, d['top']), 14.0 + t); i = rbox((xa, xb), (-d['hy'], d['hy']), (fz, d['top'] + 50), 14.0)
        outer = o if outer is None else outer.union(o); inner = i if inner is None else inner.union(i)
    h = outer.cut(inner).intersect(box((hx0 + g, hx1 - g), (-(hy - g), hy - g), (d['mid_z'] - 3 * t, d['shallow_z'] + 2.0)))
    for (x, y) in H['screws']:
        h = h.cut(cq.Workplane('XY').center(x, y).circle(H['hole'] / 2).extrude(30).translate((0, 0, (d['mid_z'] if x < d['x_deep'] else d['shallow_z']) - 20)))
    return h

def dock_quarters():
    """D1 as 4 print bodies: RL / RR (x < 128, print floor-down) and FL / FR (x > 128, print lying on their |y| 179 side wall: floors and risers
    become vertical walls, no supports except the floor tabs; 270 x 166 x 184 fits the H2S)."""
    n = {'RL': 'rear +Y', 'RR': 'rear -Y', 'FL': 'front +Y', 'FR': 'front -Y'}
    return [(n[q], b) for q, b in dock_parts().items()]

def dock():
    """the whole dock (4 quarters as one compound, for checks)."""
    bs = list(dock_parts().values()); w = bs[0]
    for b in bs[1:]: w = w.add(b)
    return cq.Workplane().add(cq.Compound.makeCompound([b.val() for b in bs]))

def shoe():
    """PETG U-shoe on the collar top (deck level): a 2.3 mm groove the wrap's bottom edge stands in, ALL ROUND incl. the front corners, and it
    CAPS the two lip ends (to |y| 128.5): no acrylic edge or corner stands proud of the shoe (user). Outer lip at wrap + 1.5 (sleeve collar 1.5 outside),
    inner lip 1.2 (gusset tails pass 1.8 inside); front face x 88.5 (carriage_v2 keel >= x 90 slides past at 1.5)."""
    o = prism(RR(X0, X1, HY, R_REAR, R_FRONT, -1.5), SHOE_Z, SHOE_Z + 10).cut(prism(RR(X0, X1, HY, R_REAR, R_FRONT, T_WRAP + 1.5), SHOE_Z - 1, SHOE_Z + 11))
    o = o.cut(box((X1 - R_FRONT - 10, X1 + 5), (-(LIP_Y - 1.5), LIP_Y - 1.5), (0, 400)))
    g = prism(RR(X0, X1, HY, R_REAR, R_FRONT, -0.3), SHOE_Z + 2, SHOE_Z + 11).cut(prism(RR(X0, X1, HY, R_REAR, R_FRONT, T_WRAP + 0.3), SHOE_Z, SHOE_Z + 12))
    g = g.cut(box((X1 - R_FRONT - 10, X1 + 5), (-(LIP_Y - 0.3), LIP_Y - 0.3), (0, 400)))
    s = o.cut(g)
    # review 2026-11-29 CR-1: KEYED to D1: a 2 mm tongue hangs 8 mm down inside the D1 collar (collar wall 0..2.5 in from the wrap outline) all round
    tg = prism(RR(X0, X1, HY, R_REAR, R_FRONT, 2.6), SHOE_Z - 8, SHOE_Z + 0.5).cut(prism(RR(X0, X1, HY, R_REAR, R_FRONT, 4.5), SHOE_Z - 9, SHOE_Z + 1))
    s = s.union(tg.cut(box((X1 - R_FRONT - 10, X1 + 5), (-(LIP_Y - 1.5), LIP_Y - 1.5), (0, 400))))
    kw, kh = WRAP_TIES['key']; xm = (X0 + R_REAR + SEAM + X1 - R_FRONT - SEAM) / 2           # MA-5: centring keys in the groove at each panel's mid-width
    s = s.union(box((X0 - 0.3, X0 + T_WRAP + 0.3), (-kw / 2 + 0.2, kw / 2 - 0.2), (SHOE_Z + 2, SHOE_Z + 2 + kh - 0.2)))
    for sg in (1, -1):
        s = s.union(box((xm - kw / 2 + 0.2, xm + kw / 2 - 0.2), tuple(sorted((sg * (HY - T_WRAP - 0.3), sg * (HY + 0.3)))), (SHOE_Z + 2, SHOE_Z + 2 + kh - 0.2)))
    T = D2_TIES; e0, e1, eh = T['ear']                                         # 2026-12-05 C2: ears for the D2 -> D1 M4 ties
    for sg in (1, -1):
        for x in T['x']:
            s = s.union(box((x - T['w'] / 2, x + T['w'] / 2), tuple(sorted((sg * (HY - e1), sg * (HY - e0 + 0.01)))), (SHOE_Z, SHOE_Z + eh)))
            s = s.cut(cq.Workplane('XY').center(x, sg * (HY - T['off'])).circle(T['hole'] / 2).extrude(eh + 2).translate((0, 0, SHOE_Z - 1)))
    return s

# 2026-12-05 covers tier 3, main's rulings on the 2-screw / screws-only rule (VHB banned; lock nuts; nut carriers self-retained; user hole sizes):
#  C1 WRAP_RING: each wrap half is screwed to the C2s ring (so to the crown / handle / lift): 2 x M3x12 ISO 7380 per half, horizontal from OUTSIDE
#     through a ring DOWNSTAND TAB (z 1238.5..1246; v41c: was 1236, 23.1 to the collar top at the top stop < the 25 finger rule) + the C1b side panel (d3.2, z 1242) into a DIN 985 M3 in a SPIGOT BOSS inside the wrap. The nut
#     drops into a slot from the ring top on the bench and is held by gravity, then capped by the crown (self-retained). Service: these 4 screws come
#     out before the crown lifts off. Heads under the crown's +5 side overhang; 25+ above the collar top at the top stop (1213).
WRAP_RING = dict(x=(-40.0, 30.0), z=1242.0, tab_z0=1238.5, w=12.0, hole=3.2, nut=dict(af=5.5, h=4.0, slot=(5.7, 4.4)), boss_in=8.0, L=12.0)
#  C2 D2_TIES: D2 shoe -> D1 collar, 2 x M4x10 ISO 7380-2 vertical (x -40, both sides) through a shoe EAR (z 292..296, inside the wrap, offset 4.5..14)
#     into a DIN 985 M4 dropped into a pocket open at the top of a D1 collar BOSS (rear quarters) before the shoe goes on: the ear caps it.
D2_TIES = dict(x=(-40.0,), off=9.5, w=14.0, ear=(4.5, 14.0, 4.0), boss=dict(off=(2.5, 14.0), off_up=4.6, z0=276.0, z_step=283.5), hole=4.2,
               nut=dict(af=7.2, h=5.2), L=10.0)
#  C2 D1_TIES: D1 front quarters -> rear quarters across the x-seam lap (x 128): 1 x M4x10 ISO 7380-2 per side at (132, +-145), from above through the
#     FL / FR floor into a DIN 985 M4 dropped into a pocket open at the top of the RL / RR lap (fit order RL, RR, then nuts, then FL, FR): self-retained.
#     Each D1 quarter then has 2 screw points (its M8 + one tie).
D1_TIES = dict(pts=((132.0, 145.0),), hole=4.2, nut=dict(af=7.2, h=5.2), boss_r=6.0, roof=1.0, L=10.0)
#  C3 C8B_Z: C8b = 2 x bent 5052 .080 Z stiffeners (SCS, one sheet part each, laser-cut holes; no bought tube, no VHB): front flange 20 on the C8a back,
#     web 25.4 deep (x 85.6..111), back lip 12 the other way (Z, not U: no SCS U rule). Screwed to C8a at both ends only, where no carriage part
#     ever passes in front of C8a (collar front edge z 156..1213 over the stroke): 2 x M4x12 ISO 7380-2 per Z at z 145 / 1222 from the front through
#     C8a (d4.2) + the flange (d4.2) into DIN 985 M4 on the flange back (bench-assembled C8 unit).
C8B_Z = dict(t=2.03, flange=20.0, lip=12.0, web_y=60.7, z=(145.0, 1222.0), hole=4.2, L=12.0)   # v41b: top 1225 -> 1222 (the d9 head grazed the grown top-camera view by 0.03)
RING_TIES = dict(x=(-20.0, 50.0), y=136.0, y_in=132.0, core=140.0, w=10.0, crown_h=11.0, ring_z0=1244.0, hole=3.4,
                 nut=dict(af=5.5, h=2.4, z0=3.0))   # 2026-12-02 DFA S20: 4 x M3x16 ISO 7380 (2 per C2s half) from below, up through ring bosses into DIN 934 M3 in crown bosses (bench, before the crown goes on)
def wrap_ring_feats(s):
    """2026-12-05 C1 (main's ruling): per wrap half 2 x M3x12 ISO 7380 from outside through a downstand TAB + the C1b side panel into a DIN 985 M3
    in a spigot BOSS; the nut drops into a slot open at the ring top (capped by the crown)."""
    R = WRAP_RING; n = R['nut']; yi = HY - T_WRAP - 0.3; zc = R['z']
    for sg in (1, -1):
        for x in R['x']:
            Y = lambda a, b: tuple(sorted((sg * a, sg * b)))
            s = s.union(box((x - R['w'] / 2, x + R['w'] / 2), Y(HY + 0.3, HY + 2.3), (R['tab_z0'], WZ1 - 3.5 + 0.01)))            # tab under the downstand
            s = s.union(box((x - R['w'] / 2, x + R['w'] / 2), Y(yi - R['boss_in'], yi), (R['tab_z0'] - 2.0, CZ0)))                # boss on the spigot
            s = s.cut(cq.Workplane('XZ', origin=(0, sg * (HY + 6.0), 0)).center(x, zc).circle(R['hole'] / 2).extrude(sg * (R['boss_in'] + T_WRAP + 8.0)))   # XZ normal is -y
            ny0 = yi - 1.2 - n['slot'][1]                                                                                          # nut slot: 1.2 wall to the spigot face
            s = s.cut(box((x - n['slot'][0] / 2, x + n['slot'][0] / 2), Y(ny0, yi - 1.2), (zc - n['af'] / math.sqrt(3) - 0.1, CZ0 + 1.0)))
    return s

def wrap_ring_slot_y():
    yi = HY - T_WRAP - 0.3; n = WRAP_RING['nut']; return yi - 1.2 - n['slot'][1], yi - 1.2      # |y| of the nut slot (for the hole audit)

def cap_ring():
    """C2s (review 2026-11-29 MA-7 / MA-5 / MA-2): printed PETG cap ring screwed under the crown (RING_TIES, 2026-12-02; no bond) (the crown now prints bottom-down without supports).
    Inner spigot (inside the wrap, 4.5 deep), flange z 1250.5..1252 over the wrap top (1 mm gap: no vertical clamp) and an outer 2 mm downstand
    (z 1246..1252, 0.3 outside the wrap): captures the wrap AND the C8a tops in and out. Open over the camera notch (|y| <= 62 front) and the e-stop
    notch. Printed flange-down, no supports."""
    z0, z1 = WZ1 - 4.5, CZ0
    spig = prism(RR(X0, X1, HY, R_REAR, R_FRONT, T_WRAP + 0.3), z0, z1).cut(prism(RR(X0, X1, HY, R_REAR, R_FRONT, T_WRAP + 2.3), z0 - 1, z1 + 1))
    fl = prism(RR(X0, X1, HY, R_REAR, R_FRONT, -2.3), WZ1 + 1.0, z1).cut(prism(RR(X0, X1, HY, R_REAR, R_FRONT, T_WRAP + 2.3), WZ1, z1 + 1))
    dn = prism(RR(X0, X1, HY, R_REAR, R_FRONT, -2.3), WZ1 - 3.5, z1).cut(prism(RR(X0, X1, HY, R_REAR, R_FRONT, -0.3), WZ1 - 5, z1 + 1))
    s = spig.union(fl).union(dn)
    s = s.cut(box((X1 - 6.0, X1 + 5), (-NOTCH['front']['hy_in'] - 0.4, NOTCH['front']['hy_in'] + 0.4), (z0 - 1, z1 + 1)))   # front camera U-notch only (2026-11-30: was |y| 62; C2f fills it, 0.4 gap; the spigot closes the rest)
    s = s.cut(rbox((ESTOP_HOLE['x'][0] - 20, ESTOP_HOLE['x'][1]), ESTOP_HOLE['y'], (z0 - 1, z1 + 1), 10.0, '|Z'))  # e-stop notch (bezel)
    s = s.cut(box((X0 - 5.0, X0 + 7.0), (POD['y_rear'][0] + POD['t'], ESTOP_HOLE['y'][0] + 1.0), (z0 - 1, z1 + 1)))   # 2026-11-30: rear camera slot (C2r passes), run on to the e-stop notch (no sliver)
    R_ = RING_TIES                                                           # 2026-12-02 DFA S20: screw bosses on the spigot's inner side
    for x in R_['x']:
        for sg in (1, -1):
            Y0, Y1 = sorted((sg * R_['y_in'], sg * (HY - T_WRAP - 0.3 - 0.01)))
            s = s.union(box((x - R_['w'] / 2, x + R_['w'] / 2), (Y0, Y1), (R_['ring_z0'], z1)))
            s = s.cut(cq.Workplane('XY').center(x, sg * R_['y']).circle(R_['hole'] / 2).extrude(z1 - R_['ring_z0'] + 2).translate((0, 0, R_['ring_z0'] - 1)))
    s = wrap_ring_feats(s)                                                  # 2026-12-05 C1: ring -> wrap M3 tabs / bosses / nut slots
    for y0, y1 in ((-62.0, -NOTCH['front']['hy_in'] - 0.4), (NOTCH['front']['hy_in'] + 0.4, 62.0)):   # 2026-11-30: spigot 2 mm deeper behind the C8a camera-view notch (top 1243.5),
        if y1 - y0 > 0.5: s = s.union(box((X1 - T_WRAP - 2.3, X1 - T_WRAP - 0.3), (y0, y1), (PANEL['z'][1] - VN_D - 0.5, z0 + 0.01)))   # so the notch shows ring / shroud, not the column inside
    return s

def cap_ring_half(sg):
    """C2s is open at the front camera, the rear camera slot and the e-stop notch (2026-11-30): two printed halves, -Y (sg -1) and +Y (sg +1)."""
    r = cap_ring().val(); return cq.Workplane('XY').add([q for q in r.Solids() if (q.Center().y > 0) == (sg > 0)][0])

def trough():
    """C7 cover: printed U-channel open toward the +Y upright, 4 segments (one per lift clip). Side walls snap over the clip-base ends
    (x +-26, 0.2 interference); inner top face y 115.8 (bundle <= 115); a rounded R2 window over each zip tie (tie to y 116.3 at z clip+5.5 +-2.4).
    3.6 mm to the gusset tails (y 121)."""
    t = TROUGH
    s = box(t['x'], t['y'], t['z']).cut(box((-t['x_in'], t['x_in']), (t['y'][0] - 1, 115.8), (t['z'][0] - 1, t['z'][1] + 1)))
    for zc in t['clips']:
        s = s.cut(rbox((-16.0, 16.0), (115.0, 118.5), (zc + 4.5, zc + 10.5), 2.0, '|Y'))   # 2026-12-02 v36 (K29 scan): the lift tie is at clip z + 7.5 +- 2.4 (CABLE_CLIPS2 tunnel_dz), was windowed at + 5.5
        b_ = t['boss'] / 2                                                   # 2026-12-02 DFA H4 (screws rule, snap exception withdrawn): boss down onto the clip base
        zs, h8 = zc + t['scr_dz'], t['m8_head']
        s = s.union(box((t['scr_x'] - b_, t['scr_x'] + b_), (t['clip_face'], 115.9), (zs - b_, zs + b_)))
        s = s.cut(cq.Workplane('XZ', origin=(0, 130.0, 0)).center(t['scr_x'], zs).circle(t['hole'] / 2).extrude(40.0))
        s = s.cut(cq.Workplane('XZ', origin=(0, h8['y_top'], 0)).center(h8['x'], zc + h8['dz']).circle(h8['d'] / 2).extrude(h8['y_top'] - t['clip_face'] + 1.0))   # clip M8 head clearance (0.5 radial, 0.6 over the head top)
    return s

# ------------------------------------------------------------------ 3. MOVING / per-height parts
def upper_roller(bar):
    z = bar + UR['dz']
    return cq.Workplane('XZ').center(UR['x'], z).circle(UR['r']).extrude(BLIND_HY).union(cq.Workplane('XZ').center(UR['x'], z).circle(UR['r']).extrude(-BLIND_HY))
def roller_brackets(bar):
    """v2: 1.6 mm (5052 .063) bent-L end cheeks of the upper roller (|y| <= 129.0: the wrap lips at |y| 130 slide past them when the wrap comes off), OUTSIDE the carriage flanges: on each gusset's outer face (|y| 127.35), x 62..82, behind the blind plane
    and the wrap lips; 2 x M5 horizontal into SCS-tapped holes in the gusset root (x 78, dz -25 / -35). The roller is therefore 254 long = blind width."""
    out = None
    for sg in (1, -1):
        b = box((62.0, 82.0), (L.YF_OUT + L.GUS_T + 0.05, L.YF_OUT + L.GUS_T + 1.65) if sg > 0 else (-L.YF_OUT - L.GUS_T - 1.65, -L.YF_OUT - L.GUS_T - 0.05),
                (bar - 40.0, bar + UR['dz'] + UR['r'] + 3))
        out = b if out is None else out.union(b)
    return out
def upper_blind(bar):
    return box((BLIND_X - BLIND_T, BLIND_X), (-BLIND_HY, BLIND_HY), (bar + UR['dz'], HOOK['z'][1] - 8))
def lower_blind(bar):
    return box((BLIND_X - BLIND_T, BLIND_X), (-BLIND_HY, BLIND_HY), (LR['z'], bar + HEM_DZ))
def hem_bar(bar):
    return box((BLIND_X - 3, BLIND_X), (-BLIND_HY - 1, BLIND_HY + 1), (bar + HEM_DZ - 6, bar + HEM_DZ + 6))

# ------------------------------------------------------------------ 4. lift proxies at the REQUESTED positions (cameras, e-stop)
def camera(cam):
    f = cam['face']; lx, lz = cam['lens']; d = np.array([f * math.cos(math.radians(40)), 0, -math.sin(math.radians(40))])
    p = np.array([lx, 0, lz]); out = cyl_ax(p - 16 * d, d, 7.0, 16.0)
    c = p - 16 * d - 6 * d
    out = out.union(cq.Workplane(cq.Plane(origin=tuple(c), xDir=(0, 1, 0), normal=tuple(d))).rect(15, 15).extrude(6).translate(tuple(0 * d)))
    b = p - 29.6 * d
    out = out.union(cq.Workplane(cq.Plane(origin=tuple(b), xDir=(0, 1, 0), normal=tuple(d))).rect(32, 32).extrude(1.6))
    return out
def estop():
    a = ESTOP_AX; p = ESTOP_P0
    head = cyl_ax(p + 20.5 * a, a, 20.0, 15.0); collar = cyl_ax(p, a, 15.0, 20.5); body = cyl_ax(p - 45 * a, a, 15.0, 45.0)
    plate = cq.Workplane(cq.Plane(origin=tuple(p - 1.0 * a - 4.75 * a), xDir=(0, 1, 0), normal=tuple(a))).rect(60, 60).extrude(4.75)
    return head.union(collar).union(body), plate

def fixed_parts():
    out = [dict(name=n, shape=p, mat=m) for n, p, m in _notch(wrap_parts())] + [
           dict(name='C2 crown (white PETG, glow band)', shape=crown(), mat='petg_white'),
           dict(name='C2s-a crown cap ring -Y half (white PETG, 2 x M3 up into the crown)', shape=cap_ring_half(-1), mat='petg_white'),
           dict(name='C2s-b crown cap ring +Y half (white PETG, 2 x M3 up into the crown)', shape=cap_ring_half(1), mat='petg_white'),
           dict(name='C2f front camera shroud (black PETG lens tunnel)', shape=shroud('top'), mat='black'),
           dict(name='C2r rear camera shroud (black PETG lens tunnel)', shape=shroud('rear'), mat='black'),
           dict(name='C2r-w rear slot plug (white PETG, AMS second colour of C2r)', shape=rear_plug(), mat='petg_white'),
           dict(name='C4 crown bracket / handle leg +Y', shape=crown_bracket(1), mat='alu'),
           dict(name='C4 crown bracket / handle leg -Y', shape=crown_bracket(-1), mat='alu'),
           dict(name='C4w Wi-Fi bulkhead bracket (printed PETG, insulating)', shape=rf_bracket(), mat='petg_grey'),
           dict(name='H1 carry handle (ONE printed PETG part)', shape=handle(), mat='petg_dark'),
           dict(name='C3a e-stop bezel -Y half (grey PETG, 2 x M3x25 to C3b)', shape=bezel_halves()[0], mat='petg_grey'),
           dict(name='C3b e-stop bezel +Y half (grey PETG)', shape=bezel_halves()[1], mat='petg_grey'),
           dict(name='C8a front panel (3 mm grey acrylic)', shape=front_panel(), mat='acrylic_grey'),
           dict(name='C8b front stiffeners x2 (bent 5052 .080 Z, screwed to C8a at both ends)', shape=front_ribs(), mat='alu'),
           dict(name='C9 panel foot bracket +Y (lift side)', shape=foot_bracket(1), mat='alu'),
           dict(name='C9 panel foot bracket -Y (lift side)', shape=foot_bracket(-1), mat='alu'),
           dict(name='D2 wrap shoe', shape=shoe(), mat='petg_grey'),
           dict(name='WIFI coax LMR-195 x2 (electrical, check only)', shape=coax_runs(), mat='black'),
           dict(name='LED COB strips 250 + 350 (12 x 50)', shape=strip(), mat='led')]
    out += [dict(name=f'D1 well dock {q}', shape=sh, mat='petg_grey_dark') for q, sh in dock_quarters()]
    out += [dict(name='D1h dock service hatch (fuse access)', shape=dock_hatch(), mat='petg_grey_dark')]   # 2026-12-02
    return out

def moving_parts(bar):
    return []          # user 2026-11-27: no blinds / rollers / cheeks / hook bars any more (fixed front with open slots)

def strip_length():
    p = np.array(rr(CX0, CX1, CHY, CRR, CRF, STRIP_IN)); p = np.vstack([p, p[:1]])
    p = np.vstack([np.linspace(a, b, max(2, int(np.linalg.norm(b - a)) + 1), endpoint=False) for a, b in zip(p[:-1], p[1:])] + [p[-1:]])   # 1 mm steps
    seg = np.diff(p, axis=0); mid = (p[:-1] + p[1:]) / 2
    ya, yb = -NOTCH['front']['hy_in'] + 2.0 - 0.4, NOTCH['front']['hy_in'] - 2.0 + 0.4
    keep = ~((mid[:, 0] < ESTOP_HOLE['x'][1]) & (mid[:, 1] > ESTOP_HOLE['y'][0]) & (mid[:, 1] < ESTOP_HOLE['y'][1]))   # minus the e-stop notch
    keep &= ~((mid[:, 0] > CAM_F['lens'][0]) & (mid[:, 1] > ya - 2) & (mid[:, 1] < yb + 2))                            # minus the front camera recess
    keep &= ~((mid[:, 0] < CX0 + 20.0) & (mid[:, 1] > POD['y_rear'][0]) & (mid[:, 1] < ESTOP_HOLE['y'][0]))             # minus the rear camera slot (2026-11-30)
    L = np.linalg.norm(seg, axis=1); side = np.where(mid[:, 1] > 0, 1, -1)
    # piece A: +Y side (y > recess top / notch top); piece B: the rest. Return (A, B)
    a = float(np.sum(L[keep & (mid[:, 1] > 0) & ~((mid[:, 0] > 0) & (mid[:, 1] < yb + 2)) & ~((mid[:, 0] < 0) & (mid[:, 1] < ESTOP_HOLE['y'][1]))]))
    return a, float(np.sum(L[keep])) - a

# ---- view volumes (2026-11-30): exact half-space test + solid pyramid, and the opening sizes derived from them
def view_frame(which):
    """(pupil, xl, yl, zl) of a lift camera (cad/lift/fab.py frame): pupil = lens front - pupil_back along the axis."""
    (o, xl, yl, zl), _ = lift_cam(which); v = L.VCAM_BOARD
    return o + (v['t'] + v['holder'][2] + v['lens'][1] - VIEW['pupil_back']) * zl, xl, yl, zl

def view_angles(which, kind):
    r, dg = VIEW['tol'][kind]; c = VIEW[which]
    return [math.radians(q / 2 + VIEW['margin_deg'] + dg) for q in (c['H'], c['V'])], r + VIEW['margin_mm']

def view_clear(X, which, kind):
    """lower bound of the distance from points X to the view volume, minus tol + margin (>= 0: the point is clear)."""
    a, xl, yl, zl = view_frame(which); (ah, av), g = view_angles(which, kind)
    V_ = np.asarray(X, float) - a; h = V_ @ zl; x = V_ @ xl; y = V_ @ yl
    return np.maximum.reduce([x * math.cos(ah) - h * math.sin(ah), -x * math.cos(ah) - h * math.sin(ah),
                              y * math.cos(av) - h * math.sin(av), -y * math.cos(av) - h * math.sin(av), -h]) - g

def view_extent(which, kind, x, y, z, st=0.5):
    """bbox (x0, x1, y0, y1, z0, z1) of the grown view volume inside the box x / y / z (None if it misses the box)."""
    g = np.mgrid[x[0]:x[1] + 1e-9:st, y[0]:y[1] + 1e-9:st, z[0]:z[1] + 1e-9:st].reshape(3, -1).T; m = view_clear(g, which, kind) < 0
    if not m.any(): return None
    p = g[m]; return [float(v) for v in (p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max(), p[:, 2].min(), p[:, 2].max())]

def view_pyr(which, kind, Lz=400.0):
    """solid pyramid containing the grown view volume (apex moved back so every face is offset >= tol + margin)."""
    a, xl, yl, zl = view_frame(which); (ah, av), g = view_angles(which, kind)
    back = g / math.sin(min(ah, av)); return _pyr(a - back * zl, zl, xl, yl, math.tan(ah), math.tan(av), Lz)

def _apply_view():
    """size the camera openings from the 'fixed' view volume (crown skin, crown underside / cap ring, rear bay) at the current lift camera poses."""
    nf = NOTCH['front']; e = view_extent('top', 'fixed', (CX1 - T_CROWN, CX1 + 0.5), (-160, 160), (CZ0, CZ1))
    u = view_extent('top', 'fixed', (CAM_F['lens'][0] + 1.0, CX1 + 0.5), (-160, 160), (CZ0, BAND1 + 3.0))
    if e:
        hy = math.ceil(max(abs(e[2]), e[3], 72.5) + 1.0); zt = math.ceil(max(e[5] + 1.5, 1306.0))   # +1 / +1.5: the R8 top corners
        nf['y'] = (-float(hy), float(hy)); nf['z'] = (nf['z'][0], float(zt))
        nf['hy_in'] = float(max(hy + 1.5, math.ceil(max(abs(u[2]), u[3])) + 0.5 if u else 0.0))
    nr = NOTCH['rear']; xo = CAM_R['lens'][0] - POD['gap'] - POD['t']
    b = view_extent('rear', 'fixed', (xo, CX0), (-160, 160), (NOTCH['pod_z0'], CZ1))
    ycap = ESTOP_HOLE['y'][0] - 2.0                                                                  # bay outer wall stays 2 mm off the e-stop notch
    if b:
        need = max(abs(b[2]), b[3]); w_in = min(max(need + 0.5, nr['y'][1]), ycap - POD['t'])
        POD['y_rear'] = (-(w_in + POD['t']), w_in + POD['t']); nr['y'] = (-w_in, w_in)
        nr['z'] = (nr['z'][0], float(math.ceil(max(b[5] + 1.5, nr['z'][1]))))
        VIEW_LOG['rear'] = dict(bay_inner_needed=need, bay_inner=w_in, capped_by_estop=need + 0.5 > ycap - POD['t'], notch_top=nr['z'][1])
    VIEW_LOG['front'] = dict(notch_y=nf['y'], notch_top=nf['z'][1], hy_in=nf['hy_in'], skin=e, underside=u)

_apply_view()

if __name__ == '__main__':
    import time
    t = time.time()
    for p in fixed_parts() + moving_parts(L.Z_MIN):
        s = p['shape'].val(); bb = s.BoundingBox()
        print(f"{p['name']:50s} valid={s.isValid()} vol={s.Volume() / 1e3:8.1f} cm3 bbox x {bb.xmin:.0f}..{bb.xmax:.0f} y {bb.ymin:.0f}..{bb.ymax:.0f} z {bb.zmin:.0f}..{bb.zmax:.0f}")
    print('strip pieces (A, B) mm', [round(v, 1) for v in strip_length()], '->', STRIP_L, round(time.time() - t), 's')
