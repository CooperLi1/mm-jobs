"""2026-12-06 ledge / bare-aluminium / screws round: export the new sleeve to out/sleeve2_B_ledge.step (out/sleeve2_B.step stays = the Onshape gate until ported)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cadquery as cq, g2 as G, sleeve2 as S
asm = cq.Assembly(); info = []
for name, key, mat, w, ex in S.parts('B'):
    sh = w.val(); bb = sh.BoundingBox()
    info.append(dict(name=name, mat=mat, valid=sh.isValid(), solids=len(w.solids().vals()), vol=round(sh.Volume(), 3), bbox=[round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)]))
    asm.add(w, name=name.split()[0]); print(info[-1], flush=True)
for k, w in S.camera_kit().items(): asm.add(w, name='KIT_' + k)
asm.save(os.path.join(G.HERE, 'out', 'sleeve2_B_ledge.step'))
json.dump(info, open(os.path.join(G.HERE, 'ledge', 'out', 'parts_ledge.json'), 'w'), indent=1)
print('BEND_LOG fails:', [b for b in S.BEND_LOG if 'FAILED' in str(b)])
print('EXPORT DONE')
