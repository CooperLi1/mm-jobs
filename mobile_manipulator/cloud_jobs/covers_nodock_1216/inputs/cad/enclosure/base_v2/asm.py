"""Full-assembly loader + EXACT interference (B-rep common volume) of every base_v2 part against the current assembly, read only:
  base STEP (cad/out/base_assembly.step), lift STEP (fixed + moving group at the BOTTOM STOP = Z_MIN - 4.8), both arms parked (arm_parked.step,
  placed on the crossbar at the stop), carriage sleeve (carriage_v1/out/sleeve.step, carriage coordinates), column_v2 fixed parts (col.py: shell, dock...).
    <cqw venv>/bin/python asm.py load      -> cache/*.npz (meshes for renders / sightlines) + cache/near.brep (only solids near the enclosure)
    <cqw venv>/bin/python asm.py check     -> out/interference.json / .log (uses cache/near.brep + enclosure.parts() + hardware())"""
import os, sys, json, time, pickle
import numpy as np, cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); ENC = os.path.dirname(HERE); CAD = os.path.dirname(ENC); C = os.path.join(HERE, 'cache'); OUT = os.path.join(HERE, 'out')
sys.path.insert(0, os.path.join(CAD, 'lift')); import params_lift as L
import enc_params as EP
STOP = L.Z_MIN - 4.8
SRC = dict(base=f'{CAD}/out/base_assembly.step', lift=(f'{CAD}/lift/out/lift_module_CHECKED.step' if os.path.exists(f'{CAD}/lift/out/CHECKED.txt') else f'{CAD}/lift/out/lift_module.step'), arm=f'{CAD}/arm/out/arm_parked.step', sleeve=f'{ENC}/carriage_v2/out/sleeve2_B.step')

def bb(s): b = s.BoundingBox(); return [b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax]
def tess_list(items, tol=0.5, ang=0.4):
    Ps, Ts, Ss, Gs, off = [], [], [], [], 0
    for i, (g, s) in enumerate(items):
        v, tr = s.tessellate(tol, ang)
        if not tr: continue
        Ps.append(np.array([p.toTuple() for p in v])); Ts.append(np.array(tr) + off); Ss.append(np.full(len(tr), i)); off += len(v)
    return np.concatenate(Ps).astype(np.float32), np.concatenate(Ts).astype(np.int32), np.concatenate(Ss).astype(np.int32)

def load():
    t0 = time.time(); items = []; meta = {}
    def stamp(k): st = os.stat(SRC[k]); meta[k] = dict(src=SRC[k], mtime=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(st.st_mtime)), size=st.st_size)
    # base
    stamp('base'); sb = cq.importers.importStep(SRC['base']).val().Solids(); print('base', len(sb), 'solids', round(time.time() - t0), 's', flush=True)
    for s in sb:
        b = bb(s); g = 'wheels' if (150 < b[5] - b[4] < 215 and b[4] < 5) else 'base'; items.append((g, s))
    # lift: datum from the upright bottoms; moving group (crossbar +-) to the bottom stop
    stamp('lift'); sl = cq.importers.importStep(SRC['lift']).val().Solids(); B = [bb(s) for s in sl]
    up = [b for b in B if b[5] - b[4] > 1000 and 35 < b[3] - b[2] < 45]; dz0 = EP.PT - min(b[4] for b in up) if up else EP.PT - 55.0
    bar = [i for i, b in enumerate(B) if 590 < b[3] - b[2] < 650 and 30 < b[5] - b[4] < 50][0]; TS = B[bar][5] + dz0
    for s, b in zip(sl, B):
        mov = b[4] + dz0 >= TS - 260 and b[5] + dz0 <= TS + 120
        items.append(('lift_moving' if mov else 'lift_fixed', s.translate(cq.Vector(0, 0, dz0 + ((STOP - TS) if mov else 0.0)))))
    meta['lift'].update(dz0=dz0, bar_top_in_step=TS, stop=STOP); print('lift', len(sl), round(time.time() - t0), 's', flush=True)
    # arms parked: placed by their crossbar copy (dropped) onto the bar top at the stop
    sa = []; Ba = []
    if os.environ.get('NOARM') != '1':   # 2026-12-05: arm_parked.step is the retired heavy arm; arm_b park clearance = arm_park_check.py
        stamp('arm'); sa = cq.importers.importStep(SRC['arm']).val().Solids(); Ba = [bb(s) for s in sa]
    else: meta['arm'] = dict(skipped='NOARM=1 (arm_b: arm_park_check.py)')
    ib = [i for i, b in enumerate(Ba) if 600 < b[3] - b[2] < 660 and 30 < b[5] - b[4] < 50]
    dza = (STOP - Ba[ib[0]][5]) if ib else (STOP - L.Z_MIN)
    for i, s in enumerate(sa):
        if i in ib: continue
        items.append(('arms', s.translate(cq.Vector(0, 0, dza))))
    meta['arm'].update(dz=dza, bar_found=bool(ib)) if sa else None; print('arm', len(sa), round(time.time() - t0), 's', flush=True)
    # carriage sleeve (carriage coordinates: z above the bar top)
    if os.path.exists(SRC['sleeve']):
        stamp('sleeve'); ss = cq.importers.importStep(SRC['sleeve']).val().Solids()
        for s in ss: items.append(('sleeve', s.translate(cq.Vector(0, 0, STOP))))
    # column_v2 fixed parts (shell, dock, ...) from their code, read only
    try:
        sys.path.insert(0, os.path.join(ENC, 'column_v2')); cwd = os.getcwd(); os.chdir(os.path.join(ENC, 'column_v2'))
        import col
        for p in col.fixed_parts():
            for s in p['shape'].val().Solids(): items.append(('column', s))
        meta['column_v2'] = dict(src=os.path.join(ENC, 'column_v2', 'col.py'), mtime=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(os.path.getmtime(os.path.join(ENC, 'column_v2', 'col.py')))),
                                 parts=[p['name'] for p in col.fixed_parts()])
        os.chdir(cwd)
    except Exception as ex:
        meta['column_v2'] = dict(error=repr(ex)); os.chdir(HERE)
    print('column', meta['column_v2'].get('parts', meta['column_v2'].get('error')), round(time.time() - t0), 's', flush=True)
    # meshes per group
    groups = sorted(set(g for g, _ in items))
    for g in groups:
        sub = [(g, s) for gg, s in items if gg == g]
        if os.path.exists(f'{C}/{g}.npz') and 'retess' not in sys.argv: continue          # keep meshes from an earlier run of the same STEPs
        P, T, S = tess_list(sub); np.savez_compressed(f'{C}/{g}.npz', P=P, T=T, S=S, B=np.array([bb(s) for _, s in sub], np.float32))
    # solids near the enclosure (for repeated exact checks)
    ai, bi = EP.A_IN - 60, EP.B_IN - 60; xy = [(x, y) for x, y, *_ in EP.studs()]
    near = []; names = []
    for g, s in items:
        b = bb(s)
        inside = (-ai < b[0] and b[1] < ai and -bi < b[2] and b[3] < bi and b[5] < EP.E['cover_bot'] - 35)
        by_stud = any(b[0] - 25 < x < b[1] + 25 and b[2] - 25 < y < b[3] + 25 for x, y in xy)
        if (not inside or by_stud) and b[4] < EP.E['top_z'] + 40: near.append(s); names.append((g, [round(v, 1) for v in b]))
    cq.Compound.makeCompound(near).exportBrep(f'{C}/near.brep'); pickle.dump(names, open(f'{C}/near_names.pkl', 'wb'))
    json.dump(meta, open(f'{C}/asm_src.json', 'w'), indent=1)
    print('near', len(near), 'of', len(items), 'saved', round(time.time() - t0), 's', flush=True)

def fresh_others():
    """column_v2 fixed parts and the carriage_v2 sleeve variant A (at the bottom stop) straight from their CURRENT code (read only)."""
    out = []; meta = {}
    for mod, d in (('col', 'column_v2'), ('sleeve2', 'carriage_v2')):
        p = os.path.join(ENC, d); sys.path.insert(0, p); cwd = os.getcwd(); os.chdir(p)
        try:
            if mod == 'col':
                import col
                for q in col.fixed_parts():
                    for s in q['shape'].val().Solids(): out.append(('column', s))
                meta['column_v2'] = time.ctime(os.path.getmtime(os.path.join(p, 'col.py')))
            else:                                                   # carriage_v2 FINAL export (tall collar, variant A)
                f = os.path.join(p, 'out', 'sleeve2_B.step'); sl = cq.importers.importStep(f).val().Solids()
                zmin = min(s.BoundingBox().zmin for s in sl); dz = STOP if zmin < 0 else 0.0     # carriage coordinates (dz above the bar top) -> robot
                for s in sl: out.append(('carriage_v2 A', s.translate(cq.Vector(0, 0, dz))))
                meta['carriage_v2'] = dict(src=f, mtime=time.ctime(os.path.getmtime(f)), placed_dz=dz)
        except Exception as ex: meta[d] = 'ERROR ' + repr(ex)
        finally: os.chdir(cwd)
    return out, meta

def check(tag='', extra=None):
    import enclosure as EN
    t0 = time.time()
    near = cq.Shape.importBrep(f'{C}/near.brep').Solids(); names = pickle.load(open(f'{C}/near_names.pkl', 'rb'))
    keep = [i for i, (g, b) in enumerate(names) if g not in ('sleeve', 'column')]          # stale copies: replaced by fresh code below
    near = [near[i] for i in keep]; names = [names[i] for i in keep]
    fo, fmeta = fresh_others(); near += [s for _, s in fo]; names += [(g, [round(v, 1) for v in bb(s)]) for g, s in fo]
    import json as _j; src = _j.load(open(f'{C}/asm_src.json')); src.update(fresh=fmeta); _j.dump(src, open(f'{C}/asm_src.json', 'w'), indent=1)
    for s_ in EN.dock_shoes(): near.append(s_); names.append(('dock_shoe (electrical rev 1.2)', [round(v, 1) for v in bb(s_)]))
    ko = elec_keepouts(); near += [s for _, s in ko]; names += [('elec_ko ' + n, [round(v, 1) for v in bb(s)]) for n, s in ko]
    k = EP.BRAKE_KO; g_ = k['grow']; near.append(cq.Workplane('XY').box(k['x'][1] - k['x'][0] + 2 * g_, k['y'][1] - k['y'][0] + 2 * g_, k['z'][1] - k['z'][0] + 2 * g_, centered=False)
                                         .translate((k['x'][0] - g_, k['y'][0] - g_, k['z'][0] - g_)).val())
    names.append(('brake_resistor_keepout_grown10', [k['x'][0] - g_, k['x'][1] + g_, k['y'][0] - g_, k['y'][1] + g_, k['z'][0] - g_, k['z'][1] + g_]))
    mine = [(p['name'], p['shape']) for p in EN.parts()] + [('HW %s %.0f,%.0f' % (h['name'], *h['xy']), h['shape']) for h in EN.hardware()]
    res = []
    from scipy.spatial import cKDTree
    def pts(s, tol=1.0):
        try: v, t = s.tessellate(tol, 0.5)
        except Exception: return np.zeros((0, 3))
        if not t: return np.array([v_.toTuple() for v_ in v])
        P = np.array([v_.toTuple() for v_ in v]); T = np.array(t); a_, b_, c_ = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
        A = 0.5 * np.linalg.norm(np.cross(b_ - a_, c_ - a_), axis=1); n = int(A.sum() / 4.0) + 1
        rng = np.random.default_rng(0); i = rng.choice(len(T), n, p=A / A.sum()) if A.sum() > 0 else np.zeros(0, int)
        u, w = rng.random(n), rng.random(n); f = u + w > 1; u[f], w[f] = 1 - u[f], 1 - w[f]
        return np.vstack([P, a_[i] + u[:, None] * (b_[i] - a_[i]) + w[:, None] * (c_[i] - a_[i])])
    trees = {}
    print('prefilter: sampling', len(near), 'solids', flush=True)
    for n, s in mine:
        a = bb(s); tm = cKDTree(pts(s, 0.5))
        for k, ((g, b), o) in enumerate(zip(names, near)):
            if b[1] < a[0] or b[0] > a[1] or b[3] < a[2] or b[2] > a[3] or b[5] < a[4] or b[4] > a[5]: continue
            if k not in trees: trees[k] = pts(o)
            q = np.asarray(trees[k]).reshape(-1, 3)
            if len(q) and tm.query(q, distance_upper_bound=3.0)[0].min() > 2.5: continue        # meshes >= 2.5 apart: no volume possible
            if n.startswith('HW') and g == 'base' and b[1] - b[0] > 700: continue        # the plate: standoff rods are threaded into it (intended)
            try: v = s.intersect(o).Volume()
            except Exception: v = -1.0
            if v > 0.01 or v < 0:
                c = s.intersect(o).Center() if v > 0 else None
                res.append(dict(part=n, group=g, other_bbox=b, vol_mm3=round(v, 2), at=[round(c.x, 1), round(c.y, 1), round(c.z, 1)] if c else None))
    json.dump(dict(src=json.load(open(f'{C}/asm_src.json')), stop=STOP, clashes=res), open(f'{OUT}/interference{tag}.json', 'w'), indent=1)
    print('%d clashes (%.0f s)' % (len(res), time.time() - t0))
    for r in res: print('  %-36s x %-12s %10.2f mm3 at %s  other bbox %s' % (r['part'], r['group'], r['vol_mm3'], r['at'], r['other_bbox']))
    return res

def elec_keepouts():
    """electrical/packaging/base_electronics_keepouts.step (read only), named solids; the battery LIFT-OUT zone is skipped (the dome comes off first)."""
    from OCP.STEPCAFControl import STEPCAFControl_Reader
    from OCP.TDocStd import TDocStd_Document
    from OCP.XCAFDoc import XCAFDoc_DocumentTool
    from OCP.TDF import TDF_LabelSequence, TDF_Label
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.TDataStd import TDataStd_Name
    f = os.path.join(CAD, '..', 'electrical', 'packaging', 'base_electronics_keepouts.step')
    if not os.path.exists(f): return []
    doc = TDocStd_Document(TCollection_ExtendedString('ko')); r = STEPCAFControl_Reader(); r.SetNameMode(True); r.ReadFile(f); r.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); labs = TDF_LabelSequence(); st.GetFreeShapes(labs); out = []
    def nm(l):
        a = TDataStd_Name(); return a.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(), a) else '?'
    def walk(l):
        if st.IsAssembly_s(l):
            c = TDF_LabelSequence(); st.GetComponents_s(l, c)
            for i in range(1, c.Length() + 1): walk(c.Value(i))
            return
        n = nm(l)
        if n == '?' and st.IsReference_s(l):
            rl = TDF_Label(); st.GetReferredShape_s(l, rl); n = nm(rl)
        if '_lif' in n or 'lift-out' in n.lower(): return
        for s in cq.Shape.cast(st.GetShape_s(l)).Solids(): out.append((n, s))
    for i in range(1, labs.Length() + 1): walk(labs.Value(i))
    return out

def relift():
    """reload ONLY the lift STEP (newer than near.brep): replace the lift groups in near.brep / near_names.pkl and the lift meshes."""
    t0 = time.time(); sl = cq.importers.importStep(SRC['lift']).val().Solids(); B = [bb(s) for s in sl]
    up = [b for b in B if b[5] - b[4] > 1000 and 35 < b[3] - b[2] < 45]; dz0 = EP.PT - min(b[4] for b in up) if up else EP.PT - 55.0
    bar = [i for i, b in enumerate(B) if 590 < b[3] - b[2] < 650 and 30 < b[5] - b[4] < 50][0]; TS = B[bar][5] + dz0
    items = []
    for s, b in zip(sl, B):
        mov = b[4] + dz0 >= TS - 260 and b[5] + dz0 <= TS + 120
        items.append(('lift_moving' if mov else 'lift_fixed', s.translate(cq.Vector(0, 0, dz0 + ((STOP - TS) if mov else 0.0)))))
    for g in ('lift_fixed', 'lift_moving'):
        sub = [(g, s) for gg, s in items if gg == g]; P, T, S = tess_list(sub)
        np.savez_compressed(f'{C}/{g}.npz', P=P, T=T, S=S, B=np.clip(np.array([bb(s) for _, s in sub]), -1e6, 1e6).astype(np.float32))
    near = cq.Shape.importBrep(f'{C}/near.brep').Solids(); names = pickle.load(open(f'{C}/near_names.pkl', 'rb'))
    keep = [i for i, (g, b) in enumerate(names) if not g.startswith('lift')]; near = [near[i] for i in keep]; names = [names[i] for i in keep]
    ai, bi = EP.A_IN - 60, EP.B_IN - 60; xy = [(x, y) for x, y, *_ in EP.studs()]
    for g, s in items:
        b = bb(s); inside = (-ai < b[0] and b[1] < ai and -bi < b[2] and b[3] < bi and b[5] < EP.E['cover_bot'] - 35)
        by_stud = any(b[0] - 25 < x < b[1] + 25 and b[2] - 25 < y < b[3] + 25 for x, y in xy)
        if (not inside or by_stud) and b[4] < EP.E['top_z'] + 40: near.append(s); names.append((g, [round(v, 1) for v in b]))
    cq.Compound.makeCompound(near).exportBrep(f'{C}/near.brep'); pickle.dump(names, open(f'{C}/near_names.pkl', 'wb'))
    src = json.load(open(f'{C}/asm_src.json')); st = os.stat(SRC['lift'])
    src['lift'] = dict(src=SRC['lift'], mtime=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(st.st_mtime)), size=st.st_size, dz0=dz0, bar_top_in_step=TS, stop=STOP)
    json.dump(src, open(f'{C}/asm_src.json', 'w'), indent=1); print('relift', len(sl), 'solids', round(time.time() - t0), 's', flush=True)

if __name__ == '__main__':
    if 'relift' in sys.argv: relift()
    os.makedirs(OUT, exist_ok=True)
    if 'load' in sys.argv: load()
    if 'check' in sys.argv: check(sys.argv[sys.argv.index('check') + 1] if len(sys.argv) > sys.argv.index('check') + 1 else '')
