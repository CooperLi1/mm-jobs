"""2026-12-07 final ledge run (final-check agent): check() section 5 (band removal slides) alone, so it can run in the 2nd remote slot beside
'ledge.py check noslide'. Same code as ledge.check() section 5. Waits for the build marker, reads out/ledge/parts.brep -> out/ledge/slides.json."""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
mk = os.path.join(HERE, 'out', 'ledge', 'BUILD_DONE_final')
while not os.path.exists(mk): time.sleep(20)
import cadquery as cq
import ledge as L
from OCP.BRepExtrema import BRepExtrema_DistShapeShape as _D
t0 = time.time(); P = L.load_parts(); ctx = L.context()
old_spacer = lambda n: ('spacer' in n.lower() or 'stud' in n.lower() or 'set screw' in n.lower() or 'coupling' in n.lower())
hard = [(n, s) for k, n, s in ctx if k == 'HARD' and not old_spacer(n)]
print('context', len(ctx), 'hard', len(hard), 'parts', len(P), flush=True)
def _dist(a, b):
    ba, bo = a.BoundingBox(), b.BoundingBox()
    gx = max(bo.xmin - ba.xmax, ba.xmin - bo.xmax, 0); gy = max(bo.ymin - ba.ymax, ba.ymin - bo.ymax, 0); gz = max(bo.zmin - ba.zmax, ba.zmin - bo.zmax, 0)
    if max(gx, gy, gz) > 0: return max(gx, gy, gz)
    d = _D(a.wrapped, b.wrapped); d.Perform(); return d.Value() if d.IsDone() else 0.0
def slide(k, d_vec, steps, obs):
    dd = {g: _dist(P[k], o) for g, o in obs}
    base = {g: (L.vol(P[k], o) if dd[g] < 1e-6 else 0.0) for g, o in obs}; out = []
    for d in steps:
        s_ = P[k].translate(cq.Vector(*[c * d for c in d_vec]))
        for g, o in [(g, o) for g, o in obs if dd[g] < d + 0.01]:
            v = L.vol(s_, o)
            if v > base[g] + 0.01: out.append(dict(seg=k, d=d, other=g, vol=round(v, 3), static=round(base[g], 3)))
    print('slid', k, len(out), round(time.time() - t0), flush=True)
    return out
sl = []
for s, sy in (('L', 1), ('R', -1)):
    others = [(q, P[q]) for q in P if not q.startswith(('TC1', 'BS-'))]
    bm = 'BM-' + s
    sl += slide(bm, (0, sy, 0), (2.0, 5.0, 10.0, 20.0, 40.0, 80.0, 150.0), hard + [(q, p) for q, p in others if q != bm])
    rest = [(q, p) for q, p in others if q != bm]
    for k in ('BF-' + s, 'BR-' + s):
        obs = hard + [(q, p) for q, p in rest if q != k] + [('BS-' + ('R' if s == 'L' else 'L'), P['BS-' + ('R' if s == 'L' else 'L')])]
        sl += slide(k, (0, sy, 0), (2.0, 5.0, 10.0, 20.0, 35.0, 60.0, 110.0), obs)
        if k.startswith('BF'):
            sl += [dict(r, seg='BS-' + s) for r in slide('BS-' + s, (0, sy, 0), (2.0, 5.0, 10.0, 20.0, 35.0, 60.0, 110.0), [(g, o) for g, o in obs if g != k])]
json.dump(dict(slide=sl, secs=round(time.time() - t0)), open(os.path.join(L.OUT, 'slides.json'), 'w'), indent=1, default=str)
print('slide', sl, '\nSLIDES_DONE', round(time.time() - t0), flush=True)
