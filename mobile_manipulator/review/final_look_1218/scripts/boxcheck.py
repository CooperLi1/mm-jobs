"""carry box checks (robot frame, low stop): dock + totes vs every model part at park, vs the arms in every named pose (tote + dock ride with the carriage),
tote vs base at the low stop, carriage shell side-slide (11.5 low, slide in along y) vs the dock, lid drop vs the dock.
usage: python boxcheck.py -> out/box_checks.json"""
import sys, os, re, json, numpy as np, vtk
sys.path.insert(0, '@@ROOT@@/review/colour_schemes_1216/scripts')
sys.path.insert(0, '@@ROOT@@/review/bambu_concepts_1218/scripts')
import render2 as R
from probe_tools import poly
from vtk.util.numpy_support import vtk_to_numpy as v2n
CB = '@@ROOT@@/cad/enclosure/carry_box/out/'
OUT = '@@ROOT@@/review/final_look_1218/out/'
ARMG = ('arm', 'metal_arm', 'motor', 'rotor', 'hub', 'hub_cap', 'knuckle', 'wrist_j', 'gripper', 'grip_func', 'tpu', 'accent', 'camera')
def stl(k):
    r = vtk.vtkSTLReader(); r.SetFileName(CB + k + '.stl'); r.Update(); return r.GetOutput()
def sample(V, F, step=1.0):
    """points on the triangles, about one per step^2"""
    tri = V[F]; a = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2; n = np.maximum(1, (a / step ** 2).astype(int))
    idx = np.repeat(np.arange(len(F)), n); u = np.random.default_rng(0).random((len(idx), 2)); m = u.sum(1) > 1; u[m] = 1 - u[m]
    t = tri[idx]; return t[:, 0] + u[:, :1] * (t[:, 1] - t[:, 0]) + u[:, 1:] * (t[:, 2] - t[:, 0])
def sdf(pd):
    f = vtk.vtkImplicitPolyDataDistance(); f.SetInput(pd); return f
def dmin(f, P, box=None):
    if box is not None:
        lo, hi = box; m = ((P >= lo) & (P <= hi)).all(1); P = P[m]
        if not len(P): return None
    return float(min(f.EvaluateFunction(*p) for p in P))
if __name__ == '__main__':
    items, miss = R.load_pose('Design'); import handles as Hd; items = items + Hd.d2_caps()
    PARTS = {k: stl(k) for k in ('dock_L', 'dock_R', 'T2', 'T1', 'plug_L', 'plug_R')}; F_ = {k: sdf(v) for k, v in PARTS.items()}
    BB = {k: (np.array(v.GetBounds()[::2]), np.array(v.GetBounds()[1::2])) for k, v in PARTS.items()}
    ck = {}
    park = R.articulate(items, R.POSES['bottom_park'])
    # 1) every part at park (static + arms), sampled surfaces vs each new part
    for k in PARTS:
        lo, hi = BB[k]; worst = []
        for n, g, V, F, oc in park:
            if (V.max(0) < lo - 8).any() or (V.min(0) > hi + 8).any(): continue
            P = sample(V, F, 1.2)
            if n.startswith(('CS-L', 'CS-R')):      # the new 13 x 29 slot per shell (not in the shell mesh): drop the shell points inside it
                P = P[~((np.abs(np.abs(P[:, 1]) - 150.0) < 6.6) & (P[:, 2] > 349.4) & (P[:, 2] < 378.6) & (P[:, 0] > 386))]
            d = dmin(F_[k], P, (lo - 8, hi + 8))
            if d is not None and d < 8: worst.append((round(d, 2), n[:44], g))
        worst.sort(); ck[f'{k}_park_nearest'] = worst[:8]; print(k, 'park nearest', worst[:8], flush=True)
    # 2) arms in every named pose (parts ride with the carriage: compare in the carriage frame)
    for pose in ('bottom_park', 'counter', 'wave', 'top_fwd'):
        PI = R.articulate(items, R.POSES[pose]); dz = R.POSES[pose].get('_dz', 0.0) - R.POSES['bottom_park']['_dz']
        P = np.concatenate([sample(V, F, 2.0) for n, g, V, F, oc in PI if g in ARMG and not re.match(r'^(CV|CAP4|CAP5|CPG )', n)]) - [0, 0, dz]   # robot #1: bare arms (printed arm covers not built, user 12-18)
        for k in PARTS:
            lo, hi = BB[k]; d = dmin(F_[k], P, (lo - 30, hi + 30)); ck[f'{k}_arm_{pose}_mm'] = round(d, 1) if d is not None else '> 30'
        print(pose, {k: ck[f'{k}_arm_{pose}_mm'] for k in PARTS}, flush=True)
    # 3) totes vs the fixed base at the low stop
    fixed = np.concatenate([sample(V, F, 1.5) for n, g, V, F, oc in park if g in ('base', 'indent', 'dome', 'wheel', 'metal_base', 'indent_m')])
    for k in ('T2', 'T1'):
        lo, hi = BB[k]; d = dmin(F_[k], fixed, (lo - 15, hi + 15)); ck[f'{k}_base_low_stop_mm'] = round(d, 1) if d is not None else '> 15'
    # 4) carriage shell L / R: fitted 11.5 low, slid in along y from outside, then up (covers26 README step 15); lid drops from above
    for nm, k, sg in (('CS-L', 'dock_L', 1), ('CS-R', 'dock_R', -1)):
        S = [it for it in park if it[0].startswith(nm)][0]; P0 = sample(S[2], S[3], 1.0); lo, hi = BB[k]; best = 99.0
        for dy in np.arange(0, 200.1, 1.0):
            d = dmin(F_[k], P0 + [0, sg * dy, -11.5], (lo - 3, hi + 3)); best = min(best, d) if d is not None else best
        for dz in np.arange(0, 11.6, 0.5):
            d = dmin(F_[k], P0 + [0, 0, -dz], (lo - 3, hi + 3)); best = min(best, d) if d is not None else best
        ck[f'{k}_shell_fit_path_min_mm'] = round(best, 2); print(k, 'shell slide min', best, flush=True)
    L = [it for it in park if it[0].startswith('CD deck lid')][0]; P0 = sample(L[2], L[3], 1.0); best = 99.0
    for dz in np.arange(0, 60.1, 1.0):
        for k in ('dock_L', 'dock_R'):
            lo, hi = BB[k]; d = dmin(F_[k], P0 + [0, 0, dz], (lo - 3, hi + 3)); best = min(best, d) if d is not None else best
    ck['dock_lid_drop_min_mm'] = round(best, 2)
    # 5) screw line: M5x35 head on x 397 -> tip x 362; the dock nut pocket x 366..371.4; shell holes d5.5 at the same (y, z)
    ck['screw'] = dict(type='M5x50 ISO 7380-2 (box), M5x35 (slot plug)', head_face_x=412.0, tip_x=362.0, nut_x=[366.0, 371.4], nylon_end_x=366.0, beyond_nut_mm=4.0,
                       shell_holes='one 13 x 29 mm vertical slot per carriage front shell (y +-150, z 349.5..378.5); tote bosses pass through, shell not clamped')
    json.dump(ck, open(OUT + 'box_checks.json', 'w'), indent=1, default=str); print(json.dumps(ck, default=str))
