"""cqw command line. A part file is a python module defining make() -> Recipe (or a module-level R).

  cqw check  part.py [-D var=expr ...] [--render] [--print]   static check + build + counts + mass/bbox (+ sheet PNG, + printability)
  cqw build  part.py [-o out/part] [--stl]      write STEP (and STL)
  cqw render part.py [-o out/part] [--section x,y,z:N ...] [--views iso,front,top,right]
  cqw print  part.py [--up +Z | --best] [--min-wall 1.2]
  cqw fillet part.py STEP [--per-edge] [--hi 20]
  cqw section part.py --at x,y,z --normal Z
  cqw compile part.py                           dry Onshape payloads: feature count, unverified query functions
  cqw push   part.py --url <Part Studio URL> --ws-dir <dir> [--sync] [--verify] [--state f.json]
  cqw run    script.py [args]                   run any script in the warm server (cadquery already imported)
  cqw cache  --clear | --stats                  build cache (CQW_NO_CACHE=1 disables it)
Global: --json for machine-readable output. Exit codes: 0 ok, 2 static error, 3 build error, 4 push had failed features, 5 verify failed.
"""
import argparse, importlib.util, json, os, runpy, sys, time

def load(path):
    path = os.path.abspath(path); d = os.path.dirname(path)
    if not os.path.exists(path): raise SystemExit(f'{path}: no such file')
    if d not in sys.path: sys.path.insert(0, d)
    spec = importlib.util.spec_from_file_location(os.path.splitext(os.path.basename(path))[0], path)
    m = importlib.util.module_from_spec(spec)
    try: spec.loader.exec_module(m)
    except Exception as ex:
        from .recipe import RecipeError
        if isinstance(ex, RecipeError): raise SystemExit(f'{os.path.basename(path)}: recipe error: {ex}')
        raise
    if hasattr(m, 'make'): return m.make()
    if hasattr(m, 'R'): return m.R
    raise SystemExit(f'{path}: define make() -> Recipe or a module-level R')

def _ov(a):
    out = {}
    for x in (a.D or []):
        if '=' not in x: raise SystemExit(f'-D {x!r}: use -D name="70 mm"')
        k, v = x.split('=', 1); out[k.strip()] = v.strip()
    return out
def _vec(s): return tuple(float(x) for x in s.split(','))

def out(obj, js):
    if js: print(json.dumps(obj, indent=1, default=str))
    elif isinstance(obj, dict):
        for k, v in obj.items(): print(f'{k:>18}: {v}')
    else: print(obj)

def _summary(R, b, s, msgs, t0, C):
    p = C.props(s)
    lines = [f'{R.name}: OK  {len(R.vars)} vars, {len(R.steps)} steps, {p["solids"]} solid(s), valid={p["valid"]}',
             f'  volume {p["volume"]:.1f} mm3  mass {p["mass_g"]:.2f} g (PETG)  bbox {p["bbox"]["size"]} min {p["bbox"]["min"]} max {p["bbox"]["max"]}',
             f'  build {b.timing():.0f} ms ({b.restored} steps from cache, {b.built} built)  total {(time.perf_counter() - t0) * 1000:.0f} ms']
    exp = {st.name: st.kw.get('expect') for st in R.steps if 'sel' in st.kw}
    if b.counts: lines.append('  rules: ' + ', '.join(f'{k}={v}' + ('' if exp.get(k) is None else f' (expect {exp[k]})') for k, v in b.counts.items()))
    slow = [r for r in sorted(b.log, key=lambda r: -r[2]) if r[2] >= 50][:4]
    if slow: lines.append('  slowest: ' + ', '.join(f'{r[0]} {r[2]:.0f} ms' for r in slow))
    for m in msgs: lines.append('  ' + m)
    return '\n'.join(lines), p

def main(argv=None):
    ap = argparse.ArgumentParser(prog='cqw', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd'); ap.add_argument('part', nargs='?'); ap.add_argument('rest', nargs='*')
    ap.add_argument('-D', action='append', help='override a variable: -D cupX="70 mm"')
    ap.add_argument('-o', '--out'); ap.add_argument('--stl', action='store_true'); ap.add_argument('--json', action='store_true')
    ap.add_argument('--section', action='append'); ap.add_argument('--views', default='iso,front,top,right')
    ap.add_argument('--render', action='store_true', help='check: also write the view sheet'); ap.add_argument('--print', action='store_true', help='check: also report printability')
    ap.add_argument('--up', default='+Z'); ap.add_argument('--best', action='store_true'); ap.add_argument('--min-wall', type=float, default=1.2)
    ap.add_argument('--per-edge', action='store_true'); ap.add_argument('--hi', type=float, default=20.0)
    ap.add_argument('--at', default='0,0,0'); ap.add_argument('--normal', default='Z')
    ap.add_argument('--url'); ap.add_argument('--ws-dir'); ap.add_argument('--state'); ap.add_argument('--sync', action='store_true')
    ap.add_argument('--verify', action='store_true'); ap.add_argument('--body'); ap.add_argument('--prune', action='store_true'); ap.add_argument('--trust-ledger', action='store_true'); ap.add_argument('--pace', type=float, default=0.0)
    ap.add_argument('--clear', action='store_true'); ap.add_argument('--stats', action='store_true')
    if argv and argv[0] == 'run':
        if len(argv) < 2: raise SystemExit('cqw run script.py [args]')
        sys.argv = argv[1:]; runpy.run_path(argv[1], run_name='__main__'); return 0
    a = ap.parse_args(argv); t0 = time.perf_counter(); js = a.json
    if a.cmd == 'cache':
        from . import cache as CC
        if a.clear: out({'cleared': CC.clear(), 'dir': CC.cache_dir()}, js); return 0
        d = CC.cache_dir(); fs = os.listdir(d)
        out({'dir': d, 'builds': sum(f.endswith('.brep') for f in fs), 'bytes': sum(os.path.getsize(os.path.join(d, f)) for f in fs), 'enabled': CC.enabled()}, js); return 0
    if not a.part: ap.error(f'{a.cmd} needs a part file')
    R = load(a.part); ov = _ov(a)
    from . import checks as C
    if a.cmd == 'compile':
        from .onshape import Push
        L = Push(R, overrides=ov).compile()
        out({'features': len(L), 'by_type': {t: sum(1 for _, f, _ in L if f['featureType'] == t) for t in sorted({f['featureType'] for _, f, _ in L})},
             'warnings': R.check(ov)}, js); return 0
    msgs = R.check(ov); errs = [m for m in msgs if m.startswith('ERROR')]
    if errs:
        out({'static_errors': errs}, js) if js else print(f'{R.name}: STATIC ERRORS (fix the recipe, nothing was built)\n  ' + '\n  '.join(errs)); return 2
    from .build import Build, BuildError
    try: b = Build(R, ov).run()
    except BuildError as ex:
        out({'build_error': str(ex), 'step': ex.step}, js) if js else print(f'{R.name}: BUILD FAILED at step {ex.step!r}\n  {ex}'); return 3
    s = b.body(a.body) if a.body else b.shape
    base = a.out or os.path.join('out', os.path.splitext(os.path.basename(a.part))[0])
    if a.cmd == 'check':
        text, p = _summary(R, b, s, msgs, t0, C)
        r = {'ok': True, 'build_ms': round(b.timing(), 1), 'cache': {'restored': b.restored, 'built': b.built}, 'counts': b.counts, 'warnings': msgs, **p,
             'steps': b.log, 'total_ms': round((time.perf_counter() - t0) * 1000, 1)}
        if a.render:
            from .render import views
            os.makedirs(os.path.dirname(os.path.abspath(base)), exist_ok=True)
            secs = [(_vec(x.split(':')[0]), x.split(':')[1]) for x in (a.section or [])]
            r['render'] = views(s, base, names=tuple(a.views.split(',')), sections=secs, title=R.name); text += f'\n  sheet: {r["render"]["sheet"]}'
        if a.print:
            r['print'] = C.best_orientation(s, min_wall=a.min_wall)[:3]
            text += '\n  print: ' + '; '.join(f'{o["up"]}: unsupported {o["unsupported_area"]} mm2, bed {o["bed_contact_area"]} mm2, min wall {o["min_wall"]}' for o in r['print'])
        out(r, js) if js else print(text)
    elif a.cmd == 'build':
        os.makedirs(os.path.dirname(os.path.abspath(base)), exist_ok=True)
        s.exportStep(base + '.step'); r = {'step': base + '.step'}
        if a.stl: s.exportStl(base + '.stl', 0.05, 0.2); r['stl'] = base + '.stl'
        out(r, js)
    elif a.cmd == 'render':
        from .render import views
        secs = [(_vec(x.split(':')[0]), x.split(':')[1]) for x in (a.section or [])]
        out(views(s, base, names=tuple(a.views.split(',')), sections=secs, title=R.name), js)
    elif a.cmd == 'print':
        out(C.best_orientation(s, min_wall=a.min_wall) if a.best else C.printability(s, a.up, min_wall=a.min_wall), js)
    elif a.cmd == 'fillet':
        if not a.rest: raise SystemExit('cqw fillet part.py "<blend step name>" [--per-edge]: blend steps are ' + str([st.name for st in R.steps if st.kind in ('fillet', 'chamfer')]))
        try: out(C.fillet_max(R, a.rest[0], hi=a.hi, per_edge=a.per_edge, overrides=ov), js)
        except BuildError as ex: out({'build_error': str(ex)}, js); return 3
    elif a.cmd == 'section':
        out(C.section(s, _vec(a.at), a.normal), js)
    elif a.cmd == 'push':
        if not a.url: raise SystemExit('cqw push needs --url <Part Studio URL> (and --ws-dir <daemon dir>)')
        sys.path.insert(0, os.environ.get('CQW_ONSHAPE_TOOLS', os.path.join(os.path.dirname(__file__), '..', '..', 'onshape-workshop', 'tools')))
        from ws import WS
        from .onshape import Push, VerifyError
        w = WS(d=a.ws_dir, target=a.url, lock_timeout=1800)
        P = Push(R, w, state=a.state or base + '.push.json', overrides=ov)
        r = {'sync': P.sync(prune=a.prune)} if a.sync else {'push': P.push(trust_ledger=a.trust_ledger, pace=a.pace)}
        bad = (r.get('sync') or r.get('push'))['bad']; code = 0
        if bad: code = 4
        if a.verify:
            try: r['verify'] = P.verify(b)
            except VerifyError as ex: r['verify'] = json.loads(str(ex)); code = 5
        out(r, js); return code
    else: ap.error(f'unknown command {a.cmd}')
    return 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
