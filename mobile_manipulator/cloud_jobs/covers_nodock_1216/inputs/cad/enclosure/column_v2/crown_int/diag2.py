import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
import ci_r2 as M
K, A, sh = M.K, M.A, M.sh
def near(a, b):
    d = BRepExtrema_DistShapeShape(sh(a).wrapped, sh(b).wrapped); d.Perform()
    return round(d.Value(), 3), [tuple(round(v, 2) for v in (d.PointOnShape1(i).X(), d.PointOnShape1(i).Y(), d.PointOnShape1(i).Z())) for i in range(1, min(d.NbSolution(), 4) + 1)]
def inter(a, b):
    w = cq.Workplane('XY').add(sh(a)).intersect(cq.Workplane('XY').add(sh(b))); out = []
    for s in w.val().Solids(): bb = s.BoundingBox(); out.append((round(s.Volume(), 2), [round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)]))
    return out
P, S = M.parts()
wr = [ (n, p) for n, p, _ in K._notch(K.wrap_parts())]
for sg, nm in ((1, 'c2s_b'), (-1, 'c2s_a')):
    for n, p in wr:
        it = inter(P[nm], p)
        if it: print('C2s', nm, 'x', n, it, flush=True)
    old = K.cap_ring_half(sg)
print('old ring (v41 constants? no: patched) vs wrap skipped', flush=True)
cr = M.crown_new()
print('crown vs br_mY', near(cr, P['br_mY']), flush=True)
print('ae2_cover vs C2f', near(P['ae2_cover'], A.load('col_C2f')), flush=True)
print('ab vs C2f', near(P['ab'], A.load('col_C2f')), flush=True)
lift = cq.Shape.importBrep(os.path.join(A.REF, 'lift53d_top.brep'))
for g, i in (('c8k_c4', 0), ('c2s', 2), ('c2s', 3)):
    p, d, L = S[g][i]; tl = M.tool(p, d)
    for k in ['cup', 'amp_base', 'amp_cap', 'amp_env', 'iso_env', 'screws_amp', 'tray', 'ma_pY', 'br_mY', 'lr_pY', 'lr_mY', 'c8k_pY', 'c8k_mY', 'ab', 'usb_tube', 'usb_joint']:
        dd = near(tl, P[k])[0]
        if dd < 0.3: print('tool', g, i, 'hits', k, dd, flush=True)
    dd = near(tl, lift); print('tool', g, i, 'lift', dd, flush=True)
    if dd < 0.3: print('   lift hit', inter(tl, lift), flush=True)
sp = M.s2_spanner()
for k in ['br_mY', 'cup', 'usb_tube', 'usb_joint', 'tray', 'lr_mY']:
    print('spanner', k, near(sp, P[k])[0], flush=True)
print('spanner lift', near(sp, lift), flush=True)
for k in ('col_C2r', 'col_C2rw'): print('spanner', k, near(sp, A.load(k)), flush=True)
