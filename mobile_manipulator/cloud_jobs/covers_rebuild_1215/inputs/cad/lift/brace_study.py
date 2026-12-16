"""Rear diagonal brace option (coordinator / user request, rev 5): what one or two extrusion struts from the upright backs / cap down to the rear of the
base plate buy. Beam model of the upright pair (strong axis, both uprights together), foot rotational spring (calcs.py K_FOOT_Y), base pitch compliance
(params BASE_COMPLIANCE), load = case A at the carriage (moment M_P + the down force has no fore-aft component) at full height; strut = axial spring
(extrusion EA/L in series with two bracket + T-nut joints, ASSUMED 3 kN/mm each) acting along its line; only its horizontal stiffness k cos^2 is
credited (its vertical reaction into the plate behind the lift is ignored for the plate term: conservative). Writes out/brace_study.json."""
import json, math, os
import params_lift as P

E = P.E_AL; EI = E * 2 * P.UPR_I_PITCH
K_FOOT = 2 * 1.15e9                                # N.mm/rad, both uprights (calcs.py rev 5 value; overwritten by calcs.py)
K_PLATE = 1e6 / P.BASE_COMPLIANCE['pitch']         # N.mm/rad
Z_FOOT = P.PLATE_TOP_Z
ZC = P.Z_MAX + (P.BLOCK_Z[0] + P.BLOCK_Z[1]) / 2   # carriage (block mid) at full height
LC = ZC - Z_FOOT; ARM_Z = P.SHOULDER_ABOVE_BAR - (P.BLOCK_Z[0] + P.BLOCK_Z[1]) / 2
M = P.M_PITCH * 1e3
K_JOINT = 3000.0                                   # N/mm per strut end (bracket + 2 T-nuts), ASSUMED
STRUTS = {'2020': dict(A=155.0, kgm=0.5), '2040': dict(A=260.0, kgm=0.85), '4040': dict(A=480.0, kgm=1.6)}   # UNVERIFIED catalogue-class areas


def solve(k_h, a, n=2000):
    """cantilever EI on a rotational spring Kr at the base, horizontal spring k_h at height a, moment M at LC. Returns (u_shoulder, theta_carriage, R)"""
    Kr = 1 / (1 / K_FOOT + 1 / K_PLATE)
    # flexibility method: unknown spring force R at a (acting against the deflection)
    def defl(z, src):   # deflection at z from a unit load case: 'M' = moment at LC; 'F' = unit horizontal force at a
        if src == 'M':
            return M * z ** 2 / (2 * EI) + M / Kr * z
        zz = min(z, a)
        return (zz ** 2 * (3 * a - zz) / (6 * EI) + (a ** 2 / (2 * EI)) * max(z - a, 0)) + a / Kr * z
    def rot(z, src):
        if src == 'M':
            return M * z / EI + M / Kr
        return (min(z, a) * (2 * a - min(z, a)) / (2 * EI)) + a / Kr
    if k_h <= 0:
        R = 0.0
    else:
        R = defl(a, 'M') / (1 / k_h + defl(a, 'F'))
    u = defl(LC, 'M') - R * defl(LC, 'F'); th = rot(LC, 'M') - R * rot(LC, 'F')
    return u + th * ARM_Z, th, R


def strut(name, x_top, z_top, x_foot, z_foot, n):
    L = math.hypot(x_top - x_foot, z_top - z_foot); c = abs(x_top - x_foot) / L; s = STRUTS[name]
    k_ax = 1 / (L / (E * s['A']) + 2 / K_JOINT)
    return dict(L=L, cos=c, k_ax=k_ax, k_h=n * k_ax * c * c, mass=n * (L / 1e3 * s['kgm'] + 0.15), n=n)


def main():
    base_u, base_th, _ = solve(0.0, 1.0)
    rows = {}
    opts = {
        'two 2040 on the upright backs (|y| 80), z 900 -> plate x -200': ('2040', P.XB, 900.0, -200.0, P.PLATE_TOP_Z + 20, 2),
        'one 2040 on the centre line, cap tongue z 1220 -> plate x -380 (over the battery)': ('2040', P.XB - 30.0, P.TOP_Z, -380.0, P.PLATE_TOP_Z + 20, 1),
        'one 4040, same centre-line path': ('4040', P.XB - 30.0, P.TOP_Z, -380.0, P.PLATE_TOP_Z + 20, 1),
        'upper bound: rigid prop at the cap': (None, None, P.TOP_Z, None, None, 0),
    }
    for k, (nm, xt, zt, xf, zf, n) in opts.items():
        if nm is None:
            st = dict(k_h=1e9, L=0, cos=1, k_ax=1e9, mass=0, n=0)
        else:
            st = strut(nm, xt, zt, xf, zf, n)
        u, th, R = solve(st['k_h'], zt - Z_FOOT)
        rows[k] = dict(strut=st, shoulder_caseA_mm=round(u, 2), saving_mm=round(base_u - u, 2), carriage_rot_mrad=round(th * 1e3, 3), strut_force_N=round(R / max(st['cos'], 1e-9), 0),
                       foot_moment_Nm=round((M - R * (zt - Z_FOOT)) / 1e3, 1))
    out = dict(no_brace=dict(shoulder_caseA_mm=round(base_u, 2), carriage_rot_mrad=round(base_th * 1e3, 3), foot_moment_Nm=round(M / 1e3, 1)), options=rows,
               note='uprights + foot + plate terms only (blocks, carriage, seat, bar unchanged by a brace)')
    json.dump(out, open(os.path.join(P.HERE, 'out', 'brace_study.json'), 'w'), indent=1)
    return out


if __name__ == '__main__':
    print(json.dumps(main(), indent=1))
