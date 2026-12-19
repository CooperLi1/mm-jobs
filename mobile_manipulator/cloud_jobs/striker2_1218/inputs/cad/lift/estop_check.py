"""rev 5.1c rear e-stop: 300 N palm strike on the head (hand calc) + rear-camera view test. python estop_check.py -> out/estop_check.json"""
import json, math, os
import numpy as np
import params_lift as P
import fab as F

def strike(F_N=300.0):
    e = P.ESTOP_REAR; g = F._estop_geom(); t, w = e['t'], e['w']; W = w * t * t / 6; Wy = t * w * w / 6
    H = F.estop_point()                                              # head top centre
    n3 = np.array([g['n'][0], 0, g['n'][1]])
    Po2 = np.array([g['Po2'][0], e['y'], g['Po2'][1]]); C1 = np.array([g['C1'][0], e['y'], g['C1'][1]])
    rows = []
    for nm, f in (('along the axis (palm on the head)', -n3), ('from behind, horizontal', np.array([1.0, 0, 0])), ('from above, vertical', np.array([0, 0, -1.0])),
                  ('sideways (+-y) at the head', np.array([0, 1.0, 0]))):
        Fv = f * F_N
        M2 = np.cross(H - Po2, Fv); s2 = abs(M2[1]) / W + (abs(M2[0]) + abs(M2[2])) / Wy + 3 * 0 / 1      # plate root at bend 2 (bending about y; lateral as strong-axis)
        M1 = np.cross(H - C1, Fv); s1 = abs(M1[1]) / W + math.hypot(M1[0], M1[2]) / Wy               # arm root at bend 1
        # flange on the upright: tipping about the flange bottom (z0) or top-of-contact (upright top) edge; bolts at bolts_z
        zb = sorted(e['bolts_z']); tens = 0.0
        for edge in (e['z0'], 1206.1):
            Mt = np.cross(H - np.array([P.XB, e['bolt_y'], edge]), Fv)[1]
            sign = 1 if edge == e['z0'] else -1                           # positive My about the bottom edge pulls the top away from the face
            lev = [abs(z - edge) for z in zb]
            if sign * Mt > 0: tens = max(tens, sign * Mt * max(lev) / sum(l * l for l in lev))
        shear = math.hypot(Fv[1], Fv[2]) / 2
        rows.append(dict(load=nm, plate_root_MPa=round(float(s2), 1), arm_root_MPa=round(float(s1), 1), bolt_tension_N=round(float(tens), 0), slip_per_nut_N=round(float(shear), 0)))
    worst = max(max(r['plate_root_MPa'], r['arm_root_MPa']) for r in rows)
    return dict(rows=rows, worst_MPa=worst, margin_on_yield_5052=round(193.0 / worst, 2),
                bolt_max_N=max(r['bolt_tension_N'] for r in rows),
                note='5052-H32 .187 x 50 wide, yield 193 MPa; 40-3915 at 12 N.m ~7.5 kN preload (SCREW_TYPES): friction per nut ~1.1 kN at mu 0.15; M8 8.8 proof 16.9 kN')

def rear_view():
    """Is any e-stop / bracket bounding-box corner inside the rear camera's 90 x 73.7 deg frustum?"""
    o, xl, yl, zl = F.cam_frame('rear'); L = F.cam_lens_point('rear'); v = P.VCAM_BOARD
    th, tv = math.tan(math.radians(v['fov_h'] / 2)), math.tan(math.radians(v['fov_v'] / 2))
    hit = []
    for shp, nm in ((F.estop_rear(), 'estop'), (F.estop_bracket()[0], 'bracket')):
        vs, _ = shp.tessellate(0.5)                                  # every mesh vertex of the real surfaces
        for v_ in vs:
            d = np.array([v_.x, v_.y, v_.z]) - L; f = d @ zl
            if f > 0 and abs(d @ xl) / f <= th and abs(d @ yl) / f <= tv:
                hit.append((nm, round(v_.x, 1), round(v_.y, 1), round(v_.z, 1)))
    return dict(any_corner_in_view=bool(hit), corners=hit[:20], method='all tessellation vertices vs the rear camera frustum')

if __name__ == '__main__':
    r = dict(strike_300N=strike(), rear_camera=rear_view(), head_top=[round(float(c), 1) for c in F.estop_point()])
    json.dump(r, open(os.path.join(P.HERE, 'out', 'estop_check.json'), 'w'), indent=1); print(json.dumps({k: v for k, v in r.items() if k != 'rear_camera'}, indent=1)); print('rear cam sees it:', r['rear_camera']['any_corner_in_view'])
