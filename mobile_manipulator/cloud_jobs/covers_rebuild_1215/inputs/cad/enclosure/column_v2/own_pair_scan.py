"""P46 / K33: exact all-pairs volume scan of the column's OWN fixed parts (col.fixed_parts(), built live), final pose.
Pass = every pair common volume <= 0.5 mm3. Bbox pre-filter only. -> out/own_pair_scan.json"""
import os, sys, time, json, itertools
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import col
t0 = time.time(); TOL = 0.5
P = [(p['name'], (p['shape'].val() if hasattr(p['shape'], 'val') else p['shape'])) for p in col.fixed_parts()]
BB = [s.BoundingBox() for _, s in P]
print('parts', len(P), round(time.time() - t0), 's', flush=True)
res = []; nfail = 0
for (i, (na, a)), (j, (nb, b)) in itertools.combinations(enumerate(P), 2):
    A, B = BB[i], BB[j]
    if A.xmin > B.xmax or B.xmin > A.xmax or A.ymin > B.ymax or B.ymin > A.ymax or A.zmin > B.zmax or B.zmin > A.zmax: continue
    try: c = a.intersect(b); v = c.Volume()
    except Exception as e: res.append(dict(a=na, b=nb, vol=None, err=str(e)[:80])); nfail += 1; print('ERR', na[:30], nb[:30], flush=True); continue
    if v > 1e-3:
        bad = v > TOL; nfail += bad; bb = c.BoundingBox()
        res.append(dict(a=na, b=nb, vol=round(v, 3), fail=bad, at=[round(q, 1) for q in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)]))
        print('FAIL' if bad else 'ok  ', round(v, 3), '|', na[:40], '|', nb[:40], res[-1]['at'], flush=True)
json.dump(dict(tol=TOL, n=len(P), n_fail=nfail, pairs=res, run=time.strftime('%Y-%m-%d %H:%M:%S')), open(os.path.join(HERE, 'out', 'own_pair_scan.json'), 'w'), indent=1)
print('OWNSCAN', 'PASS' if nfail == 0 else f'FAIL {nfail}', round(time.time() - t0), 's')
