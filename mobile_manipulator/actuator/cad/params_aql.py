"""AQL rev A parameters (copied from AQ2 rev H, then lightened). Original header: AQ2 rev B parameters: machined-metal pancake actuator, CubeMars RO100 Lite KV55 frameless outrunner,
one planetary stage nested inside the stator (Mini Cheetah layout), 9:1. Units mm. [E] = estimate.
Rev B applies Codex review r1 (review/aq2_r1.md): floating sun, rotor on its own bearing pair, carrier posts,
RB6013, ring drive lugs, registers, real wire route, full 28 mm rotor envelope, 10/35/80 m0.8 gears.

Z axis: output toward +Z. Z = 0 is the stator's rear face. Phase leads leave the stator's FRONT end turns.
Motor geometry: CubeMars 2D drawing reference/ro100_lite/ro100_lite_2d.pdf (read 2026-12-18).
"""
# ---- motor: RO100 Lite KV55 (drawing)
ST_BORE = 78.0            # stator bore ±0.06, 2 x R1 key notches
ST_LAM_OD = 98.0
ST_WIND_ID = 80.0
ST_Z = (0.0, 27.5)        # end turns 3.5 rear / 4 front max
ST_LAM_Z = (3.5, 23.5)
RO_OD, RO_ID = 108.3, 100.0
RO_Z = (-1.0, 27.0)       # full 28 mm back-iron envelope (review r1 #1); 0.5 mm behind the stack centre [E: check on the part]

# ---- gear stage (calc/aq2_sizing.py rev B)
M, ZS, ZP, ZR, N = 0.8, 12, 33, 78, 3        # rev H: 7.5:1 (Codex r8): 60 N.m LPSTC 1208 MPa at Kg 1.5
XS, XP = 0.50, -0.50
SUN_TIP_R, RING_TIP_R = 5.96, 30.40
FACE = 20.0
A = M * (ZS + ZP) / 2     # 18.0
RATIO = 1 + ZR / ZS
BL = 0.02
P_Z = (3.7, 24.0)         # planets 20.3 wide (needle cups recessed 0.15), 0.15 end float
RING_Z = (3.5, 24.5)      # ring teeth (steel insert Ø70 OD, Z 3.0..25.0)
RING_OD = 68.0            # AQL: 2.2 mm backing; bonded + 3 x Ø2 seam keys at R34.2 (Codex aql_c1 5.4)
POST_R, POST_D = 21.0, 10.5  # rev H: integral 7075 posts on the rear bridge, Ø6 pilots

# ---- bought parts
PIN_D, PIN_LEN = 8.0, 30.0                  # hardened ground pin, planets on 2 x HK0810 (8x12x10)
HK = dict(d=8.0, D=12.0, w=10.0)
B6803 = dict(d=17.0, D=26.0, w=7.0)         # 3803-2RS double-row angular contact 17x26x7 (name kept)
CRB = dict(name="RA8008 80x96x8", d=80.0, D=96.0, w=8.0, in_sh=83.3, out_sh=92.0)     # THK RA8008: C0 11.3 kN, 110 g, pitch Ø87, shaft shoulder <=83.5, housing >=90.5 (aql_r1)
DRV = dict(w=40.0, t=1.6, hole_sq=31.0, rot_deg=45.0, comp_h=10.0)   # moteus-r5, MA600 at the centre
MAG_ROTOR = dict(d=6.0, h=2.5)              # the magnet that ships with the r5
MAG_OUT = dict(od=58.0, id=50.0, h=3.5)     # output ring magnet (custom), sensor 0.4 mm off its mid-plane
SENS_OFFSET = 0.4

# ---- housing
SHELL_OD, SHELL_ID = 122.0, 119.4     # AQL: 1.3 mm drum
REAR_OD = 122.0           # rear band + rear-housing rim: room for counterbores at R60.5 (review r2 #11)
EDGE_CH = 1.5
