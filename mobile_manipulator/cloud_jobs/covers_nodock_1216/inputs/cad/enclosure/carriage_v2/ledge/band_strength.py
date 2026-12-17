"""2026-12-06 E-BAND2 check for the carriage band BL / BR (3 mm wall). 100 N palm push (80 mm wide) on the front wall at mid-height.
Wall spans from the TI / bead ledge (top, dz ~14.5) down to the seam (dz -55.88). Two edge cases: (a) both edges held (simply supported strip),
(b) bottom edge free inward (it only rests on the keel / wing top: today's case) = cantilever from the ledge. Moduli: foaming TPU-LW ~113 MPa unfoamed / 1.44
foamed (base band_strength.py, LESSONS E-BAND2), PETG 2000 MPa."""
F, b, t = 100.0, 80.0, 3.0; L = 14.5 + 55.88; I = b * t ** 3 / 12.0
for nm, E in (('TPU-LW foamed', 113.0 / 1.44), ('TPU-LW solid', 113.0), ('PETG', 2000.0)):
    ss = F * L ** 3 / (48 * E * I); cant = F * L ** 3 / (3 * E * I)
    print(f'{nm:15s} E {E:7.1f}: simply supported {ss:7.1f} mm   cantilever {cant:8.1f} mm   (span {L:.1f}, gap behind the front wall to the Pi / boards ~ 20-60)')
