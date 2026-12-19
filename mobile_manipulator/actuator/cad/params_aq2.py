"""AQ2 rev B parameters: machined-metal pancake actuator, CubeMars RO100 Lite KV55 frameless outrunner,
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
RING_OD = 69.4            # rev H: 1.25 mm steel between the root (R31.8) and the Ø2.5 keys at R34.3
POST_R, POST_D = 21.0, 8.0   # turned steel spacer tubes, Ø6 pilots (review r2 #4)

# ---- bought parts
PIN_D, PIN_LEN = 8.0, 30.0                  # hardened ground pin, planets on 2 x HK0810 (8x12x10)
HK = dict(d=8.0, D=12.0, w=10.0)
B6803 = dict(d=17.0, D=26.0, w=7.0)         # 3803-2RS double-row angular contact 17x26x7 (name kept)
CRB = dict(name="RB6013 60x90x13", d=60.0, D=90.0, w=13.0, in_sh=66.0, out_sh=82.5)   # THK shoulder limits <=67 / >=82
DRV = dict(w=40.0, t=1.6, hole_sq=31.0, rot_deg=45.0, comp_h=10.0)   # moteus-r5, MA600 at the centre
MAG_ROTOR = dict(d=6.0, h=2.5)              # the magnet that ships with the r5
MAG_OUT = dict(od=58.0, id=50.0, h=3.5)     # output ring magnet (custom), sensor 0.4 mm off its mid-plane
SENS_OFFSET = 0.4

# ---- housing
SHELL_OD, SHELL_ID = 126.0, 117.0
REAR_OD = 130.0           # rear band + rear-housing rim: room for counterbores at R60.5 (review r2 #11)
EDGE_CH = 1.5
