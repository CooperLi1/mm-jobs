"""Disk build cache: checkpoints after every step of a build, keyed by the digest of the recipe prefix that produced them.

    ~/.cache/cqw/build/<digest>.brep + .json   all intermediate bodies/tools/caps of one build (one BREP compound)
    ~/.cache/cqw/build/pre-<prefix digest>.json -> {'file': <digest>, 'step': k}

Build.run() asks restore() for the longest cached prefix of its step list, loads that state (sketches and planes are
recomputed, they cost microseconds) and builds only the remaining steps. A rebuild after editing step 18 of 20 costs
steps 18-20; a second `cqw` command on an unchanged part costs one BREP read (~5-20 ms).
Set CQW_NO_CACHE=1 to disable, CQW_CACHE=<dir> to relocate. `cqw cache --clear` empties it.
"""
import hashlib, json, os, time
import cadquery as cq

def cache_dir():
    d = os.environ.get('CQW_CACHE') or os.path.join(os.path.expanduser('~/.cache/cqw'), 'build')
    os.makedirs(d, mode=0o700, exist_ok=True); return d

def enabled(): return not os.environ.get('CQW_NO_CACHE')

def digest(B, upto):
    from .build import BUILD_VERSION
    s = f'{BUILD_VERSION}|{cq.__version__}|{B.tol}|{B.R.digest(B.overrides, upto)}'
    return hashlib.sha1(s.encode()).hexdigest()[:24]

def _write_json(path, obj):
    tmp = f'{path}.{os.getpid()}.tmp'
    with open(tmp, 'w') as f: json.dump(obj, f)
    os.replace(tmp, path)

def store(B, nsteps):
    """Write every intermediate shape of this build + an index, and one prefix pointer per step."""
    from OCP.BRepTools import BRepTools
    try:
        d = cache_dir(); fd = digest(B, nsteps)
        shapes, idx = [], {}
        def ref(s):
            k = id(s)
            if k not in idx: idx[k] = len(shapes); shapes.append(s)
            return idx[k]
        steps = B.R.steps[:nsteps]
        snaps = [{'bodies': {n: ref(s) for n, s in bodies.items()}, 'owner': owner} for bodies, owner in getattr(B, '_snaps', [])]
        tools = {n: ref(s) for n, s in B.tools.items()}
        caps = {n: {w: [ref(f) for f in fs] for w, fs in c.items()} for n, c in B.caps.items()}
        comp = cq.Compound.makeCompound(shapes)
        path = os.path.join(d, fd + '.brep'); tmp = f'{path}.{os.getpid()}.tmp'
        BRepTools.Write_s(comp.wrapped, tmp); os.replace(tmp, path)
        _write_json(os.path.join(d, fd + '.json'), {'n': nsteps, 'snaps': snaps, 'tools': tools, 'caps': caps,
                    'tool_step': {n: next(s.idx for s in steps if s.name == n) for n in tools},
                    'log': B.log[:nsteps], 'counts': {k: v for k, v in B.counts.items()}, 'time': time.time()})
        for k in range(1, nsteps + 1):
            _write_json(os.path.join(d, f'pre-{digest(B, k)}.json'), {'file': fd, 'step': k})
        _evict(d)
    except Exception as ex:                                                 # the cache is an optimisation only
        import sys; print(f'[cqw cache] store failed: {ex}', file=sys.stderr)

def restore(B, nsteps):
    """Load the state after the longest cached prefix (<= nsteps steps) into B. Returns the number of restored steps."""
    from OCP.BRepTools import BRepTools
    from OCP.BRep import BRep_Builder
    from OCP.TopoDS import TopoDS_Shape
    d = cache_dir()
    for k in range(nsteps, 0, -1):
        p = os.path.join(d, f'pre-{digest(B, k)}.json')
        if not os.path.exists(p): continue
        try:
            ptr = json.load(open(p)); fd, step = ptr['file'], ptr['step']
            ix = json.load(open(os.path.join(d, fd + '.json')))
            sh = TopoDS_Shape(); BRepTools.Read_s(sh, os.path.join(d, fd + '.brep'), BRep_Builder())
            shapes = list(cq.Shape.cast(sh))
            snap = ix['snaps'][step - 1]
            B.bodies = {n: shapes[i] for n, i in snap['bodies'].items()}; B.owner = dict(snap['owner'])
            B.tools = {n: shapes[i] for n, i in ix['tools'].items() if ix['tool_step'][n] < step}
            B.caps = {n: {w: [shapes[i] for i in fs] for w, fs in c.items()} for n, c in ix['caps'].items() if ix['tool_step'].get(n, 1e9) < step}
            B._keep += shapes
            for st in B.R.steps[:step]:
                if st.kind == 'sketch': B.sk[st.name] = B._sketch(st)
            names = {s.name for s in B.R.steps[:step]}
            B.log = [tuple(r) for r in ix['log'][:step]]; B.counts = {n: c for n, c in ix['counts'].items() if n in names}
            B._snaps = []
            for s in ix['snaps'][:step]:
                B._snaps.append(({n: shapes[i] for n, i in s['bodies'].items()}, dict(s['owner'])))
            os.utime(os.path.join(d, fd + '.brep'), None)
            return step
        except Exception as ex:
            import sys; print(f'[cqw cache] restore failed ({ex}); rebuilding', file=sys.stderr)
            return 0
    return 0

def _evict(d, keep=300):
    fs = sorted((os.path.getmtime(os.path.join(d, f)), f) for f in os.listdir(d) if f.endswith('.brep'))
    for _, f in fs[:-keep] if len(fs) > keep else []:
        base = f[:-5]
        for ext in ('.brep', '.json'):
            try: os.remove(os.path.join(d, base + ext))
            except OSError: pass
    live = {f[:-5] for f in os.listdir(d) if f.endswith('.brep')}
    for f in os.listdir(d):
        if f.startswith('pre-'):
            try:
                if json.load(open(os.path.join(d, f))).get('file') not in live: os.remove(os.path.join(d, f))
            except Exception: pass

def clear():
    d = cache_dir(); n = 0
    for f in os.listdir(d):
        try: os.remove(os.path.join(d, f)); n += 1
        except OSError: pass
    return n
