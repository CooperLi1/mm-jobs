"""Job 58: a healed second STEP for every wrist cover part. Onshape imported job 54's CV4_out.step with a warning and read 9810 mm3 against 12891 (bbox exact); the in-memory
tolerance of both fork-leg covers is 0.1768 (TOLSTAGE 'R3 round'). For each part in <dst>/step this tries, in order:
  A  tolerance limited to 0.01 (ShapeFix_ShapeTolerance) + ShapeFix_Shape
  B  faces sewn again at 0.2, one solid made from the shell, ShapeFix_Shape, then the tolerance limited to 0.01
and takes the first variant whose RE-READ STEP file is 1 valid solid with tolerance <= 0.01 and a fine-mesh volume within 0.5 mm3 of the volume the build printed
(soap_wrist.json parts[..].vol_mesh_mm3; LESSONS K-KERNELVOL1: mesh volume, never the kernel's). It writes <dst>/step/<name>_healed.step only for a variant that passes.
The plain STEP and export52.py's identity check are not touched. NEVER RUN (no CAD kernel here): crashes may be fixed freely.  Run: python3 -u heal58.py <src out/soap> <dst>"""
import sys, os, json, hashlib
import numpy as np
import cadquery as cq
from OCP.BRep import BRep_Tool
from OCP.ShapeFix import ShapeFix_Shape, ShapeFix_ShapeTolerance, ShapeFix_Solid
from OCP.BRepBuilderAPI import BRepBuilderAPI_Sewing
from OCP.TopoDS import TopoDS
from OCP.TopAbs import TopAbs_SHELL
from OCP.TopExp import TopExp_Explorer
src, dst = sys.argv[1], sys.argv[2]
PARTS = ('CV4_in', 'CV4_out', 'CV5_L', 'CV5_R')
md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest()[:8]
def meshvol(s, tol=0.005, ang=0.05):
    vs, ts = s.tessellate(tol, ang); v = np.array([(p.x, p.y, p.z) for p in vs], float); t = np.array(ts, int)
    return abs(float(np.einsum('ij,ij->i', v[t[:, 0]], np.cross(v[t[:, 1]], v[t[:, 2]])).sum() / 6.0))
def tolmax(s): return round(max([BRep_Tool.Tolerance_s(x.wrapped) for x in s.Vertices()] + [BRep_Tool.Tolerance_s(x.wrapped) for x in s.Edges()] + [BRep_Tool.Tolerance_s(x.wrapped) for x in s.Faces()]), 6)
def limit(w): ShapeFix_ShapeTolerance().LimitTolerance(w, 1e-7, 0.01); return w
def fix(w):
    f = ShapeFix_Shape(w); f.SetPrecision(0.01); f.SetMaxTolerance(0.01); f.Perform(); return f.Shape()
def var_A(s): return cq.Shape.cast(fix(limit(s.copy().wrapped)))
def var_B(s):
    sew = BRepBuilderAPI_Sewing(0.2)
    for f in s.Faces(): sew.Add(f.wrapped)
    sew.Perform(); sh = sew.SewedShape(); ex = TopExp_Explorer(sh, TopAbs_SHELL)
    if not ex.More(): raise RuntimeError('sewing gave no shell')
    sol = ShapeFix_Solid().SolidFromShell(TopoDS.Shell_s(ex.Current()))
    return cq.Shape.cast(limit(fix(sol)))
def judge(s, built):
    mv = meshvol(s); t = dict(solids=len(s.Solids()), valid=bool(s.isValid()), tol_max=tolmax(s), vol_mesh_mm3=round(mv, 3), vol_kernel_mm3=round(float(s.Volume()), 3), built_vol_mesh_mm3=built)
    t['mesh_volume_matches_build'] = bool(built is not None and abs(mv - built) <= 0.5)
    t['passes'] = bool(t['solids'] == 1 and t['valid'] and t['tol_max'] <= 0.01 and t['mesh_volume_matches_build']); return t
try: bp = json.load(open(os.path.join(src, 'soap_wrist.json'))).get('parts', {})
except Exception as e: bp = {}; print('soap_wrist.json not read:', repr(e), flush=True)
tab = {}; nopass = []
for n in PARTS:
    p = os.path.join(dst, 'step', n + '.step'); built = (bp.get(n) or {}).get('vol_mesh_mm3'); tab[n] = {}
    if not os.path.exists(p): print('HEAL', n, 'MISSING plain STEP', flush=True); nopass.append(n); continue
    try: s0 = cq.importers.importStep(p).val(); tab[n]['plain'] = judge(s0, built); print('HEAL', n, 'plain STEP re-read:', tab[n]['plain'], flush=True)
    except Exception as e: print('HEAL', n, 'plain STEP ERROR', repr(e), flush=True); nopass.append(n); continue
    done = None
    for vn, fn in (('A limit + fix', var_A), ('B sew + solid + fix + limit', var_B)):
        try:
            h = fn(s0); q = os.path.join(dst, 'step', n + '_healed.tmp.step'); h.exportStep(q); r = cq.importers.importStep(q).val(); t = judge(r, built); t['in_memory_before_write'] = judge(h, built)
            tab[n][vn] = t; print('HEAL', n, 'variant', vn, 're-read file:', {k: v for k, v in t.items() if k != 'in_memory_before_write'}, '| in memory:', t['in_memory_before_write'], flush=True)
            if t['passes'] and done is None:
                f = os.path.join(dst, 'step', n + '_healed.step'); os.replace(q, f); done = vn; tab[n]['healed_file'] = dict(name=n + '_healed.step', variant=vn, md5=md5(f), bytes=os.path.getsize(f))
            elif os.path.exists(q): os.remove(q)
        except Exception as e: tab[n][vn] = dict(error=repr(e)[:200]); print('HEAL', n, 'variant', vn, 'ERROR', repr(e)[:200], flush=True)
    tab[n]['use'] = (n + '_healed.step (' + done + ')') if done else (n + '.step (plain passes, no healed file)' if tab[n]['plain']['passes'] else 'NONE PASSES')
    if not done and not tab[n]['plain']['passes']: nopass.append(n)
    print('HEALUSE', n, '->', tab[n]['use'], '| plain passes', tab[n]['plain']['passes'], flush=True)
json.dump(dict(parts=tab, no_file_passes=nopass), open(os.path.join(dst, 'heal58.json'), 'w'), indent=1, default=str)
print('HEAL58', 'files', {n: tab[n].get('use') for n in tab}, '| no file passes:', nopass, '| heal_ok', not nopass, flush=True)
