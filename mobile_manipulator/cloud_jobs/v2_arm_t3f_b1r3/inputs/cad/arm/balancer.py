"""J2 gravity balancer, rev 7.1: ONE stock extension spring on the cheek side of the arm, hooked on two screw posts (user 2026-11-26).
 post A  fixed on the T2 cheek (through cheek + doubler CD), radius BAL['a'] from J2 at BAL['alpha'] deg (above and behind the axis)
 post B  on the upper arm's inboard wall, on the link axis, in a SLOT: under tension it seats at the slot end nearest J2 (BAL['b']);
         when the two posts come closer than the spring's free length the post just slides outward, so the spring goes SLACK (zero
         force) for every q2 above about 45 deg, including the park pose. No cord, pulley, arbor or cassette.
Spring: Century Spring 81047CS (music wire, 5.5 in long, 1.0 in OD, .148 in wire, rate 44 lb/in, initial tension 10 lb, suggested max
deflection 2.4 in, suggested max load 114 lbf, full loops) -- data read from mwcomponents.com/shop/81047cs on 2026-11-26.
RULE (user, rev 7.1b): the spring may balance gravity fully, but the UNPOWERED arm must never spring up in any pose (park included).
With +-10 % on rate and initial tension: 1.1 x spring moment <= the smallest gravity moment over all allowed elbow / wrist angles
(research/arm_spring/ext_envelope.json), i.e. nominal ratio <= 0.909, and slack wherever gravity can be zero or reversed (spring_opt.py)."""
import math
LB, IN = 4.4482, 25.4
# rev 7.1h (user: STRONGER spring OK incl. its width): Century Spring 81179CS, music wire, 5.5 in long, 1.75 in OD, .207 in wire, 63 lb/in,
# initial tension 15 lb, suggested max load 174 lbf, max deflection 2.5 in, full loops (mwcomponents.com/shop/81179cs, read 2026-11-27).
# Chosen from the 1.75 in OD family (81178..81185) by spring_opt.py: largest lift under the 1.1 x spring <= gravity rule.
BAL = dict(part='Century Spring 81179CS', L_free=5.5 * IN, od=1.75 * IN, wire=0.207 * IN, k=63 * LB / IN, Fi=15 * LB, Fmax=174 * LB, defl_max=2.5 * IN,
           pin_d=16.0,            # steel sleeve d16 on each post, inside the spring's loops (loop ID ~33.9)
           a=56.0, alpha=122.0,   # post A on the cheek: radius, angle  [spring_opt.py: lift 17.45 N.m at q2 0, worst ratio 0.890, Fmax 618 N]
           b=124.0,               # post B seat: distance from J2 along the upper-arm axis (inner end of the slot)
           lane=4.5,              # gap between the wall / cheek outer face and the spring body
           mass_spring=0.335, mass_hw=0.150)
BAL['Le'] = BAL['L_free'] - BAL['pin_d']           # post-centre distance at which the spring starts to pull ("Length" taken as inside the loops: MEASURE on receipt)
BAL['slot_end'] = BAL['Le'] + BAL['a'] + 2.5       # outer end of the slot (posts in line with J2: shortest distance) + 2.5 spare
def geo(q2):
    """(post distance if B stayed on its seat, moment arm mm [+ = lifts], B position along the arm now, slack mm)"""
    a, b = BAL['a'], BAL['b']; d = math.radians(BAL['alpha'] - q2); L = math.sqrt(a * a + b * b - 2 * a * b * math.cos(d))
    if L >= BAL['Le']: return L, a * b * math.sin(d) / L, b, 0.0
    xb = a * math.cos(d) + math.sqrt(max(BAL['Le'] ** 2 - (a * math.sin(d)) ** 2, 0.0))       # slid outward: distance stays Le, no force
    return L, 0.0, xb, BAL['Le'] - L
def force(q2):
    L, arm, xb, sl = geo(q2); x = L - BAL['Le']
    return BAL['Fi'] + BAL['k'] * x if x > 0 else 0.0
def torque(q2):
    """spring torque about J2 (N.m), + = lifts the arm (toward +q2). Zero when slack."""
    L, arm, xb, sl = geo(q2); return force(q2) * arm / 1000.0
if __name__ == '__main__':
    for q in (-25, -15, 0, 15, 30, 40, 45, 60, 90, 118, 150, 186):
        L, arm, xb, sl = geo(q); print(f'q2 {q:4d}: posts {L:6.1f} mm, B at {xb:6.1f}, slack {sl:5.1f}, force {force(q):6.1f} N ({force(q) / BAL["Fmax"]:.2f} of max), lift {torque(q):5.2f} N.m')
    print('slot', BAL['b'], '..', round(BAL['slot_end'], 1), ' max deflection used', round(geo(-25)[0] - BAL['Le'], 1), 'of', round(BAL['defl_max'], 1))
