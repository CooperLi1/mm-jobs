"""Meshes for the fitting check (2nd Mac): the newest carriage electronics (electrical/carriage/spacing/carriage_fit_spacing.py build(): carrier, boards, Pi, plugs, cables; carriage frame)
and the harness in the column and crown (robot frame). Writes cache/elec.npz + elec.json. Read only on all sources."""
import os, sys, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(H, '..', '..', '..')); S = os.path.join(R, 'electrical/carriage/spacing')
import cadquery as cq
D, M = {}, []
def add(g, n, s):
    s = s.val() if hasattr(s, 'val') else s; v, t = s.tessellate(0.3, 0.4)
    if len(t): D[f'P{len(M)}'] = np.array([(p.x, p.y, p.z) for p in v], np.float32); D[f'T{len(M)}'] = np.array(t, np.int32); M.append([g, n])
for k in ('column', 'crown'):
    from OCP.STEPCAFControl import STEPCAFControl_Reader; from OCP.TDocStd import TDocStd_Document; from OCP.TCollection import TCollection_ExtendedString; from OCP.XCAFDoc import XCAFDoc_DocumentTool; from OCP.TDF import TDF_LabelSequence, TDF_Label; from OCP.TDataStd import TDataStd_Name
    d = TDocStd_Document(TCollection_ExtendedString('x')); r = STEPCAFControl_Reader(); r.SetNameMode(True); assert int(r.ReadFile(os.path.join(R, f'electrical/packaging/harness/out/harness_{k}.step'))) == 1; r.Transfer(d); st = XCAFDoc_DocumentTool.ShapeTool_s(d.Main()); q = TDF_LabelSequence(); st.GetFreeShapes(q)
    for i in range(1, q.Length() + 1):
        c = TDF_LabelSequence(); st.GetComponents_s(q.Value(i), c)
        for j in range(1, c.Length() + 1):
            l = c.Value(j); ref = TDF_Label(); st.GetReferredShape_s(l, ref); n = TDataStd_Name()
            name = n.Get().ToExtString() if (ref if not ref.IsNull() else l).FindAttribute(TDataStd_Name.GetID_s(), n) else f'{k}#{j}'; add('harness_' + k, name, cq.Shape.cast(st.GetShape_s(l)))
print('harness', len(M), flush=True)
os.chdir(S); sys.path.insert(0, S); import carriage_fit_spacing as F
for n, g, s, c in F.build(): add('car/' + str(g), n, s)
os.makedirs(os.path.join(H, 'cache'), exist_ok=True); np.savez_compressed(os.path.join(H, 'cache/elec.npz'), **D); json.dump(M, open(os.path.join(H, 'cache/elec.json'), 'w'), indent=0)
for i, (g, n) in enumerate(M): p = D[f'P{i}']; print(g, '|', n[:80], '|', p.min(0).round(1).tolist(), p.max(0).round(1).tolist())
