"""LT lid fit check (2026-12-16 late, V2 arm session; cloud job v2_arm_1216_late step 'ltlid').
Static lid LTLID + bosses LTBOSS (link 0) against: the fresh LT (loops_v2b.py, LT_LIDBOSS=1), every link-0 part, every link >= 1 part and the drum LD
posed over J1 (-90..155 step 5; links >= 2 also over the loops_v2b q2 x q3 x q4 grid), arm covers out_cov CV_SH / CV_UAR when present, and the J1 loop
(diag/loops/J1.npz, 9 poses x 4 stacked tubes d 6.2). Gates: lid valid 1 solid; bosses inside LT (boss - LT < 0.5 mm3); lid-LT overlap < 0.5 mm3;
lid / boss vs moving parts >= 2.0; vs other link-0 parts overlap 0; J1 loop tube overlap 0 and min gap reported. Writes out_ltlid/lt_lid_check.json."""
import os, sys, json, math, time, itertools
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.environ['LIB'] = '1'
g = {'__file__': os.path.join(HERE, 'arm_v2b.py'), '__name__': 'arm_lib'}
try: exec(compile(open(g['__file__']).read(), g['__file__'], 'exec'), g)
except SystemExit: pass
cq, P, posed_one, dist = (g[k] for k in ('cq', 'P', 'posed_one', 'dist')); V = cq.Vector
O = os.environ.get('OUTLID', os.path.join(HERE, 'out_ltlid')); os.makedirs(O, exist_ok=True); t0 = time.time()
imp = lambda f: cq.importers.importStep(f).val()
lid = imp(os.path.join(HERE, 'out', 'lt_lid', 'LTLID_L.step')); boss = imp(os.path.join(HERE, 'out', 'lt_lid', 'LTBOSS_L.step'))
LT = imp(os.path.join(HERE, 'out_loops', 'LT_L.step')); LD = imp(os.path.join(HERE, 'out_loops', 'LD_L.step'))
R = {'lid_valid': lid.isValid(), 'lid_solids': len(lid.Solids())}
R['boss_outside_LT_mm3'] = round(boss.cut(LT).Volume(), 3)
R['lid_LT_overlap_mm3'] = round(lid.intersect(LT).Volume(), 3); R['lid_LT_gap'] = round(dist(lid, LT), 3)
def near(a, b, pad):
    A, B = a.BoundingBox(), b.BoundingBox(); return max(A.xmin - B.xmax, B.xmin - A.xmax, A.ymin - B.ymax, B.ymin - A.ymax, A.zmin - B.zmax, B.zmin - A.zmax) <= pad
LB = lid.fuse(boss)
R['static'] = []
for n, (s, l, kind) in P.items():
    if l == 0 and kind not in ('keepout', 'spring') and near(LB, s, 2.0):
        R['static'].append((n, round(LB.intersect(s).Volume(), 3), round(dist(LB, s), 2)))
CV = {}
for f, l in (('CV_SH', 1), ('CV_UAR', 2)):
    q = os.path.join(HERE, 'out_cov', f + '.step')
    if os.path.exists(q): CV[f] = (imp(q), l, 'cover')
ALL = {**P, **CV, 'LD': (LD, 1, 'print')}; mov = {}
def chk(q, ks):
    for n in ks:
        s, l, kind = ALL[n]
        if l == 0 or kind in ('keepout', 'spring'): continue
        m = posed_one(s, l, q)
        if near(m, LB, 3.0):
            d = dist(m, LB)
            if n not in mov or d < mov[n][0]: mov[n] = (round(d, 2), dict(q))
for q1 in range(-90, 156, 5): chk({1: q1}, [n for n in ALL if ALL[n][1] == 1])
for q1, q2, q3, q4 in itertools.product(range(-90, 156, 35), (-10, 0, 20, 90, 160, 186), (5, -45, -90, -135, -181.5), (-100, 0, 92)): chk({1: q1, 2: q2, 3: q3, 4: q4}, [n for n in ALL if ALL[n][1] >= 2])
R['moving_min'] = sorted(((n, d, q) for n, (d, q) in mov.items()), key=lambda r: r[1])[:25]; print('moving', R['moving_min'][:8], round(time.time() - t0), 's', flush=True)
d = np.load(os.path.join(HERE, 'diag', 'loops', 'J1.npz')); ov = {}; mg = 99.0
for i, A in enumerate(d['pts']):
    for zc in (27.6, 33.8, 40.0, 46.2):
        pts = [V(float(x), float(y), zc) for x, y, _ in A]
        w = cq.Wire.makePolygon(pts[::4] + [pts[-1]])
        tub = cq.Solid.sweep(cq.Face.makeFromWires(cq.Wire.makeCircle(3.1, pts[0], (pts[4] - pts[0]).normalized())), w, True, False, None, 'round')
        ov['q%d_z%.1f' % (int(d['q'][i]), zc)] = round(tub.intersect(LB).Volume(), 3); mg = min(mg, dist(tub, LB))
R['J1_loop_tube_overlap_mm3'] = ov; R['J1_loop_min_gap'] = round(mg, 2)
G = dict(lid_ok=R['lid_valid'] and R['lid_solids'] == 1, boss_in_LT=R['boss_outside_LT_mm3'] < 0.5, lid_on_LT=R['lid_LT_overlap_mm3'] < 0.5,
         static_overlap0=all(v_ < 0.5 for n_, v_, d_ in R['static'] if n_ != 'LT'), moving_ge_2=all(d_ >= 2.0 for _, d_, _ in R['moving_min']),
         loop_overlap0=max(ov.values()) < 0.05)
R['gates'] = G; R['pass'] = all(G.values()); R['time_s'] = round(time.time() - t0)
json.dump(R, open(os.path.join(O, 'lt_lid_check.json'), 'w'), indent=1, default=str); print(json.dumps(G), 'PASS' if R['pass'] else 'FAIL')
sys.exit(0 if R['pass'] else 1)
