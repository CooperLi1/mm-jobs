import math
"""Hand-calc strength check of the leader arm, rev1 vs rev2 (rev3: handle rows = Nunchuk D-guard) (pure python, no CAD). python3 strength_check.py -> table + out/strength.json
LOAD CASE (the 'accident'): a person pushes / leans 30 N (about 3 kg) on the grip while the arm is stretched out horizontally
('zero' pose: worst lever) and the loaded joint sits ON ITS STOP. Away from a stop the joints just turn (J2-J4 felt brakes slip at well
under 1 N.m), so a stop is the only way a big moment builds up. Each section takes the full moment of the 30 N about it.
ALLOWABLE: printed PLA / PETG, 25 MPa bending with layers along the stress (beams print flat), 10 MPa for stress ACROSS layers
(interlayer). Layer orientation per row below. Simple beam formulas (Z = b h^2 / 6); good to +-30 %, enough to find weak spots."""
import json, os

P = 30.0                      # N at the grip
ALLOW, ALLOW_X = 25.0, 10.0   # MPa along / across layers
# follower-matched geometry (leader_arm.py): grip point x from J2 = 264 + 245 + 86 + 199.25
X_GRIP = 264 + 245 + 86 + 199.25 - 85          # rev6: grip 85 closer to the wrist
XJ3, XJ5 = 264.0, 264 + 245 + 86.0

def Z(b, h): return b * h * h / 6.0          # mm^3, bending across h
def Zr(b, h, r, corners=4, n=400):
    """rev5: section modulus (bending across h) of a b x h rectangle with r-rounded corners (4, or 2 = one side only), numeric."""
    I = 0.0; dy = h / n
    for i in range(n):
        y = -h / 2 + (i + 0.5) * dy; w = b; e = abs(y) - (h / 2 - r)
        if e > 0:
            cut = r - (r * r - e * e) ** 0.5
            w -= cut * (2 if corners == 4 else 1)
        I += w * y * y * dy
    return I / (h / 2)

rows = []
def row(name, M_Nmm, rev1_Z, rev2_Z, allow=ALLOW, note=''):
    s1 = M_Nmm / rev1_Z if rev1_Z else None; s2 = M_Nmm / rev2_Z
    rows.append(dict(section=name, M_Nm=round(M_Nmm / 1000, 1), rev1_MPa=None if s1 is None else round(s1, 1), rev2_MPa=round(s2, 1),
                     allow_MPa=allow, rev2_ok=s2 <= allow, note=note))

# 1 upper arm at the J2 hub, vertical push, J2 on its stop
M = P * (X_GRIP - 37); row('upper arm root (J2)', M, Z(12, 18), Zr(12, 22, 3.5, 2), note='rev5: r 37 from J2, where the square stop strip ends; edges R3.5 on one side, then the arm swells to 26')
# 2 forearm riser root at J3 (riser vertical, bends in the arm plane)
M = P * (X_GRIP - XJ3); row('forearm riser root (J3)', M, Z(12, 18), Zr(12, 22, 3.5))
# 3 forearm split joint. rev1: butt joint, 2 x M3 at +-4.5 in tension, nut in a printed side slot (pull-out ~500 N each, 9 mm couple)
M = P * (X_GRIP - XJ3 - 70)                  # rev5: the lap starts after the R70 elbow (x 334, was 275)
rows.append(dict(section='forearm split joint', M_Nm=round(M / 1000, 1),
                 rev1_MPa='fails at ~%.0f N on the grip (2 x 500 N nut pull-out x 9 mm couple = %.1f N.m)' % (500 * 2 * 9 / (X_GRIP - XJ3 - 11) / 1, 500 * 2 * 9 / 1000),
                 rev2_MPa=round(M / Zr(6, 30, 3.5, 2), 1), allow_MPa=ALLOW, rev2_ok=M / Zr(6, 30, 3.5, 2) <= ALLOW,
                 note='rev2 half-lap 60 long, each half 6 x 30, 2 x M3x12 40 apart: screw bearing %.0f MPa' % (M / 40.0 / (3 * 6))))
# 4 wrist upright (link4): carries everything from J5 out; lever from the upright to the grip ~ 27 + 199
M = P * (34 + 199.25 - 85); row('wrist upright (link4)', M, Z(12, 6), Zr(12, 14, 3.5), note='rev5 S-curve: 14 at its slimmest, 34 behind J5, edges R3.5')
# 5 wrist neck (J4 -> upright)
M = P * (X_GRIP - XJ3 - 245); row('wrist neck (J4)', M, Z(12, 18), Zr(12, 22, 3.5))
# 6 roll bridge (link5) 22 wide x 13.5 tall
M = P * (199.25 - 85); row('roll bridge (link5)', M, Z(18, 13.5), Z(22, 13.5))
# 7 handle (rev3-6: printed D-guard; rev6b: C-bracket beside the hand, no loop)
# rev6b (no loop): hub stub 12 (y) x 18 (z) along x from the hub face (H x -56.5) to the C at x -24; C-bracket 16 (in plane) x 18 (x)
#   out along +y to 58 (top arm), down the side post, back under the cup. Hand load at H (x -22, y 0, z -100).
#   rev6d: C (18 x 18 now) + foot + cup front are one print, back face (x -33) down: the whole C lies in the layer planes, so bending
#   rows use ALLOW; torsion of a C member puts shear on the layer interfaces (ALLOW_X / 2). Hub part (hub + stub + lap) prints lap face (x -33) down, hub on top,
#   axis up like every other hub (the M8-head press-fit hex stays axis-up; 12-14 review), so the stub runs ACROSS the layers: ALLOW_X.
# rev6g: round d20 neck (hub face -> 14 mm lap), hub part prints lap down: neck runs ACROSS the layers (ALLOW_X; torsion shear ALLOW_X / 2)
Zn, Jn = math.pi * (16.6 ** 4 - 6 ** 4) / (32 * 16.6), math.pi * (16.6 ** 4 - 6 ** 4) / (16 * 16.6)   # rev6h: d16.6 waist, d6 vent bore
M = P * 100.0; row('neck waist d16.6 (push fore-aft), across layers', M, None, Zn, allow=ALLOW_X, note='hand 100 below the J6 axis')
sb, tb = P * 34.5 / Zn, P * 100.0 / Jn
rows.append(dict(section='neck waist d16.6 (push sideways: bending + torsion), across layers', M_Nm=round(P * 0.1, 1), rev1_MPa=None,
                 rev2_MPa=round((sb ** 2 + 3 * tb ** 2) ** 0.5, 1), allow_MPa=ALLOW_X, rev2_ok=(sb ** 2 + 3 * tb ** 2) ** 0.5 <= ALLOW_X and tb <= ALLOW_X / 2,
                 note='sigma %.1f, tau %.1f vs %.1f interlayer (T = P x 100 with J6 on its stop)' % (sb, tb, ALLOW_X / 2)))
tl = P * 100.0 / (0.22 * 18 * 13.4 ** 2)   # rev6h: lap 16 thick, section at the nut slots (16 - 2.6)
rows.append(dict(section='lap plate torsion (push fore-aft), interlayer shear', M_Nm=round(P * 0.1, 1), rev1_MPa=None, rev2_MPa=round(tl, 1), allow_MPa=ALLOW_X / 2,
                 rev2_ok=tl <= ALLOW_X / 2, note='M_y = P x 100 enters the lap at the screws (y 7 / 19), slots cut 2.6 of its 14 x and reaches the neck as torsion in the 18 x 14 lap (review 12-14 #1)'))
M = P * 80.0; row('C side post below the top bend (push fore-aft)', M, None, Zr(18, 18, 4.5), note='bend centre z -20, hand z -100')
M = P * 80.0; row('C side post below the top bend (push sideways)', M, None, Zr(18, 18, 4.5), note='J6 rolls first; this is with J6 on its stop')
M = P * 80.0 * 1.3; row('C top bend R20 (curved beam x 1.3, R/c 2.2)', M, None, Zr(18, 18, 4.5), note='post moment at the bend x curved-beam factor')
M = P * 53.0 * 1.3; row('C bottom bend R20 (push sideways, curved beam x 1.3)', M, None, Zr(18, 18, 4.5), note='hand z -100 vs bottom arm z -153')
sb, tb = P * 38.0 * 1.3 / Zr(18, 18, 4.5), P * 53.0 / (0.208 * 18 ** 3)
rows.append(dict(section='C bottom arm at the bottom bend (push fore-aft: bending + torsion)', M_Nm=round(P * 0.053, 1), rev1_MPa=None,
                 rev2_MPa=round(sb, 1), allow_MPa=ALLOW, rev2_ok=sb <= ALLOW and tb <= ALLOW_X / 2,
                 note='sigma %.1f (M = P x 38 x 1.3, y lever cup -> bend); tau %.1f vs %.1f interlayer (T = P x 53)' % (sb, tb, ALLOW_X / 2)))
M = P * 15.0; row('C bottom arm into the cup foot (fused over x -33..-15)', M, None, Zr(24, 18, 3.0), note='foot and bottom arm overlap along the whole C width; lever to the load x -22 < 15')
M = P * 100.0; row('C top arm at the stub (push sideways)', M, None, Zr(18, 18, 4.5), note='rev6d: the C body prints back face down, so the whole C runs along the layers')
tt = P * 100.0 / (0.208 * 18 ** 3)
rows.append(dict(section='C top arm torsion (push fore-aft), interlayer shear', M_Nm=round(P * 0.1, 1), rev1_MPa=None, rev2_MPa=round(tt, 1), allow_MPa=ALLOW_X / 2,
                 rev2_ok=tt <= ALLOW_X / 2, note='T = P x 100 (load and stub both at y 0: no bending lever; Astra 12-14); shear allow = half the across-layer tensile'))
# rev6i C-body to lap joint: 2 x M3x25 along x at z 0, y 7 / 19 (12 apart), nuts in side-entry slots. The shear key is gone (it stood
# proud of both parts' bed face, Astra 12-15 #14): the screws take the in-plane couple in bearing after the ~0.1 hole clearance closes.
Fpry = P * 100.0 / 7.5 / 2.0
Fsh = P * 100.0 / 12.0 + P / 2.0                 # sideways push at z -100: 3 N.m couple over 12 mm + direct shear
brg = Fsh / (3.0 * 16.0)                         # bearing on the 16 thick lap (screw axis = print z: bearing in the layer plane)
rows.append(dict(section='C-body to lap: M3 nut pull (prying) / screw shear + bearing (sideways)', M_Nm=round(P * 0.1, 1), rev1_MPa=None, rev2_MPa=round(brg, 1), allow_MPa=ALLOW,
                 rev2_ok=Fpry <= 500.0 / 2 and Fsh <= 1800.0 / 2 and brg <= ALLOW,
                 note='%.0f N pull per screw (fulcrum at the filleted edge, lever 7.5) vs 500 N SF 2; %.0f N shear per screw vs M3 A2 ~1.8 kN SF 2; bearing %.1f MPa on the lap' % (Fpry, Fsh, brg)))
# 12-15 Astra #1: SIDEWAYS push, arm stretched out, J1 ON ITS STOP: the links bend across their 12 wide hub plane (weak way)
M = P * (X_GRIP - 37); row('upper arm root (J2), SIDEWAYS, J1 on its stop', M, None, Zr(22, 12, 3.5, 2), note='12-15 Astra #1; layers along the stress (flat print). ACCEPTED by user 12-15 for pair #1: 30 N sideways proof test on the printed arm before use')
M = P * (X_GRIP - XJ3); row('forearm riser root (J3), SIDEWAYS, J1 on its stop', M, None, Zr(22, 12, 3.5), note='ACCEPTED by user 12-15 (proof test)')
# cup front half -> bar through the pad (24 wide x ~14 deep), hand ~60 above the pad
M = P * 60.0; row('cup pad into the cup foot (across layers in the C-body print)', M, None, Z(24, 14.25), allow=ALLOW_X, note='fore-aft (worst); sideways 1.3 MPa')
rows.append(dict(section='Nunchuk retention (pull out of the cup)', M_Nm=None, rev1_MPa=None, rev2_MPa=None, allow_MPa=None, rev2_ok=True,
                 note='friction only: 2 x M3x20 clamp ~150 N each (conservative in PLA) x 2 faces x mu 0.3 = ~180 N >> 30 N. Push-in is on the cup floor'))
# 8 stop lugs: J2 on its stop, torque P * X_GRIP; contact centroid r ~ 20 (rev2 flat face) / 16 (rev1 peg)
T = P * X_GRIP
F1, F2 = T / 16.2, T / 20.0
rows.append(dict(section='stop lug (J2, worst)', M_Nm=round(T / 1000, 1),
                 rev1_MPa=round(F1 * (11.6 / 2) / Z(4.0, 4.5), 0), rev2_MPa=round(F2 / (11.8 * 12.0), 1), allow_MPa=ALLOW_X,
                 rev2_ok=F2 / (11.8 * 12.0) <= ALLOW_X,
                 note='rev1 4 x 4.5 peg 11.6 tall (bending); rev2 12 wide flat-faced block on a d64 flange, 3.8 tall: shear on ~140 mm2 root, across layers'))
# 9 J1 / J6 stop tab on the hub: tangential load at r ~16.5, root at r 12
T = P * X_GRIP; F = T / 16.5
row('stop tab (J1 / J6 hub)', F * 4.0, Z(12, 6), Z(12, 12), note='tab 6 -> 12 wide (12 tall); bends in the layer plane (hub prints flat)')
# 10 base walls under J1 torsion (J1 on its stop, sideways push): 2 walls at y +-22.5 share it, fixed-fixed between foot and housing
T = P * X_GRIP; F = T / 45.0; Mw = F * 73 / 2
rows.append(dict(section='base walls (J1 torsion)', M_Nm=round(Mw / 1000, 1), rev1_MPa=round(Mw / Z(3.5, 28), 1),
                 rev2_MPa=round(F * 35 / 2 / Z(7, 28), 1), allow_MPa=ALLOW, rev2_ok=F * 35 / 2 / Z(7, 28) <= ALLOW,
                 note='walls 3.5 -> 7 + ribs to x +-46 (free wall height above the ribs ~35)'))

w = max(len(r['section']) for r in rows)
print('30 N on the grip, arm stretched, joint on its stop. Stress in MPa (allowable 25 along layers / 10 across).')
print('%-*s %7s %9s %9s %6s' % (w, 'section', 'M N.m', 'rev1', 'rev2', 'ok?'))
for r in rows:
    r1 = r['rev1_MPa'] if not isinstance(r['rev1_MPa'], str) else 'see note'
    r1 = '-' if r1 is None else r1
    print('%-*s %7s %9s %9s %6s  %s' % (w, r['section'], r['M_Nm'], r1, r['rev2_MPa'], 'yes' if r['rev2_ok'] else 'NO', r['note'] if not isinstance(r['rev1_MPa'], str) else r['rev1_MPa']))
json.dump(dict(load_N=P, allow=dict(along=ALLOW, across=ALLOW_X), rows=rows),
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'strength.json'), 'w'), indent=1)
