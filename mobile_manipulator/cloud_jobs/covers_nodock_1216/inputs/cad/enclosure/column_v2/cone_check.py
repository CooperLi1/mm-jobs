"""Camera FOV clearance check (user 2026-11-30: "these camera covers block the view, make the opening around them larger").

For every camera in the column / crown / carriage enclosures, every enclosure surface must stay >= MARGIN_MM outside the camera's view volume,
with tolerances:
  - view volume = rectangular frustum from the lens ENTRANCE PUPIL (lens front - PUPIL_BACK along the axis) with half angles
      H/2 + MARGIN_DEG + tol_deg and V/2 + MARGIN_DEG + tol_deg. H and V are the rectilinear upper bound from the datasheet diagonal and the
      sensor aspect (a barrel-distorted lens has smaller H / V for the same D), so the frustum corners reach >= D/2 + MARGIN_DEG: the full
      diagonal of the image plus the margin. (A circular cone of D/2 + 5 deg would put the column face itself in 'view' straight under the
      front camera, where the rectangular sensor sees nothing.)
  - lens position tolerance: a ball of radius tol_mm round the pupil (Minkowski sum: clearance - tol_mm), tol_deg on the axis (bracket bend,
      lens tilt in the M12 holder).
      own  = parts carried by the camera board itself (C2f / C2r shrouds, stereo hood + mask): 2.5 mm (focus thread +-2, centring +-1), 0.5 deg
      fixed = everything else (crown, ring, panels, carriage covers, kit): 4.0 mm (+ bracket position +-1.5), 1.0 deg (bracket bend)
  - clearance = max(signed distance to the 4 side planes, -h) - tol_mm: a lower bound of the true distance (conservative).
Near = surface within NEAR mm of the pupil (the cover round the camera). Moving carriage parts are checked at the 11 check2 heights (information:
the carriage in the front camera's image is a known, accepted item, OPEN_ISSUES #10 / #15).
Writes out/cone_check.json (+ per-part minimum clearance per camera). Run: python cone_check.py [tag]  (tag goes into the json name)."""
import os, sys, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
CV2 = os.path.join(os.path.dirname(HERE), 'carriage_v2'); sys.path.insert(0, CV2)
import col, mesh as M

MARGIN_DEG, MARGIN_MM, PUPIL_BACK, NEAR = 5.0, 3.0, 2.0, 350.0
TOL = dict(own=(2.5, 0.5), fixed=(4.0, 1.0))
HEIGHTS = [379.7, 460.9, 542.2, 623.5, 704.8, 786.1, 867.3, 948.6, 1029.9, 1111.2, 1192.4]

def hv_from_d(D, aw, ah):
    t = math.tan(math.radians(D / 2)); n = math.hypot(aw, ah)
    return 2 * math.degrees(math.atan(t * aw / n)), 2 * math.degrees(math.atan(t * ah / n))

CAMS = dict(
    front=dict(H=col.VIEW['top']['H'], V=col.VIEW['top']['V'], D=col.VIEW['top']['D'], basis=col.VIEW['top']['basis'] + ', OV2710 16:9, rectilinear bound'),
    rear=dict(H=col.VIEW['rear']['H'], V=col.VIEW['rear']['V'], D=col.VIEW['rear']['D'], basis=col.VIEW['rear']['basis'] + ', 16:9, rectilinear bound'),
    stereo=dict(H=65.0, V=43.0, D=74.0, basis='Waveshare AR0144 stereo datasheet: 74 D / 65 H / 43 V (electrical/CAMERAS.md)'))
assert (MARGIN_DEG, MARGIN_MM, PUPIL_BACK) == (col.VIEW['margin_deg'], col.VIEW['margin_mm'], col.VIEW['pupil_back']) and TOL == col.VIEW['tol']

def lift_pupil(which):
    (o, xl, yl, zl), _ = col.lift_cam(which); v = col.L.VCAM_BOARD
    front = o + (v['t'] + v['holder'][2] + v['lens'][1]) * zl
    return front - PUPIL_BACK * zl, xl, yl, zl

def stereo_pupils():
    import sleeve2 as S, g2 as G
    B, u, n = S._cam_frame(); c = G.CAM; B, u, n = (np.array(q.toTuple()) for q in (B, u, n)); y = np.array([0.0, 1.0, 0.0])
    out = {}
    for nm, sy in (('stereo_L', 1), ('stereo_R', -1)):
        front = B + (c['standoff'] + c['depth']) * n + c['bc'] * u + sy * c['base'] / 2 * y
        out[nm] = (front - PUPIL_BACK * n, y, u, n)      # carriage coords (z relative to the bar top)
    return out

def clearance(X, a, xl, yl, zl, ah, av):
    """lower bound of the distance from X to the frustum (negative = inside)."""
    V = X - a; h = V @ zl; x = V @ xl; y = V @ yl
    d = np.maximum.reduce([x * math.cos(ah) - h * math.sin(ah), -x * math.cos(ah) - h * math.sin(ah),
                           y * math.cos(av) - h * math.sin(av), -y * math.cos(av) - h * math.sin(av), -h])
    return d

def near_samples(P, T, a, rad, step=1.0):
    if P is None or len(T) == 0: return np.zeros((0, 3))
    A_, B_, C_ = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    c = (A_ + B_ + C_) / 3; r = np.maximum.reduce([np.linalg.norm(A_ - c, axis=1), np.linalg.norm(B_ - c, axis=1), np.linalg.norm(C_ - c, axis=1)])
    k = np.linalg.norm(c - a, axis=1) - r < rad
    if not k.any(): return np.zeros((0, 3))
    A_, B_, C_ = A_[k], B_[k], C_[k]; ar = 0.5 * np.linalg.norm(np.cross(B_ - A_, C_ - A_), axis=1)
    m = np.maximum(1, np.ceil(ar / step ** 2)).astype(int); idx = np.repeat(np.arange(len(ar)), m)
    rng = np.random.default_rng(1); u, v = rng.random(len(idx)), rng.random(len(idx)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]
    S_ = A_[idx] + u[:, None] * (B_[idx] - A_[idx]) + v[:, None] * (C_[idx] - A_[idx])
    return np.vstack([A_, B_, C_, S_])

def evaluate(cam, a, xl, yl, zl, groups, rad=NEAR):
    """groups: list of (name, P, T, tolkind). Returns {name: worst clearance - required (>= 0 OK), point}."""
    c = CAMS[cam]; out = {}
    for name, P, T, kind in groups:
        r_mm, r_deg = TOL[kind]
        ah, av = (math.radians(q / 2 + MARGIN_DEG + r_deg) for q in (c['H'], c['V']))
        X = near_samples(P, T, a, rad)
        if not len(X): continue
        d = clearance(X, a, xl, yl, zl, ah, av) - r_mm; i = int(d.argmin())
        # also the plain (no margin, no tolerance) visibility: is it in the nominal image at all?
        ah0, av0 = (math.radians(q / 2) for q in (c['H'], c['V'])); d0 = clearance(X, a, xl, yl, zl, ah0, av0)
        out[name] = dict(clear=round(float(d[i]), 2), slack=round(float(d[i] - MARGIN_MM), 2), at=[round(float(q), 1) for q in X[i]],
                         tol=kind, in_nominal_image=bool((d0 < 0).any()))
    return out

if __name__ == '__main__':
    tag = sys.argv[1] if len(sys.argv) > 1 else 'now'
    F = [f for f in M.fixed() if not f['lift'] and f['P'] is not None and not f['name'].startswith('render')]
    R = dict(rules=dict(margin_deg=MARGIN_DEG, margin_mm=MARGIN_MM, pupil_back=PUPIL_BACK, tol=TOL, near=NEAR,
                        cams={k: dict(H=round(v['H'], 1), V=round(v['V'], 1), D=v['D'], basis=v['basis']) for k, v in CAMS.items()}), cams={})
    own = {'top': 'C2f', 'rear': 'C2r '}
    for cam, which in (('front', 'top'), ('rear', 'rear')):
        a, xl, yl, zl = lift_pupil(which)
        grp = [(f['name'], f['P'], f['T'], 'own' if f['name'].startswith(own[which].strip() + ' ') else 'fixed') for f in F]
        res = evaluate(cam, a, xl, yl, zl, grp)
        R['cams'][cam] = dict(pupil=[round(float(q), 2) for q in a], axis=[round(float(q), 4) for q in zl], parts=res)
    # stereo pair (carriage coords): kit + sleeve, all co-moving
    import scene2 as SC
    Sv = SC.sleeve('B')
    grp = []
    for k, (P, T) in Sv['kit'].items():
        if k in ('camera', 'usb'): continue
        grp.append(('KIT ' + k, P, T, 'own' if k in ('hood', 'mask', 'standoffs') else 'fixed'))
    for p in Sv['parts']:
        if p['name'].startswith('PL'): continue
        grp.append((p['name'], p['P'], p['T'], 'fixed'))
    for nm, (a, xl, yl, zl) in stereo_pupils().items():
        R['cams'][nm] = dict(pupil=[round(float(q), 2) for q in a], axis=[round(float(q), 4) for q in zl], parts=evaluate('stereo', a, xl, yl, zl, grp, rad=600.0))
    # moving carriage parts in the column cameras' views (information)
    info = {}
    for cam, which in (('front', 'top'), ('rear', 'rear')):
        a, xl, yl, zl = lift_pupil(which); worst = {}
        for bar in HEIGHTS:
            g = [(p['name'], p['P'] + [0, 0, bar], p['T'], 'fixed') for p in Sv['parts'] if not p['name'].startswith('PL')]
            g += [('KIT ' + k, P + [0, 0, bar], T, 'fixed') for k, (P, T) in Sv['kit'].items()]
            for n, r in evaluate(cam, a, xl, yl, zl, g, rad=1500.0).items():
                if r['slack'] < 0 and (n not in worst or r['slack'] < worst[n]['slack']): worst[n] = dict(r, bar=bar)
        info[cam] = worst
    R['moving_carriage_in_view'] = info
    for cam, v in R['cams'].items():
        bad = {n: r for n, r in v['parts'].items() if r['slack'] < 0}
        v['ok'] = not bad; v['worst'] = min(v['parts'].items(), key=lambda kv: kv[1]['slack']) if v['parts'] else None
        print(f'== {cam}: pupil {v["pupil"]} {"OK" if not bad else "FAIL"}')
        for n, r in sorted(v['parts'].items(), key=lambda kv: kv[1]['slack'])[:8]:
            print(f'   {r["slack"]:8.2f} slack (clear {r["clear"]:7.2f}, {r["tol"]}) {"IN-IMAGE " if r["in_nominal_image"] else ""}{n[:60]} at {r["at"]}')
    for cam, w in info.items():
        print(f'-- moving carriage parts inside the {cam} view volume (information):', {n: (r['slack'], r['bar']) for n, r in w.items()})
    json.dump(R, open(os.path.join(HERE, 'out', f'cone_check_{tag}.json'), 'w'), indent=1, default=str)
    print('CONE_CHECK', 'PASS' if all(v['ok'] for v in R['cams'].values()) else 'FAIL')
