"""Fabrication-quote export, lift rev 5.2 -> cad/quote/lift/: one DXF per FLAT laser part (true-size outline + holes, mm, no annotations), a STEP
of the FORMED part per BENT part (real inside bend radii modelled; SendCutSend / Fabworks build the flat pattern from it), and manifest.csv
(part, material, thickness_in, qty_per_robot, process, bends, tapped_holes, pem, notes). Quantities per ROBOT (one lift)."""
import collections, csv, os
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from cadquery.occ_impl.exporters.dxf import DxfDocument
import params_lift as P
import assembly as A

OUT = os.path.join(P.HERE, '..', 'quote', 'lift'); os.makedirs(OUT, exist_ok=True)
AL = {1.60: '.063', 2.54: '.100', 4.75: '.187', 6.35: '.250', 9.53: '.375'}          # SCS 5052-H32 stock names (4.75 = SCS 5052 .187; gauge audit G2 2026-12-01: was mapped to the unstocked '.190')
ST = {6.35: '.250', 9.53: '.375', 4.75: '.187'}
SAME = {'foot_bracket': 'one symmetric part (L and R)', 'end_angle': 'front 92 tall, rear 118 tall (rev 5.2); both carry the M5 hook tap', 'end_angle_R': 'HANDED rear angle, mirror of end_angle_rear_L (rev 5.3e handedness check): mark R', 'end_angle_L': 'HANDED rear angle, mirror of end_angle_rear_R: mark L',
        'seat_plate_L': 'HANDED (+Y), mirror of seat_plate_R: engrave / mark L', 'seat_plate_R': 'HANDED (-Y), mirror of seat_plate_L: engrave / mark R', 'camera_bracket_strip': 'ONE strip, 4 bends, carries both column-top cameras (rev 5.2u)'}
PEM = {}   # rev 5.3a: no press-in nuts left (the 10 cap holes are SCS-tapped M4)


def flat_dxf(s, path):
    f = max((f for f in s.Faces() if f.geomType() == 'PLANE'), key=lambda f: f.Area())
    n = f.normalAt(); c = f.Center(); xd = cq.Vector(1, 0, 0) if abs(n.x) < 0.9 else cq.Vector(0, 1, 0)
    pl = cq.Plane(origin=c, xDir=xd - n * xd.dot(n), normal=n); f2 = f.transformShape(pl.fG)
    d = DxfDocument(); d.add_shape(f2); d.document.saveas(path)


def key(name):
    k = name
    for suf in ('_R', '_L'):
        if k.endswith(suf) and not k.startswith(('gusset', 'seat_plate', 'end_angle_rear')): k = k[:-2]          # gussets (bend direction), seat plates (rev 5.2p: hole pattern off-centre) and the rear end angle (rev 5.3e: L/R are true mirrors, no own mirror plane): two part numbers
    if k.startswith('end_angle_front'): k = 'end_angle_front'
    return k


def main():
    parts = [p for p in A.build(P.Z_MIN + P.STROKE / 2, chain_links=False) if p.kind == 'fab']
    groups = collections.OrderedDict()
    for p in parts:
        groups.setdefault(key(p.name), []).append(p)
    rows = []
    for k, ps in groups.items():
        p = ps[0]; m = p.meta or {}; t = m.get('t'); steel = m.get('steel', False)
        mat = 'A36 Steel (HRPO)' if steel else '5052-H32 Aluminum'; th = (ST if steel else AL).get(round(t, 2), f'{t / 25.4:.3f}')
        bends = m.get('bends', []); bent = bool(bends)
        fn = f'lift_{k}_{"A36" if steel else "5052"}_{th.strip(".")}_qty{len(ps)}.' + ('step' if bent else 'dxf'); path = os.path.join(OUT, fn)
        if bent:
            tmp = path + '.tmp.step'; cq.exporters.export(cq.Workplane(obj=p.shape), tmp); os.replace(tmp, path)
            ri = (P.SHEET_ST if steel else P.SHEET)[t]['ri']
            cyl = [f for f in p.shape.Faces() if f.geomType() == 'CYLINDER' and abs(BRepAdaptor_Surface(f.wrapped).Cylinder().Radius() - ri) < 0.05]
            btxt = '; '.join(f'{b[0]}' for b in bends) + f' | inside radius {ri:.2f} mm ({ri / 25.4:.3f} in) ' + ('modelled' if cyl else 'NOT FOUND IN STEP')
        else:
            flat_dxf(p.shape, path); btxt = '0'
        taps = collections.Counter(f'M{tp[1]}' for tp in m.get('taps', []))
        rows.append(dict(part=k, material=mat, thickness_in=th, qty_per_robot=len(ps), process='bent' if bent else 'flat', bends=btxt,
                         tapped_holes=', '.join(f'{sz} x {n}' for sz, n in taps.items()) + (' - VENDOR TAPPED (no hand tapping)' if taps else ''),
                         pem=PEM.get(k, 'none'), notes=(SAME.get(k.replace('_front', '').replace('_rear', ''), '') + ' DEBURR / break edges on all clearance holes (ISO 273 medium, screw-head seating, rev 5.2q)' + f' [{fn}]').strip()))
        print(fn, flush=True)
    written = {r_.get('notes', '').rsplit('[', 1)[-1].rstrip(']') for r_ in rows}          # rev 5.3b: move part files this run did not write (renamed / removed parts) to obsolete/
    os.makedirs(os.path.join(OUT, 'obsolete'), exist_ok=True)
    for f_ in os.listdir(OUT):
        if f_.startswith('lift_') and f_.endswith(('.step', '.dxf')) and f_ not in written:
            os.replace(os.path.join(OUT, f_), os.path.join(OUT, 'obsolete', f_)); print('moved stale', f_, 'to obsolete/', flush=True)
    with open(os.path.join(OUT, 'manifest.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['part', 'material', 'thickness_in', 'qty_per_robot', 'process', 'bends', 'tapped_holes', 'pem', 'notes']); w.writeheader(); w.writerows(rows)
    print('manifest', len(rows), 'parts ->', os.path.abspath(OUT))


if __name__ == '__main__':
    main()
