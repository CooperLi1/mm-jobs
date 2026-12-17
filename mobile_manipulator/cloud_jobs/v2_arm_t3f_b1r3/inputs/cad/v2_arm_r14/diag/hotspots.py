"""2026-12-13 s17b (main's conditions): refine spheres for one part from (a) every centroid of a coarse run's envelope with peak >= THR x allowable
(env u = vm x need / SY, so u >= 0.5 means peak >= 0.5 x allowable for the worst case there), clustered at 10 mm, and (b) every hot spot any log of the part
has printed (top-3 peaks and TT3 points). Spheres closer than MERGE are merged. Prints an RFP string (x,y,z,r,size;...) for s17b.sh.
check mode: hotspots.py check <env.npz> <RFP string> -> lists every centroid with u >= 0.8 outside all spheres (must be none).
usage: hotspots.py make <part> <size> <env.npz or -> <log glob> [THR 0.5] [R 9]"""
import sys, glob, re, numpy as np
from scipy.spatial import cKDTree
def spheres(s): return [tuple(map(float, q.split(','))) for q in s.split(';') if q]
if sys.argv[1] == 'check':
    z = np.load(sys.argv[2]); c, u = z['cent'].T, z['u']; S = spheres(sys.argv[3])
    hot = c[u >= 0.8]; uh = u[u >= 0.8]
    inside = np.zeros(len(hot), bool)
    for x, y, zz, r, _ in S: inside |= np.linalg.norm(hot - (x, y, zz), axis=1) <= r
    out = hot[~inside]; print('CHECK', sys.argv[2].split('/')[-1], 'u>=0.8 centroids', len(hot), 'outside spheres', len(out), 'max u outside', round(float(uh[~inside].max()), 2) if len(out) else '-')
    for p, v in sorted(zip(out.round(1).tolist(), uh[~inside].round(2).tolist()), key=lambda t: -t[1])[:20]: print('  OUTSIDE', p, v)
    sys.exit(0)
part, size, envf, lg = sys.argv[2], float(sys.argv[3]), sys.argv[4], sys.argv[5]; THR = float(sys.argv[6]) if len(sys.argv) > 6 else 0.5; R = float(sys.argv[7]) if len(sys.argv) > 7 else 9.0
P = []
if envf != '-':
    z = np.load(envf); c, u = z['cent'].T, z['u']; o = np.argsort(-u); c, u = c[o], u[o]; sel = c[u >= THR]; ks = []
    for p in sel:
        if all(np.linalg.norm(p - q) > 10 for q in ks): ks.append(p)
    print('env', envf.split('/')[-1], 'max u', round(float(u[0]), 2), 'centroids u >=', THR, int((u >= THR).sum()), 'clusters', len(ks)); P += [tuple(p) for p in ks]
nl = 0
for f in [f_ for g_ in lg.split('|') for f_ in glob.glob(g_, recursive=True)]:
    for m in re.finditer(r'(?:\d+@|\'(?:x|y|z|pca)\', [\d.]+, )\[([-\d.]+), ([-\d.]+), ([-\d.]+)\]', open(f, errors='ignore').read()): P.append(tuple(map(float, m.groups()))); nl += 1
print('log points', nl)
S = []
for p in P:
    p = np.array(p)
    if all(np.linalg.norm(p - q) > R for q in S): S.append(p)
print('spheres', len(S))
print('RFP=' + ';'.join(f'{x:.1f},{y:.1f},{z:.1f},{R:g},{size:g}' for x, y, z in S))
