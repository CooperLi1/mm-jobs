"""Render the 35 released SendCutSend STEPs and run light geometric screens for visual defects.
Usage: xvfb-run -a python3 -u render_parts.py <metal dir> <out dir>
Per part: iso, flat (normal of the largest plane face), back; per bend (cylindrical bend face, or sharp bend edge): outer + inner view of the
whole bend line, and a close-up of each bend END (relief area) from both sides; per flagged sliver face: a close-up with the face in red.
Screens (report only): thin / tiny faces (sliver), short edges, bend faces with holes in them, bend ends that are not straight
(relief or notch stopping inside the bend zone), bend-end material within 1 t of the bend zone end (knife edge)."""
import os, sys, re, json, math, time, traceback
import numpy as np
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Plane
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vcommon import Scene, poly_from_shape, edges_poly, sheets

SRC, DST = sys.argv[1], sys.argv[2]; os.makedirs(DST, exist_ok=True)
ONLY = os.environ.get('ONLY')
GREY = (0.72, 0.73, 0.75); RED = (0.9, 0.1, 0.1)
TMAP = {'030': 0.76, '063': 1.6, '125': 3.18, '187': 4.75, '.187in': 4.75, '190': 4.83, '250': 6.35}

def thick(name):
    if name.startswith('C4_'): return 6.35
    for k, v in TMAP.items():
        if '_' + k + '_' in name or '_' + k + 'in' in name or '_' + k + '.' in name: return v
    m = re.search(r'_(\d{3})_', name)
    return TMAP.get(m.group(1), 3.18) if m else 3.18

def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v)

def face_info(f):
    a = BRepAdaptor_Surface(f.wrapped); t = a.GetType(); d = dict(type='other')
    if t == GeomAbs_Plane:
        pl = a.Plane(); n = pl.Axis().Direction(); d = dict(type='plane', n=np.array([n.X(), n.Y(), n.Z()]))
        if f.wrapped.Orientation().name == 'TopAbs_REVERSED': d['n'] = -d['n']
    elif t == GeomAbs_Cylinder:
        c = a.Cylinder(); ax = c.Axis(); p, v = ax.Location(), ax.Direction()
        d = dict(type='cyl', r=c.Radius(), p=np.array([p.X(), p.Y(), p.Z()]), a=np.array([v.X(), v.Y(), v.Z()]))
    return d

def sample_face_boundary(f, n=24):
    pts = []
    for e in f.Edges():
        try: pts += [np.array(e.positionAt(t).toTuple()) for t in np.linspace(0, 1, n)]
        except Exception: pass
    return np.array(pts)

def analyse(sh, t):
    faces = sh.Faces(); rep = dict(n_solids=len(sh.Solids()), n_faces=len(faces), valid=bool(sh.isValid()))
    bb = sh.BoundingBox(); rep['bbox'] = [round(bb.xmin, 2), round(bb.ymin, 2), round(bb.zmin, 2), round(bb.xmax, 2), round(bb.ymax, 2), round(bb.zmax, 2)]
    infos = [face_info(f) for f in faces]
    # largest plane -> view normal
    best = max(((f.Area(), i) for i, f in enumerate(faces) if infos[i]['type'] == 'plane'), default=(0, None))
    rep['main_normal'] = infos[best[1]]['n'].round(4).tolist() if best[1] is not None else [0, 0, 1]
    # slivers: thin or tiny faces
    sl = []
    for i, f in enumerate(faces):
        A = f.Area(); per = sum(e.Length() for e in f.Edges()) or 1
        w = 2 * A / per                                    # ~ width of a long strip
        if infos[i]['type'] == 'cyl' and infos[i]['r'] < 12 and A / per > 0: pass
        if (A < 1.0) or (w < 0.35 and A < 50) or (w < 0.15):
            c = f.Center(); sl.append(dict(face=i, type=infos[i]['type'], area=round(A, 3), width=round(w, 3), at=[round(c.x, 2), round(c.y, 2), round(c.z, 2)]))
    rep['thin_faces'] = sl
    se = []
    for e in sh.Edges():
        L = e.Length()
        if L < 0.25:
            c = e.Center(); se.append(dict(len=round(L, 3), at=[round(c.x, 2), round(c.y, 2), round(c.z, 2)]))
    rep['short_edges'] = se[:40]; rep['n_short_edges'] = len(se)
    # bends: cylindrical faces whose axial length > 2.5 t and radius < 30 (holes are cylinders ~ t long)
    bends = []
    for i, f in enumerate(faces):
        d = infos[i]
        if d['type'] != 'cyl' or d['r'] > 30: continue
        P = sample_face_boundary(f)
        if not len(P): continue
        s = (P - d['p']) @ d['a']; L = s.max() - s.min()
        if L < 2.5 * t: continue
        # angular span (holes are full circles; bends < 180 deg)
        rv = P - d['p'] - np.outer(s, d['a']); ang = np.degrees(np.arctan2(rv @ np.cross(d['a'], unit(rv[0])), rv @ unit(rv[0])))
        span = ang.max() - ang.min()
        if span > 200: continue
        # end straightness: boundary points near each axial end
        ends = []
        for e in f.Edges():
            try: q = np.array([e.positionAt(tt).toTuple() for tt in np.linspace(0, 1, 16)])
            except Exception: continue
            se = (q - d['p']) @ d['a']
            if se.max() - se.min() < 0.5 * L:
                ends.append(dict(side='lo' if se.mean() < (s.min() + s.max()) / 2 else 'hi', axial=round(float(se.mean()), 2), end_spread=round(float(se.max() - se.min()), 3), kind=e.geomType(), len=round(e.Length(), 2)))
        bends.append(dict(face=i, r=round(d['r'], 3), axis_p=d['p'].round(3).tolist(), axis_a=d['a'].round(4).tolist(), axial=[round(float(s.min()), 2), round(float(s.max()), 2)],
                          length=round(float(L), 2), span_deg=round(float(span), 1), inner_wires=len(f.innerWires()), ends=ends,
                          center=np.array(f.Center().toTuple()).round(2).tolist()))
    rep['bend_faces'] = bends
    # sharp bends: an edge between two big plane faces whose normals differ by 10..170 deg, edge length > 3 t
    sharp = []
    if not bends:
      try:
        import OCP
        from OCP.TopExp import TopExp
        from OCP.TopTools import TopTools_IndexedDataMapOfShapeListOfShape
        from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE
        mp = TopTools_IndexedDataMapOfShapeListOfShape(); TopExp.MapShapesAndAncestors_s(sh.wrapped, TopAbs_EDGE, TopAbs_FACE, mp)
        def fidx_of(x):
            for i, f in enumerate(faces):
                if f.wrapped.IsSame(x.wrapped): return i
            return None
        for k in range(1, mp.Extent() + 1):
            e = cq.Edge(mp.FindKey(k)); lst = mp.FindFromIndex(k)
            if e.Length() < 3 * t or lst.Size() != 2: continue
            fs = [cq.Face(x) for x in lst]; ii = [fidx_of(x) for x in fs]
            if None in ii or infos[ii[0]]['type'] != 'plane' or infos[ii[1]]['type'] != 'plane': continue
            w = [2 * x.Area() / sum(y.Length() for y in x.Edges()) for x in fs]
            if min(w) < 1.5 * t: continue
            ang = math.degrees(math.acos(max(-1, min(1, float(infos[ii[0]]['n'] @ infos[ii[1]]['n'])))))
            if 10 < ang < 170:
                sharp.append(dict(edge_len=round(e.Length(), 2), angle=round(ang, 1), center=np.array(e.Center().toTuple()).round(2).tolist(),
                                  dir=unit(np.array(e.endPoint().toTuple()) - np.array(e.startPoint().toTuple())).round(4).tolist(),
                                  ends=[np.array(e.startPoint().toTuple()).round(2).tolist(), np.array(e.endPoint().toTuple()).round(2).tolist()]))
      except Exception as ex: print('sharp-bend scan failed', repr(ex), flush=True)
    rep['sharp_bends'] = sharp
    rep['bend_end_flags'] = [dict(face=b['face'], r=b['r'], center=b['center'], ends=[e for e in b['ends'] if e['end_spread'] > 0.05], n_end_edges=len(b['ends']))
                             for b in bends if any(e['end_spread'] > 0.05 for e in b['ends']) or len(b['ends']) > 2]
    return rep, faces

def group_bends(bends, t):
    """inner + outer cylinder of one bend share the axis: group by axis line"""
    groups = []
    for b in bends:
        a = np.array(b['axis_a']); p = np.array(b['axis_p'])
        for g in groups:
            ga = np.array(g[0]['axis_a']); gp = np.array(g[0]['axis_p'])
            if abs(abs(a @ ga) - 1) < 1e-3:
                dp = p - gp; dp = dp - (dp @ ga) * ga
                if np.linalg.norm(dp) < 1.0: g.append(b); break
        else: groups.append([b])
    return groups

def perp(a):
    a = unit(a); h = np.array([0, 0, 1.0]) if abs(a[2]) < 0.9 else np.array([1.0, 0, 0]); u = np.cross(a, h); return unit(u)

def run_part(path, rows, pngs):
    name = os.path.basename(path)[:-5]; t = thick(name); t0 = time.time()
    sh = cq.importers.importStep(path).val()
    rep, faces = analyse(sh, t); rep['name'] = name; rep['t'] = t
    pd = poly_from_shape(sh, 0.02, 0.1); ed = edges_poly(sh)
    sc = Scene((1600, 1200)); sc.add(pd, GREY, edges=ed)
    n = unit(rep['main_normal']); u = perp(n); v = np.cross(n, u)
    shots = [('iso', unit(n + 0.8 * u + 0.6 * v)), ('flat', n), ('back', -n), ('iso_back', unit(-n - 0.8 * u + 0.6 * v))]
    for tag, d in shots:
        up = v if abs(d @ np.array([0, 0, 1.0])) > 0.95 else None
        p = os.path.join(DST, f'{name}__{tag}.png'); sc.shot(d, p, up=tuple(v) if tag in ('flat', 'back') else up, label=f'{name}  {tag}'); pngs.append(p)
    # bends
    groups = group_bends(rep['bend_faces'], t); rep['n_bends'] = len(groups)
    for gi, g in enumerate(groups):
        a = unit(g[0]['axis_a']); p0 = np.array(g[0]['axis_p']); s_lo = min(b['axial'][0] for b in g); s_hi = max(b['axial'][1] for b in g)
        c = np.mean([b['center'] for b in g], axis=0); r = max(b['r'] for b in g)
        rad = unit(c - p0 - ((c - p0) @ a) * a)                    # from axis to the bend surface (outer side)
        L = s_hi - s_lo; mid = p0 + a * (s_lo + s_hi) / 2 + rad * (r)
        for side, d in (('outer', rad), ('inner', -rad)):
            dv = unit(d + 0.25 * np.cross(a, d)); pth = os.path.join(DST, f'{name}__bend{gi + 1}_{side}.png')
            sc.shot(dv, pth, focal=mid, scale=max(L * 0.36, 8), up=tuple(np.cross(dv, a)), label=f'{name} bend {gi + 1} {side} (whole bend line, r {r:.2f})'); pngs.append(pth)
        for en, s0 in (('endA', s_lo), ('endB', s_hi)):
            ce = p0 + a * s0 + rad * r
            for side, d in (('outer', rad), ('inner', -rad)):
                dv = unit(d + 0.35 * np.cross(a, d) + 0.2 * a); pth = os.path.join(DST, f'{name}__bend{gi + 1}_{en}_{side}.png')
                sc.shot(dv, pth, focal=ce, scale=max(3.2 * t, 10), up=tuple(a if abs(a @ dv) < 0.9 else np.cross(dv, a)), label=f'{name} bend {gi + 1} {en} {side} close-up'); pngs.append(pth)
    for si, sb in enumerate(rep['sharp_bends'][:8]):
        a = np.array(sb['dir']); c = np.array(sb['center']); L = sb['edge_len']
        for side, sgn in (('a', 1), ('b', -1)):
            dv = unit(sgn * perp(a) + 0.3 * a); pth = os.path.join(DST, f'{name}__sharpbend{si + 1}_{side}.png')
            sc.shot(dv, pth, focal=c, scale=max(L * 0.36, 8), label=f'{name} sharp bend {si + 1} ({sb["angle"]} deg)'); pngs.append(pth)
        for en, e in (('endA', sb['ends'][0]), ('endB', sb['ends'][1])):
            dv = unit(perp(a) + 0.4 * a + 0.3 * np.cross(a, perp(a))); pth = os.path.join(DST, f'{name}__sharpbend{si + 1}_{en}.png')
            sc.shot(dv, pth, focal=e, scale=max(3.2 * t, 10), label=f'{name} sharp bend {si + 1} {en}'); pngs.append(pth)
    # slivers: red face, close-up (max 6)
    for k, s in enumerate(rep['thin_faces'][:6]):
        f = faces[s['face']]; sc2 = Scene((1600, 1200)); sc2.add(pd, GREY, edges=ed); sc2.add(poly_from_shape(f, 0.005, 0.05), RED, feature=False)
        for vi, d in enumerate((unit(n + 0.5 * u + 0.4 * v), unit(-n + 0.5 * u - 0.4 * v))):
            pth = os.path.join(DST, f'{name}__thinface{k + 1}_{vi}.png'); sc2.shot(d, pth, focal=s['at'], scale=max(3 * t, 8), label=f'{name} thin face {k + 1}: area {s["area"]} width {s["width"]}'); pngs.append(pth)
    rep['seconds'] = round(time.time() - t0, 1); rows.append(rep)
    print('PART', name, 'faces', rep['n_faces'], 'solids', rep['n_solids'], 'valid', rep['valid'], 'bends', rep['n_bends'], 'sharp', len(rep['sharp_bends']),
          'thin', len(rep['thin_faces']), 'short_edges', rep['n_short_edges'], 'bend_holes', sum(b['inner_wires'] for b in rep['bend_faces']),
          'bend_end_flags', len(rep['bend_end_flags']), rep['seconds'], 's', flush=True)

rows, pngs = [], []
for f in sorted(os.listdir(SRC)):
    if not f.lower().endswith('.step') or (ONLY and ONLY not in f): continue
    try: run_part(os.path.join(SRC, f), rows, pngs)
    except Exception:
        traceback.print_exc(); print('PART FAILED', f, flush=True)
json.dump(rows, open(os.path.join(DST, 'parts_report.json'), 'w'), indent=1, default=float)
os.makedirs(os.path.join(DST, 'sheets'), exist_ok=True)
byname = {}
for p in pngs: byname.setdefault(os.path.basename(p).split('__')[0], []).append(p)
for nm, ps in byname.items(): sheets(ps, os.path.join(DST, 'sheets', nm), cols=3, rows=2)
print('DONE parts', len(rows), 'pngs', len(pngs), flush=True)
