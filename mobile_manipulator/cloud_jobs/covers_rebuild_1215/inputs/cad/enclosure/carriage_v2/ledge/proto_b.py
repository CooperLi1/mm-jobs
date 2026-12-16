"""Task B prototype (NOT the design source): load sleeve2.py with
  BELT=1 : keel rear station (x KEEL_X0 117, outer) = the CL belt profile (|y| 159 -> R4.9 -> 154 at Z_BELT), so the ruled keel loft tapers from the
           collar belt (flush with CL at the x 117 joint) to the cove profile at the x 183 station;
  ROLL_R : the band-chin -> cove roll radius (default G.KEEL_ROLL_R), and BSPLINE break edges are included in the roll selection.
Writes ledge/out/proto_<tag>.pkl (dict(parts, kit) like scene2.sleeve) + a volume / validity table; renders with look1 (SLEEVE_PKL)."""
import os, sys, types, json, math, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); CV2 = os.path.dirname(HERE); sys.path.insert(0, CV2)
import numpy as np
TAG = sys.argv[1]; BELT = os.environ.get('BELT', '1') == '1'; ROLL = os.environ.get('ROLL_R')
src = open(os.path.join(CV2, 'sleeve2.py')).read()
old_sel = "if e.geomType() == 'ELLIPSE' or (e.geomType() == 'LINE' and e.BoundingBox().xlen > 10)]"
assert old_sel in src
src = src.replace(old_sel, "if e.geomType() == 'ELLIPSE' or (e.geomType() in (('LINE', 'BSPLINE') if os.environ.get('BSPL', '0') == '1' else ('LINE',)) and e.BoundingBox().xlen > (5 if os.environ.get('BSPL', '0') == '1' else 10))]")
old_sec = "    rb = 22.0 - t                                         # 45 deg chamfer"
assert old_sec in src
src = src.replace(old_sec, "    if BELT_MATCH and not inner and abs(x - G.KEEL_X0) < 1e-6:\n        bc = (G.CU['hy'] - 4.9, G.Z_BELT + 4.9); pts = [(G.CU['hy'], G.ZSEAM)] + [(bc[0] + 4.9 * math.cos(math.radians(a)), bc[1] + 4.9 * math.sin(math.radians(a))) for a in (0, -30, -60, -90)] + [(G.CU['hy'] - 5.0, G.Z_BELT - 8.0)]\n" + old_sec)
BX1 = os.environ.get('BELT_X1')
if BX1:
    o = "    xs = [G.KEEL_X0, 183.0, G.X_SLANT1, 390.0]"; assert o in src; src = src.replace(o, "    xs = [G.KEEL_X0, %s, 183.0, G.X_SLANT1, 390.0]" % BX1)
RX0 = os.environ.get('ROLL_X0')
if RX0:
    o = "cq.selectors.BoxSelector((118.0, s_ * 158.5, -72.5)"; assert o in src; src = src.replace(o, "cq.selectors.BoxSelector((%s, s_ * 158.5, -72.5)" % RX0)
import g2 as G
if ROLL: G.KEEL_ROLL_R = float(ROLL)
S = types.ModuleType('sleeve2'); S.__file__ = os.path.join(CV2, 'sleeve2.py'); S.BELT_MATCH = BELT; sys.modules['sleeve2'] = S
exec(compile(src, S.__file__, 'exec'), S.__dict__)
import scene2 as SC
out = dict(parts=[], kit={}); tab = {}
FADE = os.environ.get('FADE')
def fade_tool(x0, x1):
    """end-of-tree remove-loft on KL: CL belt profile at x0 (flush with the collar skirt) -> today's keel chin profile (+0.05 out) at x1."""
    import cadquery as cq
    zb = G.Z_BELT; hy = G.CU['hy']; bc = (hy - 4.9, zb + 4.9)
    A = [(hy, bc[1])] + [(bc[0] + 4.9 * math.cos(math.radians(a)), bc[1] + 4.9 * math.sin(math.radians(a))) for a in (-30, -60, -90)] + [(hy - 5.0, -73.5), (hy - 5.0, -100.0), (hy + 12, -100.0), (hy + 12, bc[1])]
    B = [(hy + 0.05, bc[1]), (hy + 0.05, -62.0), (hy + 0.05, -66.0), (hy + 0.05, -70.0), (157.4 + 0.05, -73.5), (154.0 + 0.05, -86.0), (hy + 12, -100.0), (hy + 12, bc[1])]
    w0 = cq.Wire.makePolygon([cq.Vector(x0, y, z) for y, z in A], close=True); w1 = cq.Wire.makePolygon([cq.Vector(x1, y, z) for y, z in B], close=True)
    return cq.Workplane().add(cq.Solid.makeLoft([w0, w1], ruled=True))
PARTS = list(S.parts('B'))
if FADE:
    x1 = float(FADE); t = fade_tool(G.KEEL_X0 - 1.0, x1)
    import cadquery as cq
    t = t.union(S.box(G.KEEL_X0 - 3.0, G.KEEL_X0 - 0.99, 0, 1, 0, 1).translate((0, 0, 900)))   # keep a Workplane
    for i, (name, key, mat, w, ex) in enumerate(PARTS):
        if name.startswith('KL'): PARTS[i] = (name, key, mat, w.cut(t), ex)
        if name.startswith('KR'): PARTS[i] = (name, key, mat, w.cut(S.mirror(t)), ex)
for name, key, mat, w, ex in PARTS:
    P, T = SC.tess(w); out['parts'].append(dict(name=name, key=key, P=P, T=T, ex=np.array(ex, float)))
    if name.split()[0] in ('KL', 'KR', 'CL', 'WL', 'BL'): tab[name.split()[0]] = dict(vol=round(w.val().Volume(), 3), valid=w.val().isValid(), solids=len(w.solids().vals()))
for k, w in S.camera_kit().items():
    P, T = SC.tess(w); out['kit'][k] = (P, T)
pk = os.path.join(HERE, 'out', f'proto_{TAG}.pkl'); pickle.dump(out, open(pk, 'wb'))
print(json.dumps(tab)); print('PROTO DONE', pk)
