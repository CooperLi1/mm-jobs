"""2026-12-06 printed standoff spacers: does a d22 spacer fit at each of the 14 stud sites? (2nd Mac: reads the 465 MB base_electronics.step)
Per site, against every neighbour (base / lift / sleeve near.brep, column_v2 col.py incl. the D1 dock, dock shoes, electrical bodies from
electrical/packaging/base_electronics.step, electrical fastener bodies, wire routes (keep-out STEP 'route_*' tubes = real cables), the other
electrical keep-outs (soft), every base_v2 cover part and its screws / sleeves):
  new = d22 envelope PT .. top (the thread sets the final angle, so the whole circle is the part); old = M8 rod + M8 x 30 coupling (d14.4, top 30).
  vol  = common volume with the envelope (PT + 0.01 .. top - 0.01)
  gap  = BRepExtrema distance from the envelope trimmed 0.5 at both ends (so the plate under it and the cover seated on top read 0.5, not 0)
  free = distance from the stud axis (PT + 0.5 .. top - 0.5) to the nearest HARD neighbour = the largest radius that fits with 0 clearance.
Flags: HARD gap < 0.5 (static rule), SOFT keep-out overlap. -> out/spacer_fit.json / .md, renders/spacer_*.png"""
import os, sys, json, math, time, pickle
import numpy as np, cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
import asm, enclosure as EN, enc_params as EP, spacers as SP
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
PK = os.path.join(ROOT, 'electrical', 'packaging')
WIN = 45.0                                   # neighbours whose bbox comes within this of the site axis (xy) are tested

def bb(s): b = s.BoundingBox(); return (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)
def near_site(b, x, y, zt, w=WIN): return not (b[1] < x - w or b[0] > x + w or b[3] < y - w or b[2] > y + w or b[5] < SP.PT - 1 or b[4] > zt + 5)

def xcaf_named(path, keep):
    """named solids of a STEP assembly (XCAF), only those where keep(bbox) is true."""
    from OCP.STEPCAFControl import STEPCAFControl_Reader
    from OCP.TDocStd import TDocStd_Document
    from OCP.XCAFDoc import XCAFDoc_DocumentTool
    from OCP.TDF import TDF_LabelSequence, TDF_Label
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.TDataStd import TDataStd_Name
    from OCP.TopLoc import TopLoc_Location
    doc = TDocStd_Document(TCollection_ExtendedString('x')); r = STEPCAFControl_Reader(); r.SetNameMode(True); r.ReadFile(path); r.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); labs = TDF_LabelSequence(); st.GetFreeShapes(labs); out = []
    def nm(l):
        a = TDataStd_Name(); return a.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(), a) else '?'
    def walk(l, loc, pname):
        n = nm(l)
        if st.IsReference_s(l):
            rl = TDF_Label(); st.GetReferredShape_s(l, rl); loc = loc.Multiplied(st.GetLocation_s(l)); n2 = nm(rl)
            return walk(rl, loc, n if n != '?' else pname)
        if st.IsAssembly_s(l):
            c = TDF_LabelSequence(); st.GetComponents_s(l, c)
            for i in range(1, c.Length() + 1): walk(c.Value(i), loc, n)
            return
        name = pname if pname not in ('?', None) else n
        if 'base_and_lift_structure' in name or 'wheel_hubs' in name: return        # = near.brep (base STEP) already
        sh = cq.Shape.cast(st.GetShape_s(l).Moved(loc))
        for s in sh.Solids():
            if keep(bb(s)): out.append((name, s))
    for i in range(1, labs.Length() + 1): walk(labs.Value(i), TopLoc_Location(), None)
    return out

def tail_cut(sites):
    """LOCAL FIT CHECK ONLY (band geometry = band agent, main 2026-12-06): web hole d23 round each shelf-stud spacer
    (z 200 .. shelf bottom ZC0 - 3) and, on the +y side, the BM-L lip notch widened to x +-11.5."""
    c = None; zs = EN.ZC0 - 3.0; n_ = EP.BML_SLIDE_NOTCH
    for x, y, zt, role in sites:
        if 'shelf' not in role: continue
        k = EN.cyl(x, y, 200.0, zs, EP.SPACER['web_hole'])
        if y > 0: k = k.union(EN.box(x - EP.SPACER['lip_notch_hw'], x + EP.SPACER['lip_notch_hw'], y + n_['y'][0], y + n_['y'][1], n_['z0'], zs))
        c = k if c is None else c.union(k)
    return c.val()
def covers_tail():
    """made cover parts as in Onshape today (out/frozen STEPs) with this change's band tail cut applied."""
    import glob
    sites = [(x, y, EN.stud_top(r, x), r) for x, y, r, _ in EN.STUDS if 'seamlock' not in r]
    cut = tail_cut(sites); out = []
    for f in sorted(glob.glob(os.path.join(HERE, 'out', 'frozen', '*.step'))):
        b = os.path.basename(f)
        if b.startswith(('JB_', 'DM_battery_dome.', 'base_v2_assembly', 'hardware_')): continue
        s = cq.importers.importStep(f).val()
        if b.startswith(('BF_', 'BM_', 'BR_')): s = s.cut(cut)
        out.append((b[:-5], s))
    return out

def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    if not d.IsDone(): return None, None
    p = d.PointOnShape2(1); return d.Value(), (round(p.X(), 1), round(p.Y(), 1), round(p.Z(), 1))
def vol(a, b):
    try: return a.intersect(b).Volume()
    except Exception: return -1.0

def main():
    t0 = time.time()
    sites = [(x, y, EN.stud_top(r, x), r) for x, y, r, _ in EN.STUDS if 'seamlock' not in r]
    keep = lambda b: any(near_site(b, x, y, zt) for x, y, zt, _ in sites)
    hard, soft = [], []
    LIGHT = os.environ.get('LIGHT') == '1'           # local low-memory run: wires / keep-outs / fasteners / covers / dock shoes only
    NB = os.environ.get('NB')                        # re-check against a saved neighbour set (out/spacer_nb.brep from a full 2nd-Mac run) + fresh covers
    if NB:
        sol = cq.Shape.importBrep(os.path.join(HERE, 'out', NB + '.brep')).Solids(); nmz = json.load(open(os.path.join(HERE, 'out', NB + '.json')))
        cover = ('BF_', 'BM_', 'BR_', 'DM_', 'SL1', 'TC1', 'HW ')
        for (k, n), s_ in zip(nmz, sol):
            if n.startswith(cover): continue
            (hard if k == 'HARD' else soft).append((n, s_))
        for n, s_ in covers_tail(): hard.append((n, s_))
        hard += [('HW %s %.0f,%.0f' % (h['name'], *h['xy']), h['shape']) for h in EN.hardware() if h['name'] not in ('stud', 'spacer', 'spacer nuts', 'set screw')]
        LIGHT = True; TAG = '_nb'
    else: TAG = '_light' if LIGHT else ''
    if NB: pass
    elif not LIGHT:
        near = cq.Shape.importBrep(f'{asm.C}/near.brep').Solids(); names = pickle.load(open(f'{asm.C}/near_names.pkl', 'rb'))
        hard += [(g, s) for (g, b), s in zip(names, near) if g not in ('sleeve', 'column') and keep(b)]
        del near
        fo, _ = asm.fresh_others(); hard += [(g, s) for g, s in fo if keep(bb(s))]
    hard += [('dock_shoe', s) for s in EN.dock_shoes() if keep(bb(s))]
    print('mech', len(hard), round(time.time() - t0), flush=True)
    if not NB:
      el = [] if LIGHT else xcaf_named(os.path.join(PK, 'base_electronics.step'), keep)
      hard += [('elec ' + n, s) for n, s in el if not n.lower().startswith('enclosure')]
      print('elec bodies', len(el), round(time.time() - t0), flush=True)
      fb = os.path.join(PK, 'fastener_bodies.step')
      if os.path.exists(fb): hard += [('elec fastener ' + n, s) for n, s in xcaf_named(fb, keep)]
      for n, s in xcaf_named(os.path.join(PK, 'base_electronics_keepouts.step'), keep):
        (hard if n.startswith('route_') else soft).append(('elec ' + n, s))
      for n, s in covers_tail():
        if keep(bb(s)): hard.append((n, s))
      hard += [('HW %s %.0f,%.0f' % (h['name'], *h['xy']), h['shape']) for h in EN.hardware() if h['name'] not in ('stud', 'spacer', 'spacer nuts', 'set screw')]
    print('obstacles hard', len(hard), 'soft', len(soft), round(time.time() - t0), flush=True)
    res = []
    for x, y, zt, role in sites:
        envv = SP.envelope(x, y, zt, z0=SP.PT + 0.01, z1=zt - 0.01).val(); envd = SP.envelope(x, y, zt, z0=SP.PT + 0.5, z1=zt - 0.5).val()
        oldv = SP.old_stud(x, y, zt).intersect(SP.envelope(x, y, zt, d=30, z0=SP.PT + 0.01, z1=zt - 0.01)).val()
        oldd = SP.old_stud(x, y, zt).intersect(SP.envelope(x, y, zt, d=30, z0=SP.PT + 0.5, z1=zt - 0.5)).val()
        axis = cq.Edge.makeLine(cq.Vector(x, y, SP.PT + 0.5), cq.Vector(x, y, zt - 0.5))
        rows = []; free = (99.0, None)
        for kind, lst in (('HARD', hard), ('SOFT', soft)):
            for n, s in lst:
                b = bb(s)
                if not near_site(b, x, y, zt, 16.0): continue
                g, p = dist(envd, s)
                if g is None or g > 3.0: continue
                v = vol(envv, s); go, _ = dist(oldd, s); vo = vol(oldv, s)
                if kind == 'HARD':
                    fa, pa = dist(cq.Shape.cast(axis.wrapped), s)
                    if fa is not None and fa < free[0]: free = (fa, n)
                rows.append(dict(kind=kind, other=n, gap=round(g, 2), at=p, vol=round(v, 2), old_gap=round(go, 2) if go is not None else None, old_vol=round(vo, 2)))
        rows.sort(key=lambda r: (r['kind'], r['gap']))
        bad = [r for r in rows if (r['kind'] == 'HARD' and r['gap'] < 0.49) or (r['kind'] == 'SOFT' and r['vol'] > 0.01)]
        res.append(dict(xy=(x, y), role=role, top=zt, L=round(zt - SP.PT, 2), free_radius=round(free[0], 2), free_by=free[1], rows=rows, flags=bad))
        print('SITE', (x, y), role, 'free r', round(free[0], 2), free[1], 'flags', [(r['other'][:50], r['gap'], r['vol']) for r in bad], flush=True)
    json.dump(dict(sites=res, spacer=EP.SPACER, seconds=round(time.time() - t0)), open(os.path.join(HERE, 'out', 'spacer_fit%s.json' % TAG), 'w'), indent=1)
    nb = [(k, n, s) for k, lst in (('HARD', hard), ('SOFT', soft)) for n, s in lst if any(near_site(bb(s), x, y, zt, 40) for x, y, zt, _ in sites)]
    cq.Compound.makeCompound([s for _, _, s in nb]).exportBrep(os.path.join(HERE, 'out', 'spacer_nb%s.brep' % TAG))
    json.dump([(k, n) for k, n, _ in nb], open(os.path.join(HERE, 'out', 'spacer_nb%s.json' % TAG), 'w'))
    print('done', round(time.time() - t0))

if __name__ == '__main__': main()
