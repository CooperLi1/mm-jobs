"""r3 port helper (12-07): bboxes of the r3 speaker / amp group and the crown_av (C5) originals -> out/ci3_bb.json"""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cadquery as cq
import ci_r3 as M
def bb(o):
    if isinstance(o, list): 
        if not o: return None
        o = cq.Workplane('XY').add([q.val() if hasattr(q, 'val') else q for q in o])
    v = o.val() if hasattr(o, 'val') else o
    if hasattr(o, 'vals') and len(o.vals()) > 1: v = cq.Compound.makeCompound([q for q in o.vals() if isinstance(q, cq.Shape)])
    b = v.BoundingBox(); return [round(b.xmin, 2), round(b.xmax, 2), round(b.ymin, 2), round(b.ymax, 2), round(b.zmin, 2), round(b.zmax, 2), round(v.Volume(), 1)]
N = M.C5.new_parts(); out = {'c5': {}, 'r3': {}}
for k in ('cup', 'tray', 'amp_base', 'amp_cap', 'amp_board', 'amp_env', 'iso_env', 'spk', 'speaker', 'ls1'):
    if k in N:
        try: out['c5'][k] = bb(N[k])
        except Exception as e: out['c5'][k] = str(e)[:80]
out['c5_keys'] = sorted(N.keys())
out['r3']['cup'] = bb(M.R2.cup_new())
json.dump(out, open('out/ci3_bb.json', 'w'), indent=1); print(json.dumps(out, indent=1))
