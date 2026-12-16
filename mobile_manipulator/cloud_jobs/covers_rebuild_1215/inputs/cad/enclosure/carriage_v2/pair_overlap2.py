"""All-pairs exact volume overlap of every sleeve part + camera-kit body (2026-12-04; the 12-02 scan lived in a scratchpad). -> out/pair_overlap.json
    <cqw venv>/bin/python pair_overlap.py"""
import os, json, itertools
import g2 as G, sleeve2 as S, carrier2 as C2
B = [(n.split()[0], w) for n, k, m, w, e in S.parts('B')] + [('KIT_' + k, w) for k, w in S.camera_kit().items()] + [('EC1_carrier', C2.carrier())]
bb = {n: w.val().BoundingBox() for n, w in B}
def hit(a, b, e=0.01): return not (a.xmax < b.xmin + e or b.xmax < a.xmin + e or a.ymax < b.ymin + e or b.ymax < a.ymin + e or a.zmax < b.zmin + e or b.zmax < a.zmin + e)
R = {}; n = 0
for (na, wa), (nb, wb) in itertools.combinations(B, 2):
    if not hit(bb[na], bb[nb]): continue
    n += 1
    try:
        c = wa.intersect(wb); v = sum(s.Volume() for s in c.solids().vals()) if c.vals() else 0.0
    except Exception as ex: v = f'ERR {ex}'
    if v == 0.0 or (isinstance(v, float) and v < 0.01): continue
    R[f'{na} | {nb}'] = v if isinstance(v, str) else round(v, 2); print(na, nb, R[f'{na} | {nb}'], flush=True)
print('bodies', len(B), 'bbox-touching pairs tested', n, 'overlaps > 0.01 mm3:', R or 'none')
json.dump(dict(bodies=[n for n, w in B], pairs_tested=n, overlaps=R), open(os.path.join(G.HERE, 'out', 'pair_overlap.json'), 'w'), indent=1)
