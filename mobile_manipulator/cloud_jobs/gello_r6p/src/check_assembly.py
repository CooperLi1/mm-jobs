"""Assembly-access check for leader_arm.py (rev2). Run on the remote Mac: python check_assembly.py -> out/assembly_<tag>.json
Build order: handle closed first, then joints DISTAL -> PROXIMAL (J6, J5, J4, forearm lap, J3, J2, J1). When joint j is closed,
its parent link is bare except its own other prints, and everything distal of it is already built (it can be turned to any angle
inside its stops). For each joint the tool envelopes below must be free of every part that is already there:
  - nyloc: 13 mm socket + extension, d20, from the nut out 100 mm along the axis (cover frame + lid not on yet)
  - lid screws: 4 x hex key / screw path, d7, from the lid face out 60 mm (an M3x50 must go in straight from outside)
The joint's own angle is tried at lo / mid / hi (+-5 deg inside the stops); the best is reported.
Forearm lap: M3x12 head path d7 out 50 from the outboard face, nut pocket path d8 out 15 from the inboard face (riser + beam only)."""
import sys, os, json
sys.argv = sys.argv[:1]
import leader_arm as LA
import cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp

def vol(s):
    p = GProp_GProps(); BRepGProp.VolumeProperties_s(s.wrapped, p); return p.Mass()

def common(a, b):
    c = BRepAlgoAPI_Common(a.wrapped, b.wrapped); c.Build()
    if not c.IsDone(): raise RuntimeError('boolean Common failed')
    return vol(cq.Shape.cast(c.Shape()))

_cb = cq.Workplane().box(10, 10, 10).val(); assert common(_cb, _cb.translate(cq.Vector(5, 0, 0))) > 400, 'canary: a known 500 mm3 overlap must be found'   # 12-14 review

def val(x): return x.val() if isinstance(x, cq.Workplane) else x

links = LA.build_links()
parent_of = {'J1': 0, 'J2': 1, 'J3': 2, 'J4': 3, 'J5': 4, 'J6': 5}
parts = {}
for k, v in links.items():
    parts[k] = (v, int(k[4]))
for li, d in LA.EXTRA.items():
    for k, v in d.items():
        parts[k] = (val(v), li)
for j in LA.CHAIN:
    hw, pr = LA.module_parts(j); p = parent_of[j]
    for k, v in pr.items():
        parts['%s_%s' % (j, k)] = (v, p + 1 if k == 'magnet_cap' else p)
    parts['%s_board' % j] = (LA.board_world(j), p)
    for k, v in hw.items():
        child = p + 1 if k in ('bolt', 'nyloc', 'washer0', 'washer1', 'washer2', 'washer3', 'washer4', 'magnet') else p
        parts['%s_%s' % (j, k)] = (v, child)

DEFAULT = {'J3': -10.0}
def tools(j):
    O, n = LA.J[j]['O'], LA.J[j]['n']
    t = {'nyloc_socket_d20': LA.to_world(LA.cyl(20.0, LA.Z_NUT[0] - 0.5, LA.Z_NUT[0] + 100.0), O, n)}
    for i, (sx, sy) in enumerate([(-1, -1), (1, -1), (1, 1), (-1, 1)]):
        t['lid_m3_%d_d7' % i] = LA.to_world(LA.cyl(7.0, LA.LID_OUT + 0.3, LA.LID_OUT + 60.0, sx * LA.SCREW_XY, sy * LA.SCREW_XY), O, n)
    return t

report = {}
for j in ['J6', 'J5', 'J4', 'J3', 'J2', 'J1']:
    p = parent_of[j]; lo, hi = LA.J[j]['lim']
    present = {k: (s, li) for k, (s, li) in parts.items() if li >= p and not k.startswith(j + '_')}
    best = None
    for qj in (lo + 5, (lo + hi) / 2, hi - 5):
        q = dict(DEFAULT); q[j] = qj
        locs = LA.pose_locs(q)
        placed = {k: s.moved(locs[li]) for k, (s, li) in present.items()}
        res = {}
        for tn, ts in tools(j).items():
            ts = ts.moved(locs[p])
            hits = {}
            for k, s in placed.items():
                v = common(ts, s)
                if v > 1.0:
                    hits[k] = round(v, 1)
            res[tn] = hits
        nbad = sum(len(h) for h in res.values())
        if best is None or nbad < best[0]:
            best = (nbad, qj, res)
    report[j] = dict(q_tried_best=best[1], blocked=best[0], tools=best[2])
    print(j, 'q=%.0f' % best[1], 'blocked tool/part pairs:', best[0], {t: h for t, h in best[2].items() if h})

# forearm half-lap (riser + beam print only)
fore = {k: s for k, (s, li) in parts.items() if k.startswith('link3_forearm') or k.startswith('L3_')}
lap = {}
for i in range(2):
    scr = parts['L3_m3x14_%d' % i][0]; bb = scr.BoundingBox(); x, z = (bb.xmin + bb.xmax) / 2, (bb.zmin + bb.zmax) / 2
    yo, yi = LA.Y3 + LA.SOCK_W / 2, LA.Y3 - LA.SOCK_W / 2
    for tn, ts in (('head_path_d7', LA.ycyl(7.0, x, z, yo + 3.2, yo + 50.0)), ('nut_path_d8', LA.ycyl(8.0, x, z, yi - 15.0, yi - 0.1))):
        lap['%s_%d' % (tn, i)] = {k: round(common(ts, s), 1) for k, s in fore.items() if common(ts, s) > 1.0}
report['forearm_lap'] = lap
print('forearm lap', lap)
json.dump(report, open(os.path.join(LA.OUT, 'assembly_%s.json' % LA.TAG), 'w'), indent=1)
print('done')
