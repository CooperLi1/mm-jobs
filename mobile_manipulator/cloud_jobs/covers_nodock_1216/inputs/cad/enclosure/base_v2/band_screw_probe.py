"""2026-12-06 band-screw fix probe (read only): explains the FAIL rows of out/bandscrew/check.json + e1_bml.json before the fix.
A tool access: per point, the lowest carriage raise (lift_moving + carriage_v2 A moved up together) that clears the d12 x 150 tool column, and the free height
  above the head at the bottom stop.  B dome drop: the solids of the DM 'added' body (part - frozen part) with volume / bbox, and the clash bbox with the pad screw.
C E1: clash bboxes of BM-L (new) slid +y 2 / 5 vs the d19 spacers; the static CSB lug_tool overlap of the FROZEN BM-L vs the new one.
D gaps: every 0.0 gap pair of the added material with its intersection volume and contact points.
Run (2nd Mac): <cqw venv>/bin/python -u band_screw_probe.py  -> out/bandscrew/probe.json"""
import os, sys, json, pickle
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import band_screw as B
import enc_params as EP
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
OUT = B.OUT

def bbx(s):
    b = s.BoundingBox(); return [round(v, 2) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)]
def inter(a, b):
    try:
        r = a.intersect(b); return round(r.Volume(), 3), (bbx(r) if r.Volume() > 1e-6 else None)
    except Exception as ex: return -1, repr(ex)

def main():
    import enclosure as EN
    res = {}
    P = {k: cq.importers.importStep(os.path.join(OUT, f)).val() for k, f in B.FILES.items()}
    near, names = B.context()
    for x, y, r, _ in EP.studs():
        if 'seamlock' in r: continue
        near.append(B.cyl(x, y, EP.PT, EN.stud_top(r, x), B.SPACER['d']).val()); names.append('SPACER d19 %.0f,%.0f' % (x, y))
    print('context', len(near), flush=True)
    # A
    mov = [s for s, g in zip(near, names) if g in ('carriage_v2 A', 'lift_moving')]
    sc = B.BS['screw']; z0 = B.HEAD_Z + sc['head_h'] + 0.2; A = []
    for p in B.points():
        c = B.cyl(p[1], p[2], z0, B.HEAD_Z + 150, 12.0).val(); cb = c.BoundingBox()
        hit = [s for s in mov if B.vol(c, s) > 0.01]
        if not hit: continue
        # free height above the head at the bottom stop: lowest z of the moving material inside a tall d12 column
        tall = B.cyl(p[1], p[2], z0, z0 + 1500, 12.0).val()
        zl = min(inter(tall, s)[1][4] for s in hit if inter(tall, s)[1])
        dz_ok = None
        for dz in range(10, 1001, 10):
            if all(B.vol(c, s.translate(cq.Vector(0, 0, dz))) <= 0.01 for s in mov): dz_ok = dz; break
        A.append(dict(seg=p[0], x=round(p[1], 1), y=round(p[2], 1), free_above_head_mm=round(zl - (B.HEAD_Z + sc['head_h']), 1), raise_to_clear_150=dz_ok,
                      hits=[dict(bbox=bbx(s), clash=inter(c, s)) for s in hit]))
        print('A', A[-1]['seg'], A[-1]['x'], A[-1]['y'], A[-1]['free_above_head_mm'], dz_ok, flush=True)
    res['A_tool'] = A; res['stroke'] = getattr(__import__('params_lift'), 'STROKE', None)
    # B
    Bq = []
    for k in ('DM-L', 'DM-R'):
        a = cq.Workplane(obj=P[k]).cut(cq.Workplane(obj=B.load(B.FILES[k]))).val()
        sols = [dict(vol=round(s.Volume(), 3), bbox=bbx(s)) for s in a.Solids()]
        scr = [s for s, g in zip(near, names) if g.startswith('HW screw M4 pad') and (s.BoundingBox().ymin > 0) == (k == 'DM-L')]
        cl = [inter(a.translate(cq.Vector(0, 0, d)), s) for d in (1.0, 3.0) for s in scr]
        Bq.append(dict(part=k, added_solids=sols, pad_screw_bbox=[bbx(s) for s in scr], clash_dz1_dz3=cl))
        print('B', Bq[-1], flush=True)
    res['B_dome'] = Bq
    # C
    C = dict(slide=[], static=[])
    for d in (2.0, 5.0):
        s_ = P['BM-L'].translate(cq.Vector(0, d, 0))
        for o, g in zip(near, names):
            if g in ('SPACER d19 11,278', 'SPACER d19 -145,278'): C['slide'].append(dict(d=d, other=g, clash=inter(s_, o)))
    lug = [(o, g) for o, g in zip(near, names) if 'lug_tool' in g]
    frz = B.load(B.FILES['BM-L'])
    for o, g in lug: C['static'].append(dict(other=g, ko_bbox=bbx(o), new=inter(P['BM-L'], o), frozen=inter(frz, o)))
    res['C_e1'] = C; print('C', C, flush=True)
    # D
    D = []
    for k in ('BF-L', 'BF-R', 'BR-L', 'BR-R', 'BM-L', 'BM-R', 'DM-L', 'DM-R'):
        a = cq.Workplane(obj=P[k]).cut(cq.Workplane(obj=B.load(B.FILES[k]))).val()
        for o, g in zip(near, names):
            if B.vol(a, o) == 0.0 and not (g.startswith('HW') or g.startswith('SPACER')): continue
            dss = BRepExtrema_DistShapeShape(a.wrapped, o.wrapped); dss.Perform()
            if dss.IsDone() and dss.Value() < 0.01:
                pts = [[round(v, 2) for v in (dss.PointOnShape1(i).X(), dss.PointOnShape1(i).Y(), dss.PointOnShape1(i).Z())] for i in range(1, min(dss.NbSolution(), 4) + 1)]
                D.append(dict(part=k, other=g, gap=round(dss.Value(), 4), vol=inter(a, o)[0], contact_pts=pts))
    res['D_zero_gaps'] = D; print('D', D, flush=True)
    json.dump(res, open(os.path.join(OUT, 'probe.json'), 'w'), indent=1, default=str); print('PROBE_DONE', flush=True)

if __name__ == '__main__':
    main()
