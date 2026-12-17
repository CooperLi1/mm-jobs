"""K29 column-fixed vs lift VOLUME scan (2026-12-02, session-4 owner).
Every column fixed part (col.fixed_parts(), built live) intersected with every solid of the lift STEP (read-only), exact OCC Boolean volume.
Pass = every pair volume <= TOL mm3 (TOL 0.5: boolean noise on touching faces). Bbox pre-filter only (K28).
usage: vol_scan_lift.py [lift STEP] [--only C3]   -> out/vol_scan_lift.json (+ printed table)"""
import os, sys, time, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
CAD = os.path.dirname(os.path.dirname(HERE))
args = [a for a in sys.argv[1:] if not a.startswith('--')]
SRC = args[0] if args else f'{CAD}/lift/out/lift_module_CHECKED.step'
ONLY = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None
TOL = 0.5
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDF import TDF_LabelSequence, TDF_Label
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopoDS import TopoDS
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.TopLoc import TopLoc_Location

def vol(s):
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(s, g); return g.Mass()
def bbox(s):
    b = Bnd_Box(); BRepBndLib.Add_s(s, b, False); return b.Get()
def solids(s):
    e = TopExp_Explorer(s, TopAbs_SOLID); out = []
    while e.More(): out.append(TopoDS.Solid_s(e.Current())); e.Next()
    return out

t0 = time.time()
doc = TDocStd_Document(TCollection_ExtendedString('x')); r = STEPCAFControl_Reader(); r.SetNameMode(True)
assert r.ReadFile(SRC) == 1, SRC
r.Transfer(doc); st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
lift = []                                                       # (name, solid) with placement applied
def nm(lab):
    a = TDataStd_Name(); return a.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), a) else ''
def walk(lab, loc, path):
    if st.IsAssembly_s(lab):
        cs = TDF_LabelSequence(); st.GetComponents_s(lab, cs)
        for i in range(1, cs.Length() + 1):
            c = cs.Value(i); ref = TDF_Label(); st.GetReferredShape_s(c, ref)
            walk(ref, loc.Multiplied(st.GetLocation_s(c)), path + [nm(c) or nm(ref)])
    else:
        s = st.GetShape_s(lab).Moved(loc)
        for k, so in enumerate(solids(s)): lift.append(('/'.join(p for p in path if p)[-90:] + (f'#{k}' if k else ''), so))
fs = TDF_LabelSequence(); st.GetFreeShapes(fs)
for i in range(1, fs.Length() + 1): walk(fs.Value(i), TopLoc_Location(), [nm(fs.Value(i))])
print('lift', SRC, len(lift), 'solids', round(time.time() - t0), 's', flush=True)
LB = [bbox(s) for _, s in lift]

import col
parts = [p for p in col.fixed_parts() if not ONLY or p['name'].startswith(ONLY)]
print('column parts', len(parts), round(time.time() - t0), 's', flush=True)
res = []; nfail = 0
for p in parts:
    sh = p['shape']; sh = sh.val() if hasattr(sh, 'val') else sh
    for cs in solids(sh.wrapped):
        cb = bbox(cs)
        for (ln, ls), b in zip(lift, LB):
            if b[0] > cb[3] or b[3] < cb[0] or b[1] > cb[4] or b[4] < cb[1] or b[2] > cb[5] or b[5] < cb[2]: continue
            op = BRepAlgoAPI_Common(cs, ls)
            if not op.IsDone(): res.append(dict(col=p['name'], lift=ln, vol=None, err='boolean failed')); nfail += 1; continue
            v = vol(op.Shape())
            if v > 1e-3:
                bad = v > TOL; nfail += bad
                ib = bbox(op.Shape()) if v > 0 else None
                res.append(dict(col=p['name'], lift=ln, vol=round(v, 3), fail=bad, at=[round(q, 1) for q in ib] if ib else None))
res.sort(key=lambda d: -(d['vol'] or 1e9))
for d in res: print(('FAIL ' if d.get('fail') or d['vol'] is None else 'ok   '), d['vol'], '|', d['col'][:45], '|', d['lift'], d.get('at'))
st_ = os.stat(SRC)
json.dump(dict(src=SRC, src_mtime=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(st_.st_mtime)), tol=TOL, n_col=len(parts), n_lift=len(lift),
               n_fail=nfail, pairs=res, run=time.strftime('%Y-%m-%d %H:%M:%S')), open(os.path.join(HERE, 'out', 'vol_scan_lift.json'), 'w'), indent=1)
print('VOLSCAN', 'PASS' if nfail == 0 else f'FAIL {nfail}', round(time.time() - t0), 's')
