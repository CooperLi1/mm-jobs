import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cadquery as cq, sleeve2 as S, g2 as G
src = open(S.__file__).read()
# rebuild keel up to the roll point by monkeypatching try_fillet to capture w
cap = {}
orig = S.try_fillet
def tf(w, sel, r):
    if r == G.KEEL_ROLL_R and 'w' not in cap: cap['w'] = w; cap['sel'] = sel
    return orig(w, sel, r)
S.try_fillet = tf
S.keel('B')
w = cap['w']; es = w.edges(cap['sel']).vals()
print('edges in box', len(es))
for e in es:
    bb = e.BoundingBox(); print(e.geomType(), [round(v,1) for v in (bb.xmin,bb.xmax,bb.ymin,bb.ymax,bb.zmin,bb.zmax)], round(e.Length(),1))
for r in (6.0, 4.0, 3.0, 2.0):
    try:
        o = w.edges(cap['sel']).fillet(r); print('r', r, 'ok', o.val().isValid())
    except Exception as ex: print('r', r, 'fail', str(ex)[:80])
sel2 = [e for e in es if e.geomType() in ('ELLIPSE',) or (e.geomType()=='LINE' and e.BoundingBox().xlen > 10)]
for sub, nm in ((sel2, 'line+ell'), ([e for e in sel2 if e.geomType()=='LINE'], 'line only'), ([e for e in sel2 if e.geomType()=='ELLIPSE'], 'ell only')):
    for r in (6.0, 4.0, 2.5):
        try:
            o = w.newObject(sub).fillet(r); print(nm, 'r', r, 'ok', o.val().isValid(), round(o.val().Volume() - w.val().Volume(), 1))
        except Exception as ex: print(nm, 'r', r, 'fail', str(ex)[:60])
o = w.newObject(sel2).fillet(2.5)
es2 = o.edges(cap['sel']).vals()
print('after combined: edges', [(e.geomType(), round(e.BoundingBox().xmin,1), round(e.BoundingBox().xmax,1), round(e.BoundingBox().zmin,1)) for e in es2])
