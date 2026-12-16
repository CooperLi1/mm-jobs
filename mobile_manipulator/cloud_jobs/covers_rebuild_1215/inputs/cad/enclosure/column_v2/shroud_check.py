"""Camera window shroud check (coordinator 2026-11-30: "make the hole for the camera not expose the back").
For C2f (front, lift camera 'top') and C2r (rear):
  1. one valid solid each; overlap 0 with the crown, the lift camera board / bracket and the other crown-area parts; gap shroud mouth -> skin;
  2. FoV: shroud volume inside the camera's own frustum (col.frustum, 90 x 70) and the lift's exported frustum (110 x 85 front / 130 x 100 rear);
  3. line of sight: rays from outside at 0..60 deg off the window normal in every direction (azimuth step 30), aimed at a grid over the window
     region; the first thing each ray hits is classified. OK = crown outside skin (in front of the window wall's inner face), shroud, lens / holder
     (camera body in front of the shroud plate). BAD = anything behind the skin (crown inside faces, board, bracket, lift, cables ...).
     'through' = no hit within 250 mm (looks out through an open gap, e.g. the front U-notch): listed separately with where it went.
Writes out/shroud_check.json. The panes are transparent (ignored)."""
import os, sys, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import col, mesh as M
import fab as LF

def tri_of(shape, tol=0.15):
    P, T = M.tess(shape if not hasattr(shape, 'val') else shape.val(), tol); return P[T]

def raycast(O, D, tris, tmax=250.0, chunk=64):
    """Moller-Trumbore, first hit per ray: returns t (inf = miss) and the triangle index."""
    v0, e1, e2 = tris[:, 0], tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]
    tbest = np.full(len(O), np.inf); ibest = np.full(len(O), -1)
    for a in range(0, len(O), chunk):
        o, d = O[a:a + chunk, None, :], D[a:a + chunk, None, :]
        p = np.cross(d, e2[None]); det = np.einsum('rtk,tk->rt', p, e1)
        ok = np.abs(det) > 1e-12; inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
        s = o - v0[None]; u = np.einsum('rtk,rtk->rt', s, p) * inv
        q = np.cross(s, e1[None]); v = np.einsum('rtk,rtk->rt', np.broadcast_to(d, q.shape), q) * inv
        t = np.einsum('rtk,tk->rt', q, e2) * inv
        hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-6) & (t < tmax)
        t = np.where(hit, t, np.inf); i = t.argmin(1); tb = t[np.arange(len(i)), i]
        tbest[a:a + chunk] = tb; ibest[a:a + chunk] = np.where(np.isfinite(tb), i, -1)
    return tbest, ibest

from matplotlib.path import Path as _Path
_CAV = _Path(np.array(col.rr(col.CX0, col.CX1, col.CHY, col.CRR, col.CRF, col.T_CROWN - 0.3)))
_WRP = _Path(np.array(col.rr(col.X0, col.X1, col.HY, col.R_REAR, col.R_FRONT, col.T_WRAP - 0.3)))
def interior(p):
    """True = the point is INSIDE the crown cavity or the column (the 'back' that must not show); False = on / outside an outer face, or inside a
    carved exterior space (front recess + U-notch, rear pod + slot, e-stop notch / well)."""
    x, y, z = p
    nf = col.NOTCH['front']
    if x > col.CX1 - col.T_CROWN - 0.7 and nf['y'][0] - 0.5 < y < nf['y'][1] + 0.5 and z < nf['z'][1] + 0.5: return False   # front U-notch (exterior)
    if x < col.CX0 + 20.1 and col.POD['y_rear'][0] + col.POD['t'] - 0.1 < y < col.POD['y_rear'][1] - col.POD['t'] + 0.1 and z < col.POD['z'][1]: return False
    e = col.ESTOP_HOLE
    if e['x'][0] - 20 < x < e['x'][1] and e['y'][0] - 2 < y < e['y'][1] + 2 and z > e['z0']: return False
    if col.CZ0 + 0.3 < z < col.CZ1 - col.T_CROWN + 0.3 and _CAV.contains_point((x, y)): return True
    return z < col.WZ1 - 0.3 and _WRP.contains_point((x, y))

def via_estop(o, p):
    """True if the ray segment o -> p crosses the crown's e-stop notch volume inside the crown outline (the source bezel leaves a 2 mm gap there)."""
    e = col.ESTOP_HOLE
    for t in np.linspace(0.0, 1.0, 120):
        q = o + t * (p - o)
        if e['x'][0] - 20 < q[0] < e['x'][1] and e['y'][0] < q[1] < e['y'][1] and e['z0'] < q[2] < col.CZ1 and _CAV.contains_point((q[0], q[1])): return True
    return False

def main():
    res = dict(rule='through the window only the black shroud, the lens or its holder may show (0..60 deg off-axis, all directions)')
    crown = col.crown().val()
    others = dict(cap_ring=col.cap_ring().val(), bracket_p=col.crown_bracket(1), bracket_m=col.crown_bracket(-1), rf_bracket=col.rf_bracket(),
                  coax=col.coax_runs(), handle=col.handle(), bezel=col.bezel(), strip=col.strip(), front_panel=col.front_panel(), front_ribs=col.front_ribs(),
                  wrap=col.wrap())
    z = np.load(os.path.join(HERE, 'cache', 'lift.npz')); LP = z['P'].astype(float); LT = z['T']; LS = z['S']; dz = M._lift_dz(z['B'].copy())
    for which, tag in (('top', 'C2f'), ('rear', 'C2r')):
        r = res[tag] = {}
        sh = col.shroud(which).val(); r['valid'] = sh.isValid(); r['solids'] = len(sh.Solids()); r['volume_cm3'] = round(sh.Volume() / 1e3, 2)
        board = LF.cam_board(which); brk = LF.cam_bracket(which)
        r['overlap_mm3'] = {k: round(sh.intersect(v.val() if hasattr(v, 'val') else v).Volume(), 3) for k, v in
                            [('crown', crown), ('camera_board', board), ('camera_bracket', brk)] + list(others.items())}
        r['min_gap_mm'] = {k: round(sh.distance(v.val() if hasattr(v, 'val') else v), 2) for k, v in [('crown', crown), ('camera_bracket', brk)]}
        cam = col.CAM_F if which == 'top' else col.CAM_R
        r['fov_mm3'] = dict(own_90x70=round(sh.intersect(col.frustum(cam, 400.0).val()).Volume(), 3))
        for k, fr in col.frusta().items():
            if ('rear' in k) == (which == 'rear'): r['fov_mm3'][k] = round(sh.intersect(fr.val()).Volume(), 3)
        # ---- line of sight
        W = col.window(which); f = W['f']; (o, xl, yl, zl), corners = col.lift_cam(which)


        YC = max(abs(W['y'][0]), abs(W['y'][1])) + 60.0; lo = np.array([W['x'] - 60 * f, -YC, 1225]); hi = np.array([W['x'] + 45 * f, YC, 1365]); lo, hi = np.minimum(lo, hi), np.maximum(lo, hi)   # 2026-11-30: was +-90 fixed (scene cropped inside the wider notch)
        groups = [('crown', tri_of(crown)), ('shroud', tri_of(sh))] + ([('shroud', tri_of(col.rear_plug()))] if which == 'rear' else []) + [ ('camera', tri_of(board)), ('camera_bracket', tri_of(brk))]
        groups += [(k, tri_of(v)) for k, v in others.items()]
        lift_t = LP[LT] + [0, 0, dz]; groups.append(('lift', lift_t[~np.isin(LS, (31, 32, 33, 34))]))
        names, tris = [], []
        for n, t in groups:
            keep = ((t.max(1) > lo - 5) & (t.min(1) < hi + 5)).all(1)          # bbox overlap (big panel triangles have far centroids)
            tris.append(t[keep]); names += [n] * int(keep.sum())
        tris = np.concatenate(tris); names = np.array(names)
        ys = np.linspace(W['y'][0] - 3, W['y'][1] + 3, 19); zs = np.linspace(W['z'][0], W['z'][1] + 3, 18)   # over the U-notch, down to its open bottom
        X = W['x']                                                                                  # outer skin plane at the notch
        T = np.array([[X, y, zz] for y in ys for zz in zs]); n0 = np.array([f, 0.0, 0.0])
        rows = []; bad_pts = []
        for th in (0, 10, 20, 30, 40, 50, 60):
            for ph in ([0] if th == 0 else range(0, 360, 30)):
                a, b = math.radians(th), math.radians(ph)
                dout = np.array([f * math.cos(a), math.sin(a) * math.cos(b), math.sin(a) * math.sin(b)])
                O = T + 200.0 * dout; D = np.tile(-dout, (len(T), 1))
                t, i = raycast(O, D, tris, 400.0)
                cls = []
                for k in range(len(T)):
                    if i[k] < 0: cls.append('through'); continue
                    n = names[i[k]]; p = O[k] + t[k] * D[k]; depth = f * (W['x'] - p[0])          # > 0 = behind the window wall's inner face
                    if n == 'shroud': cls.append('ok_shroud')
                    elif n == 'camera':
                        w = (p - o) @ zl; uu, vv = (p - o) @ xl, (p - o) @ yl
                        if w > 1.6 + col.SHROUD['plate'] - 0.5 and max(abs(uu), abs(vv)) < 9.0: cls.append('ok_lens')
                        elif min(math.hypot(uu - a_, vv - b_) for a_, b_ in corners) < col.SHROUD['bore'] / 2 + 0.3: cls.append('ok_screw_head_black_oxide')
                        else: cls.append('BAD_camera_board'); bad_pts.append([round(float(c), 1) for c in p] + [th, ph, n])
                    elif not interior(p) or n == 'cap_ring': cls.append('ok_outside_' + n)          # (C2s faces are cover faces, white, by design)
                    elif n == 'front_panel' and abs(p[2] - (col.PANEL['z'][1] - col.VN_D)) < 2.5 and p[0] > col.X1 - col.PANEL['t'] - 0.2: cls.append('ok_outside_front_panel_notch_edge')   # C8a notch floor + its R2 ends (cut edge)
                    elif via_estop(O[k], p): cls.append('estop_gap_source_bezel')   # entered through the source C3's 2 mm gap (Onshape C3 fills the notch to the skin)
                    else: cls.append('BAD_' + n); bad_pts.append([round(float(c), 1) for c in p] + [th, ph, n])
                u_, c_ = np.unique(cls, return_counts=True); rows.append(dict(theta=th, phi=ph, **{k: int(v) for k, v in zip(u_, c_)}))
        tot = {}
        for row in rows:
            for k, v in row.items():
                if k not in ('theta', 'phi'): tot[k] = tot.get(k, 0) + v
        r['los_totals'] = tot; r['los_bad'] = sum(v for k, v in tot.items() if k.startswith('BAD')); r['los_rays'] = int(sum(tot.values()))
        r['los_bad_points'] = bad_pts[:60]; r['los_rows'] = rows
        print(tag, {k: r[k] for k in ('valid', 'solids', 'volume_cm3', 'overlap_mm3', 'min_gap_mm', 'fov_mm3', 'los_totals', 'los_bad')}, flush=True)
        if bad_pts: print('  bad sample:', bad_pts[:12])
    res['ok'] = all(res[t]['valid'] and res[t]['solids'] == 1 and res[t]['los_bad'] == 0 and all(v < 0.01 for v in res[t]['overlap_mm3'].values()) for t in ('C2f', 'C2r'))
    json.dump(res, open(os.path.join(HERE, 'out', 'shroud_check.json'), 'w'), indent=1)
    print('SHROUD_CHECK', 'PASS' if res['ok'] else 'FAIL')

if __name__ == '__main__':
    main()
