"""rev 5.1c column-top cameras: field-of-view ray check, clearance to the arms, 100 N knock on each bracket.
python cam_check.py  -> out/camera_check.json (+ stdout).
FoV: Arducam UB0233, 90 deg H (welectron listing); V 73.7 deg derived for the 4:3 array. Rays: 41 x 31 grid over the image from the lens front centre.
Scene: the lift at the top and at the bottom of travel + BOTH arms in the park pose (cad/arm/out/arm_parked.step, lift at the bottom; shifted up by
the stroke for the top) + the reference base plate."""
import json
import math
import os

import numpy as np
import cadquery as cq

import params_lift as P
import assembly as A
import fab as F
from cqw import render as R

ARM_STEP = os.path.join(P.HERE, '..', 'arm', 'out', 'arm_parked.step')
SELF = ('top_cap_plate', 'camera_top', 'camera_rear', 'camera_bracket_strip', 'bf12', 'upright_4080_R', 'upright_4080_L', 'hw_fixed_heads')


def _arms():
    a = cq.importers.importStep(ARM_STEP)
    return [s for s in a.val().Solids()]


def _poly(items):
    import vtk
    from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
    P_, T_, ids = [], [], []
    off = 0
    for k, (Pn, T) in enumerate(items):
        if len(T) == 0: continue
        P_.append(Pn); T_.append(T + off); ids.append(np.full(len(T), k)); off += len(Pn)
    Pn = np.concatenate(P_); T = np.concatenate(T_); pid = np.concatenate(ids)
    pts = vtk.vtkPoints(); pts.SetData(numpy_to_vtk(Pn.astype(np.float64), deep=True))
    cells = vtk.vtkCellArray(); cells.SetCells(len(T), numpy_to_vtkIdTypeArray(np.hstack([np.full((len(T), 1), 3), T]).astype(np.int64).ravel(), deep=True))
    pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells)
    tree = vtk.vtkOBBTree(); tree.SetDataSet(pd); tree.BuildLocator()
    return tree, pid


def fov(zc, arms):
    import vtk
    parts = A.build(zc, chain_links=False)
    parts.append(A.Part('REF_plate', A.reference_base(), 'ref', (0.6, 0.63, 0.68), 0))
    names, items = [], []
    for p in parts:
        if p.name in ('hw_fixed_shanks', 'hw_carriage_shanks'): continue
        Pn, T, _ = R._tris(p.shape, 0.3, None); names.append(p.name); items.append((Pn, T))
    dz = zc - P.Z_MIN
    for i, s in enumerate(arms):
        Pn, T, _ = R._tris(s.translate(cq.Vector(0, 0, dz)), 0.6, None); names.append('ARM'); items.append((Pn, T))
    tree, pid = _poly(items)
    v = P.VCAM_BOARD; th, tv = math.tan(math.radians(v['fov_h'] / 2)), math.tan(math.radians(v['fov_v'] / 2))
    out = {}
    for w in ('top', 'rear'):
        o, xl, yl, zl = F.cam_frame(w); L = F.cam_lens_point(w) + zl * 0.5
        hits = {}; n = 0; near = {}
        for a in np.linspace(-1, 1, 41):
            for b in np.linspace(-1, 1, 31):
                d = zl + xl * a * th + yl * b * tv; d /= np.linalg.norm(d); n += 1
                p1 = L + d * 4000.0
                pts = vtk.vtkPoints(); cid = vtk.vtkIdList()
                tree.IntersectWithLine(L.tolist(), p1.tolist(), pts, cid)
                if pts.GetNumberOfPoints() == 0:
                    key = 'nothing within 4 m'; dist = 4000
                else:
                    best = min(range(pts.GetNumberOfPoints()), key=lambda i: np.linalg.norm(np.array(pts.GetPoint(i)) - L))
                    key = names[pid[cid.GetId(best)]]; dist = float(np.linalg.norm(np.array(pts.GetPoint(best)) - L))
                hits[key] = hits.get(key, 0) + 1; near[key] = min(near.get(key, 1e9), dist)
        out[w] = dict(lens=[round(float(c), 1) for c in L], image_share_pct={k: round(100 * c / n, 1) for k, c in sorted(hits.items(), key=lambda kv: -kv[1])},
                      nearest_mm={k: round(d, 0) for k, d in near.items()},
                      self_occlusion_pct=round(100 * sum(c for k, c in hits.items() if k in SELF) / n, 1))
    return out


def clearance(zc, arms):
    cams = [F.cam_bracket_strip()] + [F.cam_board(w) for w in ('top', 'rear')]
    cb = cq.Compound.makeCompound(cams)
    dz = zc - P.Z_MIN; best = (1e9, None)
    bb = cb.BoundingBox()
    for s in arms:
        s2 = s.translate(cq.Vector(0, 0, dz)); b2 = s2.BoundingBox()
        gap = max(b2.xmin - bb.xmax, bb.xmin - b2.xmax, b2.ymin - bb.ymax, bb.ymin - b2.ymax, b2.zmin - bb.zmax, bb.zmin - b2.zmax, 0)
        if gap > best[0]: continue
        d = cb.distance(s2)
        if d < best[0]: best = (d, s2.BoundingBox())
    return round(best[0], 1)


def knock(F_N=100.0, which='top'):
    """100 N at the lens front, in +-x, +-y and -z, on one bracket. Hand calc: (1) plate root at the bend tangent (rect. 38 x 4.75), (2) flange at the
    cap edge (x 40, rect. 38 x 4.75, cantilever beyond the cap), (3) the 2 M4 through bolts: tipping about the flange's loaded edge."""
    b = P.CAM_BRACKET; t, w = b['t'], b['w']; g = F._cam_geom(which); Rm = np.diag([P.CAMS[which]['face'], P.CAMS[which]['face'], 1.0])   # front-oriented coords
    Lz = Rm @ F.cam_lens_point(which); xcap = 40.0; xa = g['xb1'] - b['flange']; bx = sorted(g['xb1'] - d for d in b.get('bolt_d_by', {}).get(which, b['bolt_d']))
    W = w * t * t / 6; Wy = t * w * w / 6; A_ = w * t; J = w * t ** 3 / 3
    Po = np.array([g['Po2'][0], 0, g['Po2'][1]]); Ce = np.array([g['C1'][0] + g['ri'] + g['t'] / 2, 0, P.TOP_Z + g['t'] + g['ri']])   # rev 5.1d: plate root at bend 2; wall root at bend 1
    u3 = np.array([g['u'][0], 0, g['u'][1]]); n3 = np.array([g['n'][0], 0, g['n'][1]]); y3 = np.array([0, 1.0, 0])
    rows = []
    for nm, Fv in (('+x', (1, 0, 0)), ('-x', (-1, 0, 0)), ('+y', (0, 1, 0)), ('-y', (0, -1, 0)), ('-z', (0, 0, -1))):
        Fv = np.array(Fv, float) * F_N
        # (1) plate root: moment of F about the root section centre, split into plate axes
        M = np.cross(Lz - Po, Fv)
        Mb = abs(M @ y3); Mw = abs(M @ n3); T = abs(M @ u3); N = abs(Fv @ u3)
        s1 = Mb / W + Mw / Wy + N / A_ + 3 * T / (w * t * t)      # bending (weak + strong) + axial + torsion (thin rect. 3T / (b t^2)), summed: conservative
        # (2) flange at the cap edge (cantilever part only)
        M2 = np.cross(Lz - Ce, Fv); s2 = abs(M2[1]) / W + abs(M2[0]) / Wy + 3 * abs(M2[2]) / (w * t * t)   # wall root (vertical wall, weak axis about y)
        # (3) bolts: tipping about the loaded flange edge
        # (2b) rev 5.2g: flange section at the cap edge (the rear placement cantilevers the flange 29 mm past the cap)
        M2b = np.cross(Lz - np.array([xcap, 0, P.TOP_Z + t / 2]), Fv); s2 = max(s2, abs(M2b[1]) / W + abs(M2b[2]) / Wy + 3 * abs(M2b[0]) / (w * t * t))
        if nm in ('+x', '-x', '-z'):
            edge = min(g['xb1'], xcap) if nm != '-x' else xa                          # forward / down loads tip about the cap edge, rearward about the flange rear end
            My = abs(np.cross(Lz - np.array([edge, 0, P.TOP_Z]), Fv)[1])
            lev = [abs(edge - x) for x in bx]; Tb = My * max(lev) / sum(l * l for l in lev)
        else:
            Mx = abs(np.cross(Lz - np.array([0, -math.copysign(w / 2, Fv[1]), P.TOP_Z]), Fv)[0]); Tb = Mx / (2 * w / 2)
        # (4) rev 5.2f: window section through the cross band (frame y 0): only the 2 side rails (hw - band_x wide), ALL the lens load through them (conservative)
        o_, xl, yl, zl = [Rm @ v_ for v_ in F.cam_frame(which)]; Pw = o_ - zl * b['h_so']; rw = w / 2 - b['win_band_x']; xc = w / 2 - rw / 2
        M4 = np.cross(Lz - Pw, Fv); Iw = 2 * (t * rw ** 3 / 12 + t * rw * xc ** 2)
        s4 = abs(M4 @ xl) / (2 * rw * t * t / 6) + abs(M4 @ zl) / (Iw / (w / 2)) + abs(Fv @ yl) / (2 * rw * t) + 3 * abs(M4 @ yl) / (2 * rw * t * t)
        rows.append(dict(load=nm, plate_root_MPa=round(float(s1), 1), wall_root_MPa=round(float(s2), 1), window_rails_MPa=round(float(s4), 1), bolt_tension_N=round(float(Tb), 0)))
    ys = 193.0                                                               # 5052-H32 yield (MatWeb / Aluminum Association typical 193 MPa)
    worst = max(max(r['plate_root_MPa'], r['wall_root_MPa'], r['window_rails_MPa']) for r in rows)
    # rev 5.2h: stiffness (the strength rule is dropped: brackets inside the crown pods). First mode: tip mass (board + lens + standoffs + half
    # the plate) on the wall (bend 1 -> bend 2) as a cantilever about its weak axis, lever to the board centre; the plate assumed rigid (conservative-ish).
    E = 70000.0; I_w = w * t ** 3 / 12; Lw = float(np.linalg.norm(np.array([0, P.TOP_Z]) - np.array([0, b.get('zb2_by', {}).get(which, b['zb2'])]))) + b['s_c'] * float(g['u'][1])
    m = P.VCAM_BOARD['mass'] + 0.010 + 0.5 * 2.7e-6 * w * t * (b['s_c'] + 22.0)
    k = 3 * E * I_w / Lw ** 3
    # rev 5.2s (column_v2 C2f / C2r shrouds, 2026-11-30): the printed shroud hangs on the board's M2 screws, its CG d ahead of the board. Rayleigh: the
    # shroud mass is lumped at (Lw + d) on the same cantilever and referred to Lw by (1 + d / Lw)^3 (conservative: the full d is taken along the lever).
    sh = getattr(P, 'CAM_SHROUD', {}).get(which)
    m_sh = sh['mass'] * (1 + sh['d'] / Lw) ** 3 if sh else 0.0
    f1 = math.sqrt(k * 1000.0 / (m + m_sh)) / (2 * math.pi)
    stiff = dict(first_mode_Hz=round(f1, 0), k_N_per_mm=round(k, 1), lever_mm=round(Lw, 1), tip_mass_kg=round(m, 3), shroud=sh, shroud_eff_kg=round(m_sh, 3), rule='>> 50 Hz (no image shake); code target > 100 Hz (unchanged)', ok=f1 > 100.0)
    return dict(stiffness=stiff, rows=rows, worst_MPa=worst, margin_on_yield=round(ys / worst, 1), bolt_max_N=max(r['bolt_tension_N'] for r in rows),
                note='M4 8.8 proof 4.4 kN; DIN 985 M4 nyloc; 5052-H32 yield 193 MPa')


def main():
    arms = _arms()
    rep = dict(camera='Arducam UB0233 (Amazon B0972KK7BC): 32 x 32 board, 28 x 28 holes, OV5648 4:3, 90 deg H FoV (welectron.com listing); V 73.7 / D 102.7 derived',
               overhang=dict(lens_front_x={w: round(float(F.cam_lens_point(w)[0]), 1) for w in ('top', 'rear')}, cap_edges=(-40.0, 40.0), bf12_nose_x=78.5,
                             wall_x=P.CAM_BRACKET['xb1'], one_part='rev 5.2g: same bracket front / rear; position on the cap differs'),
               fov={}, arm_clearance_mm={}, knock_100N={w_: knock(which=w_) for w_ in ('top', 'rear')})
    for tag, zc in (('top of travel', P.Z_MAX), ('bottom of travel', P.Z_MIN)):
        rep['fov'][tag] = fov(zc, arms); rep['arm_clearance_mm'][tag] = clearance(zc, arms)
    json.dump(rep, open(os.path.join(P.HERE, 'out', 'camera_check.json'), 'w'), indent=1)
    print(json.dumps(rep, indent=1))


if __name__ == '__main__':
    main()
