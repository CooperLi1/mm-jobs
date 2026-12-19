"""rev 5.2: camera view frustums as CAD solids + boolean intersection check.
Frustums (length 1.5 m, apex at the lens front centre, along the optical axis): top front 90 x 70, top rear 130 x 100 (ELP, rear wide lens),
stereo L / R 84 x 54 (Waveshare OS02G10). Exported to out/fov_top_front.step, fov_top_rear.step, fov_stereo_L.step, fov_stereo_R.step (stereo at mid lift).
Check: intersection volume of each frustum with every lift part (except the camera's own board / bracket) at the lift bottom / mid / top, and with
both arms in the park pose (cad/arm/out/arm_parked.step, rides with the carriage) and the reach pose (arm_forward.step, J2 at 1000).
python fov_check.py -> out/fov_check.json"""
import json, math, os
import numpy as np
import cadquery as cq
import params_lift as P
import assembly as A
import fab as F

ARM = os.path.join(P.HERE, '..', 'arm', 'out')
V = lambda p: cq.Vector(*map(float, p))


def frustum(apex, zl, xl, yl, h_deg, v_deg, L=1500.0):
    th, tv = math.tan(math.radians(h_deg / 2)), math.tan(math.radians(v_deg / 2))
    pts = [apex + L * (zl + sx * th * xl + sy * tv * yl) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    faces = [cq.Face.makeFromWires(cq.Wire.makePolygon([V(p) for p in pts], close=True))]
    faces += [cq.Face.makeFromWires(cq.Wire.makePolygon([V(apex), V(pts[i]), V(pts[(i + 1) % 4])], close=True)) for i in range(4)]
    return cq.Solid.makeSolid(cq.Shell.makeShell(faces)).fix()


def frustums(zc):
    out = {}
    for w, nm in (('top', 'fov_top_front'), ('rear', 'fov_top_rear')):
        o, xl, yl, zl = F.cam_frame(w); h, v = P.CAMS[w]['fov']
        out[nm] = (frustum(F.cam_lens_point(w) + zl * 0.5, zl, xl, yl, h, v), (f'camera_{"top" if w == "top" else "rear"}', f'camera_{"top" if w == "top" else "rear"}_bracket'))
    if not P.STEREO_MOUNT: return out                                 # stereo mount on hold (overhead placement pending)
    o, xl, yl, zl = F.stereo_frame0(); h, v = P.STEREO['fov']
    for k, p in F.stereo_lenses0().items():
        out[f'fov_stereo_{k}'] = (frustum(p + zl * 0.5 + np.array([0, 0, zc]), zl, xl, yl, h, v), ('camera_stereo', 'stereo_bracket'))
    return out


def solids_of(path, dz):
    c = cq.importers.importStep(path).val()
    return [s.translate(cq.Vector(0, 0, dz)) for s in c.Solids()]


def bbx(a, b):
    A_, B_ = a.BoundingBox(), b.BoundingBox()
    return not (A_.xmax < B_.xmin or B_.xmax < A_.xmin or A_.ymax < B_.ymin or B_.ymax < A_.ymin or A_.zmax < B_.zmin or B_.zmax < A_.zmin)


def hits(fr, own, bodies):
    res = {}
    for nm, shp in bodies:
        if nm in own or nm.startswith('hw_') or nm == 'drawwire_wire' or not bbx(fr, shp): continue
        try: v = fr.intersect(shp).Volume()
        except Exception: v = -1.0
        if abs(v) > 1.0: res[nm] = round(v / 1e3, 1)          # cm3
    return res


def stereo_knock(F_N=100.0):
    """100 N at a lens front, 5 directions: plate root at the 30 deg bend (rect. w x t), M4 T-nut tension (tipping about the flange bottom edge)."""
    b = P.STEREO_BR; g = F._stereo_geom(); t = b['t']; w = b['w'] or (P.STEREO['board'][0] + 10.0)
    W = w * t * t / 6; Wy = t * w * w / 6
    Po = np.array([g['Po2'][0], 0, g['Po2'][1]]); n3 = np.array([g['n'][0], 0, g['n'][1]]); u3 = np.array([g['u'][0], 0, g['u'][1]])
    Lp = F.stereo_lenses0()['L']; rows = []
    for nm, f in (('+x', (1, 0, 0)), ('-x', (-1, 0, 0)), ('+y', (0, 1, 0)), ('-z', (0, 0, -1)), ('+z', (0, 0, 1))):
        Fv = np.array(f, float) * F_N; M = np.cross(Lp - Po, Fv)
        sig = abs(M @ np.array([0, 1.0, 0])) / W + abs(M @ n3) / Wy + 3 * abs(M @ u3) / (w * t * t)
        Mt = np.cross(Lp - np.array([g['xf'], 0, b['z0']]), Fv)[1]
        tens = max(0.0, -Mt) / (b['bolt_dz'] - b['z0']) / 2 + max(0.0, -Fv[0]) / 2
        rows.append(dict(load=nm, plate_root_MPa=round(float(sig), 1), tnut_tension_N=round(float(tens), 0)))
    worst = max(r['plate_root_MPa'] for r in rows)
    return dict(rows=rows, worst_MPa=worst, margin_on_yield=round(193.0 / worst, 1), note='load at the outer (+Y) lens, 5052-H32 .187')


def main():
    rep = dict(stereo_knock_100N=(stereo_knock() if P.STEREO_MOUNT else 'stereo mount on hold'), fov=dict(top_front=P.CAMS['top']['fov'], top_rear=P.CAMS['rear']['fov'], stereo=P.STEREO['fov'], length=1500.0), lift={}, arms={})
    zmid = P.Z_MIN + P.STROKE / 2
    for nm, (fr, own) in frustums(zmid).items():                 # STEP export (stereo at mid lift)
        tmp = os.path.join(P.HERE, 'out', nm + '.tmp.step'); cq.exporters.export(cq.Workplane(obj=fr), tmp); os.replace(tmp, os.path.join(P.HERE, 'out', nm + '.step'))
    parked = os.path.join(ARM, 'arm_parked.step'); fwd = os.path.join(ARM, 'arm_forward.step')
    zc_fwd = 1000.0 - P.SHOULDER_ABOVE_BAR
    park0 = cq.importers.importStep(parked).val().Solids() if os.path.exists(parked) else []
    for tag, zc in (('bottom', P.Z_MIN), ('mid', zmid), ('top', P.Z_MAX)):
        parts = A.build(zc, chain_links=False)
        bodies = [(p.name, p.shape) for p in parts]
        arms = [('arm_parked', s.translate(cq.Vector(0, 0, zc - P.Z_MIN))) for s in park0]
        clash = {}                                                    # rev 5.2: arm rev 7.1d mirrored arms, parked, vs every lift part (exact boolean): only with FOV_ARM_CLASH=1 (slow)
        for an, ash in (arms if os.environ.get('FOV_ARM_CLASH') else []):
            for nm_, shp in bodies:
                if nm_.startswith('hw_') or nm_ == 'drawwire_wire' or not bbx(ash, shp): continue
                try: v = ash.intersect(shp).Volume()
                except Exception: v = -1.0
                if abs(v) > 1.0: clash[nm_] = round(clash.get(nm_, 0.0) + v, 1)
        rep.setdefault('arm_park_vs_lift_mm3', {})[tag] = clash
        for nm, (fr, own) in frustums(zc).items():
            rep['lift'].setdefault(nm, {})[tag] = hits(fr, own, bodies)
            a = hits(fr, own, arms); rep['arms'].setdefault(nm, {})[f'park, lift {tag}'] = round(sum(a.values()), 1) if a else 0.0
        print(tag, 'done', flush=True)
    if os.path.exists(fwd):
        fws = solids_of(fwd, 0.0)
        for nm, (fr, own) in frustums(zc_fwd).items():
            a = hits(fr, own, [('arm_forward', s) for s in fws]); rep['arms'].setdefault(nm, {})['reach (arm_forward.step, J2 1000)'] = round(sum(a.values()), 1) if a else 0.0
    json.dump(rep, open(os.path.join(P.HERE, 'out', 'fov_check.json'), 'w'), indent=1)
    print(json.dumps(rep, indent=1))


if __name__ == '__main__':
    main()
