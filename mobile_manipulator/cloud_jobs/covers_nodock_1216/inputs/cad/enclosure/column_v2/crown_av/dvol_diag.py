"""Why does the new-feature dvol differ by 14 mm3 between the col.py crown and the Onshape-export crown? Localised volumes (added = mod - base, removed = base - mod)."""
import os, sys, json
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cav_r3 as C
A = C.A; CAD = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
c0 = A.load('col_crown').val()
sol = []
for o in cq.importers.importStep(os.path.join(CAD, 'assembly', 'onshape_param', 'encl', 'gate_tools', 'os_C2_crown.step')).vals(): sol += o.Solids()
oc = max(sol, key=lambda q: q.Volume())
R = {}
for nm, b in (('col', c0), ('onshape', oc)):
    m = C.crown('A', base=cq.Workplane('XY').add(b)).val()
    add = m.cut(b).Volume(); rem = b.cut(m).Volume()
    R[nm] = dict(vol_base=round(b.Volume(), 2), vol_mod=round(m.Volume(), 2), dvol=round(m.Volume() - b.Volume(), 2), added=round(add, 2), removed=round(rem, 2), added_minus_removed=round(add - rem, 2))
    print(nm, R[nm], flush=True)
R['dvol_diff'] = round(R['onshape']['dvol'] - R['col']['dvol'], 2); R['local_diff'] = round(R['onshape']['added_minus_removed'] - R['col']['added_minus_removed'], 2)
print('DVOL_DIAG', R['dvol_diff'], R['local_diff'], flush=True)
json.dump(R, open(os.path.join(HERE, 'out', 'dvol_diag_r3.json'), 'w'), indent=1)
