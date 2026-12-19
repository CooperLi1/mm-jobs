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
# 7 rev3 handle: Nunchuk in a printed D-guard (frame prints flat, y up: every bending stress below runs ALONG the layers).
#   hand load point in H ~ (x -22, z -100); top beam 12 (y) x 18 (z) (12-08 lightening; was 14 x 22) leaves the J6 hub face at x -141.45 -> lever 119
M = P * 34.5                                   # rev6: hub face at H x -56.5, hand at x -22
row('D-guard top beam at J6 hub (push up / down)', M, None, Zr(12, 18, 4.5), note='rev5 edges R4.5; rev2 row was the grip rear wall (6.7 MPa); rev4 frame 12 x 18 (was 14 x 22)')
row('D-guard top beam at J6 hub (push sideways)', M, None, Zr(18, 12, 4.5), note='sideways push also twists the beam (~3 MPa shear) until J6 lands on its stop')
# cup front half -> bar through the pad (24 wide x ~14 deep), hand ~60 above the pad
M = P * 60.0; row('cup pad into the bottom bar', M, None, Z(24, 14.25), note='fore-aft (worst); sideways 1.3 MPa')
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
