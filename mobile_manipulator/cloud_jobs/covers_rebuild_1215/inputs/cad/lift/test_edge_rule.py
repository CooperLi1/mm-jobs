"""rev 5.2q: regression test for edge_rule's break-out detector (run: python test_edge_rule.py).
1. A bent steel L (t 6.35, ri 3.81) has tangent bend arcs on its two edge faces; one of them is a REVERSED edge in its wire. The 5.2p rule took the
   arc tangent at the wrong end on reversed edges and reported 'BREAKS OUT' (the 5.2p foot_bracket / foot_inner / end_angle_front FAILs): must be clean.
2. A plate with a d8.5 hole cut 2 mm over its edge: a real break-out, must FAIL.
3. A plate with a d8.5 hole and a 2.0 ligament to the edge (t 6.35: < 0.5 t): must FAIL on the ligament."""
import cadquery as cq
import edge_rule as E

t, ri = 6.35, 3.81
L = (cq.Workplane('YZ').moveTo(0, 0).lineTo(40, 0).lineTo(40, t).lineTo(t + ri, t)
     .radiusArc((t, t + ri), ri).lineTo(t, 40).lineTo(0, 40).close().extrude(60)).val()
bad = [r for r in E.face_rows('L', L, t) if not r['ok']]
assert not bad, bad
plate = cq.Workplane('XY').box(60, 40, t, centered=(False, False, False)).val()
brk = plate.cut(cq.Workplane('XY').center(30, 40 - 2.25).circle(4.25).extrude(t).val())        # centre 2.25 inside: hole crosses the edge by 2
assert any('BREAKS OUT' in r['check'] and not r['ok'] for r in E.face_rows('brk', brk, t)), 'break-out not detected'
lig = plate.cut(cq.Workplane('XY').center(30, 40 - 6.25).circle(4.25).extrude(t).val())       # ligament 2.0 < 0.5 t
assert any('ligament' in r['check'] and not r['ok'] for r in E.face_rows('lig', lig, t)), 'thin ligament not detected'
print('test_edge_rule OK: bent L clean, break-out FAIL, thin ligament FAIL')
