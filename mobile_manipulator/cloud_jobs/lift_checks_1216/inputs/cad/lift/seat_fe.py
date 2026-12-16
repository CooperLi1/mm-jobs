"""Crossbar seat, rev 5 TWO-PIECE joint (user 2026-11-26): Kirchhoff plate FE. Reuses cad/base/plate_fe.py (Morley triangles), imported by path.
The rev 4b three-piece version (tab + A36 seat angle + A36 doubler) is archived with its FE in rev4d/seat_fe.py.

Joint: the seat tab is bent OUTWARD off the top of each carriage gusset (5052 .187) and runs from ext_r behind the bar to ext_f ahead of it;
ONE flat A36 plate lies under the tab (edge 1.5 mm from the bend tangent). 4 x M6 from below clamp plate + tab to the bar's bottom slots,
2 x M8 from above tie the tab ends to the (tapped) plate.
Model (one side): tab, bend and gusset flange UNFOLDED into one plane. u = world x; v = 0 at the tab's free outer edge, growing toward the
bend (tangent at v_t), the developed bend, then down the flange. w = 0 on the fold (mid-bend: the gusset is stiff in its plane) and on the
flange's bend to the carriage web (pinned). Flange outline = gusset (free diagonal bottom edge) with its window.
Variants:
  T   tab only (no steel): the 4 screw preload cones (head r + t) tied to the rigid bar. 'Carriage only' option.
  L   as built: plate footprint UNDER THE BAR tied to the bar (rigid); plate extensions fore / aft stiffen the tab as a non-composite
      laminate (D_al + D_steel, same curvature: the plate pushes the tab up over its whole footprint, the M8s pull it down at the ends).
  Lc  conservative: only the 4 preload cones (head r + plate t + tab t) are tied to the bar, the rest of the plate footprint is laminate.
Loads: the pitch couple of both arms = the full rail-block pitch moment M_PITCH (conservative) shared by the two seats, + the weight on the bar.
Cases A static, e-stop (1.4 A), 3 g crash, and the crash with one arm reaching outboard (roll, shared through the bar).
Output: out/seat_fe.json."""
import importlib.util
import json
import math
import os
import sys

import numpy as np

import params_lift as P
import fab as _FAB

_spec = importlib.util.spec_from_file_location('plate_fe', os.path.join(P.HERE, '..', 'base', 'plate_fe.py'))
FE = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(FE)

NU = 0.33
# rev 5.3d (main 2026-12-03): arm loads = envelope of the lift's rev-7 x 1.236 set and the payload tune T1 (DESIGN_NOTES 12-03 14:00; arm A10 caps
# J1 30 / J2 48 / J3 36 N.m, J2 spring ~8.9 N.m; 5.75 kg at 0.6 m per arm, 17.5 kg two-arm close carry = 8.75 kg per arm).
# Per arm at J1: pitch moment bounded by what J2 can hold (cap 48 + spring 8.9 = 56.9 N.m about J2, J2 above J1); down = (arm 8.9 + 8.75) g;
# crash = 3 x both.
T1 = dict(fwd_m=48.0 + 8.9, down=(P.ARM_MASS + 8.75) * P.G)
T1['crash_m'], T1['crash_f'] = 3 * T1['fwd_m'], 3 * T1['down']
LOADS_IN = dict(ARM_DOWN=P.ARM_DOWN, ARM_FWD_M=P.ARM_FWD_M, ARM_CRASH_M=P.ARM_CRASH_M, ARM_CRASH_F=P.ARM_CRASH_F)
P.ARM_DOWN = max(P.ARM_DOWN, T1['down']); P.ARM_FWD_M = max(P.ARM_FWD_M, T1['fwd_m'])
P.ARM_CRASH_M = max(P.ARM_CRASH_M, T1['crash_m']); P.ARM_CRASH_F = max(P.ARM_CRASH_F, T1['crash_f'])
P.M_PITCH = 2 * P.ARM_FWD_M + 2 * P.ARM_DOWN * (P.J1_X - P.RAIL_BALL_X) / 1000.0
LOADS_USED = dict(ARM_DOWN=P.ARM_DOWN, ARM_FWD_M=P.ARM_FWD_M, ARM_CRASH_M=P.ARM_CRASH_M, ARM_CRASH_F=P.ARM_CRASH_F, M_PITCH=P.M_PITCH, T1=T1)
T = P.GUS_T
YIELD_ST = P.YIELD_A36


def geometry(t=None, ext=None):
    t = T if t is None else t; ri = P.SHEET[t]['ri']; c = P.SEAT
    er, ef = (c['ext_r'], c['ext_f']) if ext is None else ext
    v_t = c['tab_w']                                          # bend tangent (tab flat = 0 .. v_t)
    lb = math.pi / 2 * (ri + P.SHEET[t]['k'] * t)
    zt = P.SEAT_Z - t - ri
    xa = max(x for x, z in P.GUS_BOLTS)                      # the gusset is clamped to the carriage flange: pinned line at the front bolt column
    return dict(t=t, ri=ri, v_t=v_t, lb=lb, v_f=v_t + lb / 2, v_fl=v_t + lb, zt=zt, xa=xa, x_web=xa, x0=P.BAR_X0 - er, x1=P.BAR_X0 + P.BAR_W + ef,
                v_end=v_t + lb + (zt - P.WEB_BOT), vp0=v_t - c['in0'] - c['w'], vp1=v_t - c['in0'], rows=[v_t - r for r in c['rows']], v_m8=v_t - c['m8_y'])


def _in_poly(px, py, poly):
    inside = False; n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if (y1 > py) != (y2 > py) and px < x1 + (py - y1) * (x2 - x1) / (y2 - y1): inside = not inside
    return inside


GUS_OUT = [(float(x), float(z)) for x, z in _FAB.flange_outline()]; GUS_WIN = [(float(x), float(z)) for x, z in _FAB.gusset_window()]


def inside_fn(g):
    def inside(u, v):
        if g['x0'] <= u <= g['x1'] and 0.0 <= v <= g['v_fl']:
            return True                                       # tab + bend
        if g['x_web'] <= u <= g['x1'] and g['v_fl'] <= v <= g['v_end']:
            dz = g['zt'] - (v - g['v_fl'])
            if u > g['x1'] - 1e-9: return False
            # flange top is at zt only in the seat zone; behind it the real flange is taller (horn): keep the unfolded strip only (conservative)
            if not _in_poly(u, min(dz, g['zt'] - 3.5), GUS_OUT): return False
            return not _in_poly(u, dz, GUS_WIN)
        return False
    return inside


class Capture:
    """Wraps plate_fe.spsolve to keep the full solution (edge-slope dofs too), for element curvatures."""
    def __init__(self):
        self.u = None; self._orig = FE.spsolve
    def __enter__(self):
        def wrapped(A, b):
            x = self._orig(A, b); self.x = x; return x
        FE.spsolve = wrapped; return self
    def __exit__(self, *a):
        FE.spsolve = self._orig


def element_moments(nodes, tris, D, nu, u_full, free, nd):
    """Re-derive the Morley element curvatures exactly as plate_fe.solve builds them (same edge numbering)."""
    full = np.zeros(nd); full[free] = u_full
    nn = len(nodes); edges = {}
    def eid(a, b):
        k = (min(a, b), max(a, b))
        if k not in edges: edges[k] = len(edges)
        return edges[k], k
    Dm = np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]])
    out = np.zeros((len(tris), 3))
    for it, t in enumerate(tris):
        p = nodes[list(t)]; c = p.mean(0); q = p - c
        C = np.zeros((6, 6)); dof = []
        for i in range(3):
            x, y = q[i]; C[i] = [1, x, y, x * x, x * y, y * y]; dof.append(t[i])
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]; e, (lo, hi) = eid(a, b)
            pa, pb = nodes[lo] - c, nodes[hi] - c; tv = (pb - pa) / np.linalg.norm(pb - pa); nx, ny = -tv[1], tv[0]
            x, y = (pa + pb) / 2
            C[3 + i] = [0, nx, ny, 2 * x * nx, y * nx + x * ny, 2 * y * ny]; dof.append(nn + e)
        Bm = np.array([2 * np.linalg.inv(C)[3], 2 * np.linalg.inv(C)[5], 2 * np.linalg.inv(C)[4]])
        kap = Bm @ full[dof]
        out[it] = D * (Dm @ kap)                              # (mx, my, mxy) per unit D-scale
    return out, len(edges)



def run(variant, M_tab, Fv, h=1.5, t=None, t_pl=None, ext=None, M_roll=0.0):
    g = geometry(t, ext); t = g['t']; t_pl = P.SEAT['t'] if t_pl is None else t_pl
    D_al = P.E_AL * t ** 3 / (12 * (1 - NU ** 2))
    cu, cv = (g['x_web'] + g['x1']) / 2, g['v_end'] / 2
    lim = max(g['x1'] - g['x_web'], g['v_end']) / 2 + 2 * h
    ins = inside_fn(g)
    nodes, tris = FE.mesh_grid(lambda x, y: ins(x + cu, y + cv), lim, h)
    nodes = nodes + np.array([cu, cv])
    U, Vv = nodes[:, 0], nodes[:, 1]
    rows_v, cols_u = np.unique(np.round(Vv, 6)), np.unique(np.round(U, 6))
    vf = rows_v[np.argmin(np.abs(rows_v - g['v_f']))]; xw = cols_u[np.argmin(np.abs(cols_u - g['x_web']))]
    fold = np.where((np.abs(Vv - vf) < 1e-6) & (U >= g['x0'] - 1e-6) & (U <= g['x1'] + 1e-6))[0]
    web = np.where((np.abs(U - xw) < 1e-6) & (Vv >= g['v_fl'] - 1e-6))[0]
    fixed = sorted(set(fold.tolist()) | set(web.tolist()))
    xs = P.BAR_SCREW_X; vh = sum(g['rows']) / 2
    head_r = P.HEAD[('SHCS', P.HW['bar'][1])][0] / 2
    cen = nodes[tris].mean(1)
    in_plate = (cen[:, 0] >= g['x0']) & (cen[:, 0] <= g['x1']) & (cen[:, 1] >= g['vp0']) & (cen[:, 1] <= g['vp1'])
    k_st = P.E_ST * t_pl ** 3 / (P.E_AL * t ** 3)
    scale = None
    if variant == 'T':
        rc = head_r + t
        m_ = np.zeros(len(U), bool)
        for x_ in xs:
            for vr in g['rows']: m_ |= np.hypot(U - x_, Vv - vr) <= rc
    elif variant == 'L':
        m_ = (Vv >= g['vp0'] - 1e-9) & (Vv <= g['vp1'] + 1e-9) & (U >= P.BAR_X0 - 1e-9) & (U <= P.BAR_X0 + P.BAR_W + 1e-9)
        scale = np.where(in_plate, 1.0 + k_st, 1.0)
    else:
        rc = head_r + t + t_pl
        m_ = np.zeros(len(U), bool)
        for x_ in xs:
            for vr in g['rows']: m_ |= np.hypot(U - x_, Vv - vr) <= rc
        m_ &= (Vv <= g['vp1'] + 1e-9)
        scale = np.where(in_plate, 1.0 + k_st, 1.0)
    ids = np.where(m_)[0].tolist()
    groups = [(ids, ((xs[0] + xs[1]) / 2, vh), 'free')]
    loads = {(0, 'a'): -M_tab, (0, 'c'): Fv, (0, 'b'): -M_roll}
    with Capture() as cap:
        w = FE.solve(nodes, tris, D_al, NU, fixed, loads, scale, groups)
    gr = FE.solve.groups
    nn = len(nodes)
    nd0 = nn + len({(min(a, b), max(a, b)) for tr in tris for a, b in ((tr[0], tr[1]), (tr[1], tr[2]), (tr[2], tr[0]))})
    nd = nd0 + 3
    free = np.setdiff1d(np.arange(nd), np.array(sorted(fixed)))
    m, _ = element_moments(nodes, tris, D_al, NU, cap.x, free, nd)
    sig = 6 * m / t ** 2                                       # aluminium share (D_al x curvature) everywhere
    vm = np.sqrt(sig[:, 0] ** 2 - sig[:, 0] * sig[:, 1] + sig[:, 1] ** 2 + 3 * sig[:, 2] ** 2)
    gset = set(ids)
    in_group = np.array([all(k in gset for k in tr) for tr in tris])
    ok = ~in_group
    corner = np.zeros(len(tris), bool)                         # tab-end / fold corners (bend relief): reported separately
    for cx in (g['x0'], g['x1']):
        corner |= np.hypot(cen[:, 0] - cx, cen[:, 1] - g['v_fl']) < 4.0
    def peak(mask):
        k = np.where(mask)[0]; i = k[np.argmax(vm[k])]
        u, v = cen[i]
        where = 'tab flat' if v < g['v_t'] else 'bend' if v < g['v_fl'] else 'gusset flange'
        return dict(sigma=round(float(vm[i]), 1), u=round(float(u), 1), v=round(float(v), 1), where=where)
    res = dict(variant=variant, t=t, t_plate=(None if variant == 'T' else t_pl), ext=(g['x0'], g['x1']), M_tab=M_tab, Fv=Fv, h=h, n_tris=len(tris),
               peak=peak(ok & ~corner), peak_incl_corners=peak(ok), bar_rot_mrad=round(1e3 * abs(gr[0][1]), 5), group=[float(v) for v in gr[0]])
    if variant != 'T':
        pm = ok & in_plate
        res['steel_plate'] = round(float(vm[pm].max()) * (P.E_ST / P.E_AL) * (t_pl / t), 1) if pm.any() else 0.0
        i = np.where(pm)[0][np.argmax(vm[pm])] if pm.any() else 0
        res['steel_at'] = [round(float(c_), 1) for c_ in cen[i]]
    return res


def roll_split(variant, h=1.5):
    """One arm reaching outboard at the crash: its tilt moment about X reaches the bar; the bar (rigid) ties both seats, so the moment is shared
    between a vertical couple across the two seats and each seat's own rotation about X (stiffnesses from two unit-load FE runs)."""
    f = np.zeros((2, 2))
    for j, (Fc, Mb) in enumerate(((1000.0, 0.0), (0.0, 1000.0))):
        g = run(variant, 0.0, Fc, h, M_roll=-Mb)['group']
        f[0, j], f[1, j] = g[0] / 1000.0, -g[2] / 1000.0
    K = np.linalg.inv(f)
    ys = sum(P.SEAT_ROWS_Y) / 2
    unit = K @ np.array([ys, 1.0])
    theta = (P.ARM_CRASH_M * 1e3) / (2 * (unit[0] * ys + unit[1]))
    Fc, Mb = unit * theta
    Fv_near = P.ARM_CRASH_F * (P.J1_Y + ys) / (2 * ys)
    return dict(Fc=float(Fc), Mb=float(Mb), share_b=float(2 * Mb / (P.ARM_CRASH_M * 1e3)), Fv_near=float(Fv_near), theta_mrad=float(theta * 1e3))


def cases(split=None):
    W_bar = 2 * P.ARM_DOWN + P.BAR['kgm'] * P.CROSSBAR_L / 1e3 * P.G
    crash_M = 2 * P.ARM_CRASH_M + 2 * P.ARM_CRASH_F * (P.J1_X - P.RAIL_BALL_X) / 1e3
    c = {'A static': (P.M_PITCH * 1e3 / 2, -W_bar / 2, 0.0),
         'e-stop 1.4 x A': (1.4 * P.M_PITCH * 1e3 / 2, -1.4 * W_bar / 2, 0.0),
         '3 g crash': (crash_M * 1e3 / 2, -(2 * P.ARM_CRASH_F + 3 * P.BAR['kgm'] * P.CROSSBAR_L / 1e3 * P.G) / 2, 0.0)}
    if split:
        c['3 g crash, one arm reaching outboard'] = (0.0, -(abs(split['Fc']) + split['Fv_near']), abs(split['Mb']))
    return c


def _row(r):
    d = dict(al=r['peak']['sigma'], al_margin=round(P.YIELD_5052 / r['peak']['sigma'], 2), where=r['peak']['where'], at=(r['peak']['u'], r['peak']['v']),
             al_incl_corners=r['peak_incl_corners']['sigma'], bar_rot_mrad=r['bar_rot_mrad'])
    if 'steel_plate' in r:
        d.update(steel=r['steel_plate'], steel_margin=round(YIELD_ST / max(r['steel_plate'], 1e-9), 2), steel_at=r['steel_at'])
    return d


def main(h=1.5):
    out = dict(model=__doc__.split('\n')[0], yield_5052=P.YIELD_5052, yield_A36=YIELD_ST, seat=P.SEAT, preload_M6=5000.0, cases={}, options={})
    out['roll_split'] = roll_split('L', h)
    print('roll split', out['roll_split'], flush=True)
    for nm, (M, Fv, Mr) in cases(out['roll_split']).items():
        row = {v: _row(run(v, M, Fv, h, M_roll=Mr)) for v in ('T', 'L', 'Lc')}
        row['screw_dF_M6'] = round(M / (P.BAR_SCREW_X[1] - P.BAR_SCREW_X[0]) / len(P.SEAT_ROWS_Y), 0)
        out['cases'][nm] = row
        print(nm, json.dumps(row), flush=True)
    # option study at the crash (governs) and static: what each simplification costs
    cs = cases()
    for label, kw, var in (('gusset tab only, 5052 .187 (no steel)', dict(t=4.75), 'T'), ('carriage only, 5052 .250 (no steel)', dict(), 'T'),
                           ('short plate under the bar only (ext 0), A36 .375', dict(ext=(0.0, 0.0)), 'Lc'), ('long plate A36 .250', dict(t_pl=6.35), 'Lc'),
                           ('BUILT: gusset 5052 .250 + long plate A36 .375', dict(), 'Lc'), ('long plate A36 .500', dict(t_pl=12.7), 'Lc'), ('gusset 5052 .187 + long plate A36 .375', dict(t=4.75), 'Lc')):
        if os.environ.get('SEAT_NO_OPTIONS'): break             # rev 5.3d: option study skipped (geometry choice made in rev 5)
        o = {}
        for cn in ('A static', '3 g crash'):
            M, Fv, _ = cs[cn]
            o[cn] = _row(run(var, M, Fv, h, **kw))
        out['options'][label] = o
        print(label, json.dumps(o), flush=True)
    M, Fv, _ = cs['3 g crash']
    out['mesh_check_crash_Lc'] = {f'h={hh}': (lambda r: (r['al'], r.get('steel'), r['bar_rot_mrad']))(_row(run('Lc', M, Fv, hh))) for hh in tuple(float(x) for x in os.environ.get('SEAT_MESH_CHECK', '2.0,1.5,1.0').split(','))}
    print('mesh', out['mesh_check_crash_Lc'])
    out['seat_compliance_mrad_per_Nm'] = {v: round(out['cases']['A static'][v]['bar_rot_mrad'] / P.M_PITCH, 5) for v in ('T', 'L', 'Lc')}
    print(out['seat_compliance_mrad_per_Nm'])
    out['loads_in'], out['loads_used'] = LOADS_IN, LOADS_USED
    out['bolt_group'] = bolt_group(out)
    print('bolt group', json.dumps(out['bolt_group']), flush=True)
    tag = os.environ.get('SEAT_TAG', '')
    json.dump(out, open(os.path.join(P.HERE, 'out', f'seat_fe{tag}.json'), 'w'), indent=1, default=float)
    return out


def bolt_group(out, rows_old=(17.5, 45.0, 72.5, 100.0)):
    """rev 5.3d: seat bolt group (2 columns x n rows of M8 into 40-3915 T-nuts in the bar bottom slots), rigid-plate lever model.
    Pitch couple M_tab (N.mm) about the bar's long axis: pivot on the bar-face edge x BAR_X0 (or BAR_X0 + BAR_W), arms |x_bolt - x_edge|.
    Roll moment Mb about the crossbar-normal axis: pivot at the plate's inner edge (tangent + in0) or outer edge (tangent + in0 + w), arms from the
    rows. Vertical force shared equally. Worst bolt = max over both pivot sides; compared with the 6 N.m preload 3.75 kN (calcs; separation) and the
    assumed 40-3915 lip pull-out 5 kN (unpublished; pull-test one nut). Done for the 5.3d rows and the 5.3c rows."""
    c = P.SEAT; xs = P.BAR_SCREW_X; e0, e1 = P.BAR_X0, P.BAR_X0 + P.BAR_W
    def worst(rows, M, Fv, Mb):
        n = len(rows); best = 0.0
        for xe in (e0, e1):
            dx = [abs(x - xe) for x in xs]; sx = n * sum(d * d for d in dx)
            for ye in (c['in0'], c['in0'] + c['w']):
                dy = [abs(r - ye) for r in rows]; sy = len(xs) * sum(d * d for d in dy)
                for i, dxi in enumerate(dx):
                    for j, dyj in enumerate(dy):
                        f = abs(M) * dxi / sx + abs(Mb) * dyj / sy + max(0.0, Fv) / (n * len(xs))
                        best = max(best, f)
        return best
    cs = cases(out.get('roll_split'))
    res = {}
    for nm, (M, Fv, Mb) in cs.items():
        new_, old_ = worst(c['rows'], M, abs(Fv), Mb), worst(rows_old, M, abs(Fv), Mb)
        res[nm] = dict(rows_53d=list(c['rows']), F_worst_53d_N=round(new_, 0), rows_53c=list(rows_old), F_worst_53c_N=round(old_, 0),
                       x_preload_3750=round(3750.0 / new_, 2), x_pullout_5000=round(5000.0 / new_, 2))
    return res


if __name__ == '__main__':
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 1.5)
