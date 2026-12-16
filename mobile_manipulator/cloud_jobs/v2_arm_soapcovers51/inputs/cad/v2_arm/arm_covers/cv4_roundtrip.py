"""Job 51 diagnosis: why do CV4_in / CV4_out read 1.1 / 13.2 mm3 smaller after STEP export + import than in memory (job 50)?
Builds the wrist parts with the FROZEN soap_wrist.py (OWNONLY=1, unchanged, run inside this process), then for every wrist part compares the in-memory
solid A with the re-read STEP B: volume by the kernel, volume by a fine mesh (independent of the kernel's volume routine), area, face counts, tolerances,
the two boolean differences with where they are, and unmatched faces. Changes no geometry. NEVER RUN before: crashes in THIS file may be fixed freely.
Run (in cad/v2_arm/arm_covers, after soap_forearm.py wrote CV3_in / CV3_out): xvfb-run -a python3 -u cv4_roundtrip.py <outdir>"""
import os, sys, time, traceback
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); dst = sys.argv[1]; os.makedirs(dst, exist_ok=True)
SRC = os.path.join(HERE, 'soap_wrist.py'); os.environ['OWNONLY'] = '1'
g = {'__file__': SRC, '__name__': '__main__'}; t0 = time.time()
try: exec(compile(open(SRC).read(), SRC, 'exec'), g)
except SystemExit as e: print('soap_wrist.py ended with', e.code, round(time.time() - t0), 's', flush=True)
import cadquery as cq
from OCP.BRep import BRep_Tool
from OCP.BRepBuilderAPI import BRepBuilderAPI_Copy
from OCP.BRepCheck import BRepCheck_Analyzer
PARTS = g['PARTS']; OUT = g['OUT']
def meshvol(s, tol=0.005, ang=0.05):
    vs, ts = s.tessellate(tol, ang); v = np.array([(p.x, p.y, p.z) for p in vs]); t = np.array(ts)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; return float(np.einsum('ij,ij->i', a, np.cross(b, c)).sum() / 6.0), len(t)
def tolmax(s):
    tv = max(BRep_Tool.Tolerance_s(x.wrapped) for x in s.Vertices()); te = max(BRep_Tool.Tolerance_s(x.wrapped) for x in s.Edges()); tf = max(BRep_Tool.Tolerance_s(x.wrapped) for x in s.Faces())
    return round(tv, 6), round(te, 6), round(tf, 6)
def facekey(f):
    c = f.Center(); return (f.geomType(), round(f.Area(), 2), round(c.x, 1), round(c.y, 1), round(c.z, 1))
def info(tag, s):
    mv, nt = meshvol(s); bb = s.BoundingBox()
    print('  %s vol_kernel %.3f vol_mesh %.3f (tris %d) area %.2f solids %d shells %d faces %d edges %d valid %s checker %s tol(v,e,f) %s bbox %s' % (
        tag, s.Volume(), mv, nt, s.Area(), len(s.Solids()), len(s.Shells()), len(s.Faces()), len(s.Edges()), bool(s.isValid()), bool(BRepCheck_Analyzer(s.wrapped, True).IsValid()),
        tolmax(s), [round(x, 3) for x in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)]), flush=True)
def diff(tag, a, b):
    try:
        d = a.cut(b); sol = d.Solids() if hasattr(d, 'Solids') else []
        print('  %s: vol %.3f in %d solids' % (tag, sum(s.Volume() for s in sol), len(sol)), flush=True)
        for s in sorted(sol, key=lambda s: -s.Volume())[:12]:
            bb = s.BoundingBox(); print('     piece vol %.4f bbox %s' % (s.Volume(), [round(x, 2) for x in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)]), flush=True)
        return d
    except Exception: traceback.print_exc(); print('  %s: boolean FAILED' % tag, flush=True)
for nm, (wp, li) in PARTS.items():
    try:
        A = wp.val(); p = os.path.join(OUT, nm + '.step'); B = cq.importers.importStep(p).val()
        print('PART', nm, '| step', p, os.path.getsize(p), 'bytes', flush=True)
        info('A in memory ', A); info('B re-read   ', B)
        C = cq.Shape.cast(BRepBuilderAPI_Copy(A.wrapped).Shape()); print('  A copied: vol_kernel %.3f' % C.Volume(), flush=True)
        p2 = os.path.join(dst, nm + '_again.step'); A.exportStep(p2); B2 = cq.importers.importStep(p2).val(); print('  A exported again and re-read: vol_kernel %.3f' % B2.Volume(), flush=True)
        try:
            F = A.fix(); print('  A after ShapeFix: vol_kernel %.3f valid %s' % (F.Volume(), bool(F.isValid())), flush=True)
        except Exception as e: print('  A.fix failed', repr(e), flush=True)
        d1 = diff('A minus B (material lost by the STEP)', A, B); d2 = diff('B minus A (material added by the STEP)', B, A)
        for tag, d in (('lost', d1), ('added', d2)):
            if d is not None and d.Volume() > 0.01: d.exportStep(os.path.join(dst, '%s_%s.step' % (nm, tag)))
        ka = {}; kb = {}
        for f in A.Faces(): ka[facekey(f)] = ka.get(facekey(f), 0) + 1
        for f in B.Faces(): kb[facekey(f)] = kb.get(facekey(f), 0) + 1
        oa = [k for k in ka if ka[k] != kb.get(k, 0)]; ob = [k for k in kb if kb[k] != ka.get(k, 0)]
        print('  faces only in A (type, area, centre):', len(oa), sorted(oa, key=lambda k: -k[1])[:25], flush=True)
        print('  faces only in B (type, area, centre):', len(ob), sorted(ob, key=lambda k: -k[1])[:25], flush=True)
        cq.exporters.export(cq.Workplane(obj=A), os.path.join(dst, nm + '_from_memory.stl'), tolerance=0.01, angularTolerance=0.1)
        print('  RESULT %s: kernel A - B = %.3f mm3 | mesh A - B = %.3f mm3' % (nm, A.Volume() - B.Volume(), meshvol(A)[0] - meshvol(B)[0]), flush=True)
    except Exception: traceback.print_exc(); print('PART', nm, 'FAILED', flush=True)
print('CV4_ROUNDTRIP done', round(time.time() - t0), 's', flush=True)
