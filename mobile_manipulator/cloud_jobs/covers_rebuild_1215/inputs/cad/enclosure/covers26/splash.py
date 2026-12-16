"""Splash / dust fixes (SPLASH_DUST_AUDIT.md, 12-12): free-area table per vent field against electrical's floors, and straight drip rays through the louvers.
usage: splash.py [--no-rays]   (numpy only; about a minute)"""
import sys, math, numpy as np
import base as B, carriage as C, column as K
from prims import Box, usum
def rays(node, pts, d, L, step=0.1):
    """how many straight rays from pts along unit d (length L) touch no material"""
    s = np.arange(0.0, L + 1e-9, step); Q = (pts[:, None, :] + s[None, :, None] * d).reshape(-1, 3); hit = node.inside(Q.copy()).reshape(len(pts), len(s)).any(1); return int((~hit).sum()), len(pts)
def main(do_rays=True):
    bad = 0; R = B.vent_table(True)
    print('== base band vents: free area at the throat, normal to the air (formula from the slot list / measured on the shells at the mid-plane)')
    print(f'{"field":34s} side {"x":>14s} {"z":>14s} rows {"formula":>8s} {"measured":>8s} {"floor":>7s}  verdict')
    for r in R:
        a = min(r['formula_mm2'], r['measured_mm2']); ok = a >= r['floor_mm2']; bad += not ok
        print(f"{r['field']:34s} {r['side']:4s} {str(r['x']):>14s} {str(r['z']):>14s} {r['rows']:4d} {r['formula_mm2']:8d} {r['measured_mm2']:8d} {r['floor_mm2']:7.0f}  {'PASS' if ok else 'FAIL'}")
    for s, fl in (('L', 18642.0), ('R', 8896.0)):
        a = sum(min(r['formula_mm2'], r['measured_mm2']) for r in R if r['side'] == s); ok = a >= fl; bad += not ok; print(f'side {s} total {a:.0f} mm2 vs floor {fl:.0f}: {"PASS" if ok else "FAIL"}')
    fr = [r for r in R if r['field'].startswith('fan R')]; a = sum(min(r['formula_mm2'], r['measured_mm2']) for r in fr); print(f'fan R exhaust fields together {a:.0f} vs 1860: {"PASS" if a >= 1860 else "FAIL"}'); bad += a < 1860
    e = C.exhaust_table(); ok = e['exhaust_cm2'] >= e['floor_cm2'] and e['centroid_above_intake_mm'] >= e['centroid_floor_mm']; bad += not ok
    print(f"== carriage exhaust (C5 front louvers, both shells; C6 side slots closed; C8 floor intake unchanged): {e['exhaust_cm2']} cm2 vs floor {e['floor_cm2']} (aim {e['aim_cm2']}), centroid {e['centroid_above_intake_mm']} mm above the floor intake vs {e['centroid_floor_mm']}: {'PASS' if ok else 'FAIL'}")
    print(f'== crown louvers (column.crown_splash, F7): throat {K.CL_W} normal to the slot, rising inward at {K.CL_A:g} deg through the 2.5 wall; floors: -Y max(today, 15 cm2), +Y today')
    for r in K.crown_vent_table():
        ok = r['area_mm2'] >= r['floor_mm2'] and K.CL_W >= 2.5; bad += not ok; print(f"   {r['field']:26s} rows {r['rows']:3d}  {r['area_mm2']:6d} mm2 vs floor {r['floor_mm2']} (today {r['today_mm2']}), slots {K.CL_W} wide: {'PASS' if ok else 'FAIL'}")
    if do_rays:
        print('== drip rays (falling at the angle below horizontal, moving inward) through every louver throat; 30 deg = 60 deg from vertical is the rule')
        for deg in (30.0, 15.0):
            t = math.radians(deg)
            for g, q in (('F', 1), ('M', 1), ('M', -1)):
                sh = B.shell(g, q); P = []
                for i, a, b, zm in B.louvers(q, {'F': lambda x: B.XS + B.G + 3 < x, 'M': lambda x: abs(x) < B.XS - B.G - 3 and abs(abs(x) - (B.XS - 8)) > 7.5}[g]):
                    for x in np.arange(a + 0.5, b, 6.0):
                        for z in np.arange(zm - 4.0 + 0.2, zm - 4.0 + B.LW * math.sqrt(2), 0.4): P.append((x, q * 323.0, z))
                d = np.array([0.0, -q * math.cos(t), -math.sin(t)]); n, m = rays(sh, np.array(P), d, 10.0 / math.cos(t)); bad += n > 0
                print(f'   base_{g}{"L" if q > 0 else "R"} {deg:4.0f} deg: {n} of {m} rays reach the inside {"PASS" if n == 0 else "FAIL"}')
            sh = C.shell(); P = [(391.0, y, z) for a, b, zm in C.louvers() for y in np.arange(a + 0.5, b, 6.0) for z in np.arange(zm - C.FX_H + 0.2, zm - C.FX_H + C.FX_W * math.sqrt(2), 0.4)]
            d = np.array([-math.cos(t), 0.0, -math.sin(t)]); n, m = rays(sh, np.array(P), d, 8.0 / math.cos(t)); bad += n > 0
            print(f'   carriage shell_L front {deg:4.0f} deg: {n} of {m} rays reach the inside {"PASS" if n == 0 else "FAIL"}')
            for sg in (-1, 1):
                R = K.crown_rows(sg); wall = Box(-40.0, 40.0, min(sg * K.CY_OUT, sg * K.CY_IN), max(sg * K.CY_OUT, sg * K.CY_IN), 1270.0, 1350.0) - usum([K.crown_louver(sg, a, b, zb) for a, b, zb in R])
                hv = K.CL_W / math.cos(math.radians(K.CL_A)); P = [(x, sg * (K.CY_OUT + 0.5), z) for a, b, zb in R for x in np.arange(a + 0.5, b, 3.0) for z in np.arange(zb - 0.3, zb + hv + 0.3, 0.1)]
                d = np.array([0.0, -sg * math.cos(t), -math.sin(t)]); n, m = rays(wall, np.array(P), d, 4.0 / math.cos(t)); rule = deg >= 30.0; bad += rule and n > 0
                print(f'   crown {"+Y vent" if sg > 0 else "-Y grille"} {deg:4.0f} deg: {n} of {m} rays reach the inside {("PASS" if n == 0 else "FAIL") if rule else "info only: the 2.5 wall blocks >= 28.5 deg, the rule is 30"}')
    print('splash checks: FAIL rows', bad)
if __name__ == '__main__': main('--no-rays' not in sys.argv)
