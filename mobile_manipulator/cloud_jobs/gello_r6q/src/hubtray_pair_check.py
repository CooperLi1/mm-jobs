"""Fast check (bbox only, conservative): the hub tray region (tray + boards + hardware + keep-outs) vs every part of both arms
in every pair.py pose. A bbox gap > 0 everywhere is a pass without any boolean. pair.py does the exact check on the next cloud run."""
import os, sys, json
sys.argv = sys.argv[:1]
import leader_arm as LA
import cadquery as cq
import hub_tray as HT
YJ1 = 238.0
def val(x): return x.val() if isinstance(x, cq.Workplane) else x
def bb(s):
    b = s.BoundingBox(); return (b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax)
links = LA.build_links()
parts = {k: (v, int(k[4])) for k, v in links.items()}
for li, d in LA.EXTRA.items():
    for k, v in d.items():
        if v is not None: parts[k] = (val(v), li)
parent_of = {'J1': 0, 'J2': 1, 'J3': 2, 'J4': 3, 'J5': 4, 'J6': 5}
for j in LA.CHAIN:
    hw, pr = LA.module_parts(j); p = parent_of[j]
    for k, v in pr.items(): parts['%s_%s' % (j, k)] = (v, p + 1 if k == 'magnet_cap' else p)
    parts['%s_board' % j] = (LA.board_world(j), p)
    for k, v in hw.items(): parts['%s_%s' % (j, k)] = (v, p + 1 if k in ('bolt', 'nyloc', 'washer0', 'washer1', 'washer2', 'washer3', 'washer4', 'magnet', 'hubset') else p)
region = [bb(s) for s in list(HT.parts().values()) + list(HT.keepouts().values())]
R = (min(r[0] for r in region), min(r[1] for r in region), min(r[2] for r in region), max(r[3] for r in region), max(r[4] for r in region), max(r[5] for r in region))
PQ = {p: LA.POSES[p] for p in ('zero', 'ready', 'park', 'fold', 'reach', 'side')}
for s6 in (-118, 118): PQ['ready_J6%+d' % s6] = dict(LA.POSES['ready'], J6=s6)
def gap(a, b):
    d = [max(a[i] - b[i + 3], b[i] - a[i + 3]) for i in range(3)]
    return max(d)
res = {}
for pn, q in PQ.items():
    locs = LA.pose_locs(q); worst = (1e9, None)
    for side in (1, -1):
        for k, (s, li) in parts.items():
            w = s.moved(locs[li])
            if side < 0: w = w.mirror('XZ', (0, 0, 0))
            w = w.translate(cq.Vector(0, side * YJ1, 0))
            g = gap(bb(w), R)
            if g < worst[0]: worst = (round(g, 1), ('L_' if side > 0 else 'R_') + k)
    res[pn] = worst; print(pn, worst, flush=True)
out = dict(hub_region_bbox=[round(v, 1) for v in R], min_bbox_gap_per_pose=res, PASS=all(v[0] > 0 for v in res.values()))
print(out); json.dump(out, open(os.path.join(LA.OUT, 'hubtray_pair_check.json'), 'w'), indent=1)
