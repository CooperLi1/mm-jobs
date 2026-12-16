"""Through-thickness Pm+Pb for fea_v2b. The printed TT3 is the masked ratio.

TTS lists nominal thicknesses in mm (fallback TTT, then 6.35). TT3_N is
the resolved target per ranking. TT3_SECT names a JSON list of search balls.
Coordinates are element centroids, peaks are vertex maxima, stresses are MPa.
"""
from contextvars import ContextVar
from functools import wraps
import json
import os
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import cKDTree

SY = 193.0
TOL = 0.4
STEP = 0.25
SEPARATION = 2.5
_reports = ContextVar('tt3_reports', default=None)


def settings():
    ts = os.environ.get('TTS') or os.environ.get('TTT') or '6.35'
    thicknesses = sorted(set(map(float, ts.split(','))))
    n = int(os.environ.get('TT3_N', '30'))
    if n < 1 or any(not np.isfinite(t) or t <= 0 for t in thicknesses):
        raise ValueError('TT3_N and thicknesses must be positive and finite')
    path = os.environ.get('TT3_SECT')
    sections = json.loads(Path(path).read_text()) if path else []
    names = set()
    for section in sections:
        name, p, r = section['name'], np.asarray(section['p'], float), section['r']
        if (not isinstance(name, str) or not name or name in names or p.shape != (3,)
                or not np.isfinite(p).all() or not np.isfinite(r) or r < 0):
            raise ValueError(f'invalid or duplicate TT3 section: {section}')
        names.add(name)
    return thicknesses, n, sections


def vm6(s):
    x, y, z, xy, yz, xz = s
    return float(np.sqrt(0.5 * ((x-y)**2 + (y-z)**2 + (z-x)**2)
                         + 3 * (xy**2 + yz**2 + xz**2)))


def linearise(s, values):
    span = s[-1] - s[0]
    sm = np.trapezoid(values, s, axis=0) / span
    xi = s - (s[0] + s[-1]) / 2
    sb = np.trapezoid(values * xi[:, None], s, axis=0) * 6 / span**2
    return max(vm6(sm + sb), vm6(sm - sb))


def locate(model, points):
    """Batched read2 point lookup. A -1 element means outside the mesh."""
    if not hasattr(model, 'gL'):
        # fea_core precomputes these inverse Jacobians. A standalone mesh
        # with just points and connectivity can use the same lookup.
        v = model.p[:, model.t]
        inv = np.linalg.inv((v[:, 1:] - v[:, :1]).transpose(2, 0, 1))
        model.gL = np.concatenate([-inv.sum(axis=1, keepdims=True), inv], axis=1)
    _, candidates = model._et.query(points, k=min(40, len(model.vm)))
    candidates = candidates.reshape(len(points), -1)
    # Barycentrics are affine and all equal 1/4 at the centroid.
    delta = points[:, None, :] - model.cent.T[candidates]
    weights = 0.25 + np.einsum('nkij,nkj->nki', model.gL[candidates], delta)
    inside = weights.min(axis=2) > -1e-6
    row = np.arange(len(points))
    first = inside.argmax(axis=1)
    elements = np.where(inside[row, first], candidates[row, first], -1)
    return elements, weights[row, first]


def ps(model, elements, weights):
    """Interpolate the six tensor components, evaluating each tet only once."""
    unique, idx = np.unique(elements, return_inverse=True)
    vertices = model.vertex_stress(unique)
    return np.einsum('ni,inj->nj', weights, vertices[:, idx, :])


def lines(model, c):
    near = model._et.query(c, k=min(40, len(model.vm)))[1]
    cloud = model.cent.T[np.atleast_1d(near)]
    centered = cloud - cloud.mean(axis=0)
    normal = np.linalg.eigh(centered.T @ centered)[1][:, 0]
    axes = np.vstack([np.eye(3), normal])
    angles = np.arange(8) * np.pi / 4
    for label, axis in zip(('x', 'y', 'z', 'pca'), axes):
        u = np.eye(3)[np.argmin(abs(axis))]
        u = u - u.dot(axis) * axis
        u /= np.linalg.norm(u)
        v = np.cross(axis, u)
        yield label, axis, c
        for a in angles:
            yield label, axis, c + 0.45 * (np.cos(a) * u + np.sin(a) * v)


def readings(model, c, thicknesses):
    """Trace only the contiguous metal containing each line's origin."""
    rays = list(lines(model, c))
    origins = np.array([r[2] for r in rays])
    axes = np.array([r[1] for r in rays])
    limit = int(np.ceil((max(thicknesses) + TOL) / STEP)) + 1
    s = np.arange(-limit, limit + 1) * STEP
    grid = origins[:, None] + axes[:, None] * s[:, None]
    elems, _ = locate(model, grid.reshape(-1, 3))
    elems = elems.reshape(len(rays), -1)
    outside = elems < 0
    # First outside samples on both sides must exist. A truncated ray
    # extending along a sheet cannot count as a thickness measurement.
    neg = outside[:, limit::-1]
    pos = outside[:, limit:]
    valid = ~outside[:, limit] & neg.any(axis=1) & pos.any(axis=1)
    rows = np.flatnonzero(valid)
    if not len(rows):
        return []
    lo = limit - neg[rows].argmax(axis=1) + 1
    hi = limit + pos[rows].argmax(axis=1) - 1
    # The two missing end slivers can bias pure bending by > 5%. Refine
    # both faces to 1/64 mm before sampling the full section.
    ends = np.stack([s[lo], s[hi]], axis=1)
    for step in (STEP/2, STEP/4, STEP/8, STEP/16):
        trial = ends + [-step, step]
        points = origins[rows, None] + axes[rows, None] * trial[:, :, None]
        inside = locate(model, points.reshape(-1, 3))[0].reshape(-1, 2) >= 0
        ends = np.where(inside, trial, ends)

    matched = []
    samples = []
    for row, (a, b) in zip(rows, ends):
        span = float(b - a)
        thk = min(thicknesses, key=lambda t: abs(span - t))
        if span <= 0 or abs(span - thk) > TOL:
            continue
        label, axis, origin = rays[row]
        x = np.linspace(a, b, max(16, int(np.ceil(span / STEP)) + 1))
        matched.append((x, dict(axis=label, thk=thk, span=span,
                                origin=origin.tolist(), direction=axis.tolist())))
        samples.append(origin + x[:, None] * axis)
    if not matched:
        return []
    elements, bary = locate(model, np.vstack(samples))
    inside = elements >= 0
    values = np.empty((len(elements), 6))
    values[inside] = ps(model, elements[inside], bary[inside])
    found = []
    start = 0
    for x, line in matched:
        sl = slice(start, start + len(x))
        if inside[sl].all():
            found.append(dict(line, stress=linearise(x, values[sl])))
        start += len(x)
    return found


def read_case(model, thicknesses, n, sections):
    if not hasattr(model, '_et'):
        model._et = cKDTree(model.cent.T)
    if not hasattr(model, '_dc'):
        dofs = np.concatenate([model.fixed_dofs] + [r['dofs'] for r in model.rigid])
        nodes = np.unique(dofs.astype(int) // 3)
        model._dc = cKDTree(model.X[:, 3 * nodes].T).query(model.cent.T)[0]
    dc = model._dc
    order = np.argsort(-model.vm, kind='stable')
    cache = {}
    unresolved = {}

    def peak(i):
        return dict(element=int(i), at=model.cent[:, i].tolist(), peak=float(model.vm[i]),
                    distance=float(dc[i]) if np.isfinite(dc[i]) else None)

    def spot(i, masked=False):
        if i not in cache:
            cache[i] = readings(model, model.cent[:, i], thicknesses)
        choices = cache[i]
        if masked and choices:
            choices = [line for line in choices if dc[i] > max(3, line['thk'])]
            if not choices:
                return None
        if choices:
            return dict(peak(i), **max(choices, key=lambda line: line['stress']))
        miss = dict(peak(i), stress=None)
        if model.vm[i] > 0.8 * SY:
            unresolved[i] = miss
        return miss

    def rank(masked):
        available = dc > max(3, min(thicknesses)) if masked else np.ones(len(dc), bool)
        spots = []
        resolved = tried = 0
        for i in order:
            if not available[i]:
                continue
            item = spot(i, masked)
            tried += 1
            near = model._et.query_ball_point(model.cent[:, i], np.nextafter(SEPARATION, 0))
            if item is not None:
                spots.append(item)
                resolved += item['stress'] is not None
                available[near] = False
            else:
                # Only a thicker, excluded line matched. Don't exhaust the
                # budget on adjacent tets or suppress points outside its mask.
                cutoff = min(max(3, q['thk']) for q in cache[i])
                available[near] &= dc[near] > cutoff
            if resolved == n or tried == 3 * n:
                break
        return spots

    masked, unmasked = rank(True), rank(False)
    fixed = {}
    for section in sections:
        ids = model._et.query_ball_point(section['p'], section['r'])
        item = spot(ids[np.argmax(model.vm[ids])]) if ids else dict(stress=None, status='empty')
        fixed[section['name']] = item
    masks = []
    for t in thicknesses:
        excluded = dc <= max(3, t)
        ids = order[excluded[order]]
        masks.append(dict(thk=t, EX=max(3, t), excluded_fraction=float(excluded.mean()),
                          excluded_peak=peak(ids[0]) if len(ids) else None))

    def ratio(spots):
        maximum = max((q['stress'] for q in spots if q['stress'] is not None), default=0)
        return SY / maximum if maximum else None

    return dict(masked=masked, unmasked=unmasked, sections=fixed, masks=masks,
                unresolved=list(unresolved.values()), margin=ratio(masked),
                margin_unmasked=ratio(unmasked))


def print_case(case):
    for q in case['unresolved']:
        print('  TT3-UNRESOLVED', np.round(q['at'], 1).tolist(), round(q['peak'], 2))
    resolved = [q for q in case['masked'] if q['stress'] is not None]
    top = sorted(resolved, key=lambda q: -q['stress'])[:3]
    summary = [(round(q['stress'], 2), q['axis'], q['thk'], np.round(q['at'], 1).tolist())
               for q in top]
    print('  TT3', round(case['margin'], 2) if case['margin'] else None, summary, flush=True)


def install(fc, driver):
    """fea_b owns run names and case order. Pair its results with stress calls."""
    original_stress = fc.Model.stress
    config = settings()

    @wraps(original_stress)
    def stress(self):
        result = original_stress(self)
        case = read_case(self, *config)
        print_case(case)
        if _reports.get() is not None:
            _reports.get().append(case)
        return result

    fc.Model.stress = stress
    if driver is None:
        return
    original_run = driver.run

    @wraps(original_run)
    def run(name, *args, **kwargs):
        reports = []
        token = _reports.set(reports)
        try:
            result = original_run(name, *args, **kwargs)
        finally:
            _reports.reset(token)
        cases = dict(zip(result, reports, strict=True))
        data = dict(name=name, thicknesses=config[0], target=config[1],
                    section_specs=config[2], cases=cases)
        path = Path(driver.OUT) / f'{name}_tt3.json'
        path.write_text(json.dumps(data, allow_nan=False, indent=1) + '\n')
        return result

    driver.run = run


# fea_v2b imports fea_b (and thus fea_core) before importing this reader.
# The numerical routines also work standalone without the solver or gmsh.
if 'fea_core' in sys.modules:
    install(sys.modules['fea_core'], sys.modules.get('fea_b'))
