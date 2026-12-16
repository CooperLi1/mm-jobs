"""E1 (packaging E-review, 2026-12-05): does BM-L come out once the L wing is off (service path to re-torque the CSB lugs)?
Removed for the service: TC1 wing L, every screw / sleeve with y > 0 (they come out with the wing). Kept: studs + nuts, the rest of the band, both
dome halves, base / lift (near.brep cache), column + sleeve (current code), dock shoes, packaging keep-outs EXCEPT tool zones (the CSB lug-tool zone is
what the service is for). BM-L is moved along 3 paths (out +y; up +z; up 25 then out +y) in steps; overlap volume per obstacle per step.
A path passes when no step has an overlap > 0.01 mm3 that is not already there at step 0 (static clashes are listed separately).
-> out/e1_bml_slide.json"""
import os, sys, json
import cadquery as cq
import asm, enclosure as EN
HERE = os.path.dirname(os.path.abspath(__file__))

def bb(s): b = s.BoundingBox(); return (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)
def hit(a, b): return not (a[1] < b[0] or b[1] < a[0] or a[3] < b[2] or b[3] < a[2] or a[5] < b[4] or b[5] < a[4])

def main():
    import pickle
    near = cq.Shape.importBrep(f'{asm.C}/near.brep').Solids(); names = pickle.load(open(f'{asm.C}/near_names.pkl', 'rb'))
    obs = [(g, s) for (g, _), s in zip(names, near) if g not in ('sleeve', 'column')]
    fo, _ = asm.fresh_others(); obs += fo
    obs += [('dock_shoe', s) for s in EN.dock_shoes()]
    obs += [('elec_ko ' + n, s) for n, s in asm.elec_keepouts() if 'tool' not in n.lower()]
    P = EN.parts(); bml = [p['shape'] for p in P if p['name'].startswith('BM-L')][0]
    obs += [(p['name'], p['shape']) for p in P if not p['name'].startswith('BM-L') and not p['name'].startswith('TC1 deck wing L')]
    obs += [('HW %s %.0f,%.0f' % (h['name'], *h['xy']), h['shape']) for h in EN.hardware()
            if not (h['xy'][1] > 0 and h['name'] in ('screw', 'sleeve'))]
    print('obstacles', len(obs), flush=True)
    paths = dict(out_y=[(0, d, 0) for d in (0, 2, 5, 10, 20, 40, 80, 150)],
                 up_z=[(0, 0, d) for d in (0, 2, 5, 10, 20, 40, 80)],
                 up25_out_y=[(0, 0, d) for d in (5, 15, 25)] + [(0, d, 25) for d in (5, 10, 20, 40, 80, 150)])
    res = {}; static = {}
    b0 = bb(bml)
    for n, o in obs:
        if hit(b0, bb(o)):
            try: v = bml.intersect(o).Volume()
            except Exception: v = -1
            if abs(v) > 0.01: static[n] = round(v, 2)
    print('static', static, flush=True)
    for pn, steps in paths.items():
        rows = []
        for t in steps:
            m = bml.translate(cq.Vector(*t)); a = bb(m); new = {}
            for n, o in obs:
                if not hit(a, bb(o)): continue
                try: v = m.intersect(o).Volume()
                except Exception: v = -1
                if (abs(v) > 0.01) and n not in static: new[n] = round(v, 2)
            rows.append(dict(move=t, new=new)); print(pn, t, new, flush=True)
        res[pn] = dict(steps=rows, ok=all(not r['new'] for r in rows))
    ok = any(r['ok'] for r in res.values())
    json.dump(dict(static=static, paths=res, ok=ok), open(os.path.join(HERE, 'out', 'e1_bml_slide.json'), 'w'), indent=1)
    print('E1_VERDICT', 'PASS' if ok else 'FAIL', {k: v['ok'] for k, v in res.items()})

if __name__ == '__main__': main()
