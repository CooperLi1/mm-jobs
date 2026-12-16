"""LESSONS D41 / D42 audit (rev 5.3c).
D41: every hole (inner cylinder face) that a cylinder of ANOTHER part passes through coaxially with < 1.5 mm radial gap.
D42: every pair of parts whose minimum distance is 0.05 .. 2.0 mm (a gap that exists but is small), at the low stop, mid and high stop.
Screw shanks / T-nuts are left out (ISO 273 clearance holes are a standard, not a pass-through choice); screw heads are kept.
Writes out/gap_audit.json and prints a table.  Usage: python gap_audit.py [poses...]"""
import itertools, json, math, sys
import params_lift as P
import assembly as A
from checks import ZS, ALLOW, bb_overlap
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepLProp import BRepLProp_SLProps
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.TopAbs import TopAbs_REVERSED

SKIP = ('hw_fixed_shanks', 'hw_fixed_tnuts', 'hw_carriage_shanks', 'hw_carriage_tnuts')


def cyls(shape):
    out = []
    for f in shape.Faces():
        s = BRepAdaptor_Surface(f.wrapped)
        if s.GetType() != GeomAbs_Cylinder:
            continue
        c = s.Cylinder(); ax = c.Axis(); o, d = ax.Location(), ax.Direction()
        u0, u1, v0, v1 = s.FirstUParameter(), s.LastUParameter(), s.FirstVParameter(), s.LastVParameter()
        um, vm = (u0 + u1) / 2, (v0 + v1) / 2
        pr = BRepLProp_SLProps(s, um, vm, 1, 1e-6)
        if not pr.IsNormalDefined():
            continue
        n = pr.Normal()
        if f.wrapped.Orientation() == TopAbs_REVERSED:
            n.Reverse()
        p = s.Value(um, vm)
        rx, ry, rz = p.X() - o.X(), p.Y() - o.Y(), p.Z() - o.Z()
        ax_ = rx * d.X() + ry * d.Y() + rz * d.Z()
        radial = (rx - ax_ * d.X(), ry - ax_ * d.Y(), rz - ax_ * d.Z())
        hole = (n.X() * radial[0] + n.Y() * radial[1] + n.Z() * radial[2]) < 0
        out.append(dict(r=c.Radius(), o=(o.X(), o.Y(), o.Z()), d=(d.X(), d.Y(), d.Z()), v=(v0, v1), hole=hole, span=abs(u1 - u0)))
    return out


def coax(h, s):
    dot = sum(a * b for a, b in zip(h['d'], s['d']))
    if abs(dot) < 0.999:
        return None
    w = [s['o'][i] - h['o'][i] for i in range(3)]
    a_ = sum(w[i] * h['d'][i] for i in range(3))
    off = math.sqrt(max(0.0, sum(x * x for x in w) - a_ * a_))
    if off > 0.3:
        return None
    hv = sorted(h['v']); sv = sorted(a_ + dot * v for v in s['v'])
    ov = min(hv[1], sv[1]) - max(hv[0], sv[0])
    return ov if ov > 0.2 else None


def main(labels):
    d41, d42 = {}, {}
    for label in labels:
        zc = ZS[label]
        parts = [p for p in A.build(zc, chain_links=False) if p.name not in SKIP]
        bbs = {p.name: p.shape.BoundingBox() for p in parts}
        cc = {}
        for a, b in itertools.combinations(parts, 2):
            if label != 'mid' and not (a.moving or b.moving):
                continue
            if not bb_overlap(bbs[a.name], bbs[b.name], 2.0):
                continue
            if frozenset((a.name, b.name)) in ALLOW or (a.name.startswith('hw_') and b.name.startswith('hw_')):
                continue
            try:
                dist = a.shape.distance(b.shape)
            except Exception:
                dist = None
            if dist is not None and 0.05 < dist < 2.0:
                k = f'{a.name} | {b.name}'
                if k not in d42 or dist < d42[k][0]:
                    d42[k] = (round(dist, 2), label)
            if dist is None or dist < 2.0:
                for x, y in ((a, b), (b, a)):
                    cx = cc.setdefault(x.name, cyls(x.shape)); cy = cc.setdefault(y.name, cyls(y.shape))
                    for h in cx:
                        if not h['hole']:
                            continue
                        for s in cy:
                            if s['hole'] or s['r'] >= h['r'] or h['r'] - s['r'] >= 1.5:
                                continue
                            ov = coax(h, s)
                            if ov:
                                k = f'{x.name} hole d{2*h["r"]:.2f} | {y.name} d{2*s["r"]:.2f}'
                                if k not in d41:
                                    d41[k] = dict(gap_radial=round(h['r'] - s['r'], 2), at=label, axis=[round(v, 1) for v in h['o']], dir=[round(v, 2) for v in h['d']], overlap=round(ov, 1))
        print(f'{label}: {len(d41)} D41, {len(d42)} D42 so far', flush=True)
    rep = dict(d41=d41, d42=d42)
    json.dump(rep, open('out/gap_audit.json', 'w'), indent=1)
    print('--- D41 (hole round a passing cylinder, radial gap < 1.5)')
    for k, v in sorted(d41.items(), key=lambda kv: kv[1]['gap_radial']):
        print(f'{v["gap_radial"]:5.2f}  {k}  at {v["axis"]} dir {v["dir"]} ({v["at"]})')
    print('--- D42 (gap 0.05 .. 2.0 mm)')
    for k, v in sorted(d42.items(), key=lambda kv: kv[1][0]):
        print(f'{v[0]:5.2f}  {k}  ({v[1]})')


if __name__ == '__main__':
    main(sys.argv[1:] or ['hard stop low', 'mid', 'hard stop high'])
