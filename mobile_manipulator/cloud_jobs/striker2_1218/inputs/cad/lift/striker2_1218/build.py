"""2026-12-18 striker v2 (user: striker 2 mm further from the extrusion; M5 nyloc pocket 8.15 true AF).
Exports the new striker (robot frame STEP / STL), measures the pocket, the clearance to every fixed screw head over the full travel (old vs new),
and renders the striker / switch / mount / screw heads at the lower trip pose."""
import os, sys, json, math
H = os.path.dirname(os.path.abspath(__file__)); LIFT = os.path.dirname(H); sys.path.insert(0, LIFT)
import cadquery as cq, params_lift as P, fab as F, assembly as A, limit as L
O = os.path.join(H, 'out'); os.makedirs(O, exist_ok=True); R = {}
def sol(x): return x.val() if isinstance(x, cq.Workplane) else x
new = sol(F.striker0())
xb_new = P.STRIKER_X[1]
P.STRIKER_X = (P.STRIKER_X[0], P.SW_X_MID + 7.0); old = sol(F.striker0()); P.STRIKER_X = (P.STRIKER_X[0], xb_new)
for n, s in (('striker_v2', new), ('striker_v1_old', old)):
    bb = s.BoundingBox(); R[n] = dict(vol=round(s.Volume(), 2), solids=len(s.Solids()), bb_min=[round(v, 3) for v in (bb.xmin, bb.ymin, bb.zmin)], bb_max=[round(v, 3) for v in (bb.xmax, bb.ymax, bb.zmax)])
cq.exporters.export(cq.Workplane().add(new), os.path.join(O, 'striker_v2.step'))
cq.exporters.export(cq.Workplane().add(new), os.path.join(O, 'striker_v2.stl'), tolerance=0.01, angularTolerance=0.1)
# pocket width measured on the drawn solid: probe line along X through each nut-pocket centre (mid pocket depth in y, nut centre z)
pk = []
for x, dz in P.STRIKER_SCREWS:
    y = P.STRIKER_Y[0] + P.STRIKER_NUT_Y + P.NYLOC_H[5] / 2; z = dz + 3.0          # above the bore (bore r 2.75), inside the slot
    xs = [P.STRIKER_X[0] + 0.01 * i for i in range(int((P.STRIKER_X[1] - P.STRIKER_X[0]) / 0.01))]
    inside = [new.isInside(cq.Vector(xx, y, z), 1e-4) for xx in xs]
    gaps, run = [], None
    for xx, ins in zip(xs, inside):
        if not ins and run is None: run = xx
        if ins and run is not None: gaps.append((run, xx)); run = None
    g = [b - a for a, b in gaps if a - 0.5 < x < b + 0.5]
    pk.append(dict(x=x, z_probe=z, width=round(g[0], 3) if g else None))
R['m5_pocket_width_measured'] = pk
# trip pose build + sweep clearance to the fixed screw heads (rigid carriage: translate the striker)
zc0 = P.ZC_STOP_LO
parts = {p.name: p for p in A.build(zc0, chain_links=False)}
heads = parts['hw_fixed_heads'].shape; st = parts['striker'].shape
ob = old.translate(cq.Vector(0, 0, zc0))     # striker0 is in carriage coords (dz from the bar top)
nb = new.translate(cq.Vector(0, 0, zc0))
R['striker_in_asm_matches_new'] = abs(st.Volume() - new.Volume()) < 0.01
zs = [zc0 + i * (P.ZC_STOP_HI - zc0) / 400 for i in range(401)]
for n, s in (('old', ob), ('new', nb)):
    best = (1e9, None)
    for z in zs:
        d = s.translate(cq.Vector(0, 0, z - zc0)).distance(heads)
        if d < best[0]: best = (d, z)
    R[f'min_clear_to_fixed_heads_{n}'] = dict(mm=round(best[0], 3), at_zc=round(best[1], 1))
    print(n, R[f'min_clear_to_fixed_heads_{n}'], flush=True)
# trip kinematics + CAD distances at the 3 poses, both switches
for nm in ('lo', 'hi'):
    r = L.report(nm); sgn = L.SWITCHES[nm]['sd']; c = {}
    for label, zc in (('before_contact', r['zc_contact'] + sgn * 3.0), ('trip', r['zc_trip']), ('hard_stop', r['zc_stop'])):
        pp = {p.name: p for p in A.build(zc, chain_links=False)}
        d = lambda a, b: round(pp[a].shape.distance(pp[b].shape), 3)
        c[label] = dict(zc=round(zc, 2), striker_to_roller=d('striker', f'switch_lever_{nm}'), striker_to_switch_body=d('striker', f'limit_switch_{nm}'), striker_to_mount=d('striker', f'switch_mount_{nm}'), striker_to_fixed_heads=d('striker', 'hw_fixed_heads'))
    R[f'trip_{nm}'] = dict(kin={k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k != 'lever_deg'}, cad=c)
json.dump(R, open(os.path.join(O, 'build.json'), 'w'), indent=1, default=str); print(json.dumps(R, indent=1, default=str), flush=True)
# render at the lower trip pose
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
pp = {p.name: p for p in A.build(R['trip_lo']['kin']['zc_trip'], chain_links=False)}
box = cq.Solid.makeBox(80, 90, 110, cq.Vector(-100, -130, P.ZC_STOP_LO - 90))
sel = [('striker', '#d62728'), ('limit_switch_lo', '#222222'), ('switch_lever_lo', '#888888'), ('switch_mount_lo', '#1f77b4'), ('hw_fixed_heads', '#ff9900'), ('upright_4080_R', '#bbbbbb')]
def tris(shape):
    try: s = shape.intersect(box)
    except Exception: s = shape
    v, f = s.tessellate(0.1, 0.3); v = np.array([[p.x, p.y, p.z] for p in v]); return v[np.array(f)] if len(f) else None
T = [(tris(pp[n].shape), c) for n, c in sel if n in pp]
for vname, (el, az) in dict(top=(90, -90), iso=(25, -130), side=(0, -90)).items():
    fig = plt.figure(figsize=(9, 8)); ax = fig.add_subplot(111, projection='3d')
    for t, c in T:
        if t is not None: ax.add_collection3d(Poly3DCollection(t, facecolor=c, edgecolor='k', linewidths=0.05, alpha=0.9))
    ax.set_xlim(-100, -20); ax.set_ylim(-130, -40); ax.set_zlim(P.ZC_STOP_LO - 90, P.ZC_STOP_LO - 10); ax.view_init(el, az); ax.set_box_aspect((80, 90, 80))
    ax.set_xlabel('x'); ax.set_ylabel('y'); ax.set_title(f'striker v2 (red) at lower trip, {vname}: heads orange, mount blue, switch black')
    fig.savefig(os.path.join(O, f'render_{vname}.png'), dpi=110); plt.close(fig)
print('done', flush=True)
