"""2026-12-07 (LESSONS K-ROUTESRC1 / K-WIRESRC2): the base context for wire clashes is the ROUTED harness, not the fit-study route tubes.
routed()  -> [(kind, name, solid)]: every conductor of electrical/packaging/harness/out/base_wiring_<group>.step ('wire <tag>', HARD)
             + the printed WAGO holders / WAGO bodies / tie base of out/holders_solids.brep ('elec holder <name>', HARD).
Cached in out/ledge/harness_routed.brep + .json, rebuilt when any source is newer. Read-only on the electrical files."""
import os, json
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
HOUT = os.path.join(ROOT, 'electrical', 'packaging', 'harness', 'out')
GROUPS = ('lift', 'power_10awg', 'power_12v', 'signals', 'wheels')
CACHE = os.path.join(HERE, 'out', 'ledge', 'harness_routed')

def _named_solids(fn):
    """(name, solid) per leaf of a STEP assembly, located, via XCAF names; falls back to plain solids."""
    from OCP.STEPCAFControl import STEPCAFControl_Reader
    from OCP.TDocStd import TDocStd_Document
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.XCAFDoc import XCAFDoc_DocumentTool
    from OCP.TDF import TDF_LabelSequence, TDF_Label
    from OCP.TDataStd import TDataStd_Name
    from OCP.TopLoc import TopLoc_Location
    doc = TDocStd_Document(TCollection_ExtendedString('XmlOcaf'))
    r = STEPCAFControl_Reader(); r.SetNameMode(True); r.ReadFile(fn); r.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    def name(lab):
        n = TDataStd_Name()
        return n.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), n) else ''
    out = []
    def walk(lab, loc, nm):
        if st.IsReference_s(lab):
            ref = TDF_Label(); st.GetReferredShape_s(lab, ref)
            walk(ref, loc.Multiplied(st.GetLocation_s(lab)), name(lab) or nm); return
        if st.IsAssembly_s(lab):
            seq = TDF_LabelSequence(); st.GetComponents_s(lab, seq)
            for i in range(1, seq.Length() + 1): walk(seq.Value(i), loc, nm)
            return
        sh = cq.Shape.cast(st.GetShape_s(lab).Moved(loc))
        for k, s in enumerate(sh.Solids()): out.append((nm or name(lab) or os.path.basename(fn), s))
    top = TDF_LabelSequence(); st.GetFreeShapes(top)
    for i in range(1, top.Length() + 1): walk(top.Value(i), TopLoc_Location(), '')
    return out

def routed():
    srcs = [os.path.join(HOUT, f'base_wiring_{g}.step') for g in GROUPS] + [os.path.join(HOUT, 'holders_solids.brep'), os.path.abspath(__file__)]
    b, j = CACHE + '.brep', CACHE + '.json'
    if os.path.exists(b) and os.path.exists(j) and os.path.getmtime(b) > max(os.path.getmtime(s) for s in srcs if os.path.exists(s)):
        meta = json.load(open(j)); sol = cq.Shape.importBrep(b).Solids()
        if len(sol) == len(meta): return [('HARD', n, s) for n, s in zip(meta, sol)]
    items = []
    for g in GROUPS:
        fn = os.path.join(HOUT, f'base_wiring_{g}.step')
        for n, s in _named_solids(fn): items.append(('wire ' + n, s))
        print('harness', g, len(items), flush=True)
    hb = os.path.join(HOUT, 'holders_solids.brep'); hn = json.load(open(os.path.join(HOUT, 'holders_solids.json')))
    hs = cq.Shape.importBrep(hb).Solids()
    if len(hs) == len(hn): items += [('elec holder ' + n, s) for n, s in zip(hn, hs)]
    else: items += [('elec holder %d' % i, s) for i, s in enumerate(hs)]
    cq.Compound.makeCompound([s for _, s in items]).exportBrep(b); json.dump([n for n, _ in items], open(j, 'w'))
    return [('HARD', n, s) for n, s in items]

if __name__ == '__main__':
    R = routed(); print(len(R)); [print(k, n[:80], round(s.Volume(), 1)) for k, n, s in R]
