"""Camera image share of the sleeve vs the bare carriage + parked arms (point-splat z-buffer), for the lift's top cameras (fov_top_*.step, apex = the
single vertex near the camera) at 6 heights, and for the wrist cameras in the table_top pose. -> out/fov2.json"""
import os, json, math
import numpy as np, cadquery as cq
import g2 as G, scene2 as SC
S = SC.sleeve('B')
pts = lambda P, T, s=3.0: SC.samples(np.asarray(P, float), np.asarray(T), s)
SP = np.vstack([pts(p['P'], p['T']) for p in S['parts']])
LP, LT, LMOV, LBAR = SC.lift(); mov = pts(LP, LT[LMOV]) - [0, 0, LBAR]
Pa, Ta = SC.arm('parked'); arm = pts(Pa, Ta)
def frame(apex, far):
    ax = far.mean(0) - apex; ax /= np.linalg.norm(ax); up = np.array([0, 0, 1.0]); up = up - ax * (up @ ax); up /= np.linalg.norm(up); rt = np.cross(ax, up)
    v = far - apex; z = v @ ax; th = np.abs(v @ rt / z).max(); tv = np.abs(v @ up / z).max(); return ax, up, rt, th, tv
def share(apex, ax, up, rt, th, tv, groups, W=320, H=240):
    zb = np.full((H, W), 1e12); lab = np.full((H, W), -1)
    for gi, A in enumerate(groups):
        v = A - apex; z = v @ ax; m = z > 30; v, z = v[m], z[m]
        u = (v @ rt) / z / th; w = (v @ up) / z / tv; m = (np.abs(u) < 1) & (np.abs(w) < 1)
        ix = ((u[m] + 1) / 2 * (W - 1)).astype(int); iy = ((1 - w[m]) / 2 * (H - 1)).astype(int); zz = z[m]
        o = np.argsort(-zz); ix, iy, zz = ix[o], iy[o], zz[o]
        c = zz < zb[iy, ix]; zb[iy[c], ix[c]] = zz[c]; lab[iy[c], ix[c]] = gi
    return [round(100.0 * float((lab == g).mean()), 2) for g in range(len(groups))]
R = {}
for nm, cam in (('fov_top_front', (107, 0, 1300)), ('fov_top_rear', (-131, 0, 1300))):
    V = np.array([v.toTuple() for v in cq.importers.importStep(os.path.join(G.CAD, 'lift', 'out', nm + '.step')).val().Vertices()])
    i = int(np.argmin(np.linalg.norm(V - np.array(cam), axis=1))); apex = V[i]; far = np.delete(V, i, 0)
    ax, up, rt, th, tv = frame(apex, far); rows = []
    for bar in np.linspace(G.B_LOW - G.OT_LO, G.B_HIGH + G.OT_HI, 6):
        a = share(apex, ax, up, rt, th, tv, [arm + [0, 0, bar], mov + [0, 0, bar], SP + [0, 0, bar]])
        b = share(apex, ax, up, rt, th, tv, [arm + [0, 0, bar], mov + [0, 0, bar]])
        rows.append(dict(bar=round(float(bar)), sleeve_visible_pct=a[2], bare_carriage_arms_pct=round(b[0] + b[1], 2), total_with_sleeve_pct=round(sum(a), 2),
                         added_by_sleeve_pct=round(sum(a) - (b[0] + b[1]), 2)))
    R[nm] = dict(apex=apex.round(1).tolist(), half_angles_deg=[round(math.degrees(math.atan(th)), 1), round(math.degrees(math.atan(tv)), 1)], rows=rows)
# wrist cameras, table_top (the only pose whose frustum reaches the sleeve)
q = G.G1.POSES['table_top']; rows = []
for side in (1, -1):
    qq = q if side > 0 else [-q[0], q[1], q[2], q[3], -q[4], -q[5]]
    p = G.G1.fk(qq, 0.0, side); d = p[6] - p[5]; d /= np.linalg.norm(d); o = p[5] + 30 * d
    up0 = np.cross(d, [0, 0, 1.0]); up0 = up0 / np.linalg.norm(up0); upv = np.cross(up0, d)
    th = tv = 1.0
    a = share(o, d, upv, np.cross(d, upv), th, tv, [mov, SP]); b = share(o, d, upv, np.cross(d, upv), th, tv, [mov])
    rows.append(dict(side=side, sleeve_visible_pct=a[1], bare_carriage_pct=b[0], added_by_sleeve_pct=round(a[0] + a[1] - b[0], 2)))
R['wrist_table_top_90x90'] = rows
json.dump(R, open(os.path.join(G.HERE, 'out', 'fov2.json'), 'w'), indent=1); print(json.dumps(R, indent=1))
