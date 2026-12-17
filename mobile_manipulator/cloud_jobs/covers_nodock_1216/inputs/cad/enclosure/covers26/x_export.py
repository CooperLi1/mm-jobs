"""solids for fea_joint.py: panel shifted 0.3 (so the mesh does not bond it to the bracket) and the 3 tiers apart with plain laps"""
import cadquery as cq, column as C
w = cq.importers.importStep('out/front_panel.step').translate((0.3, 0, 0)); cq.exporters.export(w, 'out/x_panel.step')
for i, n in enumerate(C.tube3()): w = n.cq(); print('x_tier', i + 1, w.val().isValid(), len(w.solids().vals()), round(w.val().Volume() / 1000), flush=True); cq.exporters.export(w, f'out/x_tier{i + 1}.step')
