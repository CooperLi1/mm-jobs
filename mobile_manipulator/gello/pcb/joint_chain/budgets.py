"""GELLO r1 design calculations. Inputs marked [E] in DESIGN.md, not measured."""
from math import dist, exp, hypot

# Axis frames from leader_arm.py, S=1, q=0. Reversing module x for the right
# arm is equivalent for lengths to swapping IN and OUT before global mirroring.
# The centre of the vertical header mouth is 4.05 above the back [E].
def mouth(joint, x):
    d, y = 30.50 - 1.50 + 4.05, -5.7 - 0.375
    return [
        (x, -y, 40-d),
        (-y, -25.8-d, 162.2+x),
        (264-y, -9.6-d, 162.2+x),
        (509+y, 25.8+d, 292.2+x),
        (595+x, y, 344.5+d),
        (621-d, y, 292.2+x),
    ][joint]


lengths = [300, 300, 400, 500, 300, 200, 100]
for i in range(5):
    spans = [dist(mouth(i, x), mouth(i+1, -x)) for x in (6, -6)]
    print(f'J{i+1} to J{i+2} straight L/R [E] {spans[0]:.1f}/{spans[1]:.1f} mm, trial {lengths[i+1]} mm')

# Analytic integral of the transverse surface charge model, gello_calcs.py.
def field(z):
    def term(h):
        return h / hypot(3, h)
    return 1200 / 4 * (term(z + 2.5) - term(z))


for z in (2, 2.6, 3, 3.2):
    print(f'field [E] z={z} mm, {field(z):.1f} mT')

# Use an entire SCL transaction continuously low as an upper bound on droop.
# Per-step dwell is idle high, followed by one low, then a high for enough
# time to cross the upper threshold before the next assignment transaction.
for tau in (0.65, 1.3):  # ms
    floor = (1-exp(-5/tau))*exp(-0.15/tau)
    low = exp(-8/tau)
    print(f'advance RC [E] tau={tau} ms, pre-step min={floor:.4f}, step low={low:.5f} V/Vcc')
    assert floor > 0.75 and low < 0.1

for hops in ([300]*7, lengths):
    # Reserve 6 mA of extra line current, all treated as far-end load.
    drop = sum((2 * 0.25 * mm/1000 + 4*0.050 + 0.10) * ((7-i)*8+6)
               for i, mm in enumerate(hops))
    cap = sum(hops)/1000 * 90 + 7*15 + 25
    print(f'{sum(hops)} mm [E] drop {drop:.2f} mV, remote {3.10-drop/1000:.3f} V, '
          f'SDA {cap:.0f} pF, tr {0.8473*cap:.1f} ns at 1k')
    assert drop < 150 and 0.8473*cap < 300
for clocks in (45, 63):
    elapsed = 7 * (clocks / 0.35 + 12)
    print(f'{clocks} clocks per sensor [E] lockstep pair {elapsed:.0f} us, slack {2000-elapsed:.0f} us')
    assert elapsed < 2000
