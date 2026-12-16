"""LT50 dome / wings vs the packaging rev 12i-G battery group (2026-12-05, covers tier 3). Read-only on packaging files.
Pack box, tray, rails, 4 posts, 2 bars, 4 rods (+ DIN 985 nut envelope on the bar), BAT+ / BAT- top routes (d5.5 tubes), probe / foam / strap envelopes.
Pass: no overlap and min gap >= 0.5 (static) for every pair; prints the gaps. Output out/dome_pack_check.json."""
import os, json, math, cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
import enclosure as EN
HERE = os.path.dirname(os.path.abspath(__file__)); MO = os.path.join(HERE, '../../../electrical/packaging/mounts/out')
Z0 = 203.455; H = 215.9
def box(x0, x1, y0, y1, z0, z1): return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0)).val()
def tube(pts, d):
    s = None
    for a, b in zip(pts[:-1], pts[1:]):
        v = cq.Vector(*b) - cq.Vector(*a); L = v.Length
        c = cq.Solid.makeCylinder(d / 2, L, cq.Vector(*a), v.normalized()); c = c.fuse(cq.Solid.makeSphere(d / 2, cq.Vector(*b), angleDegrees1=-90, angleDegrees2=90))
        s = c if s is None else s.fuse(c)
    return s
O = []
O.append(('pack LiTime 50Ah (box)', box(-353.0, -181.0, -165.1, 165.1, Z0, Z0 + H)))
O.append(('pack terminals + caps (x -320 ... -296, top + 12)', box(-320.0, -296.0, -150.0, 150.0, Z0 + H, Z0 + H + 12.0)))
for f in sorted(os.listdir(MO)):
    if f.startswith('battery_') and f.endswith('.step'): O.append((f[:-5], cq.importers.importStep(os.path.join(MO, f)).val()))
O.append(('rod nuts DIN 985 M5 + washer on the bars (envelope d9.5 x 8)', cq.Compound.makeCompound([cq.Solid.makeCylinder(4.75, 8.0, cq.Vector(x, y, 434.7)) for x in (-340.0, -200.0) for y in (-172.0, 172.0)])))
O.append(('BAT+ top route d5.5', tube([(-308, -137.1, Z0 + 228), (-308, -137.1, Z0 + 248), (-370, -77, Z0 + 248), (-370, -77, 262), (-366, -77, 214)], 5.5)))
O.append(('BAT- top route d5.5', tube([(-308, 133.1, Z0 + 228), (-308, 133.1, Z0 + 256), (-378, 90, Z0 + 256), (-378, -59, Z0 + 256), (-378, -59, 262), (-367, -59, 216)], 5.5)))
O.append(('TS_PACK probe d6 x 30', cq.Solid.makeCylinder(3.0, 30.0, cq.Vector(-178.0, 0, 296.4))))
O.append(('TS_PACK foam pad', box(-181.0, -168.65, -25.0, 25.0, 273.4, 349.4)))
st = cq.Workplane(obj=box(-357.5 - 2.29, -176.5 + 2.29, -183.29, 183.29, 298.7, 324.1)).cut(cq.Workplane(obj=box(-357.5, -176.5, -181.0, 181.0, 298.0, 325.0))) \
    .cut(cq.Workplane(obj=box(-177.0, -174.0, -30.0, 30.0, 298.0, 325.0))).union(cq.Workplane(obj=box(-168.65, -164.05, -30.0, 30.0, 298.7, 324.1))) \
    .union(cq.Workplane(obj=box(-176.5, -164.05, -32.29, -30.0, 298.7, 324.1))).union(cq.Workplane(obj=box(-176.5, -164.05, 30.0, 32.29, 298.7, 324.1)))
O.append(('TS_PACK strap (interim envelope)', st.val()))
# 2026-12-05 round 8 (packaging E-review E4, fit_study note): a TAUT strap runs straight from the post corner (-176.5, +-181) to the pad edge (-168.65, +-25);
# chord band 2.29 thick in x (outer face -172.65 at |y| 150, -174.0 at |y| 176.9), z 298.7 ... 324.1
def chord(sy):
    pts = [(-176.5, 181.0 * sy), (-168.65, 25.0 * sy), (-168.65 + 2.29, 25.0 * sy), (-176.5 + 2.29, 181.0 * sy)]
    return cq.Workplane('XY', origin=(0, 0, 298.7)).polyline(pts).close().extrude(324.1 - 298.7).val()
O.append(('TS_PACK strap taut chords (E4)', cq.Compound.makeCompound([chord(1), chord(-1)])))
O.append(('TS_PACK probe lead d4 (top part)', tube([(-178.5, 0, 296), (-178.5, 0, 230), (-178.5, 24, 208)], 4.0)))
M = [('DM-L', EN.dome_half(1).val()), ('DM-R', EN.dome_half(-1).val()), ('TC1 wing L', EN.wing(1).val()), ('TC1 wing R', EN.wing(-1).val())]
M += [('HW %s %.0f,%.0f' % (h['name'], *h['xy']), h['shape']) for h in EN.hardware() if abs(h['xy'][0] + 165) < 1]
res = []; worst = 1e9
for n, s in M:
    for on, o in O:
        d = BRepExtrema_DistShapeShape(s.wrapped, o.wrapped); d.Perform(); g = d.Value() if d.IsDone() else -1
        try: v = s.intersect(o).Volume() if g < 1e-6 else 0.0
        except Exception: v = -1
        if g < 30: res.append(dict(part=n, other=on, gap=round(g, 2), overlap_mm3=round(v, 2)))
        if g < 30: print('%-28s %-62s gap %7.2f  overlap %8.2f' % (n, on[:62], g, v), flush=True)
        worst = min(worst, g)
# round 8 fit checks: the dome must clear the M8 wing-screw heads (fitted first) and leave a vertical path for the M4 pad screw heads
P8 = EN.EP.DOME_LT50['pad']; fit = []
for n, d in M[:2]:
    sy = 1 if n.endswith('L') else -1
    for h in EN.hardware():
        if abs(h['xy'][0] + 165) < 1 and h['xy'][1] * sy > 0 and h['name'] == 'screw':
            dd = BRepExtrema_DistShapeShape(d.wrapped, h['shape'].wrapped); dd.Perform(); fit.append(dict(part=n, other='M8 head (wing screw)', gap=round(dd.Value(), 2)))
    if P8.get('mode') == 'r8':
        mx, my = P8['m4']['xy']; c = cq.Solid.makeCylinder(P8['m4']['head_d'] / 2 + 0.5, 200.0, cq.Vector(mx, sy * my, P8['z'][1]))
        fit.append(dict(part=n, other='M4 head path d10.5 up 200', overlap_mm3=round(d.intersect(c).Volume(), 2)))
    c = cq.Solid.makeCylinder(17.5 / 2, 300.0, cq.Vector(-165.0, sy * 166.0, P8['z'][1] + 0.01))
    fit.append(dict(part=n, other='old M8 head path above the pad (info)', overlap_mm3=round(d.intersect(c).Volume(), 2)))
for f in fit: print('FIT', f, flush=True)
fit_bad = [f for f in fit if ('gap' in f and f['gap'] < 0.25) or (f['other'].startswith('M4') and f.get('overlap_mm3', 0) > 0.01)]
bad = [r for r in res if r['gap'] < 0.5] + fit_bad
json.dump(dict(results=res, fit=fit, fail=bad), open(os.path.join(HERE, 'out', 'dome_pack_check.json'), 'w'), indent=1)
print('VERDICT', 'PASS' if not bad else 'FAIL %d pairs < 0.5' % len(bad), 'min gap %.2f' % worst)
