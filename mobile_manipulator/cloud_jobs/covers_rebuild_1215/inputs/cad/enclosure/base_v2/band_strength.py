"""2026-12-06 band material check (hand calc, plate theory): side wall panel between the plate hook (z 51) and the 45 deg web foot (z 237),
183 mm tall, ~250 mm between corner arcs, wall 3.0; 100 N palm push on a ~50 mm patch, edges between simply supported and clamped.
Roark: centre deflection w = alpha * P * b^2 / D, D = E t^3 / (12 (1 - nu^2)); stress sigma = beta * P / t^2 (patch r0 25 mm)."""
import math
b, t, P = 183.0, 3.0, 100.0
mats = {'eSUN TPU-LW foamed (flex mod 113 MPa unfoamed /1.2^2 foaming)': (113 / 1.44, 0.45),
        'eSUN TPU-LW unfoamed (113 MPa)': (113.0, 0.45),
        'solid TPU 95A (Bambu TPU 95A HF, ~ 30-60 MPa; take 60)': (60.0, 0.45),
        'PETG printed (E ~1700 MPa, along layers)': (1700.0, 0.38)}
alpha = dict(clamped=0.0068, simple=0.0151)        # a/b ~1.37 (Roark table 11.4: 1.4 -> clamped 0.0069 / simply supported 0.0150)
for n, (E, nu) in mats.items():
    D = E * t ** 3 / (12 * (1 - nu ** 2))
    print('%-64s D %8.0f N.mm  w(100 N) clamped %7.1f mm  simple %7.1f mm' % (n, D, alpha['clamped'] * P * b * b / D, alpha['simple'] * P * b * b / D))
beta = 0.9   # patch r0 25 mm on b 183, simply supported, nu 0.38 (Roark 11.4 case 1b, ~0.9)
print('PETG bending stress at 100 N: %.1f MPa (printed PETG ~45 MPa in-layer, ~25 across layers -> SF %.1f / %.1f)' % (beta * P / t ** 2, 45 / (beta * P / t ** 2), 25 / (beta * P / t ** 2)))
print('PETG at a 300 N kick on the wall: %.1f MPa' % (beta * 300 / t ** 2))
# M4 clamp on PETG: nut face on the shelf underside (DIN 934 M4: AF 7, bearing ~ hex area - d4.2 hole), torque 0.8 N.m, K 0.2
A = 6 * (7 / math.sqrt(3)) ** 2 * math.sqrt(3) / 4 - math.pi * 2.1 ** 2; F = 0.8 / (0.2 * 0.004)
print('M4 0.8 N.m: preload %.0f N, nut face %.1f mm2 -> %.0f MPa on PETG (compressive yield ~55 MPa; creep only lowers preload, joint stays captured)' % (F, A, F / A))
# M8 shelf screws now clamp the PETG shelf onto the stud top (coupling nut AF 13 or printed spacer): 4 N.m
A8 = 6 * (13 / math.sqrt(3)) ** 2 * math.sqrt(3) / 4 - math.pi * 4.25 ** 2; F8 = 4.0 / (0.2 * 0.008)
print('M8 4 N.m: preload %.0f N on the stud-top annulus %.0f mm2 -> %.0f MPa' % (F8, A8, F8 / A8))
