"""2026-12-07 ledge agent: which square-spacer section fits the wires? Per site, hard-neighbour clash volume and z-range for candidate sections
(square full height / square ends + slim neck), against the spacer and perimeter neighbour sets (out/spacer_nb_full + out/ledge/ledge_nb)."""
import os, sys, json
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import enc_params as EP, enclosure as EN, ledge as L
PT = EP.PT
def sq(x, y, z0, z1, a, r=1.5): return cq.Workplane('XY', origin=(x, y, z0)).rect(a, a).extrude(z1 - z0).edges('|Z').fillet(r)
def cy(x, y, z0, z1, d): return cq.Workplane('XY', origin=(x, y, z0)).circle(d / 2).extrude(z1 - z0)
CAND = {
    'sq18_full': lambda x, y, zt: [('foot', cy(x, y, PT, PT + 5.5, 17)), ('body', sq(x, y, PT + 5.5, zt, 18))],
    'sq18_ends_d13': lambda x, y, zt: [('foot', cy(x, y, PT, PT + 5.5, 17)), ('bot', sq(x, y, PT + 5.5, PT + 17.5, 18)), ('neck', cy(x, y, PT + 17.5, zt - 16, 13)), ('top', sq(x, y, zt - 16, zt, 18))],
    'sq18_ends_sq11': lambda x, y, zt: [('foot', cy(x, y, PT, PT + 5.5, 17)), ('bot', sq(x, y, PT + 5.5, PT + 17.5, 18)), ('neck', sq(x, y, PT + 17.5, zt - 16, 11, 1.0)), ('top', sq(x, y, zt - 16, zt, 18))],
    'sq18_ends_sq9': lambda x, y, zt: [('foot', cy(x, y, PT, PT + 5.5, 17)), ('bot', sq(x, y, PT + 5.5, PT + 17.5, 18)), ('neck', sq(x, y, PT + 17.5, zt - 16, 9, 1.0)), ('top', sq(x, y, zt - 16, zt, 18))],
    'ends_sq18r4_d13': lambda x, y, zt: [('bot', sq(x, y, PT + 5.5, PT + 17.5, 18, 4)), ('top', sq(x, y, zt - 16, zt, 18, 4))],
    'ends_sq16_d13': lambda x, y, zt: [('bot', sq(x, y, PT + 5.5, PT + 17.5, 16)), ('top', sq(x, y, zt - 16, zt, 16))],
    'ends_sq17r3_d13': lambda x, y, zt: [('bot', sq(x, y, PT + 5.5, PT + 17.5, 17, 3)), ('top', sq(x, y, zt - 16, zt, 17, 3))],
    'd19_ends_d13_B2': lambda x, y, zt: [('foot', cy(x, y, PT, PT + 5.5, 17)), ('bot', cy(x, y, PT + 5.5, PT + 17.5, 19)), ('neck', cy(x, y, PT + 17.5, zt - 16, 13)), ('top', cy(x, y, zt - 16, zt, 19))],
}
def main():
    ctx = [(n, s) for k, n, s in L.context() if k == 'HARD' and not any(w in n.lower() for w in ('spacer', 'stud', 'set screw', 'coupling'))]
    res = {}
    for x, y, r, _ in EP.studs():
        if 'seamlock' in r: continue
        if len(sys.argv) > 1 and '%.0f,%.0f' % (x, y) not in sys.argv[1:]: continue
        zt = EN.stud_top(r, x); site = '%.0f,%.0f' % (x, y); res[site] = {}
        near = [(n, s) for n, s in ctx if (lambda b: not (b.xmax < x - 20 or b.xmin > x + 20 or b.ymax < y - 20 or b.ymin > y + 20))(s.BoundingBox())]
        for cn, f in CAND.items():
            rows = []
            for zone, w in f(x, y, zt):
                v_ = w.val()
                for n, s in near:
                    try: c = v_.intersect(s); v = c.Volume()
                    except Exception: v = -1
                    if v > 0.01: bb = c.BoundingBox(); rows.append((zone, n[:50], round(v, 2), round(bb.zmin, 1), round(bb.zmax, 1)))
            res[site][cn] = rows
        print(site, {k: len(v) for k, v in res[site].items()}, flush=True)
    json.dump(res, open(os.path.join(L.OUT, 'spacer_alt%s.json' % ('2' if len(sys.argv) > 1 else '')), 'w'), indent=1); print('ALT_DONE', flush=True)
if __name__ == '__main__': main()
