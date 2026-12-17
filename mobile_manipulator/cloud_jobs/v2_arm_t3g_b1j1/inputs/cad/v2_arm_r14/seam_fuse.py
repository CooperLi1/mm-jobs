"""2026-12-17 B1 r3: B1 pad r 8 -> 7.5 (the moved M5 at x 29.5 is 15.69 from the x 43 pair: r 8 pads overlapped 0.31 -> knife cusps -> singular tets in T3F; 7.5 > head r 4.75, conservative). B1R3=0 keeps 8.
C185 follow-up (2026-12-11): link halves joined ONLY at the seam screws (pads = head pressure cone), 0.5 gap over the rest of the lap. Conservative: no contact, no friction.
usage (CadQuery python): OUTD=out python seam_fuse.py -> OUTD_seam/fea_v2b_B{1,2,3}_fused.step + geom json; then OUTD=<OUTD>_seam fea_v2b.py B1|B2|B3"""
import os, json, shutil, cadquery as cq
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, os.environ.get('OUTD', 'out')); D = O + '_seam'; os.makedirs(D, exist_ok=True)
G = json.load(open(os.path.join(O, 'v2b_geom.json'))); shutil.copy(os.path.join(O, 'v2b_geom.json'), D); F = {f['name']: f for f in G['FAST']}
imp = lambda n: cq.importers.importStep(os.path.join(O, f'v2b_{n}.step')).val()
def pads(names, r):
    s = None
    for n in names:
        for p, a in F[n]['pts']:
            assert abs(a[1]) > .99, (n, a); c = cq.Solid.makeCylinder(r, 400, cq.Vector(p[0], -200, p[2]), cq.Vector(0, 1, 0)); s = c if s is None else s.fuse(c)
    return s
def skin(s, side, pad, gap=0.5):
    b = s.BoundingBox(); y = (b.ymax - gap) if side > 0 else (b.ymin - 1)
    k = cq.Solid.makeBox(b.xlen + 4, gap + 1, b.zlen + 4, cq.Vector(b.xmin - 2, y, b.zmin - 2)).cut(pad); v0 = s.Volume(); s = s.cut(k); print('  skin removed', round(v0 - s.Volume()), 'mm3'); return s
SEAM = json.loads(os.environ['SEAMS'])
for L, (a, sa, b, sb, r) in {'B1': ('B1', 1, 'B1o', 0, float(os.environ.get('PADR_B1', 7.5 if os.environ.get('B1R3', '1') == '1' else 8.0))), 'B2': ('B2u', -1, 'B2c', 1, 5.0), 'B3': ('B3u', -1, 'B3c', 1, 5.0)}.items():
    pd = pads(SEAM[L], r); A, B = imp(a), imp(b)
    if sa: A = skin(A, sa, pd)
    if sb: B = skin(B, sb, pd)
    s = A.fuse(B).clean(); print(L, 'solids', len(s.Solids()), 'valid', s.isValid(), 'pads', sum(len(F[n]['pts']) for n in SEAM[L])); cq.exporters.export(cq.Workplane().add(s), os.path.join(D, f'fea_v2b_{L}_fused.step'))
