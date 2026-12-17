"""Renders for the 2026-12-06 printed standoff spacers: one close-up per stud site (spacer orange, nuts / set screw dark, neighbours from
out/spacer_nb.brep: cables red, electrical blue, covers white, base / lift / column grey, soft keep-outs not drawn) + the part itself.
usage: spacer_renders.py [site_index ...]   (needs out/spacer_nb.brep from spacer_fit.py)"""
import os, sys, json, math
import numpy as np, cadquery as cq
import render as R, enclosure as EN, spacers as SP, enc_params as EP
HERE = os.path.dirname(os.path.abspath(__file__))
OR = (0.93, 0.55, 0.15); DK = (0.25, 0.25, 0.27)

def mesh(s, tol=0.3):
    v, t = s.tessellate(tol, 0.3)
    if not t: return None
    return np.array([q.toTuple() for q in v]), np.array(t)

def colour(kind, n):
    l = n.lower()
    if 'route_' in l: return (0.85, 0.15, 0.12)
    if l.startswith('elec'): return (0.30, 0.50, 0.85)
    if l.startswith(('bf-', 'bm-', 'br-')): return (215 / 255, 217 / 255, 220 / 255)
    if l.startswith(('tc1', 'dm-', 'sl1', 'hw ')): return (0.93, 0.93, 0.91)
    return (0.55, 0.57, 0.60)

def cut(s, box):
    try:
        r = s.intersect(cq.Solid.makeBox(box[1][0] - box[0][0], box[1][1] - box[0][1], box[1][2] - box[0][2], cq.Vector(*box[0])))
        return r if r.Volume() > 1e-3 else None
    except Exception: return None

def main(idx):
    T = os.environ.get('TAG', '')                    # '_nb': the rev B2 re-check against the full neighbour set
    nb = cq.Shape.importBrep(os.path.join(HERE, 'out', f'spacer_nb{T}.brep')).Solids(); nm = json.load(open(os.path.join(HERE, 'out', f'spacer_nb{T}.json')))
    fit = json.load(open(os.path.join(HERE, 'out', f'spacer_fit{T}.json')))['sites']
    hide_cov = os.environ.get('HIDE_COVERS', '1') == '1'
    for i in idx:
        st = fit[i]; x, y = st['xy']; zt = st['top']; ang = float(os.environ.get('ANG', '0'))
        box = [[x - 45, y - 45, SP.PT - 2], [x + 45, y + 45, zt + 12]]
        items = []
        for (kind, n), s in zip(nm, nb):
            if kind != 'HARD': continue
            if hide_cov and n.lower().startswith(('tc1', 'dm-')): continue
            b = s.BoundingBox()
            if b.xmax < box[0][0] or b.xmin > box[1][0] or b.ymax < box[0][1] or b.ymin > box[1][1] or b.zmax < box[0][2] or b.zmin > box[1][2]: continue
            c = cut(s, box)
            if c is None: continue
            m = mesh(c)
            if m: items.append(dict(P=m[0], T=m[1], color=colour(kind, n), opacity=0.55 if n.lower().startswith(('bf-', 'bm-', 'br-')) else 1.0))
        for s, c in ((SP.spacer(x, y, zt, ang).val(), OR), (SP.nuts(x, y, zt, ang).val(), DK), (SP.setscrew(x, y).val(), DK)):
            m = mesh(s, 0.1); items.append(dict(P=m[0], T=m[1], color=c))
        fl = '; '.join('%s gap %.2f vol %.1f' % (r['other'][:40], r['gap'], r['vol']) for r in st['flags'][:3]) or 'no flag'
        for tag, d in (('a', (1.0, -0.8, 0.55)), ('b', (-0.9, 0.9, 0.45))):
            d = (d[0] * (1 if x >= 0 else -1) if False else d[0], d[1] * (1 if y >= 0 else -1), d[2])
            R.shot(items, os.path.join(HERE, 'renders', f'spacer_site{i:02d}_{tag}.png'), d, size=(1100, 900), zoom=1.0, bounds=box, ground=False,
                   labels=[f'spacer site ({x:.0f}, {y:.0f}) {st["role"]}: L {st["L"]}, top z {zt}, neck d{SP.neck_d(x, y):.0f}, blocks d{SP.S["d"]:.0f}', fl[:150]])
    # the part itself, cut in half through the slots
    s = SP.spacer_local(238.0).val(); n = SP.nuts(0, 0, SP.PT + 238.0).translate(cq.Vector(0, 0, -SP.PT)).val()
    for tag, keep in (('whole', None), ('section', cq.Solid.makeBox(60, 30, 300, cq.Vector(-30, 0, -10)))):
        a = s if keep is None else s.intersect(keep); b = n if keep is None else n.intersect(keep)
        it = []
        for q, c in ((a, OR), (b, DK)):
            m = mesh(q, 0.1); it.append(dict(P=m[0], T=m[1], color=c))
        for zone, bz in (('top', [[-15, -15, 215], [15, 15, 240]]), ('bottom', [[-15, -15, -2], [15, 15, 22]])):
            R.shot(it, os.path.join(HERE, 'renders', f'spacer_part_{tag}_{zone}.png'), (0.9, -1.0, 0.35), size=(1000, 900), zoom=1.0, bounds=bz, ground=False,
                   labels=[f'printed spacer rev B2 {tag}, {zone}: block d19, flats 17 AF, neck d13, DIN 985 M8 slot ({"cap 3, 1 mm drop pocket" if zone == "top" else "d17 foot, floor 5.5"})'])

if __name__ == '__main__':
    main([int(a) for a in sys.argv[1:]] or list(range(14)))
