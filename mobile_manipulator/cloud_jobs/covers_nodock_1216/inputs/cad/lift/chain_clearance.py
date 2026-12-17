"""rev 5.2g (user): drag chain (links + terminals) vs every other part, at 5 carriage heights: min distance (mm). -> out/chain_clearance.json"""
import json, os, sys
import params_lift as P, assembly as A, lib
from cadquery import Vector as V
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
SELF = ('drag_chain', 'chain_fix', 'chain_tab')          # the chain, its own end adapters / tab (contact by design)

def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped); d.Perform(); return d.Value() if d.IsDone() else None

def main():
    zs = [P.Z_MIN + f * (P.Z_MAX - P.Z_MIN) for f in (0.0, 0.25, 0.5, 0.75, 1.0)]
    out = {}
    for zc in zs:
        parts = A.build(zc)
        ch = [p for p in parts if p.name.startswith('drag_chain')]
        res = {}
        for c in ch:
            bb = c.shape.BoundingBox()
            for p in parts:
                if p.name.startswith(SELF) or p.name.startswith(('REF', 'hw_')): continue
                pb = p.shape.BoundingBox()
                if pb.xmin > bb.xmax + 10 or pb.xmax < bb.xmin - 10 or pb.ymin > bb.ymax + 10 or pb.ymax < bb.ymin - 10 or pb.zmin > bb.zmax + 10 or pb.zmax < bb.zmin - 10: continue
                v = dist(c.shape, p.shape)
                if v is not None and v < 10.0: res[p.name] = round(min(v, res.get(p.name, 1e9)), 2)
            for grp, scs, dz in (('fixed', A.fixed_screws(), 0.0), ('carriage', A.carriage_screws(), zc)):
                for sc in scs:
                    if sc.spec.startswith('chain'): continue                   # the chain's own terminal screws (inside its terminals)
                    h, _ = lib.screw(sc.spec, sc.pos, sc.out); h = h.translate(V(0, 0, dz))
                    hb = h.BoundingBox()
                    if hb.xmin > bb.xmax + 10 or hb.xmax < bb.xmin - 10 or hb.ymin > bb.ymax + 10 or hb.ymax < bb.ymin - 10 or hb.zmin > bb.zmax + 10 or hb.zmax < bb.zmin - 10: continue
                    v = dist(c.shape, h); k = f'head {sc.spec} ({sc.group[:40]}) @ {tuple(round(q) for q in sc.pos)}'
                    if v is not None and v < 10.0: res[k] = round(min(v, res.get(k, 1e9)), 2)
        out[round(zc, 1)] = dict(sorted(res.items(), key=lambda kv: kv[1]))
        print(round(zc, 1), out[round(zc, 1)], flush=True)
    worst = min((v, z, k) for z, r in out.items() for k, v in r.items()) if any(out.values()) else None
    json.dump(dict(per_height=out, worst=worst, rule='>= 3 mm to every screw head / part over the whole travel'), open(os.path.join(P.HERE, 'out', 'chain_clearance.json'), 'w'), indent=1)
    print('worst', worst)

if __name__ == '__main__':
    main()
