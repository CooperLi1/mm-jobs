"""rev 5.3e-b/c: locating lip on the gusset nut keeper bars. Run on the 2nd Mac (part of run_sliders_generic.sh).
PASS = each bar is one solid, 0 overlap with every other part, >= 0.5 to every carriage part other than its own flange / gusset / nuts / screws,
and >= 1.5 to every FIXED part at the bottom stop, mid travel and the top stop (three poses, not a sweep: checks.py does the full-travel interference).
NOT covered here: the carriage harness and covers (other owners' models). The +Y rear bar has no lip because of the chain cables (params_lift GUS_KEEPER)."""
import sys
import params_lift as P, assembly as A
bad = 0
for label, zc in (('low', P.ZC_STOP_LO), ('mid', (P.ZC_STOP_LO + P.ZC_STOP_HI) / 2), ('high', P.ZC_STOP_HI)):
    parts = A.build(zc=zc, chain_links=False)
    keep = [p for p in parts if p.name.startswith('gusset_nut_keeper')]
    assert len(keep) == 4, len(keep)
    if label == 'low':
        tall = [k.name for k in keep if k.shape.BoundingBox().zmax - zc > -20]; print('bars with a lip:', tall); assert len(tall) == 3 and not any('Lp' in n for n in tall), tall
    for k in keep:
        ns = len(k.shape.Solids()); bb = k.shape.BoundingBox()
        if label == 'low':
            print(f'{k.name}: solids {ns}, x {bb.xmin:.2f}..{bb.xmax:.2f}, |y| {min(abs(bb.ymin), abs(bb.ymax)):.2f}..{max(abs(bb.ymin), abs(bb.ymax)):.2f}, dz {bb.zmin - zc:.2f}..{bb.zmax - zc:.2f}, vol {k.shape.Volume():.0f} mm3')
            if ns != 1: bad += 1; print('  FAIL: not one solid')
        for o in parts:
            if o is k or (o.moving and label != 'low'): continue
            ob = o.shape.BoundingBox()
            if (ob.xmin > bb.xmax + 3 or ob.xmax < bb.xmin - 3 or ob.ymin > bb.ymax + 3 or ob.ymax < bb.ymin - 3 or ob.zmin > bb.zmax + 3 or ob.zmax < bb.zmin - 3): continue
            try: v = k.shape.intersect(o.shape).Volume()
            except Exception as ex: v = 1e9; print('  boolean error', k.name, o.name, ex)      # Astra review: a failed boolean is a FAIL, not a pass
            d = k.shape.distance(o.shape)
            sgn = 'L' if bb.ymax > 0 else 'R'
            own = o.name.startswith('carriage') or o.name == f'gusset_{sgn}' or o.name.startswith('hw_')      # its own flange, its own gusset, the screw / nut solids
            lim = 0.0 if own else (0.5 if o.moving else 1.5)
            st = 'ok' if (v <= 0.01 and d >= lim - 1e-6) else 'FAIL'
            if st == 'FAIL': bad += 1
            print(f'  [{label}] {k.name} vs {o.name} ({"carriage" if o.moving else "FIXED"}): overlap {v:.2f} mm3, gap {d:.2f} (need {lim}) {st}')
print('KEEPER LIP', 'PASS' if not bad else f'FAIL x {bad}')
sys.exit(1 if bad else 0)
