"""Purchased parts: STEP download into a NEW directory per fetch (http/https only, size-capped, zip entries flattened,
header-sniffed, logged with sha256; nothing is ever executed), loading, hole/shaft discovery and datasheet assertions.
Honest limit: load_step parses the file with OCC in this process. STEP is data, not code, but a malformed file can
still crash or hang the OCC reader, so keep `cqw run` scripts that load unknown STEP files short and separate.

    d = fetch('https://vendor/x.step', root=SCRATCH)           # -> {'dir', 'files', 'sha256', ...}; zip: .step/.stp only
    s = load_step(d['files'][0])
    check_spec(s, {'bbox': (42.3, 42.3, 48), 'holes': [{'d': 3.0, 'count': 4, 'pitch': [31.0]}], 'shafts': [{'d': 5.0}]})
    Library(dir).add('nema17', path, url=..., license=..., spec=...)   /  Library(dir).get('nema17')  (re-verifies sha + spec)
"""
import hashlib, json, os, time, uuid, zipfile
import numpy as np
import cadquery as cq

MAX_BYTES = 200 * 2**20

def new_dir(root):
    d = os.path.join(root, f'dl-{time.strftime("%Y%m%d-%H%M%S")}-{uuid.uuid4().hex[:6]}'); os.makedirs(d); return d

def _sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()

def is_step(p):
    with open(p, 'rb') as f: h = f.read(80)
    if h.startswith(b'\xef\xbb\xbf'): h = h[3:]                                  # UTF-8 BOM
    return h.lstrip().startswith(b'ISO-10303-21')

def fetch(url, root, name=None, timeout=60):
    """Download url into a fresh directory under root. Only STEP text (or STEP entries of a zip, flattened) is kept."""
    import urllib.request, urllib.parse
    if urllib.parse.urlparse(url).scheme not in ('http', 'https'): raise ValueError(f'only http(s) URLs are fetched, not {url!r}')
    d = new_dir(root); raw = os.path.join(d, 'download.bin')
    req = urllib.request.Request(url, headers={'User-Agent': 'cqw-vendor-loader'})
    with urllib.request.urlopen(req, timeout=timeout) as r, open(raw, 'wb') as f:
        n = 0
        for b in iter(lambda: r.read(1 << 16), b''):
            n += len(b)
            if n > MAX_BYTES: raise ValueError('download larger than MAX_BYTES')
            f.write(b)
    files = []
    if zipfile.is_zipfile(raw):
        with zipfile.ZipFile(raw) as z:
            total = 0; seen = set()
            for i in z.infolist():
                base = os.path.basename(i.filename)
                if not base.lower().endswith(('.step', '.stp')) or i.file_size > MAX_BYTES: continue
                if base in seen: base = f'{len(seen)}-{base}'                 # same basename in two folders: keep both
                seen.add(base); out = os.path.join(d, base)                 # flattened: no path traversal
                with z.open(i) as src, open(out, 'wb') as dst:
                    for chunk in iter(lambda: src.read(1 << 20), b''):      # the header's file_size can lie: count what we write
                        total += len(chunk)
                        if total > MAX_BYTES: raise ValueError('zip contents larger than MAX_BYTES')
                        dst.write(chunk)
                files.append(out)
    elif is_step(raw):
        out = os.path.join(d, name or os.path.basename(url.split('?')[0]) or 'part.step')
        if not out.lower().endswith(('.step', '.stp')): out += '.step'
        os.rename(raw, out); files.append(out)
    files = [f for f in files if is_step(f)]
    man = {'url': url, 'time': time.strftime('%Y-%m-%d %H:%M:%S'), 'files': [{'file': os.path.basename(f), 'sha256': _sha(f), 'bytes': os.path.getsize(f)} for f in files]}
    json.dump(man, open(os.path.join(d, 'manifest.json'), 'w'), indent=1)
    if not files: raise ValueError(f'no STEP data in download (kept in {d} for inspection)')
    return {'dir': d, 'files': files, **man}

def load_step(path):
    if not is_step(path): raise ValueError(f'{path} is not an ISO-10303-21 STEP file')
    vs = cq.importers.importStep(path).vals()
    return vs[0] if len(vs) == 1 else cq.Compound.makeCompound(vs)

def cylinders(s, inner=True, dmin=0.5, dmax=1e9):
    """Cylindrical faces grouped by (axis line, diameter): inner=True -> holes/bores, False -> shafts/bosses.
    Returns [{'d', 'axis', 'center' (mid of the face span on the axis), 'length'}]."""
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    out = []
    for f in s.Faces():
        if f.geomType() != 'CYLINDER': continue
        cy = BRepAdaptor_Surface(f.wrapped).Cylinder(); r = cy.Radius(); ax = cy.Axis()
        o = np.array([ax.Location().X(), ax.Location().Y(), ax.Location().Z()]); a = np.array([ax.Direction().X(), ax.Direction().Y(), ax.Direction().Z()])
        if not dmin <= 2 * r <= dmax: continue
        c = np.array(f.Center().toTuple()); p = o + ((c - o) @ a) * a
        # inner (hole): the outward normal points toward the axis
        pt = f.positionAt(0.5, 0.5); n = np.array(f.normalAt(pt).toTuple()); q = np.array(pt.toTuple())
        foot = o + ((q - o) @ a) * a
        if ((foot - q) @ n > 0) != inner: continue
        ts = [(np.array(v.toTuple()) - o) @ a for v in f.Vertices()] or [0.0]
        a = a if a[np.argmax(np.abs(a))] > 0 else -a
        out.append({'d': round(2 * r, 4), 'axis': tuple(np.round(a, 4)), 'center': tuple(np.round(p, 3)), 'length': round(max(ts) - min(ts), 3)})
    merged = []                                         # merge split faces of the same cylinder
    for h in out:
        m = next((x for x in merged if abs(x['d'] - h['d']) < 1e-3 and np.allclose(x['axis'], h['axis'], atol=1e-3)
                  and np.linalg.norm(np.cross(np.subtract(h['center'], x['center']), x['axis'])) < 1e-3), None)
        if m is None: merged.append(dict(h))
    return merged

def check_spec(s, spec, strict=True):
    """spec: bbox (x,y,z) [sorted=True compares sorted extents], tol (default 0.3 mm),
    holes: [{'d', 'count', 'tol', 'pitch': [centre distances that must occur]}], shafts: [{'d', 'count'?}]."""
    tol = spec.get('tol', 0.3); res = []
    if 'bbox' in spec:
        bb = s.BoundingBox(); got = (bb.xlen, bb.ylen, bb.zlen); want = spec['bbox']
        if spec.get('sorted', True): got, want = sorted(got), sorted(want)
        ok = all(abs(g - w) <= tol for g, w in zip(got, want))
        res.append((ok, f'bbox {tuple(round(g, 2) for g in got)} vs {tuple(want)} (+/-{tol})'))
    for kind, inner in (('holes', True), ('shafts', False)):
        if kind not in spec: continue
        cyl = cylinders(s, inner)
        for h in spec[kind]:
            ht = h.get('tol', 0.15); m = [c for c in cyl if abs(c['d'] - h['d']) <= ht]
            if 'count' in h: res.append((len(m) >= h['count'], f'{kind} d{h["d"]}: found {len(m)} (need {h["count"]}) {sorted(set(c["d"] for c in m))}'))
            else: res.append((len(m) > 0, f'{kind} d{h["d"]}: found {len(m)}'))
            for p in h.get('pitch', []):
                C = np.array([c['center'] for c in m]); ax = np.array(m[0]['axis']) if m else np.zeros(3)
                ds = [np.linalg.norm(np.cross(C[i] - C[j], ax)) for i in range(len(C)) for j in range(i + 1, len(C))]
                res.append((any(abs(d - p) <= tol for d in ds), f'{kind} d{h["d"]} pitch {p}: distances {sorted(round(float(d), 2) for d in ds)[:8]}'))
    bad = [m for ok, m in res if not ok]
    if strict and bad: raise AssertionError('datasheet mismatch: ' + '; '.join(bad))
    return res

class Library:
    """Registry of verified purchased parts: <root>/lib.json -> {name: {file, sha256, url, license, spec, notes}}."""
    def __init__(self, root):
        self.root = root; os.makedirs(root, exist_ok=True); self.p = os.path.join(root, 'lib.json')
        self.db = json.load(open(self.p)) if os.path.exists(self.p) else {}
    def add(self, name, path, url='', license='', spec=None, notes=''):
        s = load_step(path); res = check_spec(s, spec or {}, strict=True)
        self.db[name] = {'file': os.path.abspath(path), 'sha256': _sha(path), 'url': url, 'license': license, 'spec': spec or {},
                         'notes': notes, 'verified': [m for _, m in res], 'time': time.strftime('%Y-%m-%d')}
        json.dump(self.db, open(self.p, 'w'), indent=1); return s
    def get(self, name):
        e = self.db[name]
        if _sha(e['file']) != e['sha256']: raise AssertionError(f'{name}: file changed since it was verified')
        s = load_step(e['file']); check_spec(s, e['spec'], strict=True); return s
