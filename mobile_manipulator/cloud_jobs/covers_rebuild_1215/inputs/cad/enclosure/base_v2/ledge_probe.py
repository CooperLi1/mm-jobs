"""2026-12-07 base-ledge redesign: free-space probe round the band's inside perimeter (2nd Mac: reads base_electronics.step).
  nb   -> out/ledge/ledge_nb.brep + .json: every hard / soft neighbour whose bbox reaches the perimeter zone (band inner face .. 100 mm in, z PT-1 .. PT+120)
  map  -> out/ledge/map_z*.png: top-view sections of those neighbours at several z, with the plate outline, band inner face, plate taps."""
import os, sys, json, pickle, time
import numpy as np, cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out', 'ledge'); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
import enc_params as EP
PT = EP.PT; AI, BI = EP.A_IN, EP.B_IN
ZMAX = PT + 120.0
def bb(s): b = s.BoundingBox(); return (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)
def keep(b):
    if b[5] < PT - 1 or b[4] > ZMAX: return False
    if b[1] - b[0] > 700 and b[3] - b[2] > 600: return False          # the plate itself
    inner = (b[0] > -(AI - 100) and b[1] < AI - 100 and b[2] > -(BI - 100) and b[3] < BI - 100)
    return not inner

def nb():
    import asm, enclosure as EN, spacer_fit as SF
    t0 = time.time(); hard, soft = [], []
    near = cq.Shape.importBrep(f'{asm.C}/near.brep').Solids(); names = pickle.load(open(f'{asm.C}/near_names.pkl', 'rb'))
    hard += [(g, s) for (g, b), s in zip(names, near) if g not in ('sleeve', 'column') and keep(b)]; del near
    fo, _ = asm.fresh_others(); hard += [(g, s) for g, s in fo if keep(bb(s))]
    hard += [('dock_shoe', s) for s in EN.dock_shoes() if keep(bb(s))]
    print('mech', len(hard), round(time.time() - t0), flush=True)
    el = SF.xcaf_named(os.path.join(SF.PK, 'base_electronics.step'), keep)
    hard += [('elec ' + n, s) for n, s in el if not n.lower().startswith('enclosure')]
    fb = os.path.join(SF.PK, 'fastener_bodies.step')
    if os.path.exists(fb): hard += [('elec fastener ' + n, s) for n, s in SF.xcaf_named(fb, keep)]
    for n, s in SF.xcaf_named(os.path.join(SF.PK, 'base_electronics_keepouts.step'), keep):
        (hard if n.startswith('route_') else soft).append(('elec ' + n, s))
    print('total hard', len(hard), 'soft', len(soft), round(time.time() - t0), flush=True)
    allx = [('HARD', n, s) for n, s in hard] + [('SOFT', n, s) for n, s in soft]
    cq.Compound.makeCompound([s for _, _, s in allx]).exportBrep(os.path.join(OUT, 'ledge_nb.brep'))
    json.dump([(k, n, [round(v, 2) for v in bb(s)]) for k, n, s in allx], open(os.path.join(OUT, 'ledge_nb.json'), 'w'))
    print('NB_DONE', round(time.time() - t0), flush=True)

def load_nb():
    sol = cq.Shape.importBrep(os.path.join(OUT, 'ledge_nb.brep')).Solids(); meta = json.load(open(os.path.join(OUT, 'ledge_nb.json')))
    return [(k, n, s) for (k, n, _), s in zip(meta, sol)]

def section_polys(s, z):
    """xy points of the section edges of solid s at height z (list of polylines)."""
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
    from OCP.gp import gp_Pln, gp_Pnt, gp_Dir
    try:
        sec = BRepAlgoAPI_Section(s.wrapped, gp_Pln(gp_Pnt(0, 0, z), gp_Dir(0, 0, 1))); sec.Build()
        sh = cq.Shape.cast(sec.Shape()); out = []
        for e in sh.Edges():
            n = 12; pts = [e.positionAt(i / n) for i in range(n + 1)]; out.append(np.array([[p.x, p.y] for p in pts]))
        return out
    except Exception: return []

def mapping(zs=(53.0, 58.0, 64.0, 70.0, 78.0, 90.0, 105.0)):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    items = load_nb(); HOLES = json.load(open(os.path.join(EP.CAD, 'out', 'base_plate_hole_table.json')))['all_taps']
    oct_in = np.array(EP.octagon(AI, BI, EP.C_IN) + [EP.octagon(AI, BI, EP.C_IN)[0]])
    pl = np.array(EP.PLATE + [EP.PLATE[0]])
    rows = {}
    for z in zs:
        fig, ax = plt.subplots(figsize=(22, 17)); ax.set_aspect('equal')
        ax.plot(oct_in[:, 0], oct_in[:, 1], 'k-', lw=1.2); ax.plot(pl[:, 0], pl[:, 1], 'b-', lw=0.8)
        hit = []
        for k, n, s in items:
            b = bb(s)
            if not (b[4] <= z <= b[5]): continue
            ps = section_polys(s, z)
            if not ps: continue
            col = 'r' if k == 'HARD' else 'orange'
            for p in ps: ax.plot(p[:, 0], p[:, 1], '-', color=col, lw=0.7)
            c = np.vstack(ps).mean(axis=0); hit.append((n[:40], [round(v, 1) for v in b]))
            if np.hypot(*(c / [AI, BI])) > 0.0: ax.text(c[0], c[1], n[:28], fontsize=5, color=col)
        for g in HOLES:
            for x, y in g['xy']: ax.plot(x, y, 'g+', ms=8); ax.text(x + 3, y + 3, '%g,%g' % (x, y), fontsize=5, color='g')
        ax.set_xlim(-420, 420); ax.set_ylim(-340, 340); ax.grid(True, lw=0.3); ax.set_xticks(range(-400, 401, 20)); ax.set_yticks(range(-340, 341, 20))
        ax.tick_params(labelsize=5); ax.set_title('z %.1f: red hard / orange soft section, black band inner face, blue plate, green plate taps' % z)
        fig.savefig(os.path.join(OUT, 'map_z%03d.png' % int(z)), dpi=110); plt.close(fig); rows[z] = hit
    json.dump({str(k): v for k, v in rows.items()}, open(os.path.join(OUT, 'map_hits.json'), 'w'), indent=0)
    print('MAP_DONE', flush=True)

if __name__ == '__main__':
    if 'nb' in sys.argv: nb()
    if 'map' in sys.argv: mapping()
    if 'map2' in sys.argv: mapping(tuple(float(a) for a in sys.argv[sys.argv.index('map2') + 1:]))
