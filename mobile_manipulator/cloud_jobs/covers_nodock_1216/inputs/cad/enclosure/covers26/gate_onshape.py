"""covers26 Onshape gate, prepared 2026-12-12 (NOT RUN against Onshape yet). Read-only on Onshape in every mode except 'stops --ui --write-pose'.

Reuses: encl/mpgate.py (massproperties volume + part bbox), arm/agate3.py tbox() / ecore.tight_bbox (FeatureScript evBox3d tight, LESSONS O54; on a
/featurescript 429 the run continues with the REST box marked LOOSE, O60), encl/mate_loops.py-style asm audit (onshape_param/mate_loops.py),
encl/liftpos.py + carriage_home.py (carriage moves in Main with the O18 occurrence diff) and encl/interf_car.py (UI interference panel, read-only).

  CQ_PY=... handoff/local_run.sh cad/enclosure/covers26 '$CQ_PY gate_onshape.py ref'      reference per part from the STEP in out/ (O32: the shipped
        file, not build.json; O57: B-rep validity + mesh volume) -> out/onshape/ref_covers26.json (carriage parts shifted +784.45 to the studio frame)
  cd onshape_param && OSH_PROFILE=main <py> ../../enclosure/covers26/gate_onshape.py parts --batch 1    volume 0.1 %, tight bbox 0.01 mm, one solid per name
  ... gate_onshape.py poses --batch 1      asm definition: every covers26 instance at identity (in place), counts, unmated / non-OK mates, mate loops
  ... gate_onshape.py stops --batch 1      interference at the carriage LOW / MID / HIGH stops, offline on Onshape tessellations (no Main move)
  ... gate_onshape.py stops --batch 1 --ui --write-pose   same, in Onshape: liftpos to each stop + interf_car panel + home again (writes Main
        occurrence transforms only; needs the writer slot)
Every Onshape call: >= 3 s apart, single try, first 429 ends the run (O17 / O36). Results: out/onshape/gate_b<batch>.json."""
import sys, os, json, time, math, argparse, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import port_covers26 as PC
OP = PC.OP; OUTD = PC.OUTD
TOL_V, TOL_B = 0.1, 0.01                     # % and mm (main's gate for this port)
# Native-only differences the sharp CadQuery model does not carry (sheet metal bends, countersinks, reliefs). Filled from the EMU-SM model /
# flat pattern at batch 3; until then the sheet parts are gated on the non-bend faces only (bbox axes listed) and volume within 0.5 %.
DESIGN = {'front_panel': dict(vol_pct=0.5, bbox_axes=('x1', 'y0', 'y1', 'z0', 'z1'), why='bend radius 6.35 at the 2 flanges, 2 countersinks, flange-end reliefs'),
          'foot_bracket': dict(vol_pct=0.5, bbox_axes=('x1', 'y0', 'y1', 'z1'), why='5 bends (arms, tabs, ears) with r 6.35, reliefs as cut')}
STOPS = {'LOW': -400.0 - 4.8, 'MID': 0.0, 'HIGH': 400.0 + 8.0}   # carriage dz from the Lift studio pose (BAR0 784.45): ctx.LO / HI incl. overtravel OT_LO 4.8 / OT_HI 8.0
_last = [0.0]


def osh_api():
    sys.path[:0] = [os.path.join(OP, 'encl'), OP, '/Users/yl526/Documents/ChatGPT/cad/products/onshape-workshop/tools']
    os.environ.setdefault('WS_ROUTE', 'session'); os.environ['OSH_SINGLE_TRY'] = '1'
    assert os.environ.get('OSH_PROFILE'), 'export OSH_PROFILE (O32)'
    import osh
    def api(m, p, q=None, body=None):
        assert m == 'GET' or p.endswith('/featurescript'), f'gate is read-only: {m} {p}'
        dt = time.time() - _last[0]
        if dt < 3.0: time.sleep(3.0 - dt)
        try: r = osh.api(m, p, q, body)
        except Exception as ex:
            if 'RateLimited' in type(ex).__name__ or '429' in str(ex): raise SystemExit(f'HTTP 429 on {m} {p}: STOP, note the time, tell main (O17 / O36)')
            raise
        finally: _last[0] = time.time()
        if r is None or r[0] is None: raise SystemExit(f'{m} {p}: no response')
        if r[0] == 429 and not p.endswith('/featurescript'): raise SystemExit(f'HTTP 429 on {m} {p}: STOP (O36)')
        return r
    return osh, api


def ids():
    d, e = PC.doc_ids(); return d['did'], d['wid'], e


def ref():
    """CadQuery: one reference per part from its STEP in out/"""
    import cadquery as cq
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib
    out = {}
    for n, p in PC.P.items():
        f = os.path.join(H, 'out', n + '.step')
        if not os.path.exists(f): print('no STEP', n); continue
        w = cq.importers.importStep(f); dz = PC.BAR0 if p['mod'] == 'carriage' else 0.0
        if dz: w = w.translate((0, 0, dz))
        s = w.val(); b = Bnd_Box(); BRepBndLib.AddOptimal_s(s.wrapped, b, False, False); x0, y0, z0, x1, y1, z1 = b.Get()
        v, t = s.tessellate(0.02, 0.1); P = [(q.x, q.y, q.z) for q in v]
        mv = sum((P[a][0] * (P[b_][1] * P[c][2] - P[c][1] * P[b_][2]) - P[a][1] * (P[b_][0] * P[c][2] - P[c][0] * P[b_][2]) + P[a][2] * (P[b_][0] * P[c][1] - P[c][0] * P[b_][1])) for a, b_, c in t) / 6
        vb = s.Volume(); use = vb if abs(mv / vb - 1) < 0.001 else mv            # O57: mesh volume when the B-rep and mesh disagree
        out[n] = dict(vol=round(use, 3), vol_brep=round(vb, 3), vol_mesh=round(mv, 3), valid=s.isValid(), solids=len(w.solids().vals()),
                      bbox=[round(c, 4) for c in (x0, y0, z0, x1, y1, z1)], dz=dz, step_mtime=os.path.getmtime(f))
        print(n, out[n], flush=True)
    src = json.load(open(os.path.join(H, 'out', 'build_src.json')))['src']
    json.dump(dict(sources=src, parts=out), open(os.path.join(OUTD, 'ref_covers26.json'), 'w'), indent=1)


def tight(osh, api, ps, pid):
    scr = ('function(context is Context, queries) { var b = evBox3d(context, {"topology": qTransient("%s"), "tight": true}); '
           'return [b.minCorner[0]/millimeter, b.minCorner[1]/millimeter, b.minCorner[2]/millimeter, b.maxCorner[0]/millimeter, b.maxCorner[1]/millimeter, b.maxCorner[2]/millimeter]; }') % pid
    c, b = api('POST', ps + '/featurescript', body={'script': scr, 'queries': {}})
    if c != 200: return None
    r = b['result']; r = r.get('message', r); return [(v.get('message', v))['value'] for v in r['value']]


def parts(batch):
    osh, api = osh_api(); did, wid, _ = ids(); import urllib.parse as U
    R = json.load(open(os.path.join(OUTD, 'ref_covers26.json')))
    names = [n for n, p in PC.P.items() if p['batch'] == batch]
    els = api('GET', f'/api/v6/documents/d/{did}/w/{wid}/elements')[1]; eid = {e['name']: e['id'] for e in els}
    res = {}; fs_ok = True
    for st in sorted({PC.STUDIO[PC.P[n]['studio']] for n in names}):
        ps = f'/api/v6/partstudios/d/{did}/w/{wid}/e/{eid[st]}'
        plist = api('GET', ps + '/parts')[1]; byname = collections.defaultdict(list)
        for q in plist: byname[q['name']].append(q['partId'])
        for n in [n for n in names if PC.STUDIO[PC.P[n]['studio']] == st]:
            lab = PC.P[n]['label']; pids = byname.get(lab, [])
            if len(pids) != 1: res[n] = dict(PASS=False, why=f'{len(pids)} parts named "{lab}" (one solid per name, O59 / O71)'); print('FAIL', n, res[n]['why']); continue
            pid = pids[0]; r = R['parts'][n]
            mp = api('GET', ps + '/massproperties', {'partId': pid})[1]; v = list(mp['bodies'].values())[0]['volume'][0] * 1e9
            bb = tight(osh, api, ps, pid) if fs_ok else None; loose = bb is None
            if loose:
                fs_ok = False; b = api('GET', f'/api/v6/parts/d/{did}/w/{wid}/e/{eid[st]}/partid/{U.quote(pid, safe="")}/boundingboxes', {'precise': 'true'})[1]
                bb = [b[k] * 1000 for k in ('lowX', 'lowY', 'lowZ', 'highX', 'highY', 'highZ')]
            dv = (v / r['vol'] - 1) * 100; axes = ('x0', 'y0', 'z0', 'x1', 'y1', 'z1')
            dsg = DESIGN.get(n); use = [i for i, a in enumerate(axes) if not dsg or a in dsg['bbox_axes']]
            db = max(abs(bb[i] - r['bbox'][i]) for i in use)
            ok = abs(dv) <= (dsg['vol_pct'] if dsg else TOL_V) and (db <= TOL_B or (loose and db <= 0.7))
            res[n] = dict(part=lab, pid=pid, vol=round(v, 2), ref=r['vol'], dvol_pct=round(dv, 4), dbbox=round(db, 4), bbox_loose_REST=loose, design=dsg, PASS=ok)
            print(('PASS ' if ok else 'FAIL ') + f'{n:14s} vol {v:12.2f} vs {r["vol"]:12.2f} ({dv:+.4f} %)  bbox {db:.4f}' + (' LOOSE (REST box, re-run tight)' if loose else ''), flush=True)
    return res


def poses(batch):
    """asm definition: covers26 instances at identity (in-place parts), exactly one instance each, no unmated instance, non-OK mate features"""
    import numpy as np
    osh, api = osh_api(); did, wid, _ = ids()
    els = api('GET', f'/api/v6/documents/d/{did}/w/{wid}/elements')[1]; eid = {e['name']: e['id'] for e in els}
    asm = PC.BATCH[batch]['asm']; a = f'/api/v6/assemblies/d/{did}/w/{wid}/e/{eid[asm]}'
    d = api('GET', a, {'includeMateFeatures': 'true'})[1]; feats = api('GET', a + '/features')[1]
    inst = {i['id']: i for i in d['rootAssembly']['instances']}; occ = {tuple(o['path']): np.array(o['transform']).reshape(4, 4) for o in d['rootAssembly']['occurrences']}
    want = {PC.P[n]['label']: n for n, p in PC.P.items() if p['batch'] == batch}; seen = collections.defaultdict(list); bad = []
    man = json.load(open(os.path.join(OUTD, f'nasm_spec_b{batch}.json')))['instances']      # 12-13 Astra B7: per-part translations (curtain x2, mic_disc x4); port_covers26.py spec
    for iid, i in inst.items():
        base = i['name'].rsplit(' <', 1)[0]
        if base in want: seen[base].append(occ[(iid,)])
    for lab, n in want.items():
        exp = man.get(n, [[0.0, 0.0, 0.0]]); got = seen[lab]
        if len(got) != len(exp): bad.append(f'{lab}: {len(got)} instances (want {len(exp)})'); continue
        for t in exp:
            E = np.eye(4); E[:3, 3] = np.array(t) / 1000.0           # Onshape transforms are in metres
            if not any(np.allclose(M, E, atol=1e-7) for M in got): bad.append(f'{lab}: no instance at translation {t} mm')
    mated = set()
    for f in d['rootAssembly'].get('features', []):
        for q in f.get('featureData', {}).get('matedEntities', []): mated.add(q['matedOccurrence'][0])
    un = [inst[i]['name'] for i in inst if i not in mated and not inst[i].get('suppressed')]
    st = {k: v.get('featureStatus') for k, v in (feats.get('featureStates') or {}).items()}; nok = [k for k, v in st.items() if v not in ('OK', None)]
    print('instances', len(inst), 'covers26', sum(seen.values()), 'unmated', len(un), 'non-OK features', len(nok), 'pose faults', len(bad))
    print('next: <py> mate_loops.py', eid[asm], '(must report 0 loops); rep_count_check.py for every Replicate (expected counts: out/onshape/nasm_spec_b%s.json)' % batch)
    return dict(asm=asm, instances=len(inst), unmated=un[:50], non_ok=nok, faults=bad, PASS=not bad and not nok and len(un) <= 1)   # 1 = the ground


def inside(P, T, Q, chunk=4000):
    """ray parity (skewed +x ray) of points Q in the closed mesh (P, T); numpy only"""
    import numpy as np
    D = np.array([1.0, 0.000317, 0.000271]); D /= np.linalg.norm(D)
    A, B, C = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; out = np.zeros(len(Q), bool)
    lo, hi = P.min(0), P.max(0); m = ((Q >= lo) & (Q <= hi)).all(1); idx = np.where(m)[0]
    e1, e2 = B - A, C - A
    for s in range(0, len(idx), chunk):
        q = Q[idx[s:s + chunk]]; cnt = np.zeros(len(q), int)
        for t0 in range(0, len(A), 20000):
            a, u, v = A[t0:t0 + 20000], e1[t0:t0 + 20000], e2[t0:t0 + 20000]
            # Moller-Trumbore along a slightly skewed +x ray (a ray through a shared edge / vertex would count twice)
            pv = np.cross(np.broadcast_to(D, v.shape), v); det = (u * pv).sum(1); ok = np.abs(det) > 1e-12
            a, u, v, pv, det = a[ok], u[ok], v[ok], pv[ok], det[ok]
            tv = q[:, None, :] - a[None]; uu = (tv * pv[None]).sum(2) / det
            qv = np.cross(tv, u[None]); vv = (qv * D).sum(2) / det; tt = (qv * v[None]).sum(2) / det
            cnt += ((uu >= 0) & (vv >= 0) & (uu + vv <= 1) & (tt > 0)).sum(1)
        out[idx[s:s + chunk]] = cnt % 2 == 1
    return out


def stops(batch, ui=False, write_pose=False):
    """LOW / MID / HIGH: covers26 parts as Onshape tessellates them (carriage group moved with the bar) vs the lift (moving parts shifted), base,
    wheels, electronics (ctx.py, same meshes as light.py / fitting.py) and vs each other. A hit = context point strictly inside a cover mesh.
    PASS = no pair beyond the ones light.py already reports for the same bar in out/check_*.json (the Onshape port must add nothing)."""
    import numpy as np, ctx
    if ui:
        assert write_pose, '--ui moves the carriage in Main: needs --write-pose and the writer slot'
        print('UI mode: for z in', STOPS, ': encl/liftpos.py set <home -193.2 + dz>, then ROOT=<asm> ASM_EID=<asm id> encl/interf_car.py, then encl/carriage_home.py '
              '(it restores home and diffs every occurrence, O18). Not scripted further here on purpose: one move, one read, one restore per stop.')
        return dict(PASS=None, mode='ui-manual')
    osh, api = osh_api(); did, wid, _ = ids()
    els = api('GET', f'/api/v6/documents/d/{did}/w/{wid}/elements')[1]; eid = {e['name']: e['id'] for e in els}
    order = list(PC.BATCH); names = [n for n, p in PC.P.items() if order.index(p['batch']) <= order.index(batch)]      # this batch + every landed one
    M = {}
    for n in names:
        st = eid.get(PC.STUDIO[PC.P[n]['studio']]); f = os.path.join(OUTD, 'tess', n + '.npz'); os.makedirs(os.path.dirname(f), exist_ok=True)
        if not os.path.exists(f):
            ps = f'/api/v6/partstudios/d/{did}/w/{wid}/e/{st}'; pl = api('GET', ps + '/parts')[1]; pid = [q['partId'] for q in pl if q['name'] == PC.P[n]['label']]
            if len(pid) != 1: print('skip', n, 'not landed'); continue
            tf = api('GET', ps + '/tessellatedfaces', {'partId': pid[0], 'chordTolerance': 0.0002, 'angleTolerance': 0.1})[1]; V = []
            for body in tf:
                for face in body['faces']:
                    for fc in face['facets']: V.append([[c * 1000 for c in vtx] for vtx in fc['vertices']])
            V = np.array(V, float); np.savez_compressed(f, P=V.reshape(-1, 3), T=np.arange(len(V) * 3).reshape(-1, 3))
        z = np.load(f); M[n] = (z['P'], z['T'], PC.P[n]['mod'] == 'carriage')
    L = ctx.lift(); res = {}
    for sname, dz in STOPS.items():
        hits = collections.Counter()
        for n, (Pp, T, car) in M.items():
            Pc = Pp + ([0, 0, dz] if car else 0)
            lo, hi = Pc.min(0) - 1, Pc.max(0) + 1
            for lname, mov, LP, LT in L:
                Q = ctx.sample(LP + ([0, 0, dz] if mov else 0), LT, 2.0, (lo, hi))
                if len(Q):
                    k = int(inside(Pc, T, Q).sum())
                    if k: hits[(n, 'lift/' + lname)] += k
            for m, (P2, T2, car2) in M.items():
                if m <= n: continue
                Q = ctx.sample(P2 + ([0, 0, dz] if car2 else 0), T2, 2.0, (lo, hi))
                if len(Q):
                    k = int(inside(Pc, T, Q).sum())
                    if k: hits[(n, m)] += k
        res[sname] = {f'{a} x {b}': c for (a, b), c in hits.items()}
        print(sname, 'dz', dz, 'pairs', len(hits), dict(list(res[sname].items())[:10]), flush=True)
    print('compare with the local light.py / fitting.py lists for the same bars before calling a pair new (base / electronics context: add ctx.basis / ctx.electronics as light.py does)')
    return dict(stops=res, PASS=all(not v for v in res.values()))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['ref', 'parts', 'poses', 'stops', 'all'])
    ap.add_argument('--batch', default='1'); ap.add_argument('--ui', action='store_true'); ap.add_argument('--write-pose', action='store_true')
    a = ap.parse_args()
    if a.cmd == 'ref': ref(); sys.exit(0)
    out = {}
    if a.cmd in ('parts', 'all'): out['parts'] = parts(a.batch)
    if a.cmd in ('poses', 'all'): out['poses'] = poses(a.batch)
    if a.cmd in ('stops', 'all'): out['stops'] = stops(a.batch, a.ui, a.write_pose)
    f = os.path.join(OUTD, f'gate_b{a.batch}.json'); old = json.load(open(f)) if os.path.exists(f) else {}; old.update(out); json.dump(old, open(f, 'w'), indent=1, default=str)
    ok = all((v.get('PASS') if isinstance(v, dict) and 'PASS' in v else all(x.get('PASS') for x in v.values())) for v in out.values())
    print('GATE batch', a.batch, 'PASS' if ok else 'NOT PASS', '->', f)
