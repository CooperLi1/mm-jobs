"""The 3 M2x8 per top camera: heads on the shroud plate, along the view axis, through the shroud and the board into standoffs on the lift's camera strip.
Frame and corners come from the lift source (fab.cam_frame, cam_corners), read without CadQuery. usage: cams.py  (measures bore, clear way and plate in the built shrouds)"""
import os, re, sys, math, types, importlib.util, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); LIFT = os.path.abspath(os.path.join(H, '..', '..', 'lift'))


def _src():
    sp = importlib.util.spec_from_file_location('params_lift', os.path.join(LIFT, 'params_lift.py')); P = importlib.util.module_from_spec(sp); sp.loader.exec_module(P)
    t = open(os.path.join(LIFT, 'fab.py')).read(); g = dict(P=P, _np=np, np=np, math=math)
    for f in ('_frame', '_cam_geom', 'cam_frame', 'cam_corners'):
        m = re.search(r'^def %s\(.*?(?=^\S)' % f, t, re.S | re.M); exec(m.group(0), g)
    return P, g


def screws(plate=2.0):
    """[(name, head seat point, unit vector into the joint)]; 1.6 board + shroud plate"""
    P, g = _src(); R = []
    for w, n in (('top', 'front'), ('rear', 'rear')):
        o, x, y, z = [np.asarray(a, float) for a in g['cam_frame'](w)]
        for i, (u, v) in enumerate(g['cam_corners'](w)): R.append((f'shroud {n} {i + 1}', tuple(o + u * x + v * y + (P.VCAM_BOARD['t'] + plate) * z), tuple(-z)))
    return R


if __name__ == '__main__':
    import fitting as F, column as C
    PC = C.parts()
    for k in ('shroud_front', 'shroud_rear'):
        S = F.load('column', k, PC.get(k) or C.internals()[k])
        for n, p, d in screws():
            if k.split('_')[1] not in n: continue
            p, d = np.array(p), np.array(d); u = np.cross(d, [0, 1, 0]); u /= np.linalg.norm(u); v = np.cross(d, u); a = np.linspace(0, 2 * np.pi, 24, endpoint=False); out = []
            for r in (0.9, 1.4, 2.0, 2.4, 3.0):
                ring = u * (r * np.cos(a))[:, None] + v * (r * np.sin(a))[:, None]; T = np.arange(-4.0, 90.0, 0.25); hit = [t for t in T if len(S.inside(p - d * t + ring)) > 2]
                out.append((r, [round(hit[0], 2), round(hit[-1], 2)] if hit else None))
            print(k, n, p.round(1).tolist(), 'material at radius r over the way t (0 = head seat, + = outwards):', out)
