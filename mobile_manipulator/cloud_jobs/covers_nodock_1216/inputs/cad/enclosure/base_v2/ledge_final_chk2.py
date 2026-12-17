"""2026-12-07 final ledge run (final-check agent): M6 hold-down checks on the built parts -> out/ledge/final_chk.json
 1 SCS base plate STEP (cad/quote/scs_2026-12-05/base/...q1.step): every cylinder axis near the 8 ledge taps (radius + offset)
 2 hardware axes (hw.pkl M6 bodies) vs the taps
 3 clearance probes in the ledges: d(hole - 0.2) empty, d(hole + 0.2) not empty (hole and counterbore)
 4 LB stud insertion: d6 x 105 above the column top vs hard context + ledges / spacers (band, wings, dome not fitted yet)
 5 engagement arithmetic (M6 in the plate, M4 in the DIN 934 nut, nyloc thread past the nut)
 6 minimum PETG walls by construction (hold-down holes / counterbores / nut pockets vs the ledge outline)"""
import os, sys, json, math, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
import ledge as L, enc_params as EP
LG = EP.LEDGE; PT = EP.PT; T = EP.E['t']; res = {}
taps = L.ledge_taps(); print('taps', taps, flush=True)
# 1 plate STEP
f = os.path.join(L.ROOT, 'cad', 'quote', 'scs_2026-12-05', 'base', 'base_base_plate_A36_.375in_q1.step')
pl = cq.importers.importStep(f).val(); bb = pl.BoundingBox()
cyl = []
for fc in pl.Faces():
    if fc.geomType() != 'CYLINDER': continue
    c = BRepAdaptor_Surface(fc.wrapped).Cylinder(); a = c.Axis(); lo = a.Location(); dr = a.Direction()
    cyl.append((round(c.Radius(), 3), lo.X(), lo.Y(), lo.Z(), (round(dr.X(), 3), round(dr.Y(), 3), round(dr.Z(), 3))))
rad = {}
for r, *_ in cyl: rad[r] = rad.get(r, 0) + 1
res['plate'] = dict(file=f, bbox=[round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)], cyl_radii=rad,
                    model_plate_top=PT, model_plate_t=EP.MP.PLATE_T)
print('plate', res['plate'], flush=True)
tm = []
for led, x, y in taps:
    best = sorted((math.hypot(cx - x, cy - y), r, d) for r, cx, cy, cz, d in cyl if abs(d[2]) > 0.99)[:1]
    tm.append(dict(ledge=led, xy=[x, y], nearest_off=round(best[0][0], 3) if best else None, radius=best[0][1] if best else None))
res['plate_taps'] = tm; print('plate taps', tm, flush=True)
# 2 hardware axes
hw = pickle.load(open(os.path.join(L.OUT, 'hw.pkl'), 'rb'))
hm = []
for n, s in hw:
    if 'M6' not in n or 'nyloc' in n: continue
    c = s.Center(); d = min((math.hypot(c.x - x, c.y - y), led) for led, x, y in taps)
    hm.append(dict(hw=n, xy=[round(c.x, 3), round(c.y, 3)], z=[round(s.BoundingBox().zmin, 2), round(s.BoundingBox().zmax, 2)], off=round(d[0], 4), ledge=d[1]))
res['hw_axes'] = hm; print('hw axes', hm, flush=True)
# 3 clearance probes
P = L.load_parts(); pr = []
for led, x, y in taps:
    p = P[led]
    if led.startswith('LB'):
        z1 = LG['LB']['arm']['z'][1]; d = LG['hold_LB']['d']
        zones = [('hole', PT + 0.05, z1 - 0.05, d)]
    else:
        zf = PT + LG['hold']['floor']; d = LG['hold']['d']; cb = LG['hold']['cb_d']
        zones = [('hole', PT + 0.05, zf - 0.05, d), ('cbore', zf + 0.05, LG['top'] - 0.05, cb)]
    for nm, z0, z1_, dd in zones:
        vin = L.vol(L.cyl(x, y, z0, z1_, dd - 0.2).val(), p); vout = L.vol(L.cyl(x, y, z0, z1_, dd + 0.2).val(), p)
        pr.append(dict(ledge=led, xy=[x, y], zone=nm, d=dd, under_vol=round(vin, 3), over_vol=round(vout, 3), ok=vin < 0.01 and vout > 0.01))
res['clearance'] = pr; print('clearance', pr, flush=True)
# 4 LB stud insertion from above (stud L 100 dropped into the column, then screwed into the plate)
ctx = L.context(); hard = [(n, s) for k, n, s in ctx if k == 'HARD']
ins = []
for led, x, y in taps:
    if not led.startswith('LB'): continue
    z1 = LG['LB']['arm']['z'][1]; c = L.cyl(x, y, z1 + 0.1, z1 + LG['hold_LB']['L'] + 5.0, 6.0).val()
    for g, o in hard + [(k, q) for k, q in P.items() if k.startswith(('LF', 'LS', 'LB', 'SP '))]:
        if g == led: continue
        v = L.vol(c, o)
        if abs(v) > 0.01: ins.append(dict(ledge=led, other=g, vol=round(v, 2)))
res['lb_stud_insertion'] = ins; print('lb stud insertion', ins, flush=True)
# 5 engagement
h = LG['hold']; hb = LG['hold_LB']; sc = LG['screw']; pt_ = EP.MP.PLATE_T
tip = PT + h['floor'] - h['L']
nut0 = -(LG['wall'] + LG['fit'] / 2); nut1 = nut0 - LG['nut_h']; m4tip = T - sc['L']
stud_top = PT - hb['plate_t'] + hb['L']; nut_top = LG['LB']['arm']['z'][1] + hb['nut_h']
res['engagement'] = dict(
    M6x16_in_plate=round(min(PT - tip, pt_), 2), M6x16_tip_vs_plate_underside=round(tip - (PT - pt_), 3), M6_D=6.0,
    M4x12_band_t=T, M4_tip_o=round(m4tip, 2), M4_nut_o=[round(nut0, 2), round(nut1, 2)], M4_engaged=round(max(0.0, nut0 - max(m4tip, nut1)), 2),
    M4_past_nut=round(nut1 - m4tip, 2), M4_hole_end_o=-11.5,
    LB_stud_in_plate=hb['plate_t'], LB_stud_top=round(stud_top, 2), LB_nyloc_top=round(nut_top, 2), LB_thread_past_nyloc=round(stud_top - nut_top, 2))
print('engagement', res['engagement'], flush=True)
# 6 walls by construction
lf = LG['LF']; ls = LG['LS']; lb = LG['LB']; AI, BI = EP.A_IN, EP.B_IN
w = []
for x, y in lf['taps']:
    w.append(('LF cbore x', round(min(x - lf['x0'], AI - x) - h['cb_d'] / 2, 2)))
    w.append(('LF cbore vs nut pocket y90', round(abs(90 - abs(y)) - h['cb_d'] / 2 - (LG['nut_af'] + LG['fit']) / 2, 2)))
for x, y in ls['taps']:
    w.append(('LS cbore y', round(min(y - ls['y0'], BI - y) - h['cb_d'] / 2, 2)))
    w.append(('LS cbore vs nut pockets x', round(min(abs(x - sx) for sx in ls['screws']) - h['cb_d'] / 2 - (LG['nut_af'] + LG['fit']) / 2, 2)))
    w.append(('LS cbore vs ends x', round(min(x - ls['x'][0], ls['x'][1] - x) - h['cb_d'] / 2, 2)))
for x, y in lb['taps']:
    w.append(('LB column hole x', round(min(x - lb['col_x'][0], lb['col_x'][1] - x) - hb['d'] / 2, 2)))
    w.append(('LB column hole y', round(min(y - lb['foot']['y'][0], lb['foot']['y'][1] - y) - hb['d'] / 2, 2)))
    w.append(('LB nyloc s10 across corners vs column', round(hb['nut_s'] / math.cos(math.pi / 6), 2), (lb['col_x'][1] - lb['col_x'][0], lb['foot']['y'][1] - lb['foot']['y'][0])))
w.append(('nut pocket to band face', LG['wall']))
res['walls'] = w; print('walls', w, flush=True)
json.dump(res, open(os.path.join(L.OUT, 'final_chk.json'), 'w'), indent=1, default=str); print('FINAL_CHK_DONE', flush=True)
