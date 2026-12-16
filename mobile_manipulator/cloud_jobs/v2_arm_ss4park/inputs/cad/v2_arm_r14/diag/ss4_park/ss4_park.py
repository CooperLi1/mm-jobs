"""J4 (wrist-pitch) shoulder-screw head vs lift carriage in park, with the real 6.0 mm head (arm_v2b HD SS8). 2026-12-16 arm session."""
import os, json, numpy as np
from scipy.spatial import cKDTree
HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); os.environ['LIB'] = '1'
g = {'__file__': os.path.join(HERE, 'arm_v2b.py'), '__name__': 'arm_lib'}
try: exec(compile(open(g['__file__']).read(), g['__file__'], 'exec'), g)
except SystemExit: pass
cq, cyl, box, posed_one, dist, HD = (g[k] for k in ('cq', 'cyl', 'box', 'posed_one', 'dist', 'HD'))
f = [x for x in g['FAST'] if x['name'] == 'SS4'][0]; d, h, af = HD[f['size']]
print('SS4', f['size'], 'head', d, h, 'link', f['link'], 'pts', f['pts'])
z = np.load(os.path.join(HERE, 'diag', 'carriage_static_j1L.npz')); KD = {k: cKDTree(z[k]) for k in ('guard', 'curtain')}
BAR = box(259 - 299.0, 339 - 299.0, -318 - 238.0, 318 - 238.0, -40.0, 0.0)
out = {}
for q4 in (85, 92):
    q = {2: 186, 3: -181.5, 4: q4}
    for p, a in f['pts']:
        s = cyl(d, p, tuple(np.array(p) + h * np.array(a)))
        m = posed_one(s, f['link'], q)
        vs, _ = m.tessellate(0.05); P = np.array([[v.x, v.y, v.z] for v in vs])
        bb = m.BoundingBox()
        r = dict(guard=round(float(KD['guard'].query(P)[0].min()), 2), curtain=round(float(KD['curtain'].query(P)[0].min()), 2), bar=round(dist(m, BAR), 2),
                 bbox=[round(x, 1) for x in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)])
        out['q4=%d' % q4] = r; print('park q4', q4, r)
json.dump(out, open(os.path.join(os.path.dirname(__file__), 'ss4_park.json'), 'w'), indent=1)
