"""GELLO r2 estimates. See DESIGN.md for assumptions and bench gates."""
from math import hypot

# Integral of the transverse surface charge model, gello_calcs.py.
def field(z):
    def term(h):
        return h / hypot(3, h)
    return 1200 / 4 * (term(z + 2.5) - term(z))


# rev6j lid bosses already put the board back at 29.0 mm. TI Fig. 6-2
# measures Hall depth from the package top toward the PCB.
gap = 29.0 - 1.60 - 23.70 - 1.10 + 0.73
print(f'[E] rev6j, no spacer, magnet to Hall {gap:.2f} mm, {field(gap):.1f} mT')
assert 40 <= field(gap) <= 55
print(f'[E] DO NOT add 1.5 mm spacer: {gap-1.5:.2f} mm, {field(gap-1.5):.1f} mT exceeds ±80 mT')
assert field(gap-1.5) > 80

# Full-arm trial lengths from r1, with an optional 100 mm service lead.
for count in (6, 7):
    hops = [300, 300, 400, 500, 300, 200, 100][:count]
    drop = sum((2 * 0.25 * mm/1000 + 4*0.050 + 0.10) * ((count-i)*8+6)
               for i, mm in enumerate(hops))
    cap = sum(hops)/1000 * 90 + count*15 + 25
    elapsed = count * (63 / 0.35 + 12)
    print(f'{count} nodes [E] {sum(hops)} mm, {count*8+6} mA, drop {drop:.2f} mV, '
          f'remote {3.10-drop/1000:.3f} V at 3.10 V, SDA {cap:.0f} pF, '
          f'passive rise {0.8473*2.2*cap:.1f} ns at 2k2, '
          f'paired reads {elapsed:.0f} us, slack {2000-elapsed:.0f} us')
    assert elapsed < 2000
assert (3.465 - 0.4) / (2.2 * 0.99) < 2  # static mA only

passives = 4*0.0051 + 0.0087 + 0.0016 + 0.0017
parts = 2.9170 + 0.3819 + 0.15 + 0.30 + 2*0.35 + passives
for qty, fab in [(15, 0.75), (100, 0.37)]:
    fixed = 9.71 + 5*3
    print(f'{qty} boards [E] USD {parts:.4f} parts, {fixed/qty:.2f} overhead, '
          f'{fab:.2f} fab + placement, {parts + fixed/qty + fab:.2f} each')
